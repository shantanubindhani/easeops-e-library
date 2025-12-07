from app.connection.db import PostgresBackend
from sqlmodel import SQLModel
from loguru import logger
import gc


async def init_db():
    try:
        logger.info("Connecting to database...")
        db = PostgresBackend.get_instance()
    except Exception as error:
        logger.error(f"Failed to CONNECT to database \n{error}")


async def close_db():
    try:
        db = PostgresBackend.get_instance()
        logger.info("Closing database...")
        db.close()
        gc.collect

    except Exception as error:
        logger.error(f"Failed to CLOSE database \n{error}")


async def create_tables():
    try:
        db = PostgresBackend.get_instance()
        SQLModel.metadata.create_all(bind=db.engine)

    except Exception as error:
        logger.error(f"Failed to CREATE TABLES in database \n{error}")
