import os
import uuid
from fastapi import UploadFile, File, APIRouter, status, HTTPException, Depends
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


from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.comment_repository import CommentRepository
from src.core.config import settings

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
_repo = CommentRepository()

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
        return await CreateCommentUseCase().execute(comment_data=comment_data, author_id=current_user.id)
    except (PostAuthorNotFoundError, PostNotFoundError) as e:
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


@router.post("/{comment_id}/image", response_model=Comment)
async def upload_comment_image(
    comment_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    try:
        with database.session() as session:
            item = _repo.get_by_id(session, comment_id)
            # check permission
            if "comment" == "user" and item.id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
            if "comment" == "comment" and item.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")

    file_content = await file.read()
    if len(file_content) > MAX_IMAGE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")

    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    unique_name = f"{comment_id}_{uuid.uuid4().hex}{ext}"
    image_dir = os.path.join(settings.MEDIA_DIR, "comment_images")
    os.makedirs(image_dir, exist_ok=True)
    file_path = os.path.join(image_dir, unique_name)

    with database.session() as session:
        item = _repo.get_by_id(session, comment_id)
        if item.image:
            old_path = os.path.join(settings.MEDIA_DIR, item.image)
            if os.path.exists(old_path):
                os.remove(old_path)
                
    with open(file_path, "wb") as f:
        f.write(file_content)

    relative_path = f"comment_images/{unique_name}"
    with database.session() as session:
        item = _repo.get_by_id(session, comment_id)
        item.image = relative_path
        session.commit()
        session.refresh(item)
        result = Comment.model_validate(item)
    return result

@router.delete("/{comment_id}/image", response_model=Comment)
async def delete_comment_image(
    comment_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        with database.session() as session:
            item = _repo.get_by_id(session, comment_id)
            if "comment" == "user" and item.id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
            if "comment" == "comment" and item.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")

    with database.session() as session:
        item = _repo.get_by_id(session, comment_id)
        if not item.image:
            raise HTTPException(status_code=404, detail="No image")

        full_path = os.path.join(settings.MEDIA_DIR, item.image)
        if os.path.exists(full_path):
            os.remove(full_path)

        item.image = None
        session.commit()
        session.refresh(item)
        result = Comment.model_validate(item)
    return result
