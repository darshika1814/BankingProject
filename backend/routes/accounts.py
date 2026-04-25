from fastapi import APIRouter, HTTPException, status
from schemas import (
    AccountCreate, AccountUpdate,
    AccountResponse, BalanceResponse, MessageResponse,
)
from database import fetch_one, execute
from utils import generate_account_number, hash_pin, verify_pin
 
router = APIRouter(prefix="/accounts", tags=["Accounts"])
 
 
# ── 1. Create Account ──────────────────────────────────────────────────────────
 
@router.post(
    "/",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new bank account",
)
def create_account(data: AccountCreate):
    # Duplicate checks
    for field, col in [
        (data.aadhar_number, "aadhar_number"),
        (data.mobile_number, "mobile_number"),
        (data.email,         "email"),
    ]:
        if fetch_one(f"SELECT id FROM accounts WHERE {col} = %s", (field,)):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"{col.replace('_', ' ').title()} already registered.",
            )
 
    account_number = generate_account_number()
    # Regenerate on the (unlikely) collision
    while fetch_one("SELECT id FROM accounts WHERE account_number = %s", (account_number,)):
        account_number = generate_account_number()
 
    execute(
        """
        INSERT INTO accounts
            (account_number, full_name, father_name, mother_name, dob,
             gender, address, aadhar_number, mobile_number, email,
             account_type, nomination_name, pin_hash)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """,
        (
            account_number, data.full_name, data.father_name, data.mother_name,
            data.dob, data.gender, data.address, data.aadhar_number,
            data.mobile_number, data.email, data.account_type,
            data.nomination_name, hash_pin(data.pin),
        ),
    )
 
    account = fetch_one(
        "SELECT * FROM accounts WHERE account_number = %s", (account_number,)
    )
    return account
 
 
# ── 2. Get Account Details ─────────────────────────────────────────────────────
 
@router.get(
    "/{account_number}",
    response_model=AccountResponse,
    summary="Fetch full account details",
)
def get_account(account_number: str):
    account = _get_active_account(account_number)
    return account
 
 
# ── 3. Check Balance ───────────────────────────────────────────────────────────
 
@router.get(
    "/{account_number}/balance",
    response_model=BalanceResponse,
    summary="Check account balance",
)
def check_balance(account_number: str):
    account = _get_active_account(account_number)
    return {
        "account_number": account["account_number"],
        "full_name":      account["full_name"],
        "balance":        float(account["balance"]),
        "account_type":   account["account_type"],
    }
 
 
# ── 4. Update Account ──────────────────────────────────────────────────────────
 
@router.patch(
    "/{account_number}",
    response_model=AccountResponse,
    summary="Update contact details (address / mobile / email / nominee)",
)
def update_account(account_number: str, data: AccountUpdate):
    _get_active_account(account_number)   # existence check
 
    updates = {k: v for k, v in data.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update.",
        )
 
    set_clause = ", ".join(f"{col} = %s" for col in updates)
    values     = list(updates.values()) + [account_number]
    execute(
        f"UPDATE accounts SET {set_clause} WHERE account_number = %s", tuple(values)
    )
 
    return fetch_one("SELECT * FROM accounts WHERE account_number = %s", (account_number,))
 
 
# ── 5. Delete (Deactivate) Account ────────────────────────────────────────────
 
@router.delete(
    "/{account_number}",
    response_model=MessageResponse,
    summary="Soft-delete an account (sets is_active = FALSE)",
)
def delete_account(account_number: str, pin: str):
    account = _get_active_account(account_number)
 
    if float(account["balance"]) > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete account with a non-zero balance. "
                   "Please withdraw remaining funds first.",
        )
 
    if not verify_pin(pin, account["pin_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect PIN.",
        )
 
    execute(
        "UPDATE accounts SET is_active = FALSE WHERE account_number = %s",
        (account_number,),
    )
    return {"message": "Account deleted successfully.", "detail": account_number}
 
 
# ── Private helper ─────────────────────────────────────────────────────────────
 
def _get_active_account(account_number: str) -> dict:
    account = fetch_one(
        "SELECT * FROM accounts WHERE account_number = %s", (account_number,)
    )
    if not account:
        raise HTTPException(status_code=404, detail="Account not found.")
    if not account["is_active"]:
        raise HTTPException(status_code=410, detail="Account has been deactivated.")
    return account