from fastapi import APIRouter, status, HTTPException, Depends
from src.schemas.comment import Comment, CommentCreate, CommentUpdate
from src.schemas.users import User
from src.domain.comment.use_cases.get_comment import GetCommentsUseCase
from src.domain.comment.use_cases.get_comment_by_id import GetCommentByIdUseCase
from src.domain.comment.use_cases.create_comment import CreateCommentUseCase
from src.domain.comment.use_cases.update_comment import UpdateCommentUseCase
from src.domain.comment.use_cases.delete_comment import DeleteCommentUseCase
from src.core.exceptions.domain_exceptions import (
    CommentNotFoundError, PostAuthorNotFoundError, PostNotFoundError
)
from src.api.auth_dependencies import get_current_user

router = APIRouter(prefix="/comments", tags=["Comments"])

@router.get("/", response_model=list[Comment])
async def get_comments():
    return await GetCommentsUseCase().execute()

@router.get("/{comment_id}", response_model=Comment)
async def get_comment_by_id(comment_id: int):
    try:
        return await GetCommentByIdUseCase().execute(comment_id=comment_id)
    except CommentNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.post("/", response_model=Comment, status_code=status.HTTP_201_CREATED)
async def create_comment(
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user)
):
    try:
        return await CreateCommentUseCase().execute(comment_data=comment_data)
    except PostAuthorNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.put("/{comment_id}", response_model=Comment)
async def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    current_user: User = Depends(get_current_user)
):
    try:
        return await UpdateCommentUseCase().execute(comment_id=comment_id, comment_data=comment_data)
    except CommentNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.delete("/{comment_id}")
async def delete_comment(
    comment_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        return await DeleteCommentUseCase().execute(comment_id=comment_id)
    except CommentNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
