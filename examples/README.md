# examples — what this tool actually produces

Everything in this folder came out of the code in this repository, run on 2026-12-11 against the fictional candidate in
[`sample-profile.synthetic.json`](sample-profile.synthetic.json). That candidate is not a real person: the name, email,
phone, GitHub and LinkedIn are placeholders. The job postings are public listings used only as scoring input. No
application was submitted and no recruiter was contacted for any of them.

| File | What it is |
| --- | --- |
| [`scoring-table.md`](scoring-table.md) | The fit scores `main.py evaluate` gave to 8 real public postings, with the matched and missing skills it pulled out of each |
| [`job-postings/`](job-postings) | The 8 postings exactly as they were fed to the evaluator, each with its public URL |
| [`cv/tailored-cv-canonical-backend.pdf`](cv/tailored-cv-canonical-backend.pdf) | The ATS CV `main.py tailor` generated for one of them (Playwright → PDF), rendered from the fictional profile |
| [`cv/cover-letter-canonical-backend.txt`](cv/cover-letter-canonical-backend.txt) | The cover letter written in the same run |
| [`pipeline-run.png`](pipeline-run.png) | The pipeline running: a terminal render of the real stdout of `evaluate` and `tailor` |
| [`run-log.txt`](run-log.txt) | The same output as text, all nine runs, verbatim |

## Reproduce it

```bash
pip install -r requirements.txt
playwright install chromium
cp examples/sample-profile.synthetic.json core/candidate_profile.json

# score one posting
python main.py evaluate --text "$(sed '1,/^-\{70\}$/d' examples/job-postings/07-*.txt)" \
  --company Canonical --role "Software Developer (Backend SaaS)"

# generate the tailored CV and cover letter for it
python main.py tailor --text "$(sed '1,/^-\{70\}$/d' examples/job-postings/07-*.txt)" \
  --company Canonical --role "Software Developer (Backend SaaS)"
```

The scores are deterministic: the same profile plus the same posting text produce the same table.

## What is not shown here, and why

- **Auto-apply (`main.py apply`)** drives Greenhouse, Lever, Workable, Ashby and custom portals in a real browser and
  submits a real application. It needs the candidate's own ATS account and it really submits, so it is not part of this
  demo.
- **Outreach and reply tracking (`send-email`, `check-replies`)** need `SENDER_EMAIL` and `EMAIL_APP_PASSWORD` in
  `.env` for SMTP and IMAP. Without those the modules have nothing to talk to, so there is no real output to show.
- **Live search (`main.py search`)** calls Remotive, Arbeitnow and Jobicy live, so its results change daily. The postings
  were frozen into `job-postings/` so the table above stays reproducible.
