# django-migration-live-progress

[![Tests](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/ArchiveBox/django-migration-live-progress/actions/workflows/tests.yml)
![Django 5.2+](https://img.shields.io/badge/Django-5.2%2B-0C4B33?logo=django&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-306998?logo=python&logoColor=white)

⏱️ Adds a live progress bar to Django’s `migrate` command. Track the current database change, completed steps and elapsed time on SQLite and PostgreSQL.

![Django applying migration 71 of 185 in a Wagtail project](docs/images/migrate.png)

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

![Django’s migration plan for the admin app, including the user and group tables it needs](docs/images/plan.png)

![Wagtail migrations with row counts and completion times](docs/images/verbose.png)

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
