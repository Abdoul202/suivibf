"""Auth schemas."""

from pydantic import BaseModel, EmailStr


class LoginMedecin(BaseModel):
    email: str
    password: str


class RegisterMedecin(BaseModel):
    nom: str
    prenom: str
    email: EmailStr
    password: str
    specialite: str = "Generaliste"
    service: str = ""
    telephone: str = ""
    etablissement_id: int | None = None


class OTPRequest(BaseModel):
    telephone: str


class OTPVerify(BaseModel):
    telephone: str
    code: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str


class RefreshRequest(BaseModel):
    refresh_token: str
