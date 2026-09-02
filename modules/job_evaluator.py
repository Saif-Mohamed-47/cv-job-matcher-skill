import os
import re
import json
import urllib.request
from typing import Dict, Any, List, Optional
from pathlib import Path

from core.config import get_candidate_profile

class JobEvaluator:
    """Evaluates job descriptions against candidate profile for Match Score (1.0 - 5.0) and ATS keywords."""

    KNOWN_TECH_KEYWORDS = [
        "python", "pytorch", "tensorflow", "scikit-learn", "keras", "machine learning", "deep learning",
        "llm", "llms", "large language models", "generative ai", "ai agents", "autonomous agents",
        "mcp", "model context protocol", "nlp", "computer vision", "opencv", "transformers", "hugging face",
        "fastapi", "flask", "django", "rest api", "apis", "docker", "kubernetes", "linux", "bash",
        "c++", "cpp", "sql", "postgresql", "mysql", "mongodb", "redis", "playwright", "selenium",
        "web scraping", "scraping", "etl", "pandas", "numpy", "git", "ci/cd", "github actions",
        "aws", "gcp", "azure", "distributed systems", "data engineering", "vector databases", "chromadb", "faiss"
    ]

    HARD_BLOCKERS = [
        (r"us citizen(ship)? only", "Requires US Citizenship"),
        (r"active (top )?secret clearance", "Requires Active Security Clearance"),
        (r"must (be|reside) in the (united states|uk|canada|germany) only", "Strict Location Residency Restriction"),
        (r"no sponsorship (available|provided)?", "No Visa Sponsorship Provided"),
        (r"must have 8\+? years", "Requires Senior/Staff Level (8+ yrs)"),
        (r"10\+? years of experience", "Requires 10+ Years of Experience")
    ]

    def __init__(self):
        self.profile = get_candidate_profile()
        self.candidate_skills = [s.lower() for s in self.profile.get("technical_skills", {}).get("languages", [])] + \
                                [s.lower() for s in self.profile.get("technical_skills", {}).get("frameworks_and_tools", [])] + \
                                [s.lower() for s in self.profile.get("technical_skills", {}).get("specialties", [])]
        self.flattened_candidate_skills = set()
        for s in self.candidate_skills:
            for sub in re.split(r"[,/|()]", s):
                clean = sub.strip().lower()
                if clean:
                    self.flattened_candidate_skills.add(clean)

    @staticmethod
    def fetch_job_text_from_url(url: str) -> str:
        """Fetch and clean text from job URL."""
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"}
            )
            with urllib.request.urlopen(req, timeout=12) as response:
                html = response.read().decode("utf-8", errors="ignore")
                cleaned = re.sub(r"<(script|style).*?</\1>", " ", html, flags=re.DOTALL | re.IGNORECASE)
                text = re.sub(r"<[^>]+>", " ", cleaned)
                text = re.sub(r"\s+", " ", text).strip()
                return text
        except Exception as e:
            return f"[Job text could not be loaded directly from URL: {e}]"

    def evaluate(self, job_text: str, url: str = "", company: str = "", role: str = "") -> Dict[str, Any]:
        """Performs deep evaluation, scoring from 1.0 to 5.0, and extracts targeted keywords."""
        text_lower = job_text.lower()

        # 1. Identify Target Tech Keywords
        target_skills_found = []
        for kw in self.KNOWN_TECH_KEYWORDS:
            pattern = r"\b" + re.escape(kw) + r"\b"
            if re.search(pattern, text_lower):
                target_skills_found.append(kw)

        # 2. Compare against Candidate Skills
        matched_skills = []
        missing_skills = []
        for kw in target_skills_found:
            is_matched = False
            for c_skill in self.flattened_candidate_skills:
                if kw in c_skill or c_skill in kw:
                    is_matched = True
                    break
            if is_matched:
                matched_skills.append(kw)
            else:
                missing_skills.append(kw)

        # 3. Check Hard Blockers
        detected_blockers = []
        for pattern, desc in self.HARD_BLOCKERS:
            if re.search(pattern, text_lower):
                detected_blockers.append(desc)

        # 4. Experience Level Detection
        is_senior = bool(re.search(r"\b(senior|lead|principal|staff|head of)\b", text_lower))
        is_junior_or_intern = bool(re.search(r"\b(junior|entry[- ]level|graduate|intern|internship|associate)\b", text_lower))

        # 5. Remote Work Match
        is_remote = bool(re.search(r"\b(remote|work from home|anywhere|telecommute|distributed)\b", text_lower))

        # 6. Calculate Dimension Scores (1.0 to 5.0 Scale)
        if target_skills_found:
            skill_ratio = len(matched_skills) / len(target_skills_found)
            tech_score = 1.0 + (skill_ratio * 4.0)
        else:
            tech_score = 3.5

        level_score = 4.5 if (is_junior_or_intern or not is_senior) else 3.0
        if is_senior and "lead" in text_lower:
            level_score = 2.2

        remote_score = 4.8 if is_remote else 3.2

        global_score = (tech_score * 0.45) + (level_score * 0.30) + (remote_score * 0.25)
        
        if detected_blockers:
            global_score = min(global_score, 2.0)

        global_score = round(max(1.0, min(5.0, global_score)), 1)

        # Recommendation
        if detected_blockers:
            recommendation = "DO NOT APPLY (Hard Blocker Detected)"
            decision = "REJECT"
        elif global_score >= 4.2:
            recommendation = "HIGH PRIORITY MATCH (Strongly Recommended)"
            decision = "STRONG_APPLY"
        elif global_score >= 3.4:
            recommendation = "SOLID MATCH (Recommended to Apply)"
            decision = "APPLY"
        elif global_score >= 2.5:
            recommendation = "MODERATE FIT (Apply with Tailored Customization)"
            decision = "CONSIDER"
        else:
            recommendation = "LOW FIT (Not Recommended)"
            decision = "SKIP"

        top_matched_keywords = matched_skills[:8] if matched_skills else ["Python", "Machine Learning", "FastAPI"]
        
        report_lines = [
            "=" * 72,
            f"JOB FIT EVALUATION REPORT: {role or 'Target Role'} @ {company or 'Target Company'}",
            "=" * 72,
            f"Global Fit Score: {global_score} / 5.0",
            f"Recommendation:   {recommendation}",
            f"Remote Policy:    {'Remote / Distributed' if is_remote else 'Onsite / Hybrid / Unspecified'}",
            f"Experience Fit:   {'Suitable (Entry/Mid/Flexible)' if not is_senior else 'Senior/Lead Role'}",
            "-" * 72,
            f"Matched Core Skills ({len(matched_skills)}): " + (", ".join(matched_skills) if matched_skills else "None explicitly listed"),
            f"Additional Requirements ({len(missing_skills)}): " + (", ".join(missing_skills[:6]) if missing_skills else "None"),
        ]

        if detected_blockers:
            report_lines.append("-" * 72)
            report_lines.append(f"Detected Potential Blockers:")
            for b in detected_blockers:
                report_lines.append(f"   * {b}")

        report_lines.append("=" * 72)
        report_text = "\n".join(report_lines)

        return {
            "score": global_score,
            "decision": decision,
            "recommendation": recommendation,
            "is_remote": is_remote,
            "is_senior": is_senior,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "top_keywords": top_matched_keywords,
            "blockers": detected_blockers,
            "report_text": report_text,
            "company": company,
            "role": role,
            "url": url
        }
