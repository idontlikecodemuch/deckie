#!/usr/bin/env python3
"""Key trial X75: a song's opening as a reason to doubt. A change to which keys are shown, never to which key; nothing
that ships changes here. Plan written before the score below is fitted or any library song is scored with it.

WHY. On F a key that the first 20 seconds also give is right far more often than one they do not (81 against 36
percent), and a sureness score that knows it shows a key on about 73 percent of F's songs at 80 percent right, where
the model's own probability shows 62 (a look, Dec 22). All of that gain is the opening's: the other pieces add nothing.

KNOWN BEFORE, and against it. X63's rule that let the opening choose the key did not carry to the owner's library
(-1.8), and its table there already says that songs whose opening and rest agree (64.9 percent) are right on 77.0
percent, no better than the shipped file's own surest 60 to 70 percent (81.0 and 80.0, X68). What is not known is
whether the opening adds to the probability when the two are weighed together and the key itself is left alone.

THE SCORE, fixed here. The shipped file's key and probability as they are. Doubt = a logistic of three facts: the
log-odds of the shown key, the log-probability the first 20-second piece gives that key, and whether the piece's own
first choice is that key. Fitted once on all of F (corrected sheet), then frozen; `python kt_x75.py fit` prints the
weights and the 5-fold figures and writes them here as WEIGHTS.

THE TEST, fixed here, once, on the owner's Mac, from the private sheets X30 and X63 left there (no audio read, totals
only): X30's strict full-key songs. As many keys are shown as X70's cut-off of 0.71 shows, chosen by the new score
instead of the probability; the percent right among them minus the percent right among X70's, 95 percent interval by
bootstrap over songs (10,000 draws, each side's cut redrawn): HELPS above 0, HARMS below 0, else NOT SHOWN. Beside
it: 50 and 70 percent of songs shown, songs with a label other than Hooktheory's, and Apple on the same songs.

  python kt_x75.py read [--jobs 4]    F's first pieces by the shipped file -> cache/x75_first.npz
  python kt_x75.py fit                the weights and 5-fold figures on F -> x75_opening_doubt_results.md
  python kt_x75.py own                on the owner's Mac -> x75_own_library_results.md (totals only)
  python kt_x75.py selftest
"""
import os, sys, csv, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SEED, DRAWS, CUT = 20261222, 10000, 0.71
WEIGHTS = (0.6261, 0.5420, 0.5190, 0.2235)        # constant, log-odds, opening's log-probability, opening agrees; from `fit`

def facts(P, first):
    """P: (n, 24) whole-song probabilities; first: (n, 24) the first piece's -> (n, 4)."""
    a = P.argmax(1); n = np.arange(len(P)); t = np.clip(P.max(1), 1e-6, 1 - 1e-6)
    return np.c_[np.ones(len(P)), np.log(t / (1 - t)), np.log(np.maximum(first[n, a], 1e-4)), first.argmax(1) == a].astype(float)
def fit(X, ok):
    w = np.zeros(X.shape[1])
    for _ in range(40): m = 1 / (1 + np.exp(-X @ w)); w = w + np.linalg.solve((X * (m * (1 - m))[:, None]).T @ X + 0.1 * np.eye(len(w)), X.T @ (ok - m) - 0.1 * w)
    return w
def surest(s, k): m = np.zeros(len(s), bool); m[np.argsort(-s, kind="stable")[:k]] = True; return m
def compare(ok, prob, score, share):
    """right among the surest share by the score, by the probability, and the difference with its interval."""
    n = len(ok); k = max(int(round(share * n)), 1); f = lambda J: (ok[J][surest(score[J], k)].mean(), ok[J][surest(prob[J], k)].mean()); a, b = f(np.arange(n))
    rng = np.random.default_rng(SEED); d = np.array([(lambda r: r[0] - r[1])(f(rng.integers(0, n, n))) for _ in range(DRAWS if n < 1000 else 1000)]); return 100 * a, 100 * b, 100 * (a - b), 100 * np.percentile(d, 2.5), 100 * np.percentile(d, 97.5)
HEAD = ["| songs shown, percent | right by the new score | right by the probability | difference | Apple on the new score's songs |", "|---:|---:|---:|---|---:|"]
def table(ok, prob, score, ap_ok, shares):
    out = []; first = None
    for s in shares:
        r = compare(ok, prob, score, s); first = first or r; m = surest(score, max(int(round(s * len(ok))), 1)); out.append(f"| {100 * s:.1f} | {r[0]:.1f} | {r[1]:.1f} | {r[2]:+.1f} ({r[3]:+.1f} to {r[4]:+.1f}) | {100 * np.nanmean(ap_ok[m]):.1f} |")
    return out, first

_S = None
def _first(path):
    global _S
    import torch, kt_x10 as X10, kt_x4 as X4, kt_cnn as C; torch.set_num_threads(1)
    if _S is None: _S = X10.published()
    L = C.crop(np.load(path)["L"].astype(np.float32)); return X4.shipped_probs(X4.shipped_scores(L[:100], _S[0]), _S[1], _S[2]), X4.shipped_probs(X4.shipped_scores(L, _S[0]), _S[1], _S[2])
def main_read(jobs):
    from multiprocessing import Pool
    import kt, kt_x35 as X35
    F = X35.have()
    with Pool(jobs) as pool: R = pool.map(_first, [X35.feat(str(s["id"])) for s in F], chunksize=16)
    np.savez(os.path.join(kt.CACHE, "x75_first.npz"), first=np.array([a for a, _ in R]), whole=np.array([b for _, b in R])); print("read", len(R))
def main_fit():
    import kt, kt_x35 as X35, kt_x63 as K63
    Z = np.load(os.path.join(kt.CACHE, "x75_first.npz")); F = X35.have(); v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in F]); P = Z["whole"]; ok = (P.argmax(1) == y).astype(float)
    apf = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(HERE, "x36_clips_fmak.tsv")), delimiter="\t")}; q = [kt.key_of(apf.get(str(s["id"]), "") or "") if apf.get(str(s["id"])) else None for s in F]; ap = np.array([np.nan if k is None else float(k == t) for k, t in zip(q, y)])
    X = facts(P, Z["first"]); w = fit(X, ok); fold = np.random.default_rng(SEED).integers(0, 5, len(y)); sc = np.zeros(len(y))
    for f in range(5): sc[fold == f] = X[fold == f] @ fit(X[fold != f], ok[fold != f])
    rows, _ = table(ok, P.max(1), sc, ap, [np.mean(P.max(1) >= CUT), 0.5, 0.6, 0.7, 0.8]); L = ["# Key trial X75: a song's opening as a reason to doubt (written by kt_x75.py fit)", "", f"F, {len(y)} songs, where the score is fitted (5-fold, so no song is scored by weights it taught); this decides nothing. First row: as many keys as X70's cut-off shows.", ""] + HEAD + rows
    ag = X[:, 3] > 0; L += ["", f"The opening's key is the song's on {100 * ag.mean():.1f} percent of songs: right on {100 * ok[ag].mean():.1f} percent there and {100 * ok[~ag].mean():.1f} on the rest.", "", "Weights, all of F: " + ", ".join(f"{v:.4f}" for v in w)]
    open(os.path.join(HERE, "x75_opening_doubt_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def main_own():
    import kt_x30 as X30, kt_x63 as K63
    assert WEIGHTS, "fit first"; own = X30.own(); rd = lambda p: csv.DictReader(open(p), delimiter="\t"); vec = lambda r: [float(r[f"p{k}"]) for k in range(24)]
    deckie = {r["song"]: vec(r) for r in rd(os.path.join(own, "deckie.tsv"))}; apple = {r["song"]: r["apple"] for r in rd(os.path.join(own, "apple.tsv"))}; style = json.load(open(os.path.join(own, "style.json"))); first = {r["song"]: vec(r) for r in rd(os.path.join(K63.own_dir(), "pieces.tsv")) if int(r["piece"]) == 0}
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs() if s[0] in first]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}; L = ["# Key trial X75: results on the owner's library (written by kt_x75.py own on the owner's Mac; totals only)", ""]; verdict = None
    for title, sel in (("A. All the strict full-key songs (the measure)", songs), ("B. The songs with a label other than Hooktheory's", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        kept = [i for i, _, _ in sel if i in deckie and X30.key_of_name(apple.get(i)) is not None and i in style]; D = X30.table_data(sel, deckie, apple, style); full = D["kind"] == "key"; assert len(kept) == len(D["y"])
        y, P, ap = D["y"][full], D["P"]["shipped"][full], D["apple"][full]; f = np.array([first[i] for i, m in zip(kept, full) if m]); ok = (P.argmax(1) == y).astype(float); X = facts(P, f)
        rows, r = table(ok, P.max(1), X @ np.array(WEIGHTS), (ap == y).astype(float), [np.mean(P.max(1) >= CUT), 0.5, 0.7]); ag = X[:, 3] > 0
        L += [f"## {title}", "", f"{len(y)} songs; the opening's key is the song's on {100 * ag.mean():.1f} percent: right on {100 * ok[ag].mean():.1f} percent there and {100 * ok[~ag].mean():.1f} on the rest.", ""] + HEAD + rows + [""]
        if verdict is None: verdict = r
    L.append(f"**Verdict by the plan: {'HELPS' if verdict[3] > 0 else 'HARMS' if verdict[4] < 0 else 'NOT SHOWN'}** (table A, first row).")
    open(os.path.join(HERE, "x75_own_library_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    rng = np.random.default_rng(1); n = 3000; P = rng.dirichlet(np.ones(24) * 0.1, n); F1 = np.where(rng.random((n, 1)) < 0.5, P, rng.dirichlet(np.ones(24) * 0.1, n)); X = facts(P, F1); w = np.array([-1, 0.5, 0.3, 1.0]); ok = (rng.random(n) < 1 / (1 + np.exp(-X @ w))).astype(float)
    assert np.abs(fit(X, ok) - w).max() < 0.4; r = compare(ok[:300], P.max(1)[:300], (X @ w)[:300], 0.6); assert r[3] <= r[2] <= r[4]; assert abs(compare(ok[:300], P.max(1)[:300], P.max(1)[:300], 0.6)[2]) < 1e-9; print("selftest passes")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    {"selftest": selftest, "read": lambda: main_read(jobs), "fit": main_fit, "own": main_own}[a[0]]()
