import os
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
import bcrypt
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_AUTH_KEY")
ALGORITHM = os.getenv("AUTH_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a password hash."""
    if not hashed_password:
        return False
    truncated = truncate_password(plain_password or "")
    try:
        return bcrypt.checkpw(
            truncated.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False

def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    truncated = truncate_password(password)
    return bcrypt.hashpw(
        truncated.encode("utf-8"),
        bcrypt.gensalt(),
    ).decode("utf-8")

def truncate_password(password: str, max_bytes: int = 72) -> str:
    """Truncate password to max_bytes (bcrypt limitation)."""
    encoded = password.encode('utf-8')
    if len(encoded) <= max_bytes:
        try:
            return encoded[:max_bytes].decode('utf-8')
        except UnicodeDecodeError:
            # Если обрезка попала на середину многобайтового символа
            return encoded[:max_bytes].decode('utf-8', errors='ignore')
    return password

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """Decode a JWT access token."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None