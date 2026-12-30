# django-migration-live-progress

[![Tests](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

⏱️ Watch Django’s `migrate` command apply SQLite or PostgreSQL migrations. See the active step, migration name and elapsed time in your terminal.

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

Add `"django_migration_live_progress"` to `INSTALLED_APPS`, then run `uv run python manage.py migrate`.

Use `--verbosity 2` to keep the timing for each completed migration. Here’s a fresh Wagtail installation on SQLite.

![Wagtail migrations with row counts and completion times](docs/images/verbose.png)

During long statements, the reporter can show SQLite VM steps or PostgreSQL index and COPY progress. When output is redirected, it writes a status line to stderr every 30 seconds.

For a data migration that already knows the row count, wrap its iterator with `migration_rows`. The reporter uses that total for the progress bar and ETA.

```python
from django_migration_live_progress.progress import migration_rows

for row in migration_rows(rows.iterator(), total, "rows"):
    process(row)
```
