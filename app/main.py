from fastapi import FastAPI

from app.database import Base, engine
from app.models.user import User  # noqa: F401
from app.routes.auth import router as auth_router
from app.routes.stats import router as stats_router
from app.routes.users import router as users_router



def create_app() -> FastAPI:
    application = FastAPI(title="FastAPI Authentication System", version="1.0.0")
    application.include_router(auth_router)
    application.include_router(users_router)
    application.include_router(stats_router)

    @application.get("/")
    def health_check() -> dict[str, str]:
        return {"message": "API is running"}

    return application


Base.metadata.create_all(bind=engine)
app = create_app()
