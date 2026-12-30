# django-migration-live-progress

[![Tests](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

⏱️ Wagtail is a publishing system built on Django. Setting up the site below takes 185 steps. Django calls each set of changes a **migration**. A migration might create a table for users or update thousands of existing records.

Django’s `migrate` command prints the name of each migration when it starts. If one takes minutes, it can be hard to tell whether the database is still working. This app shows the active step, elapsed time and estimated time remaining in the same terminal.

![Django applying migration 71 of 185 in a Wagtail project](docs/images/migrate.png)

Install the app in your Django project.

```sh
uv add git+https://github.com/ArchiveBox/django-migration-live-progress.git
```

```mermaid
flowchart LR
    A["Django migration plan"] --> B["Active migration"]
    B -->|Terminal| C["Live progress and ETA"]
    B -->|Redirected output| D["Periodic status on stderr"]
```

Add `"django_migration_live_progress"` to `INSTALLED_APPS` in your project’s `settings.py`. To preview the changes for Django’s admin pages, run `uv run python manage.py migrate admin --plan`. Django lists the tables and fields it would change.

![Django’s migration plan for the admin app, including the user and group tables it needs](docs/images/plan.png)

Run `uv run python manage.py migrate` to apply all pending migrations. The progress display starts automatically on SQLite and PostgreSQL.

Use `--verbosity 2` to keep the timing for each completed migration. Here’s a fresh Wagtail installation on SQLite.

![Wagtail migrations with row counts and completion times](docs/images/verbose.png)

During long statements, the reporter can show SQLite VM steps or PostgreSQL index and COPY progress. When output is redirected, it writes a status line to stderr every 30 seconds.

For a data migration that already knows the row count, wrap its iterator with `migration_rows`. The reporter uses that total for the progress bar and ETA.

```python
from django_migration_live_progress.progress import migration_rows

for row in migration_rows(rows.iterator(), total, "rows"):
    process(row)
```

See Django’s [migration guide](https://docs.djangoproject.com/en/5.2/topics/migrations/) and [ArchiveBox’s migration progress code](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/misc/progress.py). For building your own management command with formatted terminal output, see django-rich ([PyPI](https://pypi.org/project/django-rich/), [GitHub](https://github.com/adamchainz/django-rich)).
