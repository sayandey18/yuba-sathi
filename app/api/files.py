from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.db import models
from uuid import UUID
import os, uuid
from app.core.config import settings
from app.utils.validators import allowed_file_extension, max_file_size_bytes
from datetime import datetime

router = APIRouter(prefix="/form", tags=["files"])

# Ensure storage folder exists
os.makedirs(settings.FILE_STORAGE_PATH, exist_ok=True)

@router.post("/{form_id}/upload")
def upload_document(form_id: UUID, doc_type: str, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    if form.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the owner")

    filename = file.filename
    if not allowed_file_extension(filename):
        raise HTTPException(status_code=400, detail="File type not allowed")

    contents = file.file.read()
    if len(contents) > max_file_size_bytes():
        raise HTTPException(status_code=400, detail=f"Max file size is {settings.MAX_FILE_SIZE_MB} MB")
    # unique filename
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    save_path = os.path.join(settings.FILE_STORAGE_PATH, unique_name)
    with open(save_path, "wb") as f:
        f.write(contents)

    # record in form.documents
    docs = form.documents or {}
    docs[doc_type] = {
        "filename": filename,
        "stored_name": unique_name,
        "uploaded_at": datetime.utcnow().isoformat()
    }
    form.documents = docs
    db.add(form)
    db.commit()
    db.refresh(form)

    return {"msg": "uploaded", "doc": docs[doc_type]}

@router.get("/{form_id}/download/{doc_type}")
def download_document(form_id: UUID, doc_type: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    form = db.query(models.Form).filter(models.Form.id == form_id).first()
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    # ownership check
    if form.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the owner")
    docs = form.documents or {}
    if doc_type not in docs:
        raise HTTPException(status_code=404, detail="Document not found")
    stored_name = docs[doc_type]["stored_name"]
    path = os.path.join(settings.FILE_STORAGE_PATH, stored_name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File missing")
    # stream file
    from fastapi.responses import FileResponse
    return FileResponse(path, filename=docs[doc_type]["filename"], media_type="application/octet-stream")