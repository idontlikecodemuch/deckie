#!/usr/bin/env bash
# Research X9: fetch the test sets that qualified into a folder OUTSIDE the repository, and check them.
#
#   mixer/keytrial/x9_fetch.sh <folder> [giantsteps] [gtzan]       (no set named: every set)
#
# Evaluation only: nothing fetched here may be used to train or tune a reader, and nothing fetched here is committed.
# Only sources each set's publisher points to are used; no shop or streaming service is fetched from.
#
#   giantsteps  <folder>/giantsteps/repo           the GiantSteps Key repository (labels, one MD5 per clip), at a pinned
#                                                  commit; its own download script is not run
#               <folder>/giantsteps/audio          604 two-minute previews (about 834 MB) from the publisher's backup,
#                                                  www.cp.jku.at/datasets/giantsteps/backup/, each checked against the
#                                                  repository's MD5. The repository's script falls back to Beatport's
#                                                  own preview server; that is a shop, so this script does not.
#               <folder>/giantsteps/GiantSteps+.xlsx   GiantSteps+'s revised labels, Zenodo record 1095691, MD5 checked
#   gtzan       <folder>/gtzan/genres              GTZAN's 1,000 thirty-second clips (genres.tar.gz, about 1.2 GB), MD5
#                                                  checked against the value written below
#               <folder>/gtzan/gtzan_key           the key labels' repository, at a pinned commit
#
# Ends with a count per set and exits 1 if any file is missing or does not match.
set -euo pipefail
[ $# -ge 1 ] || { sed -n '2,20p' "$0"; exit 2; }
root="$1"; shift
sets="${*:-giantsteps gtzan}"
mkdir -p "$root"
if command -v md5sum >/dev/null; then md5_of() { md5sum "$1" | cut -d' ' -f1; }; else md5_of() { md5 -q "$1"; }; fi
say() { echo "x9_fetch: $*"; }
bad=0

GS_REPO=https://github.com/GiantSteps/giantsteps-key-dataset.git
GS_COMMIT=6bcd492c825ac9b8597bc650a5f6fd18b6c43d2b
GS_AUDIO=https://www.cp.jku.at/datasets/giantsteps/backup/
GSPLUS_XLSX=https://zenodo.org/api/records/1095691/files/GiantSteps+.xlsx/content
GSPLUS_MD5=79ac74fe9d192514da1ffd686226c77b

GTZAN_URL=https://huggingface.co/datasets/marsyas/gtzan/resolve/main/data/genres.tar.gz
GTZAN_MD5=PENDING
GTZAN_KEY_REPO=https://github.com/alexanderlerch/gtzan_key.git
GTZAN_KEY_COMMIT=PENDING

pinned_clone() {  # url, commit, folder
    if [ ! -d "$3/.git" ]; then git clone -q "$1" "$3"; fi
    git -C "$3" fetch -q origin "$2" 2>/dev/null || true
    git -C "$3" checkout -q "$2"
    [ "$(git -C "$3" rev-parse HEAD)" = "$2" ] || { say "$3 is not at $2"; exit 1; }
}

fetch_giantsteps() {
    local d="$root/giantsteps" ok=0 n=0
    mkdir -p "$d/audio"
    pinned_clone "$GS_REPO" "$GS_COMMIT" "$d/repo"
    for f in "$d"/repo/md5/*.md5; do
        local name want out
        name="$(basename "$f" .md5)"; want="$(tr -d ' \n\r' < "$f")"; out="$d/audio/$name.mp3"; n=$((n + 1))
        if [ ! -f "$out" ] || [ "$(md5_of "$out")" != "$want" ]; then
            curl -sS --retry 4 --retry-delay 5 -o "$out" "$GS_AUDIO$name.mp3" || true
        fi
        if [ -f "$out" ] && [ "$(md5_of "$out")" = "$want" ]; then ok=$((ok + 1)); else say "giantsteps: $name.mp3 is missing or does not match its MD5"; rm -f "$out"; bad=1; fi
    done
    say "giantsteps: $ok of $n previews in place, each matching the repository's MD5"
    if [ ! -f "$d/GiantSteps+.xlsx" ] || [ "$(md5_of "$d/GiantSteps+.xlsx")" != "$GSPLUS_MD5" ]; then curl -sSL --retry 4 -o "$d/GiantSteps+.xlsx" "$GSPLUS_XLSX"; fi
    if [ "$(md5_of "$d/GiantSteps+.xlsx")" = "$GSPLUS_MD5" ]; then say "giantsteps: GiantSteps+.xlsx matches Zenodo's MD5"; else say "giantsteps: GiantSteps+.xlsx does not match"; bad=1; fi
}

fetch_gtzan() {
    local d="$root/gtzan"
    mkdir -p "$d"
    pinned_clone "$GTZAN_KEY_REPO" "$GTZAN_KEY_COMMIT" "$d/gtzan_key"
    if [ ! -f "$d/genres.tar.gz" ] || [ "$(md5_of "$d/genres.tar.gz")" != "$GTZAN_MD5" ]; then curl -sSL --retry 4 -o "$d/genres.tar.gz" "$GTZAN_URL"; fi
    if [ "$(md5_of "$d/genres.tar.gz")" != "$GTZAN_MD5" ]; then say "gtzan: genres.tar.gz does not match MD5 $GTZAN_MD5"; bad=1; return; fi
    say "gtzan: genres.tar.gz matches MD5 $GTZAN_MD5"
    [ -d "$d/genres" ] || tar -xzf "$d/genres.tar.gz" -C "$d" --no-same-owner --no-same-permissions
    say "gtzan: $(find "$d/genres" -name '*.au' | wc -l | tr -d ' ') clips unpacked"
}

for s in $sets; do
    case "$s" in
        giantsteps) fetch_giantsteps ;;
        gtzan) fetch_gtzan ;;
        *) say "unknown set $s"; exit 2 ;;
    esac
done
[ "$bad" = 0 ] && say "every file is in place and checked" || { say "SOME FILES ARE MISSING OR DO NOT MATCH"; exit 1; }
