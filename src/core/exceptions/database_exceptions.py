from .base import AppException

class DatabaseError(AppException):
    """Общая ошибка базы данных."""
    pass

class EntityNotFoundError(DatabaseError):
    """Сущность не найдена в БД."""
    pass

class EntityAlreadyExistsError(DatabaseError):
    """Сущность уже существует (нарушение уникальности)."""
    pass

class UserNotFoundError(EntityNotFoundError):
    pass

class UserAlreadyExistsError(EntityAlreadyExistsError):
    pass

class CategoryNotFoundError(EntityNotFoundError):
    pass

class CategoryAlreadyExistsError(EntityAlreadyExistsError):
    pass

class LocationNotFoundError(EntityNotFoundError):
    pass

class LocationAlreadyExistsError(EntityAlreadyExistsError):
    pass

class PostNotFoundError(EntityNotFoundError):
    pass

class CommentNotFoundError(EntityNotFoundError):
    pass