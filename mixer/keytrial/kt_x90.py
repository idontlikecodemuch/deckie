#!/usr/bin/env python3
"""Key trial X90: tuning that follows the song. Evaluation only; nothing is trained, nothing ships here.

WHY. X64 and X88 measure one offset from A = 440 for a whole song. A tape that slows, a singer who sinks, a record played by hand on a turntable or a
passage recorded at another pitch moves inside the song, and one offset cannot follow. The owner asked for pitch correction that adapts (Dec 23, 2026).

THE RULE, fixed here before a song was read. The peaks and their distance from the grid are X64's. At every moment the offset is taken from the 20 seconds
around it; where that estimate is clear (concentration 0.2 or more, X64's number) the moment's note grid is moved to it, elsewhere to
the song's own offset by X64's rule. The offset is followed without jumps, so a song that slides past half a semitone keeps its notes in their rows.

STEP 1, no labels: 400 songs of F drawn at random (seed 90), fetched again. A song DRIFTS if its offset, over its clear moments, spans 20 cents or
more (10th to 90th percentile). If fewer than 3 in 100 drift, following cannot move the total by more than a fraction of a
point; then only the sample is reported and the trial stops.
STEP 2, only if step 1 passes: all of F, the shipped file and the chord reader on the followed picture, X79's blend, the corrected sheet, one key on every
song, minus X88's rule; paired bootstrap, 95 percent. HELPS above zero, HARMS below, NOT SHOWN otherwise.

  python kt_x90.py selftest
  python kt_x90.py fetch sample|all [--jobs 8]   -> cache/feat_follow_F
  python kt_x90.py look                          -> x90_drift_look.md
  python kt_x90.py read [--jobs 4]; python kt_x90.py tables     -> x90_following_results.md
"""
import os, sys, re, time, zlib
import numpy as np
import kt, kt_extract as KE, kt_x64 as T
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(kt.CACHE, "feat_follow_F"); HALF = 50; _B, _Z = {}, {}

def peaks(X, lo=200.0, hi=2000.0, rel=0.1):
    """X64's tuning(), kept apart by frame -> (sum of peak vectors, sum of their weights) a frame"""
    k0, k1 = int(lo * T.NL / T.SR), int(hi * T.NL / T.SR); A = X[:, k0 - 1:k1 + 1]; b, a, c = A[:, 1:-1], A[:, :-2], A[:, 2:]; z, w = np.zeros(len(X), complex), np.zeros(len(X))
    t, j = np.nonzero((b > a) & (b >= c) & (b >= rel * b.max(1, keepdims=True)) & (b > 0))
    if len(t) == 0: return z, w
    la, lb, lc = np.log(a[t, j] + 1e-9), np.log(b[t, j] + 1e-9), np.log(c[t, j] + 1e-9); den = la - 2 * lb + lc; dl = np.where(np.abs(den) > 1e-9, 0.5 * (la - lc) / np.where(den == 0, 1, den), 0.0).clip(-0.5, 0.5)
    ph = 2 * np.pi * 12 * np.log2((k0 + j + dl) * T.SR / T.NL / 440.0); m = b[t, j]; np.add.at(z, t, m * np.exp(1j * ph)); np.add.at(w, t, m); return z, w
def follow(z, w):
    """-> each moment's offset in semitones as the rule sets it, its concentration, the song's own offset and concentration"""
    Z, S = np.r_[0, np.cumsum(z)], np.r_[0, np.cumsum(w)]; n = len(z); i = np.arange(n); lo, hi = np.maximum(i - HALF, 0), np.minimum(i + HALF + 1, n)
    v, u = Z[hi] - Z[lo], S[hi] - S[lo]; r = np.abs(v) / np.maximum(u, 1e-12); d = np.angle(v) / (2 * np.pi); D, R = float(np.angle(z.sum()) / (2 * np.pi)), float(np.abs(z.sum()) / max(w.sum(), 1e-12)); own = D if R >= T.CONC else 0.0
    out = np.full(n, own); ok = r >= T.CONC
    if ok.any():
        q = np.unwrap(2 * np.pi * d[ok]) / (2 * np.pi); q -= np.round(np.median(q) - own); out[ok] = q                                       # the whole song may move by semitones only: keep it at its own offset
    return out, r, D, R
def bank(c):
    if c not in _B: _B[c] = T.bank(c / 50).T
    return _B[c]
def picture(X, off):
    c = np.round(off * 50).astype(int); L = np.zeros((len(X), KE.NB_ALL), np.float32)                                                        # steps of 2 cents
    for k in np.unique(c): L[c == k] = X[c == k] @ bank(int(k))
    return np.log1p(L)
def _one(job):
    part, member, tid = job; dst = os.path.join(OUT, tid + ".npz")
    if os.path.exists(dst): return tid, None
    import kt_fetch as KF, key_parity as KP
    tmp = os.path.join(OUT, f"{tid}.{os.getpid()}.mp3")
    try:
        if part not in _Z: _Z[part] = KF.Z(KF.ZEN.format(10719860, part + ".zip"))
        zf = _Z[part]; b = None
        for k in range(4):
            try:
                b = zf.read(member)
                if zlib.crc32(b) == zf.crc[member]: break
                b = None
            except Exception: time.sleep(3 * (k + 1))
        if b is None: return tid, "not fetched"
        open(tmp, "wb").write(b); y, _ = KP.load44(tmp); X = T.spectra(y); z, w = peaks(X); off, r, D, R = follow(z, w)
        np.savez_compressed(dst + ".tmp.npz", L=picture(X, off).astype(np.float16), z=z.astype(np.complex64), w=w.astype(np.float32)); os.replace(dst + ".tmp.npz", dst); return tid, None
    except Exception as ex: return tid, repr(ex)[:80]
    finally:
        if os.path.exists(tmp): os.remove(tmp)
def ids():
    p = os.path.join(kt.CACHE, "x90_ids.npy")
    if not os.path.exists(p):
        import kt_x35 as X35
        np.save(p, np.array([str(s["id"]) for s in X35.have()]))
    return [str(i) for i in np.load(p)]
def sample(): a = ids(); return [a[i] for i in np.random.default_rng(90).permutation(len(a))[:400]]
def main_fetch(which, jobs):
    from multiprocessing import Pool
    import socket, kt_fetch as KF
    socket.setdefaulttimeout(120); os.makedirs(OUT, exist_ok=True); want = set(sample() if which == "sample" else ids()); todo = []
    for part in KF.FMAK_PARTS:
        for n in KF.Z(KF.ZEN.format(10719860, part + ".zip")).members:
            m = re.match(r".*/0*(\d+)\.mp3$", n)
            if m and m.group(1) in want and not os.path.exists(os.path.join(OUT, m.group(1) + ".npz")): todo.append((part, n, m.group(1)))
    print("to fetch", len(todo), flush=True); bad = []; t0 = time.time()
    with Pool(jobs) as pool:
        for k, (tid, e) in enumerate(pool.imap_unordered(_one, todo), 1):
            if e: bad.append((tid, e))
            if k % 50 == 0: print(k, f"{time.time() - t0:.0f}s, not read {len(bad)}", flush=True)
    print("done", len(todo) - len(bad), "not read", bad[:4], flush=True)
def span(z, w):
    off, r, D, R = follow(z, w); g = r >= T.CONC; return (100 * float(np.diff(np.percentile(off[g], [10, 90]))[0]) if g.sum() >= 50 else np.nan), float(g.mean()), 100 * D, R
def main_look():
    S = [i for i in sample() if os.path.exists(os.path.join(OUT, i + ".npz"))]; R = []
    for i in S: f = np.load(os.path.join(OUT, i + ".npz")); R.append(span(f["z"].astype(complex), f["w"].astype(float)))
    s, share, D, C = np.array(R).T; k = np.isfinite(s); pc = lambda v: f"{100 * np.mean(v):.1f}"
    L = ["# Key look X90: does a song's pitch move inside it? (written by kt_x90.py look)", "", f"{len(S)} songs of F drawn at random; {k.sum()} have ten seconds or more of clear moments. No label was read.", "", "| the offset spans, 10th to 90th percentile of the clear moments | of all the songs, percent |", "|---|---:|"] + [f"| {a} to {b} cents | {pc(k & (np.nan_to_num(s) >= a) & (np.nan_to_num(s) < b))} |" for a, b in ((0, 5), (5, 10), (10, 20), (20, 50), (50, 999))]
    dr = np.nan_to_num(s) >= 20; L += ["", f"The span is 20 cents or more on {pc(dr)} percent (the plan's bar: 3), 50 or more on {pc(np.nan_to_num(s) >= 50)}. Median concentration over the whole song: {np.median(C[dr]):.2f} on those, {np.median(C[~dr]):.2f} on the rest."]
    open(os.path.join(HERE, "x90_drift_look.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L)); return S, s
def _read(i):
    import kt_x75 as F1, kt_x76 as O
    p = os.path.join(OUT, i + ".npz"); return F1._first(p)[1], O._one(p)[0]
def main_read(jobs):
    from multiprocessing import Pool
    import kt_x76 as O
    S = [i for i in ids() if os.path.exists(os.path.join(OUT, i + ".npz"))]
    with Pool(jobs) as pool: R = pool.map(_read, S, chunksize=8)
    np.savez(os.path.join(kt.CACHE, "x90_F.npz"), ids=np.array(S), whole=np.array([r[0] for r in R]), chords=O.lsm(np.array([r[1] for r in R]))); print("read", len(R))
def selftest():
    t = np.arange(60 * T.SR) / T.SR; r = np.random.default_rng(0)
    def song(cents): f = 2 ** (np.interp(t, [0, 60], cents) / 1200); ph = 2 * np.pi * np.cumsum(f) / T.SR; return sum(np.sin(ph * h) for h in (220., 277.18, 329.63, 440., 880.)).astype(np.float32) * .1 + r.normal(0, .002, len(t)).astype(np.float32)
    ref = picture(T.spectra(song((0, 0))), np.zeros(1 + (60 * T.SR) // T.HL))
    for cents in ((0, 0), (30, 30), (-40, 40), (20, 90)):
        X = T.spectra(song(cents)); off, _, D, R = follow(*peaks(X)); want = np.interp(np.arange(len(X)) * T.HL / T.SR, [0, 60], cents); e = 100 * off - want; e -= 100 * np.round(np.median(e) / 100); L = picture(X, off + np.round(np.median(want / 100 - off))); one = picture(X, np.full(len(X), D + np.round(np.median(want) / 100 - D)))
        far = lambda v: float(np.abs(v[20:-20] - ref[20:20 + len(v) - 40]).mean() / ref.mean()); print(cents, f"offset wrong by {np.abs(e[60:-60]).max():.1f} cents at most; picture off by {far(L):.3f} followed, {far(one):.3f} with one offset"); assert np.abs(e[60:-60]).max() < 3
    print("selftest ok")
if __name__ == "__main__":
    a = sys.argv[1:]; j = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 0
    if a[:1] == ["selftest"]: selftest()
    elif a[:1] == ["fetch"]: main_fetch(a[1], j or 8)
    elif a[:1] == ["look"]: main_look()
    elif a[:1] == ["read"]: main_read(j or 4)
    else: print(__doc__)
