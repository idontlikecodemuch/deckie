#!/usr/bin/env python3
"""Research X5: the learned key reader against Apple's key readings ON THE SAME SONGS (decision D38), MTG set.

  python kt_x5.py run <folder of the MTG audio> <path of deckie-keyparity> <path of deckie-key-2b4fe8fa.f16> [--jobs 4]
        the Swift reader that ships (LearnedKey, the published file) on every clip, read once -> x5_same_songs.tsv
  python kt_x5.py tables
        every table, from x5_same_songs.tsv and x_clips_mtg_key.tsv alone (no audio, no model)
        -> the part of x5_same_songs_results.md between its two "tables" marks

EVALUATION ONLY. Nothing is fitted or tuned here, no threshold moves, and no audio or trained number is written:
the sheet holds clip ids, keys and the reader's probability for its likeliest key.

FIXED BEFORE ANY SCORE WAS LOOKED AT (Dec 4, 2026):
  The clips. The MTG clips with a plain major or minor label and an Apple reading in x_clips_mtg_key.tsv (1,270).
  Right. Home note and mode both match the label, as in letter X4.
  The main measure. On the clips where the learned reader shows a key (its likeliest key's probability is at least
    0.5, as shipped): the share Deckie has right and the share Apple has right on those same clips, the difference,
    the clips only Deckie has right and only Apple has right, an exact two-sided sign test (McNemar) on those, and a
    95 percent interval for the difference: paired bootstrap (clips drawn with replacement, both readers' answers
    kept together), 10,000 draws, numpy's default_rng seeded with SEED below, the 2.5th and 97.5th percentiles.
  The mix measure. On those same clips each reader's wrong keys sorted into: the right home note with the wrong mode
    (the error that harms a mix), the relative major or minor, a fifth away, other.
  Secondary tables. Apple and Deckie's likeliest key on the clips Deckie does not show (home note only, and not sure);
    the main measure on the major-labelled and the minor-labelled clips; the main measure at 0.6, 0.7, 0.8 and 0.9.
  The check before the comparison. The run must reproduce letter X4's shipped figures on these clips within 0.2:
    a key shown on 73.1 percent, shown keys right 69.9, every song given a key 60.9 (59.8 major, 61.4 minor)."""
import os, sys, csv, struct, hashlib, subprocess
from collections import Counter
import numpy as np
import kt

SEED = 20261204
DRAWS = 10000
THRESHOLD = 0.5                      # LearnedKey.keyThreshold, as shipped; read here, never changed
MODEL_SHA256 = "2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d"
X4 = (("a key shown, percent of songs", 73.1), ("shown keys right", 69.9), ("every song given a key: exact", 60.9),
      ("the same, major-labelled", 59.8), ("the same, minor-labelled", 61.4))
TOLERANCE = 0.2
CLIPS = os.path.join(kt.HERE, "x_clips_mtg_key.tsv")
SHEET = os.path.join(kt.HERE, "x5_same_songs.tsv")
RESULTS = os.path.join(kt.HERE, "x5_same_songs_results.md")
BEGIN, END = "<!-- tables: written by kt_x5.py tables; begin -->", "<!-- tables: end -->"
COLUMNS = ["id", "label", "apple", "answer", "shown", "top_key", "probability", "home_probability"]

def the_clips():
    """id, label, Apple's key for the clips fixed above, in the sheet's order."""
    out = []
    for r in csv.DictReader(open(CLIPS), delimiter="\t"):
        if kt.key_of(r["key"]) is not None and kt.key_of(r["Apple"]) is not None: out.append((r["id"], r["key"], r["Apple"]))
    return out

# ------------------------------------------------------------------------------------------------ the run
_tool = None
def _start(tool, model):
    global _tool
    _tool = subprocess.Popen([tool, "--learned", model], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

def _read(item):
    """One clip: decoded to mono 44.1 kHz as kt_x4.py's parity run does (key_parity.load44), piped to the Swift reader."""
    cid, path = item
    import soundfile as sf
    y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
    if sr != 44100:
        import soxr
        y = soxr.resample(y, sr, 44100, quality="HQ").astype(np.float32)
    _tool.stdin.write(struct.pack("<q", len(y))); _tool.stdin.write(y.astype("<f4").tobytes()); _tool.stdin.flush()
    got = _tool.stdout.readline().decode().rstrip("\n").split("\t")
    return cid, got, sr, len(y)

def main_run(folder, tool, model, jobs):
    digest = hashlib.sha256(open(model, "rb").read()).hexdigest()
    if digest != MODEL_SHA256: sys.exit(f"the model's file is not the published one: SHA-256 {digest}")
    clips = the_clips(); files = kt.audio_files(folder); missing = [c[0] for c in clips if c[0] not in files]
    if missing: sys.exit(f"{len(missing)} clips have no audio in {folder}: {missing[:5]}")
    from multiprocessing import Pool
    got = {}; rates = Counter(); secs = []
    with Pool(jobs, initializer=_start, initargs=(tool, model)) as pool:
        for n, (cid, fields, sr, length) in enumerate(pool.imap_unordered(_read, [(c[0], files[c[0]]) for c in clips], chunksize=4), 1):
            got[cid] = fields; rates[sr] += 1; secs.append(length / 44100)
            if n % 100 == 0: print(n, flush=True)
    rows = []; odd = []
    for cid, label, apple in clips:
        f = got[cid]
        if len(f) != 26 or f[0] not in ("key", "home", "none"): sys.exit(f"clip {cid}: the reader's line is not an answer: {f[:3]}")
        p = np.array([float(x) for x in f[2:]]); best = int(f[1]); ph = p[:12] + p[12:]; home = int(ph.argmax())
        # the answer is the Swift reader's own; the printed probabilities (six decimals) must tell the same story
        mine = "key" if p[best] >= THRESHOLD else "home" if ph.max() >= 0.5 else "none"
        if mine != f[0] or best != int(p.argmax()): odd.append(cid)
        shown = kt.key_name(best) if f[0] == "key" else kt.NOTE[home] if f[0] == "home" else ""
        rows.append([cid, label, apple, f[0], shown, kt.key_name(best), f"{p[best]:.6f}", f"{ph[best % 12] if f[0] == 'key' else ph[home]:.6f}"])
    with open(SHEET, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(COLUMNS); w.writerows(rows)
    print(f"clips read {len(rows)}; sample rates {dict(rates)}; length median {np.median(secs):.1f} s, shortest {min(secs):.1f} s, longest {max(secs):.1f} s; "
          f"answers {dict(Counter(r[3] for r in rows))}; clips whose printed probabilities sit on the other side of a threshold from the reader's answer: {odd}")
    print(f"model SHA-256 {digest}; wrote {os.path.basename(SHEET)}")
    ok, lines = check(load()); print("\n".join(lines)); sys.exit(0 if ok else 1)

# ------------------------------------------------------------------------------------------------ the tables
def load():
    """The sheet joined to the clip table, as arrays. The label and Apple's key are read from x_clips_mtg_key.tsv."""
    clips = {c[0]: c for c in the_clips()}; rows = list(csv.DictReader(open(SHEET), delimiter="\t"))
    if [r["id"] for r in rows] != list(clips): sys.exit("the sheet's clips are not the fixed clips, in order")
    for r in rows:
        if (r["label"], r["apple"]) != clips[r["id"]][1:]: sys.exit(f"clip {r['id']}: the sheet's label or Apple key differs from x_clips_mtg_key.tsv")
    D = {"y": np.array([kt.key_of(r["label"]) for r in rows]), "apple": np.array([kt.key_of(r["apple"]) for r in rows]),
         "top": np.array([kt.key_of(r["top_key"]) for r in rows]), "p": np.array([float(r["probability"]) for r in rows]),
         "answer": np.array([r["answer"] for r in rows])}
    if not ((D["answer"] == "key") == (D["p"] >= THRESHOLD)).all(): sys.exit("an answer and its probability disagree about the threshold")
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")

def x4_figures(D):
    y, top, shown = D["y"], D["top"], D["answer"] == "key"; ok = top == y; ma = y < 12
    return [pct(shown.sum(), len(y)), pct(ok[shown].sum(), shown.sum()), pct(ok.sum(), len(y)), pct(ok[ma].sum(), ma.sum()), pct(ok[~ma].sum(), (~ma).sum())]

def check(D):
    got = x4_figures(D); ok = True
    lines = ["| On these clips | Letter X4 | This run | Difference |", "|---|---:|---:|---:|"]
    for (name, want), g in zip(X4, got):
        lines.append(f"| {name} | {want:.1f} | {g:.1f} | {g - want:+.2f} |"); ok = ok and abs(g - want) <= TOLERANCE
    lines.append("")
    lines.append(f"Every figure is within {TOLERANCE} of letter X4's." if ok else f"A FIGURE DIFFERS FROM LETTER X4 BY MORE THAN {TOLERANCE}: THE COMPARISON IS NOT TO BE READ.")
    return ok, lines

def compare(d_ok, a_ok):
    """Deckie's and Apple's right-or-wrong on the same clips -> n, both rates, the difference, the clips only one has
    right, the exact sign test, and the paired bootstrap's 95 percent interval for the difference (points)."""
    d_ok = np.asarray(d_ok, bool); a_ok = np.asarray(a_ok, bool); n = len(d_ok)
    only_d = int((d_ok & ~a_ok).sum()); only_a = int((a_ok & ~d_ok).sum())
    rng = np.random.default_rng(SEED); diff = d_ok.astype(np.int8) - a_ok.astype(np.int8)
    draws = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(DRAWS)]) * 100
    lo, hi = np.percentile(draws, [2.5, 97.5])
    return {"n": n, "deckie": pct(d_ok.sum(), n), "apple": pct(a_ok.sum(), n), "diff": pct(d_ok.sum(), n) - pct(a_ok.sum(), n), "both": int((d_ok & a_ok).sum()),
            "neither": int((~d_ok & ~a_ok).sum()), "only_d": only_d, "only_a": only_a, "p": kt.sign_p(only_d, only_a), "lo": float(lo), "hi": float(hi)}

def p_text(p): return "under 0.0001" if p < 0.0001 else f"{p:.4f}" if p < 0.01 else f"{p:.3f}"

HEAD = ("| {what} | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |\n"
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|")
def signed(x):
    s = f"{x:+.1f}"; return "0.0" if s in ("+0.0", "-0.0") else s
def row(name, c):
    return (f"| {name} | {c['n']:,} | {c['deckie']:.1f} | {c['apple']:.1f} | {signed(c['diff'])} | {signed(c['lo'])} to {signed(c['hi'])} | {c['only_d']} | {c['only_a']} | {p_text(c['p'])} |")

KINDS = (("exact", "right"), ("parallel", "right home note, wrong mode (the error that harms a mix)"), ("relative", "the relative major or minor"),
         ("fifth", "a fifth away"), ("other", "other"))

def tables(D):
    y, apple, top, p = D["y"], D["apple"], D["top"], D["p"]; d_ok = top == y; a_ok = apple == y; n = len(y); out = []
    shown = D["answer"] == "key"; home = D["answer"] == "home"; none = D["answer"] == "none"
    out += [f"Clips: {n:,} (major-labelled {int((y < 12).sum())}, minor-labelled {int((y >= 12).sum())}). The learned reader shows a key on {int(shown.sum())}, "
            f"the home note only on {int(home.sum())}, and is not sure on {int(none.sum())}. Intervals: paired bootstrap, {DRAWS:,} draws, seed {SEED}.", ""]
    out += ["### The check before the comparison", ""] + check(D)[1] + [""]

    main = compare(d_ok[shown], a_ok[shown])
    out += ["### The main measure: the keys Deckie shows, against Apple's keys on the same clips", "", HEAD.format(what="Clips where Deckie shows a key"),
            row("At 0.5, as shipped", main), "",
            f"Of the {main['n']} clips, both readers have {main['both']} right and neither has {main['neither']}; Deckie alone has {main['only_d']} and Apple alone {main['only_a']}.", ""]

    out += ["### The mix measure: what each reader's keys are, on those same clips", "",
            "| The reader's key is | Deckie: clips | percent of the clips | percent of its wrong keys | Apple: clips | percent of the clips | percent of its wrong keys |", "|---|---:|---:|---:|---:|---:|---:|"]
    m = int(shown.sum()); cd = Counter(kt.relation(int(a), int(b)) for a, b in zip(top[shown], y[shown])); ca = Counter(kt.relation(int(a), int(b)) for a, b in zip(apple[shown], y[shown]))
    wd, wa = m - cd["exact"], m - ca["exact"]
    for k, name in KINDS:
        share = (lambda c, w: "" if k == "exact" else f"{pct(c[k], w):.1f}")
        out.append(f"| {name} | {cd[k]} | {pct(cd[k], m):.1f} | {share(cd, wd)} | {ca[k]} | {pct(ca[k], m):.1f} | {share(ca, wa)} |")
    out.append(f"| all wrong keys | {wd} | {pct(wd, m):.1f} | 100.0 | {wa} | {pct(wa, m):.1f} | 100.0 |")
    out.append("")

    out += ["### Secondary: the clips where Deckie does not show a key", "",
            "Deckie shows no key on these clips. \"Deckie's likeliest key\" is the key it would have named had it been made to name one.", "",
            HEAD.format(what="Deckie's answer").replace("Deckie right, percent", "Deckie's likeliest key right, percent"),
            row("Home note only", compare(d_ok[home], a_ok[home])), row("Not sure", compare(d_ok[none], a_ok[none])),
            row("Both together", compare(d_ok[~shown], a_ok[~shown])), row(f"All {n:,} clips, every song given a key (letter X4's 60.9 against 65.2)", compare(d_ok, a_ok)), ""]
    wl = lambda ok: "{:.1f} to {:.1f}".format(*kt.wilson(int(ok.sum()), len(ok)))
    out += ["Each rate's own 95 percent interval (Wilson): " + "; ".join(
        f"{nm}: Deckie's likeliest key {wl(d_ok[s])}, Apple {wl(a_ok[s])}" for nm, s in (("home note only", home), ("not sure", none))) + ".", ""]

    out += ["### Secondary: the main measure by the label's mode", "", HEAD.format(what="Clips where Deckie shows a key"),
            row("Major-labelled", compare(d_ok[shown & (y < 12)], a_ok[shown & (y < 12)])), row("Minor-labelled", compare(d_ok[shown & (y >= 12)], a_ok[shown & (y >= 12)])), ""]
    out += [f"Deckie shows a key on {pct((shown & (y < 12)).sum(), (y < 12).sum()):.1f} percent of the major-labelled clips and on {pct((shown & (y >= 12)).sum(), (y >= 12).sum()):.1f} percent of the minor-labelled ones.", ""]

    out += ["### Secondary: the main measure at higher thresholds", "",
            "The shipped threshold is 0.5 and is not changed; these rows only ask what the same comparison reads on the clips Deckie is surer of.", "",
            HEAD.format(what="Clips where Deckie's probability is at least").replace("| Clips |", "| Clips | Percent of all clips |")]
    for t in (0.5, 0.6, 0.7, 0.8, 0.9):
        s = p >= t; c = compare(d_ok[s], a_ok[s]); r = row(f"{t:.1f}" + (" (as shipped)" if t == THRESHOLD else ""), c).split(" | ")
        out.append(" | ".join(r[:2] + [f"{pct(s.sum(), n):.1f}"] + r[2:]))
    return out

def main_tables():
    D = load(); ok, _ = check(D); body = "\n".join([BEGIN, ""] + tables(D) + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# The learned key reader against Apple on the same songs (MTG)\n\n" + BEGIN + "\n" + END + "\n"
    if BEGIN not in text or END not in text: sys.exit(f"{os.path.basename(RESULTS)} has lost its two tables marks")
    a, b = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a] + body + text[b:]); print(body)
    if not ok: sys.exit(1)

if __name__ == "__main__":
    a = sys.argv
    if len(a) >= 5 and a[1] == "run": main_run(a[2], a[3], a[4], int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif len(a) == 2 and a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
