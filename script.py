import sys
import os

def update_file(filename, prefix, entity_name, id_field, repo_name, repo_class, import_repo):
    with open(filename, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add imports
    if 'UploadFile' not in content:
        content = content.replace('from fastapi import ', 'from fastapi import UploadFile, File, ')
    if 'import os' not in content:
        content = 'import os\nimport uuid\n' + content
    
    imports_to_add = f'''
from src.infrastructure.database.database import database
from {import_repo} import {repo_class}
from src.core.config import settings

ALLOWED_IMAGE_TYPES = {{"image/jpeg", "image/png", "image/gif", "image/webp"}}
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
_repo = {repo_class}()
'''
    content = content.replace('router = APIRouter(', imports_to_add + '\nrouter = APIRouter(')

    endpoints = f'''

@router.post("/{{{id_field}}}/image", response_model={entity_name})
async def upload_{prefix}_image(
    {id_field}: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    try:
        with database.session() as session:
            item = _repo.get_by_id(session, {id_field})
            # check permission
            if "{prefix}" == "user" and item.id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
            if "{prefix}" == "comment" and item.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status_code=400, detail="Invalid file type")

    file_content = await file.read()
    if len(file_content) > MAX_IMAGE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")

    ext = os.path.splitext(file.filename or "image.jpg")[1] or ".jpg"
    unique_name = f"{{{id_field}}}_{{uuid.uuid4().hex}}{{ext}}"
    image_dir = os.path.join(settings.MEDIA_DIR, "{prefix}_images")
    os.makedirs(image_dir, exist_ok=True)
    file_path = os.path.join(image_dir, unique_name)

    with database.session() as session:
        item = _repo.get_by_id(session, {id_field})
        if item.image:
            old_path = os.path.join(settings.MEDIA_DIR, item.image)
            if os.path.exists(old_path):
                os.remove(old_path)
                
    with open(file_path, "wb") as f:
        f.write(file_content)

    relative_path = f"{prefix}_images/{{unique_name}}"
    with database.session() as session:
        item = _repo.get_by_id(session, {id_field})
        item.image = relative_path
        session.commit()
        session.refresh(item)
        result = {entity_name}.model_validate(item)
    return result

@router.delete("/{{{id_field}}}/image", response_model={entity_name})
async def delete_{prefix}_image(
    {id_field}: int,
    current_user: User = Depends(get_current_user)
):
    try:
        with database.session() as session:
            item = _repo.get_by_id(session, {id_field})
            if "{prefix}" == "user" and item.id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
            if "{prefix}" == "comment" and item.author_id != current_user.id and not current_user.is_superuser:
                raise HTTPException(status_code=403, detail="Forbidden")
    except Exception:
        raise HTTPException(status_code=404, detail="Not found")

    with database.session() as session:
        item = _repo.get_by_id(session, {id_field})
        if not item.image:
            raise HTTPException(status_code=404, detail="No image")

        full_path = os.path.join(settings.MEDIA_DIR, item.image)
        if os.path.exists(full_path):
            os.remove(full_path)

        item.image = None
        session.commit()
        session.refresh(item)
        result = {entity_name}.model_validate(item)
    return result
'''
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content + endpoints)

update_file('src/api/users.py', 'user', 'User', 'user_id', '_user_repo', 'UserRepository', 'src.infrastructure.database.repositories.user_repository')
update_file('src/api/comments.py', 'comment', 'Comment', 'comment_id', '_comment_repo', 'CommentRepository', 'src.infrastructure.database.repositories.comment_repository')
