#!/usr/bin/env python3
"""Key trial X79: the chord reader with a blend that may ship, and two neighbors when unsure on top of it. Evaluation
only; nothing that ships changes here. Plan written and committed before anything below is scored.

WHY. X77's chords HELP on the owner's library (+3.9, +0.4 to +7.5) after +2.3 on the producer's 265 tracks. The chord
reader itself learned from CC BY 4.0 sets only. The three numbers that blend it with the shipped file were fitted on F,
whose recordings are NC, SA or ND, so that blend cannot ship. X78's rule (one key when sure, two neighbors when not) is
a WIN on the same library with the shipped file alone. Here both are put together, within the repository's rules.

THE BLEND. The same three numbers (shipped log-probability, chord reader's log-probability, minor), fitted by the same
`fit` on X38's 265 tracks alone (262 CC BY 4.0, 3 CC0). They are written into WEIGHTS below.

TEST 1, F's 4,659 songs, once: the right key on every song, CHORDS minus the shipped file, 95 percent interval by
bootstrap: HELPS above 0, HARMS below 0, else NOT SHOWN. Known before: F's own blend gave +1.7 there, so a smaller gain
is expected.
THE CUTS, on X78's random half of F (seed 7): one key is shown from the lowest sureness at which the keys shown are
right as often as the shipped file's at 0.71 on that half; a pair (the pick and its likeliest neighbor, fifth or
relative) from the lowest sum at which the right key is inside 80 percent of the pairs. Read on the other half beside
X78's rule. The measure there: songs whose answer holds the right key, as a share of ALL songs, minus the same for X78's.

TEST 2, the owner's library, once, on the owner's Mac, from sheets X30 and X77 left there (no audio read, no drive,
totals only): the same two measures. The songs are the ones X77 and X78 were read on, so this says what the shippable
blend keeps of those gains; it is not fresh evidence for the chords. It goes to the owner as ready to build if test 1
HELPS and, on the library, the answers hold the right key on at least 80 percent and CHORDS is above the shipped file.

CHANGED after test 1 and before the library was read with this. Test 1 with X38's three numbers (0.542, 0.327, -0.585):
HARMS, -1.2 (-2.2 to -0.2) on F. The two weights are F's own (0.560, 0.282); the lean toward minor is one producer's
habit (F's: +0.460). A look after it: with those weights any lean tried from 0 to +0.6 gains 0.9 to 1.7 on F, and a
lean with no chords beside it gains 0.0 on F and on X38, so X77's gain is the chords'. The lean is now set with no
labels at all: the value at which the blend says minor as often as the shipped file does, over the 373 FMAK songs (CC BY,
CC0, public domain) and X38's 265 together (`lean`). F's table and the cuts are made again with it; since F was
looked at in between, that table is a LOOK, not a test. Test 2 is the test, its plan unchanged but for test 1's word:
READY TO BUILD needs, on the library, CHORDS above the shipped file and answers holding the right key on 80 percent.

  python kt_x79.py fit                 the three numbers, on X38
  python kt_x79.py lean                the lean, with no labels, on the 636 of the 638 songs that could be read
  python kt_x79.py free                test 1 and the cuts -> x79_free_songs_results.md
  python kt_x79.py own                 test 2, on the owner's Mac -> x79_own_library_results.md
  python kt_x79.py selftest
"""
import os, sys, csv, json
import numpy as np
import kt_x74 as A, kt_x77 as G, kt_x78 as K
HERE = os.path.dirname(os.path.abspath(__file__)); X70 = .71; X78 = (.71, .715)
WEIGHTS = (0.542, 0.327, 0.68)             # shipped file, chord reader, minor; two from `fit`, the lean from `lean`
CUTS = (0.65, 0.69)                      # one key, two keys; from `free`

def blend(whole, ch, w): return np.exp(G.lsm(G.design(whole, whole, ch, "CHORDS") @ np.array(w)))
def rule(P, y, one, two):
    """-> one key shown, two shown, the answer holds the right key (False where nothing is shown)"""
    a, q, _, _ = K.shown(P); n = np.arange(len(y)); s1 = P[n, a] >= one; s2 = ~s1 & (P[n, a] + P[n, q] >= two); return s1, s2, (s1 & (a == y)) | (s2 & ((a == y) | (q == y)))
def word(r): return "HELPS" if r[1] > 0 else "HARMS" if r[2] < 0 else "NOT SHOWN"
def f(r): return f"{r[0]:+.1f} ({r[1]:+.1f} to {r[2]:+.1f})"
def compare(y, whole, P, cuts, ap=None):
    pc = lambda v: f"{100 * np.mean(v):.1f}"; ok, own = P.argmax(1) == y, whole.argmax(1) == y; r = A.boot(ok.astype(float) - own)
    L = [f"{len(y)} songs. One key on every song: the shipped file right on {pc(own)}, with the chords {pc(ok)}, {f(r)}: **{word(r)}**." + (f" Apple {pc(ap == y)}." if ap is not None else ""), "", "| what is shown | songs with one key | right | songs with a pair | right key inside | songs with an answer | the answer holds the right key | that, of all songs |" + (" Apple's one key right on the songs answered |" if ap is not None else ""), "|---|---:|---:|---:|---:|---:|---:|---:|" + ("---:|" if ap is not None else "")]; h = []
    for nm, p, c in (("the shipped file, one key at 0.71", whole, (X70, 9)), ("the shipped file, X78's rule", whole, X78), ("with the chords, this rule", P, cuts)):
        s1, s2, g = rule(p, y, *c); s = s1 | s2; h.append(g); L.append(f"| {nm} | {pc(s1)} | {pc(g[s1])} | {pc(s2)} | {pc(g[s2]) if s2.any() else ''} | {pc(s)} | {pc(g[s])} | {pc(g)} |" + (f" {pc((ap == y)[s])} |" if ap is not None else ""))
    d = A.boot(h[2].astype(float) - h[1]); L += ["", f"Songs whose answer holds the right key, of all songs, with the chords minus X78's rule: {f(d)}: **{word(d)}**.", ""]; return L, r, 100 * h[2][s].mean()

def main_fit():
    from multiprocessing import Pool
    import kt_x38 as X38
    T = X38.tracks(); y = np.array([t["key"] for t in T]); p = A.cache("x79_x38.npz")
    if not os.path.exists(p):
        with Pool(4) as pool: R = pool.map(G._track, [t["id"] for t in T], chunksize=4)
        np.savez(p, whole=np.array([r[0] for r in R]), chords=np.array([r[2] for r in R]))
    Z = np.load(p); w = A.fit(G.design(Z["whole"], Z["whole"], Z["chords"], "CHORDS"), y); print("WEIGHTS =", tuple(round(float(v), 3) for v in w))
def _song(p):
    import soundfile as sf, soxr, torch, kt_extract as E, kt_x10 as X10, kt_cnn as C
    try:
        torch.set_num_threads(1); y, sr = sf.read(p, dtype="float32", always_2d=True); y = y.mean(1); L = E.logspec(y if sr == 44100 else soxr.resample(y, sr, 44100).astype(np.float32)).astype(np.float32); flat, lean, T = X10.published()
        return np.exp(A.lsm((A.lsm(A.net(C.crop(L)[None], flat)[0]) + np.r_[np.zeros(12), np.full(12, lean)]) / T)[0]), G.chords(L)
    except Exception as e: print(os.path.basename(p), type(e).__name__, str(e)[:60], flush=True)
def main_lean():
    from multiprocessing import Pool
    import kt
    d = os.path.join(kt.DATA, "fmak", "audio"); ps = [os.path.join(d, x) for x in sorted(os.listdir(d))]; p = A.cache("x79_fmak.npz"); X = np.load(A.cache("x79_x38.npz"))
    if not os.path.exists(p):
        R = []
        with Pool(4) as pool:
            for r in pool.imap(_song, ps, chunksize=2): R.append(r); print(len(R), flush=True) if len(R) % 50 == 0 else None
        R = [r for r in R if r is not None]; np.savez(p, whole=np.array([r[0] for r in R]), chords=np.array([r[1] for r in R]))
    Z = np.load(p); w, c = np.r_[Z["whole"], X["whole"]], np.r_[Z["chords"], X["chords"]]; want = (w.argmax(1) >= 12).mean(); grid = np.arange(-1, 1.5, .01); share = np.array([(blend(w, c, (*WEIGHTS[:2], g)).argmax(1) >= 12).mean() for g in grid]); hit = grid[np.abs(share - want) == np.abs(share - want).min()]
    print(f"{len(w)} songs; the shipped file says minor on {100 * want:.1f} percent; lean {hit.min():.2f} to {hit.max():.2f}, middle {hit.mean():.2f}")
def main_free():
    import kt_x35 as X35, kt_x63 as K63
    v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in X35.have()]); whole = np.load(A.cache("x75_first.npz"))["whole"]; P = blend(whole, np.load(A.cache("x76_F.npz"))["R"][:, 0], WEIGHTS)
    half = np.random.default_rng(7).permutation(len(y)) < len(y) // 2; a, q, _, _ = K.shown(P); n = np.arange(len(y)); t = P[n, a]; both = t + P[n, q]; ok = a == y; inside = ok | (q == y); goal = (whole.argmax(1) == y)[half & (whole.max(1) >= X70)].mean(); grid = np.arange(.3, .999, .005)
    one = next(c for c in grid if (half & (t >= c)).sum() > 100 and ok[half & (t >= c)].mean() >= goal); two = next(c for c in grid if (half & (t < one) & (both >= c)).sum() > 50 and inside[half & (t < one) & (both >= c)].mean() >= .8); cuts = (round(float(one), 3), round(float(two), 3))
    L = ["# Key trial X79, test 1: the chords with a blend that may ship, on free songs (written by kt_x79.py free)", "", "**A look, not a test**: the first blend, fitted whole on X38, HARMED here (-1.2, -2.2 to -0.2) and its lean was then set again with no labels.", "", f"Blend {WEIGHTS}: the two weights from X38's 265 CC BY and CC0 tracks, the lean without labels from those and FMAK's 373 open songs. Cuts from one half of F: one key at {cuts[0]}, a pair at {cuts[1]}.", ""]
    for nm, m in (("All of F (the measure of the chords)", half | True), ("The half that did not choose the cuts (the measure of the rule)", ~half)): L += [f"## {nm}", ""] + compare(y[m], whole[m], P[m], cuts)[0]
    open(os.path.join(HERE, "x79_free_songs_results.md"), "w").write("\n".join(L)); print("\n".join(L)); print("CUTS =", cuts)
def main_own():
    assert WEIGHTS and CUTS, "fit and free first"; X30, deckie, apple, style, _ = G.own_songs(); ch = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(G.own_dir(), "chords.tsv")), delimiter="\t")}
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs() if s[0] in ch]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}; L = ["# Key trial X79, test 2: the owner's library (written by kt_x79.py own on the owner's Mac; totals only)", "", f"Blend {WEIGHTS} and cuts {CUTS} fixed beforehand; nothing fitted here.", ""]; first = None
    for title, sel in (("A. All the strict full-key songs (the measure)", songs), ("B. The songs with a label other than Hooktheory's", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        kept = [i for i, _, _ in sel if i in deckie and X30.key_of_name(apple.get(i)) is not None and i in style]; D = X30.table_data(sel, deckie, apple, style); m = D["kind"] == "key"; assert len(kept) == len(D["y"]); whole = np.asarray(D["P"]["shipped"][m], float)
        t, r, held = compare(D["y"][m], whole, blend(whole, np.array([ch[i] for i, u in zip(kept, m) if u]), WEIGHTS), CUTS, D["apple"][m]); L += [f"## {title}", ""] + t; first = first or (r, held)
    L.append(f"**By the plan (as changed after test 1): {'READY TO BUILD' if first[0][0] > 0 and first[1] >= 80 else 'NOT YET'}** (table A)."); open(os.path.join(HERE, "x79_own_library_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    P = np.full((3, 24), .001); P[0, 0], P[1, 0], P[1, 7], P[2, 0], P[2, 7] = .9, .4, .4, .3, .3; s1, s2, g = rule(P, np.array([0, 7, 0]), .71, .715); assert list(s1) == [1, 0, 0] and list(s2) == [0, 1, 0] and list(g) == [1, 1, 0]
    r = np.random.default_rng(0); w = r.dirichlet(np.ones(24), 200); assert np.allclose(blend(w, np.log(w), (1, 0, 0)), w, atol=1e-5); y = w.argmax(1); L, d, h = compare(y, w, w, X78, y); assert d == (0, 0, 0) or max(map(abs, d)) == 0; assert len({x.count("|") for x in L if x.startswith("|")}) == 1; print("selftest passed")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; {"fit": main_fit, "lean": main_lean, "free": main_free, "own": main_own, "selftest": selftest}[a[0]]()
