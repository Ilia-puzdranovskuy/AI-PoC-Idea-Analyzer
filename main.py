import uvicorn

from fastapi import FastAPI
from config import settings
from routers import router


def _include_router(app: FastAPI) -> None:
    app.include_router(router)


def create_app() -> FastAPI:
    app = FastAPI()

    _include_router(app)

    return app


if __name__ == "__main__":
    uvicorn.run(
        "main:create_app",
        host=settings.app.HOST,
        port=int(settings.app.PORT),
        reload=bool(settings.app.RELOAD),
    )
