#!/usr/bin/env bash
# build-mark.sh: prints the build mark of a hand-out file, the day it is built and the commit it is built from, as a
# tester reads it back to us: "Nov 29, 2026 (a1e8415)".
#
#   bash tools/build-mark.sh            the mark, "Nov 29, 2026 (b77ea45)"
#   bash tools/build-mark.sh --commit   the mark's commit alone, "b77ea45", which names the download files
#                                       (DeckieDesk_Mac_b77ea45.zip, DeckieDesk_Windows_b77ea45.zip: D48)
#
# The scripts that name the files take the commit from the mark itself (the letters in its brackets), so a file's
# name and the mark inside it cannot disagree; --commit is the same seven letters, for anything that needs them alone.
#
# Desk for Mac (desk-app/tools/release-mac.sh) and Desk for Windows (the pc-package check, core/Tools/windows/
# package.sh) both take their mark from here, so the two are written the same way and a tester's report names the
# exact code it came from (docs/product/tester-builds.md). The mark is set when the file is built, never by hand.
#
# It refuses a checkout whose tracked files have changes not committed: a file built from those would name a commit
# it was not built from. Files git does not track (scratch folders, build output) do not count.
#
# Environment:
#   DECKIE_BUILD_DATE   the day to print, as YYYY-MM-DD (default: today, in UTC); for tests
set -euo pipefail
what="${1:-mark}"
case "$what" in mark|--commit) ;; *) echo "build-mark.sh: unknown option $what (none, or --commit)" >&2; exit 1 ;; esac
cd "$(dirname "${BASH_SOURCE[0]}")/.."

commit="$(git rev-parse --short=7 HEAD 2>/dev/null)" || { echo "build-mark.sh: not a git checkout, so there is no commit to name" >&2; exit 1; }
changed="$(git status --porcelain --untracked-files=no)"
if [ -n "$changed" ]; then
    {
        echo "build-mark.sh: these tracked files have changes not committed, so a build here would not be $commit:"
        printf '%s\n' "$changed" | sed 's/^/  /'
        echo "  Commit them (or set them aside), then build again."
    } >&2
    exit 1
fi
if [ "$what" = --commit ]; then printf '%s\n' "$commit"; exit 0; fi

day="${DECKIE_BUILD_DATE:-$(date -u +%Y-%m-%d)}"
case "$day" in [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]) ;; *) echo "build-mark.sh: DECKIE_BUILD_DATE is not YYYY-MM-DD: $day" >&2; exit 1 ;; esac
months=(Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec)
m=$((10#${day:5:2})); d=$((10#${day:8:2}))
[ "$m" -ge 1 ] && [ "$m" -le 12 ] && [ "$d" -ge 1 ] && [ "$d" -le 31 ] || { echo "build-mark.sh: not a day: $day" >&2; exit 1; }
printf '%s %d, %s (%s)\n' "${months[$((m - 1))]}" "$d" "${day:0:4}" "$commit"
