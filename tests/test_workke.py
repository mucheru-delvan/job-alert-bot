from datetime import datetime

from fetchers.workke import parse_cards, parse_jobs

NOW = datetime(2026, 12, 31, 8, 0)

HTML = (
    '<div class="catalog-job-grid">'
    '<a class="job-tile" href="/jobs/ict-assistant-thika-water-and-sewerage-company-thiwasco-e59dfd">'
    '<span class="job-tile-meta">Thika Water and Sewerage Company (THIWASCO)<!-- --> · <!-- -->Thika</span>'
    '<h3 title="ICT Assistant">ICT Assistant</h3>'
    '<p class="job-tile-deadline">Closes Tuesday, 12 January 2027, 23:59 EAT</p>'
    '<strong>View role ↗</strong></a>'
    '<a class="job-tile" href="/jobs/graduate-software-engineer-open-source-and-linux-canonical-ubuntu-canonical-b66b73">'
    '<span class="job-tile-meta">Canonical<!-- --> · <!-- -->Home based - Worldwide</span>'
    '<h3 title="Graduate Software Engineer, Open Source and Linux, Canonical Ubuntu">'
    "Graduate Software Engineer, Open Source and Linux, Canonical Ubuntu</h3>"
    '<p class="job-tile-deadline">Deadline not published by employer</p></a>'
    '<a class="job-tile" href="/jobs/junior-software-developer-employer-not-disclosed-by-agency-4d8f60">'
    '<span class="job-tile-meta">Employer not disclosed by agency<!-- --> · <!-- -->Nairobi</span>'
    '<h3 title="Junior Software Developer">Junior Software Developer</h3></a>'
    '<a class="featured" href="/post-a-job#featured">Feature your role</a>'
    "</div>"
)


def test_parse_cards_reads_only_job_tiles():
    cards = parse_cards(HTML)
    assert len(cards) == 3
    assert cards[0]["title"] == "ICT Assistant"
    assert cards[0]["employer"] == "Thika Water and Sewerage Company (THIWASCO)"
    assert cards[0]["place"] == "Thika"


def test_parse_jobs_maps_fields():
    job = parse_jobs(parse_cards(HTML), now=NOW)[0]
    assert job.source == "workke"
    assert job.job_id == "e59dfd"
    assert job.company == "Thika Water and Sewerage Company (THIWASCO)"
    assert job.url == "https://work.ke/jobs/ict-assistant-thika-water-and-sewerage-company-thiwasco-e59dfd"
    assert job.posted == NOW


def test_kenya_is_added_to_towns():
    jobs = parse_jobs(parse_cards(HTML), now=NOW)
    assert jobs[0].location == "Thika, Kenya"
    assert jobs[1].location == "Home based - Worldwide, Kenya"


def test_agency_listing_has_no_company():
    jobs = parse_jobs(parse_cards(HTML), now=NOW)
    assert jobs[2].company == ""


def test_duplicate_cards_are_removed():
    cards = parse_cards(HTML)
    assert len(parse_jobs(cards + cards, now=NOW)) == 3
