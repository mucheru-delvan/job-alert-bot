# Job Alert Bot

[![Job alerts](https://github.com/mucheru-delvan/job-alert-bot/actions/workflows/job-alerts.yml/badge.svg)](https://github.com/mucheru-delvan/job-alert-bot/actions/workflows/job-alerts.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Python bot that checks Kenyan job sources every morning and emails me only the new roles I care about: internships, graduate programmes, and entry-level tech jobs. I built it during my final year at university so I'd stop checking job boards by hand.

![Example digest email](docs/digest.png)

## How it works

```
sources  ->  Job objects  ->  filter  ->  dedupe  ->  digest email
```

1. **Fetch:** each source has its own fetcher that returns a list of `Job` objects.
   - **Opened Career:** reads the job data embedded in the site's listing pages (three pages per run).
   - **The Tech Hut:** reads the free jobs board's public JSON file and keeps Kenya and remote roles.
2. **Filter:** a job is kept if its title has a wanted word (python, software, cloud, ict, intern, graduate, trainee, and so on), has no excluded word (senior, head, sales, faculty, and so on), and its location is Kenya or open to Kenya.
3. **Cap:** at most three jobs per company, so one big employer can't fill the whole email.
4. **Dedupe:** each job has a key like `openedcareer-web:34394`. Keys already stored in `seen_jobs.json` are skipped.
5. **Notify:** one plain-text digest goes out over Gmail SMTP to one or more recipients.
6. **Schedule:** a GitHub Actions workflow runs it daily at 05:00 UTC (08:00 in Nairobi), with no server to maintain.

## Design decisions

- **Every source returns the same `Job` model.** The filter, dedupe, and email never know which website a job came from, so adding a source touches one file.
- **Parsing is separate from fetching.** Each fetcher has a pure `parse_jobs` function, so tests use real sample records and never need the network.
- **One broken source doesn't stop the others.** Each fetcher runs inside its own `try`/`except`. The run still ends with an error, so a failure shows up in Actions and isn't hidden.
- **Fetchers fail loudly.** When Opened Career changed its site, the old API started returning web pages. Now a page with zero jobs raises an error, so a layout change turns the run red instead of quietly producing empty digests.
- **Keywords match whole words only.** A plain substring check would match "International" for "intern". A regex word boundary prevents that.
- **Jobs are marked as seen only after the email is sent.** If sending fails, nothing is saved, so the same jobs are retried on the next run and never lost.
- **The seen file is committed back to the repo.** Actions runs on a fresh machine every time, so the workflow commits `seen_jobs.json` after each run to remember what it already sent.
- **Source names are part of the dedupe key.** Two sites can reuse the same ID numbers without clashing.
- **Old jobs are ignored.** Tech Hut records older than 45 days are skipped, which removes dead listings.
- **Credentials stay out of the code.** The email address and app password come from environment variables locally and from GitHub secrets in the workflow.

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

Send it for real:

```
uv run --env-file .env python main.py
```

## Run the tests

```
uv run pytest
```

The tests cover the filter, dedupe, digest builder, and both fetchers' parsing, using real sample records. None of them need internet.

## Run it on GitHub Actions

1. Fork or clone the repo to your own GitHub account.
2. Go to **Settings**, then **Secrets and variables**, then **Actions**.
3. Add the repository secrets `EMAIL_ADDRESS` and `EMAIL_APP_PASSWORD`, and optionally `EMAIL_TO`.
4. The workflow runs daily on a schedule. You can also start it by hand from the **Actions** tab.

## Add a new source

1. Check the site's `robots.txt` and terms, then look for a public API, a feed, or embedded data. Scraping HTML is the last resort.
2. Write `fetchers/<site>.py` with a pure `parse_jobs` function and a `fetch_jobs` function that returns `Job` objects.
3. Add one line to `SOURCES` in `main.py`.
4. Write tests from a real sample record, then check the result with `--dry-run`.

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
- Opened Career has no posting date in its data, so the bot records the day it first saw a job.
- The Opened Career fetcher reads data embedded in web pages. That's more fragile than an API, which is why it fails loudly.
- Keyword and exclude lists live in the code, not in a config file.
- State is a JSON file, which is fine for one user but not for many.
- Next: show application deadlines, group the email into sections (internships and graduate programmes, engineering and IT), and add a CI workflow that runs the tests on every push.

## Data sources and etiquette

The bot makes a few requests per day, with a timeout and a `User-Agent` that names the project. It only reads The Tech Hut's free public jobs file, not their paid member list.

## License

[MIT](LICENSE)