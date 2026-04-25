from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from schemas import (
    DepositRequest, WithdrawRequest, TransferRequest,
    TransactionResponse, MessageResponse,
)
from database import fetch_one, fetch_all, execute_transaction
from utils import generate_transaction_id, verify_pin
 
router = APIRouter(prefix="/transactions", tags=["Transactions"])
 
 
# ── Deposit ────────────────────────────────────────────────────────────────────
 
@router.post(
    "/deposit",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Deposit money into an account",
)
def deposit(data: DepositRequest):
    account = _get_active_account(data.account_number)
    _verify(data.pin, account["pin_hash"])
 
    new_balance    = float(account["balance"]) + data.amount
    transaction_id = generate_transaction_id()
 
    execute_transaction([
        (
            "UPDATE accounts SET balance = %s WHERE account_number = %s",
            (new_balance, data.account_number),
        ),
        (
            """INSERT INTO transactions
               (transaction_id, account_number, transaction_type,
                amount, balance_after, description)
               VALUES (%s,%s,'DEPOSIT',%s,%s,%s)""",
            (transaction_id, data.account_number, data.amount,
             new_balance, data.description),
        ),
    ])
 
    return _get_txn(transaction_id)
 
 
# ── Withdraw ───────────────────────────────────────────────────────────────────
 
@router.post(
    "/withdraw",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Withdraw money from an account",
)
def withdraw(data: WithdrawRequest):
    account = _get_active_account(data.account_number)
    _verify(data.pin, account["pin_hash"])
 
    current_balance = float(account["balance"])
    if data.amount > current_balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient balance. Available: ₹{current_balance:.2f}",
        )
 
    # Minimum balance rule for Savings accounts
    if account["account_type"] == "Savings" and current_balance < data.amount:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient Amount to withdraw requested",
        )
 
    new_balance    = current_balance - data.amount
    transaction_id = generate_transaction_id()
 
    execute_transaction([
        (
            "UPDATE accounts SET balance = %s WHERE account_number = %s",
            (new_balance, data.account_number),
        ),
        (
            """INSERT INTO transactions
               (transaction_id, account_number, transaction_type,
                amount, balance_after, description)
               VALUES (%s,%s,'WITHDRAWAL',%s,%s,%s)""",
            (transaction_id, data.account_number, data.amount,
             new_balance, data.description),
        ),
    ])
 
    return _get_txn(transaction_id)
 
 
# ── Transfer ───────────────────────────────────────────────────────────────────
 
@router.post(
    "/transfer",
    response_model=TransactionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Transfer money between two accounts",
)
def transfer(data: TransferRequest):
    if data.from_account == data.to_account:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot transfer to the same account.",
        )
 
    sender   = _get_active_account(data.from_account)
    receiver = _get_active_account(data.to_account)
    _verify(data.pin, sender["pin_hash"])
 
    sender_balance = float(sender["balance"])
    if data.amount > sender_balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Insufficient balance. Available: ₹{sender_balance:.2f}",
        )
 
    sender_new   = sender_balance - data.amount
    receiver_new = float(receiver["balance"]) + data.amount
    txn_out_id   = generate_transaction_id()
    txn_in_id    = generate_transaction_id()
 
    execute_transaction([
        (
            "UPDATE accounts SET balance = %s WHERE account_number = %s",
            (sender_new, data.from_account),
        ),
        (
            "UPDATE accounts SET balance = %s WHERE account_number = %s",
            (receiver_new, data.to_account),
        ),
        (
            """INSERT INTO transactions
               (transaction_id, account_number, transaction_type,
                amount, balance_after, related_account, description)
               VALUES (%s,%s,'TRANSFER_OUT',%s,%s,%s,%s)""",
            (txn_out_id, data.from_account, data.amount,
             sender_new, data.to_account, data.description),
        ),
        (
            """INSERT INTO transactions
               (transaction_id, account_number, transaction_type,
                amount, balance_after, related_account, description)
               VALUES (%s,%s,'TRANSFER_IN',%s,%s,%s,%s)""",
            (txn_in_id, data.to_account, data.amount,
             receiver_new, data.from_account, data.description),
        ),
    ])
 
    return _get_txn(txn_out_id)
 
 
# ── Transaction History ────────────────────────────────────────────────────────
 
@router.get(
    "/{account_number}",
    response_model=List[TransactionResponse],
    summary="Get transaction history for an account",
)
def get_history(
    account_number: str,
    limit:          int = Query(default=20, ge=1, le=100),
    offset:         int = Query(default=0,  ge=0),
    txn_type:       Optional[str] = Query(
        default=None,
        description="Filter by type: DEPOSIT | WITHDRAWAL | TRANSFER_IN | TRANSFER_OUT",
    ),
):
    _get_active_account(account_number)   # existence guard
 
    base   = "SELECT * FROM transactions WHERE account_number = %s"
    params = [account_number]
 
    if txn_type:
        base   += " AND transaction_type = %s"
        params.append(txn_type.upper())
 
    base   += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
    params += [limit, offset]
 
    return fetch_all(base, tuple(params))
 
 
# ── Private helpers ────────────────────────────────────────────────────────────
 
def _get_active_account(account_number: str) -> dict:
    from database import fetch_one as _fetch
    account = _fetch(
        "SELECT * FROM accounts WHERE account_number = %s", (account_number,)
    )
    if not account:
        raise HTTPException(status_code=404, detail=f"Account {account_number} not found.")
    if not account["is_active"]:
        raise HTTPException(status_code=410, detail=f"Account {account_number} is deactivated.")
    return account
 
 
def _verify(plain_pin: str, hashed_pin: str):
    if not verify_pin(plain_pin, hashed_pin):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect PIN.",
        )
 
 
def _get_txn(txn_id: str) -> dict:
    return fetch_one(
        "SELECT * FROM transactions WHERE transaction_id = %s", (txn_id,)
    )
 