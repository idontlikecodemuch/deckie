#!/usr/bin/env python3
"""Key trial X84: a chord-order reader that has met as many minor songs as major ones. Evaluation only; nothing that ships
changes here. Plan written and committed before any training of this trial.

WHY. On the 28 library songs only Apple has right, Deckie's key is the relative on 11 and the other mode on 6: major against
minor is in 17. The order reader O (X76) learned from 1,178 chord sheets of which 16 percent are minor; alone it calls 34 percent of
F minor where the labels say 49, and X79 covers for it with a lean of 0.68. A lean moves every song alike. A reader taught on
both alike may tell them apart.

WHAT IS BUILT. X76's O, same layers and recipe, its H untouched. Two ways of drawing the sheets, three seeds each (7, 8, 9), the three
answers averaged:
  A  as before: every sheet as likely as any other. The control for the averaging.
  B  balanced: a minor sheet in half of the draws.

THE CHOICE, on the 2,711 development clips. X76's O, A and B each get a blend by X79's steps (two weights on X38's 265 CC BY and
CC0 tracks, the minor lean without labels on X79's open songs); the blend right on the most clips goes to the test. If that is
X76's, the trial ends: NO BETTER.

THE TEST, once: F's 4,659 songs, one key on every song, the chosen blend minus X79's, 95 percent interval by bootstrap: HELPS, HARMS
or NOT SHOWN. Beside it, deciding nothing: songs given the relative or the other mode; B against A; against Apple at every
share of songs shown. A HELPS goes to the owner's library before it is believed.

  python kt_x84.py hear dev|F|x38|fmak [--jobs 4]   H's chords on every song, kept
  python kt_x84.py order A|B <seed>
  python kt_x84.py read | tables | selftest         tables -> x84_minor_songs_results.md
"""
import os, sys, csv, json, time
import numpy as np
import kt_x74 as A, kt_x76 as Q, kt_x77 as G, kt_x79 as X, kt_x82 as Y
HERE = os.path.dirname(os.path.abspath(__file__)); SEEDS = (7, 8, 9); SETS = ("dev", "F", "x38", "fmak"); lsm = Q.lsm

def paths(which):
    import kt, kt_x38 as X38
    if which in ("dev", "F"): return A.paths(which)
    if which == "x38": return [X38.feat(t["id"]) for t in X38.tracks()]
    d = os.path.join(kt.DATA, "fmak", "audio"); return [os.path.join(d, x) for x in sorted(os.listdir(d))]       # the order of kt_x79.main_lean
_H = {}
def _hear(p):
    """a song -> (steps, 24) chord probabilities, as kt_x76._one makes them"""
    import torch, kt_cnn as C
    if not _H: torch.set_num_threads(1); m = Q.Hnet(False); m.load_state_dict(torch.load(A.cache("x76_H.pt"))); m.eval(); _H["m"] = m
    try:
        if p.endswith(".npz"): L = np.load(p)["L"]
        else:
            import soundfile as sf, soxr, kt_extract as E
            y, sr = sf.read(p, dtype="float32", always_2d=True); y = y.mean(1); L = E.logspec(y if sr == 44100 else soxr.resample(y, sr, 44100).astype(np.float32))
        L = C.crop(L.astype(np.float32))
        with torch.no_grad(): return torch.cat([torch.softmax(_H["m"](torch.from_numpy(L[a:a + 600].copy())[None, None])[0], -1) for a in range(0, len(L), 600) if len(L[a:a + 600]) >= 16 or a == 0]).numpy().astype(np.float16)
    except Exception as e: print(type(e).__name__, str(e)[:60], flush=True)
def main_hear(which, jobs):
    from multiprocessing import Pool
    with Pool(jobs) as pool: R = pool.map(_hear, paths(which), chunksize=4)
    R = [r for r in R if r is not None]; np.savez(A.cache(f"x84_heard_{which}.npz"), p=np.concatenate(R), n=np.array([len(r) for r in R])); print(which, len(R), "heard", flush=True)
def drawer(rows, arm, rng):
    by = [[s for s in rows if s[2] == q] for q in (0, 1)]
    def one():
        g = rows if arm == "A" else by[int(rng.random() < .5)]; return g[int(rng.integers(len(g)))]
    return one
def main_order(arm, seed):
    """kt_x76.main_order's loop for O, with the drawing changed"""
    import torch, torch.nn.functional as Fn
    torch.set_num_threads(1); S = Q.sheets(); z = np.load(A.cache("x76_heard.npz")); names = sorted({g for g, _, _ in S}); hold = set(np.random.default_rng(Q.SEED).permutation(names)[:len(names) // 6]); tr = [s for s in S if s[0] not in hold]; va = [s for s in S if s[0] in hold]
    torch.manual_seed(seed); rng = np.random.default_rng(seed); hear = Q.Hear(z["p"], z["y"], rng); m = Q.Onet(); n = 1500; opt = torch.optim.Adam(m.parameters(), lr=2e-3, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=2e-3, total_steps=n); one = drawer(tr, arm, rng); t0 = time.time()
    def lay(s, md, T, r, noise): a = int(r.integers(0, max(len(s) - T, 0) + 1)); w = np.resize(s[a:a + T], T); k = int(r.integers(12)); w = np.where(w < 0, -1, (w % 12 + k) % 12 + 12 * (np.maximum(w, 0) // 12)); return np.exp(hear(w, noise)), 12 * md + k
    for k in range(1, n + 1):
        T = int(rng.choice([38, 38, 75, 150])); b = [lay(s, md, T, rng, rng.uniform(0, .4)) for _, s, md in (one() for _ in range(24))]; loss = Fn.cross_entropy(m(torch.from_numpy(np.stack([x for x, _ in b]).astype(np.float32))), torch.tensor([y for _, y in b])); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if k % 500 == 0: print(arm, seed, k, f"loss {loss.item():.3f} {time.time() - t0:.0f}s", flush=True)
    m.eval(); r = np.random.default_rng(99); hear.rng = r; b = [lay(s, md, 150, r, .3) + (md,) for _ in range(4) for _, s, md in va]
    with torch.no_grad(): a = np.concatenate([m(torch.from_numpy(np.stack([x for x, _, _ in b[i:i + 64]]).astype(np.float32))).numpy().argmax(1) for i in range(0, len(b), 64)])
    y = np.array([q for _, q, _ in b]); md = np.array([q for _, _, q in b]); out = {"major": 100 * float(np.mean((a == y)[md == 0])), "minor": 100 * float(np.mean((a == y)[md == 1]))}; print(arm, seed, "held-out sheets, 120 s, 30 percent misheard:", out, flush=True); torch.save(m.state_dict(), A.cache(f"x84_{arm}_{seed}.pt")); json.dump(out, open(A.cache(f"x84_{arm}_{seed}.json"), "w"))
_O = {}
def _read(P):
    import torch
    if not _O:
        torch.set_num_threads(1)
        for a in "AB":
            for s in SEEDS: m = Q.Onet(); m.load_state_dict(torch.load(A.cache(f"x84_{a}_{s}.pt"))); m.eval(); _O[a, s] = m
    P = torch.from_numpy(P.astype(np.float32)); P = P / P.sum(1, keepdim=True); cut = [P[a:a + 150] for a in range(0, max(len(P) - 37, 1), 150)]
    with torch.no_grad(): return [np.mean([sum(torch.log_softmax(_O[a, s](w[None]), -1)[0].numpy() * len(w) for w in cut) / sum(len(w) for w in cut) for s in SEEDS], 0) for a in "AB"]
def main_read(jobs):
    from multiprocessing import Pool
    with Pool(jobs) as pool:
        for w in SETS: z = np.load(A.cache(f"x84_heard_{w}.npz")); R = pool.map(_read, np.split(z["p"], np.cumsum(z["n"])[:-1]), chunksize=16); np.savez(A.cache(f"x84_{w}.npz"), R=lsm(np.array(R))); print(w, "read", len(R), flush=True)
def reading(arm, which):
    if arm != "X76": return np.load(A.cache(f"x84_{which}.npz"))["R"][:, "AB".index(arm)]
    return np.load(A.cache(f"x76_{which}.npz"))["R"][:, 0] if which in ("dev", "F") else np.load(A.cache(f"x79_{which}.npz"))["chords"]
def blend_for(arm):
    """X79's own steps on this reader"""
    if arm == "X76": return X.WEIGHTS
    import kt_x38 as X38
    Z, O = np.load(A.cache("x79_x38.npz")), np.load(A.cache("x79_fmak.npz")); y = np.array([t["key"] for t in X38.tracks()]); c, f = reading(arm, "x38"), reading(arm, "fmak"); assert len(f) == len(O["whole"]); w = A.fit(G.design(Z["whole"], Z["whole"], c, "CHORDS"), y); a, b = np.r_[O["whole"], Z["whole"]], np.r_[f, c]
    want = (a.argmax(1) >= 12).mean(); grid = np.arange(-1, 1.5, .01); share = np.array([(X.blend(a, b, (w[0], w[1], g)).argmax(1) >= 12).mean() for g in grid]); hit = grid[np.abs(share - want) == np.abs(share - want).min()]; return round(float(w[0]), 3), round(float(w[1]), 3), round(float(hit.mean()), 2)
def main_tables():
    import kt, kt_x35 as X35, kt_x63 as K63
    pc = lambda v: f"{100 * np.mean(v):.1f}"; yd = A.dev_y(); wd = np.exp(np.load(A.cache("x74_dev.npz"))["p"]); W = {a: blend_for(a) for a in ("X76", "A", "B")}; dev = {a: 100 * np.mean(X.blend(wd, reading(a, "dev"), W[a]).argmax(1) == yd) for a in W}; best = max(dev, key=dev.get); J = {a: [json.load(open(A.cache(f"x84_{a}_{s}.json"))) for s in SEEDS] for a in "AB"}
    L = ["# Key trial X84: a chord-order reader that has met as many minor songs (written by kt_x84.py tables)", "", "| reader | held-out sheets: major songs right | minor songs right | alone, calls the development clips minor | alone, right | its blend (shipped, chords, minor lean) | the blend, right |", "|---|---:|---:|---:|---:|---|---:|"]
    for a, nm in (("X76", "X76's"), ("A", "A, as before, three seeds"), ("B", "B, balanced, three seeds")): r = reading(a, "dev").argmax(1); h = ["", ""] if a == "X76" else [f"{np.mean([j[k] for j in J[a]]):.1f}" for k in ("major", "minor")]; L.append(f"| {nm} | {h[0]} | {h[1]} | {pc(r >= 12)} | {pc(r == yd)} | {W[a]} | {dev[a]:.1f} |")
    L += ["", f"The development clips' labels are minor on {pc(yd >= 12)} percent; the shipped file alone is right on {pc(wd.argmax(1) == yd)}. The choice: **{best}**.", ""]
    if best == "X76": L.append("**NO BETTER.** The trial ends here by its plan.")
    else:
        F = [str(s["id"]) for s in X35.have()]; v2 = K63.fmakv2(); y = np.array([v2[i] for i in F]); w = np.load(A.cache("x75_first.npz"))["whole"]; P = {a: X.blend(w, reading(a, "F"), W[a]) for a in W}; ok = {a: (P[a].argmax(1) == y).astype(float) for a in W}; r = A.boot(ok[best] - ok["X76"]); L += [f"## F, {len(y)} songs, one key on every song", "", f"X79's blend {pc(ok['X76'])}, {best}'s {pc(ok[best])}: {X.f(r)}: **{X.word(r)}**.", "", "| blend | right | calls minor | the relative | the other mode | a fifth away | elsewhere |", "|---|---:|---:|---:|---:|---:|---:|"]
        for a in W: q = [Y.relation(int(u), int(v)) for u, v in zip(P[a].argmax(1), y)]; L.append(f"| {a} | {pc(ok[a])} | {pc(P[a].argmax(1) >= 12)} | " + " | ".join(pc([z == k for z in q]) for k in ("the relative", "the other mode", "a fifth away", "elsewhere")) + " |")
        L += ["", f"B minus A: {X.f(A.boot(ok['B'] - ok['A']))}.", "", "## Against Apple (a look)", ""]; ap = {z["id"]: kt.key_of(z["apple"]) for z in csv.DictReader(open(os.path.join(HERE, "x36_clips_fmak.tsv")), delimiter="\t")}; I = np.array([k for k, i in enumerate(F) if ap.get(i) is not None]); L += Y.levels(y[I], w[I], P[best][I], np.array([ap[F[k]] for k in I]))
    open(os.path.join(HERE, "x84_minor_songs_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    rng = np.random.default_rng(0); S = Q.sheets(); m = lambda arm: np.mean([one()[2] for one in [drawer(S, arm, rng)] for _ in range(2000)]); a, b = m("A"), m("B"); assert a < .22 and .45 < b < .55, (a, b)
    p = [q for q in A.paths("F")[:2]]; _O.clear(); R = Q._one(p[0]); import torch; P = _hear(p[0]); o = Q.Onet(); o.load_state_dict(torch.load(A.cache("x76_O.pt"))); o.eval(); t = torch.from_numpy(P.astype(np.float32)); cut = [t[k:k + 150] for k in range(0, max(len(t) - 37, 1), 150)]
    with torch.no_grad(): v = sum(torch.log_softmax(o(w[None]), -1)[0].numpy() * len(w) for w in cut) / sum(len(w) for w in cut)
    assert np.abs(lsm(v[None])[0] - lsm(R[:1])[0]).max() < .02, np.abs(v - R[0]).max(); print(f"minor share of the draws: {a:.2f} as before, {b:.2f} balanced; the kept chords give X76's answer"); print("selftest passes")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    {"selftest": selftest, "hear": lambda: main_hear(a[1], jobs), "order": lambda: main_order(a[1], int(a[2])), "read": lambda: main_read(jobs), "tables": main_tables}[a[0]]()
