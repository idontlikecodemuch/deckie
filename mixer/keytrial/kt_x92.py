#!/usr/bin/env python3
"""Key trial X92: a second opinion from twelve numbers. A song's notes, folded at its own tuning. Evaluation only; nothing ships here.

WHY. Folded properly (each song at its own tuning, only the rows that sit on a note, each above the middle of the octave around it), twelve numbers a song and a tiny reader
taught on F's own songs in ten folds are right on 65.6 percent of F, the shipped file on 66.1, and correcting X79's blend with that reader gave +0.8 (+0.1 to +1.5)
(`x86_one_bar_look.md`). That reader learned F's own habits, so it proves nothing and may not ship. This trial teaches one on songs a shipped model may
learn from, and asks F once.

THE SONGS IT LEARNS FROM: the 373 FMAK songs (371 could be read) under CC BY, CC0 or public domain (their audio, tuned by X64's rule) and X38's 265 producer tracks (CC BY, CC0; only their plain
pictures are kept, and they are made in tune). Whole songs, human keys.

THE READER, every home read by the same numbers. Input: the twelve notes, or those and the twelve of the bass alone (below 220 Hz). Shape: straight to major and minor,
or through 8 or 32 hidden numbers; five starts averaged. The input and shape with the lowest log loss in ten folds of the 638 is taken. Nothing is chosen on F.
THE SAY. X79's blend stays as it is; the reader's log-probabilities are added with one weight, fitted by likelihood on X38 with the reader's held-out answers
(the shipped file learned from the FMAK songs, so they cannot set it), and one minor lean, set without labels so that the 638 songs are called minor as often as before.

THE TEST, fixed before a score of this reader was made: F's 4,659 songs, the corrected sheet, one key on every song, the new blend minus X79's, paired bootstrap, 95 percent.
HELPS above zero, HARMS below, NOT SHOWN otherwise. Also: the reader alone; Apple on the songs it read; X79's rule of one key or a pair; the songs whose label
does not fit the notes left out.
WHAT FOLLOWS. HELPS: X80's mixes, then one frozen run on the owner's library. Otherwise the twelve numbers stay a picture and are not built.

  python kt_x92.py bars [--jobs 4]    -> cache/x92_open.npz, x92_F.npz
  python kt_x92.py choose             -> cache/x92.pt: the reader, its say, its lean (from the 638 only)
  python kt_x92.py tables             -> x92_twelve_numbers_results.md
"""
import os, sys
import numpy as np
import kt, kt_x64 as T, kt_x74 as A, kt_x76 as Q, kt_x79 as X
HERE = os.path.dirname(os.path.abspath(__file__))

def bars(L):
    """a picture (frames, all bands) -> its twelve notes and its bass's, C first"""
    import kt_cnn as C
    L = C.crop(L.astype(np.float32)); w = np.lib.stride_tricks.sliding_window_view(np.pad(L, ((0, 0), (6, 6)), mode="edge"), 13, axis=1); m = np.maximum(L - np.partition(w, 6, axis=2)[:, :, 6], 0).mean(0)[0:120:2].reshape(5, 12); return np.r_[np.roll(m.sum(0), 9), np.roll(m[:2].sum(0), 9)]
def _file(p): return bars(np.load(p)["L"])
def _audio(p):
    import key_parity as KP, kt_extract as KE
    try: y, _ = KP.load44(p)
    except Exception as e: return print(os.path.basename(p), type(e).__name__, flush=True)                      # broken files, left out as kt_x79.py left them out
    S = T.spectra(y); d, r = T.tuning(S); return bars(np.log1p(S @ (T.bank(d) if r >= T.CONC else KE.filterbank()).T))
def main_bars(jobs):
    from multiprocessing import Pool
    import kt_ship as KS, kt_x35 as X35, kt_x38 as X38
    U = KS.fmak_usable(); f = sorted(U); D = X38.tracks(); z = np.load(A.cache("x88_F.npz"))["r"]; F = [os.path.join(T.OUT, f"{s['id']}.npz") if q >= T.CONC else X35.feat(str(s["id"])) for s, q in zip(X35.have(), z)]
    with Pool(jobs) as p: a = p.map(_audio, [U[i]["path"] for i in f], chunksize=4); keep = [k for k, v in enumerate(a) if v is not None]; f, a = [f[k] for k in keep], [a[k] for k in keep]; b = p.map(_file, [X38.feat(t["id"]) for t in D], chunksize=8); c = p.map(_file, F, chunksize=32)
    np.savez(A.cache("x92_open.npz"), c=np.array(a + b), y=np.array([U[i]["key"] for i in f] + [t["key"] for t in D]), own=np.r_[np.zeros(len(f)), np.ones(len(D))]); np.savez(A.cache("x92_F.npz"), c=np.array(c)); print(len(a), len(b), len(c))
def turn(c, bass):
    """(songs, 24) -> (songs, 12 homes, inputs), each bar with mean 0 and spread 1"""
    import torch
    s = lambda v: torch.tensor((v - v.mean(1, keepdims=True)) / np.maximum(v.std(1, keepdims=True), 1e-9), dtype=torch.float32); r = lambda v: torch.stack([torch.roll(v, -k, 1) for k in range(12)], 1)
    return torch.cat([r(s(c[:, :12])), r(s(c[:, 12:]))], 2) if bass else r(s(c[:, :12]))
def teach(R, y, hidden, starts=5):
    import torch
    out = []
    for q in range(starts):
        torch.manual_seed(q); n = R.shape[2]; m = torch.nn.Sequential(torch.nn.Linear(n, hidden), torch.nn.ELU(), torch.nn.Linear(hidden, 2)) if hidden else torch.nn.Linear(n, 2); o = torch.optim.Adam(m.parameters(), lr=.01, weight_decay=1e-3); Y = torch.tensor(y)
        for _ in range(300): l = torch.nn.functional.cross_entropy(m(R).permute(0, 2, 1).reshape(len(R), 24), Y); o.zero_grad(); l.backward(); o.step()
        out.append(m)
    return out
def read(ms, R):
    import torch
    with torch.no_grad(): return Q.lsm(np.mean([torch.log_softmax(m(R).permute(0, 2, 1).reshape(len(R), 24), 1).numpy() for m in ms], 0).astype(float))
def new(P, b, say, lean): return np.log(P + 1e-12) + say * b + lean * (np.arange(24) >= 12)
def main_choose():
    import torch
    Z = np.load(A.cache("x92_open.npz")); y, own, n = Z["y"], Z["own"] > 0, np.arange(len(Z["y"])); fold = np.random.default_rng(92).permutation(len(y)) % 10; best = None
    for bass in (False, True):
        for hidden in (0, 8, 32):
            R = turn(Z["c"], bass); H = np.zeros((len(y), 24))
            for g in range(10): H[fold == g] = read(teach(R[fold != g], y[fold != g], hidden), R[fold == g])
            loss = -H[n, y].mean(); print(f"bass {bass}, hidden {hidden}: log loss {loss:.3f}, right {100 * np.mean(H.argmax(1) == y):.1f}, X38 {100 * np.mean(H.argmax(1)[own] == y[own]):.1f}", flush=True)
            if best is None or loss < best[0]: best = (loss, bass, hidden, H)
    _, bass, hidden, H = best; O, G = np.load(A.cache("x79_x38.npz")), np.load(A.cache("x79_fmak.npz")); P = X.blend(O["whole"], O["chords"], X.WEIGHTS); yo = y[own]; grid = np.arange(0, 2.01, .02)
    like = [Q.lsm(new(P, H[own], s, 0))[np.arange(len(yo)), yo].mean() for s in grid]; say = float(grid[int(np.argmax(like))]); PF = X.blend(G["whole"], G["chords"], X.WEIGHTS)
    if len(PF) != (~own).sum(): print("the blend read", len(PF), "of", (~own).sum(), "FMAK songs: the lean is set on X38 and on those that line up"); 
    W = np.r_[PF, P]; B = np.r_[H[~own][:len(PF)], H[own]] if len(PF) == (~own).sum() else None
    if B is None: W, B = P, H[own]
    want = (W.argmax(1) >= 12).mean(); lg = np.arange(-1, 1.01, .01); sh = np.array([(new(W, B, say, l).argmax(1) >= 12).mean() for l in lg]); hit = lg[np.abs(sh - want) == np.abs(sh - want).min()]; lean = round(float(hit.mean()), 2)
    ms = teach(turn(Z["c"], bass), y, hidden); torch.save(dict(bass=bass, hidden=hidden, say=say, lean=lean, m=[m.state_dict() for m in ms]), A.cache("x92.pt")); print("taken: bass", bass, "hidden", hidden, "say", say, "lean", lean, "| X38, held out:", round(100 * np.mean(P.argmax(1) == yo), 1), "->", round(100 * np.mean(new(P, H[own], say, lean).argmax(1) == yo), 1))
def reader():
    import torch
    d = torch.load(A.cache("x92.pt")); n = 24 if d["bass"] else 12; ms = []
    for s in d["m"]: m = torch.nn.Sequential(torch.nn.Linear(n, d["hidden"]), torch.nn.ELU(), torch.nn.Linear(d["hidden"], 2)) if d["hidden"] else torch.nn.Linear(n, 2); m.load_state_dict(s); ms.append(m)
    return d, ms
def main_tables():
    import csv, kt_x35 as X35, kt_x63 as K63
    ids = [str(s["id"]) for s in X35.have()]; v2 = K63.fmakv2(); y = np.array([v2[i] for i in ids]); d, ms = reader(); c = np.load(A.cache("x92_F.npz"))["c"]; b = read(ms, turn(c, d["bass"])); w = np.load(A.cache("x75_first.npz"))["whole"]; P = X.blend(w, np.load(A.cache("x76_F.npz"))["R"][:, 0], X.WEIGHTS); N = np.exp(Q.lsm(new(P, b, d["say"], d["lean"]))); pc = lambda v: f"{100 * np.mean(v):.1f}"
    ap = {z["id"]: kt.key_of(z["apple"]) if z["apple"] else None for z in csv.DictReader(open(os.path.join(HERE, "x36_clips_fmak.tsv")), delimiter="\t")}; q = np.array([-1 if ap.get(i) is None else ap[i] for i in ids]); g = q >= 0; ok = lambda M: (M.argmax(1) == y) * 1.; r = A.boot(ok(N) - ok(P))
    sv = np.array([k if k < 12 else (k % 12 + 3) % 12 for k in range(24)]); M = np.array([[(p - k) % 12 in (0, 2, 4, 5, 7, 9, 11) for p in range(12)] for k in range(12)], float); F = c[:, :12] / c[:, :12].sum(1, keepdims=True) @ M.T; fit = F.max(1) - F[np.arange(len(y)), sv[y]] <= .15
    L = ["# Key trial X92: a second opinion from twelve numbers (written by kt_x92.py tables)", "", f"The reader: {'the notes and the bass' if d['bass'] else 'the twelve notes'}, {d['hidden'] or 'no'} hidden numbers; its say {d['say']:.2f}, minor lean {d['lean']:+.2f}, all from 638 songs we may learn from.", "", f"| F, {len(y)} songs, one key on every song | right | says minor | on the {(g & fit).sum()} Apple read whose label fits the notes |", "|---|---:|---:|---:|"]
    for nm, Z in (("the reader alone", b), ("the shipped file", w), ("X79's blend", P), ("X79's blend and the reader", N)): L.append(f"| {nm} | {pc(ok(Z))} | {pc(Z.argmax(1) >= 12)} | {pc(ok(Z)[g & fit])} |")
    L += [f"| Apple (the {g.sum()} it read; the blend there {pc(ok(P)[g])}, with the reader {pc(ok(N)[g])}) | {pc((q == y)[g])} | {pc(q[g] >= 12)} | {pc((q == y)[g & fit])} |", "", f"The new blend minus X79's: {X.f(r)}. **Verdict by the plan: {X.word(r)}.** Minus Apple on the songs it read: {X.f(A.boot((ok(N) - (q == y))[g]))}; X79's blend minus Apple: {X.f(A.boot((ok(P) - (q == y))[g]))}.", "", "| X79's rule of one key or a pair | songs with an answer | the answer holds the right key |", "|---|---:|---:|"]
    for nm, Z in (("X79's blend", P), ("and the reader", N)): s1, s2, h = X.rule(Z, y, *X.CUTS); L.append(f"| {nm} | {pc(s1 | s2)} | {pc(h[s1 | s2])} |")
    open(os.path.join(HERE, "x92_twelve_numbers_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["bars"]: main_bars(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif a[:1] == ["choose"]: main_choose()
    elif a[:1] == ["tables"]: main_tables()
    else: print(__doc__)
