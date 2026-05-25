import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.cors import CORSMiddleware

from src.api import categories, comments, users, location, post, auth
from src.core.config import settings
from src.core.logging_config import setup_logging
from src.infrastructure.database.database import database, Base 

def create_app() -> FastAPI:
    setup_logging()
    app = FastAPI(root_path=settings.ROOT_PATH)

    from src.infrastructure.database.models.post import Post 

    with database.session() as session:
        Base.metadata.create_all(bind=database._engine)

    origins = [o.strip() for o in settings.ORIGINS.split(",") if o.strip()] or ["*"]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router)
    app.include_router(categories.router)
    app.include_router(users.router)
    app.include_router(post.router)
    app.include_router(comments.router)
    app.include_router(location.router)

    media_dir = settings.MEDIA_DIR
    os.makedirs(os.path.join(media_dir, "post_images"), exist_ok=True)
    os.makedirs(os.path.join(media_dir, "user_images"), exist_ok=True)

    app.mount("/media", StaticFiles(directory=media_dir), name="media")

    return app