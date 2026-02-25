import os
import sys
from app.db.session import SessionLocal, engine
from app.db.base import Base
from app.db import models
from app.core.security import hash_password, encrypt_aadhaar
from sqlalchemy.orm import Session

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

def seed():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        # create two dummy users
        if not db.query(models.User).filter(models.User.email == "user1@example.com").first():
            u1 = models.User(name="Test User1", email="user1@example.com", password=hash_password("Password123"), is_verified=True)
            db.add(u1)
        if not db.query(models.User).filter(models.User.email == "user2@example.com").first():
            u2 = models.User(name="Test User2", email="user2@example.com", password=hash_password("Password456"), is_verified=True)
            db.add(u2)
        db.commit()

        # create two dummy forms if not exist
        u1 = db.query(models.User).filter(models.User.email == "user1@example.com").first()
        u2 = db.query(models.User).filter(models.User.email == "user2@example.com").first()

        def add_form(user, aad_plain, status="draft"):
            enc = encrypt_aadhaar(aad_plain)
            existing = db.query(models.Form).filter(models.Form.aadhaar_number == enc).first()
            if not existing:
                f = models.Form(user_id=user.id, aadhaar_number=enc, status=status)
                db.add(f)
                db.commit()

        add_form(u1, "111122223333", status="draft")
        add_form(u2, "999988887777", status="submitted")
        print("Seeding complete.")
    finally:
        db.close()

if __name__ == "__main__":
    seed()