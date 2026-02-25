from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, Any, Dict
import re
from uuid import UUID
from datetime import datetime

AADHAAR_REGEX = re.compile(r"^\d{12}$")
IFSC_REGEX = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")
PIN_REGEX = re.compile(r"^\d{6}$")
MOBILE_REGEX = re.compile(r"^[6-9]\d{9}$")  # basic Indian mobile pattern

class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    password: str = Field(..., min_length=8)

class UserOut(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class EmailToken(BaseModel):
    token: str

# Step 1 personal details partials
class PersonalDetails(BaseModel):
    aadhaar_number: str
    beneficiary_name: str
    mobile: str
    email: Optional[EmailStr]
    gender: Optional[str]
    date_of_birth: Optional[str]
    father_name: Optional[str]
    mother_name: Optional[str]
    spouse_name: Optional[str]
    category: Optional[str]
    marital_status: Optional[str]

    @field_validator("aadhaar_number")
    def aadhaar_valid(cls, v):
        if not AADHAAR_REGEX.match(v):
            raise ValueError("Aadhaar must be 12 digits")
        return v

    @field_validator("mobile")
    def mobile_valid(cls, v):
        if not MOBILE_REGEX.match(v):
            raise ValueError("Invalid mobile number")
        return v

class ContactDetails(BaseModel):
    house_no: Optional[str]
    village_town: Optional[str]
    post_office: Optional[str]
    ward_gp_no: Optional[str]
    block_municipality: Optional[str]
    police_station: Optional[str]
    district: Optional[str]
    pin_code: Optional[str]
    state: Optional[str]

    @field_validator("pin_code")
    def pin_valid(cls, v):
        if v is None:
            return v
        if not PIN_REGEX.match(v):
            raise ValueError("Invalid PIN code")
        return v

class EducationDetails(BaseModel):
    board: Optional[str]
    roll: Optional[str]
    year: Optional[int]
    highest_qualification: Optional[str]
    present_occupation: Optional[str]

class BankDetails(BaseModel):
    bank_name: Optional[str]
    branch_name: Optional[str]
    account_number: Optional[str]
    ifsc: Optional[str]
    aadhaar_linked: Optional[bool]

    @field_validator("ifsc")
    def ifsc_valid(cls, v):
        if v is None:
            return v
        if not IFSC_REGEX.match(v):
            raise ValueError("Invalid IFSC format")
        return v

class Step1Payload(BaseModel):
    personal_details: PersonalDetails
    contact_details: ContactDetails
    education_details: EducationDetails
    bank_details: BankDetails

class DocumentFileInfo(BaseModel):
    filename: str
    url: str
    uploaded_at: Optional[datetime]

class Step2Payload(BaseModel):
    documents: Dict[str, DocumentFileInfo]

class Step3Payload(BaseModel):
    permanent_resident_of_west_bengal: bool
    unemployed: bool
    no_duplicate_benefits: bool
    info_correct: bool

class FormOut(BaseModel):
    id: UUID
    user_id: UUID
    aadhaar_masked: str
    status: str
    current_step: int
    is_closed: bool
    personal_details: Optional[Any]
    contact_details: Optional[Any]
    education_details: Optional[Any]
    bank_details: Optional[Any]
    documents: Optional[Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class DashboardOut(BaseModel):
    ongoing_application_count: int
    submitted_application_count: int
    closed_application_count: int
    # Additional overview dict
    overview: dict