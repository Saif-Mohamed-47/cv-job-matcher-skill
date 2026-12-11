<p align="center">
  <img src="docs/sayyad-banner.svg" alt="Sayyad AI - Autonomous Career Agent & ATS Pipeline" width="100%">
</p>

<p align="center">
  <strong>Born as an autonomous AI job applicant. Evolving into an end-to-end career intelligence engine.</strong><br>
  <em>Evaluates job fit (1–5 score) · Generates tailored ATS resumes · Submits applications · Tracks recruiter replies.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Playwright-Automation-2EAD33?style=for-the-badge&logo=playwright&logoColor=white" alt="Playwright">
  <img src="https://img.shields.io/badge/ATS-Greenhouse%20%7C%20Lever%20%7C%20Ashby%20%7C%20Workable-8A2BE2?style=for-the-badge" alt="ATS Compatible">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge" alt="Production Ready">
</p>

<hr>

## 👀 See it working

- [`examples/scoring-table.md`](examples/scoring-table.md): the fit scores the evaluator gave 8 real public postings, plus the ATS PDF and cover letter it generated from the same profile in [`examples/cv/`](examples/cv/).
- [`examples/pipeline-run.png`](examples/pipeline-run.png): the actual `python main.py tailor` run, with the verbatim terminal output in [`examples/run-log.txt`](examples/run-log.txt).

*The examples use a fictional candidate and public postings. The apply, email and reply-tracking steps need a real candidate account and mailbox, so they are not demonstrated there; [`examples/README.md`](examples/README.md) says what each file is and how to reproduce it.*

<hr>

## 🦅 About Sayyad AI (صَيّاد)

**Sayyad AI** (*"The Hunter"*) is a dual-engine autonomous job search and application suite built for modern software engineers and AI practitioners. 

Rather than blind "spray-and-pray" bots that get blacklisted, **Sayyad AI** functions as an intelligent career copilot:
1. **Evaluates Job Postings (1.0 to 5.0 Stars)**: Deeply compares job requirements with your candidate profile, detects hard blockers (visa/location constraints), and recommends whether to apply.
2. **Dynamic ATS CV & Cover Letter Generation**: Tailors your professional summary and highlights job-relevant technical skills into a crisp, ATS-compliant PDF resume via Playwright.
3. **Autonomous ATS Portal Submissions**: Automates form filling on Greenhouse, Lever, Workable, Ashby, and custom portals with screenshot proofs (`pre_proof` & `post_confirmation`).
4. **Recruiter Lead Enrichment**: Discovers technical recruiters and hiring decision makers.
5. **Direct Verified Outreach**: Sends authenticated SMTP applications with tailored CV attachments.
6. **Live Inbox Reply Tracking**: Scans your email via IMAP and classifies recruiter responses (Interview Invitations, Under Review, Assessments, Rejections).

---

## ⚡ Architecture Pipeline

```
                     ┌─────────────────────────────────────────┐
                     │          SAYYAD AI (صَيّاد)             │
                     └────────────────────┬────────────────────┘
                                          │
       ┌──────────────────────────────────┼──────────────────────────────────┐
       │                                  │                                  │
       ▼                                  ▼                                  ▼
 ┌───────────────┐               ┌───────────────────┐             ┌───────────────────┐
 │  Job Finder   │               │   Job Evaluator   │             │   CV Tailorer     │
 │ (Remote APIs) │ ────────────► │ (1.0 - 5.0 Score) │ ──────────► │ (ATS PDF via PW)  │
 └───────────────┘               └───────────────────┘             └─────────┬─────────┘
                                                                             │
       ┌─────────────────────────────────────────────────────────────────────┘
       │
       ▼
 ┌───────────────────────────────┬───────────────────────────────┐
 │   ATS Auto-Applier Engine     │    Direct Email Dispatcher    │
 │ (Greenhouse/Lever/Workable)   │     (Authenticated SMTP)      │
 └───────────────┬───────────────┴───────────────┬───────────────┘
                 │                               │
                 ▼                               ▼
       ┌───────────────────┐           ┌───────────────────┐
       │ Screenshot Proofs │           │   Reply Tracker   │
       │  (pre/post PNGs)  │           │    (IMAP Inbox)   │
       └───────────────────┘           └───────────────────┘
```

---

## 🚀 Quick Start

### 1. Installation
```bash
git clone https://github.com/your-username/cv-job-matcher-skill.git
cd cv-job-matcher-skill

# Install Python dependencies
pip install playwright asyncio-stubs
playwright install chromium
```

### 2. Configure Your Profile
Copy the example profile template and add your details:
```bash
cp core/candidate_profile.example.json core/candidate_profile.json
cp .env.example .env
```

Edit `core/candidate_profile.json` with your technical skills, experience, and contact info (kept safely locally via `.gitignore`).

---

## 💻 CLI Usage

### 🎯 1. Evaluate Job Fit (1.0 to 5.0 Score)
```bash
python main.py evaluate --url "https://job-board-url/position" --company "Target Corp" --role "AI Engineer"
```

### 📄 2. Generate Tailored ATS Resume & Cover Letter
```bash
python main.py tailor --url "https://job-board-url/position" --company "Target Corp" --role "AI Engineer"
```

### ⚡ 3. Smart Auto-Apply (Evaluate + Tailor CV + Fast Submit)
```bash
python main.py apply --url "https://job-board-url/apply" --company "Target Corp" --role "AI Engineer" --smart --dry-run
```

### 🔍 4. Search Verified Remote AI & Python Jobs
```bash
python main.py search --keywords python ai "machine learning" --limit 10
```

### 👔 5. Discover Hiring Decision Makers
```bash
python main.py find-recruiters --company "Canonical"
```

### 📬 6. Track Recruiter Replies in Inbox
```bash
python main.py check-replies --days 14
```

### 🖥️ 7. Interactive Terminal Dashboard
```bash
python main.py interactive
```

---

## 🔒 Privacy & Safety Guarantee
* **No Telemetry**: Sayyad AI runs 100% locally on your machine.
* **No Credential Leaks**: Your candidate profile, history, and passwords remain in local `.env` and `.gitignore` files.
* **Transparent Action**: Every application captures visual proof screenshots before and after submission.

---

## 📜 License
Distributed under the **MIT License**. Built with open-source passion for developers and AI engineers.
