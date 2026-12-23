#!/usr/bin/env python3
"""Key look X85 (no verdict, nothing ships): can a song's last two chords break the tie between two shown keys? The owner's idea.
The chords are X76's H (kt_x84.py hear), a chord counting once it is held 1.6 s. The two keys are X79's pick and its likeliest
neighbor, on the songs where X79's rule shows a pair and the pair holds the label. The first chord is measured beside the last.
F was looked at freely here: whatever wins on F is only a reason to look elsewhere, which is why X38 is read too.

THE FIRST CHORD ON X80's MIXES (fixed and committed after F and X38 were seen and before a mix was fetched for it). On F the first chord with a
say of 0.5 gives +4.3 on every song; on X38 +0.0; openings have failed on the owner's library twice (X63, X77). X80's 135 mixes by 54 makers
are the one labelled set not yet asked. The measure: X79's blend with the first chord at 0.5, weights from the chord sheets, minus X79's
blend, X80's own hit rule, interval over makers: HELPS, HARMS or NOT SHOWN. Testing only: most are NonCommercial.

  python kt_x85.py tables        -> x85_endings_look.md
  python kt_x85.py fetch         the mixes again, one at a time with a pause; chords kept, sound deleted
  python kt_x85.py mixes         -> x85_mixes_results.md
"""
import os, sys
import numpy as np
import kt_x74 as A, kt_x76 as Q, kt_x78 as K, kt_x79 as X
HERE = os.path.dirname(os.path.abspath(__file__)); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"

def runs(p, sure=.5, least=2):
    c = np.where(p.max(1) >= sure, p.argmax(1), -1); e = np.r_[0, np.flatnonzero(np.diff(c)) + 1, len(c)]; return [int(c[i]) for i, j in zip(e[:-1], e[1:]) if c[i] >= 0 and j - i >= least]
def notes(k):
    """the six plain chords of a key; a key and its relative have the same six"""
    r = k % 12 if k < 12 else (k % 12 + 3) % 12; return {r, (r + 5) % 12, (r + 7) % 12, (r + 9) % 12 + 12, (r + 2) % 12 + 12, (r + 4) % 12 + 12}
CLUES = {"the last chord is one key's home chord": lambda r, a, b: sum((c == a) - (c == b) for c in r[-1:]), "either of the last two chords is": lambda r, a, b: sum((c == a) - (c == b) for c in r[-2:]),
         "the last two chords fit one key's notes better": lambda r, a, b: sum((c in notes(a)) - (c in notes(b)) for c in r[-2:]), "the first chord is one key's home chord": lambda r, a, b: sum((c == a) - (c == b) for c in r[:1])}
def heard(w): z = np.load(A.cache(f"x84_heard_{w}.npz")); return [runs(h) for h in np.split(z["p"].astype(float), np.cumsum(z["n"])[:-1])]
def fit(G, t, r=3.):
    b = np.zeros(G.shape[1])
    for _ in range(30): m = 1 / (1 + np.exp(-np.clip(G @ b, -30, 30))); b += np.linalg.solve((G * (m * (1 - m))[:, None]).T @ G + r * np.eye(len(b)), G.T @ (t - m) - r * b)
    return b
def table(r, y, P):
    n = np.arange(len(y)); a, q, _, _ = K.shown(P); I = (P[n, a] < X.CUTS[0]) & (P[n, a] + P[n, q] >= X.CUTS[1]) & ((y == a) | (y == q)); t = y == a; fold = np.random.default_rng(5).integers(0, 10, len(y)); base = np.c_[np.log(P[n, a]) - np.log(P[n, q]), (q - a) % 12 == 7, (q - a) % 12 == 5, (a < 12) & (q >= 12), (a >= 12) & (q < 12)].astype(float)
    L = [f"{I.sum()} pairs; Deckie's first pick is right on {pc(t[I])}.", "", "| clue | says something, percent of pairs | right when it does | Deckie's first pick on those | both together, minus the first pick alone |", "|---|---:|---:|---:|---|"]
    for nm, f in CLUES.items():
        v = np.array([f(r[k], int(a[k]), int(q[k])) for k in n], float); m = I & (v != 0); G = np.c_[base, v]; s = np.zeros(len(y))
        for z in range(10): s[fold == z] = G[fold == z] @ fit(G[I & (fold != z)], t[I & (fold != z)] * 1.)
        L.append(f"| {nm} | {100 * m.sum() / I.sum():.1f} | {pc((v[m] > 0) == t[m])} | {pc(t[m])} | {X.f(A.boot((((s > 0) == t) * 1. - t)[I]))} |")
    return L
def sheet():
    """how often songs of each mode begin on each chord, from the open chord sheets alone; one part in five misheard"""
    T = np.ones((2, 24))
    for _, s, m in Q.sheets(): T[m, s[s >= 0][0]] += 1
    return .8 * T / T.sum(1, keepdims=True) + .2 / 24
def main_tables():
    import kt_x35 as X35, kt_x38 as X38, kt_x63 as K63
    v2 = K63.fmakv2(); yF = np.array([v2[str(s["id"])] for s in X35.have()]); PF = X.blend(np.load(A.cache("x75_first.npz"))["whole"], np.load(A.cache("x76_F.npz"))["R"][:, 0], X.WEIGHTS); y8 = np.array([t["key"] for t in X38.tracks()]); Z = np.load(A.cache("x79_x38.npz")); P8 = X.blend(Z["whole"], Z["chords"], X.WEIGHTS); D = (("F", "F, free songs", yF, PF), ("x38", "X38, one producer's tracks", y8, P8)); T = sheet()
    L = ["# Key look X85: do a song's last two chords break the tie? (written by kt_x85.py tables)"]; M = ["", "## How often the first and last chords are home", "", "| songs | first chord is home | last chord is home |", "|---|---:|---:|"]; N = ["", "## The first chord given a say on every song", "", "| songs | its say | right | minus X79's blend |", "|---|---:|---:|---|"]
    for w, nm, y, P in D:
        r = heard(w); L += ["", f"## {nm}", ""] + table(r, y, P); g = np.array([len(s) > 0 for s in r]); M.append(f"| {nm} | {pc([s[0] == k for s, k in zip(r, y) if s])} | {pc([s[-1] == k for s, k in zip(r, y) if s])} |"); E = np.array([[np.log(T[k // 12, (s[0] - k) % 12 + 12 * (s[0] // 12)]) if s else 0 for k in range(24)] for s in r]); ok = P.argmax(1) == y
        for l in (.25, .5): b = (np.log(P + 1e-12) + l * E).argmax(1) == y; N.append(f"| {nm} | {l} | {pc(b)} | {X.f(A.boot(b * 1. - ok))} |")
    for md, nm in ((0, "chord sheets, major songs"), (1, "chord sheets, minor songs")): s = [x[x >= 0] for _, x, m in Q.sheets() if m == md]; M.append(f"| {nm} | {pc([x[0] == 12 * md for x in s])} | {pc([x[-1] == 12 * md for x in s])} |")
    L += M + N; open(os.path.join(HERE, "x85_endings_look.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def _one(i):
    import kt_x80 as M, kt_x84 as B
    o = f"{M.D}audio/{i}.mp3"; p = B._hear(o); os.remove(o)
    if p is not None: np.savez(f"{M.D}first/{i}.npz", p=p)
def main_fetch():
    import time, kt_x80 as M
    from multiprocessing import Pool
    A80 = M.entries(); [os.makedirs(M.D + d, exist_ok=True) for d in ("audio", "first")]; J = []
    with Pool(3) as pool:
        for i, *_ in M.labels():
            fs = [f for f in A80[i].get("files") or [] if str(f.get("file_name", "")).lower().endswith(".mp3")]
            if os.path.exists(f"{M.D}first/{i}.npz") or not fs or not os.path.exists(f"{M.D}read/{i}.npz"): continue
            b = M.get(fs[0]["download_url"].replace(" ", "%20"), 2); time.sleep(1.5)
            if not b or len(b) < 200000: print("not fetched", i, flush=True); continue
            open(f"{M.D}audio/{i}.mp3", "wb").write(b); J.append(pool.apply_async(_one, (i,)))
        [j.get() for j in J]
    print("FETCH DONE", len(os.listdir(M.D + "first")), flush=True)
def main_mixes():
    import kt_x80 as M
    R = [r for r in M.labels() if os.path.exists(f"{M.D}first/{r[0]}.npz")]; Z = [np.load(f"{M.D}read/{r[0]}.npz") for r in R]; P = X.blend(np.array([z["whole"] for z in Z]), np.array([z["chords"] for z in Z]), X.WEIGHTS); r = [runs(np.load(f"{M.D}first/{i[0]}.npz")["p"].astype(float)) for i in R]; T = sheet()
    E = np.array([[np.log(T[k // 12, (s[0] - k) % 12 + 12 * (s[0] // 12)]) if s else 0 for k in range(24)] for s in r]); h = np.array([i[1] for i in R]); full = np.array([i[2] in "Mm" for i in R]); y = h + 12 * np.array([i[2] == "m" for i in R]); who = [i[3] for i in R]; hit = lambda a: np.where(full, a == y, a % 12 == h).astype(float); a = hit(P.argmax(1)); b = hit((np.log(P + 1e-12) + .5 * E).argmax(1)); d = M.boot(b - a, who)
    at = lambda j: pc([s[j] == k for s, k, f in zip(r, y, full) if s and f]); L = ["# Key look X85: the first chord on X80's mixes (written by kt_x85.py mixes)", "", f"{len(R)} mixes by {len(set(who))} makers. X79's blend {pc(a)}; with the first chord at 0.5 {pc(b)}: {X.f(d)}: **{X.word(d)}**.", "", f"On the {full.sum()} full keys the first chord is home on {at(0)} percent, the last on {at(-1)}."]
    open(os.path.join(HERE, "x85_mixes_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__": {"tables": main_tables, "fetch": main_fetch, "mixes": main_mixes}[(sys.argv[1:] or ["tables"])[0]]()
