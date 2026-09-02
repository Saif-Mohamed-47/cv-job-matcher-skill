import requests
import json
import re
from typing import List, Dict, Any

def fetch_remotive_jobs(search_query: str = "python") -> List[Dict[str, Any]]:
    """Fetch live remote jobs from Remotive API."""
    url = f"https://remotive.com/api/remote-jobs?search={search_query}"
    results = []
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            jobs = data.get("jobs", [])
            for job in jobs:
                results.append({
                    "id": f"remotive_{job.get('id')}",
                    "title": job.get("title"),
                    "company": job.get("company_name"),
                    "location": job.get("candidate_required_location", "Remote Worldwide"),
                    "url": job.get("url"),
                    "category": job.get("category"),
                    "job_type": job.get("job_type"),
                    "published_at": job.get("publication_date", "")[:10],
                    "tags": job.get("tags", []),
                    "source": "Remotive",
                    "description": re.sub(r'<[^>]+>', ' ', job.get("description", ""))[:300]
                })
    except Exception as e:
        print(f"[JOB FINDER] Remotive fetch error: {e}")
    return results

def fetch_arbeitnow_jobs(search_query: str = "python") -> List[Dict[str, Any]]:
    """Fetch live remote jobs from Arbeitnow API."""
    url = f"https://www.arbeitnow.com/api/job-board-api?search={search_query}"
    results = []
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            jobs = data.get("data", [])
            for job in jobs:
                if job.get("remote"):
                    results.append({
                        "id": f"arbeit_{job.get('slug')}",
                        "title": job.get("title"),
                        "company": job.get("company_name"),
                        "location": job.get("location", "Remote"),
                        "url": job.get("url"),
                        "category": "Engineering / AI",
                        "job_type": "Remote / Full-time",
                        "published_at": job.get("created_at", "")[:10] if isinstance(job.get("created_at"), str) else "",
                        "tags": job.get("tags", []),
                        "source": "Arbeitnow",
                        "description": re.sub(r'<[^>]+>', ' ', job.get("description", ""))[:300]
                    })
    except Exception as e:
        print(f"[JOB FINDER] Arbeitnow fetch error: {e}")
    return results

def fetch_jobicy_jobs(search_query: str = "ai") -> List[Dict[str, Any]]:
    """Fetch live remote jobs from Jobicy API."""
    url = f"https://jobicy.com/api/v2/remote-jobs?count=20&tag={search_query}"
    results = []
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            jobs = data.get("jobs", [])
            for job in jobs:
                results.append({
                    "id": f"jobicy_{job.get('id')}",
                    "title": job.get("jobTitle"),
                    "company": job.get("companyName"),
                    "location": job.get("jobGeo", "Anywhere (100% Remote)"),
                    "url": job.get("url"),
                    "category": job.get("jobIndustry", "AI / Dev"),
                    "job_type": job.get("jobType", "Full-Time"),
                    "published_at": job.get("pubDate", "")[:10],
                    "tags": [job.get("jobLevel", "")] if job.get("jobLevel") else [],
                    "source": "Jobicy",
                    "description": re.sub(r'<[^>]+>', ' ', job.get("jobDescription", ""))[:300]
                })
    except Exception as e:
        print(f"[JOB FINDER] Jobicy fetch error: {e}")
    return results

def search_live_jobs(keywords: List[str] = None, limit: int = 15) -> List[Dict[str, Any]]:
    """Aggregate real remote job openings matching AI, Python, and Machine Learning criteria."""
    if not keywords:
        keywords = ["python", "ai", "machine learning"]
    
    all_jobs = []
    seen_urls = set()
    
    for kw in keywords:
        # Fetch from multiple live sources
        remotive_jobs = fetch_remotive_jobs(kw)
        arbeit_jobs = fetch_arbeitnow_jobs(kw)
        jobicy_jobs = fetch_jobicy_jobs(kw)
        
        for job in remotive_jobs + arbeit_jobs + jobicy_jobs:
            url = job.get("url")
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_jobs.append(job)
    
    # Sort by relevance to AI/Python
    def score_job(j):
        title = (j.get("title") or "").lower()
        desc = (j.get("description") or "").lower()
        score = 0
        if any(k in title for k in ["ai", "machine learning", "ml", "python", "data"]):
            score += 5
        if any(k in desc for k in ["python", "fastapi", "pytorch", "agent", "mcp", "llm"]):
            score += 3
        return score

    all_jobs.sort(key=score_job, reverse=True)
    return all_jobs[:limit]

if __name__ == "__main__":
    print("[SEARCHING LIVE REMOTE JOBS...]")
    jobs = search_live_jobs(keywords=["python", "ai", "machine learning"], limit=10)
    print(f"Found {len(jobs)} live postings:")
    for idx, j in enumerate(jobs, 1):
        print(f"{idx}. [{j['source']}] {j['title']} @ {j['company']} ({j['location']})")
        print(f"   URL: {j['url']}")
