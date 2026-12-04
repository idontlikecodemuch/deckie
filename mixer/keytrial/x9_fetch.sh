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
#               <folder>/giantsteps/audio_plus/140603.mp3   the one GiantSteps+ clip that is not among the 604, read out of
#                                                  that record's audio.zip by range requests (kt_remote_zip.py, python3)
#                                                  and checked against the zip's own CRC-32 for it
#   gtzan       <folder>/gtzan/gtzan_key           the GTZAN key labels' repository, at a pinned commit
#               <folder>/gtzan/dataset-gtzan       GTZAN's 1,000 thirty-second clips as WAV (about 1.3 GB), from the copy
#                                                  the labels' repository points to (its KeyEnumeration.txt), at a pinned
#                                                  commit: git checks every file against the commit's hashes. GTZAN's
#                                                  own address (opihi.cs.uvic.ca) no longer answers and its publisher
#                                                  gives no checksum; x9_more_songs.md says what was checked instead.
#
# Ends with a count per set and exits 1 if any file is missing or does not match.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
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

GTZAN_REPO=https://github.com/audiocontentanalysis/dataset-gtzan.git
GTZAN_COMMIT=0b8057e0ae74e5f1bbc643062e96ce8d69ff5cdd
GTZAN_KEY_REPO=https://github.com/alexanderlerch/gtzan_key.git
GTZAN_KEY_COMMIT=c6dc7fe8d6949ff29b8b9fc33cd4fdd18be5b6b7

pinned_clone() {  # url, commit, folder
    if [ ! -d "$3/.git" ]; then git clone -q --depth 1 "$1" "$3"; fi
    git -C "$3" fetch -q --depth 1 origin "$2" 2>/dev/null || true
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
    mkdir -p "$d/audio_plus"
    if python3 -I - "$here" "$d/audio_plus/140603.mp3" <<'PY'
import sys, struct, zlib
sys.path.insert(0, sys.argv[1])
from kt_remote_zip import RemoteZip
z = RemoteZip("https://zenodo.org/api/records/1095691/files/audio.zip/content")
name = [k for k in z.members if k.startswith("audio/140603 ")][0]
off, csize, usize, method = z.members[name]
head = z._get(off, off + 29); flags, = struct.unpack("<H", head[6:8]); crc, = struct.unpack("<I", head[14:18])
nl, el = struct.unpack("<HH", head[26:30])
if flags & 8:
    tail = z._get(off + 30 + nl + el + csize, off + 30 + nl + el + csize + 15)
    crc, = struct.unpack("<I", tail[4:8] if tail[:4] == b"PK\x07\x08" else tail[0:4])
data = z.read(name)
if zlib.crc32(data) != crc or len(data) != usize: sys.exit(1)
open(sys.argv[2], "wb").write(data)
PY
    then say "giantsteps: 140603.mp3 read out of GiantSteps+'s audio.zip, CRC-32 matched"; else say "giantsteps: 140603.mp3 could not be read or does not match"; bad=1; fi
}

fetch_gtzan() {
    local d="$root/gtzan" n
    mkdir -p "$d"
    pinned_clone "$GTZAN_KEY_REPO" "$GTZAN_KEY_COMMIT" "$d/gtzan_key"
    pinned_clone "$GTZAN_REPO" "$GTZAN_COMMIT" "$d/dataset-gtzan"
    git -C "$d/dataset-gtzan" fsck --no-dangling --no-progress >/dev/null 2>&1 || { say "gtzan: the audio copy fails git's own check"; bad=1; }
    if [ -n "$(git -C "$d/dataset-gtzan" status --porcelain)" ]; then say "gtzan: the audio copy differs from its pinned commit"; bad=1; fi
    n="$(find "$d/dataset-gtzan/genres" -name '*.wav' | wc -l | tr -d ' ')"
    say "gtzan: $n clips at commit $GTZAN_COMMIT; labels at $GTZAN_KEY_COMMIT"
    [ "$n" = 1000 ] || bad=1
}

for s in $sets; do
    case "$s" in
        giantsteps) fetch_giantsteps ;;
        gtzan) fetch_gtzan ;;
        *) say "unknown set $s"; exit 2 ;;
    esac
done
[ "$bad" = 0 ] && say "every file is in place and checked" || { say "SOME FILES ARE MISSING OR DO NOT MATCH"; exit 1; }
