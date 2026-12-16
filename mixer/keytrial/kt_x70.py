#!/usr/bin/env python3
"""Key trial X70: a stricter cut-off, so that four in five of the keys Deckie shows are right. A change to which
keys are shown, nothing trained. Evaluation only; nothing that ships changes here. Plan written before any fresh
song or library song is scored at the cut-off.

WHY. With a key on every song Deckie is right on about two in three. X68 found that its surest keys are four in
five right on the public sets and on the owner's library, but read the shares off the same songs it scored. A
rule needs its cut-off fixed elsewhere first.

THE RULE, fixed here. A key is shown when the reader's probability for it is at or above a cut-off; the cut-off
is the lowest, in steps of 0.01 from the shipped 0.50, at which the keys shown on the 2,711 development clips
(GTZAN, GiantSteps Key and MTG, first labels) are at least 80 percent right. That gives 0.71 for the shipped
file (48.7 percent of those clips shown, 80.1 right) and 0.69 for the control's four models (55.0 shown, 80.1
right); `python kt_x70.py dev` prints both.

THE TEST, fixed here. (1) F, the 4,659 fresh Free Music Archive songs, by the corrected sheet the field now uses
(FMAKv2), each reader at its cut-off: of the keys shown the percent right, 95 percent interval by bootstrap
over songs (10,000 draws): ABOVE 80 if the interval is above it, AT if 80 is inside, BELOW if the interval is
under it. (2) On the songs Apple read, the keys shown against all of Apple's keys: AHEAD, LEVEL or BEHIND by the
interval. (3) The same two for the shipped file on the owner's library (X30's strict full-key songs), run once
on the owner's Mac from the private sheets, no audio read. Beside them: the share of songs shown, by the first
labels, Apple on the same songs, keys a fifth away among the keys shown. Known before this plan and said here:
X68 already showed the shipped file's surest 60 and 70 percent on the library (81.0 and 80.0 percent right) and
the control's on F (81.0 and 77.8); the cut-off was not chosen on either.

  python kt_x70.py dev        the cut-offs, from the development clips
  python kt_x70.py tables     F -> x70_cutoff_results.md
  python kt_x70.py own        on the owner's Mac -> x70_own_library_results.md (totals only)
  python kt_x70.py selftest
"""
import os, sys, csv, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CUT = {"S": 0.71, "EC": 0.69}; SEED, DRAWS = 20261216, 10000
NAMES = {"S": "the shipped file", "EC": "the control's four models"}

def fifth(a, y): return ((a // 12) == (y // 12)) & np.isin((a % 12 - y % 12) % 12, (5, 7))
def rows(name, P, y, ap, cut):
    """One reader on one set of songs: (table row, interval of right among shown, shown minus all of Apple's keys)."""
    a = P.argmax(1); top = P.max(1); s = top >= cut - 1e-9; ok = a == y; n = len(y); rng = np.random.default_rng(SEED); J = rng.integers(0, n, (DRAWS, n)); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""
    hit = (ok & s).astype(float); f = s.astype(float); m = ap >= 0; aok = ((ap == y) & m).astype(float); fm = m.astype(float); hm = (ok & s & m).astype(float); sm = (s & m).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = hit[J].sum(1) / f[J].sum(1); d = hm[J].sum(1) / sm[J].sum(1) - aok[J].sum(1) / fm[J].sum(1)
    b = b[np.isfinite(b)]; d = d[np.isfinite(d)]; iv = (100 * hit.sum() / f.sum(), 100 * np.percentile(b, 2.5), 100 * np.percentile(b, 97.5))
    dv = (100 * (hm.sum() / sm.sum() - aok.sum() / fm.sum()), 100 * np.percentile(d, 2.5), 100 * np.percentile(d, 97.5))
    word = "ABOVE 80" if iv[1] > 80 else "BELOW 80" if iv[2] < 80 else "AT 80"; vs = "AHEAD" if dv[1] > 0 else "BEHIND" if dv[2] < 0 else "LEVEL"
    row = (f"| {name} | {cut:.2f} | {pc(s)} | {iv[0]:.1f} | {iv[1]:.1f} to {iv[2]:.1f} | {word} | {pc(ok)} | {pc((ap == y)[m])} | {pc((ap == y)[s & m])} | {dv[0]:+.1f} ({dv[1]:+.1f} to {dv[2]:+.1f}) | {vs} | {pc(fifth(a, y)[s])} |")
    return row, word, vs
HEAD = ["| reader | cut-off | songs shown, percent | of them right | interval | against 80 | right on every song | all of Apple's keys right | Apple on the songs shown | keys shown minus all of Apple's keys | against Apple | a fifth away among the keys shown |", "|---|---:|---:|---:|---|---|---:|---:|---:|---|---|---:|"]

def public():
    """-> {reader: {set: probabilities}}, labels, Apple's keys; the development sets and F."""
    import kt, kt_x34 as X, kt_x35 as X35, kt_x4 as X4, kt_x10 as X10, kt_x63 as K63
    R34 = np.load(os.path.join(X.CACHE, "x34_read.npz")); R35 = np.load(os.path.join(X.CACHE, "x35_read.npz")); R37 = np.load(os.path.join(X.CACHE, "x37_read.npz")); _, lean_s, T_s = X10.published()
    va, yv = X.validation(); ln = np.concatenate([np.zeros(12), np.full(12, X.lean_of(1))]); ec = lambda raw: X.lsm(np.mean(raw, axis=0)) + ln
    T = X4.temperature(ec([R34[f"r1_{s}/va"] for s in X.ORDER]), yv, X4.lean_weights(yv, X.share())); F = X35.have(); v2 = K63.fmakv2(); P = {"S": {}, "EC": {}}; y = {}; ap = {}
    def named(v):
        try: q = kt.key_of(v) if v else None
        except Exception: q = None
        return -1 if q is None else q
    for n in ("gtzan", "gs", "mtg"):
        P["S"][n] = np.array([X4.shipped_probs(r, lean_s, T_s) for r in R34[f"S/{n}"]]); P["EC"][n] = np.exp(X.lsm(ec([R34[f"r1_{s}/{n}"] for s in X.ORDER]) / T))
        y[n] = np.asarray(X.outside(n)[1]); ap[n] = np.array([-1 if q is None else q for q in X.outside(n)[2]])
    P["S"]["F"] = np.array([X4.shipped_probs(r, lean_s, T_s) for r in R35["S"]]); P["EC"]["F"] = np.exp(X.lsm(ec([R37[f"C{s}/F"] for s in X.ORDER]) / T))
    apf = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(HERE, "x36_clips_fmak.tsv")), delimiter="\t")}
    y["F"] = np.array([v2[str(s["id"])] for s in F]); y["F1"] = np.array([s["y"] for s in F]); ap["F"] = np.array([named(apf.get(str(s["id"]), "")) for s in F])
    return P, y, ap
def main_dev():
    P, y, ap = public(); Y = np.concatenate([y[n] for n in ("gtzan", "gs", "mtg")])
    for r in CUT:
        Q = np.concatenate([P[r][n] for n in ("gtzan", "gs", "mtg")]); a = Q.argmax(1); top = Q.max(1)
        c = next(c for c in np.arange(0.50, 1.0, 0.01) if np.mean((a == Y)[top >= c - 1e-9]) >= 0.80)
        print(f"{NAMES[r]}: the lowest cut-off with 80 percent right on the {len(Y)} development clips is {c:.2f} ({100 * np.mean(top >= c - 1e-9):.1f} percent shown, {100 * np.mean((a == Y)[top >= c - 1e-9]):.1f} right); fixed in this file: {CUT[r]:.2f}")
def main_tables():
    P, y, ap = public(); lines = ["# Key trial X70: results on F (written by kt_x70.py tables)", "", f"F, {len(y['F'])} songs, corrected sheet; Apple read {int((ap['F'] >= 0).sum())} of them.", ""] + HEAD; words = []
    for r in CUT: row, w, v = rows(NAMES[r], P[r]["F"], y["F"], ap["F"], CUT[r]); lines.append(row); words.append(f"{NAMES[r]}: {w}, {v} of Apple")
    lines += ["", "By the first labels:", ""] + HEAD + [rows(NAMES[r], P[r]["F"], y["F1"], ap["F"], CUT[r])[0] for r in CUT]
    lines += ["", "At the shipped cut-off of 0.50, corrected sheet:", ""] + HEAD + [rows(NAMES[r], P[r]["F"], y["F"], ap["F"], 0.5)[0] for r in CUT]
    lines += ["", "**Verdicts by the plan (F, corrected sheet): " + "; ".join(words) + ".**"]
    print("\n".join(lines)); open(os.path.join(HERE, "x70_cutoff_results.md"), "w").write("\n".join(lines) + "\n")
def main_own():
    import kt_x30 as X30
    own = X30.own(); deckie = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(own, "deckie.tsv")), delimiter="\t")}
    apple = {r["song"]: r["apple"] for r in csv.DictReader(open(os.path.join(own, "apple.tsv")), delimiter="\t")}; style = json.load(open(os.path.join(own, "style.json")))
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs()]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}
    lines = ["# Key trial X70: results on the owner's library (written by kt_x70.py own on the owner's Mac; totals only)", ""]; verdict = None
    for title, sel in (("A. All the strict full-key songs (the measure)", songs), ("B. The songs with a label other than Hooktheory's", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        D = X30.table_data(sel, deckie, apple, style); full = D["kind"] == "key"; yy, Pp, aa = D["y"][full], D["P"]["shipped"][full], D["apple"][full]
        row, w, v = rows(NAMES["S"], Pp, yy, aa, CUT["S"]); lines += [f"## {title}", "", f"{len(yy)} songs.", ""] + HEAD + [row, rows(NAMES["S"] + ", at the shipped cut-off", Pp, yy, aa, 0.5)[0], ""]
        if verdict is None: verdict = (w, v)
    lines.append(f"**Verdicts by the plan (table A, the shipped file at {CUT['S']:.2f}): {verdict[0]}; {verdict[1]} of Apple.**")
    open(os.path.join(HERE, "x70_own_library_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
def selftest():
    rng = np.random.default_rng(2); n = 400; y = rng.integers(0, 24, n); sure = rng.random(n); P = rng.dirichlet(np.ones(24) * 0.2, n)
    hit = rng.random(n) < 0.4 + 0.6 * sure; P[np.arange(n), np.where(hit, y, (y + 7) % 12 + 12 * (y // 12))] += 4 * sure; P /= P.sum(1, keepdims=True); ap = np.where(rng.random(n) < 0.7, y, (y + 12) % 24); ap[:20] = -1
    row, w, v = rows("made", P, y, ap, 0.71); print("\n".join(HEAD + [row])); assert w in ("ABOVE 80", "AT 80", "BELOW 80") and v in ("AHEAD", "LEVEL", "BEHIND")
    a = P.argmax(1); s = P.max(1) >= 0.71; assert abs(float(row.split("|")[4]) - 100 * np.mean((a == y)[s])) < 0.06 and abs(float(row.split("|")[3]) - 100 * s.mean()) < 0.06
    assert rows("made", P, y, ap, 0.0)[0].split("|")[3].strip() == "100.0"
    print("selftest passed")
if __name__ == "__main__":
    a = sys.argv[1:2]
    if a == ["dev"]: main_dev()
    elif a == ["tables"]: main_tables()
    elif a == ["own"]: main_own()
    elif a == ["selftest"]: selftest()
    else: print(__doc__)
