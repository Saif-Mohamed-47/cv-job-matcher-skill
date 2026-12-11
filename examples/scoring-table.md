# Job fit scores on 8 real postings

Every row is the verbatim output of `python main.py evaluate` against a real, public job posting captured on 2026-12-11 (see `job-postings/`). The candidate profile is the fictional one in `sample-profile.synthetic.json`. No application was submitted for any of these postings.

| # | Company | Role | Fit score | Recommendation | Matched skills | Missing skills | Posting |
| - | - | - | - | - | - | - | - |
| 1 | Zencastr | Senior Machine Learning Engineer | **3.1** / 5.0 | MODERATE FIT (Apply with Tailored Customization) | python, pytorch, tensorflow, scikit-learn, machine learning, docker, sql | apis, kubernetes, mongodb, aws | [Jobicy](https://jobicy.com/jobs/168426-senior-machine-learning-engineer-5) |
| 2 | Lingaro | Fullstack Data Scientist - freelancer | **2.5** / 5.0 | MODERATE FIT (Apply with Tailored Customization) | python, machine learning, llm, docker, github actions | llms, generative ai, ai agents, mcp, kubernetes, ci/cd | [Jobicy](https://jobicy.com/jobs/168495-fullstack-data-scientist-freelancer) |
| 3 | TRM Labs | Senior Software Engineer, Internal Tools & AI Automation | **3.2** / 5.0 | MODERATE FIT (Apply with Tailored Customization) | python | mcp | [Jobicy](https://jobicy.com/jobs/168527-senior-software-engineer-internal-tools-ai-automation) |
| 4 | Roboflow | Forward Deployed Engineer - Singapore | **3.2** / 5.0 | MODERATE FIT (Apply with Tailored Customization) | python, machine learning, docker | computer vision, kubernetes, linux | [Jobicy](https://jobicy.com/jobs/161153-forward-deployed-engineer-singapore) |
| 5 | Babylist | Staff Machine Learning Engineer | **3.6** / 5.0 | SOLID MATCH (Recommended to Apply) | python, machine learning, deep learning, mysql, github actions | kubernetes, aws | [Jobicy](https://jobicy.com/jobs/168483-staff-machine-learning-engineer-4) |
| 6 | Reddit | Principal Data Scientist, User Ecosystem | **3.7** / 5.0 | SOLID MATCH (Recommended to Apply) | pytorch, machine learning | None | [Jobicy](https://jobicy.com/jobs/159801-principal-data-scientist-user-ecosystem) |
| 7 | Canonical | Software Developer (Backend SaaS) | **3.9** / 5.0 | SOLID MATCH (Recommended to Apply) | python, flask, postgresql | django, apis, linux | [Jobicy](https://jobicy.com/jobs/161191-software-developer-backend-saas) |
| 8 | Lemon.io | Senior Data Engineer | **3.2** / 5.0 | MODERATE FIT (Apply with Tailored Customization) | python, machine learning, llm, sql | aws, gcp, azure | [Remotive](https://remotive.com/remote-jobs/data/senior-data-engineer-2091137) |

Raw terminal output for all runs, including the tailored-CV run: [`run-log.txt`](run-log.txt).

Scores come from the keyword, seniority, remote-policy and hard-blocker rules in `modules/job_evaluator.py`. None of these eight postings triggered a hard blocker, so no row was auto-rejected.
