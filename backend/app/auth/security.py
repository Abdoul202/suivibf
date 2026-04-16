"""Authentication utilities: JWT, password hashing, OTP."""

import random
import string
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.medecin import Medecin

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# --------------- Password ---------------

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


# --------------- JWT ---------------

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.access_token_expire_minutes)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expire",
            headers={"WWW-Authenticate": "Bearer"},
        )


# --------------- OTP (patient SMS auth) ---------------

_otp_store: dict[str, tuple[str, datetime]] = {}


def generate_otp(telephone: str) -> str:
    code = "".join(random.choices(string.digits, k=6))
    _otp_store[telephone] = (code, datetime.now(timezone.utc) + timedelta(minutes=5))
    return code


def verify_otp(telephone: str, code: str) -> bool:
    entry = _otp_store.get(telephone)
    if not entry:
        return False
    stored_code, expiry = entry
    if datetime.now(timezone.utc) > expiry:
        _otp_store.pop(telephone, None)
        return False
    if stored_code != code:
        return False
    _otp_store.pop(telephone, None)
    return True


# --------------- Dependencies ---------------

async def get_current_medecin(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> Medecin:
    payload = decode_token(token)
    user_id: int | None = payload.get("sub")
    role: str | None = payload.get("role")
    if user_id is None or role not in ("medecin", "admin"):
        raise HTTPException(status_code=401, detail="Token invalide")
    result = await db.execute(select(Medecin).where(Medecin.id == int(user_id)))
    medecin = result.scalar_one_or_none()
    if medecin is None or not medecin.actif:
        raise HTTPException(status_code=401, detail="Compte inactif ou introuvable")
    return medecin


async def require_admin(
    medecin: Medecin = Depends(get_current_medecin),
) -> Medecin:
    if medecin.role != "admin":
        raise HTTPException(status_code=403, detail="Acces reserve aux administrateurs")
    return medecin
