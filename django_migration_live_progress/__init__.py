"""### `manage.py migrate`

When Django runs [the command](django_migration_live_progress/management/commands/migrate.py),
it supplies a list of planned migrations. The display counts those steps and resets the row counter
each time Django starts applying or reversing a migration.

Django updates the display at migration boundaries. During a long Python migration, wrap the rows
in `migration_rows()` to show progress between those updates.
"""
