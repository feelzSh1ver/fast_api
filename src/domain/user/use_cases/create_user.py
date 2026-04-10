from passlib.context import CryptContext
from src.infrastructure.sqlite.database import database
from src.infrastructure.sqlite.repositories.user_repository import UserRepository
from src.schemas.users import User, UserCreate
from src.core.exceptions.database_exceptions import UserAlreadyExistsError as DBUserAlreadyExistsError
from src.core.exceptions.domain_exceptions import UserAlreadyExistsError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def truncate_password(password: str, max_bytes: int = 72) -> str:
    encoded = password.encode('utf-8')
    if len(encoded) <= max_bytes:
        return password
    return encoded[:max_bytes].decode('utf-8', errors='ignore')

class CreateUserUseCase:
    def __init__(self):
        self._database = database
        self._repo = UserRepository()

    async def execute(self, user_data: UserCreate) -> User:
        try:
            with self._database.session() as session:
                # Проверка уникальности username
                existing = self._repo.get_by_username(session, user_data.username)
                if existing:
                    raise UserAlreadyExistsError("username", user_data.username)
                # Проверка уникальности email
                if user_data.email:
                    existing = self._repo.get_by_email(session, user_data.email)
                    if existing:
                        raise UserAlreadyExistsError("email", user_data.email)

                # Хешируем пароль с обрезанием до 72 байт
                truncated_password = truncate_password(user_data.password)
                hashed = pwd_context.hash(truncated_password)

                user_dict = user_data.dict()
                user_dict['password'] = hashed

                new_user = self._repo.create(session, user_dict)
                return User.model_validate(new_user)
        except DBUserAlreadyExistsError as e:
            raise UserAlreadyExistsError("username", user_data.username) from e