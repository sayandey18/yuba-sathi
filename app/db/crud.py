from sqlalchemy.orm import Session
from app.db import models
from typing import Optional
from uuid import UUID
from app.core.security import encrypt_aadhaar

def create_user(db: Session, name: str, email: str, password_hashed: str) -> models.User:
    user = models.User(name=name, email=email, password=password_hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()

def create_form(db: Session, user_id, aadhaar_plain: str):
    aad_enc = encrypt_aadhaar(aadhaar_plain)
    form = models.Form(user_id=user_id, aadhaar_number=aad_enc)
    db.add(form)
    db.commit()
    db.refresh(form)
    return form

def get_form_by_id(db: Session, form_id: UUID):
    return db.query(models.Form).filter(models.Form.id == form_id).first()

def get_form_by_aadhaar(db: Session, aadhaar_plain: str):
    aad_enc = encrypt_aadhaar(aadhaar_plain)
    return db.query(models.Form).filter(models.Form.aadhaar_number == aad_enc).first()

def update_form_step(db: Session, form: models.Form, step_number: int, step_data: dict):
    if step_number == 1:
        form.personal_details = step_data.get("personal_details", form.personal_details)
        form.contact_details = step_data.get("contact_details", form.contact_details)
        form.education_details = step_data.get("education_details", form.education_details)
        form.bank_details = step_data.get("bank_details", form.bank_details)
    elif step_number == 2:
        form.documents = step_data.get("documents", form.documents)
    elif step_number == 3:
        # final declaration - flip status to submitted
        pass
    form.current_step = step_number
    db.add(form)
    db.commit()
    db.refresh(form)
    return form

def submit_form(db: Session, form: models.Form):
    form.status = "submitted"
    db.add(form)
    db.commit()
    db.refresh(form)
    return form

def close_form(db: Session, form: models.Form):
    form.is_closed = True
    form.status = "closed"
    db.add(form)
    db.commit()
    db.refresh(form)
    return form

def list_user_forms(db: Session, user_id):
    return db.query(models.Form).filter(models.Form.user_id == user_id).order_by(models.Form.created_at.desc()).all()