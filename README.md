# Job Alert Bot

[![Job alerts](https://github.com/mucheru-delvan/job-alert-bot/actions/workflows/job-alerts.yml/badge.svg)](https://github.com/mucheru-delvan/job-alert-bot/actions/workflows/job-alerts.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Python bot that checks Kenyan job sources every morning and emails me only the new roles I care about: internships, graduate programmes, and entry-level tech jobs. I built it during my final year at university so I'd stop checking job boards by hand.

![Example digest email](docs/digest.png)

## How it works

```
sources  ->  Job objects  ->  filter  ->  per-company cap  ->  dedupe  ->  digest email
```

1. **Fetch:** each source has its own fetcher that returns a list of `Job` objects.
   - **The Tech Hut:** reads the free jobs board's public JSON file and keeps Kenya and remote roles from the last 45 days.
   - **work.ke:** parses the HTML job cards on its tech, junior tech, internship and graduate trainee pages.
   - **Opened Career:** reads the job data embedded in its Kenya listing pages. This source runs from my laptop, not the cloud (see below).
2. **Filter:** a job is kept if it is an internship, or its title has a wanted word (python, software, cloud, ict, graduate, trainee, and so on). It is dropped if the title has an excluded word (senior, head, sales, faculty, and so on), or if its location is not Kenya or open to Kenya.
3. **Cap:** at most three jobs per company per run, so one big employer can't fill the whole email. The rest arrive on later days.
4. **Dedupe:** each job has a key like `workke:e59dfd`. Keys already stored in the seen file are skipped.
5. **Notify:** one plain-text digest goes out over Gmail SMTP to one or more recipients.
6. **Schedule:** a GitHub Actions workflow runs the cloud sources daily at 05:00 UTC (08:00 in Nairobi), with no server to maintain.

## Design decisions

- **Every source returns the same `Job` model.** The filter, cap, dedupe, and email never know which website a job came from, so adding a source touches one file and one line in `main.py`.
- **Parsing is separate from fetching.** Each fetcher has a pure parsing function, so tests use real sample records and never need the network.
- **Sources can be chosen at run time.** `--sources=techhut,workke` runs only those fetchers. The workflow runs the cloud sources, and my laptop runs the rest.
- **One broken source doesn't stop the others.** Each fetcher runs inside its own `try`/`except`. A partial failure shows up as a warning on the run. The run only fails when every source fails.
- **Fetchers fail loudly.** When Opened Career rebuilt its site, the old API started returning web pages. A page with zero jobs now raises an error, so a layout change shows up in the logs and not as a silently empty digest.
- **I respect blocks instead of working around them.** Opened Career returns HTTP 403 to GitHub's servers but not to a home connection. I didn't try proxies or disguised headers. That source runs on my laptop instead, with its own seen file, so the two machines never fight over one state file.
- **Keywords match whole words only.** A plain substring check would match "International" for "intern". A regex word boundary prevents that.
- **Internships are recognised by the data, not the title.** Opened Career marks employment type, and many internship titles are only department names. The fetcher adds an "(Internship)" label so the email makes sense.
- **Jobs are marked as seen only after the email is sent.** If sending fails, nothing is saved, so the same jobs are retried on the next run and never lost.
- **The seen file is committed back to the repo.** Actions runs on a fresh machine every time, so the workflow commits `seen_jobs.json` after each run, even when an earlier step fails.
- **Source names are part of the dedupe key.** Two sites can reuse the same ID numbers without clashing.
- **Credentials stay out of the code.** The email address and app password come from environment variables locally and from GitHub secrets in the workflow. An empty `EMAIL_TO` falls back to the sender, because GitHub passes a missing secret as an empty string.
- **Runs queue instead of overlapping,** and each has a ten-minute timeout.

## Run it locally

```
git clone https://github.com/mucheru-delvan/job-alert-bot.git
cd job-alert-bot
uv sync
```

Create a `.env` file:

```
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_APP_PASSWORD=your_16_character_app_password
EMAIL_TO=you@gmail.com,friend@gmail.com
```

`EMAIL_TO` is optional. Without it, the digest goes to `EMAIL_ADDRESS`. The app password needs 2-Step Verification turned on in your Google account.

Preview the digest without sending anything or saving state:

```
uv run python main.py --dry-run
```

Run only some sources:

```
uv run python main.py --sources=techhut,workke --dry-run
```

Send it for real:

```
uv run --env-file .env python main.py
```

To keep a separate seen file, set `SEEN_FILE`. For example, my laptop run for Opened Career uses `SEEN_FILE=seen_local.json`, which is git-ignored.

## Run the tests

```
uv run pytest
```

The tests cover the filter, the company cap, dedupe, the digest builder, and each fetcher's parsing, using real sample records. None of them need internet.

## Run it on GitHub Actions

1. Fork or clone the repo to your own GitHub account.
2. Go to **Settings**, then **Secrets and variables**, then **Actions**.
3. Add the repository secrets `EMAIL_ADDRESS` and `EMAIL_APP_PASSWORD`, and optionally `EMAIL_TO`.
4. The workflow runs daily on a schedule and passes `--sources=techhut,workke`. You can also start it by hand from the **Actions** tab.

## Add a new source

1. Check the site's `robots.txt` and terms, then look for a public API, a feed, or embedded data. Scraping HTML is the last resort.
2. Write `fetchers/<site>.py` with a pure parsing function and a `fetch_jobs` function that returns `Job` objects.
3. Add one line to `SOURCES` in `main.py`.
4. Write tests from a real sample record, then check the result with `--dry-run`.
5. Probe the site from GitHub's servers before adding it to the workflow. Some sites refuse cloud traffic.

## Project layout

```
fetchers/       one module per source
filters.py      keyword, exclude, location and per-company rules
seen.py         saved job keys for dedupe
notifier.py     digest text and SMTP sending
models.py       the Job dataclass
main.py         runs the whole pipeline
tests/          pytest tests
```

## Limitations and next steps

- Matching uses job titles only, so a good job with a vague title can be missed, and some noise gets through.
- Opened Career and work.ke don't give a posting date, so the bot records the day it first saw each job.
- The same job can arrive from two sources. A cross-source dedupe (company plus title) is not built yet.
- Opened Career refuses requests from GitHub's servers, so it only runs from my laptop.
- The Opened Career and work.ke fetchers read page markup, which is more fragile than an API. That's why they fail loudly.
- Keyword and exclude lists live in the code, not in a config file.
- State is a JSON file, which is fine for one user but not for many.
- Next: show application deadlines, group the email into sections (internships and graduate programmes, engineering and IT), and add a CI workflow that runs the tests on every push.

## Data sources and etiquette

The bot makes a few requests per source per day, with a timeout, a one-second pause between pages, and a `User-Agent` that names the project. It only reads The Tech Hut's free public jobs file, not their paid member list. When a site blocks automated access, I stop and don't try to get around it.

## License

[MIT](LICENSE)