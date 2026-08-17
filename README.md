# CV Job Matcher & Application Agent (Skill)

An autonomous AI Agent skill designed to analyze candidate resumes/CVs, discover live remote job opportunities matching the candidate's existing skill set, and generate tailored, humanized application packages with deterministic guardrails.

---

## Key Features

- **Automated Resume Ingestion & Parsing**: Extracts technical skills, project scopes, experience levels, and domain strengths from candidate profiles.
- **Live Remote Job Discovery**: Searches and filters active remote openings across global job platforms (Hacker News "Who is hiring", RemoteOK, WeWorkRemotely, Wellfound).
- **Humanized & Tailored Pitching**: Dynamically drafts personalized, impact-oriented cover letters and application responses matching specific company tech stacks and problem domains.
- **Keyword & Gatekeeper Verification**: Identifies hidden job screening requirements and secret verification codes (e.g., anti-spam keywords).
- **Safety & Explicit User Approval (Hard Rules)**: Enforces deterministic approval gates before any final submission or automated email dispatch.
- **Model Context Protocol (MCP) Compatible**: Designed as an agentic tool with structured schema for agent-to-tool orchestration.

---

## Core Workflow

```mermaid
flowchart LR
    A[CV / Resume Ingestion] --> B[Skill & Project Extraction]
    B --> C[Live Remote Search & Filtering]
    C --> D[Tailored Pitch & Cover Letter Generation]
    D --> E[Explicit User Approval Gate]
    E --> F[Automated Dispatch / Email SMTP]
```

---

## Repository Structure

```text
├── SKILL.md                 # Agent instructions, hard rules, and execution steps
├── README.md                # Project overview and architecture
└── scripts/
    ├── job_discovery.py     # Automated job board scraping pipeline
    └── mailer.py            # Secure SMTP dispatcher with attachment support
```

---

## License
MIT License
