import json
from datetime import datetime

from fetchers.openedcareer import extract_items, parse_jobs

NOW = datetime(2026, 12, 1, 8, 0)

KENYA_JOB = {
    "title": "Science Communications Officer",
    "company": "Science for Africa Foundation",
    "location": "Nairobi",
    "deadline": "2026-12-14T00:00:00.000Z",
    "url": "https://openedcareer.com/jobs/34394/science-communications-officer-science-for-africa-foundation",
    "city": "Nairobi",
    "country": "KE",
    "remote": False,
    "remoteCountries": [],
    "category": "Administration",
    "employmentType": "full_time",
}

REMOTE_JOB = {
    "title": "P&C Design and Change Management Specialist",
    "company": "International Rescue Committee",
    "location": "Remote · open to Kenya",
    "deadline": None,
    "url": "https://openedcareer.com/jobs/34067/p-c-design-and-change-management-specialist-international-rescue-committee",
    "city": "Beirut",
    "country": "LB",
    "remote": True,
    "remoteCountries": ["CO", "KE", "LB"],
    "category": None,
    "employmentType": "full_time",
}


def test_extract_items_reads_embedded_job():
    html = "junk " + '\\"job\\":' + json.dumps(KENYA_JOB).replace('"', '\\"') + " junk"
    assert extract_items(html) == [KENYA_JOB]


def test_parse_jobs_maps_fields():
    job = parse_jobs([KENYA_JOB], now=NOW)[0]
    assert job.source == "openedcareer-web"
    assert job.job_id == "34394"
    assert job.title == "Science Communications Officer"
    assert job.company == "Science for Africa Foundation"
    assert job.location == "Nairobi"
    assert job.posted == NOW


def test_remote_job_open_to_kenya_is_kept():
    assert len(parse_jobs([REMOTE_JOB], now=NOW)) == 1


def test_remote_job_for_other_countries_is_dropped():
    other = {
        **REMOTE_JOB,
        "location": "Remote · Colombia",
        "remoteCountries": ["CO"],
    }
    assert parse_jobs([other], now=NOW) == []


def test_job_without_id_in_url_is_skipped():
    broken = {**KENYA_JOB, "url": "https://openedcareer.com/other"}
    assert parse_jobs([broken], now=NOW) == []


def test_duplicates_in_one_run_are_removed():
    assert len(parse_jobs([KENYA_JOB, KENYA_JOB], now=NOW)) == 1