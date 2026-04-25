import random
import string
from datetime import datetime
import bcrypt
 
 
# ── ID generators ──────────────────────────────────────────────────────────────
 
def generate_account_number() -> str:
    """ACC + zero-padded 9-digit random number → ACC000000001 style."""
    num = random.randint(100_000_000, 999_999_999)
    return f"ACC{num}"
 
 
def generate_transaction_id() -> str:
    """TXN + YYYYMMDD + 6 random digits → TXN202406011234567."""
    today = datetime.now().strftime("%Y%m%d")
    suffix = "".join(random.choices(string.digits, k=6))
    return f"TXN{today}{suffix}"
 
 
# ── PIN helpers ────────────────────────────────────────────────────────────────
 
def hash_pin(pin: str) -> str:
    """Hash a PIN using bcrypt directly (compatible with bcrypt 5.x)."""
    pin_bytes = pin.encode("utf-8")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pin_bytes, salt).decode("utf-8")
 
 
def verify_pin(plain_pin: str, hashed_pin: str) -> bool:
    """Verify a plain PIN against a bcrypt hash."""
    return bcrypt.checkpw(
        plain_pin.encode("utf-8"),
        hashed_pin.encode("utf-8")
    )
 