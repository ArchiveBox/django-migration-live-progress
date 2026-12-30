#!/usr/bin/env bash
# Run under xvfb-run with Wagtail and the built wheel installed.
set -euo pipefail
out=$(realpath "$1")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
wagtail start library
cd library
sed -i '/^INSTALLED_APPS = \[/a\    "django_migration_live_progress",' library/settings/base.py
cat > "$work/bashrc" <<'RC'
PS1='\[\e[1;36m\]\W \[\e[1;32m\]$\[\e[0m\] '
RC

capture() {
    local name=$1 rows=$2 args=$3
    # A real terminal is required for Rich. Watch the PTY to capture a live
    # migration after startup and before Rich clears its transient line.
    xterm -u8 +lc -fa 'DejaVu Sans Mono' -fs 13 -geometry "80x$rows" -b 20 \
        -fg '#e2e8f0' -bg '#101923' -xrm 'XTerm*color10: #75d8a6' \
        -xrm 'XTerm*color14: #63d7ed' -xrm 'XTerm*color9: #66caf5' \
        -xrm 'XTerm*color2: #75d8a6' -xrm 'XTerm*color5: #bd9bfb' \
        -e script -qefc "bash --rcfile $work/bashrc -i" "$work/$name.log" &
    local term=$! window
    window=$(xdotool search --sync --onlyvisible --pid "$term" | head -1)
    xdotool windowfocus "$window"
    xdotool type --delay 2 "uv run python manage.py migrate$args"
    xdotool key Return
    # Exit with the command's own status and check that the plan completed.
    until grep -aqE "$4" "$work/$name.log"; do
        if ! kill -0 "$term" 2>/dev/null; then
            cat "$work/$name.log"
            return 1
        fi
        sleep 0.05
    done
    import -window "$window" "$out/$name.png"
    xdotool type --delay 2 "exit"
    xdotool key Return
    wait "$term"
    if [[ "$name" != plan ]]; then uv run python manage.py migrate --check; fi
}
# Preview just the admin app so its dependencies fit in one terminal.
capture plan 17 ' admin --plan' 'Alter field action_flag on logentry'
capture migrate 2 '' '[0-9]+/[0-9]+ wagtailcore\.00[5-9]'
# A new database gives the verbose run the same full migration plan.
mv db.sqlite3 "$work/first.sqlite3"
capture verbose 9 ' --verbosity 2' '[0-9]+/[0-9]+ wagtailcore\.00[5-9]'
