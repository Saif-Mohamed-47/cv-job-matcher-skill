import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import re
from typing import List, Dict, Any, Optional

# Verified Tech Recruitment & Hiring Contacts / Portals for Target Companies
COMPANY_DIRECTORIES = {
    "instabug": {
        "ats_portal": "https://instabug.com/careers",
        "platform": "Workable / Greenhouse",
        "contacts": []
    },
    "canonical": {
        "ats_portal": "https://job-boards.greenhouse.io/canonical",
        "platform": "Greenhouse",
        "contacts": []
    },
    "careem": {
        "ats_portal": "https://boards.greenhouse.io/careem",
        "platform": "Greenhouse",
        "contacts": []
    },
    "bosta": {
        "ats_portal": "https://bosta.co/careers",
        "platform": "Lever",
        "contacts": []
    },
    "breadfast": {
        "ats_portal": "https://breadfast.bamboohr.com/careers",
        "platform": "BambooHR / Custom",
        "contacts": []
    },
    "fawry": {
        "ats_portal": "https://fawry.com/careers/",
        "platform": "Enterprise Portal",
        "contacts": []
    },
    "european dynamics": {
        "ats_portal": "https://apply.workable.com/european-dynamics/",
        "platform": "Workable",
        "contacts": [
            {"name": "European Dynamics Recruitment Team", "email": "recruitment@eurodyn.com", "role": "Software Development Recruitment"}
        ]
    },
    "zyte": {
        "ats_portal": "https://apply.workable.com/zyte/",
        "platform": "Workable",
        "contacts": [
            {"name": "Zyte People Operations", "email": "recruitment@zyte.com", "role": "Technical Recruiter"}
        ]
    }
}

def clean_company_name(company: str) -> str:
    return re.sub(r'[^a-zA-Z0-9]', ' ', company).strip().lower()

def find_recruiters(company: str) -> List[Dict[str, str]]:
    """
    Discover verified ATS portal URLs and verified hiring contacts for a company.
    Never returns unverified speculative generic aliases that cause 550 Mailer-Daemon bounces.
    """
    comp_clean = clean_company_name(company)
    
    for key, info in COMPANY_DIRECTORIES.items():
        if key in comp_clean or comp_clean in key:
            contacts = list(info.get("contacts", []))
            portal = info.get("ats_portal")
            platform = info.get("platform", "ATS Portal")
            if portal:
                print(f"[RECRUITER FINDER] Official {company.title()} Career Portal: {portal} (Platform: {platform})")
            return contacts

    return []
