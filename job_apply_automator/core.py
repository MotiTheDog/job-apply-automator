from __future__ import annotations

import csv
import html
import json
import re
import sqlite3
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

import yaml

DB_PATH = Path("applications.db")

DEFAULT_PROFILE = {
    "name": "Gaurav Patil",
    "email": "your.email@example.com",
    "phone": "+91-XXXXXXXXXX",
    "location": "India / Remote",
    "linkedin": "https://www.linkedin.com/in/your-profile",
    "github": "https://github.com/MotiTheDog",
    "portfolio": "https://www.gaurav.social",
    "resume_path": "./resume.pdf",
    "headline": "AI Engineer building healthcare AI agents, RAG systems, and full-stack AI products",
    "skills": [
        "Python", "FastAPI", "React", "Next.js", "LLM apps", "AI agents",
        "RAG", "LangGraph", "healthcare AI", "medical documentation", "automation"
    ],
    "projects": [
        "OrthoAgent / OrthoAssist: orthopedic AI copilot with X-ray fracture detection, structured reports, and doctor-in-the-loop guidance",
        "AI-powered arXiv reader with on-device summaries",
        "Resume Coach SaaS with AI review workflow"
    ]
}

FIT_KEYWORDS = {
    "healthcare": 5,
    "clinical": 4,
    "medical": 4,
    "doctor": 3,
    "patient": 3,
    "rcm": 5,
    "prior auth": 5,
    "claims": 4,
    "billing": 4,
    "ai agent": 5,
    "agents": 4,
    "llm": 4,
    "rag": 4,
    "python": 3,
    "fastapi": 3,
    "react": 3,
    "next.js": 3,
    "workflow": 3,
    "automation": 4,
    "radiology": 5,
    "orthopedic": 5,
    "scribe": 3,
}

@dataclass
class Job:
    id: str
    company: str
    title: str
    url: str
    location: str = ""
    description: str = ""


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "job"


def load_profile(path: str | Path = "profile.yaml") -> dict:
    p = Path(path)
    if not p.exists():
        return DEFAULT_PROFILE.copy()
    return yaml.safe_load(p.read_text()) or DEFAULT_PROFILE.copy()


def write_default_profile(path: str | Path) -> Path:
    p = Path(path)
    p.write_text(yaml.safe_dump(DEFAULT_PROFILE, sort_keys=False), encoding="utf-8")
    return p


def read_jobs_csv(path: str | Path) -> list[Job]:
    jobs: list[Job] = []
    with Path(path).open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            company = row.get("company", "").strip()
            title = row.get("title", "").strip()
            jid = row.get("id", "").strip() or slugify(f"{company}-{title}")
            jobs.append(Job(
                id=jid,
                company=company,
                title=title,
                url=row.get("url", "").strip(),
                location=row.get("location", "").strip(),
                description=row.get("description", "").strip(),
            ))
    return jobs


def connect(db_path: str | Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
      id TEXT PRIMARY KEY,
      company TEXT NOT NULL,
      title TEXT NOT NULL,
      url TEXT,
      location TEXT,
      description TEXT,
      score INTEGER DEFAULT 0,
      status TEXT DEFAULT 'new',
      notes TEXT DEFAULT ''
    )
    """)
    conn.commit()
    return conn


def import_jobs(jobs: Iterable[Job], db_path: str | Path = DB_PATH) -> int:
    conn = connect(db_path)
    count = 0
    for job in jobs:
        conn.execute(
            """INSERT INTO jobs(id, company, title, url, location, description)
               VALUES(?,?,?,?,?,?)
               ON CONFLICT(id) DO UPDATE SET
                 company=excluded.company,title=excluded.title,url=excluded.url,
                 location=excluded.location,description=excluded.description""",
            (job.id, job.company, job.title, job.url, job.location, job.description),
        )
        count += 1
    conn.commit()
    conn.close()
    return count


def score_job(job: Job, profile: dict | None = None) -> int:
    text = f"{job.company} {job.title} {job.location} {job.description}".lower()
    score = 0
    for kw, weight in FIT_KEYWORDS.items():
        if kw in text:
            score += weight
    if profile:
        for skill in profile.get("skills", []):
            if str(skill).lower() in text:
                score += 2
    return score


def rank_jobs(db_path: str | Path = DB_PATH, profile_path: str | Path = "profile.yaml") -> list[dict]:
    profile = load_profile(profile_path)
    conn = connect(db_path)
    rows = conn.execute("SELECT id,company,title,url,location,description,status FROM jobs").fetchall()
    ranked=[]
    for r in rows:
        job = Job(id=r[0], company=r[1], title=r[2], url=r[3], location=r[4], description=r[5])
        score = score_job(job, profile)
        conn.execute("UPDATE jobs SET score=? WHERE id=?", (score, job.id))
        ranked.append({"id": job.id, "company": job.company, "title": job.title, "url": job.url, "location": job.location, "score": score, "status": r[6]})
    conn.commit()
    conn.close()
    return sorted(ranked, key=lambda x: x["score"], reverse=True)


def get_job(job_id: str, db_path: str | Path = DB_PATH) -> Job:
    conn = connect(db_path)
    row = conn.execute("SELECT id,company,title,url,location,description FROM jobs WHERE id=?", (job_id,)).fetchone()
    conn.close()
    if not row:
        raise KeyError(f"Job not found: {job_id}")
    return Job(*row)


def generate_application(job_id: str, profile_path: str | Path = "profile.yaml", db_path: str | Path = DB_PATH, out_dir: str | Path = "applications") -> Path:
    profile = load_profile(profile_path)
    job = get_job(job_id, db_path)
    out = Path(out_dir) / job.id
    out.mkdir(parents=True, exist_ok=True)
    skills = ", ".join(profile.get("skills", [])[:8])
    projects = "\n".join(f"- {p}" for p in profile.get("projects", []))
    cover = f"""Hi {job.company} team,

I’m {profile.get('name')} — {profile.get('headline')}.

I’m interested in the {job.title} role because your work appears aligned with healthcare workflows, AI agents, and practical automation. My strongest fit is building production-style AI systems with {skills}.

Relevant proof-of-work:
{projects}

For this role, I can contribute by building workflow agents, HITL review systems, structured clinical/document outputs, automation dashboards, and evaluation harnesses around healthcare operations.

Portfolio: {profile.get('portfolio')}
GitHub: {profile.get('github')}
LinkedIn: {profile.get('linkedin')}

Best,
{profile.get('name')}
"""
    autofill = {
        "name": profile.get("name"),
        "email": profile.get("email"),
        "phone": profile.get("phone"),
        "location": profile.get("location"),
        "linkedin": profile.get("linkedin"),
        "github": profile.get("github"),
        "portfolio": profile.get("portfolio"),
        "cover_letter": cover,
        "resume_path": profile.get("resume_path"),
        "job": asdict(job),
    }
    (out / "cover_letter.txt").write_text(cover, encoding="utf-8")
    (out / "autofill.json").write_text(json.dumps(autofill, indent=2), encoding="utf-8")
    (out / "README.md").write_text(f"# Application Packet: {job.company} — {job.title}\n\n- URL: {job.url}\n- Status: draft\n\nReview `cover_letter.txt` and use `autofill.json` with the browser extension.\n", encoding="utf-8")
    conn = connect(db_path)
    conn.execute("UPDATE jobs SET status=? WHERE id=?", ("packet_generated", job.id))
    conn.commit(); conn.close()
    return out


def render_dashboard(db_path: str | Path = DB_PATH, out: str | Path = "dashboard.html") -> Path:
    ranked = rank_jobs(db_path)
    rows = []
    for j in ranked:
        rows.append(f"<tr><td>{html.escape(str(j['score']))}</td><td>{html.escape(j['company'])}</td><td>{html.escape(j['title'])}</td><td>{html.escape(j['location'] or '')}</td><td>{html.escape(j['status'])}</td><td><a href='{html.escape(j['url'])}'>Open</a></td><td><code>job-auto generate --job-id {html.escape(j['id'])}</code></td></tr>")
    doc = f"""<!doctype html><html><head><meta charset='utf-8'><title>Job Apply Automator</title>
<style>body{{font-family:Inter,system-ui,sans-serif;background:#0b1020;color:#eef;margin:30px}}table{{width:100%;border-collapse:collapse}}td,th{{border-bottom:1px solid #28304c;padding:10px;text-align:left}}a{{color:#7dd3fc}}code{{background:#141b34;padding:3px 6px;border-radius:6px}}.card{{background:#111936;border:1px solid #28304c;border-radius:18px;padding:20px}}</style></head><body><h1>Job Apply Automator</h1><div class='card'><p>Zero API keys. Zero tokens. Review-first applications.</p><table><thead><tr><th>Score</th><th>Company</th><th>Title</th><th>Location</th><th>Status</th><th>URL</th><th>Action</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></body></html>"""
    p = Path(out); p.write_text(doc, encoding="utf-8"); return p
