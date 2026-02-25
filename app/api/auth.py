from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.schemas import UserCreate, UserOut, Token
from app.db import crud
from app.api.deps import get_db
from app.core.security import hash_password, verify_password, create_access_token, create_email_token, decode_access_token
from app.services.mailer import send_verification_email

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=UserOut, status_code=201)
async def register(payload: UserCreate, db: Session = Depends(get_db)):
    existing = crud.get_user_by_email(db, payload.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = hash_password(payload.password)
    user = crud.create_user(db, name=payload.name, email=payload.email, password_hashed=hashed)
    # send verification email asynchronously (Fire & forget style)
    token = create_email_token(user.email)
    # in prod, use background task / celery. We'll call the async function.
    await send_verification_email(user.email, token)
    return user

@router.get("/verify-email")
def verify_email(token: str = None, db: Session = Depends(get_db)):
    if token is None:
        raise HTTPException(status_code=400, detail="Token required")
    data = decode_access_token(token)
    if not data or data.get("type") != "email_verification" or "email" not in data:
        raise HTTPException(status_code=400, detail="Invalid or expired token")
    user = crud.get_user_by_email(db, data["email"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user.is_verified = True
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"msg": "Email verified successfully"}

@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, form_data.username)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    if not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Email not verified")
    access_token = create_access_token(subject=str(user.id))
    return {"access_token": access_token, "token_type": "bearer"}