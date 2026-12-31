import sys

from fetchers import openedcareer, techhut, workke
from filters import filter_jobs, limit_per_company
from notifier import build_digest, send_email
from seen import job_key, load_seen, new_jobs, save_seen

SOURCES = {
    "openedcareer": openedcareer.fetch_jobs,
    "techhut": techhut.fetch_jobs,
    "workke": workke.fetch_jobs,
}

dry_run = "--dry-run" in sys.argv

seen = load_seen()
jobs = []
failed = []

for name, fetch in SOURCES.items():
    try:
        batch = fetch()
        print(f"{name}: {len(batch)} jobs")
        jobs.extend(batch)
    except Exception as error:
        failed.append(name)
        print(f"{name} failed: {error}")

matched = filter_jobs(jobs)
fresh = limit_per_company(new_jobs(matched, seen))

print(f"{len(fresh)} new jobs ({len(matched)} matched of {len(jobs)} fetched)")

if fresh:
    subject, body = build_digest(fresh)
    if dry_run:
        print()
        print(subject)
        print()
        print(body)
    else:
        send_email(subject, body)
        seen.update(job_key(job) for job in fresh)
        save_seen(seen)

if failed:
    print(f"::warning::Sources failed: {', '.join(failed)}")
    if len(failed) == len(SOURCES):
        sys.exit(1)