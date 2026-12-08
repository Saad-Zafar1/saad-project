import hashlib
import hmac
import secrets

ROUNDS = 480_000


def password_hash(password: str) -> str:
    salt = secrets.token_hex(16)
    return f"{salt}.{_derive(password, salt)}"


def _derive(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), ROUNDS).hex()


def matches(password: str, stored: str) -> bool:
    salt, expected = stored.split(".", 1)
    return hmac.compare_digest(_derive(password, salt), expected)


def session_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
