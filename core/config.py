import os
import json
from pathlib import Path

# Base Paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = PROJECT_ROOT / "core"
MODULES_DIR = PROJECT_ROOT / "modules"
DATA_DIR = PROJECT_ROOT / "data"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
TAILORED_CVS_DIR = DATA_DIR / "tailored_cvs"

DATA_DIR.mkdir(parents=True, exist_ok=True)
SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
TAILORED_CVS_DIR.mkdir(parents=True, exist_ok=True)

PROFILE_PATH = CORE_DIR / "candidate_profile.json"
PROFILE_EXAMPLE_PATH = CORE_DIR / "candidate_profile.example.json"
HISTORY_FILE = DATA_DIR / "applications_history.json"
ENV_FILE = PROJECT_ROOT / ".env"

def load_env():
    """Simple parser for .env file without requiring external dotenv package."""
    env_vars = {}
    if ENV_FILE.exists():
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env_vars[k.strip()] = v.strip().strip('"').strip("'")
    return env_vars

ENV = load_env()

def get_candidate_profile():
    """Load candidate details from candidate_profile.json, falling back to example template if absent."""
    target_path = PROFILE_PATH if PROFILE_PATH.exists() else PROFILE_EXAMPLE_PATH
    if not target_path.exists():
        raise FileNotFoundError(f"Candidate profile not found at {PROFILE_PATH} or {PROFILE_EXAMPLE_PATH}")
    with open(target_path, "r", encoding="utf-8") as f:
        return json.load(f)

# SMTP & IMAP Credentials
SMTP_HOST = os.environ.get("SMTP_HOST", ENV.get("SMTP_HOST", "smtp.gmail.com"))
SMTP_PORT = int(os.environ.get("SMTP_PORT", ENV.get("SMTP_PORT", "587")))
IMAP_HOST = os.environ.get("IMAP_HOST", ENV.get("IMAP_HOST", "imap.gmail.com"))
IMAP_PORT = int(os.environ.get("IMAP_PORT", ENV.get("IMAP_PORT", "993")))

SENDER_EMAIL = os.environ.get("SENDER_EMAIL", ENV.get("SENDER_EMAIL", "your_email@example.com"))
EMAIL_APP_PASSWORD = os.environ.get("EMAIL_APP_PASSWORD", ENV.get("EMAIL_APP_PASSWORD", ""))

# Base Resume Path
profile_data = {}
try:
    profile_data = get_candidate_profile()
except Exception:
    pass

CV_FILENAME = profile_data.get("cv_file", "candidate_cv.pdf")
CV_PATH = PROJECT_ROOT / CV_FILENAME

def check_profile_configured() -> tuple[bool, str]:
    """Checks if candidate profile is properly configured by the user."""
    if not PROFILE_PATH.exists():
        return False, "Candidate profile (core/candidate_profile.json) is missing. Please share your CV or create your profile from core/candidate_profile.example.json."
    try:
        data = get_candidate_profile()
        email = data.get("personal", {}).get("email", "")
        if "example.com" in email or not email:
            return False, "Profile contains default placeholder data. Please update core/candidate_profile.json with your real info or share your CV."
    except Exception as e:
        return False, f"Could not read profile: {e}"
    return True, "Configured"
