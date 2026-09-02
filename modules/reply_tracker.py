import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass

import imaplib
import email
from email.header import decode_header
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

from core.config import IMAP_HOST, IMAP_PORT, SENDER_EMAIL, EMAIL_APP_PASSWORD
from core.history import load_history, update_application_reply

class ReplyTracker:
    def __init__(self):
        self.sender_email = SENDER_EMAIL
        self.app_password = EMAIL_APP_PASSWORD
        self.imap_host = IMAP_HOST
        self.imap_port = IMAP_PORT

    def _clean_header(self, raw_header: str) -> str:
        """Decode MIME email headers cleanly."""
        if not raw_header:
            return ""
        decoded_parts = decode_header(raw_header)
        text = ""
        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                try:
                    text += part.decode(encoding or "utf-8", errors="ignore")
                except Exception:
                    text += part.decode("latin1", errors="ignore")
            else:
                text += str(part)
        return text

    def _classify_reply(self, subject: str, sender: str, body: str) -> Dict[str, Any]:
        """Classify incoming recruitment email by status category and sentiment."""
        combined_text = f"{subject} {body}".lower()

        # Category 1: Interview Invitation / Next Steps (Top Priority)
        interview_signals = [
            "interview", "schedule a call", "schedule an interview", "invitation to interview",
            "next steps", "phone screen", "technical discussion", "chat with our team",
            "calendly.com", "calendar invitation", "video call"
        ]
        if any(sig in combined_text for sig in interview_signals) and not any(r in combined_text for r in ["not moving forward", "unfortunately"]):
            return {
                "category": "INTERVIEW",
                "badge": "[INTERVIEW INVITATION]",
                "summary": "The recruiter or team invited you to schedule a discussion or interview!"
            }

        # Category 2: Assessment / Action Required
        assessment_signals = [
            "coding assessment", "technical assessment", "hackerank", "codility", "take-home test",
            "skills challenge", "complete the following questionnaire", "action required"
        ]
        if any(sig in combined_text for sig in assessment_signals):
            return {
                "category": "ACTION_REQUIRED",
                "badge": "[ASSESSMENT REQUIRED]",
                "summary": "A technical assessment or questionnaire has been assigned."
            }

        # Category 3: Rejection
        rejection_signals = [
            "unfortunately", "not moving forward", "pursue other candidates", "decided to move forward with other",
            "regret to inform", "not selected", "we have filled the position", "other applicants whose skills",
            "high volume of applications"
        ]
        if any(sig in combined_text for sig in rejection_signals):
            return {
                "category": "REJECTED",
                "badge": "[NOT MOVING FORWARD]",
                "summary": "Application closed / not selected for this specific opening."
            }

        # Category 4: Application Received / Under Review
        received_signals = [
            "thank you for applying", "application received", "received your application",
            "we received your resume", "reviewing your application", "application submitted"
        ]
        if any(sig in combined_text for sig in received_signals):
            return {
                "category": "RECEIVED",
                "badge": "[APPLICATION RECEIVED]",
                "summary": "Application acknowledged and currently under review by hiring team."
            }

        return {
            "category": "GENERAL_UPDATE",
            "badge": "[RECRUITMENT UPDATE]",
            "summary": "Recruiter message regarding job application."
        }

    def check_inbox(self, days_back: int = 14) -> List[Dict[str, Any]]:
        """Connect to IMAP server, scan recent emails, classify replies, and update tracking DB."""
        print(f"\n=======================================================")
        print(f"[REPLY TRACKER] Connecting to {self.imap_host}...")
        print(f"[REPLY TRACKER] Account: {self.sender_email}")
        print(f"=======================================================")

        if not self.app_password:
            print("[REPLY TRACKER WARNING] EMAIL_APP_PASSWORD is not set in .env file.")
            print("[REPLY TRACKER INFO] Set EMAIL_APP_PASSWORD in .env or run with stored application history.")
            return self._get_cached_replies()

        found_replies = []
        try:
            mail = imaplib.IMAP4_SSL(self.imap_host, self.imap_port)
            mail.login(self.sender_email, self.app_password)
            mail.select("INBOX")

            # Search since date
            since_date = (datetime.now() - timedelta(days=days_back)).strftime("%d-%b-%Y")
            status, messages = mail.search(None, f'(SINCE "{since_date}")')

            if status != "OK" or not messages[0]:
                print("[REPLY TRACKER] No messages found in the selected timeframe.")
                mail.logout()
                return []

            msg_ids = messages[0].split()
            print(f"[REPLY TRACKER] Scanning {len(msg_ids)} recent messages...")

            for m_id in reversed(msg_ids[-50:]): # Check up to 50 latest messages
                res, data = mail.fetch(m_id, "(RFC822)")
                if res != "OK":
                    continue

                raw_email = data[0][1]
                msg = email.message_from_bytes(raw_email)

                subject = self._clean_header(msg.get("Subject", ""))
                sender = self._clean_header(msg.get("From", ""))
                date_str = msg.get("Date", "")

                # Check if email is from job/ATS systems or recruiters
                ats_domains = ["workable.com", "greenhouse.io", "lever.co", "ashbyhq.com", "teamtailor.com", "smartrecruiters.com", "bamboohr.com", "recruiter", "careers", "talent", "jobs", "hiring"]
                keywords = ["application", "interview", "candidate", "applied", "position", "status", "review", "offer", "assessment", "developer", "engineer"]

                is_recruitment = (
                    any(domain in sender.lower() for domain in ats_domains) or
                    any(kw in subject.lower() for kw in keywords)
                )

                if not is_recruitment:
                    continue

                # Extract body
                body_text = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        content_type = part.get_content_type()
                        if content_type == "text/plain":
                            try:
                                body_text = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                                break
                            except Exception:
                                pass
                else:
                    try:
                        body_text = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
                    except Exception:
                        pass

                classification = self._classify_reply(subject, sender, body_text[:1000])

                reply_record = {
                    "sender": sender,
                    "subject": subject,
                    "date": date_str,
                    "category": classification["category"],
                    "badge": classification["badge"],
                    "summary": classification["summary"],
                    "snippet": body_text.strip()[:200]
                }

                found_replies.append(reply_record)
                
                # Update in application history matching by sender or subject
                update_application_reply(sender, reply_record)

            mail.logout()
            print(f"[REPLY TRACKER] [SUCCESS] Found {len(found_replies)} recruitment replies.")
            return found_replies

        except Exception as e:
            print(f"[REPLY TRACKER ERROR] Failed to connect/fetch emails: {e}")
            return self._get_cached_replies()

    def _get_cached_replies(self) -> List[Dict[str, Any]]:
        """Return replies recorded in applications_history.json."""
        history = load_history()
        all_replies = []
        for app in history:
            for rep in app.get("replies", []):
                all_replies.append({
                    "company": app.get("company"),
                    "role": app.get("role"),
                    **rep
                })
        return all_replies

    def display_report(self, replies: Optional[List[Dict[str, Any]]] = None):
        """Print structured status table of replies to terminal."""
        if replies is None:
            replies = self.check_inbox()

        print("\n" + "="*70)
        print("           RECRUITMENT INBOX & REPLIES DASHBOARD")
        print("="*70)

        if not replies:
            print(" No new recruitment replies detected. All applications pending review.")
            print("="*70)
            return

        for idx, rep in enumerate(replies, 1):
            print(f"\n[{idx}] {rep.get('badge', 'REPLY')} | Date: {rep.get('date', 'Recent')}")
            print(f"    From: {rep.get('sender')}")
            print(f"    Subject: {rep.get('subject')}")
            print(f"    Summary: {rep.get('summary')}")
            if rep.get('snippet'):
                print(f"    Snippet: \"{rep.get('snippet')[:120]}...\"")
            print("-" * 70)

if __name__ == "__main__":
    tracker = ReplyTracker()
    tracker.display_report()
