from datetime import datetime

from filters import filter_jobs, limit_per_company, matches
from models import Job


def make_job(title):
    return Job(
        source="test",
        job_id="1",
        title=title,
        url="https://example.com/job",
        posted=datetime(2026, 11, 10),
    )

    
def test_matches_keyword_case_insensitive():
    assert matches(make_job("PYTHON Developer"))


def test_no_match_returns_false():
    assert not matches(make_job("Waiter at CJ's"))

def test_whole_word_only():
    assert not matches(make_job("International Sales Lead"), keywords=["intern"])


def test_hyphenated_keyword():
    assert matches(make_job("Back-end Engineer"))


def test_filter_jobs_keeps_only_matches():
    jobs = [make_job("Python Developer"), make_job("Waiter"), make_job("DevOps Engineer")]
    result = filter_jobs(jobs)
    assert [j.title for j in result] == ["Python Developer", "DevOps Engineer"]

def test_excluded_word_blocks_match():
    assert not matches(make_job("Data Collectors at Jhpiego"))


def test_exclude_can_be_overridden():
    assert matches(make_job("Data Collectors"), exclude=[])


def test_exclude_is_whole_word_too():
    assert matches(make_job("Software Engineer, Salesforce"), exclude=["sales"])

def test_graduate_trainee_matches():
    assert matches(make_job("Graduate Trainee Programme at KCB"))


def test_internship_matches_without_tech_word():
    assert matches(make_job("Finance Internship at Safaricom"))


def test_international_is_not_an_intern():
    assert not matches(make_job("International Business Lead"))

def test_location_anywhere_is_allowed():
    job = Job("t", "1", "Software Engineer", "u", datetime(2026, 11, 10), location="Anywhere")
    assert matches(job)


def test_remote_in_one_other_country_is_blocked():
    job = Job("t", "1", "Software Engineer", "u", datetime(2026, 11, 10), location="Remote in USA")
    assert not matches(job)


def test_senior_roles_are_excluded():
    assert not matches(make_job("Senior Backend Engineer"))


def test_faculty_posts_are_excluded():
    assert not matches(make_job("FACULTY – IT, Computer Science"))

def test_south_africa_is_not_africa():
    job = Job("t", "1", "Software Engineer", "u", datetime(2026, 11, 10), location="Cape Town, South Africa")
    assert not matches(job)


def test_remote_africa_is_allowed():
    job = Job("t", "1", "Software Engineer", "u", datetime(2026, 11, 10), location="Remote, Africa")
    assert matches(job)

def job_at(company, n):
    return Job("t", str(n), "Engineer", "u", datetime(2026, 11, 10), company=company)


def test_limit_per_company_caps_each_company():
    jobs = [job_at("A", i) for i in range(5)] + [job_at("B", 9)]
    result = limit_per_company(jobs, limit=3)
    assert [j.company for j in result] == ["A", "A", "A", "B"]


def test_limit_per_company_keeps_jobs_without_company():
    jobs = [job_at("", i) for i in range(5)]
    assert len(limit_per_company(jobs, limit=3)) == 5