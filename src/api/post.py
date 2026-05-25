import os
import uuid
import json

from PIL import Image
from fastapi import APIRouter, status, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from src.schemas.posts import Post, PostCreate, PostUpdate
from src.schemas.users import User
from src.domain.post.use_cases.get_post import GetPostsUseCase
from src.domain.post.use_cases.get_post_by_id import GetPostByIdUseCase
from src.domain.post.use_cases.create_post import CreatePostUseCase
from src.domain.post.use_cases.update_post import UpdatePostUseCase
from src.domain.post.use_cases.delete_post import DeletePostUseCase
from src.core.exceptions.domain_exceptions import (
    PostNotFoundError, PostAuthorNotFoundError, CategoryNotFoundError, LocationNotFoundError
)
from src.core.exceptions.database_exceptions import PostNotFoundError as DBPostNotFoundError
from src.api.auth_dependencies import get_current_user
from src.infrastructure.database.database import database
from src.infrastructure.database.repositories.post_repository import PostRepository
from src.core.config import settings
from src.core.logging_config import get_logger
from typing import List

logger = get_logger("posts")

router = APIRouter(prefix="/posts", tags=["Posts"])

_post_repo = PostRepository()

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB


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
async def create_post(post_data: PostCreate, current_user: User = Depends(get_current_user)):
    try:
        result = await CreatePostUseCase().execute(post_data=post_data, author_id=current_user.id)
        logger.info("Пользователь '%s' создал пост (id=%s)", current_user.username, result.id)
        return result
    except (PostAuthorNotFoundError, CategoryNotFoundError, LocationNotFoundError) as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.put("/{post_id}", response_model=Post)
async def update_post(post_id: int, post_data: PostUpdate, current_user: User = Depends(get_current_user)):
    try:
        with database.session() as session:
            post = _post_repo.get_by_id(session, post_id)
            if post.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Вы можете редактировать только свои посты")
    except DBPostNotFoundError:
        raise HTTPException(status_code=404, detail=f"Пост с ID {post_id} не найден")

    try:
        return await UpdatePostUseCase().execute(post_id=post_id, post_data=post_data)
    except (PostNotFoundError, PostAuthorNotFoundError, CategoryNotFoundError, LocationNotFoundError) as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.delete("/{post_id}")
async def delete_post(post_id: int, current_user: User = Depends(get_current_user)):
    try:
        with database.session() as session:
            post = _post_repo.get_by_id(session, post_id)
            if post.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Вы можете удалять только свои посты")
    except DBPostNotFoundError:
        raise HTTPException(status_code=404, detail=f"Пост с ID {post_id} не найден")

    try:
        return await DeletePostUseCase().execute(post_id=post_id)
    except PostNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.detail)


@router.post("/{post_id}/images", response_class=FileResponse) 
async def upload_post_images(
    post_id: int,
    file1: UploadFile = File(..., description="Первое изображение (обязательно)"),
    file2: UploadFile = File(None, description="Второе изображение (опционально)"),
    file3: UploadFile = File(None, description="Третье изображение (опционально)"),
    file4: UploadFile = File(None, description="Четвертое изображение (опционально)"), # <-- Добавили четвертый файл
    current_user: User = Depends(get_current_user)
):
    """
    Загрузить изображения для поста.
    """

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

    # Собираем все файлы в один список
    input_files = [file1, file2, file3, file4]
    saved_relative_paths = []
    image_dir = os.path.join(settings.MEDIA_DIR, "post_images")
    os.makedirs(image_dir, exist_ok=True)

    for file in input_files:
        if file is None or not file.filename:
            continue

        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Недопустимый тип файла: {file.content_type}"
            )
        
        content = await file.read()
        if len(content) > MAX_IMAGE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, 
                detail=f"Файл {file.filename} превышает лимит 5 МБ"
            )

        ext = os.path.splitext(file.filename)[1] or ".jpg"
        unique_name = f"{post_id}_{uuid.uuid4().hex}{ext}"
        file_path = os.path.join(image_dir, unique_name)

        with open(file_path, "wb") as f:
            f.write(content)

        saved_relative_paths.append(f"post_images/{unique_name}")

    with database.session() as session:
        post = _post_repo.get_by_id(session, post_id)
        current_images = list(post.images) if post.images else []
        current_images.extend(saved_relative_paths)
        post.images = current_images
        session.commit()
        session.refresh(post)
        
        result_schema = Post.model_validate(post)
        
    all_images_urls = json.dumps(result_schema.images)

    if len(saved_relative_paths) >= 2:
        opened_images = []
        total_width = 0
        max_height = 0
        

        for rel_path in saved_relative_paths:
            full_img_path = os.path.join(settings.MEDIA_DIR, rel_path)
            img = Image.open(full_img_path)
            opened_images.append(img)
            
            total_width += img.width
            if img.height > max_height:
                max_height = img.height
                

        collage = Image.new('RGB', (total_width, max_height))
        

        current_x = 0
        for img in opened_images:
            collage.paste(img, (current_x, 0))
            current_x += img.width  
            

        collage_path = os.path.join(image_dir, f"collage_{post_id}.jpg")
        collage.save(collage_path)
        
        return FileResponse(
            path=collage_path, 
            media_type="image/jpeg",
            headers={"X-All-Images-Urls": all_images_urls}
        )
    else:
        first_file_path = os.path.join(settings.MEDIA_DIR, saved_relative_paths[0])
        return FileResponse(
            path=first_file_path, 
            media_type=file1.content_type,
            headers={"X-All-Images-Urls": all_images_urls}
        )


@router.delete("/{post_id}/images", response_model=Post)
async def delete_post_images(
    post_id: int,
    current_user: User = Depends(get_current_user)
):
    """Удалить абсолютно все изображения поста."""
    try:
        with database.session() as session:
            post = _post_repo.get_by_id(session, post_id)
            if post.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Доступ запрещен")
    except DBPostNotFoundError:
        raise HTTPException(status_code=404, detail=f"Пост с ID {post_id} не найден")

    with database.session() as session:
        post = _post_repo.get_by_id(session, post_id)
        if post.images:
            for img_path in post.images:
                full_path = os.path.join(settings.MEDIA_DIR, img_path)
                if os.path.exists(full_path):
                    os.remove(full_path)

        post.images = []  
        session.commit()
        session.refresh(post)
        result = Post.model_validate(post)
    return result