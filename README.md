# django-migration-live-progress

Follow SQLite and PostgreSQL migrations in your terminal. Django’s usual `migrate` command shows the current step, migration name and elapsed time.

![Django applying migration 71 of 185 in a Wagtail project](docs/images/migrate.png)

Install the app in your Django project.

```sh
uv add git+https://github.com/ArchiveBox/django-migration-live-progress.git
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
