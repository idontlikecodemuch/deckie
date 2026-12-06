#!/usr/bin/env python3
"""Key trial X27: other ways for the shipped key model to settle on one answer. No training; evaluation only.

WRITTEN ON DEC 5, 2026, BEFORE ANY RULE BELOW WAS RUN ON ANY RECORDING. Known when this was written: letter X26 (on the
clips the shipped reader doubts, its home note changes through a clip whose notes do not; the right home note is its
likeliest in some quarter of about half the doubted clips it gets wrong; the doubt is mostly between keys a fifth
apart).

WHAT THE MODEL GIVES. The shipped model turns the spectrogram into one set of 24 scores for every 1.6 seconds of the
  clip (a "moment": 8 spectrogram frames; a two-minute clip has 75). The shipped reader takes the plain mean of those
  scores over the clip, leans it toward minor, and turns it into 24 probabilities. That mean is rule M0. Every rule
  below starts from the same per-moment scores of the same shipped file and combines them another way. A rule ends
  in 24 scores; the lean is the shipped one; the temperature that turns scores into probabilities is fitted for each
  rule on the validation recordings by the shipped recipe (kt_x4.temperature), because a rule changes how sure the
  scores look. M0 keeps the shipped temperature.

THE RULES, each from a principle, each with its settings fixed here.
  M0  the plain mean of the moments' scores (as shipped). It is the most likely single key if every moment is an
      independent reading of one key.
  M1  the mean of the moments' probabilities. A soft vote: a moment that is very sure of a wrong key cannot rule the
      right key out, as it can in M0.
  M2  the mean of the scores, each moment weighed by how sure it is (one minus its entropy over the 24 keys, as a
      share of the largest possible). Sure moments are the ones with notes to hear.
  M3  the mean of the scores of the surest moments only, leaving out the least sure quarter, half or three quarters
      (M3-25, M3-50, M3-75).
  M4  the mean of the scores of the moments with the most pitched sound, leaving out the quarter or half with the
      least (M4-25, M4-50). Pitched sound is letter X26's measure, per moment.
  M5  a vote: each moment votes for its likeliest key; the scores are the logs of the vote shares (one moment's worth
      of votes spread evenly, so no key has none).
  M6  agreement between stretches: the clip is cut into 4 or 8 equal stretches (M6-4, M6-8), each read by the plain
      mean; the home note most stretches give wins (a tie goes to the note whose stretches are surer), and the answer
      is the mean of those stretches' scores. This is "the answer the stretches agree on most".
  M7  smoothing in order: the moments are read as a chain that keeps its key from one moment to the next with
      probability 0.9 or 0.99 (M7-90, M7-99) and otherwise moves to any other key; each moment's probabilities are
      revised by its neighbours on both sides (the forward-backward method), then averaged. It resists changing key
      from one moment to the next without forbidding it.
  M8  the middle value (median) over the moments of each key's score, in place of the mean. A few odd moments cannot
      pull it.
  S3  the clip read at three pitch positions (as it is, one semitone up, one down, by moving the window on the
      spectrogram), each answer turned back to the clip's own pitch, and the scores averaged. The model was taught
      with such shifts; reading at several asks it the same question in neighbouring keys.
  S12 the same at all 12 positions the features allow (4 semitones down to 7 up).
  C   S12 with the best single-reading rule (below) used at each position, if that rule is not M0.
  Not attempted: stretches laid on the bar grid. One moment of the model is 1.6 seconds, close to a whole bar of club
    music, and a grid needs the first beat of the bar, which nothing cheap here gives reliably. Letter X21 tests it.

THE CHOICE, MADE ON THE TRAINING SIDE ONLY. The validation recordings are the 188 human-labelled recordings by artists
  the shipped model did not learn from (kt_ship.load_real, group % 5 == 0), the same ones its temperature was fitted
  on. Each is read at all 12 pitch positions, so each rule is tried on every recording in 12 keys. A rule's
  validation figure is the home note right, averaged over the positions of a recording and then over recordings (S12
  and C have one reading a recording; S3 has ten).
    THE CHOSEN RULE is the one with the highest validation figure; a tie within 0.05 points goes to the rule listed
      first above.
    THE CHOSEN RULE AT NO EXTRA COST is the same among M0 to M8, which read the clip once.
  Both are written to x27_choice.json and pushed before any test clip is scored. The validation recordings are not
  club music and are few; a rule that helps the doubted club clips may not show there. That is the price of not
  choosing on test clips, and it is stated in the results.

THE TEST CLIPS, SCORED ONCE, EVERY RULE. The 2,709 clips of MTG, GiantSteps Key and GTZAN that Apple has read
  (committed sheets), read at the clip's own pitch.
  THE MEASURES.
    Home note right, every clip given a key (the rule's likeliest key): pooled and each set; and the rule's figure
      less M0's on the same clips, with a paired bootstrap interval (10,000 draws, seed 20261205, 95 percent).
    Home note right on the clips the shipped reader is not sure of (469; today 40.6 percent, Apple 53.4), pooled and
      on GiantSteps Key (29 against 51).
    Wrong answers by kind: parallel, relative, a neighbouring scale, further away.
    Keys right, every clip given a key. Mode right when the home note is right.
    As shipped at 0.5: the share of clips shown a key; and on the clips shown, the rule's share right less Apple's,
      with kt_x5.compare's paired interval and sign test, pooled as kt_x9.py compare pools.
    Cost: the reading time as a multiple of one reading by the model, and the rule's own arithmetic in milliseconds.
  A RULE IS BETTER if the home note right on every clip rises with an interval that excludes zero and no set falls by
    more than half a point.

WHAT A RESULT WOULD MEAN FOR THE TRAINED TRIALS.
  A single-reading rule (M1 to M8) is better: the wavering is noise around the right answer that a different pooling
    removes. A learned weighting of moments (X15) is then likely to work, and may add little to the rule; if the rule
    is M7, reading the moments in order (X23) is likelier to work. The rule is worth shipping by itself if it is
    better and costs nothing.
  Only S3, S12 or C is better: the model is unsteady in its hearing, not in which moments it trusts. That points to
    learning (X24, labels) or to teaching steadiness across pitch, more than to X15, X21 or X23. Whether to ship it
    is a question of its cost.
  No rule is better: the wavering is not noise that pooling averages away. The model reads different things in
    different parts of the clip, and its surest moments are not its right ones. X15 has little to pick from unless it
    learns a cue other than sureness or pitched sound; X21 and X23 would have to bring new information (where the bar
    starts, what came before), not a better average.

  python kt_x27.py moments [--jobs 4]                               # the model's per-moment scores, to the cache; scores nothing
  python kt_x27.py choose                                           # validation recordings only -> x27_choice.json
  python kt_x27.py score                                            # the test clips, once"""
import os, sys, csv, json, time
import numpy as np
import kt

SEED, DRAWS = 20261205, 10000
SHIFTS = tuple(range(-4, 8))
CHOICE = os.path.join(kt.HERE, "x27_choice.json")
RESULTS = os.path.join(kt.HERE, "x27_settling_results.md")
MARK = "<!-- {e}: written by kt_x27.py {e}; begin -->", "<!-- {e}: end -->"
SETS = ("MTG", "GiantSteps Key", "GTZAN")
SINGLE = ("M0", "M1", "M2", "M3-25", "M3-50", "M3-75", "M4-25", "M4-50", "M5", "M6-4", "M6-8", "M7-90", "M7-99", "M8")
NAMES = {"M0": "M0, the plain mean (as shipped)", "M1": "M1, mean of probabilities", "M2": "M2, weighed by sureness", "M3-25": "M3-25, surest three quarters", "M3-50": "M3-50, surest half",
         "M3-75": "M3-75, surest quarter", "M4-25": "M4-25, most pitched three quarters", "M4-50": "M4-50, most pitched half", "M5": "M5, a vote of moments", "M6-4": "M6-4, 4 stretches agree",
         "M6-8": "M6-8, 8 stretches agree", "M7-90": "M7-90, smoothing in order, stays 0.9", "M7-99": "M7-99, smoothing in order, stays 0.99", "M8": "M8, the median", "S3": "S3, three pitch positions",
         "S12": "S12, twelve pitch positions", "C": "C, twelve positions with the chosen single-reading rule"}
home = lambda k: np.asarray(k) % 12
minor = lambda k: np.asarray(k) // 12
scale = lambda k: (home(k) + 3 * minor(k)) % 12
pct = lambda v: 100 * float(np.mean(v)) if len(v) else float("nan")
sg = lambda x: "0.0" if f"{x:+.1f}" in ("+0.0", "-0.0") else f"{x:+.1f}"
cache = lambda name: os.path.join(kt.CACHE, name)

def boot(v):
    v = np.asarray(v, float); rng = np.random.default_rng(SEED); n = len(v)
    return np.percentile(np.array([v[rng.integers(0, n, n)].mean() for _ in range(DRAWS)]) * 100, [2.5, 97.5])

def kind(a, b):
    a, b = np.asarray(a), np.asarray(b); d = (7 * (scale(a) - scale(b))) % 12; w = np.minimum(d, 12 - d)
    return np.where(a == b, 0, np.where(home(a) == home(b), 1, np.where(w == 0, 2, np.where(w == 1, 3, 4))))

# ------------------------------------------------------------------------------------------------ the model's moments
_flat = None
def moments(L):
    """One clip's spectrogram (frames, 148) -> Z (moments, 12 positions, 24) scores, w (moments,) weights whose mean of
    Z at a position is exactly the shipped reader's score there, and ps (moments,) the pitched share of each moment."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_x4 as X4
    from scipy.ndimage import median_filter
    v = torch.from_numpy(_flat); at = 2; layers = []
    for o, i, kh, kw in X4.SHAPES:
        wt = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; layers.append((wt, b))
    X = np.stack([C.crop(L.astype(np.float32), s) for s in SHIFTS]); n = X.shape[1]
    if n < 8: return None
    m = np.expm1(L.astype(np.float32)); r = np.maximum(m - median_filter(m, size=(1, 25), mode="nearest"), 0); pf = r[:, 14:140].sum(1) / np.maximum(m[:, 14:140].sum(1), 1e-9)
    Z, w, ps = [], [], []; a = 0
    with torch.no_grad():
        while a < n:
            k = min(X4.STRETCH, n - a)
            if k < X4.SHORTEST and a > 0: break
            x = torch.from_numpy(np.ascontiguousarray(X[:, a:a + k]))[:, None] * v[0] + v[1]
            for blk in range(4):
                for j in (0, 1):
                    wt, b = layers[2 * blk + j]; x = Fn.elu(Fn.conv2d(x, wt, b, padding=(wt.shape[2] // 2, wt.shape[3] // 2)))
                if blk < 3: x = Fn.max_pool2d(x, 2)
            z = Fn.conv2d(Fn.elu(Fn.conv2d(x, *layers[8])), *layers[9])[:, :, :, 0].permute(2, 0, 1).numpy()     # (moments, 12, 24)
            c = z.shape[0]; Z.append(z); w.append(np.full(c, k / c)); ps.append(np.array([pf[a + 8 * j:a + 8 * j + 8].mean() for j in range(c)])); a += k
    return np.concatenate(Z).astype(np.float32), np.concatenate(w).astype(np.float32), np.concatenate(ps).astype(np.float32)

def _mom(path):
    import torch; torch.set_num_threads(1)
    return moments(np.load(path)["L"])

def save(name, ids, res, extra):
    keep = [i for i, r in enumerate(res) if r is not None]; off = np.cumsum([0] + [len(res[i][1]) for i in keep])
    np.savez(cache(f"x27_moments_{name}.npz"), ids=np.array([ids[i] for i in keep]), off=off, Z=np.concatenate([res[i][0] for i in keep]), w=np.concatenate([res[i][1] for i in keep]),
             ps=np.concatenate([res[i][2] for i in keep]), **{k: np.asarray(v)[keep] for k, v in extra.items()})
    print(f"{name}: {len(keep)} recordings, {off[-1]} moments ({len(ids) - len(keep)} too short to read)", flush=True)

def main_moments(jobs):
    global _flat
    import torch, hashlib, multiprocessing as mp, kt_cnn as C, kt_x4 as X4, kt_x5 as X5, kt_x11 as X11, kt_x26 as X26, kt_ship as KS
    torch.set_num_threads(1); model = C.Net(); model.load_state_dict(torch.load(cache("x4_cnn_mix.pt"))); model.eval()
    half = X4.folded(model).astype("<f2"); _flat = half.astype(np.float32)
    if hashlib.sha256(half.tobytes()).hexdigest() != X5.MODEL_SHA256: sys.exit("the cached model is not the shipped file")
    va = [r for r in KS.load_real() if r["group"] % 5 == 0]; S = X26.sheets()
    todo = [("va", [r["id"] for r in va], [cache(f"fsl/{r['id']}.npz") for r in va], {"y": [int(r["target"].argmax()) for r in va]})]
    for name, key in (("MTG", "mtg"), ("GiantSteps Key", "gs")): todo.append((key, S[name]["ids"], [cache(f"feat/{i}.npz") for i in S[name]["ids"]], {}))
    todo.append(("gtzan", S["GTZAN"]["ids"], [cache(f"x11_gtzan/{i}.npz") for i in S["GTZAN"]["ids"]], {}))
    with mp.get_context("fork").Pool(jobs) as pool:
        for name, ids, paths, extra in todo: save(name, ids, pool.map(_mom, paths, chunksize=4), extra)

def load(name):
    z = np.load(cache(f"x27_moments_{name}.npz")); off = z["off"]; Z, w, ps = z["Z"], z["w"], z["ps"]          # each read from the file once
    return {"ids": [str(i) for i in z["ids"]], "clips": [(Z[a:b], w[a:b], ps[a:b]) for a, b in zip(off[:-1], off[1:])], "y": z["y"] if "y" in z.files else None}

# ------------------------------------------------------------------------------------------------ the rules
def soft(z):
    z = z - z.max(-1, keepdims=True); p = np.exp(z); return p / p.sum(-1, keepdims=True)
def wmean(z, w): return (z * w[:, None]).sum(0) / w.sum()
def entropy(p): return -(p * np.log(p + 1e-30)).sum(-1)

def rule(name, z, w, ps):
    """One clip at one pitch position: z (moments, 24) scores, w weights, ps pitched share -> (24,) scores."""
    n = len(z)
    if name == "M0": return wmean(z, w)
    if name == "M1": return np.log(wmean(soft(z), w) + 1e-9)
    if name == "M2": c = 1 - entropy(soft(z)) / np.log(24); return wmean(z, w * np.maximum(c, 1e-6))
    if name.startswith("M3") or name.startswith("M4"):
        q = int(name.split("-")[1]) / 100; keep = max(1, int(np.ceil((1 - q) * n)))
        order = np.argsort(entropy(soft(z)), kind="stable") if name.startswith("M3") else np.argsort(-ps, kind="stable"); i = order[:keep]; return wmean(z[i], w[i])
    if name == "M5":
        votes = np.bincount(z.argmax(1), weights=w, minlength=24); return np.log((votes + w.mean() / 24) / (w.sum() + w.mean()))
    if name.startswith("M6"):
        k = min(int(name.split("-")[1]), n); cut = [(i * n // k, (i + 1) * n // k) for i in range(k)]; sc = np.array([wmean(z[a:b], w[a:b]) for a, b in cut]); h = sc.argmax(1) % 12
        sure = soft(sc).max(1); count = np.bincount(h, minlength=12); tie = np.flatnonzero(count == count.max()); win = tie[int(np.argmax([sure[h == t].sum() for t in tie]))]
        return sc[h == win].mean(0)
    if name.startswith("M7"):
        stay = int(name.split("-")[1]) / 100; A = np.full((24, 24), (1 - stay) / 23); np.fill_diagonal(A, stay); e = soft(z); f = np.zeros_like(e); b = np.ones_like(e)
        f[0] = e[0] / 24; f[0] /= f[0].sum()
        for t in range(1, n): f[t] = e[t] * (f[t - 1] @ A); f[t] /= f[t].sum()
        for t in range(n - 2, -1, -1): b[t] = A @ (e[t + 1] * b[t + 1]); b[t] /= b[t].sum()
        g = f * b; g /= g.sum(1, keepdims=True); return np.log(wmean(g, w) + 1e-9)
    if name == "M8": return np.median(z, axis=0)
    raise ValueError(name)

def back(s, shift): return np.concatenate([np.roll(s[:12], -shift), np.roll(s[12:], -shift)])    # scores at a pitch position -> the clip's own pitch

def read(clip, name, base=0, inner="M0"):
    """A rule's 24 scores for one clip read at pitch position `base` (0 is the clip's own pitch), turned back."""
    Z, w, ps = clip; r = inner if name == "C" else "M0" if name in ("S3", "S12") else name; at = lambda s: back(rule(r, Z[:, SHIFTS.index(s)], w, ps), s)
    if name == "S3": return np.mean([at(base + d) for d in (-1, 0, 1)], axis=0)
    if name in ("S12", "C"): return np.mean([at(s) for s in SHIFTS], axis=0)
    return at(base)

def probs(scores, T):
    import kt_x11 as X11
    lp = scores - scores.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); lp[:, 12:] += X11.SHIPPED_LEAN; return soft(lp / T)

def write(e, lines):
    body = "\n".join(lines) + "\n"; print(body); b, n = MARK[0].format(e=e), MARK[1].format(e=e)
    s = open(RESULTS).read() if os.path.exists(RESULTS) else ""
    s = s[:s.index(b) + len(b)] + "\n\n" + body + "\n" + s[s.index(n):] if b in s and n in s else s + f"\n{b}\n\n{body}\n{n}\n"
    open(RESULTS, "w").write(s)

# ------------------------------------------------------------------------------------------------ the choice, on validation only
def main_choose():
    import kt_x4 as X4, kt_x11 as X11
    V = load("va"); y = V["y"]; share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    def figure(name, inner="M0"):
        bases = (0,) if name in ("S12", "C") else SHIFTS[1:-1] if name == "S3" else SHIFTS
        return np.array([np.mean([home(read(c, name, b, inner).argmax()) == home(t) for b in bases]) for c, t in zip(V["clips"], y)])
    def temp(name, inner="M0"):
        s = np.array([read(c, name, 0, inner) for c in V["clips"]]); lp = s - s.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); lp[:, 12:] += X11.SHIPPED_LEAN
        return X4.temperature(lp, y, X4.lean_weights(y, share))
    F = {n: figure(n) for n in SINGLE + ("S3", "S12")}
    def best(names):
        top = max(pct(F[n]) for n in names); return next(n for n in names if pct(F[n]) >= top - 0.05)
    single = best(SINGLE); inner = single
    if single != "M0": F["C"] = figure("C", single)
    order = [n for n in SINGLE + ("S3", "S12", "C") if n in F]; chosen = best(order)
    T = {n: (X11.SHIPPED_T if n == "M0" else temp(n, inner if n == "C" else "M0")) for n in order}
    out = ["### The validation recordings: the home note right, each recording read at 12 pitch positions", "",
           f"{len(y)} recordings by artists the shipped model did not learn from. The temperature fitted for M0 by the shipped recipe here is {temp('M0'):.3f}; the shipped reader's is {X11.SHIPPED_T:.3f}.", "",
           "| Rule | Home note right, percent | Less M0, points (interval) | Temperature fitted | |", "|---|---:|---:|---:|---|"]
    for n in order:
        d = F[n] - F["M0"]; lo, hi = boot(d); mark = " and ".join(m for m, c in (("**the chosen rule**", n == chosen), ("**the chosen rule at no extra cost**", n == single)) if c)
        out.append(f"| {NAMES[n]} | {pct(F[n]):.1f} | {sg(pct(d))} ({sg(lo)} to {sg(hi)}) | {T[n]:.3f} | {mark} |")
    json.dump({"chosen": chosen, "chosen_at_no_extra_cost": single, "inner_rule_of_C": inner if "C" in F else None, "temperature": {n: T[n] for n in order},
               "validation_home_note_right": {n: round(pct(F[n]), 2) for n in order}}, open(CHOICE, "w"), indent=1)
    write("validation", out + ["", f"Chosen before any test clip was scored: **{NAMES[chosen]}**; at no extra cost: **{NAMES[single]}**.", ""])

# ------------------------------------------------------------------------------------------------ the test clips, once
def main_score():
    import kt_x5 as X5, kt_x26 as X26
    ch = json.load(open(CHOICE)); T = ch["temperature"]; order = list(T); S = X26.sheets(); inner = ch["inner_rule_of_C"] or "M0"
    P = {n: {} for n in order}
    for name, key in (("MTG", "mtg"), ("GiantSteps Key", "gs"), ("GTZAN", "gtzan")):
        D = load(key)
        if D["ids"] != [str(i) for i in S[name]["ids"]]: sys.exit(f"{name}: the cached moments are not the sheet's clips, in order")
        for n in order: P[n][name] = probs(np.array([read(c, n, 0, inner) for c in D["clips"]]), T[n])
        d = int((P["M0"][name].argmax(1) != S[name]["deckie"]).sum()); print(f"{name}: M0's likeliest key differs from the committed sheet's on {d} of {len(S[name]['deckie'])} clips", flush=True)
        if d > 3: sys.exit(f"{name}: M0 is not the shipped reader")
    cat = lambda f: np.concatenate([f(n) for n in SETS]); y = cat(lambda n: S[n]["y"]); apple = cat(lambda n: S[n]["apple"]); doubt = cat(lambda n: S[n]["answer"] == "none"); gsd = S["GiantSteps Key"]["answer"] == "none"
    pred = {n: cat(lambda s: P[n][s].argmax(1)) for n in order}; top = {n: cat(lambda s: P[n][s].max(1)) for n in order}; hr = {n: home(pred[n]) == home(y) for n in order}
    mark = lambda n: NAMES[n] + (" **(chosen)**" if n == ch["chosen"] else "") + (" **(chosen at no extra cost)**" if n == ch["chosen_at_no_extra_cost"] else "")
    out = ["### The test clips: the home note right, every clip given a key", "",
           f"Apple: all {pct(home(apple) == home(y)):.1f}; " + "; ".join(f"{s} {pct(home(S[s]['apple']) == home(S[s]['y'])):.1f}" for s in SETS) + f"; on the clips the shipped reader is not sure of {pct((home(apple) == home(y))[doubt]):.1f} "
           f"(GiantSteps Key {pct((home(S['GiantSteps Key']['apple']) == home(S['GiantSteps Key']['y']))[gsd]):.1f}).", "",
           "| Rule | All, 2,709 | Less M0, points (interval) | MTG | GiantSteps Key | GTZAN | Largest fall of a set, points | Not-sure clips, 469 | Not-sure clips of GiantSteps Key, 89 | Better by the rule |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    better = {}
    for n in order:
        d = hr[n].astype(int) - hr["M0"].astype(int); lo, hi = boot(d); per = {s: pct(home(P[n][s].argmax(1)) == home(S[s]["y"])) for s in SETS}; base = {s: pct(home(P["M0"][s].argmax(1)) == home(S[s]["y"])) for s in SETS}
        fall = max(base[s] - per[s] for s in SETS); better[n] = n != "M0" and lo > 0 and fall <= 0.5
        out.append(f"| {mark(n)} | {pct(hr[n]):.1f} | {sg(pct(d))} ({sg(lo)} to {sg(hi)}) | " + " | ".join(f"{per[s]:.1f}" for s in SETS) + f" | {max(fall, 0):.1f} | {pct(hr[n][doubt]):.1f} | "
                   f"{pct((home(P[n]['GiantSteps Key'].argmax(1)) == home(S['GiantSteps Key']['y']))[gsd]):.1f} | {'' if n == 'M0' else 'yes' if better[n] else 'no'} |")
    out += ["", "### The test clips: keys, the mode, and the kinds of wrong answer, every clip given a key", "",
            "| Rule | Keys right | Mode right when the home note is right | Parallel | Relative | A neighbouring scale | Further away |", "|---|---:|---:|---:|---:|---:|---:|"]
    for n in order + ["Apple"]:
        p = apple if n == "Apple" else pred[n]; k = kind(p, y); h = home(p) == home(y)
        out.append(f"| {'Apple' if n == 'Apple' else mark(n)} | {pct(p == y):.1f} | {pct((p == y)[h]):.1f} | " + " | ".join(f"{pct(k == i):.1f}" for i in (1, 2, 3, 4)) + " |")
    out += ["", "### The test clips: the keys each rule would show at 0.5, against Apple's keys on the same clips", "",
            "| Rule | Shown a key, percent of clips | Clips shown | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for n in order:
        s = top[n] >= 0.5; c = X5.compare((pred[n] == y)[s], (apple == y)[s])
        out.append(f"| {mark(n)} | {pct(s):.1f} | {c['n']:,} | {c['deckie']:.1f} | {c['apple']:.1f} | {X5.signed(c['diff'])} | {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {c['only_d']} | {c['only_a']} | {X5.p_text(c['p'])} |")
    # cost
    D = load("mtg"); clip = D["clips"][0]; t = {}
    for n in SINGLE:
        t0 = time.perf_counter()
        for _ in range(50): rule(n, clip[0][:, SHIFTS.index(0)], clip[1], clip[2])
        t[n] = (time.perf_counter() - t0) / 50 * 1000
    out += ["", "### Cost", "", f"The rule's own arithmetic on one two-minute clip ({len(clip[1])} moments), in Python on this machine; the model's reading itself takes a few tenths of a second.", "",
            "| Rule | Readings by the model | The rule's arithmetic, milliseconds | Needs |", "|---|---:|---:|---|"]
    for n in order:
        reads = 3 if n == "S3" else 12 if n in ("S12", "C") else 1; base_rule = inner if n == "C" else n if n in SINGLE else "M0"
        need = "the per-moment pitched share (one pass over the spectrogram)" if base_rule.startswith("M4") else "the model's per-moment scores kept, not only their mean" if base_rule != "M0" else ""
        out.append(f"| {NAMES[n]} | {reads} | {t[base_rule] * reads:.2f} | {need} |")
    wins = [n for n in order if better[n]]
    out += ["", "### The verdict, by the rule written beforehand", "",
            "- Better (the home note right on every clip rises with an interval that excludes zero, and no set falls by more than half a point): " + (", ".join(NAMES[n] for n in wins) if wins else "no rule") + ".",
            f"- The chosen rule ({NAMES[ch['chosen']]}): {'better' if better[ch['chosen']] else 'not better'}. The chosen rule at no extra cost ({NAMES[ch['chosen_at_no_extra_cost']]}): "
            + ("it is M0 itself." if ch["chosen_at_no_extra_cost"] == "M0" else "better." if better[ch["chosen_at_no_extra_cost"]] else "not better."), ""]
    write("test", out)

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "moments": main_moments(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif a[1] == "choose": main_choose()
    elif a[1] == "score": main_score()
