"""Report migration progress during Django’s migrate command."""

from contextlib import suppress
from time import monotonic

from django.core.management.commands.migrate import Command as Migrate
from django.db.models.signals import pre_migrate

from django_migration_live_progress.progress import DatabaseProgress, current_progress, migration_progress


class Command(Migrate):
    def handle(self, *args, **options):
        if not options["verbosity"] or options["plan"] or options["check_unapplied"]:
            return super().handle(*args, **options)
        with migration_progress("Applying migrations", database=True, using=options["database"]) as progress:
            # Rich owns the TTY. Preserve Django's flushed lines in logs.
            if progress.live and options["verbosity"] == 1:
                options["verbosity"] = 0

            # Django has already resolved squashes and migration targets.
            # The signal fires once for each app with models. Capture only the
            # first signal so no specific application needs to be installed.
            def capture_plan(sender, plan, **kwargs):
                if isinstance(progress, DatabaseProgress) and current_progress.get() is progress and not progress.plan_started:
                    progress.steps_total = len(plan)
                    progress.plan_started = monotonic()

            pre_migrate.connect(capture_plan)
            try:
                return super().handle(*args, **options)
            finally:
                pre_migrate.disconnect(capture_plan)

    def migration_progress_callback(self, action, migration=None, fake=False):
        progress = current_progress.get()
        if isinstance(progress, DatabaseProgress) and migration:
            if action in ("apply_start", "unapply_start"):
                progress.step += 1
                progress.read = None
                progress.reset(f"{migration.app_label}.{migration.name.split('_')[0]}")
                progress.migration = f"{migration.app_label}.{migration.name}"
            elif progress.live:
                with suppress(Exception):
                    progress.live.refresh()
        super().migration_progress_callback(action, migration, fake)
