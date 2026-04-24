from fastapi import APIRouter, status, HTTPException, Depends
from src.schemas.posts import Post, PostCreate, PostUpdate
from src.schemas.users import User
from src.domain.post.use_cases.get_post import GetPostsUseCase
from src.domain.post.use_cases.get_post_by_id import GetPostByIdUseCase
from src.domain.post.use_cases.create_post import CreatePostUseCase
from src.domain.post.use_cases.update_post import UpdatePostUseCase
from src.domain.post.use_cases.delete_post import DeletePostUseCase
from src.core.exceptions.domain_exceptions import (
    PostNotFoundError, PostAuthorNotFoundError
)
from src.api.auth_dependencies import get_current_user

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.get("/", response_model=list[Post])
async def get_posts():
    return await GetPostsUseCase().execute()

@router.get("/{post_id}", response_model=Post)
async def get_post_by_id(post_id: int):
    try:
        return await GetPostByIdUseCase().execute(post_id=post_id)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.post("/", response_model=Post, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user)
):
    try:
        return await CreatePostUseCase().execute(post_data=post_data)
    except PostAuthorNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.put("/{post_id}", response_model=Post)
async def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user: User = Depends(get_current_user)
):
    try:
        return await UpdatePostUseCase().execute(post_id=post_id, post_data=post_data)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
    except PostAuthorNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.delete("/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        return await DeletePostUseCase().execute(post_id=post_id)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
