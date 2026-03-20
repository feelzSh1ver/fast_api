from fastapi import APIRouter, status
from typing import List

from src.schemas.comment import Comment, CommentCreate, CommentUpdate
from src.domain.comment.use_cases.get_comment_by_id import GetCommentByIdUseCase
from src.domain.comment.use_cases.get_comment import GetCommentsUseCase
from src.domain.comment.use_cases.create_comment import CreateCommentUseCase
from src.domain.comment.use_cases.update_comment import UpdateCommentUseCase
from src.domain.comment.use_cases.delete_comment import DeleteCommentUseCase

router = APIRouter(prefix="/comments", tags=["Comments"])


@router.get("/", response_model=List[Comment], status_code=status.HTTP_200_OK)
async def get_comments(skip: int = 0, limit: int = 100):
    use_case = GetCommentsUseCase()
    return await use_case.execute(skip=skip, limit=limit)


@router.get("/{comment_id}", response_model=Comment, status_code=status.HTTP_200_OK)
async def get_comment(comment_id: int):
    use_case = GetCommentByIdUseCase()
    return await use_case.execute(comment_id=comment_id)


@router.post("/", response_model=Comment, status_code=status.HTTP_201_CREATED)
async def create_comment(comment: CommentCreate):
    use_case = CreateCommentUseCase()
    return await use_case.execute(comment_data=comment)


@router.put("/{comment_id}", response_model=Comment, status_code=status.HTTP_200_OK)
async def update_comment(comment_id: int, comment: CommentUpdate):
    use_case = UpdateCommentUseCase()
    return await use_case.execute(comment_id=comment_id, comment_data=comment)


@router.delete("/{comment_id}", status_code=status.HTTP_200_OK)
async def delete_comment(comment_id: int):
    use_case = DeleteCommentUseCase()
    return await use_case.execute(comment_id=comment_id)