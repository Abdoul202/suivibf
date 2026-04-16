"""Auth routes: login, register, OTP, refresh."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.medecin import Medecin
from app.models.patient import Patient
from app.auth.security import (
    hash_password, verify_password,
    create_access_token, create_refresh_token, decode_token,
    generate_otp, verify_otp,
)
from app.schemas.auth import (
    LoginMedecin, RegisterMedecin, OTPRequest, OTPVerify, Token, RefreshRequest,
)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=Token, status_code=201)
async def register_medecin(data: RegisterMedecin, db: AsyncSession = Depends(get_db)):
    existing = await db.execute(select(Medecin).where(Medecin.email == data.email))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email deja utilise")

    medecin = Medecin(
        nom=data.nom,
        prenom=data.prenom,
        email=data.email,
        password_hash=hash_password(data.password),
        specialite=data.specialite,
        service=data.service,
        telephone=data.telephone,
        etablissement_id=data.etablissement_id,
    )
    db.add(medecin)
    await db.commit()
    await db.refresh(medecin)

    access = create_access_token({"sub": str(medecin.id), "role": medecin.role})
    refresh = create_refresh_token({"sub": str(medecin.id), "role": medecin.role})
    return Token(access_token=access, refresh_token=refresh, role=medecin.role)


@router.post("/login", response_model=Token)
async def login_medecin(data: LoginMedecin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Medecin).where(Medecin.email == data.email))
    medecin = result.scalar_one_or_none()
    if not medecin or not verify_password(data.password, medecin.password_hash):
        raise HTTPException(status_code=401, detail="Email ou mot de passe incorrect")
    if not medecin.actif:
        raise HTTPException(status_code=403, detail="Compte desactive")

    access = create_access_token({"sub": str(medecin.id), "role": medecin.role})
    refresh = create_refresh_token({"sub": str(medecin.id), "role": medecin.role})
    return Token(access_token=access, refresh_token=refresh, role=medecin.role)


@router.post("/otp/request")
async def request_otp(data: OTPRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Patient).where(Patient.telephone == data.telephone))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Numero non enregistre")

    code = generate_otp(data.telephone)
    # TODO: send SMS via provider (mock for dev)
    return {"message": "Code OTP envoye", "debug_code": code}


@router.post("/otp/verify", response_model=Token)
async def verify_otp_route(data: OTPVerify, db: AsyncSession = Depends(get_db)):
    if not verify_otp(data.telephone, data.code):
        raise HTTPException(status_code=401, detail="Code OTP invalide ou expire")

    result = await db.execute(select(Patient).where(Patient.telephone == data.telephone))
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient introuvable")

    access = create_access_token({"sub": str(patient.id), "role": "patient"})
    refresh = create_refresh_token({"sub": str(patient.id), "role": "patient"})
    return Token(access_token=access, refresh_token=refresh, role="patient")


@router.post("/refresh", response_model=Token)
async def refresh_token(data: RefreshRequest):
    payload = decode_token(data.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Token invalide")
    access = create_access_token({"sub": payload["sub"], "role": payload["role"]})
    refresh = create_refresh_token({"sub": payload["sub"], "role": payload["role"]})
    return Token(access_token=access, refresh_token=refresh, role=payload["role"])
