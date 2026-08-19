---
name: cv-job-matcher
description: Use this skill when the user uploads or references a CV/resume and wants it analyzed and matched to real, currently-open REMOTE job postings in countries the user specifies (defaults to Canada, Ireland, Germany if the user doesn't name any), using the browser tool to search live job boards. Triggers on phrases like "analyze my CV", "حلل السيرة الذاتية", "remote jobs in [country]", "دور علي شغل ريموت في [بلد]", "immigration job search". Finds real remote-only postings matching skills the user already has, drafts tailored applications, and NEVER presses final submit without the user's explicit go-ahead on that specific job.
---

# CV Job Matcher (Strict Anti-Hallucination & Verified Pipeline)

## Hard rule #0 — ask which countries, don't assume
Before searching, confirm the target country/countries with the user. If they
already named specific countries in their request, use those. If they didn't
name any, ask rather than defaulting silently.

## Hard rule #1 — NEVER GUESS EMAILS & STRICT SMTP DISPATCH RULES
**Never invent, fabricate, or guess email addresses (e.g. guessing jobs@, careers@, team@, hiring@).**
- Applications via Email (SMTP) are ONLY permitted if the official job posting explicitly and literally states an email address for submission (e.g. "Send resume to: hrd@company.com" or a named recruiter's verified email).
- If a company uses an application form (Greenhouse, Ashby, Lever, Teamtailor, Workday), do NOT send cold emails to guessed aliases. Instead, extract the real application link and prepare exact form answers.
- Every email recipient MUST be strictly verified against active MX and mailbox rules before sending.

## Hard rule #2 — NEVER GUESS SKILLS OR RESUME FACTS
- Strictly adhere to the candidate's actual projects, tech stack, and background.
- NEVER invent qualifications, tools, or domain experience not present in the CV (e.g., do not add Computer Vision to a project that only uses LLMs/NLP).
- If project details or tech stack details are ambiguous, stop and ask the user directly.

## Hard rule #3 — Explicit user approval before final submission
- Never click final submit or send batch applications without explicitly displaying the exact target company, role, email/link, and tailored pitch to the user first.

## Hard rule #4 — remote only
- Only keep and pursue postings that are remote (fully remote or explicitly remote-friendly).

## Scope and Workflow
1. Structured CV analysis (skills, experience, real projects).
2. Live search of real open postings via browser / verified search tools.
3. Strict filtering: match only existing candidate skills.
4. Prepare tailored, humanized application drafts per job.
5. If applying via form: map questions and prepare exact answers.
6. If applying via verified email: confirm explicitly before sending.
