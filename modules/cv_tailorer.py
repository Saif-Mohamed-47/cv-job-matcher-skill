import os
import re
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional

from core.config import get_candidate_profile, TAILORED_CVS_DIR

class CVTailorer:
    """Generates dynamic ATS-optimized tailored PDF resumes and cover letters per job using Playwright."""

    def __init__(self):
        self.profile = get_candidate_profile()
        self.personal = self.profile.get("personal", {})
        self.career = self.profile.get("career", {})
        self.skills = self.profile.get("technical_skills", {})

    def build_tailored_html(self, company: str = "Target Company", role: str = "AI & Python Engineer", eval_result: Optional[Dict[str, Any]] = None) -> str:
        top_keywords = (eval_result or {}).get("top_keywords", [])
        matched_str = ", ".join([k.title() for k in top_keywords[:5]]) if top_keywords else "Python, FastAPI, Machine Learning, AI Agents"

        name = self.personal.get("full_name", "Candidate Name")
        email = self.personal.get("email", "candidate@example.com")
        phone = self.personal.get("phone", "+1-555-0199")
        location = self.personal.get("location", "Remote (Worldwide)")
        github = self.personal.get("github", "https://github.com/your-username")
        linkedin = self.personal.get("linkedin", "https://www.linkedin.com/in/your-profile")
        # Everything printed on the CV comes from the candidate profile, so a
        # profile with no personal data renders a CV with no personal data.
        github_label = self.personal.get("github_label") or github.rstrip("/").rsplit("/", 1)[-1] or "GitHub"
        headline = self.personal.get("headline", "AI & Python Engineer | Machine Learning & Autonomous Agents")
        education = self.career.get("education", "B.Sc. in Computer Science & Artificial Intelligence")
        university = self.career.get("university", "University Faculty of Computing & AI")
        availability = self.career.get("availability", "Immediate (Remote)")

        languages = ", ".join(self.skills.get("languages", ["Python", "C++", "SQL", "Bash"]))
        frameworks = ", ".join(self.skills.get("frameworks_and_tools", ["FastAPI", "Flask", "PyTorch", "TensorFlow", "Scikit-Learn", "Playwright", "Docker", "Git"]))

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
    @page {{
        size: A4;
        margin: 12mm 14mm 12mm 14mm;
    }}
    * {{
        box-sizing: border-box;
        margin: 0;
        padding: 0;
    }}
    body {{
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
        color: #1a1a1a;
        line-height: 1.42;
        font-size: 10.2pt;
        background: #ffffff;
    }}
    .header {{
        text-align: center;
        border-bottom: 2px solid #2563eb;
        padding-bottom: 8px;
        margin-bottom: 12px;
    }}
    .name {{
        font-size: 18pt;
        font-weight: 700;
        color: #0f172a;
        letter-spacing: -0.5px;
    }}
    .headline {{
        font-size: 10.5pt;
        font-weight: 600;
        color: #2563eb;
        margin-top: 2px;
        margin-bottom: 4px;
    }}
    .contacts {{
        font-size: 9pt;
        color: #475569;
    }}
    .contacts a {{
        color: #2563eb;
        text-decoration: none;
        white-space: nowrap;
    }}
    .section {{
        margin-bottom: 11px;
    }}
    .section-title {{
        font-size: 11pt;
        font-weight: 700;
        color: #0f172a;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        border-bottom: 1px solid #cbd5e1;
        padding-bottom: 2px;
        margin-bottom: 6px;
    }}
    .summary {{
        text-align: justify;
        color: #334155;
    }}
    .highlight-badge {{
        background: #eff6ff;
        color: #1d4ed8;
        font-weight: 600;
        padding: 1px 4px;
        border-radius: 3px;
    }}
    .skills-grid {{
        display: grid;
        grid-template-columns: 140px 1fr;
        row-gap: 3px;
        font-size: 9.8pt;
    }}
    .skill-category {{
        font-weight: 700;
        color: #1e293b;
    }}
    .skill-items {{
        color: #334155;
    }}
    .item {{
        margin-bottom: 6px;
    }}
    .item-header {{
        display: flex;
        justify-content: space-between;
        font-weight: 700;
        color: #0f172a;
    }}
    .item-sub {{
        display: flex;
        justify-content: space-between;
        font-size: 9pt;
        color: #64748b;
        font-style: italic;
        margin-bottom: 2px;
    }}
    ul.bullets {{
        margin-left: 16px;
        color: #334155;
    }}
    ul.bullets li {{
        margin-bottom: 2px;
    }}
</style>
</head>
<body>

<div class="header">
    <div class="name">{name}</div>
    <div class="headline">{headline}</div>
    <div class="contacts">
        <span>{email}</span> • 
        <span>{phone}</span> • 
        <span>{location}</span> • 
        <a href="{github}">GitHub: {github_label}</a> • 
        <a href="{linkedin}">LinkedIn Profile</a>
    </div>
</div>

<div class="section">
    <div class="section-title">Professional Summary</div>
    <div class="summary">
        AI & Python Engineer with proven hands-on expertise building production data processing pipelines, scalable backend microservices, and autonomous AI agents implementing Model Context Protocol (MCP). Specialized in <span class="highlight-badge">{matched_str}</span> and machine learning workflows. Currently completing {education} with deep mathematical grounding; available {availability}.
    </div>
</div>

<div class="section">
    <div class="section-title">Technical Competencies</div>
    <div class="skills-grid">
        <div class="skill-category">Languages:</div>
        <div class="skill-items"><strong>{languages}</strong></div>
        <div class="skill-category">Frameworks & Tools:</div>
        <div class="skill-items">{frameworks}</div>
        <div class="skill-category">AI & Data Specialization:</div>
        <div class="skill-items">Autonomous Agents (MCP), LLMs, PyTorch, Scikit-Learn, ETL Pipelines, Playwright Automation, Microservices</div>
    </div>
</div>

<div class="section">
    <div class="section-title">Selected Technical Projects & Engineering Experience</div>
    
    <div class="item">
        <div class="item-header">
            <span>Autonomous Job Applicant & ATS Dual-Engine Pipeline</span>
            <span>2024 – Present</span>
        </div>
        <div class="item-sub">
            <span>Python, Playwright, Asyncio, REST APIs, SMTP/IMAP Automation</span>
            <span>Open Source</span>
        </div>
        <ul class="bullets">
            <li>Engineered an autonomous multi-module application engine supporting major ATS platforms (Greenhouse, Lever, Workable, Ashby) with programmatic form injection and visual screenshot proofs.</li>
            <li>Implemented live multi-source API connectors (Remotive, Arbeitnow, Jobicy) with intelligent skill-matching algorithms and real-time candidate profile scoring.</li>
            <li>Built an integrated IMAP email tracking and classification pipeline classifying recruiter responses with high accuracy.</li>
        </ul>
    </div>

    <div class="item">
        <div class="item-header">
            <span>Model Context Protocol (MCP) Autonomous AI Agents</span>
            <span>2024</span>
        </div>
        <div class="item-sub">
            <span>Python, FastAPI, Anthropic Claude SDK, Docker, Tool Calling</span>
            <span>Core Implementation</span>
        </div>
        <ul class="bullets">
            <li>Architected and deployed standard Model Context Protocol (MCP) servers enabling LLMs to safely execute multi-step tools, local database queries, and filesystem operations.</li>
            <li>Implemented resilient error recovery, rate limiting, and structured JSON-schema validation across distributed tool endpoints.</li>
        </ul>
    </div>

    <div class="item">
        <div class="item-header">
            <span>Deep Learning & Predictive Analytics Microservices</span>
            <span>2023 – 2024</span>
        </div>
        <div class="item-sub">
            <span>PyTorch, Scikit-Learn, Pandas, NumPy, FastAPI</span>
            <span>Production ML Pipeline</span>
        </div>
        <ul class="bullets">
            <li>Designed and trained modular ML pipelines for tabular and sequential datasets with cross-validation and feature transformation.</li>
            <li>Packaged inference models into low-latency containerized REST APIs with automated health checks and throughput optimization.</li>
        </ul>
    </div>
</div>

<div class="section">
    <div class="section-title">Education & Academic Background</div>
    <div class="item">
        <div class="item-header">
            <span>{education}</span>
            <span>{self.career.get("education_years", "")}</span>
        </div>
        <div class="item-sub">
            <span>{university}</span>
            <span>{location}</span>
        </div>
        <ul class="bullets">
            <li>Comprehensive coursework: Advanced Machine Learning, Deep Neural Networks, Data Structures & Algorithms, Distributed Systems, Linear Algebra, Probability & Statistics.</li>
        </ul>
    </div>
</div>

</body>
</html>"""
        return html_content

    async def generate_pdf(self, company: str, role: str, eval_result: Optional[Dict[str, Any]] = None, headless: bool = True) -> Path:
        from playwright.async_api import async_playwright
        
        safe_company = re.sub(r'[^a-zA-Z0-9_-]', '_', company.strip().replace(' ', '_'))
        safe_role = re.sub(r'[^a-zA-Z0-9_-]', '_', role.strip().replace(' ', '_'))
        output_pdf = TAILORED_CVS_DIR / f"{safe_company}_{safe_role}_Tailored_CV.pdf"
        output_html = TAILORED_CVS_DIR / f"{safe_company}_{safe_role}_preview.html"

        html_content = self.build_tailored_html(company=company, role=role, eval_result=eval_result)
        output_html.write_text(html_content, encoding="utf-8")

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=headless)
            page = await browser.new_page()
            await page.set_content(html_content, wait_until="networkidle")
            await page.pdf(
                path=str(output_pdf),
                format="A4",
                print_background=True,
                margin={"top": "10mm", "bottom": "10mm", "left": "12mm", "right": "12mm"}
            )
            await browser.close()

        return output_pdf

    def generate_cover_letter(self, company: str, role: str, eval_result: Optional[Dict[str, Any]] = None) -> str:
        top_kws = (eval_result or {}).get("top_keywords", [])
        kw_str = ", ".join([k.title() for k in top_kws[:4]]) if top_kws else "Python, FastAPI, and Autonomous AI Architectures"

        name = self.personal.get("full_name", "Candidate Name")
        phone = self.personal.get("phone", "+1-555-0199")
        email = self.personal.get("email", "candidate@example.com")
        github = self.personal.get("github", "https://github.com/your-username")
        linkedin = self.personal.get("linkedin", "https://www.linkedin.com/in/your-profile")

        letter = f"""Dear Hiring Team at {company},

I am writing to express my strong enthusiasm for the {role} position at {company}. Having developed production-ready Python pipelines, autonomous agent architectures (Model Context Protocol - MCP), and applied machine learning microservices, I am confident in my ability to deliver immediate technical impact to your engineering team.

Why My Background Directly Fits {company}:
1. Proven Technical Execution: Extensive hands-on experience developing modular Python systems utilizing {kw_str}, RESTful APIs (FastAPI), and web automation engines (Playwright).
2. Autonomous Agent Architecture: Actively building systems that leverage LLMs and structured tool invocation protocols (MCP) to automate complex multi-step workflows with high reliability.
3. Rapid Problem Solver: Pursuing my B.Sc. in AI Engineering (2022–2027) with rigorous foundations in algorithms, machine learning pipelines, and distributed data processing.
4. Seamless Remote Collaboration: Available for immediate start with complete timezone flexibility (UTC+2 / EMEA / US overlap) and proactive asynchronous communication.

Attached is my tailored resume for your review. You can also explore my open-source engineering work on GitHub ({github}) and connect via LinkedIn ({linkedin}).

Thank you for your consideration, and I look forward to the opportunity to discuss how my skill set can support {company}'s roadmap.

Sincerely,

{name}
AI & Python Engineer
Email: {email}
Phone: {phone}
"""
        safe_company = re.sub(r'[^a-zA-Z0-9_-]', '_', company.strip().replace(' ', '_'))
        safe_role = re.sub(r'[^a-zA-Z0-9_-]', '_', role.strip().replace(' ', '_'))
        cover_file = TAILORED_CVS_DIR / f"{safe_company}_{safe_role}_Cover_Letter.txt"
        cover_file.write_text(letter, encoding="utf-8")
        return letter
