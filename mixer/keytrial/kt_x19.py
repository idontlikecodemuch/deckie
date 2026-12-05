#!/usr/bin/env python3
"""Key trial X19: how the key reader's job divides into parts. Evaluation only; nothing here trains anything.

WRITTEN ON DEC 5, 2026, BEFORE ANY OF THESE EXPERIMENTS WAS RUN. What was known when this was written: letters X5 to
X18, and one table from the owner's other session that splits every answer of the shipped reader and of Apple's into
the home note and the mode on the 2,709 clips Apple has read. Nothing below is chosen by looking at a test clip, and
nothing found here is used to tune a reader: these are measurements of readers that already exist.

WORDS. A key is a home note (C, C sharp ... B) and a mode (major or minor): 24 keys. The scale of a key is its seven
  notes; a major key and the minor key three semitones below it share one scale (C major and A minor), and are called
  relatives; DJ software numbers the twelve scales 1 to 12 (the Camelot number) and marks the relative minor A and
  the major B. Two keys with the same home note and different modes (C major, C minor) are called parallel. A
  neighbouring scale differs by one note (C major and G major; one step on the Camelot wheel).

THE THREE WAYS ONE ANSWER SPLITS INTO TWO PARTS. The same 24 probabilities can be read in three orders, and for each
  the share of keys right is the first part's share times the second's:
    A  the home note, then major or minor on that note            (a wrong second step is a parallel mistake)
    B  the scale, then which of its two relatives is the home     (a wrong second step is a relative mistake)
    C  major or minor, then the home note among that mode's 12    (the "one model for major, one for minor" design)

THE CLIPS. Every clip of MTG (1,270), GiantSteps Key (603: its original labels; the one clip Apple gave no key is
  left out) and GTZAN (836) that has a plain key label and an Apple key: 2,709. Every clip is given a key: a reader's
  likeliest key, shown or not. The shipped reader's and Apple's keys are the committed sheets' (x5_same_songs.tsv,
  x9_gs_key.tsv, x9_gtzan.tsv, x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv). Six trainings of the one model shape
  exist from letter X11 (the shipped file; its recipe trained twice more; three students) and are read from that
  letter's cache with its own code. Intervals: paired bootstrap, 10,000 draws, seed 20261205, 95 percent.

EXPERIMENT 1. WHICH PART LOSES TO APPLE, AND BY WHAT KIND OF MISTAKE?           python kt_x19.py e1   (sheets only)
  Question. Apple is ahead on the home note over every clip (3.5 points; 6.3 on GiantSteps Key). Is that a home-note
    matter, or the major-or-minor matter seen from another side? A reader that answers C major for an A minor song has
    the scale right and the mode wrong, and that counts as a wrong home note.
  Measure. (a) For both readers, each set and all: the two parts of orders A, B and C. (b) Every wrong answer by
    kind: parallel; relative; a neighbouring scale; further away. (c) Apple's lead on the home note, in points, split
    by the kind of mistake: clips where Apple has the home note and Deckie has not, less the clips the other way
    round, counted under the kind of the wrong reader's mistake (relative, neighbouring scale, further away).
  What a result would mean.
    Half or more of Apple's home-note lead is relative mistakes: the home-note gap is mostly the major-or-minor
      question again (Deckie has the scale and picks the wrong relative). The part to work on is the mode and what the
      reader assumes about it; a separate home-note model is not where the points are.
    Half or more is neighbouring scales: Deckie hears nearly the right notes and settles on the wrong home, a fifth
      away. That is a matter of which note the music rests on (bass, phrase ends), so of the input and of time.
    Half or more is further away: Deckie mishears the notes themselves (tuning, noise, little pitched sound).
    No kind reaches half: the lead is spread, and no single part explains it.

EXPERIMENT 2. WHY THE HOME NOTE ON GIANTSTEPS KEY?                              python kt_x19.py e2   (needs the cache)
  Question. Deckie's home note is 6.3 points behind Apple's on GiantSteps Key and 1.4 behind on MTG, which is the
    same kind of music. Is the cause the labels, the tuning of the recordings, one unlucky training, or clips Deckie
    cannot read at all?
  Measure, on the 603 GiantSteps Key clips, home note right for Deckie and for Apple:
    (a) Labels. GiantSteps+ is a later revision of the same clips by other people. Three groups: the revision kept
        the key (same home note and mode); it changed the key; it left the clip out of its 468 single-key clips.
    (b) Tuning. How far each recording sits from concert pitch (the estimate cached with the features, in hundredths
        of a semitone), in three equal-sized groups from most in tune to least. The same on MTG as a second look.
    (c) Trainings. The home note right for each of the six trainings, beside Apple's.
    (d) Deckie's own doubt. The clips split by Deckie's answer (a key shown; the home note only; not sure).
  What a result would mean.
    (a) Apple's lead on the kept clips is under half its lead on all 603: most of the gap is in labels the revision
        did not stand behind, so it is a matter of labelling habits more than of hearing. Otherwise it is in the music.
    (b) From the most in-tune third to the least, Deckie's share falls 5 points or more further than Apple's does:
        tuning is a cause (the model reads fixed half-semitone bands and was taught whole-semitone shifts only), and
        the fix is in the input or the shifts. Otherwise tuning is not the cause.
    (c) All six trainings are 3 points or more behind Apple: the gap belongs to the design or its data, not to one
        training. If some trainings reach Apple, it is within what one training varies.
    (d) On the clips where Deckie is not sure, Apple's home note is right 15 points or more above Deckie's: the home
        note is in those recordings and Deckie does not read it. If both are poor there, the clips are hard for any
        reader and the gap is elsewhere.

EXPERIMENT 3. ONE MODEL, TWO OR THREE?                                          python kt_x19.py e3   (needs the cache)
  Question. Would separate models for the parts do better than one? Models trained apart are being tried in other
    sessions (letters X13 and X16) and are not repeated here. What can be measured without training: whether the
    order of the decisions matters, how many points each part could give at best, and how one part moves another.
  Measure, every clip given a key, each set and all, for the shipped reader (and the mean of the six trainings):
    (a) Reading order. The same 24 probabilities read four ways: the likeliest key; order A; order B; order C.
        Share of keys right for each.
    (b) Ceilings. One part is handed the truth and the other is left to the model, which is the best a perfect
        separate model for that part could do with the present model for the rest:
          the mode handed over after the model's home note        (order A with a perfect major-or-minor judge)
          the home note handed over, the model picks the mode     (order A with a perfect home-note model)
          the mode handed over first, the model picks the home    (order C: a perfect gate before two specialists)
          the scale handed over, the model picks the relative     (order B with a perfect scale model)
          the relative handed over after the model's scale        (order B with a perfect A-or-B judge)
        Each beside Apple's share of keys right on the same clips.
    (c) How the mode's assumption moves the parts. The reader leans toward minor by one number. The same reader is
        read at four leans, none fitted here: none (its training mix, 52.4 percent minor); the shipped one (55.2,
        measured on open electronic music in letter X4); the club one (65.6, measured on netlabel club excerpts in
        letter X4's retraining); and each test set's own share of minor labels, which no reader could know and is
        there only as a ceiling for "knowing the style". Home note right, mode right when the home note is right
        (major and minor songs), keys right, and the share of answers that are minor.
    (d) Which part varies between trainings. Lowest to highest of the home note right and of the mode right given
        the home note (mean of major and minor songs), among the three trainings of the shipped recipe and among the
        three students.
  What a result would mean.
    (a) The four orders are within half a point of each other: splitting the decision does nothing by itself. A split
        design can only win by learning something the one model does not have (other data, another input, another
        assumption about the mode). If one order is ahead by a point or more on every set, that order is worth
        building for its own sake.
    (b) The ceiling that stands furthest above Apple names the part with the most points in it. If the gate ceiling
        (order C) is no higher than the judge ceiling (order A), three models have no advantage over two even with a
        perfect gate.
    (c) If keys right at each set's own share reaches Apple's, the points are in knowing the style's share of minor
        music, not in hearing. If the home note moves by a point or more between leans, the two parts are tied
        together through relative mistakes, and a better mode decision would also mend the home note.
    (d) The part with the wider spread is the one a single training settles least; more labelled music helps it most.

NOT VERIFIED BY THIS SCRIPT: anything about a model trained apart for one part. A ceiling says what a perfect part
  would be worth, not that such a part can be built."""
import os, sys, csv, json
import numpy as np
import kt

SEED, DRAWS = 20261205, 10000
SHARES = (("none (the training mix)", None), ("shipped", "x4"), ("club", 0.656))
RESULTS = os.path.join(kt.HERE, "x19_three_parts_results.md")
MARK = "<!-- {e}: written by kt_x19.py {e}; begin -->", "<!-- {e}: end -->"
SETS = ("MTG", "GiantSteps Key", "GTZAN")
pct = lambda v: 100 * float(np.mean(v)) if len(v) else float("nan")
f1 = lambda x: "" if x != x else f"{x:.1f}"
sg = lambda x: "0.0" if f"{x:+.1f}" in ("+0.0", "-0.0") else f"{x:+.1f}"

def boot(v):
    """95 percent interval of 100 * mean(v) by bootstrap over clips."""
    v = np.asarray(v, float); rng = np.random.default_rng(SEED); n = len(v)
    d = np.array([v[rng.integers(0, n, n)].mean() for _ in range(DRAWS)]) * 100
    return np.percentile(d, [2.5, 97.5])

# ------------------------------------------------------------------------------------------------ keys and their parts
home = lambda k: np.asarray(k) % 12
minor = lambda k: np.asarray(k) // 12
scale = lambda k: (home(k) + 3 * minor(k)) % 12                      # the home note of the scale's major key
def wheel(a, b):
    d = (7 * (scale(a) - scale(b))) % 12; return np.minimum(d, 12 - d)   # steps apart on the circle of fifths
KINDS = ("right", "parallel", "relative", "a neighbouring scale", "further away")
def kind(pred, true):
    pred, true = np.asarray(pred), np.asarray(true); w = wheel(pred, true)
    return np.where(pred == true, 0, np.where(home(pred) == home(true), 1, np.where(w == 0, 2, np.where(w == 1, 3, 4))))

def parts(pred, y):
    """The two parts of each order, in percent, and what the peer's table reports."""
    hr = home(pred) == home(y); sr = scale(pred) == scale(y); mr = minor(pred) == minor(y); ok = pred == y; M, m = minor(y) == 0, minor(y) == 1
    return {"key": pct(ok), "home": pct(hr), "mode|home": pct(ok[hr]), "mode|home, major": pct(ok[hr & M]), "mode|home, minor": pct(ok[hr & m]),
            "scale": pct(sr), "relative|scale": pct(ok[sr]), "mode": pct(mr), "home|mode": pct(ok[mr]), "answers minor": pct(minor(pred) == 1), "labels minor": pct(m)}

# ------------------------------------------------------------------------------------------------ the clips, from the sheets
def sheets():
    """{set: ids, y, deckie (the shipped reader's likeliest key), apple, answer} for the 2,709 clips."""
    here = lambda f: list(csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t")); out = {}
    def put(name, rows, apple):
        rows = [r for r in rows if kt.key_of(r["label"]) is not None and kt.key_of(apple(r)) is not None]
        out[name] = {"ids": [r["id"] for r in rows], "y": np.array([kt.key_of(r["label"]) for r in rows]), "deckie": np.array([kt.key_of(r["top_key"]) for r in rows]),
                     "apple": np.array([kt.key_of(apple(r)) for r in rows]), "answer": np.array([r["answer"] for r in rows])}
    put("MTG", here("x5_same_songs.tsv"), lambda r: r["apple"])
    for name, sheet, ap in (("GiantSteps Key", "x9_gs_key.tsv", "x9_giantsteps_apple.tsv"), ("GTZAN", "x9_gtzan.tsv", "x9_gtzan_apple.tsv")):
        a = {r["id"]: r["apple"] for r in here(ap)}; put(name, here(sheet), lambda r: a.get(r["id"], ""))
    return out

def pooled(S, field): return np.concatenate([S[n][field] for n in SETS])
def each(S):
    for n in SETS: yield f"{n}, {len(S[n]['y']):,}", {k: S[n][k] for k in ("y", "deckie", "apple")}
    yield f"All, {sum(len(S[n]['y']) for n in SETS):,}", {k: pooled(S, k) for k in ("y", "deckie", "apple")}

def write(e, lines):
    body = "\n".join(lines) + "\n"; print(body); b, n = MARK[0].format(e=e), MARK[1].format(e=e)
    s = open(RESULTS).read() if os.path.exists(RESULTS) else ""
    s = s[:s.index(b) + len(b)] + "\n\n" + body + "\n" + s[s.index(n):] if b in s and n in s else s + f"\n{b}\n\n{body}\n{n}\n"
    open(RESULTS, "w").write(s)

# ------------------------------------------------------------------------------------------------ experiment 1
def main_e1():
    S = sheets(); out = ["### Experiment 1 (a): the two parts of each order, every clip given a key", "",
        "| Set | Reader | Keys right | A: home note right | A: mode right given the home note | (major songs) | (minor songs) | B: scale right | B: relative right given the scale | C: mode right | C: home note right given the mode | Answers minor (labels minor) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for name, D in each(S):
        for who in ("deckie", "apple"):
            p = parts(D[who], D["y"])
            out.append(f"| {name} | {'Deckie' if who == 'deckie' else 'Apple'} | {p['key']:.1f} | {p['home']:.1f} | {p['mode|home']:.1f} | {p['mode|home, major']:.1f} | {p['mode|home, minor']:.1f} | "
                       f"{p['scale']:.1f} | {p['relative|scale']:.1f} | {p['mode']:.1f} | {p['home|mode']:.1f} | {p['answers minor']:.1f}" + (f" ({p['labels minor']:.1f}) |" if who == "deckie" else " |"))
    out += ["", "### Experiment 1 (b): every answer by kind, percent of clips", "", "| Set | Reader | " + " | ".join(k.capitalize() for k in KINDS) + " |", "|---|---|" + "---:|" * len(KINDS)]
    for name, D in each(S):
        for who in ("deckie", "apple"):
            k = kind(D[who], D["y"]); out.append(f"| {name} | {'Deckie' if who == 'deckie' else 'Apple'} | " + " | ".join(f"{pct(k == i):.1f}" for i in range(5)) + " |")
    out += ["", "### Experiment 1 (c): Apple's lead on the home note, split by the kind of mistake", "",
            "Points of all clips in the set. A clip counts when one reader has the home note and the other has not, under the kind of the wrong reader's mistake; "
            "Apple's clips less Deckie's. The three kinds add up to the lead.", "",
            "| Set | Apple's lead on the home note, points (interval) | Relative mistakes (interval) | share of the lead | A neighbouring scale (interval) | share | Further away (interval) | share | Verdict by the rule written beforehand |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name, D in each(S):
        y = D["y"]; dh = home(D["deckie"]) == home(y); ah = home(D["apple"]) == home(y); kd, ka = kind(D["deckie"], y), kind(D["apple"], y)
        nets = [(ah & ~dh & (kd == i)).astype(int) - (dh & ~ah & (ka == i)).astype(int) for i in (2, 3, 4)]; tot = sum(nets); lead = pct(tot)
        cells = []
        for v in nets: lo, hi = boot(v); cells += [f"{sg(pct(v))} ({sg(lo)} to {sg(hi)})", f"{100 * pct(v) / lead:.0f} %" if lead > 0 else ""]
        lo, hi = boot(tot); sh = [pct(v) / lead if lead > 0 else 0 for v in nets]
        verdict = "no lead to split" if lead <= 0 else ("mostly relative mistakes: the mode question again", "mostly neighbouring scales: which note is home", "mostly further away: the notes themselves")[int(np.argmax(sh))] if max(sh) >= 0.5 else "spread: no kind reaches half"
        out.append(f"| {name} | {sg(lead)} ({sg(lo)} to {sg(hi)}) | " + " | ".join(cells) + f" | {verdict} |")
    write("e1", out + [""])

# ------------------------------------------------------------------------------------------------ the six trainings (letter X11's cache)
def trainings():
    """{name: {set: (n, 24) probabilities}} on the sheets' clips, in their order, read as letter X11 read them."""
    import kt_ship as KS, kt_x11 as X11
    S = sheets(); sets = KS.test_sets(); share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    R = {"the shipped file": {key: np.load(X11.cache(f"x4_shipped_{key}.npy")) for _, key in X11.SETS}}; R["the shipped file"]["gtzan"] = X11.shipped_gtzan()[0]
    for s in X11.BASE_SEEDS: R[f"its recipe trained again, seed {s}"] = X11.reader("base", s, share)[0]
    for s in X11.STUDENT_SEEDS: R[f"student {s}"] = X11.reader("student", s, share)[0]
    g_ids = [r["id"] for r in X11.gtzan_clips()[0]]
    idx = {"MTG": ("mtg", [str(i) for i in sets[0]["ids"]]), "GiantSteps Key": ("gs", [str(i) for i in sets[2]["ids"]]), "GTZAN": ("gtzan", g_ids)}
    out = {}
    for name, by in R.items():
        out[name] = {}
        for n in SETS:
            key, ids = idx[n]; pos = {i: k for k, i in enumerate(ids)}; out[name][n] = by[key][[pos[str(i)] for i in S[n]["ids"]]]
    for n in SETS:                                                    # the cache (Python) is the sheets' reader (the Swift core), bar near ties
        d = int((out["the shipped file"][n].argmax(1) != S[n]["deckie"]).sum()); print(f"{n}: the cached shipped reader's likeliest key differs from the committed sheet's on {d} of {len(S[n]['deckie'])} clips")
        if d > 3: sys.exit(f"{n}: the cached shipped reader and the committed sheet disagree")
    return S, out, share

# ------------------------------------------------------------------------------------------------ experiment 2
def main_e2():
    S, R, _ = trainings(); G = S["GiantSteps Key"]; y = G["y"]; dh = home(G["deckie"]) == home(y); ah = home(G["apple"]) == home(y)
    def row(name, sel):
        v = ah[sel].astype(int) - dh[sel].astype(int); lo, hi = boot(v) if sel.sum() > 1 else (float("nan"),) * 2
        return f"| {name} | {int(sel.sum())} | {pct(dh[sel]):.1f} | {pct(ah[sel]):.1f} | {sg(pct(v))} ({sg(lo)} to {sg(hi)}) |"
    head = ["| Clips | Number | Deckie: home note right | Apple: home note right | Apple's lead, points (interval) |", "|---|---:|---:|---:|---:|"]
    plus = {r["id"]: kt.key_of(r["label"], modal=True) for r in csv.DictReader(open(os.path.join(kt.HERE, "x9_gsplus.tsv")), delimiter="\t")}
    gp = np.array([plus.get(i, -1) if plus.get(i, -1) is not None else -2 for i in G["ids"]]); kept, dropped = gp == y, gp == -1; changed = ~kept & ~dropped
    allc = np.ones(len(y), bool); lead_all = pct(ah) - pct(dh); lead_kept = pct(ah[kept]) - pct(dh[kept])
    out = ["### Experiment 2 (a): GiantSteps Key by what the GiantSteps+ revision did with the label", "", "Home note against GiantSteps Key's original label.", ""] + head + [
        row("All", allc), row("The revision kept the key", kept), row("The revision changed the key", changed), row("The revision left the clip out", dropped)]
    c = changed; out += ["", f"On the {int(c.sum())} clips whose key the revision changed, against the revised label instead: Deckie's home note right {pct(home(G['deckie'])[c] == home(gp[c])):.1f}, Apple's {pct(home(G['apple'])[c] == home(gp[c])):.1f}.",
        f"- **Verdict (a).** Apple's lead on the kept clips is {sg(lead_kept)} points against {sg(lead_all)} on all: " + ("under half: most of the gap is in labels the revision did not stand behind." if lead_kept < lead_all / 2 else "not under half: the gap is in the music, not in the labels."), ""]
    # (b) tuning
    def tuning(ids): return np.array([abs(float(np.load(os.path.join(kt.CACHE, "feat", str(i) + ".npz"))["tuning"])) * 100 for i in ids])
    out += ["### Experiment 2 (b): by how far the recording sits from concert pitch", "", "Three equal-sized groups of each set; hundredths of a semitone (cents).", ""]
    for n in ("GiantSteps Key", "MTG"):
        D = S[n]; t = tuning(D["ids"]); order = np.argsort(t, kind="stable"); third = np.zeros(len(t), int); third[order] = np.arange(len(t)) * 3 // len(t)
        d_, a_ = home(D["deckie"]) == home(D["y"]), home(D["apple"]) == home(D["y"]); six = np.mean([home(R[m][n].argmax(1)) == home(D["y"]) for m in R], axis=0)
        out += [f"**{n}**", "", "| Group | Clips | Cents from concert pitch | Deckie: home note right | mean of the six trainings | Apple: home note right | Apple's lead, points |", "|---|---:|---:|---:|---:|---:|---:|"]
        for g, label in enumerate(("most in tune", "middle", "least in tune")):
            s = third == g; out.append(f"| {label} | {int(s.sum())} | {t[s].min():.0f} to {t[s].max():.0f} | {pct(d_[s]):.1f} | {pct(six[s]):.1f} | {pct(a_[s]):.1f} | {sg(pct(a_[s]) - pct(d_[s]))} |")
        fd = pct(d_[third == 0]) - pct(d_[third == 2]); fa = pct(a_[third == 0]) - pct(a_[third == 2])
        out += ["", f"From the most in-tune third to the least, Deckie's share changes by {sg(-fd)} points and Apple's by {sg(-fa)}." + (
            (" **Verdict (b):** Deckie falls 5 points or more further: tuning is a cause." if fd - fa >= 5 else " **Verdict (b):** Deckie does not fall 5 points further than Apple: tuning is not the cause.") if n == "GiantSteps Key" else " (Second look only.)"), ""]
    # (c) trainings
    out += ["### Experiment 2 (c): the home note right for each training, every clip given a key", "", "| Reader | MTG | GiantSteps Key | GTZAN | All |", "|---|---:|---:|---:|---:|"]
    hr = lambda P, n: home(P.argmax(1)) == home(S[n]["y"]); gs = []
    for m in R:
        v = [hr(R[m][n], n) for n in SETS]; gs.append(pct(v[1])); out.append(f"| {m} | " + " | ".join(f"{pct(x):.1f}" for x in v) + f" | {pct(np.concatenate(v)):.1f} |")
    av = [home(S[n]["apple"]) == home(S[n]["y"]) for n in SETS]; out.append("| Apple | " + " | ".join(f"{pct(x):.1f}" for x in av) + f" | {pct(np.concatenate(av)):.1f} |")
    gap = [pct(av[1]) - g for g in gs]
    out += ["", f"- **Verdict (c).** On GiantSteps Key the six trainings are {', '.join(f'{g:.1f}' for g in gap)} points behind Apple: " + (
        "all 3 points or more: the gap belongs to the design or its data, not to one training." if min(gap) >= 3 else "not all 3 points or more: part of the gap is within what one training varies."), ""]
    # (d) Deckie's own doubt
    out += ["### Experiment 2 (d): GiantSteps Key by Deckie's own answer", ""] + head
    names = (("key", "Deckie shows a key"), ("home", "Deckie shows the home note only"), ("none", "Deckie is not sure"))
    for a, label in names: out.append(row(label, G["answer"] == a))
    ns = G["answer"] == "none"; d = pct(ah[ns]) - pct(dh[ns])
    out += ["", f"- **Verdict (d).** Where Deckie is not sure, Apple's home note is right {sg(d)} points against Deckie's: " + (
        "15 points or more: the home note is in those recordings and Deckie does not read it." if d >= 15 else "under 15 points: those clips are hard for both, and the gap is not chiefly there."),
        "", "The same split on the other sets:", "", "| Set | Clips | Number | Deckie: home note right | Apple: home note right |", "|---|---|---:|---:|---:|"]
    for n in ("MTG", "GTZAN"):
        D = S[n]
        for a, label in names:
            s = D["answer"] == a; out.append(f"| {n} | {label} | {int(s.sum())} | {pct((home(D['deckie']) == home(D['y']))[s]):.1f} | {pct((home(D['apple']) == home(D['y']))[s]):.1f} |")
    write("e2", out + [""])

# ------------------------------------------------------------------------------------------------ experiment 3
def read_orders(P):
    """The likeliest key, and the same probabilities read in orders A, B and C -> four arrays of keys."""
    n = np.arange(len(P)); joint = P.argmax(1)
    h = (P[:, :12] + P[:, 12:]).argmax(1); A = h + 12 * (P[n, h + 12] > P[n, h])
    rel = (np.arange(12) + 9) % 12 + 12; sc = (P[:, :12] + P[:, rel]).argmax(1); B = np.where(P[n, rel[sc]] > P[n, sc], rel[sc], sc)
    m = (P[:, 12:].sum(1) > P[:, :12].sum(1)).astype(int); C = np.where(m == 1, P[:, 12:].argmax(1) + 12, P[:, :12].argmax(1))
    return joint, A, B, C

def ceilings(P, y):
    n = np.arange(len(P)); _, A, B, _ = read_orders(P); t, m = home(y), minor(y); rel = np.where(m == 1, (t + 3) % 12, (t + 9) % 12 + 12)
    blk = np.where(m[:, None] == 1, P[:, 12:], P[:, :12])
    return (home(A) == t,                                             # the mode handed over after the model's home note
            (P[n, t + 12] > P[n, t]) == (m == 1),                     # the home note handed over, the model picks the mode
            blk.argmax(1) == t,                                       # the mode handed over first, the model picks the home
            P[n, y] > P[n, rel],                                      # the scale handed over, the model picks the relative
            scale(B) == scale(y))                                     # the relative handed over after the model's scale
CEIL = ("A, a perfect major-or-minor judge after the model's home note", "A, a perfect home-note model, the model picks the mode", "C, a perfect gate, the model picks the home note within the mode",
        "B, a perfect scale model, the model picks the relative", "B, a perfect A-or-B judge after the model's scale")

def relean(P, d):
    """The probabilities with the lean toward minor moved by d (already divided by the temperature)."""
    L = np.log(P + 1e-30); L[:, 12:] += d; L -= L.max(1, keepdims=True); Q = np.exp(L); return Q / Q.sum(1, keepdims=True)

def main_e3():
    import kt_x11 as X11
    S, R, share = trainings(); ship = R["the shipped file"]; allof = lambda f: np.concatenate([f(n) for n in SETS])
    cols = [f"{n}, {len(S[n]['y']):,}" for n in SETS] + [f"All, {sum(len(S[n]['y']) for n in SETS):,}"]
    def line(name, f): return f"| {name} | " + " | ".join(f"{pct(f(n)):.1f}" for n in SETS) + f" | {pct(allof(f)):.1f} |"
    head = lambda first: [f"| {first} | " + " | ".join(cols) + " |", "|---|" + "---:|" * 4]
    apple = lambda n: S[n]["apple"] == S[n]["y"]
    out = ["### Experiment 3 (a): the same probabilities read in four orders, keys right", ""] + head("Reader and order")
    orders = ("the likeliest key (as shipped)", "A: home note, then mode", "B: scale, then relative", "C: mode, then home note")
    for i, o in enumerate(orders): out.append(line(f"The shipped file, {o}", lambda n: read_orders(ship[n])[i] == S[n]["y"]))
    for i, o in enumerate(orders): out.append(line(f"Mean of the six trainings, {o}", lambda n: np.mean([read_orders(R[m][n])[i] == S[n]["y"] for m in R], axis=0)))
    out.append(line("Apple", apple))
    sp = [max(pct(allof(lambda n: read_orders(ship[n])[i] == S[n]["y"])) for i in range(4)) - min(pct(allof(lambda n: read_orders(ship[n])[i] == S[n]["y"])) for i in range(4))]
    out += ["", f"- **Verdict (a).** Over all clips the four orders of the shipped file span {sp[0]:.1f} points: " + ("within half a point: splitting the decision does nothing by itself." if sp[0] <= 0.5 else "more than half a point: the order matters; see the rows."), "",
            "### Experiment 3 (b): ceilings, keys right when one part is handed the truth", ""] + head("Reader and what is handed over")
    for i, c in enumerate(CEIL): out.append(line(f"The shipped file, order {c}", lambda n: ceilings(ship[n], S[n]["y"])[i]))
    for i, c in enumerate(CEIL): out.append(line(f"Mean of the six trainings, order {c}", lambda n: np.mean([ceilings(R[m][n], S[n]["y"])[i] for m in R], axis=0)))
    out += [line("The shipped file as it is", lambda n: ship[n].argmax(1) == S[n]["y"]), line("Apple as it is", apple)]
    ce = [pct(allof(lambda n: ceilings(ship[n], S[n]["y"])[i])) for i in range(5)]
    out += ["", f"- **Verdict (b).** Over all clips the highest ceiling is order {CEIL[int(np.argmax(ce))]} ({max(ce):.1f}; Apple {pct(allof(apple)):.1f}). The gate ceiling (order C) is {ce[2]:.1f} and the judge ceiling (order A) {ce[0]:.1f}: "
            + ("the gate is no higher, so three models have no advantage over two even with a perfect gate." if ce[2] <= ce[0] else "the gate is higher, so a perfect gate before two specialists would be worth more than a perfect judge after the home note."), "",
            "### Experiment 3 (c): the shipped file read at four leans toward minor", "",
            "| Set | Lean (share of minor it assumes) | Keys right | Home note right | Mode right given the home note: major songs | minor songs | Answers minor (labels minor) | Apple: keys right |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    logit = lambda p: np.log(p / (1 - p)); tm = float(1 / (1 + np.exp(-(logit(share) - X11.SHIPPED_LEAN)))); moved = {}      # the training mix the shipped lean was measured from
    for label, D in list(each(S)):
        n = label.split(",")[0]; y = D["y"]; P = np.concatenate([ship[k] for k in SETS]) if n == "All" else ship[n]; own = float(np.mean(minor(y)))
        for lname, sh in list(SHARES) + [("the set's own share, a ceiling only", own)]:
            s = tm if sh is None else share if sh == "x4" else sh
            if n == "All" and sh == own: Q = np.concatenate([relean(ship[k], (logit(float(np.mean(minor(S[k]["y"])))) - logit(share)) / X11.SHIPPED_T) for k in SETS])   # each set at its own share
            else: Q = relean(P, (logit(s) - logit(share)) / X11.SHIPPED_T)
            p = parts(Q.argmax(1), y); moved.setdefault(n, []).append(p["home"])
            out.append(f"| {label} | {lname} ({100 * s:.1f}) | {p['key']:.1f} | {p['home']:.1f} | {p['mode|home, major']:.1f} | {p['mode|home, minor']:.1f} | {p['answers minor']:.1f} ({p['labels minor']:.1f}) | {pct(D['apple'] == y):.1f} |")
    mv = max(moved["All"]) - min(moved["All"])
    out += ["", f"- **Verdict (c).** Over all clips the home note right moves {mv:.1f} points between the four leans: " + ("a point or more: the parts are tied together through relative mistakes." if mv >= 1 else "under a point: the lean moves the mode and leaves the home note nearly alone."),
            "", "### Experiment 3 (d): lowest to highest among three trainings, points, every clip given a key", "", "| Trainings | Part | " + " | ".join(cols) + " |", "|---|---|" + "---:|" * 4]
    groups = (("the shipped recipe (the shipped file and two more)", [m for m in R if not m.startswith("student")]), ("the three students", [m for m in R if m.startswith("student")]))
    def spread(ms, what):
        cells = []
        for n in list(SETS) + ["All"]:
            v = []
            for m in ms:
                pred = np.concatenate([R[m][k].argmax(1) for k in SETS]) if n == "All" else R[m][n].argmax(1); y = pooled(S, "y") if n == "All" else S[n]["y"]; p = parts(pred, y)
                v.append(p["home"] if what == "home" else (p["mode|home, major"] + p["mode|home, minor"]) / 2 if what == "mode" else p["key"])
            cells.append(f"{max(v) - min(v):.1f} ({min(v):.1f} to {max(v):.1f})")
        return " | ".join(cells)
    for gname, ms in groups:
        for what, label in (("home", "home note right"), ("mode", "mode right given the home note, mean of major and minor songs"), ("key", "keys right")): out.append(f"| {gname} | {label} | {spread(ms, what)} |")
    write("e3", out + [""])

if __name__ == "__main__":
    {"e1": main_e1, "e2": main_e2, "e3": main_e3}[sys.argv[1]]()
