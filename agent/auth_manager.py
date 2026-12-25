import hashlib
import json
from datetime import datetime
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
USERS_FILE = DATA_DIR / "users.json"


def _ensure_users_file():
    """Create data/ and users.json if they don't exist yet."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text("{}", encoding="utf-8")


def _hash_password(password: str) -> str:
    """Hash passwords using SHA-256 so plain text passwords are never saved."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def load_users() -> dict:
    """Load all registered user records from data/users.json."""
    _ensure_users_file()
    try:
        return json.loads(USERS_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def register_user(username: str, password: str, confirm_password: str) -> tuple[bool, str]:
    """Validate and register a new user account."""
    clean_user = username.strip().lower()
    if not clean_user or not password:
        return False, "Username and password are required."
    if len(clean_user) < 3:
        return False, "Username must be at least 3 characters."
    if len(password) < 4:
        return False, "Password must be at least 4 characters."
    if password != confirm_password:
        return False, "Passwords do not match."

    users = load_users()
    if clean_user in users:
        return False, "Username already exists. Please Sign In."

    users[clean_user] = {
        "password_hash": _hash_password(password),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")
    return True, f"Account '{clean_user}' created! You are now signed in."


def authenticate_user(username: str, password: str) -> tuple[bool, str]:
    """Verify username and password against saved accounts."""
    clean_user = username.strip().lower()
    if not clean_user or not password:
        return False, "Please enter both username and password."

    users = load_users()
    record = users.get(clean_user)
    if not record:
        return False, "Account not found. Please Sign Up first."
    if record["password_hash"] != _hash_password(password):
        return False, "Incorrect password."

    return True, f"Welcome back, {clean_user}!"
