#!/usr/bin/env python3
"""Research X9: more songs to test the learned key reader on, Deckie's side (evaluation only).

  python kt_x9.py need
        how many clips a paired comparison with Apple needs (80 percent power for a 3-point lead) -> printed
  python kt_x9.py run <source> <data folder> <path of deckie-keyparity> <path of deckie-key-2b4fe8fa.f16> [--jobs 4]
        the Swift reader that ships (LearnedKey, the published file) on every recording of a source with a plain
        major or minor label, each read once -> one sheet per label set (x9_<sheet>.tsv)
  python kt_x9.py tables
        Deckie's figures on every sheet, beside letter X5's MTG sheet -> x9_more_songs.md between its "deckie" marks
  python kt_x9.py manifest <source> <data folder> <out.json>
        the list of recordings tools/mubench reads on the Mac ([{"id": ..., "path": ...}, ...])
  python kt_x9.py apple <source> <mubench outdir>
        Apple's key per recording from the <id>.mu.json files mubench writes -> x9_<source>_apple.tsv (id, apple)
  python kt_x9.py mtg_genres <path of Beatport-EDM-Key-Dataset.xlsx>
        Beatport's genre for each of letter X5's MTG clips -> x9_mtg_genres.tsv (id, genre)
  python kt_x9.py compare
        letter X5's paired measure on every sheet that has Apple's keys, and on all of them with MTG together
        -> x9_more_songs.md between its "apple" marks

Sources and the sheets they make (the data folder's layout is the one x9_fetch.sh writes):
  giantsteps   <data>/giantsteps/audio/<id>.LOFI.mp3, 604 Beatport previews (GiantSteps Key, MD5 per file)
               -> x9_gs_key.tsv  the original labels, <data>/giantsteps/repo/annotations/key/<id>.LOFI.key (604)
               <data>/giantsteps/audio_plus/140603.mp3, the one GiantSteps+ clip not among the 604
               -> x9_gsplus.tsv  GiantSteps+'s revised labels, <data>/giantsteps/GiantSteps+.xlsx, column global-key;
                                 the plain ones, and those with a mode name read by their third (as letter X4 did)
  gtzan        <data>/gtzan/dataset-gtzan/genres/<genre>/<genre>.<nnnnn>.wav, 1,000 thirty-second clips (GTZAN, the copy
               the key labels' repository points to)
               -> x9_gtzan.tsv   the key labels of the gtzan_key repository, <data>/gtzan/gtzan_key/.../*.lerch.txt

EVALUATION ONLY. Nothing is fitted or tuned here, no threshold moves, and no audio or trained number is written. A
sheet holds recording ids, labels and the reader's answer and probabilities.

FIXED BEFORE ANY SCORE WAS LOOKED AT (Dec 4, 2026):
  Right. Home note and mode both match the label (letter X4, X5). A label with a mode name ("F minor dorian") is
    used only on the GiantSteps+ "by its third" rows, and never in the main figures.
  Reading. Each recording whole, decoded to mono 44.1 kHz as kt_x5.py does, piped to deckie-keyparity --learned.
    LearnedKey itself reads a recording longer than two minutes in stretches of 600 frames (two minutes) and
    averages them by length, as the engine does (Analyser passes it the whole song); nothing is cut here.
  The check before the figures. GiantSteps Key (604) and GiantSteps+ by its third (468) must reproduce letter X4's
    shipped figures within 0.2: shown 80.0 and 83.8, shown right 73.1 and 89.3, every recording given a key 63.6
    and 79.9 (major 41.9 and 69.0, minor 67.5 and 81.5).
  The paired measure with Apple. kt_x5.compare on the recordings where Deckie shows a key, unchanged.
  MTG by genre (secondary, added Dec 4, 2026 before any GiantSteps or GTZAN score was looked at; the MTG sheet's
    overall figures were already known from letter X5): letter X5's paired measure on each Beatport genre with at least
    60 clips, the genres beyond house and techno named first.
  The number needed. Normal approximation for a paired (McNemar) comparison, two-sided 5 percent, 80 percent power,
    a 3-point lead, discordant share 202/928 (letter X5); checked by simulation with the exact sign test."""
import os, re, sys, csv, json, glob, struct, hashlib, subprocess
from collections import Counter
from statistics import NormalDist
import numpy as np
import kt

THRESHOLD = 0.5                      # LearnedKey.keyThreshold, as shipped; read here, never changed
MODEL_SHA256 = "2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d"
X4 = {"gs_key": (80.0, 73.1, 63.6, 41.9, 67.5), "gsplus_third": (83.8, 89.3, 79.9, 69.0, 81.5)}
TOLERANCE = 0.2
RESULTS = os.path.join(kt.HERE, "x9_more_songs.md")
X5_SHEET = os.path.join(kt.HERE, "x5_same_songs.tsv")
KEYS = [kt.key_name(k) for k in range(24)]
COLUMNS = ["id", "label", "answer", "shown", "top_key", "probability", "home_probability", "seconds"] + KEYS
MARKS = {"deckie": ("<!-- deckie: written by kt_x9.py tables; begin -->", "<!-- deckie: end -->"),
         "apple": ("<!-- apple: written by kt_x9.py compare; begin -->", "<!-- apple: end -->")}

# ------------------------------------------------------------------------------------------------ the number needed
DISCORDANT = 202 / 928               # letter X5: clips only one reader has right, of the clips Deckie shows a key on
SHOWN = 928 / 1270                   # letter X5: the share of clips Deckie shows a key on
LEAD, ALPHA, POWER = 0.03, 0.05, 0.80

def needed(psi=DISCORDANT, d=LEAD, alpha=ALPHA, power=POWER):
    z = NormalDist().inv_cdf
    return (z(1 - alpha / 2) * psi ** 0.5 + z(power) * (psi - d * d) ** 0.5) ** 2 / d ** 2

def simulated_power(n, psi=DISCORDANT, d=LEAD, draws=4000, seed=20261204):
    """The share of draws in which the exact two-sided sign test on n shown clips finds p < 0.05, when one reader
    is right on d more of them than the other and psi of them are discordant."""
    rng = np.random.default_rng(seed); hits = 0
    for _ in range(draws):
        disc = rng.binomial(n, psi); a = rng.binomial(disc, (psi + d) / 2 / psi)
        hits += kt.sign_p(a, disc - a) < ALPHA
    return hits / draws

def main_need():
    n = needed(); m = int(np.ceil(n))
    print(f"discordant share {DISCORDANT:.4f} (202 of 928), lead {LEAD * 100:.0f} points, two-sided {ALPHA}, power {POWER}")
    print(f"clips with a shown key needed: {n:.1f} -> {m:,}; at {SHOWN * 100:.1f} percent shown, clips in all: {m / SHOWN:,.0f}")
    for psi in (0.20, 0.22, 0.25):
        print(f"  with a discordant share of {psi:.2f}: {needed(psi):,.0f} shown, {needed(psi) / SHOWN:,.0f} in all")
    for k in (m, 928, 1500):
        print(f"  simulated power, exact sign test, {k:,} shown clips: {simulated_power(k):.3f}")

# ------------------------------------------------------------------------------------------------ sources
def _gs_labels(data):
    d = os.path.join(data, "giantsteps", "repo", "annotations", "key"); out = {}
    for f in sorted(os.listdir(d), key=lambda s: int(s.split(".")[0])): out[f.split(".")[0]] = open(os.path.join(d, f)).read().strip()
    return out

def _gsplus_labels(data):
    return {r["id"]: r.get("global-key", "") for r in kt.read_xlsx(os.path.join(data, "giantsteps", "GiantSteps+.xlsx"))}

def gs_recordings(data):
    """The 604 GiantSteps Key previews, and the one GiantSteps+ clip not among them (140603, from GiantSteps+'s own
    audio.zip; x9_fetch.sh)."""
    out = {cid: os.path.join(data, "giantsteps", "audio", f"{cid}.LOFI.mp3") for cid in _gs_labels(data)}
    out["140603"] = os.path.join(data, "giantsteps", "audio_plus", "140603.mp3")
    return out

GTZAN_LABELS = "gtzan/gtzan_key/gtzan_key/genres"
def gtzan_labels(data):
    """'hiphop.00012' -> 'A minor' from the gtzan_key repository's per-clip files, read with GTZAN_KEY below."""
    out = {}
    for f in sorted(glob.glob(os.path.join(data, GTZAN_LABELS, "*", "*.lerch.txt"))):
        cid = os.path.basename(f)[: -len(".lerch.txt")]; out[cid] = GTZAN_KEY.get(open(f).read().strip(), "")
    return out

# gtzan_key writes a key as an integer: 0 to 11 A major to G# major, 12 to 23 A minor to G# minor, -1 no label
# (its README). Translated to this folder's names once, here.
_A = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]
GTZAN_KEY = {str(i): f"{_A[i % 12]} {'minor' if i >= 12 else 'major'}" for i in range(24)}

def gtzan_recordings(data):
    return {cid: os.path.join(data, "gtzan", "dataset-gtzan", "genres", cid.split(".")[0], cid + ".wav") for cid in gtzan_labels(data)}

SOURCES = {
    "giantsteps": (gs_recordings, {"gs_key": lambda d: _gs_labels(d), "gsplus": lambda d: _gsplus_labels(d)}),
    "gtzan": (gtzan_recordings, {"gtzan": lambda d: gtzan_labels(d)}),
}
SHEET_NAMES = {"gs_key": "GiantSteps Key", "gsplus": "GiantSteps+", "gtzan": "GTZAN"}
def sheet_path(name): return os.path.join(kt.HERE, f"x9_{name}.tsv")
def apple_path(source): return os.path.join(kt.HERE, f"x9_{source}_apple.tsv")

def usable(label, modal=False): return kt.key_of(label, modal=modal) is not None

# ------------------------------------------------------------------------------------------------ the run
_tool = None
def _start(tool, model):
    global _tool
    _tool = subprocess.Popen([tool, "--learned", model], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

def _read(item):
    """One recording, whole: decoded to mono 44.1 kHz (kt_x5._read's decode), piped to the Swift reader."""
    cid, path = item
    import soundfile as sf
    y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
    if sr != 44100:
        import soxr
        y = soxr.resample(y, sr, 44100, quality="HQ").astype(np.float32)
    _tool.stdin.write(struct.pack("<q", len(y))); _tool.stdin.write(y.astype("<f4").tobytes()); _tool.stdin.flush()
    got = _tool.stdout.readline().decode().rstrip("\n").split("\t")
    return cid, got, sr, len(y)

def answer_row(cid, label, f, secs):
    if len(f) != 26 or f[0] not in ("key", "home", "none"): sys.exit(f"recording {cid}: the reader's line is not an answer: {f[:3]}")
    p = np.array([float(x) for x in f[2:]]); best = int(f[1]); ph = p[:12] + p[12:]; home = int(ph.argmax())
    mine = "key" if p[best] >= THRESHOLD else "home" if ph.max() >= 0.5 else "none"
    odd = mine != f[0] or best != int(p.argmax())
    shown = kt.key_name(best) if f[0] == "key" else kt.NOTE[home] if f[0] == "home" else ""
    row = [cid, label, f[0], shown, kt.key_name(best), f"{p[best]:.6f}", f"{ph[best % 12] if f[0] == 'key' else ph[home]:.6f}", f"{secs:.1f}"] + [f"{x:.6f}" for x in p]
    return row, odd

def main_run(source, data, tool, model, jobs):
    digest = hashlib.sha256(open(model, "rb").read()).hexdigest()
    if digest != MODEL_SHA256: sys.exit(f"the model's file is not the published one: SHA-256 {digest}")
    recordings_of, sheets = SOURCES[source]; recs = recordings_of(data)
    labels = {name: fn(data) for name, fn in sheets.items()}
    # every recording with a plain label on some sheet (or, on GiantSteps+, a mode name read by its third)
    wanted = sorted({cid for name, L in labels.items() for cid, lab in L.items() if usable(lab, modal=(name == "gsplus")) and cid in recs},
                    key=lambda c: (c.split(".")[0], int(re.sub(r"\D", "", c) or 0)))
    missing = [c for c in wanted if not os.path.exists(recs[c])]
    if missing: sys.exit(f"{len(missing)} recordings have no audio: {missing[:5]}")
    from multiprocessing import Pool
    got = {}; rates = Counter(); secs = {}
    with Pool(jobs, initializer=_start, initargs=(tool, model)) as pool:
        for n, (cid, fields, sr, length) in enumerate(pool.imap_unordered(_read, [(c, recs[c]) for c in wanted], chunksize=4), 1):
            got[cid] = fields; rates[sr] += 1; secs[cid] = length / 44100
            if n % 100 == 0: print(n, flush=True)
    for name, L in labels.items():
        rows, odd = [], []
        for cid in wanted:
            if cid not in L or not usable(L[cid], modal=(name == "gsplus")): continue
            r, o = answer_row(cid, L[cid], got[cid], secs[cid]); rows.append(r)
            if o: odd.append(cid)
        with open(sheet_path(name), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(COLUMNS); w.writerows(rows)
        print(f"{name}: {len(rows)} rows (labels {len(L)}); answers {dict(Counter(r[2] for r in rows))}; "
              f"rows whose printed probabilities sit on the other side of a threshold from the reader's answer: {odd}")
    s = list(secs.values())
    print(f"recordings read {len(got)}; sample rates {dict(rates)}; length median {np.median(s):.1f} s, shortest {min(s):.1f} s, longest {max(s):.1f} s")
    print(f"model SHA-256 {digest}")

# ------------------------------------------------------------------------------------------------ the figures
def load_sheet(path, modal=False):
    rows = list(csv.DictReader(open(path), delimiter="\t"))

    y = np.array([kt.key_of(r["label"], modal=modal) if kt.key_of(r["label"], modal=modal) is not None else -1 for r in rows])
    D = {"ids": [r["id"] for r in rows], "y": y, "top": np.array([kt.key_of(r["top_key"]) for r in rows]),
         "p": np.array([float(r["probability"]) for r in rows]), "answer": np.array([r["answer"] for r in rows]),
         "home": np.array([kt.PC.get(r["shown"], -1) if r["answer"] == "home" else -1 for r in rows]),
         "genre": np.array([r["id"].split(".")[0] if "." in r["id"] else "" for r in rows]),
         "plain": np.array([kt.key_of(r["label"]) is not None for r in rows])}
    if not ((D["answer"] == "key") == (D["p"] >= THRESHOLD)).all(): sys.exit(f"{path}: an answer and its probability disagree about the threshold")
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")

def figures(D, keep=None):
    keep = np.ones(len(D["y"]), bool) if keep is None else keep
    y, top, ans, home = D["y"][keep], D["top"][keep], D["answer"][keep], D["home"][keep]
    shown, ho = ans == "key", ans == "home"; ok = top == y; ma = y < 12; n = len(y)
    lo, hi = kt.wilson(int(ok[shown].sum()), int(shown.sum()))
    return {"n": n, "major": pct(ma.sum(), n), "shown": pct(shown.sum(), n), "right": pct(ok[shown].sum(), shown.sum()), "lo": lo, "hi": hi,
            "home_right": pct((top[shown] % 12 == y[shown] % 12).sum(), shown.sum()),
            "home_only": pct(ho.sum(), n), "home_only_right": pct((home[ho] == y[ho] % 12).sum(), ho.sum()), "none": pct((ans == "none").sum(), n),
            "right_major": pct(ok[shown & ma].sum(), (shown & ma).sum()), "right_minor": pct(ok[shown & ~ma].sum(), (shown & ~ma).sum()),
            "shown_major": pct((shown & ma).sum(), ma.sum()), "shown_minor": pct((shown & ~ma).sum(), (~ma).sum()),
            "every": pct(ok.sum(), n), "every_major": pct(ok[ma].sum(), ma.sum()), "every_minor": pct(ok[~ma].sum(), (~ma).sum()), "n_shown": int(shown.sum())}

def f1(x): return "" if x != x else f"{x:.1f}"

FIG_HEAD = ("| Set | Recordings | Major-labelled, percent | A key shown, percent | Shown keys right, percent (95 percent interval) | Shown keys' home note right | "
            "Home note only, percent | Those home notes right | Not sure, percent | Shown keys right, major-labelled | Shown keys right, minor-labelled | "
            "A key shown, major / minor-labelled | Every recording given a key: right |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
def fig_row(name, F):
    return (f"| {name} | {F['n']:,} | {f1(F['major'])} | {f1(F['shown'])} | {f1(F['right'])} ({f1(F['lo'])} to {f1(F['hi'])}) | {f1(F['home_right'])} | {f1(F['home_only'])} | "
            f"{f1(F['home_only_right'])} | {f1(F['none'])} | {f1(F['right_major'])} | {f1(F['right_minor'])} | {f1(F['shown_major'])} / {f1(F['shown_minor'])} | {f1(F['every'])} |")

def check_x4():
    lines = ["| Sheet | Figure | Letter X4 | This run | Difference |", "|---|---|---:|---:|---:|"]; ok = True
    for name, path, modal in (("gs_key", sheet_path("gs_key"), False), ("gsplus_third", sheet_path("gsplus"), True)):
        if not os.path.exists(path): return False, [f"{os.path.basename(path)} is missing: the check cannot be made."]
        F = figures(load_sheet(path, modal=modal)); got = (F["shown"], F["right"], F["every"], F["every_major"], F["every_minor"])
        what = ("a key shown, percent", "shown keys right", "every recording given a key: right", "the same, major-labelled", "the same, minor-labelled")
        label = "GiantSteps Key, 604" if name == "gs_key" else "GiantSteps+ by its third, 468"
        for w, want, g in zip(what, X4[name], got):
            lines.append(f"| {label} | {w} | {want:.1f} | {g:.1f} | {g - want:+.2f} |"); ok = ok and abs(g - want) <= TOLERANCE
    lines += ["", f"Every figure is within {TOLERANCE} of letter X4's." if ok else f"A FIGURE DIFFERS FROM LETTER X4 BY MORE THAN {TOLERANCE}: THE FIGURES ARE NOT TO BE READ."]
    return ok, lines

def write_between(which, lines):
    begin, end = MARKS[which]; text = open(RESULTS).read()
    if begin not in text or end not in text: sys.exit(f"{os.path.basename(RESULTS)} has lost its {which} marks")
    a, b = text.index(begin), text.index(end) + len(end)
    open(RESULTS, "w").write(text[:a] + "\n".join([begin, ""] + lines + ["", end]) + text[b:])

def main_tables():
    ok, check = check_x4(); out = ["### The check before the figures", ""] + check + ["", "### Deckie's figures, every set", "", FIG_HEAD]
    mtg = load_sheet(X5_SHEET); out.append(fig_row("GiantSteps-MTG-key (letter X5's sheet; Apple has read it)", figures(mtg)))
    rows = [("gs_key", False, None, "GiantSteps Key, original labels"), ("gsplus", False, "plain", "GiantSteps+, plain labels"),
            ("gsplus", True, None, "GiantSteps+, with mode names read by their third (letter X4's 468)"), ("gtzan", False, None, "GTZAN, every genre with a label")]
    gt = None
    for name, modal, only, title in rows:
        if not os.path.exists(sheet_path(name)): continue
        D = load_sheet(sheet_path(name), modal=modal); keep = D["plain"] if only == "plain" else None
        out.append(fig_row(title, figures(D, keep)))
        if name == "gtzan": gt = D
    if gt is not None:
        out += ["", "### GTZAN by genre", "", FIG_HEAD.replace("| Set |", "| Genre |")]
        for g in sorted(set(gt["genre"])): out.append(fig_row(g, figures(gt, gt["genre"] == g)))
        dj = np.isin(gt["genre"], DJ_GENRES)
        out.append(fig_row("the five a DJ is likeliest to play together (" + ", ".join(DJ_GENRES) + ")", figures(gt, dj)))
    write_between("deckie", out); print("\n".join(out))
    if not ok: sys.exit(1)

DJ_GENRES = ("disco", "hiphop", "pop", "reggae", "rock")

# ------------------------------------------------------------------------------------------------ the Mac step
def main_manifest(source, data, out):
    recordings_of, sheets = SOURCES[source]; recs = recordings_of(data); wanted = set()
    for name, fn in sheets.items():
        wanted |= {cid for cid, lab in fn(data).items() if usable(lab, modal=(name == "gsplus")) and cid in recs}
    items = [{"id": c, "path": os.path.abspath(recs[c])} for c in sorted(wanted)]
    missing = [i["id"] for i in items if not os.path.exists(i["path"])]
    if missing: sys.exit(f"{len(missing)} recordings have no audio: {missing[:5]}")
    json.dump(items, open(out, "w"), indent=0); print(f"{len(items)} recordings -> {out}")

APPLE_NOTE = {"c": 0, "cSharp": 1, "dFlat": 1, "d": 2, "dSharp": 3, "eFlat": 3, "e": 4, "f": 5, "fSharp": 6, "gFlat": 6, "g": 7,
              "gSharp": 8, "aFlat": 8, "a": 9, "aSharp": 10, "bFlat": 10, "b": 11}
def _secs(t): return float(t["value"]) / float(t.get("timescale") or 1) if isinstance(t, dict) else float(t)

def main_apple(source, outdir):
    """Apple's key for a recording is the longest key range it reports (docs/research/r-key-parity.md, as
    mixer/key_outside_apple.py reads it); a recording with none is written with an empty key."""
    rows = []
    for f in sorted(glob.glob(os.path.join(outdir, "*.mu.json"))):
        cid = os.path.basename(f)[: -len(".mu.json")]; rngs = ((json.load(open(f)).get("key") or {}).get("ranges")) or []
        key = ""
        if rngs:
            v = max(rngs, key=lambda x: _secs(x["range"]["duration"]))["value"]
            if v.get("tonic") in APPLE_NOTE and v.get("mode") in ("major", "minor"): key = kt.key_name(APPLE_NOTE[v["tonic"]] + (12 if v["mode"] == "minor" else 0))
        rows.append((cid, key))
    with open(apple_path(source), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["id", "apple"]); w.writerows(rows)
    print(f"{len(rows)} recordings, {sum(1 for r in rows if r[1])} with a key -> {os.path.basename(apple_path(source))}")

def main_mtg_genres(xlsx):
    g = {r["id"]: r.get("genres", "") for r in kt.read_xlsx(xlsx)}; ids = [r["id"] for r in csv.DictReader(open(X5_SHEET), delimiter="\t")]
    with open(GENRES, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["id", "genre"]); w.writerows([(i, g.get(i, "")) for i in ids])
    print(f"{len(ids)} clips -> {os.path.basename(GENRES)}; {Counter(g.get(i, '') for i in ids).most_common()}")

GENRES = os.path.join(kt.HERE, "x9_mtg_genres.tsv")
BEYOND = ("Hip-Hop / R&B", "Drum & Bass", "Dubstep", "Breaks", "Electronica / Downtempo")

def mtg_by_genre(X5):
    if not os.path.exists(GENRES): return []
    g = {r["id"]: r["genre"] for r in csv.DictReader(open(GENRES), delimiter="\t")}
    mtg = [r for r in csv.DictReader(open(X5_SHEET), delimiter="\t") if r["answer"] == "key"]
    every = list(csv.DictReader(open(X5_SHEET), delimiter="\t")); n_all = Counter(g[r["id"]] for r in every)
    big = [x for x, k in n_all.most_common() if k >= 60]; order = [x for x in BEYOND if x in big] + sorted(x for x in big if x not in BEYOND)
    out = ["", "### MTG by Beatport genre (secondary)", "", X5.HEAD.format(what="Genre (clips in all, shown percent)")]
    def part(rows, name, total):
        d = [r["top_key"] == r["label"] for r in rows]; a = [r["apple"] == r["label"] for r in rows]
        out.append(X5.row(f"{name} ({total}, {pct(len(rows), total):.0f})", X5.compare(d, a)))
    for x in order: part([r for r in mtg if g[r["id"]] == x], x, n_all[x])
    rest = [r for r in mtg if g[r["id"]] not in BEYOND]; part([r for r in mtg if g[r["id"]] in BEYOND], "the five above together", sum(n_all[x] for x in BEYOND))
    part(rest, "every other genre (house, techno, trance and the rest)", sum(v for k, v in n_all.items() if k not in BEYOND))
    return out

def main_compare():
    import kt_x5 as X5
    out = [X5.HEAD.format(what="Recordings where Deckie shows a key")]; pool_d, pool_a = [], []
    mtg = list(csv.DictReader(open(X5_SHEET), delimiter="\t"))
    m_ok = [(r["top_key"] == r["label"], r["apple"] == r["label"]) for r in mtg if r["answer"] == "key"]
    c = X5.compare([a for a, _ in m_ok], [b for _, b in m_ok]); out.append(X5.row("GiantSteps-MTG-key (letter X5)", c))
    pool_d += [a for a, _ in m_ok]; pool_a += [b for _, b in m_ok]
    for source, (_, sheets) in SOURCES.items():
        if not os.path.exists(apple_path(source)): continue
        apple = {r["id"]: r["apple"] for r in csv.DictReader(open(apple_path(source)), delimiter="\t")}
        for name in sheets:
            if not os.path.exists(sheet_path(name)): continue
            rows = [r for r in csv.DictReader(open(sheet_path(name)), delimiter="\t") if kt.key_of(r["label"]) is not None and apple.get(r["id"])]
            sh = [r for r in rows if r["answer"] == "key"]
            d_ok = [kt.key_of(r["top_key"]) == kt.key_of(r["label"]) for r in sh]; a_ok = [kt.key_of(apple[r["id"]]) == kt.key_of(r["label"]) for r in sh]
            if not sh: continue
            out.append(X5.row(f"{SHEET_NAMES[name]} ({len(rows):,} with a plain label and an Apple key)", X5.compare(d_ok, a_ok)))
            if name != "gsplus": pool_d += d_ok; pool_a += a_ok           # GiantSteps+ is the same recordings as GiantSteps Key
    if len(pool_d) > len(m_ok):
        out.append(X5.row("All of them together (GiantSteps Key's labels for the GiantSteps recordings)", X5.compare(pool_d, pool_a)))
    tail = mtg_by_genre(X5)
    out += ["", f"Shown recordings in the pooled row: {len(pool_d):,}; the number needed for 80 percent power on a 3-point lead is {int(np.ceil(needed())):,}."] + tail
    write_between("apple", out); print("\n".join(out))

if __name__ == "__main__":
    a = sys.argv
    if len(a) == 2 and a[1] == "need": main_need()
    elif len(a) >= 6 and a[1] == "run": main_run(a[2], a[3], a[4], a[5], int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif len(a) == 2 and a[1] == "tables": main_tables()
    elif len(a) == 5 and a[1] == "manifest": main_manifest(a[2], a[3], a[4])
    elif len(a) == 4 and a[1] == "apple": main_apple(a[2], a[3])
    elif len(a) == 2 and a[1] == "compare": main_compare()
    elif len(a) == 3 and a[1] == "mtg_genres": main_mtg_genres(a[2])
    else: sys.exit(__doc__)
