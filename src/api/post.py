import os
import uuid

from fastapi import APIRouter, status, HTTPException, Depends, UploadFile, File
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
from src.core.exceptions.database_exceptions import PostNotFoundError as DBPostNotFoundError
from src.api.auth_dependencies import get_current_user
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.post_repository import PostRepository
from src.core.config import settings
from src.core.logging_config import get_logger

logger = get_logger("posts")

router = APIRouter(prefix="/posts", tags=["Posts"])

_post_repo = PostRepository()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


@router.get("/", response_model=list[Post])
async def get_posts():
    """Получить все посты. Публичный доступ."""
    return await GetPostsUseCase().execute()


@router.get("/{post_id}", response_model=Post)
async def get_post_by_id(post_id: int):
    """Получить пост по ID. Публичный доступ."""
    try:
        return await GetPostByIdUseCase().execute(post_id=post_id)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.post("/", response_model=Post, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(get_current_user)
):
    """
    Создать пост. Только для авторизованных пользователей.
    author_id автоматически берётся из JWT-токена.
    """
    # Переопределяем author_id из токена
    post_data = PostCreate(
        title=post_data.title,
        text=post_data.text,
        pub_date=post_data.pub_date,
        author_id=current_user.id,
        category_id=post_data.category_id,
        location_id=post_data.location_id,
    )
    try:
        result = await CreatePostUseCase().execute(post_data=post_data)
        logger.info(
            "Пользователь '%s' создал пост (id=%s, title='%s')",
            current_user.username, result.id, result.title,
        )
        return result
    except PostAuthorNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.put("/{post_id}", response_model=Post)
async def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Обновить пост. Только автор поста или администратор.
    """
    # Проверяем авторство
    try:
        with database.session() as session:
            post = _post_repo.get_by_id(session, post_id)
            if post.author_id != current_user.id and not current_user.is_superuser:
                logger.warning(
                    "Пользователь '%s' попытался редактировать чужой пост (id=%s)",
                    current_user.username, post_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Вы можете редактировать только свои посты",
                )
    except DBPostNotFoundError:
        raise HTTPException(status_code=404, detail=f"Пост с ID {post_id} не найден")

    try:
        result = await UpdatePostUseCase().execute(post_id=post_id, post_data=post_data)
        logger.info(
            "Пользователь '%s' обновил пост (id=%s)",
            current_user.username, post_id,
        )
        return result
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)
    except PostAuthorNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.delete("/{post_id}")
async def delete_post(
    post_id: int,
    current_user: User = Depends(get_current_user)
):
    """
    Удалить пост. Только автор поста или администратор.
    """
    # Проверяем авторство
    try:
        with database.session() as session:
            post = _post_repo.get_by_id(session, post_id)
            if post.author_id != current_user.id and not current_user.is_superuser:
                logger.warning(
                    "Пользователь '%s' попытался удалить чужой пост (id=%s)",
                    current_user.username, post_id,
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Вы можете удалять только свои посты",
                )
    except DBPostNotFoundError:
        raise HTTPException(status_code=404, detail=f"Пост с ID {post_id} не найден")

    try:
        result = await DeletePostUseCase().execute(post_id=post_id)
        logger.info(
            "Пользователь '%s' удалил пост (id=%s)",
            current_user.username, post_id,
        )
        return result
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.post("/{post_id}/image", response_model=Post)
async def upload_post_image(
    post_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    Загрузить изображение для поста.
    Только автор поста или администратор.
    """
    # Проверяем авторство
    try:
        with database.session() as session:
            post = _post_repo.get_by_id(session, post_id)
            if post.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Вы можете загружать изображения только для своих постов",
                )
    except DBPostNotFoundError:
        raise HTTPException(status_code=404, detail=f"Пост с ID {post_id} не найден")

    # Валидация типа файла
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Недопустимый тип файла: {file.content_type}. "
                   f"Разрешены: {', '.join(ALLOWED_IMAGE_TYPES)}",
        )

    # Читаем содержимое и проверяем размер
    content = await file.read()
    if len(content) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Размер файла превышает максимально допустимый ({MAX_IMAGE_SIZE // (1024 * 1024)} МБ)",
        )

    # Генерируем уникальное имя файла
    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    unique_name = f"{post_id}_{uuid.uuid4().hex}{ext}"
    image_dir = os.path.join(settings.MEDIA_DIR, "post_images")
    os.makedirs(image_dir, exist_ok=True)
    file_path = os.path.join(image_dir, unique_name)

    # Удаляем старое изображение, если есть
    with database.session() as session:
        post = _post_repo.get_by_id(session, post_id)
        if post.image:
            old_path = post.image
            if os.path.exists(old_path):
                os.remove(old_path)

    # Сохраняем новый файл
    with open(file_path, "wb") as f:
        f.write(content)

    # Обновляем запись в БД — сохраняем относительный путь
    relative_path = f"post_images/{unique_name}"
    with database.session() as session:
        post = _post_repo.get_by_id(session, post_id)
        post.image = relative_path
        session.commit()
        session.refresh(post)
        result = Post.model_validate(post)

    logger.info(
        "Пользователь '%s' загрузил изображение для поста (id=%s, file='%s')",
        current_user.username, post_id, unique_name,
    )
    return result


@router.delete("/{post_id}/image", response_model=Post)
async def delete_post_image(
    post_id: int,
    current_user: User = Depends(get_current_user)
):
    """
    Удалить изображение поста.
    Только автор поста или администратор.
    """
    # Проверяем авторство
    try:
        with database.session() as session:
            post = _post_repo.get_by_id(session, post_id)
            if post.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Вы можете удалять изображения только для своих постов",
                )
    except DBPostNotFoundError:
        raise HTTPException(status_code=404, detail=f"Пост с ID {post_id} не найден")

    with database.session() as session:
        post = _post_repo.get_by_id(session, post_id)
        if not post.image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="У данного поста нет изображения",
            )

        # Удаляем файл с диска
        full_path = os.path.join(settings.MEDIA_DIR, post.image)
        if os.path.exists(full_path):
            os.remove(full_path)

        # Очищаем поле в БД
        post.image = None
        session.commit()
        session.refresh(post)
        result = Post.model_validate(post)

    logger.info(
        "Пользователь '%s' удалил изображение поста (id=%s)",
        current_user.username, post_id,
    )
    return result
