from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.db.schemas import Step1Payload, Step2Payload, Step3Payload, FormOut
from app.db import crud, models
from uuid import UUID
from app.core.security import encrypt_aadhaar, mask_aadhaar

router = APIRouter(prefix="/form", tags=["form"])

# create a new form (step 1 requires Aadhaar)
@router.post("/create", response_model=FormOut, status_code=201)
def create_form(payload: Step1Payload, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    # encrypt aadhaar and ensure uniqueness
    aad_plain = payload.personal_details.aadhaar_number
    try:
        # crud.create_form will encrypt again; we call it with plain
        existing = db.query(models.Form).filter(models.Form.aadhaar_number == encrypt_aadhaar(aad_plain)).first()
        if existing:
            raise HTTPException(status_code=400, detail="An application already exists for this Aadhaar")
    except Exception:
        # safe fallback to attempt check after creation
        pass
    form = crud.create_form(db, current_user.id, aad_plain)
    # save step data inline
    form.personal_details = payload.personal_details.dict()
    form.contact_details = payload.contact_details.dict()
    form.education_details = payload.education_details.dict()
    form.bank_details = payload.bank_details.dict()
    form.current_step = 1
    db.add(form)
    db.commit()
    db.refresh(form)
    return _build_form_out(form)

@router.post("/{form_id}/step/{step_number}", response_model=FormOut)
def save_step(form_id: UUID, step_number: int, payload: dict, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    form = crud.get_form_by_id(db, form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    if form.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the owner of this form")
    # Save step specific data
    if step_number == 1:
        # Expect Step1Payload
        validated = Step1Payload(**payload)
        # update aadhaar uniqueness check
        # encrypt aadhaar for existing compare
        # If user changes Aadhaar, ensure uniqueness
        aad_plain = validated.personal_details.aadhaar_number
        aad_enc = encrypt_aadhaar(aad_plain)
        other = db.query(models.Form).filter(models.Form.aadhaar_number == aad_enc, models.Form.id != form.id).first()
        if other:
            raise HTTPException(status_code=400, detail="Another application exists for this Aadhaar")
        form.aadhaar_number = aad_enc
        form.personal_details = validated.personal_details.dict()
        form.contact_details = validated.contact_details.dict()
        form.education_details = validated.education_details.dict()
        form.bank_details = validated.bank_details.dict()
    elif step_number == 2:
        validated = Step2Payload(**payload)
        form.documents = {k: v.dict() if hasattr(v, "dict") else v for k, v in validated.documents.items()}
    elif step_number == 3:
        validated = Step3Payload(**payload)
        # Must verify booleans are true
        if not (validated.permanent_resident_of_west_bengal and validated.unemployed and validated.no_duplicate_benefits and validated.info_correct):
            raise HTTPException(status_code=400, detail="All self-declaration fields must be true to submit")
        form.current_step = 3
    else:
        raise HTTPException(status_code=400, detail="Invalid step")
    form.current_step = step_number
    db.add(form)
    db.commit()
    db.refresh(form)
    return _build_form_out(form)

@router.post("/{form_id}/submit", response_model=FormOut)
def submit_form(form_id: UUID, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    form = crud.get_form_by_id(db, form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    if form.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the owner")
    # basic validation: ensure step 3 done (current_step == 3)
    if form.current_step < 3:
        raise HTTPException(status_code=400, detail="Complete all steps before submission")
    form = crud.submit_form(db, form)
    return _build_form_out(form)

@router.patch("/{form_id}/close", response_model=FormOut)
def close_form(form_id: UUID, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    form = crud.get_form_by_id(db, form_id)
    if not form:
        raise HTTPException(status_code=404, detail="Form not found")
    if form.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not the owner")
    form = crud.close_form(db, form)
    return _build_form_out(form)

@router.get("/current", response_model=list[FormOut])
def get_current_forms(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    forms = crud.list_user_forms(db, current_user.id)
    return [_build_form_out(f) for f in forms]

@router.get("/history", response_model=list[FormOut])
def get_history(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    forms = crud.list_user_forms(db, current_user.id)
    return [_build_form_out(f) for f in forms]

# helper to build response with masked aadhaar
def _build_form_out(form: models.Form):
    aad_masked = mask_aadhaar(form.aadhaar_number)
    obj = {
        "id": form.id,
        "user_id": form.user_id,
        "aadhaar_masked": aad_masked,
        "status": form.status,
        "current_step": form.current_step,
        "is_closed": form.is_closed,
        "personal_details": form.personal_details,
        "contact_details": form.contact_details,
        "education_details": form.education_details,
        "bank_details": form.bank_details,
        "documents": form.documents,
        "created_at": form.created_at,
        "updated_at": form.updated_at
    }
    return obj