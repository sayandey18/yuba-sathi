import re
import bcrypt
from datetime import datetime, timezone, timedelta
from jose import jwt, JWTError
from cryptography.fernet import Fernet, InvalidToken
from typing import Optional
from app.core.config import settings

fernet = Fernet(settings.FERNET_KEY.encode())

def hash_password(plain_password: str) -> str:
    pass_bytes = plain_password.encode('utf-8')[:72]
    hashed = bcrypt.hashpw(pass_bytes, bcrypt.gensalt())
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    pass_bytes = plain_password.encode('utf-8')[:72]
    
    # Try new format (UTF-8) first
    try:
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(pass_bytes, hashed_bytes)
    except (ValueError, UnicodeDecodeError):
        try:
            # Remove \x prefix and decode from hex
            if hashed_password.startswith('\\x'):
                hashed_bytes = bytes.fromhex(hashed_password[2:])
                return bcrypt.checkpw(pass_bytes, hashed_bytes)
            else:
                return False
        except ValueError:
            return False

def create_access_token(subject: str, expires_delta: Optional[timedelta] = None):
    now = datetime.now(timezone.utc)
    if expires_delta is None:
        expire = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE)
    payload = {
        "sub": subject,
        "iat": now,
        "exp": now + expire
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token

def decode_access_token(token: str):
    try:
        data = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return data
    except JWTError:
        return None
    
def create_email_token(email: str, expires_delta: Optional[timedelta] = None):
    now = datetime.now(timezone.utc)
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.EMAIL_VERIFICATION_EXPIRE)
    payload = {
        "email": email,
        "iat": now,
        "exp": now + expires_delta,
        "type": "email_verification"
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token

# Aadhaar Helpers
AADHAAR_REGEX = re.compile(r"^\d{12}$")

def encrypt_aadhaar(aadhaar_plain: str) -> bytes:
    if not AADHAAR_REGEX.match(aadhaar_plain):
        raise ValueError("Invalid Aadhaar format")
    return fernet.encrypt(aadhaar_plain.encode())

def decrypt_aadhaar(aadhaar_encrypted: bytes) -> str:
    try:
        return fernet.decrypt(aadhaar_encrypted).decode()
    except InvalidToken:
        raise ValueError("Unable to decrypt Aadhaar")

def mask_aadhaar(aadhaar_encrypted: bytes) -> str:
    decrypted = decrypt_aadhaar(aadhaar_encrypted)
    return f"XXXX-XXXX-{decrypted[-4:]}"
