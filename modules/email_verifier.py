import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import re
import dns.resolver
from typing import Tuple, Optional

# Known blocked generic aliases for enterprise companies that disable email intake
KNOWN_DISABLED_ALIASES = [
    "careers@canonical.com",
    "jobs@canonical.com",
    "recruitment@canonical.com",
    "careers@google.com",
    "jobs@google.com",
    "jobs@apple.com",
    "careers@microsoft.com"
]

def check_domain_has_mx(domain: str) -> bool:
    """Check if domain has active MX records."""
    try:
        answers = dns.resolver.resolve(domain, 'MX')
        return len(answers) > 0
    except Exception:
        return False

def is_valid_email_structure(email: str) -> bool:
    """Validate RFC 5322 regex email format."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))

def verify_email_address(email: str) -> Tuple[bool, str]:
    """
    Comprehensive validation to prevent 550 Mailer-Daemon bounces:
    1. Syntax structure validation.
    2. Known blocked enterprise alias blacklist check.
    3. Live DNS MX exchanger validation.
    """
    if not email or not is_valid_email_structure(email):
        return False, "Invalid email address format."

    clean_email = email.lower().strip()

    if clean_email in KNOWN_DISABLED_ALIASES:
        return False, f"Address {clean_email} is a known disabled enterprise alias. Applications must use their official ATS portal."

    domain = clean_email.split("@")[1]
    if not check_domain_has_mx(domain):
        return False, f"Domain @{domain} has no active mail exchange (MX) servers."

    return True, "Valid and active mail exchanger verified."

if __name__ == "__main__":
    tests = [
        "careers@canonical.com",
        "candidate@example.com",
        "talent@careem.com",
        "recruitment@eurodyn.com",
        "fake@nonexistentdomain123984.com"
    ]
    for t in tests:
        v, msg = verify_email_address(t)
        print(f"[{'PASS' if v else 'FAIL'}] {t} -> {msg}")
