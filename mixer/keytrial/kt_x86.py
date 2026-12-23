#!/usr/bin/env python3
"""Key look X86 (no verdict, nothing ships): the song's picture beside two pure pictures. The owner's idea: when Deckie is
torn between two keys, make a pure picture of each home, set the song's whole picture beside both, and take the closer.

THE THREE PICTURES. The song's is its average spectrogram, moved so the key asked about has its home note on A (kt_x74.lined), once
for each of the two keys. The pure ones are made by rule from tones and go through Deckie's own picture maker, moved alike:
  chord   the home chord alone, with its bass
  key     home, fourth, home, fifth, home: the clips the owner heard, all seven notes with home weighing most
CLOSENESS, four ways: the whole picture; the picture folded to twelve notes; the lowest two octaves (the bass); and the model's own
eyes, the last inner layer of the shipped file on each picture. Each is a correlation; for the last, the average
song's view is taken out first, as those numbers do not center on zero.
ON: F's songs where X79's rule shows a pair that holds the label (looked at freely), and X38's the same way. Alone, and beside
Deckie's own lead with weights fitted in ten folds on the same songs.
  python kt_x86.py read x38        X38's lined-up pictures (F's are X74's)
  python kt_x86.py tables          -> x86_pure_pictures_look.md
  python kt_x86.py read F          every song's twelve notes at its own tuning (for bar and home; needs kt_x88.py read)
  python kt_x86.py home            how loud the home note is, right and wrong -> x86_quiet_home_look.md
  python kt_x86.py bar             the picture squashed to one bar of twelve notes, on every song of F -> x86_one_bar_look.md
"""
import os, sys
import numpy as np
import kt_x74 as A, kt_x78 as K, kt_x79 as X, kt_x85 as V
HERE = os.path.dirname(os.path.abspath(__file__)); pc = V.pc

def play(kind, mode):
    """the pure sound of a key whose home is A, as the clips were made"""
    import kt_extract as E
    third = 4 if mode == 0 else 3; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    def note(m, s, g): t = np.arange(int(E.SR * s)) / E.SR; return g * sum(np.sin(2 * np.pi * hz(m) * k * t) * a * np.exp(-t * (.8 + .5 * k)) for k, a in ((1, 1), (2, .45), (3, .22), (4, .1), (5, .05)))
    def chord(r): return note(r - 12, 1.3, .5) + sum(note(r + i, 1.3, .2) for i in (0, third, 7)) + note(r + 12, 1.3, .3)
    y = np.concatenate([chord(45 + d) for d in ((0,) if kind == "chord" else (0, 5, 0, 7, 0, 0))]); return (y / np.abs(y).max()).astype(np.float32)
def pure(kind):
    """-> the two modes' average picture (2, 126) and the model's inner view (2, 96), home on A"""
    import kt_extract as E, kt_cnn as C, kt_x10 as X10
    L = [np.concatenate([E.logspec(play(kind, m))] * 4).astype(np.float32) for m in (0, 1)]; B = [C.crop(l) for l in L]; flat = X10.published()[0]; return np.array([b.mean(0) for b in B]), np.array([A.net(b[None], flat)[1][0] for b in B])
def fold12(S):
    """twelve notes from five whole octaves. Corrected Dec 23: the first run summed all 126 bins, five octaves and three notes, so the
    note the picture was lined up on and the two above it counted six times and the others five"""
    return np.stack([S[..., [b for b in range(120) if b // 2 % 12 == p]].sum(-1) for p in range(12)], -1)
def corr(a, b): a = a - a.mean(-1, keepdims=True); b = b - b.mean(-1, keepdims=True); return (a * b).sum(-1) / (np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1) + 1e-9)
def closeness(S, I, mode, mid):
    """a song's pictures lined up on one key, that key's mode -> {way: closeness to that key's pure picture}"""
    out = {}
    for kind in ("chord", "key"):
        p, q = pure(kind); out |= {f"{kind}, whole picture": corr(S, p[mode]), f"{kind}, twelve notes": corr(fold12(S), fold12(p)[mode]), f"{kind}, bass": corr(S[:, :48], p[mode][:, :48]), f"{kind}, the model's eyes": corr(I - mid, q[mode] - mid)}
    return out
def _x38(p): return A._one((p, []))
def _notes(j):
    """a song's twelve notes, C first: the picture at the song's own tuning (X64's rule), only the rows that sit on a note, each above the middle of the
    octave around it. Corrected Dec 23: folding two rows a note from the untuned picture gave a flat song's notes to the note below"""
    import kt_cnn as C
    L = C.crop(np.load(j)["L"].astype(np.float32)); w = np.lib.stride_tricks.sliding_window_view(np.pad(L, ((0, 0), (6, 6)), mode="edge"), 13, axis=1); m = np.maximum(L - np.partition(w, 6, axis=2)[:, :, 6], 0).mean(0)
    return np.roll(m[0:120:2].reshape(5, 12).sum(0), 9)
def main_read():
    import kt_x38 as X38
    from multiprocessing import Pool
    if "F" in sys.argv:
        import kt_x35 as X35, kt_x64 as T
        r = np.load(A.cache("x88_F.npz"))["r"]; ps = [os.path.join(T.OUT, f"{s['id']}.npz") if q >= T.CONC else X35.feat(str(s["id"])) for s, q in zip(X35.have(), r)]
        with Pool(4) as pool: np.savez(A.cache("x86_notes_F.npz"), c=np.array(pool.map(_notes, ps, chunksize=32)))
        return print("F read")
    with Pool(4) as pool: R = pool.map(_x38, [X38.feat(t["id"]) for t in X38.tracks()], chunksize=4)
    np.savez(A.cache("x86_x38.npz"), cand=np.array([r[1] for r in R]), spectrum=np.array([r[3] for r in R]), inner=np.array([r[4] for r in R])); print(len(R), "read")
def main_tables():
    import kt_x35 as X35, kt_x38 as X38, kt_x63 as K63
    v2 = K63.fmakv2(); Z8 = np.load(A.cache("x79_x38.npz")); D = (("F, free songs", np.array([v2[str(s["id"])] for s in X35.have()]), X.blend(np.load(A.cache("x75_first.npz"))["whole"], np.load(A.cache("x76_F.npz"))["R"][:, 0], X.WEIGHTS), "x74_F.npz"), ("X38, one producer's tracks", np.array([t["key"] for t in X38.tracks()]), X.blend(Z8["whole"], Z8["chords"], X.WEIGHTS), "x86_x38.npz")); L = ["# Key look X86: the song's picture beside two pure pictures (written by kt_x86.py tables)"]
    for nm, y, P, file in D:
        z = np.load(A.cache(file)); n = np.arange(len(y)); a, q, _, _ = K.shown(P); two = (P[n, a] < X.CUTS[0]) & (P[n, a] + P[n, q] >= X.CUTS[1]) & ((y == a) | (y == q)); pa, pq = z["cand"] == a[:, None], z["cand"] == q[:, None]; I = two & pa.any(1) & pq.any(1); t = y == a; mid = z["inner"].reshape(-1, 96).mean(0); ca = closeness(z["spectrum"][n, pa.argmax(1)].astype(float), z["inner"][n, pa.argmax(1)], a // 12, mid); cq = closeness(z["spectrum"][n, pq.argmax(1)].astype(float), z["inner"][n, pq.argmax(1)], q // 12, mid); rel = a // 12 != q // 12
        base = np.c_[np.log(P[n, a]) - np.log(P[n, q]), (q - a) % 12 == 7, (q - a) % 12 == 5, (a < 12) & (q >= 12), (a >= 12) & (q < 12)].astype(float); fold = np.random.default_rng(5).integers(0, 10, len(y))
        def both(vs):
            G = np.c_[base, vs]; G[:, 5:] /= G[I, 5:].std(0) + 1e-9; s = np.zeros(len(y))
            for k in range(10): s[fold == k] = G[fold == k] @ V.fit(G[I & (fold != k)], t[I & (fold != k)] * 1.)
            return X.f(A.boot((((s > 0) == t) * 1. - t)[I]))
        L += ["", f"## {nm}", "", f"{two.sum()} pairs, {I.sum()} with both keys lined up; Deckie's first pick is right on {pc(t[I])} (fifths {pc(t[I & ~rel])}, relatives {pc(t[I & rel])}).", "", "| the pure picture, and how it is compared | the closer one is right | fifths | relatives | with Deckie's lead, minus the first pick |", "|---|---:|---:|---:|---|"]; dv = {k: ca[k] - cq[k] for k in ca}
        for k, v in dv.items(): ok = (v > 0) == t; L.append(f"| {k} | {pc(ok[I])} | {pc(ok[I & ~rel])} | {pc(ok[I & rel])} | {both(v[:, None])} |")
        L.append(f"| all eight together | | | | {both(np.stack(list(dv.values()), 1))} |"); L.append(f"| Deckie's lead alone, refitted | | | | {both(np.zeros((len(y), 0)))} |")
    open(os.path.join(HERE, "x86_pure_pictures_look.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def main_bar():
    """all time gone: the closest pure key, and a small reader taught on F's own bars in ten folds (a ceiling, never to ship)"""
    import torch, kt_x35 as X35, kt_x63 as K63
    v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in X35.have()]); n = np.arange(len(y)); w = np.load(A.cache("x75_first.npz"))["whole"]; P = X.blend(w, np.load(A.cache("x76_F.npz"))["R"][:, 0], X.WEIGHTS); ch = np.load(A.cache("x86_notes_F.npz"))["c"].astype(float);      # C first
    L = ["# Key look X86: the song squashed into one bar (written by kt_x86.py bar)", "", f"F, {len(y)} songs, one key on every song. The bar is the song's average picture folded to twelve notes.", "", "| reader | right |", "|---|---:|"]
    for kind, nm in (("chord", "the closest of 24 pure home chords"), ("key", "the closest of 24 pure keys")): p = fold12(pure(kind)[0]); L.append(f"| {nm} | {pc(np.stack([corr(ch, np.roll(p[k // 12], k % 12)[None]) for k in range(24)], 1).argmax(1) == y)} |")
    V1 = torch.tensor((ch - ch.mean(1, keepdims=True)) / ch.std(1, keepdims=True), dtype=torch.float32); R = torch.stack([torch.roll(V1, -k, 1) for k in range(12)], 1); Y = torch.tensor(y); fold = np.random.default_rng(5).integers(0, 10, len(y)); LP = torch.tensor(np.log(P + 1e-12), dtype=torch.float32); B, J = np.zeros((len(y), 24)), np.zeros((len(y), 24))
    for g in range(10):
        tr, te = torch.tensor(np.flatnonzero(fold != g)), np.flatnonzero(fold == g)
        for out, use in ((B, 0.), (J, 1.)):
            torch.manual_seed(0); m = torch.nn.Sequential(torch.nn.Linear(12, 32), torch.nn.ELU(), torch.nn.Linear(32, 2)); o = torch.optim.Adam(m.parameters(), lr=.01, weight_decay=1e-3); say = lambda i: use * LP[i] + m(R[i]).permute(0, 2, 1).reshape(len(i), 24)
            for _ in range(250): l = torch.nn.functional.cross_entropy(say(tr), Y[tr]); o.zero_grad(); l.backward(); o.step()
            with torch.no_grad(): out[te] = say(torch.tensor(te)).numpy()
    a, q, _, _ = K.shown(P); t = a == y; I = (P[n, a] < X.CUTS[0]) & (P[n, a] + P[n, q] >= X.CUTS[1]) & (t | (y == q)); b = J.argmax(1) == y; tie = lambda M: ((M[n, a] > M[n, q]) == t)[I]
    L += [f"| a small reader taught on these songs' bars, ten folds | {pc(B.argmax(1) == y)} |", f"| the shipped file | {pc(w.argmax(1) == y)} |", f"| X79's blend | {pc(t)} |", f"| X79's blend corrected by that small reader | {pc(b)}, {X.f(A.boot(b * 1. - t))} |", "", f"On the {I.sum()} close calls the first pick is right on {pc(t[I])}, the taught bar on {pc(tie(B))}, both together on {pc(tie(J))}, {X.f(A.boot(tie(J) * 1. - t[I]))}."]
    open(os.path.join(HERE, "x86_one_bar_look.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def main_home():
    """after the owner asked for ten songs' bars side by side (Dec 23): is home quiet when Deckie is wrong, is the label right there, and what does say home? A look"""
    import csv, kt, kt_x35 as X35, kt_x63 as K63, kt_x76 as Q
    ids = [str(s["id"]) for s in X35.have()]; v2 = K63.fmakv2(); y = np.array([v2[i] for i in ids]); P = X.blend(np.load(A.cache("x75_first.npz"))["whole"], np.load(A.cache("x76_F.npz"))["R"][:, 0], X.WEIGHTS); a = P.argmax(1); n = np.arange(len(y)); ok = a == y; pc = lambda v: f"{100 * np.mean(v):.1f}"
    ap = {z["id"]: kt.key_of(z["apple"]) if z["apple"] else None for z in csv.DictReader(open(os.path.join(HERE, "x36_clips_fmak.tsv")), delimiter="\t")}; b = np.array([-1 if ap.get(i) is None else ap[i] for i in ids]); g = b >= 0; al = b == y
    c = np.load(A.cache("x86_notes_F.npz"))["c"].astype(float); home = (-c).argsort(1).argsort(1)[n, y % 12]; seven = np.array([k if k < 12 else (k % 12 + 3) % 12 for k in range(24)]); M = np.array([[(p - k) % 12 in (0, 2, 4, 5, 7, 9, 11) for p in range(12)] for k in range(12)], float); F = c / c.sum(1, keepdims=True) @ M.T; lab = F[n, seven[y]]; trail = F.max(1) - lab; step = (F.argmax(1) - seven[y]) % 12
    L = ["# Key look X86: is home quiet when Deckie is wrong? (written by kt_x86.py home)", "", f"F, {len(y)} songs, the corrected sheet, X79's blend right on {pc(ok)}. Each song's twelve notes at its own tuning, ranked by loudness.", "", "| the labelled key's home note is | songs | Deckie right | Apple right | both name one other key |", "|---|---:|---:|---:|---:|"]
    for nm, m in [("the loudest", home == 0), ("second", home == 1), ("third", home == 2), ("fourth", home == 3), ("fifth", home == 4), ("sixth or lower", home > 4)]: L.append(f"| {nm} | {m.sum()} | {pc(ok[m])} | {pc(al[m & g])} | {pc(((a == b) & ~ok)[m & g])} |")
    bad, q = trail > .15, home > 3; L += ["", "## Is the label right there?", "", f"Judged by the notes alone, no reader asked: on {bad.sum()} songs ({pc(bad)} percent) the labelled key's seven notes hold at least 15 points less of the sound than the best seven do; {(bad & q).sum()} of them are among the {q.sum()} whose home is not in the four loudest. Deckie is right on {pc(ok[bad])} percent of them, Apple on {pc(al[bad & g])}; on the rest of F, {pc(ok[~bad & g])} and {pc(al[~bad & g])}.",
      f"The notes sit a half step below the label on {(bad & (step == 11)).sum()} of them, a half step above on {(bad & (step == 1)).sum()}, six half steps away on {(bad & (step == 6)).sum()}.", "", "## What does say home?", "", "| songs | how many | Deckie names home | Apple | the first chord is home | the last chord is |", "|---|---:|---:|---:|---:|---:|"]
    r = V.heard("F"); f0, f1 = (np.array([s[j] % 12 if s else -1 for s in r]) for j in (0, -1)); fit = trail <= .05
    for nm, m in ((f"F, home not in the four loudest, the label fits the notes", q & fit), ("F, home in the four loudest, the label fits", ~q & fit)): L.append(f"| {nm} | {m.sum()} | {pc(a[m] % 12 == y[m] % 12)} | {pc(b[m & g] % 12 == y[m & g] % 12)} | {pc(f0[m] == y[m] % 12)} | {pc(f1[m] == y[m] % 12)} |")
    w = []
    for _, s, k in Q.sheets(): s = s[s >= 0]; t = np.bincount(s, minlength=24); v = np.array([sum(t[z] for z in range(24) if (p - z) % 12 in ((0, 4, 7) if z < 12 else (0, 3, 7))) for p in range(12)]); w.append(((v > v[0]).sum() > 3, s[0] % 12 == 0, s[-1] % 12 == 0))
    w = np.array(w); L.append(f"| the open chord sheets, home not among the four most played notes | {w[:, 0].sum()} of {len(w)} | | | {pc(w[w[:, 0], 1])} | {pc(w[w[:, 0], 2])} |"); L.append(f"| the open chord sheets, the rest | {(~w[:, 0]).sum()} | | | {pc(w[~w[:, 0], 1])} | {pc(w[~w[:, 0], 2])} |")
    open(os.path.join(HERE, "x86_quiet_home_look.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__": {"read": main_read, "tables": main_tables, "bar": main_bar, "home": main_home}[(sys.argv[1:] or ["tables"])[0]]()
