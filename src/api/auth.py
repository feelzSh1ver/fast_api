from fastapi import APIRouter, status, HTTPException
from src.schemas.auth import LoginRequest, LoginResponse
from src.domain.user.use_cases.authenticate_user import AuthenticateUserUseCase
from src.core.exceptions.domain_exceptions import AuthenticationError
from src.schemas.users import User
from src.core.logging_config import get_logger

logger = get_logger("auth")

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=LoginResponse, status_code=status.HTTP_200_OK)
async def login(credentials: LoginRequest):
    try:
        result = await AuthenticateUserUseCase().execute(
            username=credentials.username,
            password=credentials.password
        )
        user = result["user"]
        access_token = result["access_token"]

        logger.info(
            "Пользователь '%s' (id=%s) успешно вошёл в систему",
            user.username, user.id,
        )

        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=user.id,
            username=user.username
        )
    except AuthenticationError as e:
        logger.warning(
            "Неудачная попытка входа для пользователя '%s'",
            credentials.username,
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.detail
        )
