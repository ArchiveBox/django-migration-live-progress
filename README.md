# django-migration-live-progress

[![Tests](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

⏱️ Adds a live progress bar to Django’s `migrate` command. Track the current database change, completed steps and elapsed time on SQLite and PostgreSQL.

![Django applying migration 71 of 185 in a Wagtail project](https://raw.githubusercontent.com/ArchiveBox/django-migration-live-progress/main/docs/images/migrate.png)

1. **Install**

   ```sh
   uv add git+https://github.com/ArchiveBox/django-migration-live-progress.git
   ```

2. **`settings.py`**

   ```python
   INSTALLED_APPS += ["django_migration_live_progress"]
   ```

3. **Run migrations**

   ```sh
   uv run python manage.py migrate
   ```

- `--plan` previews pending changes without applying them.
- `--verbosity 2` keeps individual migration timings in the output.
- Redirected output includes a status line on `stderr` every 30 seconds.

![Django’s migration plan for the admin app, including the user and group tables it needs](https://raw.githubusercontent.com/ArchiveBox/django-migration-live-progress/main/docs/images/plan.png)

![Wagtail migrations with row counts and completion times](https://raw.githubusercontent.com/ArchiveBox/django-migration-live-progress/main/docs/images/verbose.png)

```mermaid
flowchart LR
    A["Django migration plan"] --> B["Active migration"]
    B -->|Terminal| C["Live progress and ETA"]
    B -->|Redirected output| D["Periodic status on stderr"]
```

- **SQLite** shows execution steps during long queries.
- **PostgreSQL** reports progress for index creation and `COPY`.
- `django_migration_live_progress.history.migration_name(label)` expands a unique migration number to its full name.
- **Python data migrations** can report row counts and estimated time remaining with `migration_rows`.

```python
from django_migration_live_progress.progress import migration_rows

for row in migration_rows(rows.iterator(), total, "rows"):
    process(row)
```

[Django migrations](https://docs.djangoproject.com/en/5.2/topics/migrations/) · Terminal formatting with django-rich ([PyPI](https://pypi.org/project/django-rich/), [GitHub](https://github.com/adamchainz/django-rich))

## API Reference

[`manage.py migrate`](#managepy-migrate) · [`migration_name`](#migration_name) · [`migration_progress`](#migration_progress) · [`migration_rows`](#migration_rows)

### `manage.py migrate`

When Django runs [the command](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/management/commands/migrate.py),
it supplies a list of planned migrations. The display counts those steps and resets the row counter
each time Django starts applying or reversing a migration.

Django updates the display at migration boundaries. During a long Python migration, wrap the rows
in `migration_rows()` to show progress between those updates.

### `migration_name`

[`from django_migration_live_progress.history import migration_name`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/history.py#L37)

Expand a short progress label such as `auth.0001` to the full migration name.

The original label is returned unless exactly one installed migration matches.

`migration_name(label: str) -> str`

### `migration_progress`

[`from django_migration_live_progress.progress import migration_progress`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L468)

Use this context manager to show progress during a custom management command.

The `migrate` command opens it automatically. For other jobs, use `with migration_progress(...) as
progress` and update `progress.done` as work finishes. Set `database=True` to observe queries.
Redirected output reports every `report_interval` seconds.

```python
migration_progress(
    label, total=None, unit='', *, database=False, report_interval=30,
    using='default',
)
```

### `migration_rows`

[`from django_migration_live_progress.progress import migration_rows`](https://github.com/ArchiveBox/django-migration-live-progress/blob/main/django_migration_live_progress/progress.py#L501)

Wrap an iterable in a Python data migration to show how many rows have been processed.

Pass the existing count and a unit such as `rows`. The loop receives each row unchanged. The iterator
advances the active counter and restores the surrounding migration’s progress when the loop finishes.

`migration_rows(rows, total, unit)`
