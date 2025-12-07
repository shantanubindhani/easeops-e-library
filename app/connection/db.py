from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import Session, create_engine

from app.settings import settings
from loguru import logger


class PostgresBackend:
    _INSTANCE = None

    @classmethod
    def get_instance(cls):
        if cls._INSTANCE is None:
            logger.info(settings.DB_URL)
            engine = create_engine(settings.DB_URL)
            session_local = sessionmaker(
                engine,
                class_=Session,
                expire_on_commit=False,
                autocommit=False,
                autoflush=False,
            )
            db: Session = session_local()
            cls._INSTANCE = cls(engine, db)
        return cls._INSTANCE

    def __init__(self, engine, session: Session):
        self._session = session
        self._engine = engine

    @property
    def session(self) -> Session:
        return self._session

    @property
    def engine(self) -> Engine:
        return self._engine

    def close(self):
        self._session.close()
        self._engine.dispose()
