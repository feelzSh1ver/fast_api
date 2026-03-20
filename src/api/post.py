from fastapi import APIRouter, status
from typing import List

from src.schemas.posts import Post, PostCreate, PostUpdate
from src.domain.post.use_cases.get_post_by_id import GetPostByIdUseCase
from src.domain.post.use_cases.get_post import GetPostsUseCase, GetPublishedPostsUseCase
from src.domain.post.use_cases.create_post import CreatePostUseCase
from src.domain.post.use_cases.update_post import UpdatePostUseCase
from src.domain.post.use_cases.delete_post import DeletePostUseCase

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.get("/", response_model=List[Post], status_code=status.HTTP_200_OK)
async def get_posts(skip: int = 0, limit: int = 100):
    use_case = GetPostsUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/published/", response_model=List[Post], status_code=status.HTTP_200_OK)
async def get_published_posts(skip: int = 0, limit: int = 100):
    use_case = GetPublishedPostsUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/{post_id}", response_model=Post, status_code=status.HTTP_200_OK)
async def get_post(post_id: int):
    use_case = GetPostByIdUseCase()
    return await use_case.execute(post_id=post_id)


@router.post("/", response_model=Post, status_code=status.HTTP_201_CREATED)
async def create_post(post: PostCreate):
    use_case = CreatePostUseCase()
    return await use_case.execute(post_data=post)


@router.put("/{post_id}", response_model=Post, status_code=status.HTTP_200_OK)
async def update_post(post_id: int, post: PostUpdate):
    use_case = UpdatePostUseCase()
    return await use_case.execute(post_id=post_id, post_data=post)


@router.delete("/{post_id}", status_code=status.HTTP_200_OK)
async def delete_post(post_id: int):
    use_case = DeletePostUseCase()
    return await use_case.execute(post_id=post_id)