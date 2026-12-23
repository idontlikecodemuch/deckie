#!/usr/bin/env python3
"""Key trial X89: the song's picture cleaned of sounds that are too loud or happen once. Evaluation only; nothing is trained.

WHY. The owner asked (Dec 23, 2026) whether a scream, a drum or a bass drop should be taken out of the picture before Deckie
reads it. X14 took the drums out as a second layer in training and gained nothing. Nobody has tried cleaning the picture at
reading time, or removing what does not come back. Three ways, each fixed here before any score was made:

  even     every moment louder than the song's middle moment is turned down to it, all notes alike (a drop, a scream)
  cap      each note row is held to the level it passes only 5 percent of the time (one blast of one note)
  repeat   each moment is held to the middle value of the 10 other moments most like it, at least 2 seconds away, so only
           what comes back stays (the published REPET-SIM method, Rafii and Pardo, 2012)

THE TEST: F's 4,659 songs, the corrected sheet, one key on every song. The shipped file and the chord reader both read the
cleaned picture; X79's blend is unchanged. Each way minus the plain picture, paired bootstrap; three ways are tried, so the
interval is 98.3 percent. HELPS above zero, HARMS below, NOT SHOWN otherwise.
Also reported, deciding nothing: the shipped file alone; and the songs whose home note is not among the four loudest.
WHAT FOLLOWS. A way that HELPS is read once on X80's mixes and then on the owner's library before anything is built. The model learned from
uncleaned pictures, so a way that HARMS says only that cleaning at reading time harms; X14 is the test with training.

  python kt_x89.py selftest           each way on a made-up loop with one scream and one drum hit
  python kt_x89.py read [--jobs 4]    -> cache/x89_F.npz
  python kt_x89.py tables             -> x89_cleaned_picture_results.md
"""
import os, sys
import numpy as np
import kt_x74 as A, kt_x76 as O, kt_x79 as X
HERE = os.path.dirname(os.path.abspath(__file__)); WAYS = ("even", "cap", "repeat"); _N = {}

def even(L): M = np.expm1(L); g = M.sum(1); return np.log1p(M * np.minimum(1, np.median(g) / np.maximum(g, 1e-9))[:, None]).astype(np.float32)
def cap(L): return np.minimum(L, np.percentile(L, 95, axis=0)).astype(np.float32)
def repeat(L, k=10, away=10):
    n = len(L)
    if n < 2 * away + k + 1: return L
    U = L / np.maximum(np.linalg.norm(L, axis=1, keepdims=True), 1e-9); S = U @ U.T; i = np.arange(n); S[np.abs(i[:, None] - i) < away] = -9
    return np.minimum(L, np.median(L[np.argpartition(-S, k, 1)[:, :k]], axis=1)).astype(np.float32)
def _song(path):
    import torch, kt_x10 as X10, kt_x4 as X4, kt_cnn as C
    if not _N:
        torch.set_num_threads(1); _N["S"] = X10.published(); _N["H"] = O.Hnet(False); _N["H"].load_state_dict(torch.load(A.cache("x76_H.pt"))); _N["O"] = O.Onet(); _N["O"].load_state_dict(torch.load(A.cache("x76_O.pt"))); _N["H"].eval(); _N["O"].eval()
    L0 = C.crop(np.load(path)["L"].astype(np.float32)); out = []
    for f in (lambda v: v, even, cap, repeat):
        L = np.ascontiguousarray(f(L0)); s = X4.shipped_probs(X4.shipped_scores(L, _N["S"][0]), _N["S"][1], _N["S"][2])
        with torch.no_grad():
            P = torch.cat([torch.softmax(_N["H"](torch.from_numpy(L[a:a + 600].copy())[None, None])[0], -1) for a in range(0, len(L), 600) if len(L[a:a + 600]) >= 16 or a == 0]); cut = [P[a:a + 150] for a in range(0, max(len(P) - 37, 1), 150)]
            o = np.sum([torch.log_softmax(_N["O"](w[None]), -1)[0].numpy() * len(w) for w in cut], 0) / sum(map(len, cut))
        out.append((s, o))
    return np.array([a for a, _ in out]), np.array([b for _, b in out])
def main_read(jobs):
    from multiprocessing import Pool
    ps = A.paths("F")
    with Pool(jobs) as pool: R = pool.map(_song, ps, chunksize=8)
    np.savez(A.cache("x89_F.npz"), whole=np.array([r[0] for r in R]), chords=O.lsm(np.array([r[1] for r in R]))); print("read", len(R))
def boot3(d): J = np.random.default_rng(89).integers(0, len(d), (10000, len(d))); b = 100 * d[J].mean(1); return 100 * d.mean(), np.percentile(b, 100 / 120), np.percentile(b, 100 - 100 / 120)
def main_tables():
    import kt_x35 as X35, kt_x63 as K63, kt_x86 as W
    v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in X35.have()]); z = np.load(A.cache("x89_F.npz")); w, h = z["whole"], z["chords"]; pc = lambda v: f"{100 * np.mean(v):.1f}"
    assert np.abs(w[:, 0] - np.load(A.cache("x75_first.npz"))["whole"]).max() < 1e-3 and np.abs(h[:, 0] - np.load(A.cache("x76_F.npz"))["R"][:, 0]).max() < 1e-2      # the plain reading is the known one
    ok = np.array([(X.blend(w[:, i], h[:, i], X.WEIGHTS).argmax(1) == y) for i in range(4)], float); own = np.array([w[:, i].argmax(1) == y for i in range(4)], float)
    c = np.roll(W.fold12(np.load(A.cache("x86_mean_F.npz"))["S"].astype(float)), 9, axis=1); quiet = (-c).argsort(1).argsort(1)[np.arange(len(y)), y % 12] > 3
    L = ["# Key trial X89: the picture cleaned before Deckie reads it (written by kt_x89.py tables)", "", f"F, {len(y)} songs, one key on every song. {quiet.sum()} of them have a home note that is not among the four loudest.", "", "| the picture | the build (with the chords) | minus plain (98.3 percent interval) | verdict | the shipped file alone | home not among the four loudest |", "|---|---:|---|---|---:|---:|", f"| plain | {pc(ok[0])} | | | {pc(own[0])} | {pc(ok[0][quiet])} |"]
    for i, nm in enumerate(WAYS, 1): r = boot3(ok[i] - ok[0]); L.append(f"| {nm} | {pc(ok[i])} | {X.f(r)} | **{X.word(r)}** | {pc(own[i])} | {pc(ok[i][quiet])} |")
    open(os.path.join(HERE, "x89_cleaned_picture_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    r = np.random.default_rng(0); L = r.random((400, 126)).astype(np.float32) * .05
    for t in range(400): L[t, [20 + 14 * (t // 10 % 4), 48 + 14 * (t // 10 % 4)]] += 1.                                        # a loop of four notes that keeps coming back
    B = L.copy(); B[200:210, 90:93] += 4.; B[300] += 3.                                                                  # one scream, one drum hit
    note = np.zeros_like(L, bool)
    for t in range(400): note[t, [20 + 14 * (t // 10 % 4), 48 + 14 * (t // 10 % 4)]] = True
    for nm, f in (("plain", lambda v: v), ("even", even), ("cap", cap), ("repeat", repeat)): C = f(B); print(f"{nm:7s} loop kept {C[note].mean() / B[note].mean():.2f}  scream left {C[200:210, 90:93].mean() / 4:.2f}  drum hit left {C[300][~note[300]].mean() / 3:.2f}")
    C = repeat(B); assert C[note].mean() > .9 and C[200:210, 90:93].mean() < .4 and C[300][~note[300]].mean() < .3; print("selftest ok")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["read"]: main_read(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif a[:1] == ["tables"]: main_tables()
    elif a[:1] == ["selftest"]: selftest()
    else: print(__doc__)
