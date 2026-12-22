#!/usr/bin/env python3
"""Key trial X74: the model as its own ear. Evaluation only; nothing is trained but two or three weights of a rule and
nothing that ships changes here. Plan written and committed before any score of this trial.

WHY. The right key is among the shipped file's three likeliest on 87.6 percent of songs and first on 66. The owner
asked whether a second run of the model could choose among the three the way a listener would: try each and see which
fits. X28 taught a second model to judge the song lined up on each candidate, and X48 let every other reader pick
between the first two; neither beat the first reader's own order. Two ways are untried, and neither needs a new model.

THE TWO EARS, fixed here. The candidates are the shipped file's (S) three likeliest keys.
  D, the sound. A steady home note (or home chord) of each candidate is played under the song: its picture, made by
  rule from a synthesised tone, is added to the song's picture (sums of amplitude, before the logarithm), and S reads
  the song again. Two facts per candidate: how sure S then is of that candidate, and how far its whole answer moved
  from the answer without the tone (Kullback-Leibler). Four settings: note or chord, at a quarter or at the whole of
  the song's own mean level.
  N, the picture. The song is moved so the candidate's home note sits on A and compared with recordings whose key is
  known, moved the same way: the 941 human-labelled training recordings, as many major as minor. One fact per
  candidate: the mean cosine to its 10 nearest of the candidate's mode. Two settings: the mean spectrum, or S's own
  last inner layer (mean and spread over time).

THE RULE. For each ear a conditional logit over the three candidates, on S's log-probability and the ear's facts,
fitted on the 2,711 development clips (GTZAN, GiantSteps Key, MTG); the setting is the one with the best 5-fold
log-likelihood there. No term for major or minor, because X48's pickers gained only by leaning.

THE TEST. F, the 4,659 fresh songs by the corrected sheet, once, with the chosen settings: the right key on every song,
the rule minus S's own first choice, 95 percent interval by bootstrap over songs. HELPS above 0, HARMS below 0, else
NOT SHOWN. Two ears are tested, so a HELPS with its lower end under +0.5 is called a lead. Beside it: songs S is
unsure of (under 0.71), mistakes put right and right answers spoiled, the share called minor.

THE PART OF THE SONG (a look, no verdict). For a person's ear, on F's unsure songs with the right key among the three:
how often each 20-second piece, read alone (X63's saved readings), ranks the right one first of the three: the opening,
the second piece, the middle, the loudest, the ending, and the piece in which S is surest between the three. X63 found
that F's openings are unusually telling and the owner's library's are not, so the opening's figure is F's own.
Corrected before the tables ran: X63's saved readings are the control's four models' (X34), not the shipped file's, so
the pieces take the control's lean and the whole song they are set against is the control's too (its pieces pooled).

  python kt_x74.py selftest
  python kt_x74.py read dev|F [--jobs 4]     # readings -> cache/x74_*.npz (F reads only the settings dev chose)
  python kt_x74.py choose                    # the settings and weights, from the development clips
  python kt_x74.py tables                    # -> x74_own_ear_results.md
"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CUT, K, NN, SEED, DRAWS = 0.71, 3, 10, 20261222, 10000
TONES = [("note", 0.25), ("note", 1.0), ("chord", 0.25), ("chord", 1.0)]; PICS = ["spectrum", "inner"]; DEV = ("gtzan", "gs", "mtg")

def cache(*a):
    import kt; return os.path.join(kt.CACHE, *a)
def lsm(a): a = a - a.max(-1, keepdims=True); return a - np.log(np.exp(a).sum(-1, keepdims=True))

def net(X, flat):
    """(N, T, 126) -> (N, 24) scores and (N, 96) the last inner layer's mean and spread: kt_x4.shipped_scores, batched."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    v = torch.from_numpy(flat.astype(np.float32)); at = 2; W = []
    for o, i, kh, kw in X4.SHAPES:
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; W.append((w, v[at:at + o])); at += o
    N, n = X.shape[:2]; tot = 0; m1 = 0; m2 = 0; c = 0; ws = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(X4.STRETCH, n - a)
            if m < X4.SHORTEST and a > 0: break
            x = torch.from_numpy(np.ascontiguousarray(X[:, a:a + m], dtype=np.float32))[:, None] * v[0] + v[1]
            for b in range(4):
                for j in (0, 1): w, q = W[2 * b + j]; x = Fn.elu(Fn.conv2d(x, w, q, padding=(w.shape[2] // 2, w.shape[3] // 2)))
                if b < 3: x = Fn.max_pool2d(x, 2)
            x = Fn.elu(Fn.conv2d(x, *W[8])); tot = tot + Fn.conv2d(x, *W[9]).mean(dim=(2, 3)).numpy().astype(np.float64) * m; ws += m
            m1 = m1 + x.sum(dim=(2, 3)).numpy(); m2 = m2 + (x ** 2).sum(dim=(2, 3)).numpy(); c += x.shape[2] * x.shape[3]; a += m
    mu = m1 / c; return tot / ws, np.concatenate([mu, np.sqrt(np.maximum(m2 / c - mu ** 2, 0))], 1)

_T = {}
def tone(kind, key):
    """(148,) mean amplitude picture of a steady note or chord on key's home note, summing to 1 over the 126 bins read."""
    if (kind, key) not in _T:
        import kt_extract as E
        t = np.arange(2 * E.SR) / E.SR; r = 48 + (key % 12) - (12 if key % 12 > 7 else 0); y = np.zeros(len(t))     # MIDI 41..55 sits mid-picture
        notes = [r - 12 if r >= 45 else r, r, r + 12] + ([] if kind == "note" else [r + (4 if key < 12 else 3), r + 7])
        for m in notes:
            f = 440 * 2 ** ((m - 69) / 12)
            for h in range(1, 7): y += np.sin(2 * np.pi * f * h * t + h * m) / h
        p = np.expm1(E.logspec((y / np.abs(y).max()).astype(np.float32))[3:-3]).mean(0); _T[kind, key] = p / p[E.BASE:E.BASE + E.NB_MODEL].sum()
    return _T[kind, key]

def lined(L, key):
    """the picture moved so key's home note sits on A, inside the shifts the cached picture allows."""
    import kt_cnn as C
    s = (9 - key % 12) % 12; s = s - 12 if s > 7 else s; return C.crop(L, s)

def facts(L, tones, flat, lean, T):
    """one recording -> S's log-probabilities, its three candidates, D's facts per tone setting, N's two descriptions per candidate."""
    import kt_cnn as C, kt_extract as E
    L = L.astype(np.float32); base = C.crop(L); fin = lambda z: lsm((lsm(z) + np.r_[np.zeros(12), np.full(12, lean)]) / T)
    z, _ = net(base[None], flat); p = fin(z)[0]; cand = np.argsort(-p, kind="stable")[:K]; amp = np.expm1(base); lev = amp.sum(1).mean(); X = []
    for kind, g in tones:
        for k in cand: X.append(np.log1p(amp + g * lev * tone(kind, k)[E.BASE:E.BASE + E.NB_MODEL].astype(np.float32)))
    D = np.zeros((len(tones), K, 2))
    for j in range(len(tones)):
        q = fin(net(np.stack(X[j * K:(j + 1) * K]), flat)[0]); D[j, :, 0] = q[np.arange(K), cand]; D[j, :, 1] = (np.exp(p) * (p - q)).sum(1)
    Y = np.stack([lined(L, k) for k in cand]); _, inner = net(Y, flat); return p, cand, D, Y.mean(1), inner

_S = None
def _one(job):
    global _S
    import torch; torch.set_num_threads(1)
    if _S is None: import kt_x10 as X10; _S = X10.published()
    path, tones = job; return facts(np.load(path)["L"], tones, *_S)
def _ref(job):
    global _S
    import torch; torch.set_num_threads(1)
    if _S is None: import kt_x10 as X10; _S = X10.published()
    L, key = job; Y = lined(L.astype(np.float32), key)[None]; return Y.mean(1)[0], net(Y, _S[0])[1][0]

def paths(which):
    if which == "F": import kt_x35 as X35; return [X35.feat(str(s["id"])) for s in X35.have()]
    import kt_x34 as X; return [cache("x7_gtzan" if n == "gtzan" else "feat", i + ".npz") for n in DEV for i in X.outside(n)[0]]
def main_read(which, jobs):
    from multiprocessing import Pool
    t0 = time.time(); ps = paths(which); tones = TONES if which == "dev" else [TONES[json.load(open(cache("x74_choice.json")))["D"]["setting"]]]; out = []
    with Pool(jobs) as pool:
        if which == "dev":
            import kt_ship as KS
            tr = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5]; keys = np.array([int(r["target"].argmax()) for r in tr])
            R = pool.map(_ref, [(r["L"], int(k)) for r, k in zip(tr, keys)], chunksize=16); np.savez(cache("x74_refs.npz"), key=keys, spectrum=np.array([a for a, _ in R]), inner=np.array([b for _, b in R])); print(len(tr), "references", round(time.time() - t0), "s", flush=True)
        for n, r in enumerate(pool.imap(_one, [(p, tones) for p in ps], chunksize=8), 1):
            out.append(r)
            if n % 500 == 0: print(f"{which} {n}/{len(ps)} {time.time() - t0:.0f}s", flush=True)
    np.savez(cache(f"x74_{which}.npz"), **{k: np.array([o[j] for o in out]) for j, k in enumerate(("p", "cand", "D", "spectrum", "inner"))}); print(which, "read", len(out), round(time.time() - t0), "s")

def nearest(Z, pic, refs):
    """(n, 3) mean cosine of each candidate's picture to its 10 nearest references of the candidate's mode, equal numbers of each mode."""
    R = refs[pic]; key = refs["key"]; mu, sd = R.mean(0), R.std(0) + 1e-6; u = lambda a: (lambda b: b / np.linalg.norm(b, axis=-1, keepdims=True))((a - mu) / sd)
    if pic == "spectrum": R0 = R; u = lambda a: (lambda b: b / np.linalg.norm(b, axis=-1, keepdims=True))((a - a.mean(-1, keepdims=True)) - (R0 - R0.mean(-1, keepdims=True)).mean(0))
    rng = np.random.default_rng(SEED); m = min((key < 12).sum(), (key >= 12).sum()); out = np.zeros(Z["cand"].shape); V = u(Z[pic])
    for mode in (0, 1):
        I = rng.permutation(np.where(key // 12 == mode)[0])[:m]; s = np.sort(V @ u(R[I]).T, axis=-1)[..., -NN:].mean(-1); w = Z["cand"] // 12 == mode; out[w] = s[w]
    return out

def fit(X, hit):
    """conditional logit: X (n, 3, f), hit (n,) the right candidate's place; a small ridge; Newton."""
    w = np.zeros(X.shape[2]); w[0] = 1.0
    for _ in range(30):
        p = np.exp(lsm(X @ w)); g = (X[np.arange(len(X)), hit] - (p[..., None] * X).sum(1)).sum(0) - 0.1 * w; m = (p[..., None] * X).sum(1)
        H = np.einsum("nk,nki,nkj->ij", p, X, X) - m.T @ m + 0.1 * np.eye(len(w)); w = w + np.linalg.solve(H, g)
    return w
def design(Z, ear, j, refs):
    lp = np.take_along_axis(Z["p"], Z["cand"], 1)[..., None]
    if ear == "S": return lp
    return np.concatenate([lp, Z["D"][:, j]], 2) if ear == "D" else np.concatenate([lp, 10 * nearest(Z, PICS[j], refs)[..., None]], 2)
def place(Z, y): h = Z["cand"] == y[:, None]; return np.where(h.any(1), h.argmax(1), -1)
def dev_y(): import kt_x34 as X; return np.concatenate([np.asarray(X.outside(n)[1]) for n in DEV])
def main_choose():
    Z = dict(np.load(cache("x74_dev.npz"))); refs = dict(np.load(cache("x74_refs.npz"))); y = dev_y(); h = place(Z, y); I = h >= 0; fold = np.random.default_rng(SEED).integers(0, 5, len(y)); out = {}
    for ear, names in (("S", ["alone"]), ("D", TONES), ("N", PICS)):
        rows = []
        for j, nm in enumerate(names):
            X = design(Z, ear, j, refs); ll = 0; ok = np.zeros(len(y))
            for f in range(5):
                t = I & (fold != f); v = fold == f; q = lsm(X @ fit(X[t], h[t])); ok[v] = q[v].argmax(1) == h[v]; e = v & I; ll += q[e, h[e]].sum()
            rows.append((ll / I.sum(), 100 * ok.mean(), fit(X[I], h[I]).tolist())); print(ear, nm, f"log-likelihood {rows[-1][0]:.4f}, exact {rows[-1][1]:.1f}, weights", np.round(rows[-1][2], 3))
        b = int(np.argmax([r[0] for r in rows])); out[ear] = {"setting": b, "w": rows[b][2], "rows": rows}
    json.dump(out, open(cache("x74_choice.json"), "w")); print("S's own order, dev:", round(100 * np.mean(h == 0), 1))

def boot(d):
    J = np.random.default_rng(SEED).integers(0, len(d), (DRAWS, len(d))); b = 100 * d[J].mean(1); return 100 * d.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5)
def main_tables():
    import kt_x35 as X35, kt_x63 as K63
    Z = dict(np.load(cache("x74_F.npz"))); refs = dict(np.load(cache("x74_refs.npz"))); ch = json.load(open(cache("x74_choice.json"))); F = X35.have(); v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in F]); h = place(Z, y); own = h == 0
    uns = np.exp(Z["p"].max(1)) < CUT; L = ["# Key trial X74: the model as its own ear (written by kt_x74.py tables)", "", f"F, {len(y)} songs, the corrected sheet. S's first choice is right on {100 * own.mean():.1f} percent; the right key is among its three on {100 * (h >= 0).mean():.1f}. S is unsure (under {CUT}) of {100 * uns.mean():.1f} percent.", ""]
    L += ["Settings on the development clips (5-fold):", "", "| ear | setting | log-likelihood | exact key |", "|---|---|---:|---:|"]
    for e, nm in (("S", ["S's probability alone"]), ("D", [f"{a}, level {b:g}" for a, b in TONES]), ("N", PICS)):
        L += [f"| {e} | {n}{' (chosen)' if j == ch[e]['setting'] and e != 'S' else ''} | {r[0]:.4f} | {r[1]:.1f} |" for j, (n, r) in enumerate(zip(nm, ch[e]["rows"]))]
    L += ["", "| ear | right on every song | minus S's own order | verdict | on the songs S is unsure of | put right | spoiled | called minor |", "|---|---:|---|---|---|---:|---:|---:|", f"| S's own order | {100 * own.mean():.1f} | | | {100 * own[uns].mean():.1f} | | | {100 * np.mean(Z['cand'][:, 0] >= 12):.1f} |"]
    for e, nm in (("D", "D, the sound"), ("N", "N, the picture")):
        X = design(Z, e, 0 if e == "D" else ch[e]["setting"], refs); a = (X @ np.array(ch[e]["w"])).argmax(1); ok = a == h; m, lo, hi = boot(ok.astype(float) - own); u = boot(ok[uns].astype(float) - own[uns])
        L.append(f"| {nm} | {100 * ok.mean():.1f} | {m:+.1f} ({lo:+.1f} to {hi:+.1f}) | {('HELPS' if lo >= 0.5 else 'HELPS (a lead)') if lo > 0 else 'HARMS' if hi < 0 else 'NOT SHOWN'} | {100 * ok[uns].mean():.1f}, {u[0]:+.1f} ({u[1]:+.1f} to {u[2]:+.1f}) | {int((ok & ~own).sum())} | {int((own & ~ok).sum())} | {100 * np.mean(np.take_along_axis(Z['cand'], a[:, None], 1) >= 12):.1f} |")
    C = np.load(cache("chunks_F.npz")); I = np.where(uns & (h >= 0))[0]; hit = {}; names = ["the opening", "the second piece", "the middle", "the loudest", "the ending", "where S is surest between the three", "the whole song"]
    for i in I:
        q = lsm(C[f"P{F[i]['id']}"].astype(float)); n = len(q)
        if n < 4: continue
        q[:, 12:] += LEAN(); a = np.expm1(np.load(X35.feat(str(F[i]["id"])))["L"].astype(np.float32)).sum(1); st = K63.cuts(len(a), 100); loud = [a[s:s + 100].mean() for s in st][:n]
        r = lsm(q[:, Z["cand"][i]]); s2 = np.sort(r, 1); at = [0, 1, n // 2, int(np.argmax(loud)), n - 1, int((s2[:, -1] - s2[:, -2]).argmax())]
        for nm, k in zip(names, at): hit.setdefault(nm, []).append(r[k].argmax() == h[i])
        hit.setdefault(names[-1], []).append(lsm(q.mean(0))[Z["cand"][i]].argmax() == h[i])
    L += ["", f"The part of the song (a look): {len(hit[names[0]])} unsure songs with the right key among the three and at least four pieces; one 20-second piece read alone ranks the right key first of the three:", "", "| piece | right | against the whole song |", "|---|---:|---|"]
    for nm in names: v = np.array(hit[nm], float); m, lo, hi = boot(v - np.array(hit[names[-1]], float)); L.append(f"| {nm} | {100 * v.mean():.1f} | {'' if nm == names[-1] else f'{m:+.1f} ({lo:+.1f} to {hi:+.1f})'} |")
    open(os.path.join(HERE, "x74_own_ear_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def LEAN(): import kt_x34 as X; return X.lean_of(1)

def selftest():
    import kt_x4 as X4, kt_x10 as X10, kt_cnn as C, kt_extract as E
    flat, lean, T = X10.published(); L = np.load(paths("dev")[0])["L"].astype(np.float32)
    assert np.allclose(net(C.crop(L)[None], flat)[0][0], X4.shipped_scores(C.crop(L), flat), atol=1e-3)
    for key in range(24):                                                       # the chord alone is heard as its own home note; lining up puts every home on one place
        for kind in ("note", "chord"): assert abs(tone(kind, key)[E.BASE:E.BASE + E.NB_MODEL].sum() - 1) < 1e-6
    a = np.stack([lined(np.log1p(50 * tone("note", k))[None], k)[0] for k in range(12)]); assert all(np.corrcoef(a[0][20:80], b[20:80])[0, 1] > 0.3 for b in a)
    heard = [int(net(np.repeat(np.log1p(50 * tone("chord", k))[None, None, E.BASE:E.BASE + E.NB_MODEL], 64, 1).astype(np.float32), flat)[0][0].argmax()) for k in range(24)]; print("home note heard in the bare chord:", sum(a % 12 == k % 12 for k, a in enumerate(heard)), "of 24; mode too:", sum(a == k for k, a in enumerate(heard)))
    rng = np.random.default_rng(0); X = rng.normal(size=(4000, 3, 2)); w = np.array([1.0, 0.5]); h = (X @ w + rng.gumbel(size=(4000, 3))).argmax(1); assert np.abs(fit(X, h) - w).max() < 0.15
    t0 = time.time(); r = facts(L, TONES, flat, lean, T); assert r[2].shape == (4, 3, 2) and np.all(r[2][..., 1] > -1e-9); print(f"one clip of {len(L)} frames, four tones: {time.time() - t0:.2f}s; selftest passes")

if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    {"selftest": selftest, "choose": main_choose, "tables": main_tables, "read": lambda: main_read(a[1], jobs)}[a[0]]()
