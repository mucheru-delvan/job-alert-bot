import re

KEYWORDS = [
    "backend", "back-end", "python", "django", "software",
    "developer", "engineer", "it support", "devops", "data",
    "cloud", "api", "ict", "technical support","network", "systems", "sysadmin",
]

PROGRAMS = [
    "intern", "interns", "internship", "internships",
    "attachment", "trainee", "trainees",
    "graduate", "graduates", "apprenticeship",
]

EXCLUDE = [
    "collector", "collectors", "supplier", "protection",
    "sales", "civil", "mechanical",
    "faculty", "lecturer", "professor",
    "senior", "staff", "principal", "head", "director", "chief",
    "manager", "lead", "architect",
]

LOCATIONS = ["kenya", "nairobi", "emea", "global", "worldwide", "anywhere"]


def contains_word(text, words):
    for word in words:
        pattern = r"\b" + re.escape(word) + r"\b"
        if re.search(pattern, text):
            return True
    return False


def location_ok(job, locations=LOCATIONS):
    if not job.location:
        return True
    location = job.location.lower()
    if contains_word(location, locations):
        return True
    location = location.replace("south africa", "")
    return contains_word(location, ["africa"])


def matches(job, keywords=KEYWORDS, exclude=EXCLUDE, locations=LOCATIONS, programs=PROGRAMS):
    title = job.title.lower()
    wanted = contains_word(title, keywords) or contains_word(title, programs)
    return (
        wanted
        and not contains_word(title, exclude)
        and location_ok(job, locations)
    )


def filter_jobs(jobs, keywords=KEYWORDS, exclude=EXCLUDE, locations=LOCATIONS, programs=PROGRAMS):
    return [job for job in jobs if matches(job, keywords, exclude, locations, programs)]

def limit_per_company(jobs, limit=3):
    counts = {}
    kept = []
    for job in jobs:
        if not job.company:
            kept.append(job)
            continue
        counts[job.company] = counts.get(job.company, 0) + 1
        if counts[job.company] <= limit:
            kept.append(job)
    return kept
