from datetime import date, datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator
import re
 
 
# ── Account ────────────────────────────────────────────────────────────────────
 
class AccountCreate(BaseModel):
    full_name:       str = Field(..., min_length=2, max_length=100)
    father_name:     str = Field(..., min_length=2, max_length=100)
    mother_name:     str = Field(..., min_length=2, max_length=100)
    dob:             date
    gender:          str = Field(..., pattern="^(Male|Female|Other)$")
    address:         str = Field(..., min_length=5)
    aadhar_number:   str = Field(..., min_length=12, max_length=12)
    mobile_number:   str = Field(..., min_length=10, max_length=10)
    email:           EmailStr
    account_type:    str = Field(default="Savings", pattern="^(Savings|Current)$")
    nomination_name: Optional[str] = Field(default=None, max_length=100)
    pin:             str = Field(..., min_length=4, max_length=4,
                                 description="4-digit numeric PIN")
 
    @field_validator("aadhar_number", "mobile_number", "pin")
    @classmethod
    def must_be_numeric(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("Must contain digits only")
        return v
 
    @field_validator("dob")
    @classmethod
    def must_be_adult(cls, v: date) -> date:
        from datetime import date as _date
        today = _date.today()
        age = today.year - v.year - ((today.month, today.day) < (v.month, v.day))
        if age < 18:
            raise ValueError("Account holder must be at least 18 years old")
        return v
 
 
class AccountUpdate(BaseModel):
    """Only contact-related fields can be updated."""
    address:         Optional[str] = None
    mobile_number:   Optional[str] = Field(default=None, min_length=10, max_length=10)
    email:           Optional[EmailStr] = None
    nomination_name: Optional[str] = None
 
    @field_validator("mobile_number")
    @classmethod
    def mobile_numeric(cls, v):
        if v and not v.isdigit():
            raise ValueError("Must contain digits only")
        return v
 
 
class AccountResponse(BaseModel):
    account_number:  str
    full_name:       str
    father_name:     str
    mother_name:     str
    dob:             date
    gender:          str
    address:         str
    aadhar_number:   str
    mobile_number:   str
    email:           str
    account_type:    str
    nomination_name: Optional[str]
    balance:         float
    is_active:       bool
    created_at:      datetime
 
 
# ── Transactions ───────────────────────────────────────────────────────────────
 
class DepositRequest(BaseModel):
    account_number: str
    amount:         float = Field(..., gt=0, description="Amount must be > 0")
    pin:            str   = Field(..., min_length=4, max_length=4)
    description:    Optional[str] = None
 
 
class WithdrawRequest(BaseModel):
    account_number: str
    amount:         float = Field(..., gt=0)
    pin:            str   = Field(..., min_length=4, max_length=4)
    description:    Optional[str] = None
 
 
class TransferRequest(BaseModel):
    from_account: str
    to_account:   str
    amount:       float = Field(..., gt=0)
    pin:          str   = Field(..., min_length=4, max_length=4)
    description:  Optional[str] = None
 
 
class BalanceResponse(BaseModel):
    account_number: str
    full_name:      str
    balance:        float
    account_type:   str
 
 
class TransactionResponse(BaseModel):
    transaction_id:   str
    account_number:   str
    transaction_type: str
    amount:           float
    balance_after:    float
    related_account:  Optional[str]
    description:      Optional[str]
    created_at:       datetime
 
 
# ── Generic ────────────────────────────────────────────────────────────────────
 
class MessageResponse(BaseModel):
    message: str
    detail:  Optional[str] = None