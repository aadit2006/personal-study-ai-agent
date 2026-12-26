import hashlib
import json
import os
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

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


# ---------------------------------------------------------------------------
# GOOGLE OAUTH 2.0 AUTHENTICATION
# ---------------------------------------------------------------------------
def get_google_oauth_config() -> tuple[str, str, str]:
    """Read Google OAuth credentials from .env if configured."""
    load_dotenv(override=True)
    client_id = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET", "").strip()
    redirect_uri = os.getenv("GOOGLE_REDIRECT_URI", "http://localhost:8501").strip()
    return client_id, client_secret, redirect_uri


def get_google_auth_url() -> str | None:
    """Build the Google OAuth 2.0 authorization URL, or return None if not configured."""
    client_id, client_secret, redirect_uri = get_google_oauth_config()
    if not client_id or not client_secret:
        return None

    params = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "select_account",
        }
    )
    return f"https://accounts.google.com/o/oauth2/v2/auth?{params}"


def complete_google_oauth(code: str) -> tuple[bool, str, str | None]:
    """Exchange a Google OAuth authorization code for the user's email and register/sign them in."""
    client_id, client_secret, redirect_uri = get_google_oauth_config()
    if not client_id or not client_secret:
        return False, "Google OAuth is not configured in .env.", None

    try:
        token_data = urllib.parse.urlencode(
            {
                "code": code,
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            }
        ).encode("utf-8")
        req = urllib.request.Request("https://oauth2.googleapis.com/token", data=token_data, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            tokens = json.loads(resp.read().decode("utf-8"))

        access_token = tokens.get("access_token")
        if not access_token:
            return False, "Failed to obtain Google access token.", None

        info_req = urllib.request.Request(
            "https://www.googleapis.com/oauth2/v2/userinfo",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        with urllib.request.urlopen(info_req, timeout=10) as resp:
            profile = json.loads(resp.read().decode("utf-8"))

        email = profile.get("email", "").strip().lower()
        if not email:
            return False, "Google account did not return an email.", None

        users = load_users()
        if email not in users:
            users[email] = {
                "auth_provider": "google",
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            USERS_FILE.write_text(json.dumps(users, indent=2), encoding="utf-8")

        return True, f"Signed in with Google as '{email}'.", email
    except Exception as exc:
        return False, f"Google authentication failed: {exc}", None
