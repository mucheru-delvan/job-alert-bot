from datetime import datetime

from models import Job
from notifier import build_digest, parse_recipients


def make_job(title, job_id="1"):
    return Job(
        source="test",
        job_id=job_id,
        title=title,
        url=f"https://example.com/{job_id}",
        posted=datetime(2026, 11, 10, 18, 30),
    )


def test_subject_contains_job_count():
    jobs = [make_job("A", "1"), make_job("B", "2")]
    subject, _ = build_digest(jobs)
    assert "2" in subject


def test_body_contains_title_url_and_date():
    subject, body = build_digest([make_job("Python Developer")])
    assert "Python Developer" in body
    assert "https://example.com/1" in body
    assert "Posted: 10 Nov 2026" in body


def test_body_keeps_job_order():
    jobs = [make_job("First", "1"), make_job("Second", "2")]
    _, body = build_digest(jobs)
    assert body.index("First") < body.index("Second")

def test_body_includes_company_and_location_when_present():
    job = Job("t", "1", "Engineer", "https://example.com/1", datetime(2026, 11, 10), company="Canonical", location="Anywhere")
    _, body = build_digest([job])
    assert "Engineer at Canonical" in body
    assert "Location: Anywhere" in body


def test_body_omits_location_line_when_empty():
    _, body = build_digest([make_job("Engineer")])
    assert "Location:" not in body

def test_parse_recipients_splits_and_strips():
    assert parse_recipients("a@x.com, b@x.com , ,", "me@x.com") == ["a@x.com", "b@x.com"]


def test_parse_recipients_falls_back_when_empty():
    assert parse_recipients("", "me@x.com") == ["me@x.com"]
    assert parse_recipients(None, "me@x.com") == ["me@x.com"]