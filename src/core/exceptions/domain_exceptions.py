from .base import AppException

class DomainError(AppException):
    """Базовое доменное исключение."""
    pass

# Пользователи
class UserNotFoundError(DomainError):
    def __init__(self, identifier: str):
        super().__init__(f"Пользователь с {identifier} не найден")

class UserAlreadyExistsError(DomainError):
    def __init__(self, field: str, value: str):
        super().__init__(f"Пользователь с {field} '{value}' уже существует")

# Категории
class CategoryNotFoundError(DomainError):
    def __init__(self, identifier: str):
        super().__init__(f"Категория с {identifier} не найдена")

class CategoryAlreadyExistsError(DomainError):
    def __init__(self, field: str, value: str):
        super().__init__(f"Категория с {field} '{value}' уже существует")

# Локации
class LocationNotFoundError(DomainError):
    def __init__(self, identifier: str):
        super().__init__(f"Локация с {identifier} не найдена")

class LocationAlreadyExistsError(DomainError):
    def __init__(self, name: str):
        super().__init__(f"Локация с названием '{name}' уже существует")

# Посты
class PostNotFoundError(DomainError):
    def __init__(self, identifier: str):
        super().__init__(f"Пост с {identifier} не найден")

class PostAuthorNotFoundError(DomainError):
    def __init__(self, author_id: int):
        super().__init__(f"Автор с ID {author_id} не найден")

# Комментарии
class CommentNotFoundError(DomainError):
    def __init__(self, identifier: str):
        super().__init__(f"Комментарий с {identifier} не найден")

# Аутентификация
class AuthenticationError(DomainError):
    def __init__(self, detail: str = "Неверные учетные данные"):
        super().__init__(detail)

class InvalidTokenError(DomainError):
    def __init__(self, detail: str = "Недействительный токен"):
        super().__init__(detail)

class TokenExpiredError(DomainError):
    def __init__(self):
        super().__init__("Токен истек")

# Валидация
class ValidationError(DomainError):
    pass
