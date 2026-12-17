#!/usr/bin/env python3
"""Key trial X73: the loop reader. The model is shown the repeating loop of the music, not only the music as it
passes. Evaluation only; nothing that ships changes here. Plan written before any training.

WHY. Deckie's costliest mistake is a key a fifth from the right one. A web search (Dec 16) found that on pop
chord sheets the place of a chord in the repeating loop tells home from its fifth (chord roots alone find home
in 77 percent of songs, 91 with strong and weak places counted apart; Temperley and de Clercq 2013). Earlier
trials gave the model the place in the bar (X21), the order of moments (X23) and a bass branch (X22); all flat.
None showed it the loop itself. Finding where a loop starts needs a beat reader; finding how long it is does
not: music that repeats every P frames matches itself when slid by P.

THE FOLD, fixed here, from the 5-frames-a-second spectrogram the model already reads, in windows of 150 frames
(30 s; a shorter tail under 75 frames joins the window before it). The loop length P is the slide between 12
and 75 frames (2.4 to 15 s) at which the window, each bin's mean taken off, matches itself best; of the slides
within 90 percent of the best match the shortest that is a peak is taken; slides are tried in half frames
and the peak refined between them.

TWO CANDIDATES, each the control's recipe otherwise, seeds 400 and 1:
  R  the repeat plane. A second input plane beside the spectrogram: every frame replaced by the average of
     the frames one or more loops before and after it. What repeats stays (chords, bass); what does not
     (the tune's turns, fills) fades. Same tempo and timing as the first plane.
  L  the loop alone. The model sees only one averaged turn of the loop, laid out over 50 frames whatever the
     tempo and repeated to fill the window: every loop looks alike in length, so the place of a chord in the
     loop is the same place in the picture. A second reader beside the control, not a replacement.

THE MEASURES, fixed here. Exact key on the 7,370 clips, 95 percent interval by X34's paired bootstrap; HELPS,
HARMS or NOT SHOWN.
  R  against the control's same two seeds (X69's screen, in kt_x69.py's tables).
  L  the control's two models and L's two averaged with equal weight, against the control's two with two
     ordinary extra models (X69's arm A, itself NOT SHOWN): what the loop adds beyond two more models. Beside
     it L alone and each mix against the control's two.
Beside both: each set, GTZAN by itself (the nearest to pop), the keys a fifth away. If either HELPS it is
trained on seeds 2 and 3 and confirmed on four before anything is said to work.

  python kt_x73.py selftest
  python kt_x69.py train <R|L> <400|1> --threads 1 ; python kt_x69.py read <R|L> ; python kt_x69.py tables
  python kt_x73.py tables        -> x73_loop_reader_results.md
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WIN, LO, HI, NEAR, K = 150, 12, 75, 0.9, 50

def period(W):
    """The loop length of a window (frames, bins), in frames; the window's own length if it is too short to tell."""
    T = len(W); hi = min(HI, T // 2)
    if hi < LO: return float(T)
    Z = W - W.mean(0); sq = (Z * Z).sum(1); n0 = 2 * LO - 1; n1 = min(2 * hi + 1, 2 * (T - 2)); r = np.full(n1 + 2, -np.inf)     # r[n]: the match at a slide of n / 2 frames
    for n in range(n0, n1 + 1):
        l = n // 2
        if n % 2 == 0: A, B, sa = Z[:-l], Z[l:], sq[:-l].sum()
        else: A, B, sa = Z[:-(l + 1)], 0.5 * (Z[l:-1] + Z[l + 1:]), sq[:-(l + 1)].sum()
        r[n] = float((A * B).sum() / (np.sqrt(sa * (B * B).sum()) + 1e-9))
    m = r[2 * LO:2 * hi + 1].max(); pick = 2 * LO + int(r[2 * LO:2 * hi + 1].argmax())
    for n in range(2 * LO, 2 * hi + 1):
        if r[n] >= NEAR * m and r[n] >= r[n - 1] and r[n] >= r[n + 1]: pick = n; break
    a, b, c = r[pick - 1], r[pick], r[pick + 1]; den = a - 2 * b + c
    d = 0.0 if not np.isfinite(a + c) or abs(den) < 1e-12 else float(np.clip(0.5 * (a - c) / den, -0.5, 0.5))
    return (pick + d) / 2
def _at(W, pos):
    """W read between frames at the positions pos (any shape) -> (values, valid)."""
    T = len(W); ok = (pos >= 0) & (pos <= T - 1); p = np.clip(pos, 0, T - 1); lo = np.minimum(np.floor(p).astype(int), T - 2) if T > 1 else np.zeros(p.shape, int); fr = (p - lo)[..., None].astype(np.float32)
    return ((1 - fr) * W[lo] + fr * W[np.minimum(lo + 1, T - 1)]) * ok[..., None], ok
def repeat(W, P):
    """R's plane: each frame the mean of the frames whole loops away from it (itself among them)."""
    T = len(W); n = int(np.ceil(T / P)); pos = np.arange(T)[:, None] + np.arange(-n, n + 1)[None, :] * P; v, ok = _at(W, pos)
    return (v.sum(1) / ok.sum(1)[:, None]).astype(np.float32)
def loop(W, P):
    """L's picture: one averaged turn of the loop over K frames, repeated to the window's length."""
    T = len(W); n = int(np.ceil(T / P)); pos = (np.arange(K)[:, None] / K + np.arange(n + 1)[None, :]) * P; v, ok = _at(W, pos)
    G = v.sum(1) / np.maximum(ok.sum(1), 1)[:, None]; return G[np.arange(T) % K].astype(np.float32)
def windows(T):
    """[(start, end)] covering T frames in windows of WIN; a tail under WIN // 2 joins the window before it."""
    if T <= WIN: return [(0, T)]
    cut = list(range(0, T, WIN)); 
    if T - cut[-1] < WIN // 2: cut.pop()
    return [(a, b) for a, b in zip(cut, cut[1:] + [T])]
def planes(x, kind):
    """A batch (N, 1, T, bins) as numpy -> the same shape holding, window by window, R's plane or L's picture."""
    out = np.empty_like(x)
    for i in range(x.shape[0]):
        for a, b in windows(x.shape[2]):
            W = x[i, 0, a:b]; P = period(W); out[i, 0, a:b] = repeat(W, P) if kind == "R" else loop(W, P)
    return out
def net(kind):
    import torch, torch.nn as nn, kt_cnn as C
    if kind == "L":
        class Loop(C.Net):
            def forward(self, x): return super().forward(torch.from_numpy(planes(x.detach().numpy(), "L")))
        return Loop()
    class Repeat(C.Net):
        def __init__(self):
            super().__init__(); self.norm = nn.BatchNorm2d(2); self.b1[0] = nn.Conv2d(2, self.b1[0].out_channels, 5, padding=2, bias=False)
        def forward(self, x): return super().forward(torch.cat([x, torch.from_numpy(planes(x.detach().numpy(), "R"))], 1))
    return Repeat()

def main_tables():
    import kt_x34 as X, kt_x4 as X4, kt_x35 as X35
    C_ = X.CACHE; R34 = np.load(os.path.join(C_, "x34_read.npz")); R37 = np.load(os.path.join(C_, "x37_read.npz")); RL = np.load(os.path.join(C_, "x69_read_L.npz")); RA = np.load(os.path.join(C_, "x69_read_A.npz"))
    va, yv = X.validation(); wts = X4.lean_weights(yv, X.share()); F = X35.have(); seeds = ("400", "1"); ln = np.concatenate([np.zeros(12), np.full(12, X.lean_of(1))])
    sets = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"), ("F", "F")); y = {k: np.array([s["y"] for s in F]) if k == "F" else np.asarray(X.outside(k)[1]) for k, _ in sets}
    Y = np.concatenate([y[k] for k, _ in sets]); which = np.concatenate([[k] * len(y[k]) for k, _ in sets])
    src = {"C": lambda k, s: R34[f"r1_{s}/{k}"] if k != "F" else R37[f"C{s}/F"], "L": lambda k, s: RL[f"{s}/{k}"], "A": lambda k, s: RA[f"{s}/{k}"]}
    def reader(names):
        sc = lambda k: X.lsm(np.mean([src[n](k, s) for n in names for s in seeds], axis=0)) + ln
        T = X4.temperature(sc("va"), yv, wts); return np.concatenate([np.exp(X.lsm(sc(k) / T)) for k, _ in sets]).argmax(1)
    a = {n: reader(n) for n in ("C", "L", "CL", "CA")}; ok = {n: v == Y for n, v in a.items()}; pc = lambda v: f"{100 * np.mean(v):.1f}"; fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"
    fifth = lambda v: ((v // 12) == (Y // 12)) & np.isin((v % 12 - Y % 12) % 12, (5, 7)); d = X.boot(ok["CL"], ok["CA"]); verdict = "HELPS" if d[1] > 0 else "HARMS" if d[2] < 0 else "NOT SHOWN"
    title = {"C": "the control's two", "L": "L's two alone", "CL": "the control's two with L's two", "CA": "the control's two with two ordinary models (arm A)"}
    lines = ["# Key trial X73: the loop alone as a second reader (written by kt_x73.py tables)", "", f"Seeds 400 and 1; {len(Y)} clips. R, the repeat plane, is in `x69_six_changes_results.md`.", "",
             "| reader | exact key | minus the control's two | GTZAN | a fifth away |", "|---|---:|---|---:|---:|"]
    for n in ("C", "L", "CL", "CA"): lines.append(f"| {title[n]} | {pc(ok[n])} | {'' if n == 'C' else fmt(X.boot(ok[n], ok['C']))} | {pc(ok[n][which == 'gtzan'])} | {pc(fifth(a[n]))} |")
    lines += ["", f"**The measure: the control with L, minus the control with two ordinary models: {fmt(d)}; {verdict}.**"]
    print("\n".join(lines)); open(os.path.join(HERE, "x73_loop_reader_results.md"), "w").write("\n".join(lines) + "\n")
def selftest():
    rng = np.random.default_rng(3); B = 20; P = 37.5; base = rng.random((400, B)).astype(np.float32)
    turn = lambda t: _at(base[:60], np.asarray((t % P) / P * 40.0))[0]                     # a smooth pattern that repeats every 37.5 frames
    W = np.array([turn(t) for t in range(150)], np.float32); noisy = W + 0.3 * rng.standard_normal(W.shape).astype(np.float32)
    p = period(noisy); assert abs(p - P) < 0.4, p
    r = repeat(noisy, p); assert r.shape == W.shape and np.abs(r - W).mean() < 0.75 * np.abs(noisy - W).mean(), (np.abs(r - W).mean(), np.abs(noisy - W).mean())
    g = loop(W, P); assert g.shape == W.shape and np.allclose(g[:K], g[K:2 * K]) and np.abs(g[10] - turn(10 / K * P)).max() < 0.15
    assert period(np.ones((10, B), np.float32)) == 10.0 and windows(150) == [(0, 150)] and windows(370) == [(0, 150), (150, 370)] and windows(380) == [(0, 150), (150, 300), (300, 380)] and windows(16) == [(0, 16)]
    import torch
    for kind in ("R", "L"):
        m = net(kind); m.eval(); x = torch.from_numpy(rng.random((2, 1, 380, 126)).astype(np.float32)); o = m(x); assert o.shape == (2, 24) and torch.isfinite(o).all()
        m2 = net(kind); m2.load_state_dict(m.state_dict()); assert m(torch.from_numpy(rng.random((1, 1, 16, 126)).astype(np.float32))).shape == (1, 24)
    print("selftest passed")
if __name__ == "__main__":
    a = sys.argv[1:2]
    if a == ["tables"]: main_tables()
    elif a == ["selftest"]: selftest()
    else: print(__doc__)
