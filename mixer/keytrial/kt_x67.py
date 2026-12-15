#!/usr/bin/env python3
"""Key look X67: can Deckie's fifth mistakes be spotted, and can open chord sheets of chart songs tell home from
its fifth? A look on the public test sets: no verdict, nothing trained, nothing that ships changes, and no audio,
data or tables of numbers are committed.

WHY. X66: more than half of the gap to Apple on the owner's library is keys a fifth away. Two questions from the
owner. (1) Chord sheets of chart songs with the home note set by experts are open text, no recordings needed
(McGill Billboard, CC0, 890 sheets; the Rock Corpus, CC BY 4.0, 200 songs; both read here from the ChoCo
collection on GitHub): can what they say about where home sits be used directly? (2) Can a likely fifth mistake
be detected and its key not shown?

WHAT IS DONE. (1) From the sheets, how much of a song each chord takes, counted from the home note (major-home
and minor-home songs apart). From Deckie's own spectrogram of each clip, a chroma, the chord heard each second
(24 triads by plain templates), and the bass notes. A theory reader scores each of the 24 keys by how well the
chords and bass heard fit the sheets' counts for that home. It is scored alone, added to Deckie's scores, as a
referee between Deckie's key and its two fifth neighbours, and as a second opinion for which keys to show.
(2) From Deckie's own probabilities: how sure it is on its fifth mistakes, and rules that hide a key when the
two fifth-neighbour keys hold much of the probability, at the share of keys the shipped rule shows.
Deckie here is the control (X34's four round-1 models read together), on MTG, GiantSteps Key, GTZAN and F.

  python -I kt_x67.py stats     the chord sheets -> $DECKIE_KT_CACHE/theory_stats.npz (sheets under $DECKIE_KT_DATA/choco/repo)
  python kt_x67.py feats        chords, bass and chroma heard in each clip -> $DECKIE_KT_CACHE/theory_feats.npz
  python kt_x67.py tables       -> x67_theory_reader_look.md
"""
import os, sys, json, glob, re, collections
import numpy as np
DATA = os.environ.get("DECKIE_KT_DATA", ""); CACHE = os.environ.get("DECKIE_KT_CACHE", ""); HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = os.path.join(DATA, "choco", "repo", "partitions")

# ---- the chord sheets -------------------------------------------------------------------------------------
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}; ROM = {"i": 0, "ii": 2, "iii": 4, "iv": 5, "v": 7, "vi": 9, "vii": 11}
def pc_of(name):
    v = PC[name[0].upper()]
    for ch in name[1:]: v += 1 if ch == "#" else -1 if ch == "b" else 0
    return v % 12
def harte(v):
    """'A:min7/b3' -> (root, 0 major or 1 minor) or None."""
    if v in ("N", "X") or not v: return None
    root, _, q = v.partition(":"); root = root.split("/")[0]; q = q.split("/")[0]
    try: r = pc_of(root)
    except Exception: return None
    return (r, 1) if q.startswith(("min", "dim", "hdim")) or re.match(r"^\(1,b3", q) else (r, 0)
def roman(v):
    """'F:bVII7' -> (root counted from home, 0 major or 1 minor) or None."""
    if ":" not in v: return None
    m = re.match(r"^([b#]*)([ivIV]+)", v.split(":", 1)[1].split("/")[0])
    if not m or m.group(2).lower() not in ROM: return None
    return (ROM[m.group(2).lower()] + m.group(1).count("#") - m.group(1).count("b")) % 12, 0 if m.group(2).isupper() else 1
def main_stats():
    songs = []                                             # per sheet: time on each chord, index quality * 12 + root counted from home
    for f in sorted(glob.glob(os.path.join(SHEETS, "billboard", "choco", "jams", "*.jams"))):
        j = json.load(open(f)); ch = [a for a in j["annotations"] if a["namespace"] == "chord"]; ky = [a for a in j["annotations"] if a["namespace"] == "key_mode"]
        if not ch or not ky: continue
        keys = [(k["time"], k["time"] + k["duration"], k["value"]) for k in ky[0]["data"]]; v = np.zeros(24)
        for o in ch[0]["data"]:
            c = harte(o["value"]); t = [k for a, b, k in keys if a <= o["time"] < b]
            if c is None or not t: continue
            try: v[c[1] * 12 + (c[0] - pc_of(t[0].split(":")[0])) % 12] += o["duration"]
            except Exception: continue
        if v.sum() > 0: songs.append(("billboard", v))
    for f in sorted(glob.glob(os.path.join(SHEETS, "rock-corpus", "choco", "jams", "*.jams"))):
        for a in [a for a in json.load(open(f))["annotations"] if a["namespace"] == "chord_roman"][:1]:
            v = np.zeros(24)
            for o in a["data"]:
                c = roman(o["value"])
                if c is not None: v[c[1] * 12 + c[0]] += float(o["duration"])
            if v.sum() > 0: songs.append(("rock", v))
    V = np.array([v / v.sum() for _, v in songs]); minor = V[:, 12] > V[:, 0]; print(len(V), "sheets", collections.Counter(s for s, _ in songs), "; minor-home", int(minor.sum()))
    np.savez(os.path.join(CACHE, "theory_stats.npz"), V=V, minor=minor)

# ---- what is heard in a clip ------------------------------------------------------------------------------
NB = 148; _j = np.arange(NB); FOLD = np.zeros((NB, 12), np.float32)
for _b in _j:                                                # bin 0 is D (36.7 Hz), two bins to the semitone; odd bins sit between two notes
    _lo = _b // 2; _fr = _b / 2.0 - _lo; FOLD[_b, (2 + _lo) % 12] += 1 - _fr; FOLD[_b, (3 + _lo) % 12] += _fr
BASS = (_j < 62).astype(np.float32)[:, None] * FOLD; MID = ((_j >= 48) & (_j < 140)).astype(np.float32)[:, None] * FOLD   # under about 220 Hz; about 147 Hz to 2 kHz
def _note(p):
    v = np.zeros(12)
    for w, d in zip((1.0, 0.6, 0.36, 0.22, 0.13, 0.08), (0, 0, 7, 0, 4, 7)): v[(p + d) % 12] += w            # a note and its overtones
    return v
TPL = np.array([_note(r) + _note(r + 4 - q) + _note(r + 7) for q in (0, 1) for r in range(12)]); TPL = TPL - TPL.mean(1, keepdims=True); TPL /= np.linalg.norm(TPL, axis=1, keepdims=True)
def heard(L):
    """-> 36 numbers: the share of time on each of 24 triads, then the share of time each note is the bass."""
    M = np.expm1(L.astype(np.float32)); k = np.ones(5) / 5; sm = lambda A: np.stack([np.convolve(A[:, i], k, mode="same") for i in range(12)], 1)   # one second
    Cs = sm(M @ MID); Z = Cs - Cs.mean(1, keepdims=True); R = (Z / (np.linalg.norm(Z, axis=1, keepdims=True) + 1e-9)) @ TPL.T
    w = Cs.sum(1); w = w / (w.max() + 1e-9); hist = np.bincount(R.argmax(1), weights=w * (R.max(1) > 0.3), minlength=24)
    bs = sm(M @ BASS); bw = bs.sum(1); bass = np.bincount(bs.argmax(1), weights=bw / (bw.max() + 1e-9), minlength=12)
    return np.concatenate([hist / (hist.sum() + 1e-9), bass / (bass.sum() + 1e-9)]).astype(np.float32)
def _one(p): return heard(np.load(p)["L"])
def main_feats():
    from multiprocessing import Pool
    import kt_x34 as X, kt_x35 as X35
    jobs = {"F": [X35.feat(s["id"]) for s in X35.have()]}; out = {}
    for name in ("gtzan", "gs", "mtg"): jobs[name] = [os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", str(i) + ".npz") for i in X.outside(name)[0]]
    with Pool(4) as p:
        for name, paths in jobs.items(): out[name] = np.array(p.map(_one, paths, chunksize=32)); print(name, out[name].shape, flush=True)
    np.savez(os.path.join(CACHE, "theory_feats.npz"), **out)

# ---- the tables -------------------------------------------------------------------------------------------
KINDS = ("right", "a fifth away", "the relative key", "the other mode", "other")
def kind(a, y):
    d = (a % 12 - y % 12) % 12; same = (a // 12) == (y // 12)
    return np.where(a == y, 0, np.where(same & np.isin(d, (5, 7)), 1, np.where(~same & (((y < 12) & (d == 9)) | ((y >= 12) & (d == 3))), 2, np.where(~same & (d == 0), 3, 4))))
def theory_scores(f, V, minor, eps=0.003):
    P = [V[~minor].mean(0) + eps, V[minor].mean(0) + eps]; P = [p / p.sum() for p in P]; S = np.zeros((len(f), 24))
    for m in (0, 1):
        for h in range(12):
            idx = np.array([q * 12 + (r - h) % 12 for q in (0, 1) for r in range(12)])
            S[:, m * 12 + h] = f[:, :24] @ np.log(P[m][idx]) + f[:, 24:36] @ np.log((P[m][:12] + P[m][12:])[(np.arange(12) - h) % 12])
    return S
def deckie():
    """The control's log-probabilities (lean and temperature as shipped) and the labels, per set."""
    import kt_x34 as X, kt_x35 as X35, kt_x4 as X4
    R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); ln = np.zeros(24); ln[12:] = X.lean_of(1)
    va, yv = X.validation(); T = X4.temperature(X.lsm(np.mean([R34[f"r1_{s}/va"] for s in X.ORDER], axis=0)) + ln, yv, X4.lean_weights(yv, X.share()))
    raw = {"F": np.mean([R37[f"C{s}/F"] for s in X.ORDER], axis=0)}; y = {"F": np.array([s["y"] for s in X35.have()])}
    for n in ("gtzan", "gs", "mtg"): raw[n] = np.mean([R34[f"r1_{s}/{n}"] for s in X.ORDER], axis=0); y[n] = np.asarray(X.outside(n)[1])
    return {n: X.lsm((X.lsm(raw[n]) + ln) / T) for n in raw}, y
def main_tables():
    Z, Y = deckie(); TF = np.load(os.path.join(CACHE, "theory_feats.npz")); ST = np.load(os.path.join(CACHE, "theory_stats.npz")); V, minor = ST["V"], ST["minor"]
    sets = (("gtzan", "GTZAN"), ("F", "F"), ("gs", "GiantSteps Key"), ("mtg", "MTG")); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lines = []; say = lines.append
    zs = lambda s: (s - s.mean(1, keepdims=True)) / (s.std(1, keepdims=True) + 1e-9); nm = ["I", "bII", "II", "bIII", "III", "IV", "#IV", "V", "bVI", "VI", "bVII", "VII"]
    say("# Key look X67: results (written by kt_x67.py tables; a look, no verdict)\n")
    for lab, m in (("major-home", ~minor), ("minor-home", minor)):
        p = V[m].mean(0); say(f"The {int(m.sum())} {lab} chord sheets, share of the song on each chord: " + ", ".join(f"{nm[i % 12] if i < 12 else nm[i % 12].lower()} {100 * p[i]:.1f}" for i in np.argsort(-p)[:8]) + ".")
    say("\n## 1. The theory reader (chords and bass heard, scored by the sheets' counts)\n\n| set | reader | right | home note right | a fifth away | the relative key |\n|---|---|---:|---:|---:|---:|")
    S = {n: theory_scores(TF[n], V, minor) for n, _ in sets}
    for n, title in sets:
        y = Y[n]; a = Z[n].argmax(1); i = np.arange(len(y)); m, h = a // 12, a % 12; cand = np.stack([a, 12 * m + (h + 7) % 12, 12 * m + (h + 5) % 12], 1)
        ref = cand[i, (Z[n][i[:, None], cand] + 0.8 * zs(S[n])[i[:, None], cand]).argmax(1)]
        for lab, k in (("Deckie", a), ("the theory reader alone", S[n].argmax(1)), ("Deckie with the theory score added (weight 0.2)", (Z[n] + 0.2 * zs(S[n])).argmax(1)), ("Deckie, the theory reader choosing among its key and the two fifths", ref)):
            kk = kind(k, y); say(f"| {title} ({len(y)}) | {lab} | {pc(kk == 0)} | {pc(k % 12 == y % 12)} | {pc(kk == 1)} | {pc(kk == 2)} |")
    say("\n## 2. Which keys to show, at the share the shipped rule shows (0.5 and above)\n\n| set | shown, percent | rule | right | a fifth away | the relative key | other mistakes |\n|---|---:|---|---:|---:|---:|---:|")
    for n, title in sets:
        P = np.exp(Z[n]); y = Y[n]; a = P.argmax(1); top = P.max(1); k = kind(a, y); N = len(y); i = np.arange(N); m, h = a // 12, a % 12
        fif = P[i, 12 * m + (h + 7) % 12] + P[i, 12 * m + (h + 5) % 12]; K = int((top >= 0.5).sum()); ag = a % 12 == S[n].argmax(1) % 12
        def first(score): s = np.zeros(N, bool); s[np.argsort(-score, kind="stable")[:K]] = True; return s
        for lab, s in (("the shipped rule (the surest)", top >= 0.5), ("least probability on the two fifth neighbours", first(-fif)), ("top probability minus the fifth neighbours'", first(top - fif)),
                       ("where the theory reader gives the same home note first, then the surest", first(top + 2.0 * ag))):
            say(f"| {title} | {pc(top >= 0.5)} | {lab} | {pc(k[s] == 0)} | {pc(k[s] == 1)} | {pc(k[s] == 2)} | {pc(k[s] >= 3)} |")
        f5 = k == 1; say(f"| {title} | | (of all its fifth mistakes the shipped rule shows {pc((top >= 0.5)[f5])} percent; median probability on fifth mistakes {np.median(top[f5]):.2f}, on right keys {np.median(top[k == 0]):.2f}; the theory reader gives Deckie's home note on {pc(ag)} percent of clips and Deckie is right on {pc(k[ag] == 0)} of those) | | | | |")
    print("\n".join(lines)); open(os.path.join(HERE, "x67_theory_reader_look.md"), "w").write("\n".join(lines) + "\n")

if __name__ == "__main__":
    a = sys.argv[1:2]
    if a == ["stats"]: main_stats()
    elif a == ["feats"]: main_feats()
    elif a == ["tables"]: main_tables()
    else: print(__doc__)
