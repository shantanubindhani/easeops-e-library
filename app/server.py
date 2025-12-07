from fastapi import FastAPI
from app.routers import admin_library, file_server, management
from contextlib import asynccontextmanager
from app.utils.db_utils import init_db, close_db, create_tables
from loguru import logger


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    await init_db()
    await create_tables()
    yield

    await close_db()


def create_app() -> FastAPI:
    logger.info("Creating app...")
    app = FastAPI(
        title="EaseOps E-Library : Admin Task", version="0.1.0", lifespan=app_lifespan
    )
    logger.info("Adding routers...")
    app.include_router(router=admin_library.router, prefix="/admin", tags=["ADMIN"])
    app.include_router(router=file_server.router, prefix="/file", tags=["FILE SERVER"])
    app.include_router(
        router=management.category_router, prefix="/management", tags=["categories"]
    )
    return app


app = create_app()
