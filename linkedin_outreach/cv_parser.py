"""Locate the CV/cover-letter files the main project already generated for a job.

Reads only local files in this repo (cv/, cover_letters/, job_search_tracker.csv).
No network access, no scraping.

`job_id` here is the slug the main project already uses in its filenames: for
`cv/main_fnz_lead_analyst_developer_java.tex` the job_id is
`fnz_lead_analyst_developer_java`.
"""

import csv
import os
from pathlib import Path
from typing import Optional

from pydantic import BaseModel


def _default_project_root() -> Path:
    env_root = os.environ.get("AI_JOB_SEARCH_ROOT")
    if env_root:
        return Path(env_root).resolve()
    # linkedin_outreach/ lives at the root of the ai-job-search repo.
    return Path(__file__).resolve().parent.parent


PROJECT_ROOT = _default_project_root()
CV_DIR = PROJECT_ROOT / "cv"
COVER_LETTER_DIR = PROJECT_ROOT / "cover_letters"
TRACKER_CSV = PROJECT_ROOT / "job_search_tracker.csv"


class JobDocuments(BaseModel):
    job_id: str
    cv_pdf: Optional[str] = None
    cover_letter_pdf: Optional[str] = None
    cv_tex: Optional[str] = None
    cover_letter_tex: Optional[str] = None

    @property
    def cv_ready(self) -> bool:
        return self.cv_pdf is not None

    @property
    def cover_letter_ready(self) -> bool:
        return self.cover_letter_pdf is not None


def find_job_documents(job_id: str) -> JobDocuments:
    """Return absolute paths to the CV/cover-letter files for `job_id`, if present."""
    cv_pdf = CV_DIR / f"main_{job_id}.pdf"
    cv_tex = CV_DIR / f"main_{job_id}.tex"
    cl_pdf = COVER_LETTER_DIR / f"cover_{job_id}.pdf"
    cl_tex = COVER_LETTER_DIR / f"cover_{job_id}.tex"
    return JobDocuments(
        job_id=job_id,
        cv_pdf=str(cv_pdf.resolve()) if cv_pdf.exists() else None,
        cover_letter_pdf=str(cl_pdf.resolve()) if cl_pdf.exists() else None,
        cv_tex=str(cv_tex.resolve()) if cv_tex.exists() else None,
        cover_letter_tex=str(cl_tex.resolve()) if cl_tex.exists() else None,
    )


def lookup_job_metadata(job_id: str) -> Optional[dict]:
    """Find the company/role for `job_id` in job_search_tracker.csv, if it's there."""
    if not TRACKER_CSV.exists():
        return None
    needle = f"main_{job_id}"
    with TRACKER_CSV.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if needle in (row.get("cv_file") or ""):
                return {
                    "company": row.get("company") or None,
                    "role": row.get("role") or None,
                }
    return None
