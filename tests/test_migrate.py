"""Exercise the installed command in an ordinary Django project."""

import os
import subprocess
import sys

import pytest

from django_migration_live_progress.progress import migration_counters, migration_remaining


@pytest.fixture
def manage(tmp_path):
    subprocess.run([sys.executable, "-m", "django", "startproject", "library", "."], cwd=tmp_path, check=True)
    settings = tmp_path / "library" / "settings.py"
    with settings.open("a") as config:
        config.write('\nINSTALLED_APPS.insert(0, "django_migration_live_progress")\n')
        if os.environ.get("MIGRATION_TEST_POSTGRES"):
            config.write(
                'import os\nDATABASES["postgres"] = {"ENGINE": "django.db.backends.postgresql", "NAME": os.environ["MIGRATION_TEST_POSTGRES"]}\n'
            )

    def run(*args, status=0):
        result = subprocess.run([sys.executable, "manage.py", *args], cwd=tmp_path, capture_output=True, text=True, check=False)
        assert result.returncode == status, result.stdout + result.stderr
        return result

    return run


def test_migrate(manage):
    database = "--database=postgres" if os.environ.get("MIGRATION_TEST_POSTGRES") else "--database=default"
    plan = manage("migrate", database, "--plan")
    assert "sessions.0001_initial" in plan.stdout
    manage("migrate", database, "--check", status=1)
    result = manage("migrate", database, "--noinput")
    assert "Applying sessions.0001_initial... OK" in result.stdout
    assert "\x1b" not in result.stderr + result.stdout
    manage("migrate", database, "--check")
    result = manage("migrate", database, "sessions", "zero")
    assert "Unapplying sessions.0001_initial... OK" in result.stdout
    assert not manage("migrate", database, "--verbosity=0").stdout
    manage("migrate", database, "--check")


def test_redirected_progress_during_one_sql_statement(manage):
    # Keep SQLite inside one execute() across multiple reporting intervals
    # without storing a huge fixture or adding progress calls to the query.
    manage("migrate", "--noinput")
    result = manage(
        "shell",
        "-c",
        """
from django.db import connection
from django_migration_live_progress.progress import current_progress, migration_progress
with migration_progress("Checking", database=True, report_interval=0.02):
    with connection.cursor() as cursor:
        cursor.execute("SELECT SUM(a.id) FROM django_migrations a, django_migrations b, django_migrations c, django_migrations d, django_migrations e, django_migrations f")
        assert cursor.fetchone()[0] > 0
assert current_progress.get() is None
""",
    )
    lines = [line for line in result.stderr.splitlines() if "Reading django_migrations" in line and "VM steps" in line]
    assert len(lines) >= 2, result.stderr
    assert int(lines[-1].split()[-3].replace(",", "")) > int(lines[0].split()[-3].replace(",", ""))
    assert "VM steps" not in result.stdout
    assert "\x1b" not in result.stderr


def test_migration_eta_requires_measured_progress():
    sample = migration_counters("\n1 642 4500 rows contenttypes.0002_remove_content_type_name")
    assert sample["eta"] == 6
    plan = migration_counters("\n1 642 4500 rows contenttypes.0002 3/5 9")
    assert plan["name"] == "contenttypes.0002"
    assert (plan["done"], plan["total"], plan["step"], plan["steps"], plan["eta"]) == (642, 4500, 3, 5, 14)
    schema = migration_counters("\n2 0 0 rows contenttypes.0002 3/5 10")
    assert (schema["unit"], schema["done"], schema["total"], schema["eta"]) == ("migrations", 2, 5, 15)
    assert migration_counters("\n0 0 0 rows contenttypes.0002 1/5 0")["eta"] is None
    assert migration_remaining(100, 2400, 60) == 23 * 60
    assert migration_remaining(0, 4500, 1) is None
    assert migration_remaining(642, 4500, 0) is None
    assert migration_remaining(642, None, 1) is None
    assert migration_remaining(4501, 4500, 15) is None


def test_migration_history(manage):
    manage("migrate", "--noinput")
    manage("migrate", "sessions", "zero")
    manage(
        "shell",
        "-c",
        """
from django.apps import apps
from django.db import connection
from django.db.migrations.loader import MigrationLoader
from django_migration_live_progress.history import migration_files, migration_graph_state, migration_name

labels = frozenset(config.label for config in apps.get_app_configs())
loader = MigrationLoader(connection)
assert ("sessions", "0001_initial") in migration_files(labels)
assert migration_name("sessions.0001") == "sessions.0001_initial"
recorded = set(loader.applied_migrations)
assert migration_graph_state(loader, labels, recorded) == (["sessions.0001_initial"], [], {})
assert migration_graph_state(loader, {"sessions"}, recorded) == (["sessions.0001_initial"], [], {})
assert migration_graph_state(loader, {"auth"}, recorded) == ([], [], {})
""",
    )
