import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import re
import socket
import smtplib
import dns.resolver
from typing import Tuple

# Known blocked generic aliases for tech enterprises that disable cold inbox intake
KNOWN_DISABLED_ALIASES = {
    "careers@canonical.com",
    "jobs@canonical.com",
    "recruitment@canonical.com",
    "careers@google.com",
    "jobs@google.com",
    "jobs@apple.com",
    "careers@microsoft.com",
    "people@instabug.com",
    "careers@instabug.com",
    "jobs@instabug.com",
    "careers@bosta.co",
    "people@bosta.co",
    "careers@breadfast.com",
    "jobs@breadfast.com",
    "careers@fawry.com",
    "jobs@fawry.com",
    "talent@careem.com",
    "careers@careem.com",
    "careers@talabat.com",
    "careers@maxab.io",
    "careers@trella.app"
}

GENERIC_ROLE_PREFIXES = {
    "careers@", "jobs@", "people@", "hr@", "recruitment@", "talent@", "info@", "contact@", "hiring@"
}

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

def verify_email_address(email: str, allow_speculative_alias: bool = False) -> Tuple[bool, str]:
    """
    Strict Anti-Bounce Email Verification:
    1. Validates RFC regex syntax.
    2. Blocks known disabled enterprise aliases that reject incoming mail (Mailer-Daemon 550).
    3. Blocks speculative generic role-based aliases (careers@, people@, jobs@) unless verified.
    4. Validates live DNS MX exchange servers.
    """
    if not email or not is_valid_email_structure(email):
        return False, "Invalid email address format."

    clean_email = email.lower().strip()

    # 1. Check strict blacklist
    if clean_email in KNOWN_DISABLED_ALIASES:
        return False, f"Address {clean_email} is a known disabled enterprise alias. Applications MUST be submitted via their official ATS portal."

    # 2. Check speculative generic alias rule
    prefix = clean_email.split("@")[0] + "@"
    if prefix in GENERIC_ROLE_PREFIXES and not allow_speculative_alias:
        domain = clean_email.split("@")[1]
        # Allow only verified personal/freelance or specific whitelisted domains
        if domain not in {"eurodyn.com", "zyte.com"}:
            return False, f"Speculative alias '{prefix}{domain}' is blocked. Enterprise domains disable generic inboxes. Please use direct ATS portal or a named recruiter email (e.g. name@domain)."

    # 3. Check DNS MX servers
    domain = clean_email.split("@")[1]
    if not check_domain_has_mx(domain):
        return False, f"Domain @{domain} has no active mail exchange (MX) servers."

    return True, "Valid and deliverable recipient verified."
