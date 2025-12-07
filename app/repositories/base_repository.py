from typing import Any, Generic, TypeVar, Union
from uuid import UUID

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import exc
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session, SQLModel, func, select
from sqlmodel.sql.expression import Select

from app.connection.db import PostgresBackend

ModelType = TypeVar("ModelType", bound=SQLModel)


class BaseRepo(Generic[ModelType]):
    def __init__(self, model: type[ModelType]):
        self.model = model
        self._session = PostgresBackend.get_instance().session

    @property
    def get_session(self) -> Session:
        return self._session

    def get(
        self,
        *,
        _id: Union[UUID, str],
        db_session: Union[Session, None] = None,
    ) -> Union[ModelType, None]:
        db_session = db_session or self._session
        query = select(self.model).where(self.model.id == _id)
        response = db_session.exec(query)
        return response.one_or_none()

    def get_all(
        self,
        *,
        db_session: Union[Session, None] = None,
    ) -> Union[ModelType, None]:
        db_session = db_session or self._session
        response = db_session.exec(select(self.model))
        return response.all()

    def create(
        self,
        *,
        obj_in: ModelType,
        db_session: Session | None = None,
    ) -> ModelType:
        db_session = db_session or self._session

        try:
            db_session.add(obj_in)
            db_session.flush()

            db_session.commit()

        except exc.IntegrityError:
            db_session.rollback()
            raise HTTPException(
                status_code=409,
                detail="Resource already exists",
            )
        except SQLAlchemyError as e:
            db_session.rollback()
            raise HTTPException(
                status_code=500, detail=f"Database error during creation: {str(e)}"
            )
        db_session.refresh(obj_in)
        return obj_in

    def update(
        self,
        *,
        obj_current: ModelType,
        obj_new: ModelType,
        db_session: Session | None = None,
    ) -> ModelType:
        db_session = db_session or self._session

        try:
            if isinstance(obj_new, dict):
                update_data = obj_new
            else:
                update_data = obj_new.dict(exclude_unset=True)
            for field in update_data:
                setattr(obj_current, field, update_data[field])

            db_session.add(obj_current)
            db_session.flush()

            db_session.commit()

            db_session.refresh(obj_current)
            return obj_current
        except SQLAlchemyError as e:
            db_session.rollback()
            raise HTTPException(
                status_code=500, detail=f"Database error during update: {str(e)}"
            )
        except Exception as e:
            db_session.rollback()
            raise HTTPException(
                status_code=500, detail=f"Unexpected error during update: {str(e)}"
            )

    def remove(
        self, *, _id: Union[UUID, str], db_session: Session | None = None
    ) -> ModelType:
        db_session = db_session or self._session
        try:
            response = db_session.exec(select(self.model).where(self.model.id == _id))
            obj = response.one_or_none()
            db_session.delete(obj)
            db_session.commit()
            return obj
        except exc.SQLAlchemyError as e:
            db_session.rollback()
            raise HTTPException(
                status_code=500, detail=f"Database error during deletion: {str(e)}"
            )
