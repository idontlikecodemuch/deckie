#!/usr/bin/env python3
"""Key trial X76: the chords, read in order. Evaluation only; nothing that ships changes here. Plan written and
committed before any training.

WHY. Two songs with the same chords in the same amounts can have different homes; on published chord sheets the place
of a chord in its bar and loop tells home from its fifth (77 to 91 percent). X67 read how MUCH of a song sits on each
chord, heard by plain templates, and lost to the shipped file. Two things are new: a chord reader taught on a full mix
with the chord known on every beat, and a home reader that sees the chords in order.

WHAT IS BUILT, fixed here.
  H, the chord reader: the key model's layers, started from X34's round-1 model (seed 400) so that it begins with ears
  for real recordings, giving one of 24 chords every 0.8 s; taught 2,000 steps on 90 percent of the 1,000 made songs of
  X72 (AAM, CC BY 4.0), which name the chord on every beat. The last tenth of the songs is held out.
  O, the order reader: a small recurrent network over the chord sequence, the same numbers for each of the twelve
  possible homes, giving the 24 keys; taught on the open chord sheets of X67 (McGill Billboard, CC0; Rock Corpus,
  CC BY 4.0), windows of 30 to 120 s, each clean chord replaced by what H says when that chord sounds (on the held-out
  made songs) and up to 40 percent of chords turned into a near relative, so it learns from chords as badly heard as
  they will be. C, its control: the same network taught and read with the steps shuffled, so that it can only count.

GATES. (1) On held-out sheets O against C: does order help there at all? (2) On the development clips (GTZAN,
GiantSteps Key, MTG) O alone: X67's counting reader had 52.1 percent on GTZAN and the shipped file 66. If O alone is not above 52.1
there, hearing the chords is still the weak step and that is the finding; the test below is run all the same.

THE TEST, fixed here. X74's rule: a conditional logit on the shipped file's three likeliest keys with its
log-probability and O's, fitted on the 2,711 development clips; on F (4,659 songs, corrected sheet), once, the right
key on every song minus the shipped file's own first choice, 95 percent interval by bootstrap: HELPS, HARMS or NOT
SHOWN. Beside it the same with C, songs under 0.71, and keys a fifth away.

  python kt_x76.py selftest
  python kt_x76.py chords [--threads 2]   H -> cache/x76_H.pt and its answers on the made songs
  python kt_x76.py order                  O and C -> cache/x76_O.pt, x76_C.pt
  python kt_x76.py read dev|F [--jobs 4]  needs X74's readings of the same set
  python kt_x76.py tables                 -> x76_chord_order_results.md
  python kt_x76.py look                   -> x76_full_song_look.md (after the verdict: weights fitted on F itself; needs x75_first.npz)
"""
import os, sys, json, glob, time, zipfile
import numpy as np
import kt_x74 as A
HERE = A.HERE; STEP = 4; FPS = 5.0; SEED = 20261223; SNIP, B, STEPS = 150, 16, 2000; HOLD = 10; cache = A.cache; lsm = A.lsm

def rot(v, s): return np.concatenate([np.roll(v[..., :12], s, -1), np.roll(v[..., 12:], s, -1)], -1)
# ---- H, the chord reader --------------------------------------------------------------------------------------
def Hnet(start=True):
    import torch, torch.nn as nn, torch.nn.functional as Fn, kt_cnn as C, kt_x34 as X
    class H(C.Net):
        def forward(self, x):                                                     # (N, 1, T, 126) -> (N, T // 4, 24)
            x = self.norm(x); x = self.drop(Fn.max_pool2d(self.b1(x), 2)); x = self.drop(Fn.max_pool2d(self.b2(x), 2)); x = self.drop(Fn.max_pool2d(self.b3(x), (1, 2)))
            return self.out(Fn.elu(self.pbn(self.proj(self.drop(self.b4(x)))))).squeeze(3).transpose(1, 2)
    m = H()
    if start: m.load_state_dict(torch.load(X.pt(1, "400") + ".pt"))
    return m
def beats():
    """the made songs: id -> (beat times, chord 0..23 or -1)."""
    import kt, kt_x72 as M
    z = zipfile.ZipFile(os.path.join(kt.DATA, "aam", M.ANN)); out = {}; odd = 0; n = 0
    for name in z.namelist():
        if not name.endswith("_beatinfo.arff") or not os.path.exists(M.feat(name[:4])): continue
        t = []; c = []
        for line in z.read(name).decode("utf8", "replace").splitlines():                 # these files have no @DATA line
            if line[:1].isdigit(): p = [x.strip().strip("'") for x in line.split(",")]; k = M.key_of(p[3]); t.append(float(p[0])); c.append(-1 if k is None else k); odd += k is None; n += 1
        out[name[:4]] = (np.array(t), np.array(c))
    print(len(out), "made songs,", n, "beats,", odd, "with no plain major or minor chord"); return out
def made():
    import kt_x72 as M
    out = []
    for i, (t, c) in sorted(beats().items()):
        L = np.load(M.feat(i))["L"]; n = len(L) // STEP * STEP; mid = (np.arange(n // STEP) + 0.5) * STEP / FPS; j = np.searchsorted(t, mid, side="right") - 1; out.append((int(i), L[:n], np.where(j >= 0, c[np.maximum(j, 0)], -1)))
    return out
def main_chords(threads):
    import torch, torch.nn.functional as Fn, kt_cnn as C
    torch.set_num_threads(threads); torch.manual_seed(76); rng = np.random.default_rng(76); D = made(); tr = [d for d in D if d[0] % HOLD and len(d[1]) >= SNIP]; va = [d for d in D if d[0] % HOLD == 0]
    m = Hnet(); opt = torch.optim.Adam(m.parameters(), lr=5e-4, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=5e-4, total_steps=STEPS); t0 = time.time()
    def held():
        m.eval(); ok = []; ps = []; ys = []
        with torch.no_grad():
            for _, L, c in va: p = m(torch.from_numpy(C.crop(L).astype(np.float32))[None, None])[0].numpy()[:len(c)]; g = c >= 0; ok.append((p.argmax(1) == c)[g]); ps.append(lsm(p)[g]); ys.append(c[g])
        m.train(); return np.concatenate(ok).mean(), np.concatenate(ps), np.concatenate(ys)
    print("start, held-out chord right", round(100 * held()[0], 1), flush=True); T = SNIP // STEP * STEP
    for k in range(1, STEPS + 1):
        X = np.zeros((B, 1, T, C.NB_MODEL), np.float32); Y = np.zeros((B, T // STEP), np.int64)
        for b in range(B):
            _, L, c = tr[int(rng.integers(len(tr)))]; a = int(rng.integers(0, (len(L) - T) // STEP + 1)); s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); X[b, 0] = C.crop(L[a * STEP:a * STEP + T], s); q = c[a:a + T // STEP]; Y[b] = np.where(q < 0, -100, (q % 12 + s) % 12 + 12 * (q // 12))
        loss = Fn.cross_entropy(m(torch.from_numpy(X)).reshape(-1, 24), torch.from_numpy(Y).reshape(-1)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if k % 250 == 0: print(f"step {k} loss {loss.item():.3f} held-out chord right {100 * held()[0]:.1f} {time.time() - t0:.0f}s", flush=True)
    a, p, y = held(); torch.save(m.state_dict(), cache("x76_H.pt")); np.savez(cache("x76_heard.npz"), p=p, y=y, right=a)
# ---- the sheets ------------------------------------------------------------------------------------------------
def sheets():
    """[(group, (T, ) chords counted from home at 0.8 s, -1 where none, home's mode)]: X67's sheets, in order."""
    import kt_x67 as T
    out = []
    def lay(ev, group):
        if not ev: return
        end = max(t + d for t, d, _ in ev); n = int(end * FPS / STEP); s = np.full(n, -1)
        for t, d, c in ev: s[int(round(t * FPS / STEP)):int(round((t + d) * FPS / STEP))] = c
        g = np.where(s >= 0)[0]
        if len(g) < 38: return
        s = s[g[0]:g[-1] + 1]; out.append((group, s, int((s == 12).sum() > (s == 0).sum())))
    for f in sorted(glob.glob(os.path.join(T.SHEETS, "billboard", "choco", "jams", "*.jams"))):
        j = json.load(open(f)); ch = [a for a in j["annotations"] if a["namespace"] == "chord"]; ky = [a for a in j["annotations"] if a["namespace"] == "key_mode"]
        if not ch or not ky: continue
        for k in ky[0]["data"]:
            try: h = T.pc_of(k["value"].split(":")[0])
            except Exception: continue
            ev = [(o["time"] - k["time"], o["duration"], T.harte(o["value"])) for o in ch[0]["data"] if k["time"] <= o["time"] < k["time"] + k["duration"]]
            lay([(t, d, c[1] * 12 + (c[0] - h) % 12) for t, d, c in ev if c], (j.get("file_metadata") or {}).get("title") or f)
    for f in sorted(glob.glob(os.path.join(T.SHEETS, "rock-corpus", "choco", "jams", "*.jams"))):
        j = json.load(open(f))
        for a in [a for a in j["annotations"] if a["namespace"] == "chord_roman"][:1]:
            ev = [(float(o["time"]) * 2.0, float(o["duration"]) * 2.0, T.roman(o["value"])) for o in a["data"]]; lay([(t, d, c[1] * 12 + c[0]) for t, d, c in ev if c], (j.get("file_metadata") or {}).get("title") or f)      # counted in bars: two seconds each
    return out
NEAR = {0: (7, 5, 12 + 9, 12 + 0, 12 + 4), 1: (12 + 7, 12 + 5, 3, 0, 8)}                 # a chord's fifths, relative, parallel and third neighbour, from its own root
class Hear:
    """what H says when a chord sounds: a held-out answer for that chord, turned to its root."""
    def __init__(self, p, y, rng): self.rng = rng; r = np.array([rot(a, -(k % 12)) for a, k in zip(p, y)]); self.by = [r[y // 12 == q] for q in (0, 1)]
    def __call__(self, s, noise):
        rng = self.rng; out = np.full((len(s), 24), -np.log(24), np.float32); run = np.r_[0, np.where(np.diff(s))[0] + 1, len(s)]
        for a, b in zip(run[:-1], run[1:]):
            c = s[a]
            if c < 0: continue
            if rng.random() < noise: d = NEAR[c // 12][int(rng.integers(5))]; c = 12 * (d // 12) + (c % 12 + d % 12) % 12
            pool = self.by[c // 12]; out[a:b] = rot(pool[rng.integers(0, len(pool), b - a)], c % 12)
        return out
# ---- O, the order reader ---------------------------------------------------------------------------------------
def Onet():
    import torch, torch.nn as nn
    class O(nn.Module):
        def __init__(self): super().__init__(); self.a = nn.Sequential(nn.Conv1d(24, 48, 3, padding=1), nn.ELU(), nn.Dropout(0.2)); self.g = nn.GRU(48, 48, batch_first=True, bidirectional=True); self.o = nn.Sequential(nn.Dropout(0.3), nn.Linear(192, 32), nn.ELU(), nn.Linear(32, 2))
        def forward(self, x):                                                      # (N, T, 24) probabilities -> (N, 24) keys; every home read by the same numbers
            N, T, _ = x.shape; r = torch.stack([torch.cat([torch.roll(x[..., :12], -h, -1), torch.roll(x[..., 12:], -h, -1)], -1) for h in range(12)], 1).reshape(N * 12, T, 24)
            y, _ = self.g(self.a(r.transpose(1, 2)).transpose(1, 2)); z = self.o(torch.cat([y.mean(1), y.amax(1)], 1)); return z.reshape(N, 12, 2).transpose(1, 2).reshape(N, 24)
    return O()
def main_order(threads):
    import torch, torch.nn.functional as Fn
    torch.set_num_threads(threads); S = sheets(); z = np.load(cache("x76_heard.npz")); names = sorted({g for g, _, _ in S}); hold = set(np.random.default_rng(SEED).permutation(names)[:len(names) // 6]); tr = [s for s in S if s[0] not in hold]; va = [s for s in S if s[0] in hold]
    print(f"{len(S)} sheets, {len(va)} held out, minor home {np.mean([m for _, _, m in S]):.2f}; H right on held-out made songs {float(z['right']):.3f}"); res = {}
    def draw(rows, n, hear, rng, T, noise):
        X = np.zeros((n, T, 24), np.float32); y = np.zeros(n, np.int64)
        for i in range(n):
            _, s, md = rows[i] if n == len(rows) else rows[int(rng.integers(len(rows)))]; a = int(rng.integers(0, max(len(s) - T, 0) + 1)); w = np.resize(s[a:a + T], T); r = int(rng.integers(12)); w = np.where(w < 0, -1, (w % 12 + r) % 12 + 12 * (np.maximum(w, 0) // 12)); X[i] = np.exp(hear(w, noise() if callable(noise) else noise)); y[i] = 12 * md + r
        return X, y
    for name in ("O", "C"):
        torch.manual_seed(7); rng = np.random.default_rng(7); hear = Hear(z["p"], z["y"], rng); m = Onet(); n = 1500; opt = torch.optim.Adam(m.parameters(), lr=2e-3, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=2e-3, total_steps=n); t0 = time.time()
        mess = lambda X, r: np.stack([x[r.permutation(len(x))] for x in X]) if name == "C" else X
        for k in range(1, n + 1):
            X, y = draw(tr, 24, hear, rng, int(rng.choice([38, 38, 75, 150])), lambda: rng.uniform(0, 0.4)); loss = Fn.cross_entropy(m(torch.from_numpy(mess(X, rng).copy())), torch.from_numpy(y)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
            if k % 500 == 0: print(name, k, f"loss {loss.item():.3f} {time.time() - t0:.0f}s", flush=True)
        m.eval()
        for T, sec in ((38, 30), (150, 120)):
            for noise in (0.0, 0.3):
                r2 = np.random.default_rng(99); hear.rng = r2; ok = []; fi = []
                for _ in range(4):
                    X, y = draw(va, len(va), hear, r2, T, noise)
                    with torch.no_grad(): a = m(torch.from_numpy(mess(X, r2).copy())).numpy().argmax(1)
                    ok.append(a == y); fi.append((a // 12 == y // 12) & np.isin((a - y) % 12, (5, 7)))
                res[f"{name} {sec} s, {int(100 * noise)} percent misheard"] = (100 * np.mean(ok), 100 * np.mean(fi)); print(name, sec, noise, np.round(res[f"{name} {sec} s, {int(100 * noise)} percent misheard"], 1), flush=True)
        torch.save(m.state_dict(), cache(f"x76_{name}.pt"))
    json.dump({"sheets": res, "n": len(S), "held": len(va), "H": float(z["right"])}, open(cache("x76_order.json"), "w"))
# ---- reading and the tables ------------------------------------------------------------------------------------
_M = {}
def _one(path):
    import torch, kt_cnn as C
    if not _M:
        torch.set_num_threads(1); _M["H"] = Hnet(False); _M["H"].load_state_dict(torch.load(cache("x76_H.pt")))
        for q in "OC": _M[q] = Onet(); _M[q].load_state_dict(torch.load(cache(f"x76_{q}.pt")))
        for m in _M.values(): m.eval()
    L = C.crop(np.load(path)["L"].astype(np.float32)); out = []
    with torch.no_grad():
        P = torch.cat([torch.softmax(_M["H"](torch.from_numpy(L[a:a + 600].copy())[None, None])[0], -1) for a in range(0, len(L), 600) if len(L[a:a + 600]) >= 16 or a == 0]); n = len(P); g = np.random.default_rng(0)
        cut = [P[a:a + 150] for a in range(0, max(n - 37, 1), 150)]
        for q in "OC":
            v = [torch.log_softmax(_M[q]((w if q == "O" else w[torch.from_numpy(g.permutation(len(w)))])[None]), -1)[0].numpy() * len(w) for w in cut]; out.append(np.sum(v, 0) / sum(len(w) for w in cut))
    return np.stack(out)
def main_read(which, jobs):
    from multiprocessing import Pool
    t0 = time.time(); ps = A.paths(which)
    with Pool(jobs) as pool: R = np.array(pool.map(_one, ps, chunksize=16))
    np.savez(cache(f"x76_{which}.npz"), R=lsm(R)); print(which, "read", len(R), round(time.time() - t0), "s")
def main_tables():
    import kt_x35 as X35, kt_x63 as K63, kt_x34 as X, kt_x70 as K70
    I = json.load(open(cache("x76_order.json"))); Zd = dict(np.load(cache("x74_dev.npz"))); Zf = dict(np.load(cache("x74_F.npz"))); yd = A.dev_y(); F = X35.have(); v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in F]); Rd = np.load(cache("x76_dev.npz"))["R"]; Rf = np.load(cache("x76_F.npz"))["R"]; pc = lambda v: f"{100 * np.mean(v):.1f}"
    L = ["# Key trial X76: the chords, read in order (written by kt_x76.py tables)", "", f"H, the chord reader, names the chord on {100 * I['H']:.1f} percent of the held-out made songs' time. O reads the chords in order; C is the same network with the order destroyed. {I['n']} chord sheets, {I['held']} held out.", "", "| held-out sheets | O: right key | O: a fifth away | C: right key | C: a fifth away |", "|---|---:|---:|---:|---:|"]
    for k in [k[2:] for k in I["sheets"] if k.startswith("O ")]: o, c = I["sheets"]["O " + k], I["sheets"]["C " + k]; L.append(f"| {k} | {o[0]:.1f} | {o[1]:.1f} | {c[0]:.1f} | {c[1]:.1f} |")
    L += ["", "Alone on recordings (right key, percent; X67's counting reader had 52.1 on GTZAN and 53.8 on F):", "", "| set | shipped file | O | O, a fifth away | C |", "|---|---:|---:|---:|---:|"]; at = 0; sets = []
    for n in A.DEV: m = len(X.outside(n)[0]); sets.append((n, Zd["p"][at:at + m], Rd[at:at + m], yd[at:at + m])); at += m
    for n, p, R, t in sets + [("F", Zf["p"], Rf, y)]: a = R.argmax(2); L.append(f"| {n} | {pc(p.argmax(1) == t)} | {pc(a[:, 0] == t)} | {pc(K70.fifth(a[:, 0], t))} | {pc(a[:, 1] == t)} |")
    h, hd = A.place(Zf, y), A.place(Zd, yd); own = h == 0; uns = np.exp(Zf["p"].max(1)) < A.CUT; a0 = Zf["cand"][:, 0]
    L += ["", f"The test: choosing among the shipped file's three on F, {len(y)} songs:", "", "| rule | weights | right on every song | minus the shipped file's order | verdict | on songs under 0.71 | a fifth away |", "|---|---|---:|---|---|---|---:|", f"| the shipped file's order | | {pc(own)} | | | {pc(own[uns])} | {pc(K70.fifth(a0, y))} |"]
    for j, nm in enumerate(("with O (the measure)", "with C (the control)")):
        f = lambda Z, R: np.stack([np.take_along_axis(Z["p"], Z["cand"], 1), np.take_along_axis(R[:, j], Z["cand"], 1)], 2); g = hd >= 0; w = A.fit(f(Zd, Rd)[g], hd[g]); a = (f(Zf, Rf) @ w).argmax(1); ok = a == h; m, lo, hi = A.boot(ok.astype(float) - own); u = A.boot(ok[uns].astype(float) - own[uns])
        L.append(f"| {nm} | {w[0]:.2f}, {w[1]:.2f} | {pc(ok)} | {m:+.1f} ({lo:+.1f} to {hi:+.1f}) | {'HELPS' if lo > 0 else 'HARMS' if hi < 0 else 'NOT SHOWN'} | {pc(ok[uns])}, {u[0]:+.1f} ({u[1]:+.1f} to {u[2]:+.1f}) | {pc(K70.fifth(Zf['cand'][np.arange(len(y)), a], y))} |")
    open(os.path.join(HERE, "x76_chord_order_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def main_look():
    """after the verdict, no plan: does O add anything on whole songs when the weights are F's own (10-fold)? All 24 keys open, one term for minor."""
    import kt_x70 as K70
    P, Y, _ = K70.public(); y = Y["F"]; p = np.log(P["S"]["F"] + 1e-9); R = np.load(cache("x76_F.npz"))["R"]; own = p.argmax(1) == y; first = np.log(np.load(cache("x75_first.npz"))["first"] + 1e-6); fo = np.random.default_rng(5).integers(0, 10, len(y))
    D = {"chords in order (O)": R[:, 0], "chords counted (C)": R[:, 1], "the control's four key models": np.log(P["EC"]["F"] + 1e-9), "the first 20 seconds": first}; O, C, E, T = D; res = {}
    L = ["# Key look X76: the chords on whole songs (written by kt_x76.py look; after the verdict, no plan)", "", "F, the weights fitted on F itself, 10-fold: a lead for a set of songs not seen yet, and no verdict.", "", "| read together | right on every song | minus the shipped file | a fifth away |", "|---|---:|---|---:|", f"| the shipped file | {100 * own.mean():.1f} | | {100 * K70.fifth(p.argmax(1), y).mean():.1f} |"]
    for n in ([O], [C], [E], [E, O], [T], [T, O]):
        X = np.stack([p] + [D[k] for k in n] + [np.broadcast_to((np.arange(24) >= 12).astype(float), p.shape)], 2); a = np.zeros(len(y), int)
        for f in range(10): t = fo != f; a[~t] = (X[~t] @ A.fit(X[t], y[t])).argmax(1)
        res[tuple(n)] = a == y; m = A.boot((a == y).astype(float) - own); L.append(f"| the shipped file, {', '.join(n)} | {100 * np.mean(a == y):.1f} | {m[0]:+.1f} ({m[1]:+.1f} to {m[2]:+.1f}) | {100 * K70.fifth(a, y).mean():.1f} |"); print(L[-1], flush=True)
    d = lambda a, b: "{:+.1f} ({:+.1f} to {:+.1f})".format(*A.boot(res[a].astype(float) - res[b])); L += ["", f"O on top of the four key models {d((E, O), (E,))}; O on top of the opening {d((T, O), (T,))}; order over counting {d((O,), (C,))}."]
    open(os.path.join(HERE, "x76_full_song_look.md"), "w").write("\n".join(L) + "\n"); print(L[-1])
def selftest():
    import torch
    torch.manual_seed(0); m = Onet().eval(); x = torch.softmax(torch.randn(2, 40, 24), -1); r = torch.from_numpy(rot(x.numpy(), 3).copy())
    with torch.no_grad(): a, b = m(x).numpy(), m(r).numpy()
    assert np.allclose(rot(a, 3), b, atol=1e-5)                                    # chords moved up three semitones, keys moved up three
    H = Hnet().eval()
    with torch.no_grad(): assert H(torch.zeros(1, 1, 148, 126)).shape == (1, 37, 24)
    S = sheets(); assert len(S) > 900 and all(s.max() < 24 for _, s, _ in S); V = np.mean([[np.mean(s == k) for k in range(24)] for _, s, md in S if md == 0], 0); print(len(S), "sheets;", "major-home time on I, IV, V:", np.round(100 * V[[0, 5, 7]], 1)); assert V[0] > V[5] > 0.1 and V[7] > 0.1
    p = lsm(np.eye(24)[np.arange(24)] * 8.0); hear = Hear(p, np.arange(24), np.random.default_rng(0)); s = np.array([0, 0, 5, 19, 7]); assert (hear(s, 0).argmax(1) == s).all(); D = made(); print(len(D), "made songs with chords"); print("selftest passes")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    {"selftest": selftest, "chords": lambda: main_chords(opt("--threads", 2)), "order": lambda: main_order(opt("--threads", 2)), "read": lambda: main_read(a[1], opt("--jobs", 4)), "tables": main_tables, "look": main_look}[a[0]]()
