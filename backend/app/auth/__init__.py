"""Auth module."""

from app.auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_otp,
    verify_otp,
    get_current_medecin,
    require_admin,
)

__all__ = [
    "hash_password", "verify_password",
    "create_access_token", "create_refresh_token", "decode_token",
    "generate_otp", "verify_otp",
    "get_current_medecin", "require_admin",
]
