#!/usr/bin/env python3
"""Key trial X88: the tuning step in the build we mean to ship. Evaluation only; nothing is trained, nothing ships here.

WHY. X64 measured how far each song is from A = 440, moved the note grid to match, and gained +0.4 on F. It read the four
control models, not the file that ships and not the chord reader. The owner wants songs tuned before they are read
(Dec 23, 2026), so the step has to be measured inside the build itself.

THE RULE, X64's, unchanged: the tuned picture where the estimate is concentrated (0.2 or more), the plain one otherwise.
Both the shipped file and the chord reader read the same picture; X79's blend and cuts are unchanged.

THE TEST, fixed before any score was made: F's 4,659 songs, the corrected sheet, one key on every song, the blend by the
rule minus the plain blend, 95 percent interval of a paired bootstrap. HELPS above zero, HARMS below, NOT SHOWN otherwise.
F was X64's test set too, so this asks whether that gain survives in the build, not whether tuning helps new songs.
Also reported, deciding nothing: the shipped file alone; by the size of the offset; X79's rule of one key or a pair.
WHAT FOLLOWS. HELPS, or NOT SHOWN with a gain on the songs 20 cents or more off: the step goes into the build plan with the
number found here. HARMS: it stays out and the owner is told.

  python kt_x88.py read [--jobs 4]    -> cache/x88_F.npz
  python kt_x88.py tables             -> x88_tuning_in_the_build_results.md
"""
import os, sys
import numpy as np
import kt_x64 as T, kt_x74 as A, kt_x75 as F1, kt_x76 as O, kt_x79 as X, kt_x35 as X35
HERE = os.path.dirname(os.path.abspath(__file__))

def _song(i):
    p = os.path.join(T.OUT, i + ".npz"); z = np.load(p); d, r = float(z["d"]), float(z["r"])
    if r < T.CONC: return d, r, None, None
    return d, r, F1._first(p)[1], O._one(p)[0]
def main_read(jobs):
    from multiprocessing import Pool
    ids = [str(s["id"]) for s in X35.have()]
    with Pool(jobs) as pool: R = pool.map(_song, ids, chunksize=8)
    nan = np.full(24, np.nan); np.savez(A.cache("x88_F.npz"), d=np.array([r[0] for r in R]), r=np.array([r[1] for r in R]), whole=np.array([nan if r[2] is None else r[2] for r in R]), chords=O.lsm(np.array([nan if r[3] is None else r[3] for r in R]))); print("read", len(R), "tuned", sum(r[2] is not None for r in R))
def main_tables():
    import kt_x63 as K63
    v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in X35.have()]); z = np.load(A.cache("x88_F.npz")); use = z["r"] >= T.CONC; c = 100 * np.abs(z["d"]); pc = lambda v: f"{100 * np.mean(v):.1f}"
    w0 = np.load(A.cache("x75_first.npz"))["whole"]; h0 = np.load(A.cache("x76_F.npz"))["R"][:, 0]; w1 = np.where(use[:, None], z["whole"], w0); h1 = np.where(use[:, None], z["chords"], h0); assert np.isfinite(w1).all() and np.isfinite(h1).all()
    P0, P1 = X.blend(w0, h0, X.WEIGHTS), X.blend(w1, h1, X.WEIGHTS); ok = lambda P: (P.argmax(1) == y).astype(float); r = A.boot(ok(P1) - ok(P0)); s = A.boot(ok(w1) - ok(w0))
    L = ["# Key trial X88: tuning the song first, inside the build (written by kt_x88.py tables)", "", f"F, {len(y)} songs; the tuned picture is read on {pc(use)} percent of them.", "", "| reader, one key on every song | plain | tuned by the rule | change |", "|---|---:|---:|---|", f"| the shipped file alone | {pc(ok(w0))} | {pc(ok(w1))} | {X.f(s)} |", f"| with the chords (the build) | {pc(ok(P0))} | {pc(ok(P1))} | {X.f(r)} |", "", f"**Verdict by the plan: {X.word(r)}.**", "", "| cents from concert pitch | songs | the build, plain | tuned by the rule |", "|---|---:|---:|---:|"]
    for lo, hi in ((0, 5), (5, 10), (10, 20), (20, 30), (30, 51)): m = (c >= lo) & (c < hi); L.append(f"| {lo} to {hi} | {m.sum()} | {pc(ok(P0)[m])} | {pc(ok(P1)[m])} |")
    m = c >= 20; q = A.boot((ok(P1) - ok(P0))[m]); L += ["", f"On the {m.sum()} songs 20 cents or more off: {X.f(q)}.", "", "| X79's rule of one key or a pair | songs with an answer | the answer holds the right key |", "|---|---:|---:|"]
    for nm, P in (("plain", P0), ("tuned", P1)): a, b, g = X.rule(P, y, *X.CUTS); L.append(f"| {nm} | {pc(a | b)} | {pc(g[a | b])} |")
    open(os.path.join(HERE, "x88_tuning_in_the_build_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["read"]: main_read(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif a[:1] == ["tables"]: main_tables()
    else: print(__doc__)
