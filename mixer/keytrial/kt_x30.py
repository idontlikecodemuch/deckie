#!/usr/bin/env python3
"""Key trial X30: the owner's own library as fresh test songs, by published key lists made by people (Dec 5, 2026).

EVALUATION ONLY, AND PRIVATE. The songs are the owner's; they are for testing only, never for training or tuning.
Nothing with a song in it is written inside the repository: every list, match, sheet, audio copy and per-song table
lives in the private folder OWN (below), which git ignores. What this script prints and what it writes into
x30_own_library_results.md are totals and percentages only. The library is read and never written: no file in it is
opened for writing, moved, renamed or deleted. Nothing from the library is sent to any outside service.

  python kt_x30.py lists       the published lists in OWN/lists, parsed into one table (OWN/lists/labels.tsv)
  python kt_x30.py match       the lists against the crate files named in OWN/config.json -> OWN/matches.tsv; totals
  python kt_x30.py crate       what the crate files already hold for the matched songs; totals
  python kt_x30.py all         once the drive is connected, the rest in one command: locate, deckie, style, apple,
                               tables (each step skips the songs it has already done, so it can be run again)
  python kt_x30.py locate | deckie | style | apple | tables      one step of `all`
  python kt_x30.py check       what `all` still needs (the drive, YAMNet, the simulator, disk), without reading anything
  python kt_x30.py selftest    the matching and the table code on made-up names (no list, crate or audio is read)

OWN is .scratch/key-own-library in the main checkout (found with git; $DECKIE_OWN_LIBRARY overrides). OWN/config.json:
  {"crates": [crate file folders], "roots": [folders the audio may be under], "tool": "build" (built from this
   checkout by `all`) or a deckie-keyparity,
   "model": deckie-key-2b4fe8fa.f16, "yamnet_dir": folder of YAMNet's yamnet.h5, params.py, features.py, yamnet.py
   and yamnet_class_map.csv, "style_python": a Python with TensorFlow, "simulator": "deckie-mubench",
   "disk_floor_gb": 30}

FIXED ON DEC 5, 2026, BEFORE ANY SONG WAS MATCHED OR READ, AND NOT TO BE CHANGED AFTER ANY SCORE IS SEEN

  The lists (people's labels for commercial recordings, no audio; keys made by a program or taken from a shop are
  not used): the KeyFinder data set, version 2; the McGill Billboard annotations 2.0 (the home note only); the
  Isophonics key files (The Beatles, Queen, Carole King, Zweieck); the Rock Corpus RS 200, version 2.1 (the home note
  only); the Hooktheory data of Sheet Sage (song sections). How each label is read is in the list readers below (read_keyfinder and the rest).

  Matching, strict (the songs scored). The same main artist and the same title after the normalising of `norm`
    (case, accents, punctuation, "&" and "and", a leading "The", a featured-artist clause); not a remix, edit, live
    take, cover, mashup or other version (VERSION words) in the crate's title, or in its file name beyond the list's
    own words, unless the list names that same version; where the list gives a length (Billboard, Isophonics), the
    crate's agrees within 5 percent or 10 seconds, whichever is larger. Words that name the same recording
    (SAME_RECORDING) are ignored.
  Matching, loose (counted, never scored). The list's main artist found in the crate's artist or the reverse, the
    title equal with every bracketed part and every " - " ending removed, a clean, dirty, explicit, radio or single
    version allowed (MILD), any length. A true remix, live take, cover, mashup and so on is never a match.
  One label per song. A song matched by several lists is kept only if their labels agree (a full key and a home note
    agree when the home notes are equal); otherwise it is left out and counted. A song with a full key from any list
    is a full-key song; the rest are home-note songs. Two files with the same SHA-256 are one song.

  Reading. Each matched file whole, in place, read-only. The shipped reader: deckie-keyparity --learned with the
    published file (SHA-256 below), decoded to mono 44.1 kHz as kt_x9.py does (soundfile and soxr; a file soundfile
    cannot open is decoded by ffmpeg, which is said in the totals). LearnedKey reads a song longer than two minutes in
    stretches and averages them, as the engine does. Apple: tools/mubench in the iPad simulator named deckie-mubench,
    one song at a time, Apple's key its longest key range (kt_x9.py apple); if the simulator cannot open the drive in
    place, the matched files are copied into OWN/audio in batches, never below the disk floor, each batch deleted
    after it is read. The kind (club, other, unclear): YAMNet's mean class scores over the whole song at 16 kHz and
    kt_x25.py's rule, unchanged.

  The comparison (key trial X29's measures 1 to 4, x29_candidates.md), on the full-key songs Apple gave a key:
    readers: the shipped file as shipped; candidate B, the shipped file with the "dance only" lean (78.3 percent minor
    for club songs, 55.2 for every other song, applied as kt_x29.py applies it); Apple. Candidate A is not part of X30.
    1. Among the keys a reader shows (probability at least 0.5): its share right minus Apple's on the same songs, paired
       bootstrap interval (10,000 draws, seed 20261204) and exact sign test, kt_x5.compare. AHEAD: above zero and the
       interval excludes zero.
    2. Every song given a key (the likeliest key): key right for the shipped file, B and Apple.
    3. B against the shipped file: BETTER when key right on every song is higher with a paired interval that excludes
       zero, and the songs not sorted club are not worse by more than half a point.
    4. Beside them: home note right; mode right given the home note, major- and minor-labelled; share shown a key;
       share sorted club.
  And on the home-note songs Apple gave a key: the home note of the likeliest key right, for each of the three."""
import os, re, sys, csv, json, gzip, glob, shutil, struct, hashlib, tarfile, zipfile, subprocess, unicodedata
from collections import Counter, defaultdict
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

MODEL_SHA256 = "2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d"
SEED, DRAWS = 20261204, 10000
THRESHOLD = 0.5
LENGTH_SHARE, LENGTH_SECONDS = 0.05, 10.0
NOTE = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
PC = {"C": 0, "B#": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "Fb": 4, "F": 5, "E#": 5, "F#": 6, "Gb": 6,
      "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11, "Cb": 11}
BEGIN, END = "<!-- tables: written by kt_x30.py tables; begin -->", "<!-- tables: end -->"
RESULTS = os.path.join(HERE, "x30_own_library_results.md")
LISTS = ("KeyFinder v2", "McGill Billboard", "Isophonics", "Rock Corpus RS 200", "Hooktheory")


def own():
    if os.environ.get("DECKIE_OWN_LIBRARY"): return os.environ["DECKIE_OWN_LIBRARY"]
    common = subprocess.run(["git", "-C", HERE, "rev-parse", "--path-format=absolute", "--git-common-dir"],
                            capture_output=True, text=True).stdout.strip()
    return os.path.join(os.path.dirname(common), ".scratch", "key-own-library")


def config():
    p = os.path.join(own(), "config.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def key_name(k): return f"{NOTE[k % 12]} {'minor' if k >= 12 else 'major'}"


def pct(k, n): return 100.0 * k / n if n else float("nan")


# ------------------------------------------------------------------------------------------------ names
SAME_RECORDING = ("remastered", "remaster", "digitally remastered", "album version", "lp version", "original mix",
                  "original version", "original", "mono", "stereo", "single", "album")
MILD = ("clean", "dirty", "explicit", "radio", "radio edit", "radio version", "single version", "main", "amended",
        "censored", "radio mix", "clean version", "dirty version", "explicit version", "street")
VERSION = ("remix", "rmx", "mix", "edit", "re edit", "live", "cover", "mashup", "mash up", "bootleg", "rework", "refix",
           "vip", "dub", "instrumental", "acapella", "a cappella", "acappella", "acoustic", "unplugged", "demo",
           "extended", "intro", "outro", "redrum", "transition", "short", "quick hit", "hype", "karaoke", "tribute",
           "in the style of", "made famous", "originally performed", "version", "reprise", "medley", "megamix",
           "blend", "remake", "rerecorded", "re recorded", "slowed", "sped up", "chopped", "screwed", "club", "flip")
FEAT = re.compile(r"\s(?:feat|ft|featuring|feauturing|with)\s.*$")


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = s.replace("&", " and ").replace("+", " and ").replace("'", "").replace("’", "").replace(".", "")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main_artist(a):
    n = norm(a)
    n = FEAT.sub("", " " + n).strip() if re.search(r"\s(feat|ft|featuring|feauturing)\s", " " + n + " ") else n
    n = re.sub(r"^the ", "", n)
    return n


def words_of(text, vocab):
    t = " " + norm(text) + " "
    return {w for w in vocab if " " + w + " " in t}


def title_parts(t):
    """(base, extras): the title without bracketed parts and " - " endings, and those parts (normalised), with any
    featured-artist clause and words naming the same recording dropped."""
    t = str(t or "")
    extras = re.findall(r"[\(\[\{]([^\)\]\}]*)[\)\]\}]", t)
    base = re.sub(r"[\(\[\{][^\)\]\}]*[\)\]\}]", " ", t)
    if " - " in base:
        base, *rest = base.split(" - "); extras += rest
    base = norm(base)
    base = re.sub(r"\s(feat|ft|featuring)\s.*$", "", " " + base).strip()
    keep = []
    for e in extras:
        n = norm(e)
        if not n or re.match(r"^(feat|ft|featuring|with)\b", n): continue
        n = re.sub(r"\b(19|20)\d\d\b", " ", n); n = re.sub(r"\s+", " ", n).strip()
        if n in SAME_RECORDING or all(w in " ".join(SAME_RECORDING).split() for w in n.split()): continue
        keep.append(n)
    return base, keep


def length_ok(crate_s, list_s):
    if not list_s or not crate_s: return None
    return abs(crate_s - list_s) <= max(LENGTH_SECONDS, LENGTH_SHARE * list_s)


def compare_names(entry, song):
    """'strict', 'loose' or None, and a reason, for one list entry against one crate song."""
    la, ca = main_artist(entry["artist"]), main_artist(song["artist"])
    if not la or not ca: return None, "no artist"
    lb, lx = title_parts(entry["title"]); cb, cx = title_parts(song["title"])
    if not lb or lb != cb: return None, "title"
    lver = " ".join(lx)
    cver_words = set().union(*[words_of(x, VERSION) for x in cx]) if cx else set()
    cmild = set().union(*[words_of(x, MILD) for x in cx]) if cx else set()
    lwords = words_of(lver, VERSION) | words_of(entry["title"], VERSION)
    # the file name: version words beyond those already in the artist, the title and the list's own title
    stem = os.path.splitext(song.get("file", ""))[0]
    fwords = words_of(stem, VERSION) - words_of(song["artist"] + " " + entry["title"] + " " + song["title"], VERSION)
    same_version = norm(lver) == norm(" ".join(cx))
    hard = (cver_words - cmild_words_overlap(cmild)) if not same_version else set()
    if hard and not (lwords and lwords >= hard): return None, "a different version"
    artist_strict = la == ca
    artist_loose = artist_strict or f" {la} " in f" {norm(song['artist'])} " or f" {ca} " in f" {norm(entry['artist'])} " \
        or set(la.split()) == set(ca.split())
    if not artist_loose: return None, "artist"
    ln = length_ok(song.get("seconds"), entry.get("seconds"))
    strict = artist_strict and (same_version or not cx) and not fwords and ln is not False
    if strict: return "strict", ""
    why = "artist" if not artist_strict else "length" if ln is False else "file name" if fwords else "version words"
    return "loose", why


def cmild_words_overlap(cmild):
    """Version words that only belong to a mild version name ('radio edit' carries 'edit')."""
    out = set()
    for m in cmild: out |= words_of(m, VERSION)
    return out


# ------------------------------------------------------------------------------------------------ the lists
def tonic(s):
    s = s.strip()
    return PC.get(s[:2], PC.get(s[:1])) if s[:2] in PC or s[:1] in PC else None


def read_keyfinder(d):
    ods = os.path.join(d, "keyfinder", "KeyFinderV2Dataset.ods")
    T, X = "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "urn:oasis:names:tc:opendocument:xmlns:text:1.0"
    root = ET.fromstring(zipfile.ZipFile(ods).read("content.xml")); out = []
    for r in root.iter(f"{{{T}}}table-row"):
        cells = []
        for c in r.findall(f"{{{T}}}table-cell"):
            rep = int(c.get(f"{{{T}}}number-columns-repeated", "1"))
            cells += [" ".join("".join(p.itertext()) for p in c.findall(f"{{{X}}}p"))] * min(rep, 5)
        if len(cells) >= 3 and cells[0] and cells[2] and cells[0] != "ARTIST":
            m = re.match(r"^([A-G][#b]?)(m?)$", cells[2].strip())
            if not m or m.group(1) not in PC: continue
            out.append({"list": "KeyFinder v2", "artist": cells[0], "title": cells[1], "seconds": None,
                        "kind": "key", "label": PC[m.group(1)] + (12 if m.group(2) else 0), "note": ""})
    return out


def read_billboard(d):
    out = []
    for f in sorted(glob.glob(os.path.join(d, "billboard", "x", "McGill-Billboard", "*", "salami_chords.txt"))):
        head, tonics, last = {}, [], 0.0
        for line in open(f, encoding="utf-8", errors="replace"):
            if line.startswith("#"):
                k, _, v = line[1:].partition(":"); k = k.strip(); v = v.strip()
                if k == "tonic": tonics.append(v)
                elif k not in head: head[k] = v
            else:
                try: last = max(last, float(line.split("\t")[0]))
                except ValueError: pass
        tc = {tonic(t) for t in tonics} - {None}
        kind = "home" if len(tc) == 1 else "out"
        out.append({"list": "McGill Billboard", "artist": head.get("artist", ""), "title": head.get("title", ""),
                    "seconds": last or None, "kind": kind, "label": tc.pop() if kind == "home" else -1,
                    "note": "" if kind == "home" else "the tonic changes"})
    return out


def read_isophonics(d):
    out = []
    for f in sorted(glob.glob(os.path.join(d, "isophonics", "x", "keylab", "*", "*", "*.lab"))):
        artist = f.split(os.sep)[-3]; name = os.path.splitext(os.path.basename(f))[0]
        title = re.sub(r"^(CD\d+_-_)?\d+[\s_]*(-_)?", "", name).replace("_", " ").strip()
        keys, last = set(), 0.0
        for line in open(f, encoding="utf-8", errors="replace"):
            p = line.rstrip("\n").split("\t") if "\t" in line else line.split()
            if len(p) >= 3:
                try: last = max(last, float(p[1]))
                except ValueError: pass
            if len(p) >= 4 and p[2] == "Key": keys.add(p[3].strip())
        kind, label, note = "out", -1, ""
        if len(keys) == 1:
            k = keys.pop(); t, _, mode = k.partition(":"); t = tonic(t)
            if t is not None and mode in ("", "major", "minor"): kind, label = "key", t + (12 if mode == "minor" else 0)
            elif t is not None: kind, label, note = "home", t, f"modal ({mode})"
        else: note = "the key changes" if keys else "no key"
        out.append({"list": "Isophonics", "artist": artist, "title": title, "seconds": last or None, "kind": kind,
                    "label": label, "note": note})
    return out


def read_rockcorpus(d):
    base = os.path.join(d, "rockcorpus"); hdir = os.path.join(base, "x", "rock_corpus_v2-1", "rs200_harmony"); out = []
    for line in open(os.path.join(base, "rs200.txt"), encoding="latin-1"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 4: continue
        fid, title, artist = p[0], p[2], p[3]; firsts, changes = [], False
        for who in ("dt", "tdc"):
            f = os.path.join(hdir, f"{fid}_{who}.har")
            if not os.path.exists(f): continue
            text = "\n".join(l.split("%")[0] for l in open(f, encoding="latin-1"))
            s = [l for l in text.splitlines() if re.match(r"^\s*S\s*:", l)]
            first = re.search(r"\[([A-G][#b]?)\]", s[0]) if s else None
            allk = {m for m in re.findall(r"\[([A-G][#b]?)\]", text)}
            if first: firsts.append(PC.get(first.group(1)))
            if len({PC.get(k) for k in allk}) > 1: changes = True
        ok = len(firsts) == 2 and firsts[0] == firsts[1] and not changes
        out.append({"list": "Rock Corpus RS 200", "artist": artist, "title": title, "seconds": None,
                    "kind": "home" if ok else "out", "label": firsts[0] if ok else -1,
                    "note": "" if ok else ("the two analysts differ" if len(set(firsts)) > 1 else "the key changes" if changes else "missing")})
    return out


MAJOR, AEOLIAN = [2, 2, 1, 2, 2, 2], [2, 1, 2, 2, 1, 2]


def read_hooktheory(d):
    data = json.load(gzip.open(os.path.join(d, "hooktheory", "Hooktheory.json.gz")))
    groups = defaultdict(list)
    for v in data.values():
        h = v["hooktheory"]; groups[(h["artist"], h["song"])].append(v)
    out = []
    for (artist, song), secs in groups.items():
        keys = [k for v in secs for k in v["annotations"]["keys"]]
        tonics = {k["tonic_pitch_class"] for k in keys}
        modes = {("major" if k["scale_degree_intervals"] == MAJOR else "minor" if k["scale_degree_intervals"] == AEOLIAN else "modal") for k in keys}
        kind, label, note = "out", -1, ""
        if len(tonics) == 1 and keys:
            t = tonics.pop()
            if modes == {"major"}: kind, label = "key", t
            elif modes == {"minor"}: kind, label = "key", t + 12
            else: kind, label, note = "home", t, "modal or mixed modes"
        else: note = "the sections differ"
        out.append({"list": "Hooktheory", "artist": artist, "title": song, "seconds": None, "kind": kind,
                    "label": label, "note": note, "sections": len(secs)})
    return out


READERS_OF = (read_keyfinder, read_billboard, read_isophonics, read_rockcorpus, read_hooktheory)
LABEL_COLUMNS = ["list", "artist", "title", "seconds", "kind", "label", "note"]


def main_lists():
    d = os.path.join(own(), "lists"); rows = []
    for fn in READERS_OF:
        got = fn(d); rows += got
        c = Counter(r["kind"] for r in got)
        print(f"{got[0]['list']}: {len(got)} entries; full key {c['key']}, home note only {c['home']}, left out {c['out']}")
    with open(os.path.join(d, "labels.tsv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, LABEL_COLUMNS, delimiter="\t", lineterminator="\n", extrasaction="ignore")
        w.writeheader(); w.writerows(rows)


def load_labels():
    rows = list(csv.DictReader(open(os.path.join(own(), "lists", "labels.tsv")), delimiter="\t"))
    for r in rows: r["label"] = int(r["label"]); r["seconds"] = float(r["seconds"]) if r["seconds"] else None
    return rows


# ------------------------------------------------------------------------------------------------ the crates
def read_crate(folder):
    """The crate file's songs, read-only: id, artist, title, file name, place, size, SHA-256, length, and what it
    holds about the key."""
    with open(os.path.join(folder, "crate.json"), "rb") as fh: d = json.load(fh)
    out = []
    for t in d["tracks"]:
        f, i, k, a = t.get("file") or {}, t.get("ident") or {}, t.get("key") or {}, t.get("analysis") or {}
        out.append({"crate": os.path.basename(folder.rstrip("/")), "id": t["id"], "artist": i.get("artist") or "",
                    "title": i.get("title") or "", "file": f.get("name") or "", "rel": f.get("rel") or "",
                    "bytes": f.get("bytes"), "sha256": f.get("sha256") or "", "seconds": f.get("duration_s"),
                    "key_source": k.get("source") or "", "key": f"{k.get('key', '')} {k.get('scale', '')}".strip(),
                    "key_home": "key_home" in t, "engine": a.get("engine") or "", "analysed": (a.get("analysed_at") or "")[:10],
                    "flags": ",".join(t.get("flags") or []), "features": ",".join(t.get("features_present") or [])})
    return out


def songs_of(crates):
    seen, out = set(), []
    for c in crates:
        for s in read_crate(c):
            if s["sha256"] and s["sha256"] in seen: continue
            seen.add(s["sha256"]); out.append(s)
    return out


def match(entries, songs):
    """[(entry, song, rule, why)] with each list entry's best song: strict before loose; one song per entry."""
    by_title = defaultdict(list)
    for s in songs: by_title[title_parts(s["title"])[0]].append(s)
    out = []
    for e in entries:
        best = None
        for s in by_title.get(title_parts(e["title"])[0], []):
            rule, why = compare_names(e, s)
            if rule == "strict" and (best is None or best[2] != "strict"): best = (e, s, rule, why)
            elif rule == "loose" and best is None: best = (e, s, rule, why)
        if best: out.append(best)
    return out


def one_label(labels):
    """The labels several entries give one song -> ('key', k) | ('home', h) | ('out', reason)."""
    keys = {l for k, l in labels if k == "key"}; homes = {l for k, l in labels if k == "home"} | {l % 12 for l in keys}
    if len(keys) > 1 or len(homes) > 1: return "out", "the lists disagree"
    if keys: return "key", keys.pop()
    if homes: return "home", homes.pop()
    return "out", "no usable label"


def song_table(matches, rule="strict"):
    """{song id: (kind, label, lists)} under one rule (loose includes strict)."""
    per = defaultdict(list)
    for e, s, r, _ in matches:
        if r == "strict" or rule == "loose":
            if e["kind"] in ("key", "home"): per[s["id"]].append((e["list"], e["kind"], e["label"]))
    out = {}
    for sid, ls in per.items():
        k, l = one_label([(a, b) for _, a, b in ls]); out[sid] = (k, l, sorted({x for x, _, _ in ls}))
    return out


MATCH_COLUMNS = ["song", "crate", "list", "rule", "why", "kind", "label", "list_artist", "list_title", "artist", "title",
                 "seconds", "list_seconds", "sha256", "bytes", "rel"]


def totals(entries, matches, songs, say=print):
    say(f"crate songs read: {len(songs)} (distinct files by SHA-256)")
    for name in LISTS:
        es = [e for e in entries if e["list"] == name]; ms = [m for m in matches if m[0]["list"] == name]
        st = [m for m in ms if m[2] == "strict"]; lo = [m for m in ms if m[2] == "loose"]
        use = lambda xs, k: len({m[1]["id"] for m in xs if m[0]["kind"] == k})
        why = Counter(m[3] for m in lo)
        say(f"{name}: {len(es)} entries; strict {len({m[1]['id'] for m in st})} songs (full key {use(st, 'key')}, home note only "
            f"{use(st, 'home')}, label left out {use(st, 'out')}); loose adds {len({m[1]['id'] for m in lo})} "
            f"(full key {use(lo, 'key')}, home {use(lo, 'home')}); why loose: {dict(why)}")
    for rule in ("strict", "loose"):
        t = song_table(matches, rule); c = Counter(v[0] for v in t.values())
        multi = sum(1 for v in t.values() if len(v[2]) > 1)
        say(f"pooled, {rule}{' (strict and loose together)' if rule == 'loose' else ''}: {len(t)} songs; full key {c['key']}, "
            f"home note only {c['home']}, left out because the lists disagree {c['out']}; on more than one list {multi}")
        if rule == "strict":
            k = [v for v in t.values() if v[0] == "key"]
            say(f"  full-key songs labelled minor: {sum(1 for v in k if v[1] >= 12)} of {len(k)}")


def main_match():
    cfg = config(); entries = load_labels(); songs = songs_of(cfg["crates"]); m = match(entries, songs)
    with open(os.path.join(own(), "matches.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(MATCH_COLUMNS)
        for e, s, r, why in m:
            w.writerow([s["id"], s["crate"], e["list"], r, why, e["kind"], e["label"], e["artist"], e["title"], s["artist"],
                        s["title"], s["seconds"], e["seconds"] or "", s["sha256"], s["bytes"], s["rel"]])
    totals(entries, m, songs)


def load_matches():
    rows = list(csv.DictReader(open(os.path.join(own(), "matches.tsv")), delimiter="\t"))
    out = []
    for r in rows:
        e = {"list": r["list"], "kind": r["kind"], "label": int(r["label"]), "artist": r["list_artist"], "title": r["list_title"]}
        s = {"id": r["song"], "crate": r["crate"], "sha256": r["sha256"], "bytes": int(r["bytes"]), "rel": r["rel"],
             "seconds": float(r["seconds"])}
        out.append((e, s, r["rule"], r["why"]))
    return out


def main_crate():
    cfg = config(); songs = {s["id"]: s for s in songs_of(cfg["crates"])}
    t = song_table(load_matches(), "strict"); ss = [songs[i] for i in t]
    print(f"strict-matched songs: {len(ss)}; by crate {dict(Counter(s['crate'] for s in ss))}")
    print(f"key stored: {sum(1 for s in ss if s['key'])}; where it came from: {dict(Counter(s['key_source'] for s in ss))}")
    print(f"engine: {dict(Counter(s['engine'] for s in ss))}; analysed on: {dict(Counter(s['analysed'] for s in ss))}")
    print(f"marked key_uncertain: {sum(1 for s in ss if 'key_uncertain' in s['flags'])}; a home note kept with the mode left open: "
          f"{sum(1 for s in ss if s['key_home'])}")
    print("an Apple key in the crate: none (a crate record has no field for one; the key block is the engine's own)")


# ------------------------------------------------------------------------------------------------ the audio
def scored_songs():
    """The strict-matched songs with a usable label: [(song id, sha256, bytes, rel, kind, label)]. A list named in
    config "exclude_lists" is left out entirely (for the owner's decision on Hooktheory's NonCommercial terms)."""
    skip = set(config().get("exclude_lists", []))
    ms = [m for m in load_matches() if m[0]["list"] not in skip]
    t = song_table(ms, "strict"); seen = {}
    for e, s, r, _ in ms:
        if s["id"] in t and t[s["id"]][0] != "out": seen[s["id"]] = (s["id"], s["sha256"], s["bytes"], s["rel"], *t[s["id"]][:2])
    return list(seen.values())


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def main_locate():
    """Each scored song's file under the roots: first by its relative place, else by size; kept only if its SHA-256
    is the crate's. Read-only."""
    cfg = config(); roots = [r for r in cfg["roots"] if os.path.isdir(r)]
    if not roots: sys.exit("no audio root is connected (OWN/config.json, roots)")
    songs = scored_songs(); want_sizes = {s[2] for s in songs}; by_size = defaultdict(list)
    for root in roots:
        for dp, _, fs in os.walk(root):
            for f in fs:
                p = os.path.join(dp, f)
                try: n = os.path.getsize(p)
                except OSError: continue
                if n in want_sizes: by_size[n].append(p)
    out, missing = [], 0
    for sid, sha, n, rel, kind, label in songs:
        cands = [os.path.join(r, rel) for r in roots if os.path.exists(os.path.join(r, rel))] + by_size.get(n, [])
        hit = next((p for p in dict.fromkeys(cands) if os.path.getsize(p) == n and sha256_of(p) == sha), None)
        if hit: out.append((sid, hit))
        else: missing += 1
    with open(os.path.join(own(), "located.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["song", "path"]); w.writerows(out)
    print(f"scored songs {len(songs)}; found with the crate's SHA-256 {len(out)}; not found {missing}")


def located():
    p = os.path.join(own(), "located.tsv")
    return {r["song"]: r["path"] for r in csv.DictReader(open(p), delimiter="\t")} if os.path.exists(p) else {}


def decode44(path):
    import numpy as np
    try:
        import soundfile as sf
        y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1); how = "soundfile"
        if sr != 44100:
            import soxr
            y = soxr.resample(y, sr, 44100, quality="HQ").astype(np.float32)
    except Exception:
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "44100",
                              "-af", "aresample=resampler=soxr", "-"], capture_output=True, check=True).stdout
        y, how = np.frombuffer(pcm, np.float32), "ffmpeg"
    return y, how


_tool = None
def _start(tool, model):
    global _tool
    _tool = subprocess.Popen([tool, "--learned", model], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def _read(item):
    sid, path = item
    y, how = decode44(path)
    _tool.stdin.write(struct.pack("<q", len(y))); _tool.stdin.write(y.astype("<f4").tobytes()); _tool.stdin.flush()
    return sid, _tool.stdout.readline().decode().rstrip("\n").split("\t"), how, len(y) / 44100


DECKIE_COLUMNS = ["song", "answer", "top", "decoder", "seconds"] + [f"p{k}" for k in range(24)]


def main_deckie(jobs=2):
    cfg = config(); tool, model = os.environ.get("KT_X30_TOOL") or cfg["tool"], cfg["model"]
    if tool == "build": tool = build_tool()
    if hashlib.sha256(open(model, "rb").read()).hexdigest() != MODEL_SHA256: sys.exit("the model's file is not the published one")
    sheet = os.path.join(own(), "deckie.tsv"); done = set()
    if os.path.exists(sheet): done = {r["song"] for r in csv.DictReader(open(sheet), delimiter="\t")}
    else:
        with open(sheet, "w", newline="") as fh: csv.writer(fh, delimiter="\t", lineterminator="\n").writerow(DECKIE_COLUMNS)
    todo = [(s, p) for s, p in located().items() if s not in done]
    from multiprocessing import Pool
    with Pool(jobs, initializer=_start, initargs=(tool, model)) as pool, open(sheet, "a", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        for n, (sid, f, how, secs) in enumerate(pool.imap_unordered(_read, todo), 1):
            if len(f) != 26 or f[0] not in ("key", "home", "none"): print(f"a song's answer is not one: {f[:2]}"); continue
            w.writerow([sid, f[0], f[1], how, f"{secs:.1f}"] + f[2:]); fh.flush()
            if n % 50 == 0: print(f"deckie {n}/{len(todo)}", flush=True)
    print(f"deckie: {len(todo)} read this run")


def main_style():
    """YAMNet's mean class scores over each whole song (kt_x25.main_style's code), run in the Python of config
    'style_python' with YAMNET_DIR = config 'yamnet_dir'; -> OWN/style.json (song: [club score, other score])."""
    cfg = config(); out = os.path.join(own(), "style.json")
    if os.environ.get("KT_X30_STYLE_CHILD") != "1":
        env = dict(os.environ, KT_X30_STYLE_CHILD="1", YAMNET_DIR=cfg["yamnet_dir"], TF_CPP_MIN_LOG_LEVEL="2")
        sys.exit(subprocess.run(["nice", "-n", "19", cfg["style_python"], os.path.abspath(__file__), "style"], env=env).returncode)
    import numpy as np, kt_x25
    ydir = os.environ["YAMNET_DIR"]; sys.path.insert(0, ydir)
    import params as yp, yamnet as ym
    P = yp.Params(); model = ym.yamnet_frames_model(P); model.load_weights(os.path.join(ydir, "yamnet.h5"))
    names = [r["display_name"] for r in csv.DictReader(open(os.path.join(ydir, "yamnet_class_map.csv")))]
    ci = [names.index(c) for c in kt_x25.CLUB]; oi = [names.index(c) for c in kt_x25.OTHER]
    have = json.load(open(out)) if os.path.exists(out) else {}
    for n, (sid, path) in enumerate(located().items()):
        if sid in have: continue
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True, check=True).stdout
        s = np.asarray(model(np.frombuffer(pcm, np.float32))[0]).mean(0)
        have[sid] = [float(s[ci].max()), float(s[oi].max())]
        if n % 50 == 0: json.dump(have, open(out, "w")); print(f"style {n}", flush=True)
    json.dump(have, open(out, "w")); print(f"style: {len(have)} songs")


def kind_of(club, other):
    import kt_x25
    if club >= kt_x25.RATIO * other and club >= kt_x25.FLOOR: return "club"
    if other >= kt_x25.RATIO * club and other >= kt_x25.FLOOR: return "other"
    return "unclear"


# ------------------------------------------------------------------------------------------------ Apple, in the simulator
def sim_udid(name):
    d = json.loads(subprocess.run(["xcrun", "simctl", "list", "devices", "-j"], capture_output=True, text=True, check=True).stdout)
    hits = [x for rt in d["devices"].values() for x in rt if x["name"] == name]
    if len(hits) != 1: sys.exit(f"want exactly one simulator named {name}, found {len(hits)}")
    return hits[0]["udid"], hits[0]["state"]


def mubench_app(udid):
    repo = os.path.dirname(os.path.dirname(HERE)); dd = os.path.join(own(), "build")
    app = os.path.join(dd, "Build", "Products", "Debug-iphonesimulator", "MUBench.app")
    if not os.path.exists(app):
        subprocess.run(["nice", "-n", "19", "xcodebuild", "-project", os.path.join(repo, "tools", "mubench", "MUBench.xcodeproj"),
                        "-scheme", "MUBench", "-configuration", "Debug", "-destination", f"platform=iOS Simulator,id={udid}",
                        "-derivedDataPath", dd, "-jobs", "2", "build"], check=True)
    return app


def free_gb(path): return shutil.disk_usage(path).free / 1e9


def mubench(udid, items, outdir, tries=3, seconds=None):
    """mubench over items, one at a time, in the simulator; its console goes to OWN/mu.log. A launch that never
    starts the bench (the simulator not ready yet) is tried again, then the run stops. With `seconds`, a run that
    takes longer is ended (on Dec 5, 2026 the simulator's first open of a file on the external drive never returned)."""
    import time
    man = os.path.join(own(), "mu_manifest.json"); json.dump([{"id": i, "path": p} for i, p in items], open(man, "w"))
    for t in range(tries):
        try:
            r = subprocess.run(["xcrun", "simctl", "launch", "--console", udid, "io.deckie.mubench", "-manifest", man,
                                "-outdir", outdir], capture_output=True, text=True, timeout=seconds)
        except subprocess.TimeoutExpired:
            subprocess.run(["xcrun", "simctl", "terminate", udid, "io.deckie.mubench"], capture_output=True)
            print(f"apple: mubench ended after {seconds} s without finishing"); return
        with open(os.path.join(own(), "mu.log"), "a") as fh: fh.write(r.stdout + r.stderr)
        if "MUBench on" in r.stdout: return
        subprocess.run(["xcrun", "simctl", "terminate", udid, "io.deckie.mubench"], capture_output=True); time.sleep(20)
    sys.exit("apple: mubench did not start in the simulator (see OWN/mu.log)")


def main_apple(batch=10):
    cfg = config(); udid, state = sim_udid(cfg.get("simulator", "deckie-mubench"))
    if state != "Booted": subprocess.run(["xcrun", "simctl", "boot", udid])     # bootstatus below says whether it came up
    try:
        subprocess.run(["xcrun", "simctl", "bootstatus", udid, "-b"], check=True)
        subprocess.run(["xcrun", "simctl", "install", udid, mubench_app(udid)], check=True)
        read_with_apple(cfg, udid, batch)
    finally:
        if cfg.get("shutdown_simulator", True): subprocess.run(["xcrun", "simctl", "shutdown", udid])


def read_with_apple(cfg, udid, batch):
    outdir = os.path.join(own(), "mu"); os.makedirs(outdir, exist_ok=True)
    todo = [(s, p) for s, p in located().items() if not os.path.exists(os.path.join(outdir, s + ".mu.json"))]
    if todo:
        in_place = False
        if cfg.get("apple_in_place", True) and os.environ.get("KT_X30_COPY") != "1":
            mubench(udid, todo[:1], outdir, seconds=300)     # can the simulator open the drive in place?
            in_place = os.path.exists(os.path.join(outdir, todo[0][0] + ".mu.json"))
        print(f"apple: the simulator {'reads' if in_place else 'cannot read'} the files in place")
        if in_place: mubench(udid, todo[1:], outdir)
        else:
            floor = float(cfg.get("disk_floor_gb", 30)); tmp = os.path.join(own(), "audio")
            for i in range(0, len(todo), batch):
                part = todo[i:i + batch]; os.makedirs(tmp, exist_ok=True); items = []
                for sid, p in part:
                    if free_gb(tmp) - os.path.getsize(p) / 1e9 < floor: break
                    dst = os.path.join(tmp, sid + os.path.splitext(p)[1]); shutil.copyfile(p, dst); items.append((sid, dst))
                if not items: sys.exit(f"apple: stopped, copying would go below the {floor:.0f} GB floor")
                try: mubench(udid, items, outdir)
                finally:
                    for _, dst in items: os.remove(dst)
    import kt_x9
    rows = []
    for f in sorted(glob.glob(os.path.join(outdir, "*.mu.json"))):
        rngs = ((json.load(open(f)).get("key") or {}).get("ranges")) or []; key = ""
        if rngs:
            v = max(rngs, key=lambda x: kt_x9._secs(x["range"]["duration"]))["value"]
            if v.get("tonic") in kt_x9.APPLE_NOTE and v.get("mode") in ("major", "minor"):
                key = key_name(kt_x9.APPLE_NOTE[v["tonic"]] + (12 if v["mode"] == "minor" else 0))
        rows.append((os.path.basename(f)[:-len(".mu.json")], key))
    with open(os.path.join(own(), "apple.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["song", "apple"]); w.writerows(rows)
    print(f"apple: {len(rows)} read, {sum(1 for r in rows if r[1])} with a key")


# ------------------------------------------------------------------------------------------------ the tables
def key_of_name(s):
    m = re.match(r"^([A-G][#b]?) (major|minor)$", (s or "").strip())
    return PC[m.group(1)] + (12 if m.group(2) == "minor" else 0) if m and m.group(1) in PC else None


def table_data(songs, deckie, apple, style):
    """Joined arrays for the songs with a Deckie reading, an Apple key and a kind. songs: [(id, kind, label)]."""
    import numpy as np, kt_x29
    rows = [(i, k, l) for i, k, l in songs if i in deckie and key_of_name(apple.get(i)) is not None and i in style]
    P = np.array([deckie[i] for i, _, _ in rows]).reshape(-1, 24)
    kinds = np.array([kind_of(*style[i]) for i, _, _ in rows])
    T = kt_x29.READERS[0][1]
    shift = (np.where(kinds == "club", kt_x29.logit(kt_x29.CLUB_SHARE), kt_x29.logit(kt_x29.SHIPPED_SHARE)) - kt_x29.logit(kt_x29.SHIPPED_SHARE)) / T
    L = np.log(P + 1e-30); L[:, 12:] += shift[:, None]; L -= L.max(1, keepdims=True); Q = np.exp(L); Q /= Q.sum(1, keepdims=True)
    return {"kind": np.array([k for _, k, _ in rows]), "y": np.array([l for _, _, l in rows]), "style": kinds,
            "apple": np.array([key_of_name(apple[i]) for i, _, _ in rows]), "P": {"shipped": P, "B": Q}}


def tables(songs, deckie, apple, style):
    """The X29 measures on the full-key songs and the home note on the home-note songs; totals only."""
    import numpy as np, kt_x5
    D = table_data(songs, deckie, apple, style); out = []
    sg = lambda x: "0.0" if f"{x:+.1f}" in ("+0.0", "-0.0") else f"{x:+.1f}"
    full = D["kind"] == "key"; home = D["kind"] == "home"
    n_all = Counter(k for _, k, _ in songs)
    out += [f"Songs with a label: full key {n_all['key']}, home note only {n_all['home']}. Read by all three and sorted: full key "
            f"{int(full.sum())}, home note only {int(home.sum())}. Full-key songs sorted club {pct((D['style'][full] == 'club').sum(), full.sum()):.1f} "
            f"percent, other {pct((D['style'][full] == 'other').sum(), full.sum()):.1f}, unclear {pct((D['style'][full] == 'unclear').sum(), full.sum()):.1f}.", ""]
    names = {"shipped": "the shipped file, as shipped", "B": "candidate B (the shipped file, dance only)"}
    y = D["y"][full]; ap = D["apple"][full]; a_ok = ap == y
    top = {r: D["P"][r][full].argmax(1) for r in names}; shown = {r: D["P"][r][full].max(1) >= THRESHOLD for r in names}
    out += ["### 1. The keys each reader shows, against Apple on the same songs", "",
            "| Reader | Songs shown a key | Reader right | Apple right | Reader minus Apple, points | 95 percent interval | Only the reader right | Only Apple right | Sign test, p | Verdict |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for r, nm in names.items():
        s = shown[r]; c = kt_x5.compare(top[r][s] == y[s], a_ok[s])
        v = "ahead" if c["diff"] > 0 and c["lo"] > 0 else "behind" if c["hi"] < 0 else "level"
        out.append(f"| {nm} | {c['n']} | {c['deckie']:.1f} | {c['apple']:.1f} | {sg(c['diff'])} | {sg(c['lo'])} to {sg(c['hi'])} | "
                   f"{c['only_d']} | {c['only_a']} | {kt_x5.p_text(c['p'])} | {v} |")
    out += ["", "### 2 and 4. Every full-key song given a key", "",
            "| Reader | Songs | Key right | Home note right | Mode right given the home note, major-labelled | minor-labelled | Shown a key |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    M = y < 12
    def line(nm, p, sh):
        ok = p == y; hr = p % 12 == y % 12
        return (f"| {nm} | {len(y)} | {pct(ok.sum(), len(y)):.1f} | {pct(hr.sum(), len(y)):.1f} | {pct((ok & hr & M).sum(), (hr & M).sum()):.1f} | "
                f"{pct((ok & hr & ~M).sum(), (hr & ~M).sum()):.1f} | {sh} |")
    for r, nm in names.items(): out.append(line(nm, top[r], f"{pct(shown[r].sum(), len(y)):.1f}"))
    out.append(line("Apple", ap, ""))
    d = (top["B"] == y).astype(int) - (top["shipped"] == y).astype(int)
    c = kt_x5.compare(top["B"] == y, top["shipped"] == y); nc = D["style"][full] != "club"
    worse = pct(d[nc].sum(), nc.sum()) if nc.any() else 0.0
    better = c["diff"] > 0 and c["lo"] > 0 and worse >= -0.5
    out += ["", "### 3. Candidate B against the shipped file, every full-key song", "",
            f"Key right {c['deckie']:.1f} against {c['apple']:.1f}: {sg(c['diff'])} points (interval {sg(c['lo'])} to {sg(c['hi'])}; "
            f"B alone right on {c['only_d']}, the shipped file alone on {c['only_a']}; sign test p {kt_x5.p_text(c['p'])}). On the "
            f"{int(nc.sum())} songs not sorted club: {sg(worse)} points. By X29's rule B is {'BETTER' if better else 'not shown better'}.", ""]
    yh = D["y"][home]; out += ["### The home-note songs", "", "| Reader | Songs | Home note right |", "|---|---:|---:|"]
    for r, nm in names.items(): out.append(f"| {nm} | {len(yh)} | {pct((D['P'][r][home].argmax(1) % 12 == yh).sum(), len(yh)):.1f} |")
    out.append(f"| Apple | {len(yh)} | {pct((D['apple'][home] % 12 == yh).sum(), len(yh)):.1f} |")
    return out


def main_tables():
    deckie = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(own(), "deckie.tsv")), delimiter="\t")}
    apple = {r["song"]: r["apple"] for r in csv.DictReader(open(os.path.join(own(), "apple.tsv")), delimiter="\t")}
    style = json.load(open(os.path.join(own(), "style.json")))
    songs = [(s[0], s[4], s[5]) for s in scored_songs()]
    # Added Dec 5, 2026, before any song was read: every table twice, on all the strict songs (the main result) and
    # without the songs whose only label is from Hooktheory (the list whose terms say non-commercial).
    lists = {k: v[2] for k, v in song_table(load_matches(), "strict").items()}
    other = [s for s in songs if lists.get(s[0]) != ["Hooktheory"]]
    demote = lambda ls: [("#" + l) if l.startswith("### ") else l for l in ls]
    body = "\n".join([BEGIN, "", "### A. All the strict songs (the main result)", ""] + demote(tables(songs, deckie, apple, style)) +
                     ["", "### B. Without the songs whose only label is from Hooktheory (non-commercial terms)", ""] +
                     demote(tables(other, deckie, apple, style)) + ["", END])
    text = open(RESULTS).read()
    if BEGIN not in text or END not in text: sys.exit("x30_own_library_results.md has lost its tables marks")
    open(RESULTS, "w").write(text[:text.index(BEGIN)] + body + text[text.index(END) + len(END):]); print(body)


def build_tool():
    """deckie-keyparity built from this checkout (release, at nice 19, two jobs), so the reader is the current code."""
    pkg = os.path.join(os.path.dirname(os.path.dirname(HERE)), "core")
    subprocess.run(["nice", "-n", "19", "swift", "build", "-c", "release", "-j", "2", "--product", "deckie-keyparity",
                    "--package-path", pkg], check=True)
    out = subprocess.run(["swift", "build", "-c", "release", "--package-path", pkg, "--show-bin-path"], capture_output=True,
                         text=True, check=True).stdout.strip()
    return os.path.join(out, "deckie-keyparity")


def check(cfg):
    """Everything `all` needs, before anything is read. Returns the problems."""
    bad = []
    if not any(os.path.isdir(r) for r in cfg.get("roots", [])): bad.append("the drive is not connected")
    if not os.path.exists(cfg.get("model", "")): bad.append("the model's file is missing")
    yd = cfg.get("yamnet_dir", "")
    for f in ("yamnet.h5", "params.py", "features.py", "yamnet.py", "yamnet_class_map.csv"):
        if not os.path.exists(os.path.join(yd, f)): bad.append(f"YAMNet: {f} missing in yamnet_dir"); break
    if not os.path.exists(cfg.get("style_python", "")): bad.append("style_python (a Python with TensorFlow) is missing")
    try: sim_udid(cfg.get("simulator", "deckie-mubench"))
    except SystemExit as e: bad.append(str(e))
    if free_gb(own()) < float(cfg.get("disk_floor_gb", 30)): bad.append("free disk is under the floor")
    return bad


def main_all():
    cfg = config(); bad = check(cfg)
    if bad: sys.exit("not started: " + "; ".join(bad))
    subprocess.Popen(["caffeinate", "-i", "-m", "-s", "-w", str(os.getpid())])     # the Mac stays awake while this runs
    os.nice(19)
    if cfg.get("tool", "build") == "build":
        os.environ["KT_X30_TOOL"] = build_tool()
    main_locate(); main_deckie()
    rc = subprocess.run([sys.executable, os.path.abspath(__file__), "style"]).returncode
    if rc: sys.exit("style: failed")
    main_apple(); main_tables()


# ------------------------------------------------------------------------------------------------ the self-test
def selftest():
    """Made-up names only. Checks the matching rules and runs the table code on made-up readings."""
    E = lambda a, t, k="key", l=7, s=None, lst="KeyFinder v2": {"list": lst, "artist": a, "title": t, "kind": k, "label": l, "seconds": s}
    S = lambda a, t, f="", s=200.0, i="x": {"id": i, "artist": a, "title": t, "file": f, "seconds": s, "sha256": i}
    cases = [
        (E("The Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons", "Morning Lantern (2011 Remaster)"), "strict"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons feat. Dot Ray", "Morning Lantern"), "strict"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons", "Morning Lantern (Dot Ray Remix)"), None),
        (E("Velvet Pigeons", "Morning Lantern (Dot Ray Remix)"), S("Velvet Pigeons", "Morning Lantern (Dot Ray Remix)"), "strict"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons", "Morning Lantern (Live)"), None),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons", "Morning Lantern (Clean)"), "loose"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons", "Morning Lantern (Radio Edit)"), "loose"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons & Dot Ray", "Morning Lantern"), "loose"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Copper Hens", "Morning Lantern"), None),
        (E("Velvet Pigeons", "Morning Lantern", s=200), S("Velvet Pigeons", "Morning Lantern", s=260), "loose"),
        (E("Velvet Pigeons", "Morning Lantern", s=200), S("Velvet Pigeons", "Morning Lantern", s=207), "strict"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons", "Morning Lantern", f="Velvet Pigeons - Morning Lantern (Intro).mp3"), "loose"),
        (E("Velvet Pigeons", "Morning Lantern"), S("Velvet Pigeons", "Morning Lantern - Karaoke Version"), None),
        (E("Velvet Pigeons", "Rock 'n' Roll Mile"), S("Velvet Pigeons", "Rock n Roll Mile"), "strict"),
        (E("Velvet Pigeons", "Mix Tape Summer"), S("Velvet Pigeons", "Mix Tape Summer"), "strict"),
        (E("Beyonce-like Star", "Halo Ring"), S("Beyoncé-like Star", "Halo Ring"), "strict"),
    ]
    bad = 0
    for e, s, want in cases:
        got, why = compare_names(e, s)
        if got != want: bad += 1; print(f"MATCH WRONG: {e['artist']!r} {e['title']!r} vs {s['artist']!r} {s['title']!r}: {got} ({why}), want {want}")
    assert one_label([("key", 19), ("home", 7)]) == ("key", 19)
    assert one_label([("key", 19), ("key", 7)])[0] == "out" and one_label([("home", 2), ("home", 3)])[0] == "out"
    m = match([E("Velvet Pigeons", "Morning Lantern", l=19), E("Copper Hens", "Slow Kettle", k="home", l=2, lst="McGill Billboard")],
              [S("Velvet Pigeons", "Morning Lantern", i="a"), S("Copper Hens", "Slow Kettle", i="b"), S("Copper Hens", "Other Song", i="c")])
    t = song_table(m); assert t == {"a": ("key", 19, ["KeyFinder v2"]), "b": ("home", 2, ["McGill Billboard"])}, t
    # the table code on made-up readings
    import numpy as np
    rng = np.random.default_rng(1); songs, deckie, apple, style = [], {}, {}, {}
    for i in range(300):
        sid = f"s{i}"; k = int(rng.integers(0, 24)); kind = "key" if i < 220 else "home"
        songs.append((sid, kind, k if kind == "key" else k % 12))
        p = rng.dirichlet(np.ones(24) * 0.3); p[k] += rng.random() * 2; deckie[sid] = list(p / p.sum())
        apple[sid] = key_name(k if rng.random() < 0.7 else int(rng.integers(0, 24)))
        style[sid] = [0.1, 0.01] if i % 3 == 0 else [0.01, 0.1] if i % 3 == 1 else [0.05, 0.04]
    lines = tables(songs, deckie, apple, style)
    print("\n".join(lines))
    print(f"selftest: {len(cases) - bad} of {len(cases)} matching cases right; the table code ran")
    if bad: sys.exit(1)


if __name__ == "__main__":
    a = sys.argv[1:]
    steps = {"lists": main_lists, "match": main_match, "crate": main_crate, "locate": main_locate, "deckie": main_deckie,
             "style": main_style, "apple": main_apple, "tables": main_tables, "all": main_all, "selftest": selftest,
             "check": lambda: print("\n".join(check(config())) or "ready")}
    if len(a) == 1 and a[0] in steps: steps[a[0]]()
    else: print(__doc__); sys.exit(2)
