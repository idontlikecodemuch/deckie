#!/usr/bin/env python3
"""Key trial X91: the chord that lands when a new section starts. Evaluation only; nothing is trained, nothing ships here.

WHY. The owner asked what tells a listener where home is when the home note is barely played (Dec 23, 2026). On F, folded at each song's own tuning,
home is outside the four loudest notes on 576 songs; on 166 of them the labelled key does not fit the notes played, and on the 287 where it fits,
the first chord is home on 48 percent, Deckie on 16. The open chord sheets say the same (home as rare on 5 in 100 songs, first chord home on 46 of those), so it is
music and not the labellers' habit. But the first chord did not carry to the owner's library (X87), where files often open on an intro. The
same clue comes back inside the song: the chord at section starts is home on 25 of those 287, against 11 at random moments.

THE RULE, frozen from half of F (its say was picked there out of 21 settings). The picture 8 seconds before and after each 0.8-second step is compared; the up to eight
largest changes, 8 seconds or more apart, are section starts. The chords H hears in the 2.4 seconds after the RISING ones are summed (all starts
if none rises), scored by the chord sheets' table of the chord a song opens on, and given a say of 0.25 beside X79's blend.
SEEN before this was written: F's other half +0.7 (-0.0 to +1.5), X38 +2.3 (0.0 to +4.9); eight random moments instead -0.5.

THE TEST, fixed before a score was made: sets never asked about section starts. The 2,711 development clips (short, with two starts in the middle one) and X80's 135 free
mixes (fetched again, testing only), together, the rule minus the blend, paired bootstrap, 95 percent; mixes by X80's hit rule.
HELPS above zero, HARMS below, NOT SHOWN otherwise. Each set is reported alone too, and the control of random moments.
WHAT FOLLOWS. HELPS, or both sets up: one frozen run on the owner's library. Otherwise it is closed.

  python kt_x91.py starts F|x38|dev [--jobs 4]   -> cache/x91_<set>.npz
  python kt_x91.py mixes                         X80's mixes again, one at a time with a pause; sound deleted
  python kt_x91.py tables                        -> x91_section_starts_results.md
"""
import os, sys
import numpy as np
import kt_x74 as A, kt_x76 as Q, kt_x79 as X, kt_x85 as V
HERE = os.path.dirname(os.path.abspath(__file__)); W, MOST, SAY = 10, 8, .25

def starts(L, h):
    """the song's picture (frames, 126) and its chords (steps, 24) -> chords after every start, after the rising ones, after random moments; how many starts"""
    n = min(len(h), len(L) // 4); out = np.zeros((3, 24)); k = 0
    if n < 2 * W + 4: return out, 0
    S = L[:n * 4].reshape(n, 4, -1).mean(1); S = np.c_[S, 3 * S.mean(1)]; Z = np.r_[np.zeros((1, S.shape[1])), np.cumsum(S, 0)]; t = np.arange(W, n - W); a, b = (Z[t] - Z[t - W]) / W, (Z[t + W] - Z[t]) / W
    v = np.linalg.norm(b - a, axis=1) / (np.linalg.norm(a, axis=1) + np.linalg.norm(b, axis=1) + 1e-9); up = b.mean(1) - a.mean(1); bar = np.median(v) + 1.5 * (np.percentile(v, 75) - np.median(v)); q = v.copy()
    while k < MOST:
        i = int(q.argmax())
        if q[i] <= bar or q[i] <= 0: break
        w = h[t[i]:t[i] + 3].mean(0); out[0] += w; out[1] += w * (up[i] > 0); q[max(0, i - W):i + W + 1] = 0; k += 1
    r = np.random.default_rng(len(L)).integers(W, n - W, MOST); out[2] = np.mean([h[s:s + 3].mean(0) for s in r], 0); return out, k
def table(): T = V.sheet(); return np.array([[T[k // 12, (c - k) % 12 + 12 * (c // 12)] for c in range(24)] for k in range(24)])
def said(w, T): s = w.sum(1, keepdims=True); return np.where(s > 0, np.log(w / np.maximum(s, 1e-9) @ T.T + 1e-9), 0)
def rule(P, v, T, say=SAY): r = np.where(v[:, 1].sum(1, keepdims=True) > 0, v[:, 1], v[:, 0]); return np.log(P + 1e-12) + say * said(r, T)
def _one(j): import kt_cnn as C; return starts(C.crop(np.load(j[0])["L"].astype(np.float32)), j[1])
def main_starts(which, jobs):
    from multiprocessing import Pool
    import kt_x84 as B
    z = np.load(A.cache(f"x84_heard_{which}.npz")); H = np.split(z["p"].astype(np.float32), np.cumsum(z["n"])[:-1]); ps = B.paths(which); assert len(H) == len(ps)
    with Pool(jobs) as p: R = p.map(_one, list(zip(ps, H)), chunksize=32)
    np.savez(A.cache(f"x91_{which}.npz"), v=np.array([r[0] for r in R]), k=np.array([r[1] for r in R])); print(which, len(R))
def _mix(i):
    import soundfile as sf, soxr, kt_extract as E, kt_cnn as C, kt_x80 as M, kt_x84 as B
    o = f"{M.D}audio/{i}.mp3"
    try:
        y, sr = sf.read(o, dtype="float32", always_2d=True); y = y.mean(1); L = E.logspec(y if sr == 44100 else soxr.resample(y, sr, 44100).astype(np.float32)); h = np.load(f"{M.D}first/{i}.npz")["p"].astype(np.float32); v, k = starts(C.crop(L.astype(np.float32)), h); np.savez(f"{M.D}starts/{i}.npz", v=v, k=k)
    finally: os.remove(o)
def main_mixes():
    import time, kt_x80 as M
    from multiprocessing import Pool
    A80 = M.entries(); [os.makedirs(M.D + d, exist_ok=True) for d in ("audio", "starts")]; J = []
    with Pool(2) as pool:
        for i, *_ in M.labels():
            if os.path.exists(f"{M.D}starts/{i}.npz") or not os.path.exists(f"{M.D}first/{i}.npz"): continue
            fs = [f for f in A80[i].get("files") or [] if str(f.get("file_name", "")).lower().endswith(".mp3")]; b = M.get(fs[0]["download_url"].replace(" ", "%20"), 2); time.sleep(1.5)
            if not b or len(b) < 200000: print("not fetched", i, flush=True); continue
            open(f"{M.D}audio/{i}.mp3", "wb").write(b); J.append(pool.apply_async(_mix, (i,)))
        for j in J:
            try: j.get()
            except Exception as e: print(type(e).__name__, str(e)[:80], flush=True)
    print("MIXES DONE", len(os.listdir(M.D + "starts")), flush=True)
def main_tables():
    import kt_x35 as X35, kt_x38 as X38, kt_x63 as K63, kt_x80 as M
    T = table(); pc = lambda v: f"{100 * np.mean(v):.1f}"; S = {}
    def put(nm, P, v, hit, k): a = hit(P.argmax(1)); S[nm] = (a, hit(rule(P, v, T).argmax(1)), hit((np.log(P + 1e-12) + SAY * said(v[:, 2], T)).argmax(1)), k)
    yd = A.dev_y(); z = np.load(A.cache("x91_dev.npz")); put("the development clips", X.blend(np.exp(np.load(A.cache("x74_dev.npz"))["p"]), np.load(A.cache("x76_dev.npz"))["R"][:, 0], X.WEIGHTS), z["v"], lambda a: (a == yd) * 1., z["k"])
    R = [r for r in M.labels() if os.path.exists(f"{M.D}starts/{r[0]}.npz")]; Z = [np.load(f"{M.D}read/{r[0]}.npz") for r in R]; s = [np.load(f"{M.D}starts/{r[0]}.npz") for r in R]; h = np.array([r[1] for r in R]); full = np.array([r[2] in "Mm" for r in R]); ym = h + 12 * np.array([r[2] == "m" for r in R])
    put("X80's mixes", X.blend(np.array([q["whole"] for q in Z]), np.array([q["chords"] for q in Z]), X.WEIGHTS), np.array([q["v"] for q in s]), lambda a: np.where(full, a == ym, a % 12 == h) * 1., np.array([int(q["k"]) for q in s])); test = list(S)
    v2 = K63.fmakv2(); y = np.array([v2[str(q["id"])] for q in X35.have()]); z = np.load(A.cache("x91_F.npz")); PF = X.blend(np.load(A.cache("x75_first.npz"))["whole"], np.load(A.cache("x76_F.npz"))["R"][:, 0], X.WEIGHTS); half = np.random.default_rng(90).permutation(len(y)) < len(y) // 2
    put("F, the half that did not pick the say (seen)", PF[~half], z["v"][~half], lambda a: (a == y[~half]) * 1., z["k"][~half]); y8 = np.array([t["key"] for t in X38.tracks()]); O = np.load(A.cache("x79_x38.npz")); z = np.load(A.cache("x91_x38.npz")); put("X38 (seen)", X.blend(O["whole"], O["chords"], X.WEIGHTS), z["v"], lambda a: (a == y8) * 1., z["k"])
    a, b, c = (np.concatenate([S[n][i] for n in test]) for i in range(3)); r = A.boot(b - a); L = ["# Key trial X91: the chord at section starts (written by kt_x91.py tables)", "", "| songs | how many | starts found, the middle song | the blend | with section starts | change | with random moments |", "|---|---:|---:|---:|---:|---|---:|", f"| **the test: clips and mixes** | {len(a)} | | {pc(a)} | {pc(b)} | {X.f(r)} | {pc(c)} |"]
    for n, (p, q, u, k) in S.items(): L.append(f"| {n} | {len(p)} | {np.median(k):.0f} | {pc(p)} | {pc(q)} | {X.f(A.boot(q - p))} | {pc(u)} |")
    L += ["", f"**Verdict by the plan: {X.word(r)}.**"]; open(os.path.join(HERE, "x91_section_starts_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__":
    a = sys.argv[1:]; jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if a[:1] == ["starts"]: main_starts(a[1], jobs)
    elif a[:1] == ["mixes"]: main_mixes()
    elif a[:1] == ["tables"]: main_tables()
    else: print(__doc__)
