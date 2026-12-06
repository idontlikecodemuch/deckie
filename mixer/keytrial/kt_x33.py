"""Key trial X33, stage 1: why the home note stays flat (Dec 6, 2026).

Diagnosis only: nothing is trained, fitted, tuned or chosen here. Standard library only. It reads the per-clip
sheets already in this folder (labels, Apple's key, and every Deckie reader's answer across key trials X7 to X31)
and writes the tables of `x33_diagnosis.md` and the per-clip sheet `x33_clips.tsv`.

    python3 kt_x33.py diagnose          # tables to stdout, x33_clips.tsv
    python3 kt_x33.py curve             # the learning curve of kt_curve.py, refitted and extended

The clips are letter X9's pooled set: every clip of MTG (1,270), GiantSteps Key with its original labels (603) and
GTZAN (836) that has a plain major or minor label and a key from Apple; 2,709 in all.

"A Deckie reader" is every trained key model whose answer for every clip is in a sheet here: the shipped file and
each training of each trial (the shipped recipe retrained, and each trial's candidate trainings). Its answer is its
likeliest key ("every clip given a key"). Left out: key trial X31's no-label models read alone (U0 to U2), which are
not key readers (7 to 14 percent right). A clip is "always wrong on the home note" when no reader's likeliest key
has the label's home note.
"""
import csv
import math
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = "C C# D D# E F F# G G# A A# B".split()
FLAT = {"Db": "C#", "Eb": "D#", "Gb": "F#", "Ab": "G#", "Bb": "A#", "Cb": "B", "Fb": "E", "E#": "F", "B#": "C"}
KEYS = [f"{n} {m}" for m in ("major", "minor") for n in NOTES]
SETS = [("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN")]
KEY_RE = re.compile(r"^(.*?)\s*(C|C#|D|D#|E|F|F#|G|G#|A|A#|B) (major|minor)$")
TOP_RE = re.compile(r"^(.*?)(?: top key|_top_key|_key)$")


def norm(k):
    """'Bb minor' -> 'A# minor'; anything not a plain major or minor key -> None."""
    if not k:
        return None
    p = k.strip().split()
    if len(p) != 2 or p[1] not in ("major", "minor"):
        return None
    n = FLAT.get(p[0], p[0])
    return f"{n} {p[1]}" if n in NOTES else None


def home(k):
    return NOTES.index(k.split()[0])


def mode(k):
    return k.split()[1]


def read(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def load():
    """clips: (set, id) -> {label, apple}; answers: (set, id) -> {reader: key}."""
    clips, answers = {}, defaultdict(dict)
    for s, _ in SETS:
        for r in read(os.path.join(HERE, f"x31_clips_{s}.tsv")):
            lab, ap = norm(r["label"]), norm(r.get("apple"))
            if lab and ap:
                clips[(s, r["id"])] = {"label": lab, "apple": ap}
    sheets = [f"x{t}_clips_{{s}}.tsv" for t in (7, 8, 10, 13, 14, 15, 16, 17, 21, 22, 23, 24, 28, 31)]
    for pat in sheets:
        trial = pat.split("_")[0]
        for s, _ in SETS:
            path = os.path.join(HERE, pat.format(s=s))
            rows = read(path)
            head = list(rows[0].keys())
            groups = defaultdict(list)
            for c in head:
                m = KEY_RE.match(c)
                if m and c not in ("label", "apple"):
                    groups[m.group(1) or "candidate"].append(c)
            tops = [c for c in head if TOP_RE.match(c) and "answer" not in c]
            for r in rows:
                key = (s, r["id"])
                if key not in clips:
                    continue
                for g, cols in groups.items():
                    if len(cols) != 24:
                        continue
                    if trial == "x31" and g == "U0":
                        continue
                    if trial == "x28":
                        continue  # x28's 24 columns repeat its own top keys below
                    name = "shipped file" if g == "S" else f"{trial} {g}"
                    best = max(cols, key=lambda c: float(r[c] or 0))
                    answers[key][name] = KEY_RE.match(best).group(2) + " " + KEY_RE.match(best).group(3)
                for c in tops:
                    g = TOP_RE.match(c).group(1)
                    if g.startswith("O1 read in"):
                        g = "O1 in 30-second stretches"
                    if trial == "x31" and g in ("U1", "U2"):
                        continue
                    k = norm(r[c])
                    if k is None:
                        continue
                    name = "shipped file" if g == "S" else f"{trial} {g}"
                    answers[key][name] = k
    # the twelve-shift readers of x12 (one sheet for all sets)
    for r in read(os.path.join(HERE, "x12_clips.tsv")):
        s = {"mtg": "mtg", "gs": "gs", "gtzan": "gtzan"}.get(r["set"])
        if s is None or (s, r["id"]) not in clips:
            continue
        for c in r:
            m = re.match(r"^(B\d|H\d)_key$", c)
            if m and norm(r[c]):
                answers[(s, r["id"])][f"x12 {m.group(1)}"] = norm(r[c])
    return clips, answers


def relation(label, ans):
    """The kind of mistake: answer against label."""
    d = (home(ans) - home(label)) % 12
    ml, ma = mode(label), mode(ans)
    if ans == label:
        return "right"
    if d == 0:
        return "parallel key"
    if ml == ma and d == 7:
        return "a fifth up"
    if ml == ma and d == 5:
        return "a fifth down"
    if ml == "minor" and ma == "major" and d == 3 or ml == "major" and ma == "minor" and d == 9:
        return "relative key"
    # one step round the wheel, other mode: the relative of the key a fifth up or down
    if ml == "minor" and ma == "major" and d in (10, 8) or ml == "major" and ma == "minor" and d in (4, 2):
        return "relative of a fifth"
    if ml != ma and d in (7, 5):
        return "parallel of a fifth"
    if d in (1, 11):
        return "a semitone"
    if ml == ma and d in (2, 10):
        return "two fifths (a whole tone)"
    return "further away"


KINDS = ["a fifth up", "a fifth down", "relative key", "relative of a fifth", "parallel of a fifth",
         "two fifths (a whole tone)", "a semitone", "further away"]


def pct(a, b):
    return f"{100.0 * a / b:.1f}" if b else "-"


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * (c - h), 100 * (c + h))


def styles():
    out = {}
    for r in read(os.path.join(HERE, "x25_clips.tsv")):
        s = {"MTG": "mtg", "GiantSteps Key": "gs", "GS": "gs", "GTZAN": "gtzan"}.get(r["set"], r["set"].lower())
        out[(s, r["id"])] = r["kind"]
    gen = {}
    for r in read(os.path.join(HERE, "x9_mtg_genres.tsv")):
        gen[("mtg", r["id"])] = r["genre"]
    return out, gen


def x26():
    out = {}
    for r in read(os.path.join(HERE, "x26_clips.tsv")):
        s = {"MTG": "mtg", "GiantSteps Key": "gs", "GTZAN": "gtzan"}.get(r["set"], r["set"].lower())
        out[(s, r["id"])] = r
    return out


def table(rows, head):
    print("| " + " | ".join(head) + " |")
    print("|" + "|".join("---" if i == 0 else "---:" for i in range(len(head))) + "|")
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")
    print()


def diagnose():
    clips, answers = load()
    readers = sorted({n for a in answers.values() for n in a})
    full = [n for n in readers if sum(1 for k in clips if n in answers[k]) == len(clips)]
    part = [n for n in readers if n not in full]
    print(f"clips {len(clips)}; readers with every clip {len(full)}; left out (missing clips): {part}\n")
    readers = full
    kind, genre = styles()
    feats = x26()

    # per-reader home-note and exact accuracy, to check the load against the trial pages
    print("### Each reader, every clip given a key (check against the trial pages)\n")
    rows = []
    for n in readers:
        ex = sum(answers[k][n] == clips[k]["label"] for k in clips)
        hn = sum(home(answers[k][n]) == home(clips[k]["label"]) for k in clips)
        rows.append((n, pct(ex, len(clips)), pct(hn, len(clips))))
    ap_ex = sum(clips[k]["apple"] == clips[k]["label"] for k in clips)
    ap_hn = sum(home(clips[k]["apple"]) == home(clips[k]["label"]) for k in clips)
    rows.append(("Apple", pct(ap_ex, len(clips)), pct(ap_hn, len(clips))))
    table(rows, ["reader", "exact key, percent", "home note, percent"])

    # how many readers have the home note, per clip
    nh = {k: sum(home(answers[k][n]) == home(clips[k]["label"]) for n in readers) for k in clips}
    nx = {k: sum(answers[k][n] == clips[k]["label"] for n in readers) for k in clips}
    R = len(readers)
    print(f"### How many of the {R} readers have the home note, per clip\n")
    bands = [(0, 0, "none"), (1, R // 4, f"1 to {R // 4}"), (R // 4 + 1, R // 2, f"{R // 4 + 1} to {R // 2}"),
             (R // 2 + 1, 3 * R // 4, f"{R // 2 + 1} to {3 * R // 4}"), (3 * R // 4 + 1, R - 1, f"{3 * R // 4 + 1} to {R - 1}"),
             (R, R, "all")]
    rows = []
    for lo, hi, name in bands:
        row = [name]
        for s, sn in SETS + [(None, "pooled")]:
            ks = [k for k in clips if (s is None or k[0] == s)]
            c = sum(lo <= nh[k] <= hi for k in ks)
            a = sum(lo <= nh[k] <= hi and home(clips[k]["apple"]) == home(clips[k]["label"]) for k in ks)
            row.append(f"{c} ({pct(c, len(ks))}); Apple {pct(a, c)}")
        rows.append(row)
    table(rows, ["readers with the home note", "MTG", "GiantSteps Key", "GTZAN", "pooled"])

    rows = []
    for lo, hi, name in bands:
        row = [name]
        for s, sn in SETS + [(None, "pooled")]:
            ks = [k for k in clips if (s is None or k[0] == s)]
            c = sum(lo <= nx[k] <= hi for k in ks)
            a = sum(lo <= nx[k] <= hi and clips[k]["apple"] == clips[k]["label"] for k in ks)
            row.append(f"{c} ({pct(c, len(ks))}); Apple {pct(a, c)}")
        rows.append(row)
    print("### The same for the exact key\n")
    table(rows, ["readers with the exact key", "MTG", "GiantSteps Key", "GTZAN", "pooled"])

    hard = [k for k in clips if nh[k] == 0]
    # the readers' commonest answer on each always-wrong clip, and how many readers give it
    cons = {}
    for k in hard:
        c = Counter(answers[k][n] for n in readers)
        cons[k] = c.most_common(1)[0]
    print(f"### Q1. The {len(hard)} clips every reader has wrong on the home note: the kind of mistake\n")
    print("The kind is that of the readers' commonest answer on the clip.\n")
    rows = []
    for kd in KINDS:
        row = [kd]
        for s, sn in SETS + [(None, "pooled")]:
            ks = [k for k in hard if (s is None or k[0] == s)]
            c = sum(relation(clips[k]["label"], cons[k][0]) == kd for k in ks)
            row.append(f"{c} ({pct(c, len(ks))})")
        rows.append(row)
    row = ["all"]
    for s, sn in SETS + [(None, "pooled")]:
        ks = [k for k in hard if (s is None or k[0] == s)]
        row.append(f"{len(ks)} of {sum(1 for k in clips if s is None or k[0] == s)}")
    rows.append(row)
    table(rows, ["kind of mistake", "MTG", "GiantSteps Key", "GTZAN", "pooled"])

    agree = [cons[k][1] / R for k in hard]
    agree.sort()
    print(f"Readers giving the commonest answer on these clips: median {100 * agree[len(agree) // 2]:.0f} percent, "
          f"all {R} on {sum(cons[k][1] == R for k in hard)} clips, at least 90 percent on "
          f"{sum(cons[k][1] >= 0.9 * R for k in hard)}.\n")

    # by label mode
    rows = []
    for m in ("major", "minor"):
        row = [f"labelled {m}"]
        for s, sn in SETS + [(None, "pooled")]:
            ks = [k for k in clips if (s is None or k[0] == s) and mode(clips[k]["label"]) == m]
            c = sum(1 for k in ks if nh[k] == 0)
            row.append(f"{c} of {len(ks)} ({pct(c, len(ks))})")
        rows.append(row)
    print("### Always wrong on the home note, by the mode of the label\n")
    table(rows, ["", "MTG", "GiantSteps Key", "GTZAN", "pooled"])

    # by style (x25 kind) and by genre
    rows = []
    for kd in ("club", "other", "unclear"):
        row = [kd]
        for s, sn in SETS + [(None, "pooled")]:
            ks = [k for k in clips if (s is None or k[0] == s) and kind.get(k) == kd]
            c = sum(1 for k in ks if nh[k] == 0)
            row.append(f"{c} of {len(ks)} ({pct(c, len(ks))})")
        rows.append(row)
    print("### Always wrong on the home note, by key trial X25's kind of music\n")
    table(rows, ["X25 kind", "MTG", "GiantSteps Key", "GTZAN", "pooled"])

    gg = defaultdict(list)
    for k in clips:
        if k[0] == "mtg":
            gg[genre.get(k, "?")].append(k)
        elif k[0] == "gtzan":
            gg["GTZAN " + k[1].split(".")[0]].append(k)
    rows = []
    for g, ks in sorted(gg.items(), key=lambda x: -len(x[1])):
        if len(ks) < 25:
            continue
        c = [k for k in ks if nh[k] == 0]
        a = sum(home(clips[k]["apple"]) == home(clips[k]["label"]) for k in c)
        kinds = Counter(relation(clips[k]["label"], cons[k][0]) for k in c)
        top = ", ".join(f"{kd} {n}" for kd, n in kinds.most_common(3))
        rows.append((g, len(ks), f"{len(c)} ({pct(len(c), len(ks))})", f"{a}", top))
    print("### By genre (MTG's Beatport genre; GTZAN's folder), genres with 25 clips or more\n")
    table(rows, ["genre", "clips", "always wrong on the home note", "of which Apple has the home note", "commonest kinds"])

    # Q2: Apple on the always-wrong clips
    print("### Q2. Apple on the always-wrong clips\n")
    rows = []
    for s, sn in SETS + [(None, "pooled")]:
        ks = [k for k in hard if (s is None or k[0] == s)]
        ah = sum(home(clips[k]["apple"]) == home(clips[k]["label"]) for k in ks)
        ax = sum(clips[k]["apple"] == clips[k]["label"] for k in ks)
        same = sum(clips[k]["apple"] == cons[k][0] for k in ks)
        samehome = sum(home(clips[k]["apple"]) == home(cons[k][0]) for k in ks)
        rows.append((sn, len(ks), f"{ah} ({pct(ah, len(ks))})", f"{ax} ({pct(ax, len(ks))})",
                     f"{same} ({pct(same, len(ks))})", f"{samehome} ({pct(samehome, len(ks))})"))
    table(rows, ["set", "always wrong", "Apple: home note right", "Apple: exact key right",
                 "Apple gives the readers' commonest key", "Apple gives its home note"])

    rows = []
    for kd in KINDS:
        ks = [k for k in hard if relation(clips[k]["label"], cons[k][0]) == kd]
        ah = sum(home(clips[k]["apple"]) == home(clips[k]["label"]) for k in ks)
        ag = sum(clips[k]["apple"] == cons[k][0] for k in ks)
        rows.append((kd, len(ks), f"{ah} ({pct(ah, len(ks))})", f"{ag} ({pct(ag, len(ks))})"))
    table(rows, ["readers' kind of mistake", "clips", "Apple has the home note", "Apple agrees with the readers"])

    # Apple's relation to the label on the always-wrong clips
    rel = Counter(relation(clips[k]["label"], clips[k]["apple"]) for k in hard)
    print("Apple's own answer on the always-wrong clips, against the label: " +
          "; ".join(f"{kd} {n}" for kd, n in rel.most_common()) + "\n")

    # what the clips Apple gets have in common: x26 measurements, label mode, kind, set
    print("### What the always-wrong clips Apple gets have in common (medians; x26 measurements)\n")
    meas = [("pitched", "pitched share", 100), ("drums_only", "drums-only moments", 100), ("notes", "notes in use", 1),
            ("above_bass", "pitched above 220 Hz", 100), ("notes_steady", "notes steady quarter to quarter", 1)]
    groups = [("always wrong, Apple has the home note", [k for k in hard if home(clips[k]["apple"]) == home(clips[k]["label"])]),
              ("always wrong, Apple has not", [k for k in hard if home(clips[k]["apple"]) != home(clips[k]["label"])]),
              ("some reader right", [k for k in clips if nh[k] > 0])]
    rows = []
    for col, name, sc in meas:
        row = [name]
        for gname, ks in groups:
            v = sorted(float(feats[k][col]) * sc for k in ks if k in feats and feats[k][col] not in ("", "nan"))
            row.append(f"{v[len(v) // 2]:.2f}" if v else "-")
        rows.append(row)
    for gname, ks in groups:
        pass
    row = ["strongest low note is the label's home note, percent"]
    for gname, ks in groups:
        v = [k for k in ks if k in feats and feats[k]["bass_note"] not in ("", "nan")]
        c = sum(int(feats[k]["bass_note"]) == home(clips[k]["label"]) for k in v)
        row.append(pct(c, len(v)))
    rows.append(row)
    row = ["strongest low note is the readers' (wrong) home note, percent"]
    for gname, ks in groups[:2]:
        v = [k for k in ks if k in feats and feats[k]["bass_note"] not in ("", "nan")]
        c = sum(int(feats[k]["bass_note"]) == home(cons[k][0]) for k in v)
        row.append(pct(c, len(v)))
    row.append("")
    rows.append(row)
    row = ["labelled minor, percent"]
    for gname, ks in groups:
        row.append(pct(sum(mode(clips[k]["label"]) == "minor" for k in ks), len(ks)))
    rows.append(row)
    row = ["club (X25), percent"]
    for gname, ks in groups:
        row.append(pct(sum(kind.get(k) == "club" for k in ks), len(ks)))
    rows.append(row)
    row = ["clips"]
    for gname, ks in groups:
        row.append(len(ks))
    rows.append(row)
    table(rows, ["measure"] + [g for g, _ in groups])

    # Apple overall: where Apple alone is right on the home note vs where readers alone
    sh = "shipped file"
    rows = []
    for s, sn in SETS + [(None, "pooled")]:
        ks = [k for k in clips if (s is None or k[0] == s)]
        a_only = sum(home(clips[k]["apple"]) == home(clips[k]["label"]) and home(answers[k][sh]) != home(clips[k]["label"]) for k in ks)
        d_only = sum(home(clips[k]["apple"]) != home(clips[k]["label"]) and home(answers[k][sh]) == home(clips[k]["label"]) for k in ks)
        a_only_h = sum(home(clips[k]["apple"]) == home(clips[k]["label"]) and nh[k] == 0 for k in ks)
        rows.append((sn, a_only, d_only, a_only - d_only, a_only_h))
    print("### Apple's lead on the home note: where it comes from\n")
    table(rows, ["set", "Apple right, shipped file wrong", "shipped file right, Apple wrong", "net",
                 "Apple right, every reader wrong"])

    # the ceiling for a union-of-readers oracle and an "any reader or Apple" oracle
    rows = []
    for s, sn in SETS + [(None, "pooled")]:
        ks = [k for k in clips if (s is None or k[0] == s)]
        n = len(ks)
        anyh = sum(nh[k] > 0 for k in ks)
        anyx = sum(nx[k] > 0 for k in ks)
        maj = sum(nx[k] > R / 2 for k in ks)
        ora = sum(nx[k] > 0 or clips[k]["apple"] == clips[k]["label"] for k in ks)
        rows.append((sn, n, pct(maj, n), pct(anyx, n), pct(ora, n), pct(anyh, n)))
    print("### How far the readers already reach (oracles, not readers)\n")
    table(rows, ["set", "clips", "exact: most readers right", "exact: some reader right",
                 "exact: some reader or Apple right", "home note: some reader right"])

    # per-clip sheet
    with open(os.path.join(HERE, "x33_clips.tsv"), "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["set", "id", "label", "apple", "x25_kind", "readers", "readers_home_right", "readers_exact_right",
                    "commonest_answer", "readers_giving_it", "kind_of_commonest", "kind_of_apple"])
        for k in sorted(clips, key=lambda k: ([s for s, _ in SETS].index(k[0]), k[1])):
            c = Counter(answers[k][n] for n in readers).most_common(1)[0]
            w.writerow([k[0], k[1], clips[k]["label"], clips[k]["apple"], kind.get(k, ""), R, nh[k], nx[k], c[0], c[1],
                        relation(clips[k]["label"], c[0]), relation(clips[k]["label"], clips[k]["apple"])])
    print(f"wrote x33_clips.tsv ({len(clips)} clips, {R} readers)")




def labels(mtg_xlsx, gsplus_xlsx):
    """What the label sheets themselves say: MTG's confidence mark (0, 1, 2) and GiantSteps+'s second annotation of
    the GiantSteps Key recordings, against the readers. The two spreadsheets are read by path (Zenodo 1101082's
    Beatport-EDM-Key-Dataset.xlsx and Zenodo 1095691's GiantSteps+.xlsx); nothing from them is written to a file."""
    sys.path.insert(0, HERE)
    import kt
    clips, answers = load()
    readers = sorted({n for a in answers.values() for n in a})
    R = len(readers)
    m = {r["id"]: r for r in kt.read_xlsx(mtg_xlsx)}
    g = {r["id"]: r for r in kt.read_xlsx(gsplus_xlsx)}
    nh = {k: sum(home(answers[k][n]) == home(clips[k]["label"]) for n in readers) for k in clips}
    nx = {k: sum(answers[k][n] == clips[k]["label"] for n in readers) for k in clips}

    def agree_wrong(k):
        c = Counter(answers[k][n] for n in readers).most_common(1)[0][0]
        return nh[k] == 0 and clips[k]["apple"] == c

    print("### MTG: the label's confidence mark\n")
    rows = []
    for c in ("2", "1", "0"):
        ks = [k for k in clips if k[0] == "mtg" and m[k[1]]["confidence"] == c]
        n = len(ks)
        rows.append((c, n, f"{sum(nh[k] == 0 for k in ks)} ({pct(sum(nh[k] == 0 for k in ks), n)})",
                     f"{sum(agree_wrong(k) for k in ks)} ({pct(sum(agree_wrong(k) for k in ks), n)})",
                     pct(sum(answers[k]['shipped file'] == clips[k]['label'] for k in ks), n),
                     pct(sum(clips[k]['apple'] == clips[k]['label'] for k in ks), n),
                     pct(sum(nx[k] > 0 for k in ks), n)))
    table(rows, ["confidence", "clips", "every reader wrong on the home note", "... and Apple gives the readers' key",
                 "shipped file: exact", "Apple: exact", "some reader exact"])

    def gkeys(i):
        p = g.get(i)
        if not p:
            return None
        gk = (p.get("global-key") or "").strip()
        ks = [kt.key_of(x.strip(), modal=True) for x in gk.split("|")]
        return [kt.key_name(x) for x in ks if x is not None], gk

    def gcat(k):
        r = gkeys(k[1])
        if r is None:
            return "not in GiantSteps+"
        ks, gk = r
        lab = clips[k]["label"]
        if not ks:
            return "no key given (atonal or 'other')"
        if len(ks) > 1 or "|" in gk:
            return "several keys, the first is GiantSteps Key's" if ks[0] == lab else (
                "several keys, GiantSteps Key's among them" if lab in ks else "several keys, GiantSteps Key's not among them")
        if ks[0] == lab:
            return "one key, the same"
        if home(ks[0]) == home(lab):
            return "one key, the same home note, other mode"
        c = Counter(answers[k][n] for n in readers).most_common(1)[0][0]
        return "one key, another: the readers' commonest" if ks[0] == c else "one key, another"

    cats = ["one key, the same", "several keys, the first is GiantSteps Key's", "several keys, GiantSteps Key's among them",
            "one key, the same home note, other mode", "one key, another: the readers' commonest", "one key, another",
            "several keys, GiantSteps Key's not among them", "no key given (atonal or 'other')", "not in GiantSteps+"]
    gs = [k for k in clips if k[0] == "gs"]
    groups = [("all", gs), ("every reader wrong on the home note", [k for k in gs if nh[k] == 0]),
              ("... and Apple gives the readers' key", [k for k in gs if agree_wrong(k)]),
              ("every reader right on the home note", [k for k in gs if nh[k] == R])]
    print("### GiantSteps Key against GiantSteps+, the second annotation of the same recordings\n")
    print("Modal names are read by their third ('F minor aeolian' is F minor).\n")
    rows = []
    for c in cats:
        rows.append([c] + [sum(gcat(k) == c for k in ks) for _, ks in groups])
    rows.append(["clips"] + [len(ks) for _, ks in groups])
    table(rows, ["GiantSteps+ says"] + [n for n, _ in groups])

    def first(k):
        r = gkeys(k[1])
        return r[0][0] if r and r[0] else None
    have = [k for k in gs if gkeys(k[1]) is not None]
    f1 = sum(first(k) == clips[k]["label"] for k in have)
    fh = sum(first(k) is not None and home(first(k)) == home(clips[k]["label"]) for k in have)
    print(f"GiantSteps+'s first key, read as a reader of GiantSteps Key's labels: exact {f1} of {len(have)} "
          f"({pct(f1, len(have))} percent), home note {fh} ({pct(fh, len(have))}).\n")
    keyed = [k for k in gs if first(k) is not None]
    rows = []
    for name, f in (("Apple", lambda k: clips[k]["apple"]), ("shipped file", lambda k: answers[k]["shipped file"]),
                    ("x8 candidate (best exact of the trials)", lambda k: answers[k]["x8 candidate"])):
        rows.append((name, pct(sum(f(k) == clips[k]["label"] for k in keyed), len(keyed)),
                     pct(sum(f(k) == first(k) for k in keyed), len(keyed))))
    print(f"On the {len(keyed)} GiantSteps clips where GiantSteps+ gives a key:\n")
    table(rows, ["reader", "exact against GiantSteps Key", "exact against GiantSteps+'s first key"])

    # clean labels: MTG confidence 2, GiantSteps+ the same single key, GTZAN all
    def clean(k):
        if k[0] == "mtg":
            return m[k[1]]["confidence"] == "2"
        if k[0] == "gs":
            return gcat(k) == "one key, the same"
        return True
    rows = []
    for s, sn in SETS + [(None, "pooled")]:
        ks = [k for k in clips if (s is None or k[0] == s)]
        cs = [k for k in ks if clean(k)]
        rows.append((sn, len(ks), len(cs),
                     pct(sum(answers[k]["shipped file"] == clips[k]["label"] for k in ks), len(ks)),
                     pct(sum(answers[k]["shipped file"] == clips[k]["label"] for k in cs), len(cs)),
                     pct(sum(clips[k]["apple"] == clips[k]["label"] for k in ks), len(ks)),
                     pct(sum(clips[k]["apple"] == clips[k]["label"] for k in cs), len(cs)),
                     pct(sum(nx[k] > 0 for k in cs), len(cs))))
    print("### The readers on the better-supported labels\n")
    print("Better supported: MTG confidence 2; GiantSteps Key where GiantSteps+ gives the same single key; GTZAN all "
          "(it publishes no mark).\n")
    table(rows, ["set", "clips", "better supported", "shipped file: all", "shipped file: better supported",
                 "Apple: all", "Apple: better supported", "some reader exact: better supported"])


def curve():
    """kt_curve.py's learning curve (curve_results.tsv), fitted with acc(N) = a - b * N**-c and read at 2, 5 and 10
    times the 1,129 human labels. A least-squares grid over c; a and b solved exactly for each c."""
    rows = read(os.path.join(HERE, "curve_results.tsv"))
    base = 1129
    print("| reader (kt_curve.py) | measure | at 1,020 (measured) | fitted top (a) | at 1,129 | x2 (2,258) | x5 (5,645) | x10 (11,290) |")
    print("|---|---|---:|---:|---:|---:|---:|---:|")
    for src, name in (("AB", "49 numbers"), ("all", "169 numbers")):
        for col, mname in (("mtg_exact_mean", "MTG exact"), ("mtg_home", "MTG home note"), ("gs_exact", "GiantSteps Key exact")):
            pts = [(int(r["training_clips"]), float(r[col])) for r in rows if r["sources"] == src and r["modes_weighed_equally"] == "False"]
            pts = [p for p in pts if p[0] >= 50]
            best = None
            for ci in range(5, 300):
                c = ci / 100.0
                xs = [n ** -c for n, _ in pts]
                ys = [y for _, y in pts]
                mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
                sxx = sum((x - mx) ** 2 for x in xs)
                slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
                a = my - slope * mx
                err = sum((a + slope * x - y) ** 2 for x, y in zip(xs, ys))
                if best is None or err < best[0]:
                    best = (err, a, -slope, c)
            _, a, b, c = best
            f = lambda n: a - b * n ** -c
            at1020 = [y for n, y in pts if n == 1020][0]
            print(f"| {name} | {mname} | {at1020:.1f} | {a:.1f} | {f(base):.1f} | {f(2 * base):.1f} | {f(5 * base):.1f} | {f(10 * base):.1f} |")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "diagnose"
    if cmd == "diagnose":
        diagnose()
    elif cmd == "curve":
        curve()
    elif cmd == "labels":
        labels(sys.argv[2], sys.argv[3])
    else:
        sys.exit(f"unknown command {cmd}")
