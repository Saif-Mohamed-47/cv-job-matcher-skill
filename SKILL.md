---
name: cv-job-matcher
description: Use this skill when the user uploads or references a CV/resume and wants it analyzed and matched to real, currently-open REMOTE job postings in countries the user specifies (defaults to Canada, Ireland, Germany if the user doesn't name any), using the browser tool to search live job boards. Triggers on phrases like "analyze my CV", "حلل السيرة الذاتية", "remote jobs in [country]", "دور علي شغل ريموت في [بلد]", "immigration job search". Finds real remote-only postings matching skills the user already has, drafts tailored applications, and NEVER presses final submit without the user's explicit go-ahead on that specific job.
---

# CV Job Matcher (target countries set by the user)

## Hard rule #0 — ask which countries, don't assume
Before searching, confirm the target country/countries with the user. If they
already named specific countries in their request, use those. If they didn't
name any, ask (one question) rather than defaulting silently — e.g. "تحب أدور
في أي دول بالظبط؟" and offer Canada/Ireland/Germany as a starting suggestion
only, not a fixed list. Re-run this check any time the user says something
like "ودور كمان في X" or "بلاش ألمانيا دلوقتي" — the country list can change
mid-conversation and the skill should follow the latest instruction.

## Hard rule #1 — never submit without explicit per-job approval
**Never click Apply / Submit on any job posting unless the user has explicitly
told you to submit THAT SPECIFIC application.** Browsing, reading postings,
opening the application form, and drafting the answers is fine to do
proactively. Pressing the final submit button is not — always stop right
before it and show the user what you're about to submit, then wait for
their explicit yes.

## Hard rule #2 — don't guess answers you don't know
If a posting asks something you can't answer confidently and truthfully from
the user's CV/background (salary expectation, visa/work-permit status,
availability date, a technical screening question, "why this company",
years of experience with a specific tool not on the CV, etc.) — **stop and
ask the user**. Do not invent, assume, or pad an answer. Bring back the exact
question(s) so they can answer in their own words.

## Hard rule #3 — reply language matches the job's country
When presenting findings, drafts, or questions back to the user:
- Jobs in Arabic-speaking countries → respond in Arabic (Egyptian colloquial,
  matching how the user writes).
- Jobs in Canada / Ireland / Germany (or any non-Arabic-speaking country)
  → respond in English for anything related to that job — the posting
  details, drafted CV bullets, cover letter text, and application answers —
  since that's the language the employer will actually see. Meta-commentary
  to the user about status/next steps can stay in Egyptian Arabic; only the
  actual job-facing content switches to English.

## Hard rule #4 — remote only
Only keep and pursue postings that are remote (fully remote or explicitly
remote-friendly for this role). Discard on-site and hybrid-with-mandatory-office-days
postings during filtering in Step 3, even if the skills match well. If a
posting's remote status is ambiguous, note it as "needs confirmation" and ask
the user rather than assuming.

## Scope and honest limits
This skill searches real, live job postings via the browser tool and drafts
tailored applications for jobs matching skills the user **already has** — it
does not invent stretch qualifications. It never auto-submits. What it does:
1. Structured CV analysis (skills, experience, gaps).
2. Live search of real open postings in the countries the user specifies
   (Hard rule #0) via the browser tool (not guessed/hallucinated listings).
3. Filters postings to ones matching the user's existing skills/experience.
4. Drafts tailored CV bullets + cover letter / application answers per posting,
   in English (see Hard rule #3).
5. Fills the application form up to (not including) the final submit step,
   then hands control back to the user per Hard rule #1.
6. A checklist of visa/immigration-relevant document prep (not legal advice).

## Steps

### 1. Ingest the CV
- Read the CV file (PDF/DOCX/text) provided by the user.
- Extract: role titles, years of experience, hard skills (tech stack, tools,
  certifications), soft skills, education, languages, location/nationality
  if stated.
- If the CV is missing critical info (years of experience, seniority level,
  target role), ask ONE clarifying question before proceeding — don't guess.

### 2. Score fit per target country
For each country the user named in Hard rule #0 (any country, not limited to
a fixed set — evaluate whatever they specify), check known in-demand fields
(software/tech, healthcare, skilled trades, engineering — adjust to the
user's actual background, don't force a fit that isn't there). For each
country note:
- Whether the user's field is generally in demand / has visa sponsorship
  pathways or skilled-worker programs (e.g. Express Entry for Canada,
  Critical Skills Employment Permit for Ireland, EU Blue Card for Germany —
  look up the equivalent program for whichever country the user names).
- Typical language requirement and whether the user's stated languages meet it.
- Realistic seniority bracket the CV currently supports (junior/mid/senior).

Always caveat: immigration rules change; this is directional, not legal advice.
Suggest the user verify current rules on the official government immigration
site before making decisions.

### 3. Live search with the browser tool
For each country from Hard rule #0, use the browser tool to actually open and
search real job boards relevant to that country (well-known general ones like
LinkedIn/Indeed plus any strong local board for that specific country) with
keywords derived from the CV, filtered to remote roles (use each board's
remote filter where available, e.g. LinkedIn "Remote" workplace filter). Read
the real postings — do not fabricate listings. Discard postings requiring
skills the user clearly doesn't have, and discard on-site/hybrid postings per
Hard rule #4. Keep only genuine remote matches to what's already on the CV.

### 4. Tailor CV bullets and draft applications
For each real matching posting kept, rewrite 3-5 CV bullets and any
cover-letter/application-answer fields to fit that specific posting, written
in English (Hard rule #3), following that country's resume conventions
(e.g. Canadian/Irish CVs: no photo, concise, results-first; German
CVs/Lebenslauf: often photo + formal, chronological, tabular — check and
flag the convention for whichever country is relevant).

### 5. Fill the form, then stop
If the browser tool can open the actual application form, fill in everything
you can answer truthfully from the CV. The moment you hit a field you can't
answer confidently (see Hard rule #2) or you reach the final submit button
(see Hard rule #1), stop and show the user exactly what's filled in and what's
still needed, in Egyptian Arabic. Only submit that specific application after
the user explicitly says to.

### 6. Output format
Present as a structured report per country: Fit Summary → Real Postings Found
(with links) → Gaps to address → Tailored Application drafts → Open Questions
you need the user to answer → Next Steps. Keep it actionable, not generic.

## Anti-overclaiming rule
Never claim an application "has been submitted" unless you actually pressed
submit after explicit per-job user approval. Never fabricate job listings,
salaries, or visa outcomes. If uncertain about current immigration program
details, say so and point to the official government source instead of
guessing.
