import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    except Exception:
        pass

import argparse
import asyncio
from core.config import get_candidate_profile, CV_PATH, SENDER_EMAIL, EMAIL_APP_PASSWORD, TAILORED_CVS_DIR
from core.history import load_history
from modules.job_finder import search_live_jobs
from modules.recruiter_finder import find_recruiters
from modules.job_evaluator import JobEvaluator
from modules.cv_tailorer import CVTailorer
from modules.ats_applier import ATSAutoApplier
from modules.email_dispatcher import EmailDispatcher
from modules.reply_tracker import ReplyTracker

def display_banner():
    print(r"""
========================================================================
   ____                                   _     ___  
  / ___|  __ _ _   _ _   _  __ _   __| |   / _ \ _ _ 
  \___ \ / _` | | | | | | |/ _` | / _` |  / /_\ | | |
   ___) | (_| | |_| | |_| | (_| | | (_| | |  _  | | |
  |____/ \__,_|\__, |\__, |\__,_|  \__,_| |_| |_|_|_|
               |___/ |___/                           
      SAYYAD AI (صَيّاد) - Autonomous Career Agent & ATS Engine      
========================================================================
    """)

def run_search(keywords=None, limit=10):
    print(f"\n[JOB FINDER] Searching real remote job boards for AI / Python / ML roles...")
    jobs = search_live_jobs(keywords=keywords, limit=limit)
    if not jobs:
        print("[JOB FINDER] No matching open jobs found at this moment.")
        return []

    print(f"\nFound {len(jobs)} Verified Live Job Openings:")
    print("-" * 75)
    for idx, j in enumerate(jobs, 1):
        print(f"[{idx}] {j['title']} @ {j['company']}")
        print(f"    Source: {j['source']} | Location: {j['location']} | Date: {j['published_at']}")
        print(f"    Apply URL: {j['url']}")
        if j.get('description'):
            print(f"    Details: {j['description'][:140]}...")
        print("-" * 75)
    return jobs

def run_evaluate(url=None, text=None, company="Target Company", role="AI / Python Engineer"):
    evaluator = JobEvaluator()
    if url:
        print(f"\n[JOB EVALUATOR] Fetching and evaluating job from: {url}")
        job_text = evaluator.fetch_job_text_from_url(url)
    elif text:
        print(f"\n[JOB EVALUATOR] Evaluating provided job description text...")
        job_text = text
    else:
        print("[JOB EVALUATOR] Please provide either --url or --text to evaluate.")
        return None

    result = evaluator.evaluate(job_text, url=url or "", company=company, role=role)
    print(result["report_text"])
    return result

def run_tailor(url=None, text=None, company="Target Company", role="AI / Python Engineer"):
    eval_result = run_evaluate(url=url, text=text, company=company, role=role)
    print(f"\n[CV TAILORER] Generating dynamic ATS-optimized PDF resume for {role} @ {company}...")
    tailorer = CVTailorer()
    pdf_path = asyncio.run(tailorer.generate_pdf(company=company, role=role, eval_result=eval_result, headless=True))
    cover_letter = tailorer.generate_cover_letter(company=company, role=role, eval_result=eval_result)
    
    print(f"\n[CV TAILORER] Success! Generated files:")
    print(f"   * Tailored PDF: {pdf_path}")
    print(f"   * Cover Letter: {TAILORED_CVS_DIR / f'{company}_{role}_Cover_Letter.txt'}")
    return pdf_path

def run_find_recruiters(company):
    print(f"\n[RECRUITER FINDER] Discovering hiring decision makers for: {company}...")
    contacts = find_recruiters(company)
    print(f"\nFound {len(contacts)} Recruitment & Hiring Contacts:")
    print("-" * 75)
    for idx, c in enumerate(contacts, 1):
        print(f"[{idx}] {c['name']} ({c['role']})")
        print(f"    Email: {c['email']}")
        print("-" * 75)
    return contacts

def run_smart_outreach(company, role, dry_run=False, cv_path=None):
    print(f"\n[SMART OUTREACH] Finding verified hiring leads for: {company}...")
    contacts = find_recruiters(company)
    if not contacts:
        print(f"[SMART OUTREACH] No recruiter contacts found for {company}.")
        return

    primary = contacts[0]
    print(f"[SMART OUTREACH] Targeting: {primary['name']} ({primary['role']}) -> {primary['email']}")
    
    dispatcher = EmailDispatcher()
    return dispatcher.send_application(
        recipient_email=primary["email"],
        company=company,
        role=role,
        cv_path=cv_path,
        dry_run=dry_run
    )

def run_apply(url, company="Target Company", role="AI / Python Engineer", dry_run=False, headless=True, smart_mode=False, cv_path=None, force=False):
    applier = ATSAutoApplier(headless=headless)
    return asyncio.run(applier.apply(
        job_url=url,
        company=company,
        role=role,
        dry_run=dry_run,
        smart_mode=smart_mode,
        cv_path=cv_path,
        force=force
    ))

def run_send_email(to_email, company, role, pitch=None, cv_path=None, dry_run=False):
    dispatcher = EmailDispatcher()
    return dispatcher.send_application(
        recipient_email=to_email,
        company=company,
        role=role,
        custom_pitch=pitch,
        cv_path=cv_path,
        dry_run=dry_run
    )

def run_check_replies(days_back=14):
    tracker = ReplyTracker()
    tracker.display_report()

def run_history():
    history = load_history()
    print("\n" + "=" * 80)
    print("                    APPLICATIONS HISTORY & STATUS LOG")
    print("=" * 80)
    if not history:
        print(" No applications recorded yet.")
        print("=" * 80)
        return

    for idx, app in enumerate(history, 1):
        print(f"[{idx}] {app.get('company')} - {app.get('role')} [{app.get('status')}]")
        print(f"    Method: {app.get('method')} | Applied: {app.get('applied_at')}")
        print(f"    Target: {app.get('target')}")
        if app.get('replies'):
            print(f"    Replies: {len(app.get('replies'))} response(s) logged")
        print("-" * 80)

def interactive_menu():
    display_banner()
    profile = get_candidate_profile()
    personal = profile.get("personal", {})
    print(f"Candidate: {personal.get('full_name')} ({personal.get('email')})")
    print(f"Base CV File: {CV_PATH.name} (Status: {'Found' if CV_PATH.exists() else 'Missing!'})")
    print(f"Email Auth: {'Configured' if EMAIL_APP_PASSWORD else 'Not Set (.env needed for live SMTP/IMAP)'}")

    while True:
        print("\nMain Menu:")
        print("1. [Live Search] Find active remote AI & Python jobs")
        print("2. [Job Evaluator] Evaluate job fit & calculate Match Score (1.0 - 5.0)")
        print("3. [Tailor ATS CV] Generate tailored PDF resume & Cover Letter for specific role")
        print("4. [Smart Auto-Apply] Evaluate + Tailor CV + Fast Apply on Job Portal")
        print("5. [Direct Portal Apply] Fast apply using standard base CV")
        print("6. [Find Recruiters] Get HR & Engineering Hiring Manager contacts for any company")
        print("7. [Smart Outreach] Auto-find HR/Manager and send application with CV")
        print("8. [Direct Email] Send verified email application to custom email")
        print("9. [Reply Tracker] Scan inbox for recruiter responses & interviews")
        print("10. [History & Stats] View all tracked applications")
        print("11. [Exit]")

        choice = input("\nSelect an option (1-11): ").strip()

        if choice == "1":
            kw = input("Enter search keywords (default: python, ai, machine learning): ").strip()
            kw_list = [k.strip() for k in kw.split(",") if k.strip()] if kw else ["python", "ai", "machine learning"]
            jobs = run_search(kw_list, limit=10)

        elif choice == "2":
            url = input("Enter Job URL (or press Enter to paste text): ").strip()
            if url:
                comp = input("Company name (optional): ").strip() or "Target Company"
                role = input("Role title (optional): ").strip() or "AI / Python Engineer"
                run_evaluate(url=url, company=comp, role=role)
            else:
                text = input("Paste Job Description Text: ").strip()
                comp = input("Company name: ").strip() or "Target Company"
                role = input("Role title: ").strip() or "AI / Python Engineer"
                run_evaluate(text=text, company=comp, role=role)

        elif choice == "3":
            url = input("Enter Job URL (or press Enter to paste text): ").strip()
            comp = input("Company name: ").strip() or "Target Company"
            role = input("Role title: ").strip() or "AI / Python Engineer"
            if url:
                run_tailor(url=url, company=comp, role=role)
            else:
                text = input("Paste Job Description Text: ").strip()
                run_tailor(text=text, company=comp, role=role)

        elif choice == "4":
            url = input("Enter ATS application URL: ").strip()
            company = input("Enter Company Name: ").strip() or "Company"
            role = input("Enter Job Title: ").strip() or "AI / Python Engineer"
            mode = input("Dry run first (y/n, default: y)? ").strip().lower()
            dry_run = mode != "n"
            run_apply(url, company, role, dry_run=dry_run, headless=False, smart_mode=True)

        elif choice == "5":
            url = input("Enter ATS application URL: ").strip()
            company = input("Enter Company Name: ").strip() or "Company"
            role = input("Enter Job Title: ").strip() or "AI / Python Engineer"
            mode = input("Dry run first (y/n, default: y)? ").strip().lower()
            dry_run = mode != "n"
            run_apply(url, company, role, dry_run=dry_run, headless=False, smart_mode=False)

        elif choice == "6":
            comp = input("Enter Company Name (e.g. Canonical, Careem, Instabug): ").strip()
            if comp:
                run_find_recruiters(comp)

        elif choice == "7":
            comp = input("Enter Company Name: ").strip()
            role = input("Enter Role Title (default: AI & Python Engineer): ").strip() or "AI & Python Engineer"
            mode = input("Dry run preview (y/n, default: n)? ").strip().lower()
            dry_run = mode == "y"
            run_smart_outreach(comp, role, dry_run=dry_run)

        elif choice == "8":
            to_email = input("Enter Recruiter / Hiring Email: ").strip()
            company = input("Enter Company Name: ").strip()
            role = input("Enter Job Title: ").strip()
            mode = input("Dry run preview (y/n, default: y)? ").strip().lower()
            dry_run = mode != "n"
            run_send_email(to_email, company, role, dry_run=dry_run)

        elif choice == "9":
            run_check_replies()

        elif choice == "10":
            run_history()

        elif choice == "11":
            print("\nExiting. Good luck with your applications!")
            break
        else:
            print("Invalid option, please choose between 1 and 11.")

def main():
    parser = argparse.ArgumentParser(description="Autonomous Dual-Engine Job Applicant, Fit Scorer & Tailored ATS CV")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Command: evaluate
    p_eval = subparsers.add_parser("evaluate", help="Evaluate job fit score (1.0 - 5.0) and extract ATS keywords")
    p_eval.add_argument("--url", default=None, help="Job portal URL")
    p_eval.add_argument("--text", default=None, help="Direct job description text")
    p_eval.add_argument("--company", default="Target Company", help="Company Name")
    p_eval.add_argument("--role", default="AI / Python Engineer", help="Job Title")

    # Command: tailor
    p_tailor = subparsers.add_parser("tailor", help="Generate ATS-tailored PDF resume & Cover Letter")
    p_tailor.add_argument("--url", default=None, help="Job portal URL")
    p_tailor.add_argument("--text", default=None, help="Direct job description text")
    p_tailor.add_argument("--company", default="Target Company", help="Company Name")
    p_tailor.add_argument("--role", default="AI / Python Engineer", help="Job Title")

    # Command: search
    p_search = subparsers.add_parser("search", help="Search live remote job boards")
    p_search.add_argument("--keywords", nargs="+", default=["python", "ai", "machine learning"], help="Search keywords")
    p_search.add_argument("--limit", type=int, default=10, help="Max results to fetch")

    # Command: find-recruiters
    p_rec = subparsers.add_parser("find-recruiters", help="Find HR and hiring managers for a company")
    p_rec.add_argument("--company", required=True, help="Company name")

    # Command: outreach
    p_out = subparsers.add_parser("outreach", help="Auto-find HR/Manager and send application email")
    p_out.add_argument("--company", required=True, help="Company name")
    p_out.add_argument("--role", default="AI & Python Engineer", help="Job Title")
    p_out.add_argument("--dry-run", action="store_true", help="Preview without sending")

    # Command: apply
    p_apply = subparsers.add_parser("apply", help="Auto-fill and submit ATS job application")
    p_apply.add_argument("--url", required=True, help="Job portal URL")
    p_apply.add_argument("--company", default="Target Company", help="Company Name")
    p_apply.add_argument("--role", default="AI / Python Engineer", help="Job Title")
    p_apply.add_argument("--smart", action="store_true", help="Enable smart mode (evaluate + tailor CV before applying)")
    p_apply.add_argument("--force", action="store_true", help="Force application even if score < 2.5 or blocker detected")
    p_apply.add_argument("--cv-path", default=None, help="Custom CV PDF file path")
    p_apply.add_argument("--dry-run", action="store_true", help="Pre-fill form and take screenshot without submitting")
    p_apply.add_argument("--headful", action="store_true", help="Show browser UI")

    # Command: send-email
    p_email = subparsers.add_parser("send-email", help="Send direct email application with CV attached")
    p_email.add_argument("--to", required=True, help="Recipient email address")
    p_email.add_argument("--company", required=True, help="Company Name")
    p_email.add_argument("--role", required=True, help="Job Title")
    p_email.add_argument("--pitch", default=None, help="Custom cover letter pitch")
    p_email.add_argument("--cv-path", default=None, help="Custom CV PDF path")
    p_email.add_argument("--dry-run", action="store_true", help="Preview email without sending")

    # Command: check-replies
    p_reply = subparsers.add_parser("check-replies", help="Scan candidate inbox for recruiter replies")
    p_reply.add_argument("--days", type=int, default=14, help="Scan days back")

    # Command: history
    subparsers.add_parser("history", help="Show all tracked applications and statuses")

    # Command: interactive
    subparsers.add_parser("interactive", help="Start interactive terminal dashboard")

    args = parser.parse_args()

    if not args.command or args.command == "interactive":
        interactive_menu()
    elif args.command == "evaluate":
        run_evaluate(url=args.url, text=args.text, company=args.company, role=args.role)
    elif args.command == "tailor":
        run_tailor(url=args.url, text=args.text, company=args.company, role=args.role)
    elif args.command == "search":
        run_search(args.keywords, args.limit)
    elif args.command == "find-recruiters":
        run_find_recruiters(args.company)
    elif args.command == "outreach":
        run_smart_outreach(args.company, args.role, dry_run=args.dry_run)
    elif args.command == "apply":
        run_apply(
            args.url,
            args.company,
            args.role,
            dry_run=args.dry_run,
            headless=not args.headful,
            smart_mode=args.smart,
            cv_path=args.cv_path,
            force=args.force
        )
    elif args.command == "send-email":
        run_send_email(args.to, args.company, args.role, pitch=args.pitch, cv_path=args.cv_path, dry_run=args.dry_run)
    elif args.command == "check-replies":
        run_check_replies(days_back=args.days)
    elif args.command == "history":
        run_history()

if __name__ == "__main__":
    main()
