from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from src.api import categories, comments, users, location, post, auth

def create_app() -> FastAPI:
    app = FastAPI(root_path="/api/v1")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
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


    return app