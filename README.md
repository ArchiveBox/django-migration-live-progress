# django-migration-live-progress

[![Tests](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

⏱️ **Follow Django database migrations in the terminal and deployment logs.**

- Preview pending migrations and rollbacks.
- Check the current operation, elapsed time and estimated time remaining.
- Track PostgreSQL index creation and data transfers.
- Follow long SQLite queries and count rows processed by data migrations.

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

`--verbosity 2` includes the duration of each migration.

![Wagtail migrations with row counts and completion times](https://raw.githubusercontent.com/ArchiveBox/django-migration-live-progress/main/docs/images/verbose.png)

```mermaid
flowchart LR
    A["Django migration plan"] --> B["Active migration"]
    B -->|Terminal| C["Live progress and ETA"]
    B -->|Redirected output| D["Periodic status on stderr"]
```

**Row counts in a `RunPython` migration**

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

[`manage.py migrate`](#managepy-migrate) · [`migration_name`](#migration_name) · [`migration_graph_state`](#migration_graph_state) · [`approximate_row_counts`](#approximate_row_counts) · [`migration_remaining`](#migration_remaining) · [`migration_progress`](#migration_progress) · [`migration_rows`](#migration_rows)

### `manage.py migrate`

| Where Django runs [`migrate`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/management/commands/migrate.py) | Progress display |
|---|---|
| Interactive terminal | A live progress bar for the selected database and migration target |
| Deployment logs | Django’s usual output plus a status line on `stderr` every 30 seconds |
| `--plan`, `--check` or `--verbosity 0` | Django’s standard output for that option |

- Select a database with `--database`, for example `uv run python manage.py migrate --database=reporting`.
- Set `MIGRATION_PROGRESS = {"enabled": False}` in `settings.py` to turn off the interactive display.
- For deployment checks, `migration_graph_state` compares migration files with database history and returns
  pending migrations, missing files and rollback targets by app. It accounts for squashed migrations.

### `migration_name`

[`from django_migration_live_progress.history import migration_name`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/history.py#L37)

```text
def migration_name(label: str) -> str: ...
```

Expand a unique short label such as `auth.0001` to the full migration name.

### `migration_graph_state`

[`from django_migration_live_progress.history import migration_graph_state`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/history.py#L50)

```text
def migration_graph_state(
    loader, app_labels, recorded, *, ignore_missing=(),
    record_replacements=False,
): ...
```

Compare Django’s migration graph with the recorded history.

Return pending names, missing files and rollback targets by app. Set `record_replacements=True` to
record satisfied squashed migrations when all apps are checked and up to date.

### `approximate_row_counts`

[`from django_migration_live_progress.progress import approximate_row_counts`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L22)

```text
def approximate_row_counts(connection) -> dict[str, int]: ...
```

Return estimated row counts by table from SQLite or PostgreSQL statistics.

Tables without statistics may be absent. Returns an empty dictionary if the lookup fails.

### `migration_remaining`

[`from django_migration_live_progress.progress import migration_remaining`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L55)

```text
def migration_remaining(done, total, elapsed): ...
```

Estimate seconds left from completed work and elapsed seconds.

Return `None` before work starts, after completion or when the total is unknown.

### `migration_progress`

[`from django_migration_live_progress.progress import migration_progress`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L470)

```text
@contextmanager
def migration_progress(
    label, total=None, unit='', *, database=False, report_interval=30,
    using='default',
): ...
```

Track progress in other management commands too, such as the number of invoices written to a CSV file.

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

[`from django_migration_live_progress.progress import migration_rows`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L511)

```text
def migration_rows(rows, total, unit): ...
```

Wrap an iterable in a Python data migration to show how many rows have been processed.

Pass the existing count and a unit such as `rows`. The loop receives each row unchanged. The iterator
advances the active counter and restores the surrounding migration’s progress when the loop finishes.
