import os
import uuid
from fastapi import UploadFile, File, APIRouter, status, HTTPException, Depends
from fastapi.responses import FileResponse  # <-- Добавили импорт для вывода картинок напрямую
from src.schemas.users import User, UserCreate, UserUpdate
from src.domain.user.use_cases.get_user import GetUsersUseCase
from src.domain.user.use_cases.get_user_by_id import GetUserByIdUseCase
from src.domain.user.use_cases.create_user import CreateUserUseCase
from src.domain.user.use_cases.update_user import UpdateUserUseCase
from src.domain.user.use_cases.delete_user import DeleteUserUseCase
from src.core.exceptions.domain_exceptions import (
    UserNotFoundError, UserAlreadyExistsError
)
from src.api.auth_dependencies import get_current_user, allow_admin_only
from src.core.logging_config import get_logger

logger = get_logger("users")

from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.user_repository import UserRepository
from src.core.config import settings

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
_repo = UserRepository()

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=list[User], dependencies=[Depends(allow_admin_only)])
async def get_users():
    """Только админ видит всех"""
    return await GetUsersUseCase().execute()

@router.get("/{user_id}", response_model=User)
async def get_user_by_id(user_id: int, current_user: User = Depends(get_current_user)):
    """Любой авторизованный может смотреть профиль """
    try:
        return await GetUserByIdUseCase().execute(user_id=user_id)
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate):
    try:
        result = await CreateUserUseCase().execute(user_data=user_data)
        logger.info(
            "Создан новый пользователь (id=%s, username='%s')",
            result.id, result.username,
        )
        return result
    except UserAlreadyExistsError as e:
        raise HTTPException(status_code=409, detail=e.detail)

@router.delete("/{user_id}", dependencies=[Depends(allow_admin_only)])
async def delete_user(user_id: int):
    """Только админ может удалять"""
    try:
        result = await DeleteUserUseCase().execute(user_id=user_id)
        logger.info("Удалён пользователь (id=%s)", user_id)
        return result
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)



@router.post("/{user_id}/image")
async def upload_user_image(
    user_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    try:
        with database.session() as session:
            item = _repo.get_by_id(session, user_id)
            if item.id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")

    file_content = await file.read()
    if len(file_content) > MAX_IMAGE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")

    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    unique_name = f"{user_id}_{uuid.uuid4().hex}{ext}"
    image_dir = os.path.join(settings.MEDIA_DIR, "user_images")
    os.makedirs(image_dir, exist_ok=True)
    file_path = os.path.join(image_dir, unique_name)

    with database.session() as session:
        item = _repo.get_by_id(session, user_id)
        if item.image:
            old_path = os.path.join(settings.MEDIA_DIR, item.image)
            if os.path.exists(old_path):
                os.remove(old_path)
                
    with open(file_path, "wb") as f:
        f.write(file_content)

    relative_path = f"user_images/{unique_name}"
    with database.session() as session:
        item = _repo.get_by_id(session, user_id)
        item.image = relative_path
        session.commit()
        session.refresh(item)
        
        user_id_str = str(item.id)
        username = item.username
        email = item.email
        is_superuser_str = str(item.is_superuser)

    return FileResponse(
        path=file_path,
        media_type=file.content_type,
        headers={
            "X-User-Id": user_id_str,
            "X-User-Name": username,
            "X-User-Email": email,
            "X-User-Is-Superuser": is_superuser_str
        }
    )


@router.delete("/{user_id}/image", response_model=User)
async def delete_user_image(
    user_id: int,
    current_user: User = Depends(get_current_user)
):
    try:
        with database.session() as session:
            item = _repo.get_by_id(session, user_id)
            if item.id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")

    with database.session() as session:
        item = _repo.get_by_id(session, user_id)
        if not item.image:
            raise HTTPException(status_code=404, detail="No image")

        full_path = os.path.join(settings.MEDIA_DIR, item.image)
        if os.path.exists(full_path):
            os.remove(full_path)

        item.image = None
        session.commit()
        session.refresh(item)
        result = User.model_validate(item)
    return result