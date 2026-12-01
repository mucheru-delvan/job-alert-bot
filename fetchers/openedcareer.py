import json
import re
import time
from datetime import datetime

import requests

from models import Job

BASE_URL = "https://openedcareer.com/jobs"
PAGES = 3
HEADERS = {
    "User-Agent": "job-alert-bot (personal project; github.com/mucheru-delvan/job-alert-bot)"
}
JOB_PATTERN = re.compile(r'\\"job\\":(\{[^{}]*\})')
ID_PATTERN = re.compile(r"/jobs/(\d+)/")


def extract_items(html):
    items = []
    for raw in JOB_PATTERN.findall(html):
        try:
            items.append(json.loads(json.loads('"' + raw + '"')))
        except ValueError:
            continue
    return items


def open_to_kenya(item):
    if item.get("country") == "KE":
        return True
    if "KE" in (item.get("remoteCountries") or []):
        return True
    return "kenya" in (item.get("location") or "").lower()


def parse_jobs(items, now=None):
    now = now or datetime.now()
    jobs = []
    seen_ids = set()
    for item in items:
        match = ID_PATTERN.search(item.get("url") or "")
        if not match or not item.get("title"):
            continue
        job_id = match.group(1)
        if job_id in seen_ids or not open_to_kenya(item):
            continue
        seen_ids.add(job_id)
        jobs.append(
            Job(
                source="openedcareer-web",
                job_id=job_id,
                title=item["title"].strip(),
                url=item["url"],
                posted=now,
                company=item.get("company") or "",
                location=item.get("location") or "",
            )
        )
    return jobs


def fetch_jobs(pages=PAGES):
    items = []
    for page in range(1, pages + 1):
        response = requests.get(
            BASE_URL, params={"page": page}, headers=HEADERS, timeout=30
        )
        response.raise_for_status()
        found = extract_items(response.text)
        if not found:
            raise RuntimeError(
                f"No jobs found on page {page}; the site layout may have changed"
            )
        items.extend(found)
        if page < pages:
            time.sleep(1)
    return parse_jobs(items)