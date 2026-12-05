#!/usr/bin/env python3
"""Key trial X18: both key readers together. Would the keys the app shows be better than Apple's alone if it used
Apple's key reader and Deckie's learned reader together?

  python kt_x18.py tables
        every table, from sheets already in this folder (no audio, no model, no training)
        -> x18_both_readers_results.md between its two "tables" marks

EVALUATION ONLY. Nothing that ships is changed, nothing is fitted or tuned, no threshold of the shipped reader moves.
This does not make Deckie's reader better; it asks what the app could gain by combining the two readers it has.

FIXED BEFORE ANY SCORE WAS LOOKED AT (Dec 4, 2026); committed alone, before any rule was run. Not to be altered after
a score is seen.

CAUTION, written now. These rules were written knowing how the two readers differ on these same test sets (Deckie
stronger on major-labelled clips, Apple on minor-labelled ones; letters X5, X6 and X9). A gain here is a lead to
confirm on songs neither reader has been compared on, not a confirmation. Seven rules are seven looks, with no
correction for the number of looks.

THE CLIPS. Letter X9's pooled set, assembled as kt_x9.py compare and kt_x6b.py x9_lines assemble it: every clip with a
plain major or minor label (kt.key_of, which matches flats and sharps: "Bb minor" is "A# minor") and a key from
Apple.
  MTG: x5_same_songs.tsv (1,270 clips; label and Apple's key), Deckie's 24 probabilities from x6_probs_mtg.tsv,
    joined by id; the two sheets' answers must agree.
  GiantSteps Key, original labels: x9_gs_key.tsv with Apple's key from x9_giantsteps_apple.tsv (603 clips).
  GTZAN: x9_gtzan.tsv with Apple's key from x9_gtzan_apple.tsv (836 clips).
  GiantSteps+ is not used: it is the same recordings as GiantSteps Key with other labels, and no recording counts twice.
Right means the home note and the mode both match the label.

DECKIE'S ANSWER, as shipped and read from the sheets. Its likeliest key is the largest of its 24 probabilities. It
SHOWS A KEY when that key's probability is at least 0.5; otherwise it shows the HOME NOTE ONLY when the largest
home-note probability (major and minor on the same note added) is at least 0.5; otherwise it is NOT SURE. Before the
comparison, the answer recomputed from the probabilities must equal the sheet's answer on every clip.
  DECKIE NAMES A KEY only when it shows one. DECKIE NAMES A HOME NOTE when it shows a key (that key's home note) or
  shows the home note only (that note); when not sure it names neither.
  SURE means Deckie's likeliest key has a probability of at least SURE (0.8), a number fixed here as "very likely",
  not tuned. A sure key is always a shown key.
APPLE names one key on every clip used (it gives no probability).

THE RULES. Each gives, per clip, a key, a home note only, or not sure.
  A0  Apple alone: Apple's key.
  D0  Deckie alone, as shipped: its key when it shows one, else its home note when it shows one, else not sure.
  C1  Agreement only: Deckie's key when Deckie shows a key and Apple names the same key. Otherwise, when both name the
      same home note, that home note only. Otherwise not sure.
  C2  Deckie where it answers, Apple elsewhere: Deckie's key when Deckie shows one; Apple's key otherwise.
  C3  Apple unless Deckie is sure: Apple's key, replaced by Deckie's likeliest key when Deckie is sure.
  C4  The mode from the surer side: Apple's key, except when Deckie names the same home note as Apple (h) and
      Deckie's likelier mode on h (the larger of its probabilities for h major and h minor) differs from Apple's
      mode. Then the key is h in Deckie's mode if Deckie's probability for that key is at least twice its
      probability for h in Apple's mode, and Apple's key otherwise. The home note is always Apple's.
  C5  Agreement first, then Deckie if sure, then the home note: the key both name when they agree (Deckie shows a
      key and Apple names the same key). Where they do not agree: Deckie's key if Deckie is sure; otherwise the home
      note only, when both name the same home note; otherwise Apple's key marked as unsure. A key marked as unsure
      counts as a shown key, and is also reported on its own (how many, how many right).

THE MEASURES, on every clip above: pooled; each set alone; and split by the label's mode (pooled, and each set).
  For each rule: the share of clips shown a key; the share of shown keys right; the share of all clips given a right
    key (a home note only or not sure counts as not given one); the share given a home note only.
  Against Apple alone, on the clips where the rule shows a key: the rule's share right minus Apple's on those same
    clips, with kt_x5.compare unchanged (paired bootstrap, 10,000 draws, seed 20261204, 2.5th and 97.5th
    percentiles; exact two-sided sign test on the clips only one has right). For C2, C3 and C4, which show a key on
    every clip, this is also the comparison over all clips.
  The harmful error, the right home note with the wrong mode, per 100 shown keys, for the rule and for Apple on the
    same clips.
  The ceiling, for reference: the share of clips where at least one of the two readers has the right key, with
    Deckie's likeliest key (whatever its answer), and with Deckie's shown key only.
  BETTER THAN APPLE ALONE means the difference is above zero and its 95 percent interval excludes zero (lies wholly
    above zero). Every rule is judged on the pooled set; the single sets and the mode split are read as secondary.
  THE CHECK BEFORE THE COMPARISON. D0 on the pooled set must reproduce letter X9's pooled row within 0.2: 2,016 clips
    where Deckie shows a key, Deckie right on 72.8 percent, Apple 74.3. Otherwise nothing is to be read."""

SURE = 0.8                           # "very likely", fixed here, not tuned
THRESHOLD = 0.5                      # LearnedKey.keyThreshold, as shipped; read here, never changed
TWICE = 2.0                          # C4: Deckie's mode must be at least twice as likely as Apple's on the same home note
X9_POOLED = (2016, 72.8, 74.3)       # the check: kt_x9.py compare's pooled row
TOLERANCE = 0.2
RULES = ("A0", "D0", "C1", "C2", "C3", "C4", "C5")

# ------------------------------------------------------------------------------------------------ the code (written after the rules above were committed)
import os, sys, csv
import numpy as np
import kt
import kt_x5 as X5

RESULTS = os.path.join(kt.HERE, "x18_both_readers_results.md")
BEGIN, END = "<!-- tables: written by kt_x18.py tables; begin -->", "<!-- tables: end -->"
KEYS = [kt.key_name(k) for k in range(24)]
SETS = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"))

def _apple(path): return {r["id"]: r["apple"] for r in csv.DictReader(open(path), delimiter="\t")}

def load():
    """One row a clip: set, id, label, Apple's key, the sheet's answer, the 24 probabilities."""
    rows = []
    probs = {r["id"]: r for r in csv.DictReader(open(os.path.join(kt.HERE, "x6_probs_mtg.tsv")), delimiter="\t")}
    for r in csv.DictReader(open(os.path.join(kt.HERE, "x5_same_songs.tsv")), delimiter="\t"):
        y, a = kt.key_of(r["label"]), kt.key_of(r["apple"])
        if y is None or a is None: continue
        q = probs[r["id"]]
        if q["answer"] != r["answer"] or kt.key_of(q["label"]) != y: sys.exit(f"MTG clip {r['id']}: the x5 and x6 sheets disagree")
        rows.append(("mtg", r["id"], y, a, r["answer"], [float(q[k]) for k in KEYS]))
    for s, sheet, apple in (("gs", "x9_gs_key.tsv", "x9_giantsteps_apple.tsv"), ("gtzan", "x9_gtzan.tsv", "x9_gtzan_apple.tsv")):
        ap = _apple(os.path.join(kt.HERE, apple))
        for r in csv.DictReader(open(os.path.join(kt.HERE, sheet)), delimiter="\t"):
            y, a = kt.key_of(r["label"]), kt.key_of(ap.get(r["id"], ""))
            if y is None or a is None: continue
            rows.append((s, r["id"], y, a, r["answer"], [float(r[k]) for k in KEYS]))
    D = {"set": np.array([r[0] for r in rows]), "id": [r[1] for r in rows], "y": np.array([r[2] for r in rows]),
         "apple": np.array([r[3] for r in rows]), "answer": np.array([r[4] for r in rows]), "P": np.array([r[5] for r in rows])}
    P = D["P"]; ph = P[:, :12] + P[:, 12:]
    D["top"] = P.argmax(1); D["ptop"] = P.max(1); D["home"] = ph.argmax(1)
    mine = np.where(D["ptop"] >= THRESHOLD, "key", np.where(ph.max(1) >= 0.5, "home", "none"))
    bad = [D["id"][i] for i in np.where(mine != D["answer"])[0]]
    if bad: sys.exit(f"{len(bad)} clips whose answer is not the one their probabilities give: {bad[:5]}")
    return D

def rules(D):
    """Per rule: kind (1 a key, 2 a home note only, 0 not sure) and the key or home note; and C5's keys marked unsure."""
    n = len(D["y"]); A = D["apple"]; P = D["P"]; top = D["top"]; i = np.arange(n)
    shows = D["answer"] == "key"; sure = D["ptop"] >= SURE
    d_home = np.where(shows, top % 12, np.where(D["answer"] == "home", D["home"], -1))     # the home note Deckie names; -1 none
    same_home = d_home == A % 12; agree = shows & (top == A)
    R = {"A0": (np.ones(n, int), A.copy()),
         "D0": (np.where(shows, 1, np.where(D["answer"] == "home", 2, 0)), np.where(shows, top, d_home)),
         "C1": (np.where(agree, 1, np.where(same_home, 2, 0)), np.where(agree, top, np.where(same_home, d_home, -1))),
         "C2": (np.ones(n, int), np.where(shows, top, A)),
         "C3": (np.ones(n, int), np.where(sure, top, A))}
    h = A % 12; a_minor = A >= 12; p_major, p_minor = P[i, h], P[i, h + 12]
    d_minor = p_minor > p_major                                        # Deckie's likelier mode on Apple's home note
    p_d = np.where(d_minor, p_minor, p_major); p_a = np.where(a_minor, p_minor, p_major)
    take = same_home & (d_minor != a_minor) & (p_d >= TWICE * p_a)
    R["C4"] = (np.ones(n, int), np.where(take, h + 12 * d_minor, A))
    unsure = ~agree & ~sure & ~same_home
    kind5 = np.where(agree | sure | unsure, 1, 2)
    R["C5"] = (kind5, np.where(agree, A, np.where(sure, top, np.where(unsure, A, d_home))))
    return R, unsure, take

def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x != x else f"{x:.1f}"

def measure(D, kind, val, keep):
    y, A = D["y"][keep], D["apple"][keep]; kind, val = kind[keep], val[keep]; n = len(y)
    sh = kind == 1; ok = sh & (val == y); a_ok = A == y
    c = X5.compare(ok[sh], a_ok[sh]) if sh.sum() else None
    wm = lambda k: pct(((k % 12 == y % 12) & (k != y))[sh].sum(), sh.sum())
    return {"n": n, "shown": pct(sh.sum(), n), "n_shown": int(sh.sum()), "right": pct(ok.sum(), sh.sum()), "every": pct(ok.sum(), n),
            "home_only": pct((kind == 2).sum(), n), "c": c, "wm": wm(val), "wm_a": wm(A)}

HEAD = ("| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | "
        "Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | "
        "Wrong mode per 100: rule | Apple | Better than Apple alone |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
NAMES = {"A0": "A0, Apple alone", "D0": "D0, Deckie alone, as shipped", "C1": "C1, agreement only", "C2": "C2, Deckie where it answers, Apple elsewhere",
         "C3": "C3, Apple unless Deckie is sure", "C4": "C4, the mode from the surer side", "C5": "C5, agreement, then Deckie if sure, then home note"}

def line(name, M):
    c = M["c"]
    if name == "A0" or c is None:
        return f"| {NAMES[name]} | {f1(M['shown'])} | {f1(M['home_only'])} | {f1(M['right'])} | {f1(M['every'])} | {M['n_shown']:,} | {f1(M['right'])} | | | | | | {f1(M['wm'])} | {f1(M['wm_a'])} | |"
    better = "yes" if c["diff"] > 0 and c["lo"] > 0 else "no"
    return (f"| {NAMES[name]} | {f1(M['shown'])} | {f1(M['home_only'])} | {f1(M['right'])} | {f1(M['every'])} | {M['n_shown']:,} | {f1(c['apple'])} | "
            f"{X5.signed(c['diff'])} | {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {c['only_d']} | {c['only_a']} | {X5.p_text(c['p'])} | {f1(M['wm'])} | {f1(M['wm_a'])} | {better} |")

def table(D, R, keep, title):
    y = D["y"][keep]
    out = [f"#### {title}", "", f"{int(keep.sum()):,} clips (major-labelled {int((y < 12).sum()):,}, minor-labelled {int((y >= 12).sum()):,}).", "", HEAD]
    for r in RULES: out.append(line(r, measure(D, *R[r], keep)))
    return out + [""]

def ceiling(D, keep):
    y, A, top = D["y"][keep], D["apple"][keep], D["top"][keep]; shows = (D["answer"] == "key")[keep]
    return pct(((A == y) | (top == y)).sum(), len(y)), pct(((A == y) | (shows & (top == y))).sum(), len(y))

def tables():
    D = load(); R, unsure, take = rules(D); n = len(D["y"]); every = np.ones(n, bool); ma = D["y"] < 12; y, A = D["y"], D["apple"]
    out = [f"Clips: {n:,} (MTG {int((D['set'] == 'mtg').sum()):,}, GiantSteps Key {int((D['set'] == 'gs').sum()):,}, GTZAN {int((D['set'] == 'gtzan').sum()):,}). "
           f"Deckie is sure (its likeliest key at {SURE} or more) on {int((D['ptop'] >= SURE).sum()):,} clips ({pct((D['ptop'] >= SURE).sum(), n):.1f} percent). "
           f"Intervals: paired bootstrap, {X5.DRAWS:,} draws, seed {X5.SEED}; exact two-sided sign test.", ""]
    c = measure(D, *R["D0"], every)["c"]; got = (c["n"], c["deckie"], c["apple"])
    ok = c["n"] == X9_POOLED[0] and abs(got[1] - X9_POOLED[1]) <= TOLERANCE and abs(got[2] - X9_POOLED[2]) <= TOLERANCE
    out += ["### The check before the comparison", "", "| D0 on the pooled set | Letter X9 | This run |", "|---|---:|---:|",
            f"| clips where Deckie shows a key | {X9_POOLED[0]:,} | {got[0]:,} |", f"| Deckie right, percent | {X9_POOLED[1]:.1f} | {got[1]:.1f} |",
            f"| Apple right, percent | {X9_POOLED[2]:.1f} | {got[2]:.1f} |", "",
            "The run reproduces letter X9's pooled row." if ok else "THE RUN DOES NOT REPRODUCE LETTER X9'S POOLED ROW: NOTHING BELOW IS TO BE READ.", ""]
    out += ["### Every rule, all three sets together (the main table)", "",
            "\"Rule minus Apple\" is on the clips where the rule shows a key; for C2, C3 and C4 that is every clip. "
            "\"Better than Apple alone\": the difference above zero and its interval wholly above zero.", ""]
    out += table(D, R, every, "All three sets together")
    c1, c2 = ceiling(D, every)
    out += [f"**The ceiling:** on {c1:.1f} percent of the clips at least one reader has the right key (Deckie's likeliest key, whatever its answer); "
            f"{c2:.1f} percent counting only the keys Deckie shows. Apple alone has {pct((A == y).sum(), n):.1f}.", ""]
    k5, v5 = R["C5"]; u = unsure; s5 = (k5 == 1) & ~u
    out += [f"**C5's keys marked as unsure** (Apple's key where the readers do not agree, Deckie is not sure and they do not share a home note): "
            f"{int(u.sum()):,} clips ({pct(u.sum(), n):.1f} percent), right on {pct((A == y)[u].sum(), u.sum()):.1f} percent of them. "
            f"Leaving them out, C5 shows a key on {pct(s5.sum(), n):.1f} percent of clips, right on {pct((s5 & (v5 == y)).sum(), s5.sum()):.1f} percent "
            f"(Apple on the same clips {pct((s5 & (A == y)).sum(), s5.sum()):.1f}).", "",
            f"**How often each rule changes Apple's key:** " + "; ".join(
                f"{r} on {int(((R[r][0] == 1) & (R[r][1] != A)).sum()):,} clips" for r in ("C2", "C3", "C4", "C5")) + ".", ""]
    out += ["### Split by the label's mode, all three sets together", ""]
    out += table(D, R, ma, "Major-labelled clips") + table(D, R, ~ma, "Minor-labelled clips")
    out += ["### Each set alone", ""]
    for s, name in SETS:
        keep = D["set"] == s; out += table(D, R, keep, name)
        a, b = ceiling(D, keep); out += [f"Ceiling on {name}: {a:.1f} percent (Deckie's likeliest key), {b:.1f} (shown keys only).", ""]
    out += ["### Each set alone, by the label's mode (secondary)", ""]
    for s, name in SETS:
        keep = D["set"] == s; out += table(D, R, keep & ma, f"{name}, major-labelled") + table(D, R, keep & ~ma, f"{name}, minor-labelled")
    return out, ok

def main_tables():
    body, ok = tables(); body = "\n".join([BEGIN, ""] + body + [END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Both key readers together (key trial X18)\n\n" + BEGIN + "\n" + END + "\n"
    if BEGIN not in text or END not in text: sys.exit(f"{os.path.basename(RESULTS)} has lost its two tables marks")
    a, b = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a] + body + text[b:]); print(body)
    if not ok: sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "tables": main_tables()
    else: sys.exit(__doc__)
