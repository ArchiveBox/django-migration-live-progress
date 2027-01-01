"""### `manage.py migrate`

| Where Django runs [`migrate`](django_migration_live_progress/management/commands/migrate.py) | Progress display |
|---|---|
| Interactive terminal | A live progress bar for the selected database and migration target |
| Deployment logs | Django’s usual output plus a status line on `stderr` every 30 seconds |
| `--plan`, `--check` or `--verbosity 0` | Django’s standard output for that option |

- Select a database with `--database`, for example `uv run python manage.py migrate --database=reporting`.
- Set `MIGRATION_PROGRESS = {"enabled": False}` in `settings.py` to turn off the interactive display.
- For deployment checks, `migration_graph_state` compares migration files with database history and returns
  pending migrations, missing files and rollback targets by app. It accounts for squashed migrations.
"""
