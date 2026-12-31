# django-migration-live-progress

[![Tests](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

⏱️ **See what Django is doing during a database migration.** A migration can spend minutes copying rows or building an index. Follow the current operation and table in the terminal, or read periodic updates in deployment logs.

- **Track a deployment or rollback.** See the current migration, its position in Django’s plan, elapsed time and an estimate of time remaining as work completes.
- **SQLite** shows database execution steps while a long statement runs.
- **PostgreSQL** reports progress during index creation and `COPY`.
- **Python data migrations** can count rows as your code processes them.

![Django applying migration 71 of 185 in a Wagtail project](https://raw.githubusercontent.com/ArchiveBox/django-migration-live-progress/main/docs/images/migrate.png)

1. **Install**

   ```sh
   uv add git+https://github.com/ArchiveBox/django-migration-live-progress.git
   ```

2. **`settings.py`**

   ```python
   INSTALLED_APPS.insert(0, "django_migration_live_progress")
   ```

3. **Preview and apply pending changes**

   ```sh
   uv run python manage.py migrate --plan
   uv run python manage.py migrate
   ```

![Django’s migration plan for the admin app, including the user and group tables it needs](https://raw.githubusercontent.com/ArchiveBox/django-migration-live-progress/main/docs/images/plan.png)

Use `--verbosity 2` to keep each migration’s completion time in the output.

![Wagtail migrations with row counts and completion times](https://raw.githubusercontent.com/ArchiveBox/django-migration-live-progress/main/docs/images/verbose.png)

```mermaid
flowchart LR
    A["Django migration plan"] --> B["Active migration"]
    B -->|Terminal| C["Live progress and ETA"]
    B -->|Redirected output| D["Periodic status on stderr"]
```

A data migration can show its own progress while Django runs a single `RunPython` operation.

```python
from django_migration_live_progress.progress import migration_rows


def normalize_postcodes(apps, schema_editor):
    Address = apps.get_model("shipping", "Address")
    addresses = Address.objects.using(schema_editor.connection.alias).filter(postcode__isnull=False)
    for address in migration_rows(addresses.iterator(), addresses.count(), "addresses"):
        address.postcode = address.postcode.strip().upper()
        address.save(using=schema_editor.connection.alias, update_fields=["postcode"])
```

[ArchiveBox migrations](https://github.com/ArchiveBox/ArchiveBox/blob/dev/archivebox/misc/db.py) · [Django migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/) · Terminal formatting with django-rich ([PyPI](https://pypi.org/project/django-rich/), [GitHub](https://github.com/adamchainz/django-rich))

## API Reference

[`manage.py migrate`](#managepy-migrate) · [`migration_name`](#migration_name) · [`migration_progress`](#migration_progress) · [`migration_rows`](#migration_rows)

### `manage.py migrate`

| Where you run [`migrate`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/management/commands/migrate.py) | What you see |
|---|---|
| Interactive terminal | A live progress bar for the selected database and migration target |
| Deployment logs | Django’s usual output plus a status line on `stderr` every 30 seconds |
| `--plan`, `--check` or `--verbosity 0` | Django’s standard output for that option |

- Select a database with `--database`, for example `uv run python manage.py migrate --database=reporting`.
- Set `MIGRATION_PROGRESS = {"enabled": False}` in `settings.py` to turn off the interactive display.
- For deployment checks, [`migration_graph_state`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/history.py#L53) compares migration files with database history and returns pending migrations, missing files and rollback targets by app. It accounts for squashed migrations.

### `migration_name`

[`from django_migration_live_progress.history import migration_name`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/history.py#L37)

Expand a short progress label such as `auth.0001` to the full migration name.

The original label is returned unless exactly one installed migration matches.

`migration_name(label: str) -> str`

### `migration_progress`

[`from django_migration_live_progress.progress import migration_progress`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L468)

Count work in your own management command. For example, an export can advance once for each invoice written to a CSV file.

```python
from django_migration_live_progress.progress import migration_progress

with migration_progress("Exporting invoices", invoices.count(), "invoices") as progress:
    for invoice in invoices.iterator():
        writer.writerow([invoice.number, invoice.total])
        progress.done += 1
```

- `database=True` tracks SQL operations on the connection selected by `using`.
- `report_interval` sets the number of seconds between log entries.

### `migration_rows`

[`from django_migration_live_progress.progress import migration_rows`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L501)

Wrap an iterable in a Python data migration to show how many rows have been processed.

Pass the existing count and a unit such as `rows`. The loop receives each row unchanged. The iterator
advances the active counter and restores the surrounding migration’s progress when the loop finishes.

`migration_rows(rows, total, unit)`
