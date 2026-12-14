#!/usr/bin/env python3
"""Songs added to the owner's library on Dec 10, 2026, scored against key labels made by people: a small first look
(Dec 13, 2026). A sibling of key trial X30 (kt_x30.py), whose functions it imports unchanged.

EVALUATION ONLY, AND PRIVATE. The songs are the owner's; they are for testing only, never for training or tuning.
Nothing with a song in it is written inside the repository: the folders to read, the matches, the readings and every
per-song table live in OWN/added (OWN is key trial X30's private folder, .scratch/key-own-library, which git
ignores). This script writes nothing else in OWN and changes nothing X30 wrote there. What it prints and what goes
into own_added_results.md are totals and percentages only. The library is read and never written: no file in it is
opened for writing, moved, renamed or deleted. Nothing from the library is sent to any outside service.

  python kt_own_added.py match      the new files against X30's lists -> OWN/added/matches.tsv, songs.tsv, located.tsv
  python kt_own_added.py deckie     the shipped file on the scored songs -> OWN/added/deckie.tsv
  python kt_own_added.py style      the kind by YAMNet -> OWN/added/style.json
  python kt_own_added.py apple      Apple in the simulator -> OWN/added/apple.tsv
  python kt_own_added.py tables     the totals and tables (printed; pasted into own_added_results.md)
  python kt_own_added.py run        all five, once
  python kt_own_added.py selftest   the parsing, the grouping and the table code on made-up names and numbers

OWN/added/config.json (private): {"folders": [the folders the songs were added to], "tool": "build", "model": the
published file, "yamnet_dir", "style_python", "simulator": "deckie-mubench", "mubench_app": the MUBench.app X30
built, "disk_floor_gb": 15, "shutdown_simulator": true, "apple_in_place": true}.

FIXED ON DEC 13, 2026, BEFORE ANY OF THESE SONGS WAS MATCHED OR READ BY ANY READER, AND NOT TO BE CHANGED AFTER ANY
NUMBER IS SEEN

  The songs. Every mp3 file under the folders in OWN/added/config.json (the songs added on Dec 10, 2026). Two files
    with the same SHA-256 are one song. They are in no crate file, so artist and title come from the file name, in
    the pattern "NN. Artist - Title.mp3": the track number, a full stop, the artist up to the first " - ", the title
    after it. A file name without " - " is left out and counted.

  The labels. X30's table of the published lists, unchanged (OWN/lists/labels.tsv: the KeyFinder data set v2, the
    McGill Billboard annotations, the Isophonics key files, the Rock Corpus RS 200, Hooktheory's song sections).

  Matching. X30's strict rules as far as they apply to a file name, by kt_x30.match and kt_x30.compare_names
    unchanged: the same main artist (main_artist) and the same title (title_parts, norm); no remix, edit, live take
    or other version (VERSION words) in the title or the file name unless the list names that same version; words
    that name the same recording are ignored. The length check applies only where the list gives a length
    (Billboard, Isophonics) and the file's length can be read from its header; otherwise there is none. Loose
    matches are counted, never scored. One label per song by kt_x30.one_label (several lists must agree).
    A song already in X30's scored set is left out and counted: the same SHA-256 as an X30 scored file, or a list
    entry that X30 already scored on a library song.

  The groups, by the lists that label a song: KeyFinder (on the KeyFinder list); open (Billboard or Rock Corpus,
    not KeyFinder); Isophonics (not either of those); Hooktheory only. The Robbie Williams key list is not among
    X30's lists, so no song can match it. And the label kind: full key, or home note only.

  Reading. Each scored file whole, in place, read-only. The shipped reader as kt_x30's deckie step reads it
    (deckie-keyparity --learned with the published file, SHA-256 checked; decoded to mono 44.1 kHz; two jobs at
    nice 19). Apple as kt_x30's apple step reads it (tools/mubench in the simulator deckie-mubench, Apple's key its
    longest key range); if the simulator cannot open the drive in place, files are copied into OWN/added/audio in
    batches and deleted after each batch, never below 15 GB free. The kind (club, other, unclear) by kt_x30's
    style step, YAMNet as X25 sorts, because it is cheap to reuse; it is reported, never used to change a reading.

  The measures, descriptive only, on the full-key songs Apple gave a key:
    the shipped file's likeliest key right on every song; the songs it shows a key (probability at least 0.5), and
    its key right on them; Apple right on every song and on those same shown songs; home note right for both.
    The same rows for the songs that are not Hooktheory-only, and for the KeyFinder songs alone. On the home-note
    songs Apple gave a key: home note right for both. Beside them the share sorted club, other and unclear.
    Each share carries a 95 percent bootstrap interval (10,000 draws over songs, seed 20261204), and the shipped
    file minus Apple carries kt_x5.compare's paired interval and sign test.

  No verdict. With a few dozen songs these numbers are a first look: the intervals will be wide, and nothing is
    decided, tuned or trained on them."""
import os, re, sys, csv, json, hashlib, subprocess
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kt_x30 as X

OWN = os.environ.get("DECKIE_OWN_LIBRARY") or X.own()
if os.path.basename(OWN.rstrip("/")) == "added": OWN = os.path.dirname(OWN.rstrip("/"))   # the style child
ADDED = os.path.join(OWN, "added")
os.environ["DECKIE_OWN_LIBRARY"] = ADDED     # kt_x30's steps now read and write OWN/added only

SEED, DRAWS, THRESHOLD = 20261204, 10000, 0.5
NAME = re.compile(r"^\s*\d+\s*\.\s*(.+?) - (.+)$")
GROUPS = ("KeyFinder", "open", "Isophonics", "Hooktheory only")


def cfg(): return json.load(open(os.path.join(ADDED, "config.json")))


def in_own(fn, *a):
    """Run one of kt_x30's functions on X30's own folder (read only: load_matches, scored_songs, load_labels)."""
    os.environ["DECKIE_OWN_LIBRARY"] = OWN
    try: return fn(*a)
    finally: os.environ["DECKIE_OWN_LIBRARY"] = ADDED


def parse_name(fname):
    """(artist, title) from 'NN. Artist - Title.mp3', or None."""
    m = NAME.match(os.path.splitext(os.path.basename(fname))[0])
    return (m.group(1).strip(), m.group(2).strip()) if m else None


def group_of(lists):
    s = set(lists)
    if "KeyFinder v2" in s: return "KeyFinder"
    if s & {"McGill Billboard", "Rock Corpus RS 200"}: return "open"
    if "Isophonics" in s: return "Isophonics"
    return "Hooktheory only" if s == {"Hooktheory"} else "other"


def seconds_of(path):
    """The file's length from its header, or None (then no length check)."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                           capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip())
    except Exception:
        return None


# ------------------------------------------------------------------------------------------------ match
def main_match():
    c = cfg(); files = []
    for d in c["folders"]:
        for dp, _, fs in os.walk(d):
            files += [os.path.join(dp, f) for f in fs if f.lower().endswith(".mp3") and not f.startswith("._")]
    songs, seen, unparsed, dup = [], set(), 0, 0
    for p in sorted(files):
        sha = X.sha256_of(p)
        if sha in seen: dup += 1; continue
        seen.add(sha); at = parse_name(p)
        if not at: unparsed += 1; continue
        songs.append({"id": sha[:16], "sha256": sha, "artist": at[0], "title": at[1], "file": os.path.basename(p),
                      "path": p, "seconds": None})
    entries = in_own(X.load_labels)
    timed = {X.title_parts(e["title"])[0] for e in entries if e["seconds"]}
    for s in songs:
        if X.title_parts(s["title"])[0] in timed: s["seconds"] = seconds_of(s["path"])
    m = X.match(entries, songs)
    strict = X.song_table(m, "strict"); loose = X.song_table(m, "loose")
    # X30's scored set
    x30 = in_own(X.scored_songs); x30_ids = {r[0] for r in x30}; x30_sha = {r[1] for r in x30}
    x30_entries = {(e["list"], e["artist"], e["title"]) for e, s, r, _ in in_own(X.load_matches) if r == "strict" and s["id"] in x30_ids}
    by_id = {s["id"]: s for s in songs}; overlap, disagree, rows = 0, 0, []
    ents = {}
    for e, s, r, _ in m:
        if r == "strict": ents.setdefault(s["id"], []).append(e)
    for sid, (kind, label, lists) in strict.items():
        s = by_id[sid]
        if s["sha256"] in x30_sha or any((e["list"], e["artist"], e["title"]) in x30_entries for e in ents.get(sid, [])):
            overlap += 1; continue
        if kind == "out": disagree += 1; continue
        rows.append((sid, kind, label, group_of(lists), ",".join(lists)))
    os.makedirs(ADDED, exist_ok=True)
    with open(os.path.join(ADDED, "matches.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["song", "list", "rule", "why", "kind", "label", "list_artist", "list_title", "artist", "title", "seconds", "path"])
        for e, s, r, why in m:
            w.writerow([s["id"], e["list"], r, why, e["kind"], e["label"], e["artist"], e["title"], s["artist"], s["title"],
                        s["seconds"] or "", s["path"]])
    with open(os.path.join(ADDED, "songs.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["song", "kind", "label", "group", "lists"]); w.writerows(rows)
    with open(os.path.join(ADDED, "located.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["song", "path"])
        w.writerows((r[0], by_id[r[0]]["path"]) for r in rows)
    t = {"files": len(files), "duplicates": dup, "no_artist_title": unparsed, "parsed": len(songs),
         "strict_matched": len(strict), "loose_only": len(set(loose) - set(strict)),
         "already_in_x30": overlap, "lists_disagree": disagree, "scored": len(rows),
         "by_group_kind": dict(Counter(f"{g} / {'full key' if k == 'key' else 'home note'}" for _, k, _, g, _ in rows)),
         "on_more_than_one_list": sum(1 for r in rows if "," in r[4]),
         "length_checked": sum(1 for s in songs if s["seconds"]),
         "loose_why": dict(Counter(why for e, s, r, why in m if r == "loose" and s["id"] not in strict))}
    json.dump(t, open(os.path.join(ADDED, "match_totals.json"), "w"), indent=1); print(json.dumps(t, indent=1))


def load_songs():
    return [(r["song"], r["kind"], int(r["label"]), r["group"]) for r in csv.DictReader(open(os.path.join(ADDED, "songs.tsv")), delimiter="\t")]


# ------------------------------------------------------------------------------------------------ read
def main_deckie():
    os.nice(19)
    if cfg().get("tool", "build") == "build": os.environ["KT_X30_TOOL"] = X.build_tool()
    X.main_deckie(jobs=2)


def main_style():
    sys.exit(subprocess.run(["nice", "-n", "19", sys.executable, os.path.join(HERE, "kt_x30.py"), "style"],
                            env=dict(os.environ, DECKIE_OWN_LIBRARY=ADDED)).returncode)


def main_apple():
    c = cfg(); floor = float(c.get("disk_floor_gb", 15))
    if X.free_gb(ADDED) < floor: sys.exit(f"apple: not started, free disk under {floor:.0f} GB")
    udid, state = X.sim_udid(c.get("simulator", "deckie-mubench"))
    if state != "Booted": subprocess.run(["xcrun", "simctl", "boot", udid])
    try:
        subprocess.run(["xcrun", "simctl", "bootstatus", udid, "-b"], check=True)
        app = c.get("mubench_app") or X.mubench_app(udid)
        subprocess.run(["xcrun", "simctl", "install", udid, app], check=True)
        X.read_with_apple(c, udid, 10)
    finally:
        if c.get("shutdown_simulator", True): subprocess.run(["xcrun", "simctl", "shutdown", udid])


# ------------------------------------------------------------------------------------------------ tables
def share_ci(ok):
    import numpy as np
    ok = np.asarray(ok, float); n = len(ok)
    if n == 0: return float("nan"), float("nan"), float("nan")
    rng = np.random.default_rng(SEED); d = np.array([ok[rng.integers(0, n, n)].mean() for _ in range(DRAWS)]) * 100
    lo, hi = np.percentile(d, [2.5, 97.5]); return 100 * ok.mean(), float(lo), float(hi)


def cell(ok):
    v, lo, hi = share_ci(ok)
    return "n/a" if v != v else f"{v:.1f} ({lo:.1f} to {hi:.1f})"


def block(name, songs, deckie, apple):
    """One set of rows for the full-key songs in `songs` with a Deckie reading and an Apple key."""
    import numpy as np, kt_x5
    rows = [s for s in songs if s[1] == "key" and s[0] in deckie and X.key_of_name(apple.get(s[0])) is not None]
    out = [f"#### {name}: {len(rows)} full-key songs read by both", ""]
    if not rows: return out + ["None.", ""]
    y = np.array([s[2] for s in rows]); P = np.array([deckie[s[0]] for s in rows]); ap = np.array([X.key_of_name(apple[s[0]]) for s in rows])
    top = P.argmax(1); shown = P.max(1) >= THRESHOLD; d_ok = top == y; a_ok = ap == y
    out += ["| Measure | Songs | Shipped file, percent (interval) | Apple, percent (interval) |", "|---|---:|---:|---:|",
            f"| Exact key, every song | {len(y)} | {cell(d_ok)} | {cell(a_ok)} |",
            f"| Exact key, the songs the shipped file shows a key | {int(shown.sum())} | {cell(d_ok[shown])} | {cell(a_ok[shown])} |",
            f"| Home note, every song | {len(y)} | {cell(top % 12 == y % 12)} | {cell(ap % 12 == y % 12)} |",
            f"| Share shown a key | {len(y)} | {cell(shown)} | |", ""]
    sg = kt_x5.signed
    for what, s in (("every song", np.ones(len(y), bool)), ("the shown songs", shown)):
        if s.sum() == 0: continue
        c = kt_x5.compare(d_ok[s], a_ok[s])
        out.append(f"- Shipped file minus Apple, exact key on {what}: {sg(c['diff'])} points (paired interval {sg(c['lo'])} to "
                   f"{sg(c['hi'])}; only the shipped file right on {c['only_d']}, only Apple on {c['only_a']}; sign test p {kt_x5.p_text(c['p'])}).")
    return out + [""]


def tables(songs, deckie, apple, style):
    import numpy as np
    out = []
    n = Counter((g, k) for _, k, _, g in songs)
    out += ["| Group | Full key | Home note only |", "|---|---:|---:|"]
    for g in GROUPS: out.append(f"| {g} | {n[(g, 'key')]} | {n[(g, 'home')]} |")
    out.append(f"| All | {sum(v for (g, k), v in n.items() if k == 'key')} | {sum(v for (g, k), v in n.items() if k == 'home')} |")
    full = [s for s in songs if s[1] == "key"]
    read = [s for s in full if s[0] in deckie and X.key_of_name(apple.get(s[0])) is not None]
    out += ["", f"Full-key songs: {len(full)}; read by the shipped file {sum(1 for s in full if s[0] in deckie)}; given a key by Apple "
            f"{sum(1 for s in full if X.key_of_name(apple.get(s[0])) is not None)}; both {len(read)}; labelled minor "
            f"{sum(1 for s in read if s[2] >= 12)} of {len(read)}."]
    ks = Counter(X.kind_of(*style[s[0]]) for s in read if s[0] in style)
    if ks: out.append(f"Sorted by YAMNet (reported only): club {ks['club']}, other {ks['other']}, unclear {ks['unclear']}.")
    out.append("")
    out += block("All scored songs", songs, deckie, apple)
    out += block("Without the Hooktheory-only songs", [s for s in songs if s[3] != "Hooktheory only"], deckie, apple)
    out += block("The KeyFinder songs alone", [s for s in songs if s[3] == "KeyFinder"], deckie, apple)
    home = [s for s in songs if s[1] == "home" and s[0] in deckie and X.key_of_name(apple.get(s[0])) is not None]
    out += [f"#### Home-note songs: {len(home)} read by both", ""]
    if home:
        y = np.array([s[2] for s in home]); P = np.array([deckie[s[0]] for s in home]); ap = np.array([X.key_of_name(apple[s[0]]) for s in home])
        out += ["| Measure | Songs | Shipped file | Apple |", "|---|---:|---:|---:|",
                f"| Home note right | {len(y)} | {cell(P.argmax(1) % 12 == y)} | {cell(ap % 12 == y)} |"]
    return out


def main_tables():
    deckie = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(ADDED, "deckie.tsv")), delimiter="\t")}
    apple = {r["song"]: r["apple"] for r in csv.DictReader(open(os.path.join(ADDED, "apple.tsv")), delimiter="\t")}
    sp = os.path.join(ADDED, "style.json"); style = json.load(open(sp)) if os.path.exists(sp) else {}
    print(json.dumps(json.load(open(os.path.join(ADDED, "match_totals.json"))), indent=1))
    print("\n".join(tables(load_songs(), deckie, apple, style)))


def main_run():
    c = cfg(); floor = float(c.get("disk_floor_gb", 15))
    if X.free_gb(ADDED) < floor: sys.exit(f"not started: free disk under {floor:.0f} GB")
    if not all(os.path.isdir(d) for d in c["folders"]): sys.exit("not started: the drive is not connected")
    subprocess.Popen(["caffeinate", "-i", "-m", "-s", "-w", str(os.getpid())])
    main_match()
    for step in ("deckie", "style", "apple"):
        if subprocess.run([sys.executable, os.path.abspath(__file__), step]).returncode: sys.exit(f"{step}: failed")
    main_tables()


# ------------------------------------------------------------------------------------------------ self-test
def selftest():
    """Made-up names and numbers only; no file is read."""
    assert parse_name("07. Velvet Pigeons - Morning Lantern.mp3") == ("Velvet Pigeons", "Morning Lantern")
    assert parse_name("17.Velvet Pigeons - Morning Lantern (Dot Ray Remix).mp3") == ("Velvet Pigeons", "Morning Lantern (Dot Ray Remix)")
    assert parse_name("1. Copper Hens - Slow Kettle - Live.mp3") == ("Copper Hens", "Slow Kettle - Live")
    assert parse_name("08. Copper Hens Slow Kettle.mp3") is None
    assert group_of(["KeyFinder v2", "Hooktheory"]) == "KeyFinder" and group_of(["Hooktheory"]) == "Hooktheory only"
    assert group_of(["McGill Billboard", "Isophonics"]) == "open" and group_of(["Isophonics", "Hooktheory"]) == "Isophonics"
    E = lambda a, t, l=19, lst="KeyFinder v2": {"list": lst, "artist": a, "title": t, "kind": "key", "label": l, "seconds": None}
    S = lambda f, i: dict(zip(("artist", "title"), parse_name(f)), id=i, file=f, seconds=None, sha256=i)
    m = X.match([E("Velvet Pigeons", "Morning Lantern"), E("Copper Hens", "Slow Kettle", l=2)],
                [S("01. Velvet Pigeons - Morning Lantern.mp3", "a"), S("02. Copper Hens - Slow Kettle (Live).mp3", "b")])
    t = X.song_table(m); assert t == {"a": ("key", 19, ["KeyFinder v2"])}, t
    import numpy as np
    rng = np.random.default_rng(1); songs, deckie, apple, style = [], {}, {}, {}
    for i in range(40):
        sid = f"s{i}"; k = int(rng.integers(0, 24)); kind = "key" if i < 32 else "home"
        songs.append((sid, kind, k if kind == "key" else k % 12, GROUPS[i % 4]))
        p = rng.dirichlet(np.ones(24) * 0.3); p[k] += rng.random() * 2; deckie[sid] = list(p / p.sum())
        apple[sid] = X.key_name(k if rng.random() < 0.7 else int(rng.integers(0, 24)))
        style[sid] = [0.1, 0.01] if i % 3 == 0 else [0.01, 0.1]
    print("\n".join(tables(songs, deckie, apple, style)))
    print("selftest: the parsing, the grouping, the matching and the table code ran")


if __name__ == "__main__":
    steps = {"match": main_match, "deckie": main_deckie, "style": main_style, "apple": main_apple, "tables": main_tables,
             "run": main_run, "selftest": selftest}
    a = sys.argv[1:]
    if len(a) == 1 and a[0] in steps: steps[a[0]]()
    else: print(__doc__); sys.exit(2)
