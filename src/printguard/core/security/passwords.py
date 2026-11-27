"""Password hashing utilities using bcrypt directly.

Uses bcrypt library directly instead of passlib for Python 3.13+ compatibility.
"""
import bcrypt


def hash_password(password: str) -> str:
    """Hash a plain-text password."""
    password_bytes = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(plain: str, hashed: str) -> bool:
    """Verify a plain-text password against its hash."""
    try:
        plain_bytes = plain.encode('utf-8')
        hashed_bytes = hashed.encode('utf-8')
        return bcrypt.checkpw(plain_bytes, hashed_bytes)
    except Exception:
        return False
