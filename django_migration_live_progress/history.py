"""Compare installed migrations with Django's recorded migration history."""

from functools import lru_cache


@lru_cache(maxsize=1)
def migration_files(app_labels):
    # A running process serves the build it imported, even when a different
    # image has already upgraded the database.
    # List installed migrations as a set of `(app_label, name)` pairs.
    #
    # Pass app labels as a tuple or frozen set so the result can be cached.
    from importlib import import_module
    from pkgutil import iter_modules

    from django.db.migrations.loader import MigrationLoader

    disk_names = set()
    for app_label in app_labels:
        module_name, explicit = MigrationLoader.migrations_module(app_label)
        if module_name is None:
            continue
        try:
            module = import_module(module_name)
        except ModuleNotFoundError as error:
            if explicit or "migrations" in (error.name or "").split("."):
                continue
            raise
        if not hasattr(module, "__path__") or (getattr(module, "__file__", None) is None and not isinstance(module.__path__, list)):
            continue
        disk_names.update(
            (app_label, name) for _, name, is_package in iter_modules(module.__path__) if not is_package and name[0] not in "_~"
        )
    return disk_names


def migration_name(label: str) -> str:
    """Expand a short progress label such as `auth.0001` to the full migration name.

    The original label is returned unless exactly one installed migration matches.
    """
    from django.apps import apps

    app, _, number = label.partition(".")
    if number.isdigit():
        files = migration_files(frozenset(config.label for config in apps.get_app_configs()))
        names = [name for owner, name in files if owner == app and name.startswith(number + "_")]
        if len(names) == 1:
            return f"{app}.{names[0]}"
    return label


def migration_graph_state(loader, app_labels, recorded, *, ignore_missing=(), record_replacements=False):
    # Compare Django’s migration graph with the recorded history.
    #
    # Return pending names, missing files and rollback targets by app. Set `record_replacements=True` to
    # record satisfied squashed migrations when all apps are checked and up to date.
    applied = set(loader.applied_migrations)
    disk_migrations: set[tuple[str, str]] = set()
    # A migration replaced by a squash can still appear in the database
    # after the original files have been removed.
    squashed_replaced: set[tuple[str, str]] = set()
    for (app_label, migration_name), migration in loader.disk_migrations.items():
        disk_migrations.add((app_label, migration_name))
        for replaced_app, replaced_name in migration.replaces or ():
            squashed_replaced.add((replaced_app, replaced_name))

    applied = {(app, name) for app, name in applied if app in app_labels}
    pending = [f"{app}.{name}" for app, name in sorted(set(loader.graph.nodes) - applied) if app in app_labels]
    missing_pairs = sorted(applied - disk_migrations - squashed_replaced - set(ignore_missing))
    missing_from_code = [f"{app}.{name}" for app, name in missing_pairs]
    # Django records replacements across all apps. A partial check cannot
    # establish that the rest of the database is ready for those writes.
    if (
        record_replacements
        and loader.migrated_apps.issubset(app_labels)
        and not pending
        and not missing_from_code
        and set(loader.replacements) - recorded
    ):
        from django.db.migrations.executor import MigrationExecutor

        # A newly shipped squash can already be satisfied by its originals.
        # Django's normal migrate bookkeeping records that fact without running
        # schema operations. Do it once during writable startup so later
        # processes can use the filename check instead of rebuilding this graph.
        # Read-only callers and incomplete/newer schemas never write here.
        MigrationExecutor(loader.connection).check_replacements()
    rollback_targets = {
        app: (
            max(name for disk_app, name in disk_migrations if disk_app == app)
            if any(disk_app == app for disk_app, _name in disk_migrations)
            else "zero"
        )
        for app, _name in missing_pairs
    }
    return pending, missing_from_code, rollback_targets
