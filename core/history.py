import json
import uuid
from datetime import datetime
from core.config import HISTORY_FILE

def load_history():
    """Load application history from JSON file."""
    if not HISTORY_FILE.exists():
        return []
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def save_history(history):
    """Save application history list to JSON file."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)

def add_application(company, role, target, method, status="SUBMITTED", screenshots=None, notes=""):
    """Record a new application in history."""
    history = load_history()
    entry = {
        "id": str(uuid.uuid4())[:8],
        "company": company,
        "role": role,
        "target": target, # URL or Email
        "method": method, # ATS_WORKABLE, ATS_GREENHOUSE, EMAIL_SMTP, etc.
        "status": status, # SUBMITTED, CONFIRMED, INTERVIEW, REJECTED, etc.
        "applied_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "screenshots": screenshots or [],
        "replies": [],
        "notes": notes
    }
    history.append(entry)
    save_history(history)
    return entry

def update_application_reply(company_or_id, reply_data):
    """Append a new incoming reply to a matching company/application."""
    history = load_history()
    matched = False
    for app in history:
        if app["id"] == company_or_id or app["company"].lower() in company_or_id.lower() or company_or_id.lower() in app["company"].lower():
            if "replies" not in app:
                app["replies"] = []
            app["replies"].append(reply_data)
            if reply_data.get("category") == "INTERVIEW":
                app["status"] = "INTERVIEW_INVITED"
            elif reply_data.get("category") == "REJECTED":
                app["status"] = "REJECTED"
            elif reply_data.get("category") == "ACTION_REQUIRED":
                app["status"] = "ACTION_REQUIRED"
            matched = True
            break
    if matched:
        save_history(history)
    return matched
