import re
import time
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from models import Job

BASE = "https://work.ke"
URLS = [
    f"{BASE}/jobs/junior-tech",
    f"{BASE}/jobs/internships",
    f"{BASE}/jobs/graduate-trainees",
    f"{BASE}/jobs/tech",
]
PAGES = 2
HEADERS = {
    "User-Agent": "job-alert-bot (personal project; github.com/mucheru-delvan/job-alert-bot)"
}
ID_PATTERN = re.compile(r"-([0-9a-f]{6})$")


def parse_cards(html):
    soup = BeautifulSoup(html, "html.parser")
    cards = []
    for tile in soup.select("a.job-tile"):
        href = tile.get("href") or ""
        heading = tile.find("h3")
        meta = tile.select_one(".job-tile-meta")
        if not href or heading is None or meta is None:
            continue
        employer, _, place = meta.get_text().partition(" · ")
        cards.append(
            {
                "href": href,
                "title": heading.get_text().strip(),
                "employer": employer.strip(),
                "place": place.strip(),
            }
        )
    return cards


def parse_jobs(cards, now=None):
    now = now or datetime.now()
    jobs = []
    seen_ids = set()
    for card in cards:
        match = ID_PATTERN.search(card["href"])
        if not match or not card["title"]:
            continue
        job_id = match.group(1)
        if job_id in seen_ids:
            continue
        seen_ids.add(job_id)
        employer = card["employer"]
        if employer.lower().startswith("employer not disclosed"):
            employer = ""
        place = card["place"]
        if "kenya" not in place.lower():
            place = f"{place}, Kenya" if place else "Kenya"
        jobs.append(
            Job(
                source="workke",
                job_id=job_id,
                title=card["title"],
                url=BASE + card["href"],
                posted=now,
                company=employer,
                location=place,
            )
        )
    return jobs


def fetch_jobs(urls=URLS, pages=PAGES):
    cards = []
    for url in urls:
        for page in range(1, pages + 1):
            page_url = url if page == 1 else f"{url}/page/{page}"
            response = requests.get(page_url, headers=HEADERS, timeout=30)
            if response.status_code == 404 and page > 1:
                break
            response.raise_for_status()
            found = parse_cards(response.text)
            if not found:
                if page == 1:
                    raise RuntimeError(
                        f"No jobs found at {page_url}; the site layout may have changed"
                    )
                break
            cards.extend(found)
            time.sleep(1)
    return parse_jobs(cards)
