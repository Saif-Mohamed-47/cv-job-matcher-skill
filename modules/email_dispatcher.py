import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, Dict, Any

from core.config import (
    SENDER_EMAIL,
    EMAIL_APP_PASSWORD,
    SMTP_HOST,
    SMTP_PORT,
    CV_PATH,
    get_candidate_profile
)
from core.history import add_application
from modules.email_verifier import verify_email_address

class EmailDispatcher:
    def __init__(self):
        self.profile = get_candidate_profile()
        self.personal = self.profile.get("personal", {})
        self.career = self.profile.get("career", {})
        self.sender_email = SENDER_EMAIL
        self.app_password = EMAIL_APP_PASSWORD
        self.smtp_host = SMTP_HOST
        self.smtp_port = SMTP_PORT

    def generate_email_body(self, company: str, role: str, custom_pitch: Optional[str] = None) -> str:
        name = self.personal.get("full_name", "Candidate Name")
        phone = self.personal.get("phone", "+1-555-0199")
        linkedin = self.personal.get("linkedin", "https://www.linkedin.com/in/your-profile")
        github = self.personal.get("github", "https://github.com/your-username")
        summary = self.profile.get("summary", "")

        pitch = custom_pitch or (
            f"I am writing to express my strong interest in the {role} position at {company}. "
            f"With a dedicated background in Python engineering, autonomous AI agent architecture (Model Context Protocol - MCP), "
            f"and machine learning pipelines (PyTorch, FastAPI), I am eager to contribute immediately to your technical initiatives."
        )

        body = f"""Dear Hiring Team at {company},

{pitch}

Key Qualifications & Technical Highlights:
• Core Stack: Python, C++, PyTorch, TensorFlow, Scikit-Learn, FastAPI, Playwright, Docker, Git.
• Specialization: Autonomous Agents (MCP Protocol), LLM Workflows, High-throughput Data Pipelines, ML Model Deployment.
• Academic Background: B.Sc. in AI Engineering (2022–2027), Faculty of Computers and Informatics.
• Availability: Immediate engagement for remote contractor or full-time roles with full timezone flexibility (UTC+2 / EMEA / US overlap).

My complete resume is attached to this email ({CV_PATH.name}) for your review.

You can also explore my technical repositories and professional profile here:
• GitHub: {github}
• LinkedIn: {linkedin}

Thank you for your time and consideration. I welcome the opportunity to discuss how my skill set aligns with {company}'s goals.

Best regards,

{name}
AI & Python Engineer
Email: {self.sender_email}
Phone: {phone}
Location: {self.personal.get('location', 'Ismailia, Egypt')}
"""
        return body

    def send_application(
        self,
        recipient_email: str,
        company: str,
        role: str,
        custom_pitch: Optional[str] = None,
        cv_path: Optional[str] = None,
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """Verify deliverability and dispatch application with CV attached via SMTP."""
        print(f"\n=======================================================")
        print(f"[EMAIL DISPATCHER] To: {recipient_email}")
        print(f"[EMAIL DISPATCHER] Company: {company} | Role: {role}")
        print(f"[EMAIL DISPATCHER] Mode: {'DRY RUN (Preview only)' if dry_run else 'LIVE SMTP DISPATCH'}")
        print(f"=======================================================")

        # 1. Deliverability & Blacklist Verification
        is_valid, reason = verify_email_address(recipient_email)
        if not is_valid:
            print(f"[EMAIL DISPATCHER] ❌ BLOCKED: {recipient_email} - {reason}")
            return {
                "success": False,
                "recipient": recipient_email,
                "message": f"Deliverability check failed: {reason}"
            }

        # 2. Check CV file
        if not CV_PATH.exists():
            raise FileNotFoundError(f"CV PDF file not found at {CV_PATH}")

        name = self.personal.get("full_name", "Candidate Name")
        subject = f"Application: {role} - {name} (AI & Python Engineer)"
        body_text = self.generate_email_body(company, role, custom_pitch)

        if dry_run:
            print(f"[EMAIL DISPATCHER] Subject: {subject}")
            print(f"[EMAIL DISPATCHER] Attachment: {CV_PATH.name}")
            print(f"[EMAIL DISPATCHER] Dry-run preview generated successfully.")
            return {
                "success": True,
                "dry_run": True,
                "subject": subject,
                "body": body_text
            }

        if not self.sender_email or not self.app_password:
            raise ValueError(
                "Missing sender credentials. Please configure SENDER_EMAIL and EMAIL_APP_PASSWORD in your .env file."
            )

        # 3. Construct MIME message
        msg = MIMEMultipart()
        msg["From"] = f"{name} <{self.sender_email}>"
        msg["To"] = recipient_email
        msg["Subject"] = subject
        msg["Reply-To"] = self.sender_email

        msg.attach(MIMEText(body_text, "plain", "utf-8"))

        with open(CV_PATH, "rb") as f:
            part = MIMEBase("application", "pdf")
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={CV_PATH.name}"
            )
            msg.attach(part)

        # 4. Connect and send via SMTP
        try:
            print(f"[EMAIL DISPATCHER] Connecting to SMTP server {self.smtp_host}:{self.smtp_port}...")
            server = smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=20)
            server.starttls()
            server.login(self.sender_email, self.app_password)
            server.send_message(msg)
            server.quit()

            print(f"[EMAIL DISPATCHER] ✅ Email successfully dispatched to {recipient_email}!")
            add_application(
                company=company,
                role=role,
                target=recipient_email,
                method="EMAIL_SMTP",
                status="SENT_PENDING_REPLY"
            )

            return {
                "success": True,
                "recipient": recipient_email,
                "message": f"Email successfully sent to {recipient_email}"
            }

        except Exception as e:
            print(f"[EMAIL DISPATCHER ERROR] Failed to send email: {e}")
            return {
                "success": False,
                "recipient": recipient_email,
                "message": str(e)
            }

if __name__ == "__main__":
    dispatcher = EmailDispatcher()
    dispatcher.send_application(
        recipient_email="candidate@example.com",
        company="Target Tech",
        role="AI Engineer",
        dry_run=True
    )
