#!/usr/bin/env python3
"""Key trial X87: a song's first chord, on the owner's library. Evaluation only; nothing that ships changes. Plan written and
committed before any library song's first chord was read.

WHY. X85: the first chord, given a say beside X79's blend, +4.3 on F (the say was chosen there), +2.2 (-3.1 to +7.0) on X80's 135 mixes,
+0.0 on X38. Openings read as keys failed on this library twice (X63, X77). The owner asked for the test (Dec 23).

THE RULE, frozen. The first chord is the first one X76's H holds for 1.6 seconds at 0.5 or more. For each key, the chance that
a song in it begins on that chord, counted on the open chord sheets (McGill Billboard CC0, Rock Corpus CC BY; 993 major and 185 minor
songs) and written below in whole percents: home is first in 72 of 100 major songs and 70 minor ones. The rest is shared alike by the
chords not named; one part in five is taken as misheard. The logarithm times 0.5 is added to X79's blend. This is X85's rule. A
shorter table of ten numbers was scored first by mistake (F +4.3, X38 -0.8, X80 +0.7) and dropped for not being that rule.
`tables` scores the rule as written here on F, X38 and X80's mixes.

THE TEST, once: the 228 full-key songs of Runs B to E, one key on every song, the rule minus X79's blend, 95 percent interval by
bootstrap over songs: HELPS above 0, HARMS below 0, else NOT SHOWN. HELPS puts it in the build; NOT SHOWN or HARMS closes it.
Beside it, deciding nothing: Apple on the same songs; the 28 club songs and the rest; the labels that are not Hooktheory's; how often
the first and the last chord are home; X79's answer rule; the kinds of mistakes left. Nothing is fitted on the library.
The chords of every song (a guess each 0.8 s) stay in the private folder, so the next question about chords needs no drive.

  python kt_x87.py tables            the frozen rule on the open sets -> x87_open_sets.md
  python kt_x87.py read [--jobs 3]   on the owner's Mac, with the music drive; resumes
  python kt_x87.py own               on the owner's Mac -> x87_own_library_results.md, totals only
  python kt_x87.py selftest
"""
import os, sys, csv, time
import numpy as np
import kt_x74 as A, kt_x77 as G, kt_x78 as K, kt_x79 as X
HERE = os.path.dirname(os.path.abspath(__file__)); SAY, MISHEARD, N = .5, .2, 228; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"
STARTS = ({0: 72, 7: 10, 5: 7, 21: 2, 14: 2, 12: 2, 10: 1, 9: 1, 17: 1, 19: 1},
          {12: 70, 0: 11, 8: 4, 7: 4, 10: 3, 5: 2, 17: 2, 19: 2, 2: 1, 3: 1, 4: 1})      # major, minor: chord counted from home (12 and up are minor) -> percent

def table():
    T = np.zeros((2, 24))
    for m, d in enumerate(STARTS):
        for c in range(24): T[m, c] = d.get(c, max(100 - sum(d.values()), 0) / (24 - len(d)))
        T[m] /= T[m].sum()
    return (1 - MISHEARD) * T + MISHEARD / 24
def runs(p, sure=.5, least=2):
    c = np.where(p.max(1) >= sure, p.argmax(1), -1); e = np.r_[0, np.flatnonzero(np.diff(c)) + 1, len(c)]; return [int(c[i]) for i, j in zip(e[:-1], e[1:]) if c[i] >= 0 and j - i >= least]
def with_first(P, r):
    T = table(); E = np.array([[np.log(T[k // 12, (s[0] - k) % 12 + 12 * (s[0] // 12)]) if s else 0. for k in range(24)] for s in r]); Q = np.log(P + 1e-12) + SAY * E; return np.exp(A.lsm(Q))
def hear(L):
    """H's chords on a spectrogram -> (steps, 24), and the reader's whole answer, as kt_x77.chords gives it"""
    import torch, kt_cnn as C
    v = G.chords(L); B = C.crop(np.asarray(L, np.float32))
    with torch.no_grad(): return torch.cat([torch.softmax(G._M["H"](torch.from_numpy(B[a:a + 600].copy())[None, None])[0], -1) for a in range(0, len(B), 600) if len(B[a:a + 600]) >= 16 or a == 0]).numpy().astype(np.float16), v
def home(): d = os.path.join(G.own_dir(), "..", "x87"); os.makedirs(d, exist_ok=True); return os.path.normpath(d)
def wanted(): import kt_x30 as X30; return [(s[0], s[5]) for s in X30.scored_songs() if s[4] == "key"]
def _read(job):
    import kt_x30 as X30, kt_extract as E
    s, q, o = job
    try: p, v = hear(E.logspec(np.asarray(X30.decode44(q)[0], np.float32))); np.savez(o + ".part.npz", p=p, v=v); os.replace(o + ".part.npz", o); return ""
    except Exception as e: return type(e).__name__
def main_read(jobs):
    import kt_x30 as X30
    from multiprocessing import get_context
    G.bundle(); d, loc = home(), X30.located(); W = wanted(); todo = [(s, loc[s], os.path.join(d, s + ".npz")) for s, _ in W if s in loc and not os.path.exists(os.path.join(d, s + ".npz"))]; gone = sum(not os.path.exists(q) for _, q, _ in todo); t0 = time.time(); bad = {}
    print(f"{len(W)} songs, {len(todo)} to read, {gone} files not found" + (" (is the music drive connected?)" if gone else ""), flush=True)
    if todo and gone == len(todo): sys.exit("no file was found; nothing read")
    with get_context("spawn").Pool(jobs) as pool:
        for n, e in enumerate(pool.imap_unordered(_read, [j for j in todo if os.path.exists(j[1])]), 1):
            if e: bad[e] = bad.get(e, 0) + 1
            if n % 25 == 0: print(f"{n}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    print(f"READ DONE: {sum(os.path.exists(os.path.join(d, s + '.npz')) for s, _ in W)} of {len(W)} songs held; not read: {bad or 'none'}")
def compare(y, P, F, r, ap=None):
    """-> lines: the measure and what is beside it, for one set of full-key songs"""
    from kt_x82 import relation
    a, b = P.argmax(1) == y, F.argmax(1) == y; m = A.boot(b * 1. - a); L = [f"{len(y)} songs, one key on every song: X79's blend {pc(a)}, with the first chord {pc(b)}: {X.f(m)}: **{X.word(m)}**." + (f" Apple {pc(ap == y)}." if ap is not None else ""), "", f"Songs put right {int((b & ~a).sum())}, songs spoiled {int((a & ~b).sum())}. The first chord is home on {pc([s[0] == k for s, k in zip(r, y) if s])} percent, the last on {pc([s[-1] == k for s, k in zip(r, y) if s])}.", "", "| blend | right | a fifth away | the relative | the other mode | elsewhere | X79's rule answers | the answer holds the right key |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for nm, Z in (("X79's", P), ("with the first chord", F)): w = [relation(int(u), int(v)) for u, v in zip(Z.argmax(1), y)]; s1, s2, g = X.rule(Z, y, *X.CUTS); s = s1 | s2; L.append(f"| {nm} | {pc(Z.argmax(1) == y)} | " + " | ".join(pc([x == k for x in w]) for k in ("a fifth away", "the relative", "the other mode", "elsewhere")) + f" | {pc(s)} | {pc(g[s])} |")
    return L
def main_own():
    X30, deckie, apple, style, _ = G.own_songs(); d = home(); ch = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(G.own_dir(), "chords.tsv")), delimiter="\t")}; S = [(s, y) for s, y in wanted() if s in ch and s in deckie and X30.key_of_name(apple.get(s)) is not None]; Z = {s: np.load(os.path.join(d, s + ".npz")) for s, _ in S if os.path.exists(os.path.join(d, s + ".npz"))}; miss = len(S) - len(Z); S = [(s, y) for s, y in S if s in Z]
    if not S or miss > .02 * (len(S) + miss): sys.exit(f"{miss} of {len(S) + miss} songs are not read yet: run read again")
    ids = [s for s, _ in S]; y = np.array([k for _, k in S]); P = X.blend(np.array([deckie[s] for s in ids]), np.array([ch[s] for s in ids]), X.WEIGHTS); r = [runs(Z[s]["p"].astype(float)) for s in ids]; F = with_first(P, r); ap = np.array([X30.key_of_name(apple[s]) for s in ids]); same = np.mean([np.argmax(Z[s]["v"]) == np.argmax(ch[s]) for s in ids]); kind = np.array([X30.kind_of(*style[s]) if s in style else "unclear" for s in ids]); lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}; other = np.array([lists.get(s) != ["Hooktheory"] for s in ids])
    L = ["# Key trial X87: the first chord on the owner's library (written by kt_x87.py own on the owner's Mac; totals only)", "", f"Nothing is fitted here. {miss} songs could not be read. The chord reader gives the key it gave in Run B on {100 * same:.1f} percent of the songs.", "", "## The measure", ""] + compare(y, P, F, r, ap)
    for nm, m in (("The songs sorted club (a look)", kind == "club"), ("All others (a look)", kind != "club"), ("The songs with a label other than Hooktheory's (a look)", other)):
        if m.sum() >= 10: L += ["", f"## {nm}", ""] + compare(y[m], P[m], F[m], [s for s, k in zip(r, m) if k], ap[m])
    L += ["", "**By the plan: " + ("the first chord goes into the build.**" if "**HELPS**" in L[6] else "the first chord is closed.**")]; open(os.path.join(HERE, "x87_own_library_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def main_tables():
    import kt_x35 as X35, kt_x38 as X38, kt_x63 as K63, kt_x80 as M
    v2 = K63.fmakv2(); Z8 = np.load(A.cache("x79_x38.npz")); cut = lambda w: (lambda z: [runs(h) for h in np.split(z["p"].astype(float), np.cumsum(z["n"])[:-1])])(np.load(A.cache(f"x84_heard_{w}.npz"))); L = ["# Key trial X87: the frozen rule on the open sets, before the library run (written by kt_x87.py tables)"]
    for nm, w, y, P in (("F, free songs (the say was chosen here)", "F", np.array([v2[str(s["id"])] for s in X35.have()]), X.blend(np.load(A.cache("x75_first.npz"))["whole"], np.load(A.cache("x76_F.npz"))["R"][:, 0], X.WEIGHTS)), ("X38, one producer's tracks", "x38", np.array([t["key"] for t in X38.tracks()]), X.blend(Z8["whole"], Z8["chords"], X.WEIGHTS))): r = cut(w); L += ["", f"## {nm}", ""] + compare(y, P, with_first(P, r), r)
    R = [r for r in M.labels() if os.path.exists(f"{M.D}first/{r[0]}.npz")]; Z = [np.load(f"{M.D}read/{r[0]}.npz") for r in R]; P = X.blend(np.array([z["whole"] for z in Z]), np.array([z["chords"] for z in Z]), X.WEIGHTS); F = with_first(P, [runs(np.load(f"{M.D}first/{i[0]}.npz")["p"].astype(float)) for i in R]); h = np.array([i[1] for i in R]); full = np.array([i[2] in "Mm" for i in R]); y = h + 12 * np.array([i[2] == "m" for i in R]); hit = lambda a: np.where(full, a == y, a % 12 == h).astype(float); a, b = hit(P.argmax(1)), hit(F.argmax(1)); d = M.boot(b - a, [i[3] for i in R])
    L += ["", "## X80's mixes, over makers", "", f"{len(R)} mixes: {pc(a)}, with the first chord {pc(b)}: {X.f(d)}: **{X.word(d)}**."]; open(os.path.join(HERE, "x87_open_sets.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    T = table(); assert np.allclose(T.sum(1), 1) and T[0].argmax() == 0 and T[1].argmax() == 12
    p = np.zeros((6, 24)) + .001; p[0, 3] = .9; p[1:4, 0] = .9; p[4:, 21] = .9; assert runs(p) == [0, 21], runs(p)
    P = np.full((3, 24), .01); P[:, 0] = P[:, 21] = .4; F = with_first(P, [[0], [21], []]); assert F.argmax(1)[0] == 0 and F.argmax(1)[1] == 21 and np.allclose(F[2], P[2] / P[2].sum()); print("selftest passes")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; {"selftest": selftest, "tables": main_tables, "own": main_own, "read": lambda: main_read(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 3)}[a[0]]()
