#!/usr/bin/env python3
"""Key trial X34: can Deckie find a song's key more than 80 percent of the time? The measure, fixed first; then the
students taught again by the students, and four trainings read together.

  python kt_x34.py train 1 <seed> [--threads 1]   round 1: key trial X10's student recipe unchanged (the published
                                                  file is the teacher), seeds 400, 1, 2, 3 -> $CACHE/x34_r1_<seed>.pt
  python kt_x34.py teacher 2 [--jobs 4]           the four round-1 students together read every open recording
                                                  at twelve pitch shifts -> $CACHE/x34_teacher2.npz
  python kt_x34.py train 2 <seed> [--threads 1]   round 2: the same recipe, taught by that teacher -> x34_r2_<seed>.pt
  python kt_x34.py read [--jobs 4]                every reader as shipped on the validation recordings and the four
                                                  outside sets -> $CACHE/x34_read.npz
  python kt_x34.py tables                         -> x34_eighty_results.md, x34_clips_<set>.tsv

EVALUATION ONLY. No audio, data set or trained number is written into the repository and no model file is published.
The sheets hold clip ids, labels and the candidate's 24 probabilities. Data and features as for key trial X10
(README.md): kt_fetch.py tests, lists, fsl, fmak, fma, wtc; GTZAN under $DECKIE_KT_DATA/gtzan; kt_x10.py fetch, feats
and teacher; kt_ship.py feats; kt_x4.py feats.

EVERYTHING BELOW WAS FIXED ON DEC 6, 2026, BEFORE ANY MODEL OF THIS TRIAL WAS TRAINED OR SCORED.

THE QUESTION. The goal set on Dec 6, 2026: Deckie finds a song's key more than 80 percent of the time. Read plainly:
of all songs, with no song set aside, the key Deckie thinks likeliest is the labelled key (home note and mode) on
more than 80 in 100.

WHAT WAS KNOWN BEFORE THIS TRIAL (from the sheets in this folder and the published record; none of it is a result
of this trial).
  * On every clip of MTG, GiantSteps Key and GTZAN pooled (2,709 clips) the shipped file is right on 63.3 percent and
    Apple on 67.8. One of the two is right on 76.7 percent; on 14.5 percent both name the same key and the label
    names another. A vote of all 71 readers the trials have trained is right on 64.6.
  * GiantSteps Key's labels and their expert revision (GiantSteps+) name the same key on 390 of the 467 clips the
    revision gives a single key (83.5 percent). Scored against the revision, the shipped file is right on 80.3
    percent of those clips and Apple on 86.7; against the original labels, on 70.0 and 77.5.
  * No published reader is right on more than about 72 percent of GiantSteps Key's 604 clips with their original
    labels (rekordbox 71.9 in 2015; a fine-tuned 330-million-number model 72.2 in 2026). The highest figure found for
    GiantSteps+ is a vendor's 79.7.
  * On the shipped file's surest half of the pooled clips its key is right on 79.5 percent.

THE MEASURES, all with the shipped reading (one reading, no pitch shifts, stretches of 600 frames) unless said.
  M1, the question as asked: every clip given its likeliest key, exact, pooled over MTG (the 1,270 with a plain
      label and an Apple reading), GiantSteps Key (603) and GTZAN (836), original labels. Passed above 80.0.
  M2, the question on labels an expert has checked: every clip given its likeliest key, exact, on GiantSteps+'s
      single-key clips (modal names by their third; the 468 of x_clips_gsplus_key_modal.tsv). Passed above 80.0;
      "clearly" only if the lower end of the 95 percent interval (Wilson) is above 80.0.
  M3, the question for the keys Deckie shows: of the clips where the top probability is at least 0.5 (the shipped
      rule), the share right, pooled as M1, with the share of clips shown beside it. Passed above 80.0 only with the
      share shown reported; a pass with fewer than half the clips shown is called a pass on a minority of songs.
  Beside them: each set alone; home note; mode given the home note; major- and minor-labelled; MTG's confidence-2
  clips; the 389 GiantSteps clips where both labellings agree; and kt_x5's paired comparison with Apple on every clip.
  M1 is the measure the question names. M2 and M3 are reported whatever M1 gives and are not substitutes for it.

EXPECTED, written before the run: M1 will not pass. The readers' shared disagreements with the labels put the labels'
own ceiling in the low to middle 80s, and no reader of any kind is within eight points of 80 on these labels. M2 may
pass. This trial is the largest step the shipped recipe's own data allows that had not been taken: it is run to find
how far that is, not because 80 on M1 is expected of it.

WHY THIS STEP. Two things have moved the every-clip score in the trials: teaching a fresh model on a better reader's
answers over all the open audio (X10, X11: MTG +2.1 to 2.8) and reading several trainings together (X8's three:
pooled +2.2, interval +1.0 to +3.3). They have not been combined, and X10 listed a second round as untried. Here the
teacher of round 2 is four round-1 students read together at twelve pitch shifts, a better reader than the one file
X10 used; its students are read together again.

ROUND 1. kt_x10's "student" recipe, unchanged (the published file at twelve shifts teaches; kt_cnn.Net; the human-
  labelled training recordings and the teacher-labelled open recordings in every batch; the shipped recipe's steps,
  snippets, shifts, optimiser, validation and stopping rule), with seeds 400, 1, 2, 3 (torch and numpy seeds as
  kt_x10.SEEDS; 3 is torch 3, numpy 3).
THE ROUND-2 TEACHER. For each open recording (kt_x10.open_pool), each round-1 student reads it at the twelve shifts of
  kt_cnn.TTA, the answers turned back and their log-probabilities averaged; the four students' averages are averaged;
  THE LEAN (x4_lean.json, against the students' training mix) is added and one temperature, fitted on the shipped
  recipe's validation recordings read the same way, is applied. A recording is used when the top probability is at
  least 0.5 and it is not by a validation uploader or artist; its target is the 24 probabilities (kt_x10's rule).
ROUND 2. The same recipe with that teacher's targets, seeds 400, 1, 2, 3.
THE CANDIDATE, named here: E2, the four round-2 students read together as shipped (each once; their log-probabilities
  averaged; THE LEAN; one temperature fitted on the validation recordings; a key shown at 0.5).
  Reported beside it and never chosen among: each student alone (D0 is the one-file form, seed 400); E1, the four
  round-1 students read together; E2 at twelve pitch shifts; the published file S.
  Also reported, marked as designed after a look at these sets: E2 with the share of minor estimated from the
  set's own answers with no labels (expectation-maximisation on the two-way prior, to convergence, no setting).

WHAT COUNTS. M1, M2, M3 as above for E2. A gain over S on M1 is called real if the paired bootstrap's 95 percent
interval (10,000 draws, seed 20261206) excludes zero. Nothing is tuned, chosen or stopped on the outside sets."""
import os, sys, json, csv, time, collections, hashlib, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

CACHE = kt.CACHE
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2), "3": (3, 3)}
ORDER = ("400", "1", "2", "3")
SETS = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"), ("gsplus", "GiantSteps+"))
POOL = ("mtg", "gs", "gtzan")
RESULTS = os.path.join(kt.HERE, "x34_eighty_results.md")
BOOT_SEED = 20261206

def share(): return json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
def lsm(x): x = x - x.max(-1, keepdims=True); return x - np.log(np.exp(x).sum(-1, keepdims=True))
def softmax(x): return np.exp(lsm(x))
def pt(rnd, seed): return os.path.join(CACHE, f"x34_r{rnd}_{seed}")

def load_model(rnd, seed):
    import torch, kt_cnn as C
    m = C.Net(); m.load_state_dict(torch.load(pt(rnd, seed) + ".pt")); m.eval(); return m

def read12(model, L148):
    """(24,) mean log-probabilities of one recording over the twelve shifts of kt_cnn.TTA, turned back to its own
    pitch; long recordings in stretches of 600 frames weighed by length (kt_x4's stretches)."""
    import torch, kt_cnn as C, kt_x4 as X4
    L = L148.astype(np.float32); n = L.shape[0]; tot = np.zeros((len(C.TTA), 24)); w = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(X4.STRETCH, n - a)
            if m < X4.SHORTEST and a > 0: break
            X = np.stack([C.crop(L[a:a + m], s) for s in C.TTA])[:, None]
            tot += model(torch.from_numpy(np.ascontiguousarray(X))).numpy().astype(np.float64) * m; w += m; a += m
    lp = lsm(tot / w)
    return np.mean([np.concatenate([np.roll(lp[i, :12], -s), np.roll(lp[i, 12:], -s)]) for i, s in enumerate(C.TTA)], axis=0)

# ------------------------------------------------------------------------------------------------ the teacher
_M = None
def _teach(item):
    global _M
    import torch; torch.set_num_threads(1)
    if _M is None: _M = [load_model(1, s) for s in ORDER]
    rid, path = item; L = np.load(path)["L"]
    if L.shape[0] < 8: return rid, None
    return rid, np.mean([read12(m, L) for m in _M], axis=0)

def validation():
    import kt_ship as KS
    va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]
    return va, np.array([int(r["target"].argmax()) for r in va])

def lean_of(rnd):
    info = json.load(open(pt(rnd, ORDER[0]) + ".json")); tm = info["train_minor"]; sh = share()
    return float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))

def main_teacher(jobs):
    from multiprocessing import Pool
    import kt_x10 as X10, kt_x4 as X4
    pool_ = X10.open_pool(); items = sorted((k, v[0]) for k, v in pool_.items()); res = {}; t0 = time.time()
    with Pool(jobs) as pool:
        for k, (rid, lp) in enumerate(pool.imap_unordered(_teach, items, chunksize=16), 1):
            if lp is not None: res[rid] = lp
            if k % 2000 == 0: print(f"  {k}/{len(items)} {time.time() - t0:.0f}s", flush=True)
    ids = sorted(res); lp = np.array([res[i] for i in ids]); lean = lean_of(1)
    va, yv = validation(); ms = [load_model(1, s) for s in ORDER]
    v = np.array([np.mean([read12(m, r["L"]) for m in ms], axis=0) for r in va]); v[:, 12:] += lean
    T = X4.temperature(v, yv, X4.lean_weights(yv, share())); P = softmax(v / T); sh = P.max(1) >= 0.5
    np.savez_compressed(os.path.join(CACHE, "x34_teacher2.npz"), ids=np.array(ids), lp12=lp, lean=lean, T=T)
    print(f"round-2 teacher read {len(ids)} open recordings in {time.time() - t0:.0f}s; lean {lean:.4f}, temperature {T:.4f}; on the {len(va)} validation "
          f"recordings exact {100 * (P.argmax(1) == yv).mean():.1f}, a key shown on {100 * sh.mean():.1f} percent, right on {100 * (P.argmax(1)[sh] == yv[sh]).mean():.1f}")

def teacher_rows(rnd):
    """the teacher-labelled recordings of a round: kt_x10.teacher_labels for round 1; the same rule on x34_teacher2.npz."""
    import kt_x10 as X10, kt_ship as KS, kt_x4 as X4
    if rnd == 1: return X10.teacher_labels()
    z = np.load(os.path.join(CACHE, "x34_teacher2.npz")); pool_ = X10.open_pool(); real = KS.load_real()
    ups = sorted({v["uploader"] for v in {**KS.fsl_usable(), **KS.fmak_usable(), **KS.wtc_usable()}.values()})
    held = {ups[r["group"]] for r in real if r["group"] % 5 == 0}; rows = []; why = collections.Counter()
    for rid, lp in zip(z["ids"], z["lp12"]):
        path, kind, grp = pool_[str(rid)]
        if grp in held: why["validation uploader or artist"] += 1; continue
        p = X4.shipped_probs(lp, float(z["lean"]), float(z["T"]))
        if p.max() < 0.5: why["the teacher shows no key"] += 1; continue
        rows.append({"id": str(rid), "path": path, "target": p.astype(np.float32), "kind": kind}); why["used"] += 1
    return rows, why

# ------------------------------------------------------------------------------------------------ training
def main_train(rnd, seed, threads):
    """kt_x10.main_train's student branch, with the round's teacher; nothing else differs."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    per_pass = (H + X4.PSEUDO_CAP + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    if seed == "400": model = C.Net(); torch.manual_seed(400); rng = np.random.default_rng(0)
    else: torch.manual_seed(ts); model = C.Net(); rng = np.random.default_rng(ns)
    teach, why = teacher_rows(rnd)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP)))
    tm = h / C.BATCH * float(np.mean([r["target"][12:].sum() for r in tr_real])) + (1 - h / C.BATCH) * float(np.mean([r["target"][12:].sum() for r in teach]))
    print(f"[round {rnd} seed {seed}] human-labelled {H} ({h} a batch), teacher-labelled {len(teach)} {dict(why)}, by kind {dict(collections.Counter(r['kind'] for r in teach))}; training mix {100 * tm:.1f} % minor; {steps} steps", flush=True)
    def batches():
        ih, it = rng.permutation(H), rng.permutation(len(teach)); ah = at = 0
        for _ in range(steps):
            if ah + h > H: ih, ah = rng.permutation(H), 0
            if at + C.BATCH - h > len(teach): it, at = rng.permutation(len(teach)), 0
            yield [tr_real[i] for i in ih[ah:ah + h]] + [teach[i] for i in it[at:at + C.BATCH - h]]; ah += h; at += C.BATCH - h
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time(); model.train()
    for k, rows in enumerate(batches(), 1):
        X, Y = make(rows); loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        ep = k / per_pass
        if k % per_pass == 0 and (int(ep) % C.VAL_EVERY == 0 or k == steps):
            acc = float((C.predict(model, va).argmax(1) == yv).mean()); model.train()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, int(ep))
            print(f"[round {rnd} seed {seed}] pass {int(ep)} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
    model.load_state_dict(best[1]); model.eval(); torch.save(model.state_dict(), pt(rnd, seed) + ".pt")
    json.dump({"teacher_labelled": len(teach), "teacher_left_out": {k: v for k, v in why.items() if k != "used"}, "human_per_batch": h, "human_labelled": H, "train_minor": tm,
               "stopped_at_pass": best[2], "validation_exact": best[0], "seconds": time.time() - t0, "steps": steps}, open(pt(rnd, seed) + ".json", "w"))

# ------------------------------------------------------------------------------------------------ reading
def outside(name):
    """ids, keys 0..23, Apple's keys (-1 where there is none), and for MTG the label's confidence."""
    import kt_x10 as X10
    ids, labels, y, apple = X10.outside(name)
    if name == "gs":
        ap = X10.apple_of("giantsteps"); apple = np.array([kt.key_of(ap.get(i, "")) if kt.key_of(ap.get(i, "")) is not None else -1 for i in ids])
    if name == "gsplus":
        ap = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x9_giantsteps_apple.tsv")), delimiter="\t")}
        apple = np.array([kt.key_of(ap.get(i, "")) if kt.key_of(ap.get(i, "")) is not None else -1 for i in ids])
    return list(ids), np.asarray(y), np.asarray(apple)

def _read(job):
    """one trained model on the validation recordings and every outside clip: as shipped (folded 16-bit numbers, one
    reading) and at twelve shifts; raw log-probabilities, no lean."""
    rnd, seed = job
    import torch, kt_cnn as C, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    if rnd == 0: flat = X10.published()[0]; model = None
    else: model = load_model(rnd, seed); flat = X4.folded(model)
    one = lambda L: lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat))
    va, _ = validation(); out = {"va": np.array([one(r["L"]) for r in va])}
    if model is not None: out["va12"] = np.array([read12(model, r["L"]) for r in va])
    for name, _ in SETS:
        Ls = [np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"] for i in outside(name)[0]]   # fixed after the plan: GTZAN's features are in their own folder
        out[name] = np.array([one(L) for L in Ls])
        if rnd == 2: out[name + "12"] = np.array([read12(model, L) for L in Ls])
    return rnd, seed, out, hashlib.sha256(flat.astype("<f2").tobytes()).hexdigest()

def main_read(jobs):
    from multiprocessing import Pool
    todo = [(0, "S")] + [(r, s) for r in (1, 2) for s in ORDER if os.path.exists(pt(r, s) + ".pt")]; res = {}; sha = {}
    with Pool(min(jobs, len(todo))) as pool:
        for rnd, seed, out, h in pool.imap_unordered(_read, todo):
            tag = "S" if rnd == 0 else f"r{rnd}_{seed}"; sha[tag] = h; print(tag, "read", flush=True)
            for k, v in out.items(): res[f"{tag}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x34_read.npz"), **res); json.dump(sha, open(os.path.join(CACHE, "x34_sha.json"), "w"), indent=1)

# ------------------------------------------------------------------------------------------------ tables
def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return 100 * (c - h) / d, 100 * (c + h) / d

def em_prior(P, base, iters=1000):
    """the share of minor among a set's clips estimated from the reader's own answers (Saerens et al. 2002), and the
    probabilities under it. base: the share the reader was leaned to."""
    b = np.array([1 - base, base]); t = b.copy()
    for _ in range(iters):
        Q = P * np.repeat(t / b, 12); Q /= Q.sum(1, keepdims=True); t = np.array([Q[:, :12].sum(1).mean(), Q[:, 12:].sum(1).mean()])
    return Q, float(t[1])

def readers():
    """name -> {set: (n, 24) probabilities}, each with its lean and its temperature from the validation recordings."""
    import kt_x4 as X4, kt_x10 as X10
    R = np.load(os.path.join(CACHE, "x34_read.npz")); sh = share(); _, yv = validation(); w = X4.lean_weights(yv, sh); out = {}; notes = {}
    def finish(name, f, lean, T=None):
        v = f("va").copy(); v[:, 12:] += lean
        if T is None: T = X4.temperature(v, yv, w)
        d = {}
        for s, _ in SETS:
            a = f(s).copy(); a[:, 12:] += lean; d[s] = softmax(a / T)
        out[name] = d; notes[name] = {"lean": lean, "temperature": T, "validation_exact": float((v.argmax(1) == yv).mean())}
    _, lean_s, T_s = X10.published(); finish("S", lambda s: R[f"S/{s}"], lean_s, T_s)
    for rnd, tag in ((1, "C"), (2, "D")):
        have = [s for s in ORDER if f"r{rnd}_{s}/va" in R.files]
        if not have: continue
        lean = lean_of(rnd)
        for i, s in enumerate(ORDER):
            if s in have: finish(f"{tag}{i}", lambda k, s=s: R[f"r{rnd}_{s}/{k}"], lean)
        if len(have) == len(ORDER):
            finish(f"E{rnd}", lambda k: lsm(np.mean([R[f"r{rnd}_{s}/{k}"] for s in ORDER], axis=0)), lean)
            if rnd == 2: finish("E2 at twelve shifts", lambda k: lsm(np.mean([R[f"r2_{s}/{k}12"] for s in ORDER], axis=0)), lean)
    return out, notes

def boot(a, b, seed=BOOT_SEED, draws=10000):
    rng = np.random.default_rng(seed); d = a.astype(float) - b.astype(float); n = len(d)
    m = np.array([d[rng.integers(0, n, n)].mean() for _ in range(draws)]); return 100 * d.mean(), 100 * np.percentile(m, 2.5), 100 * np.percentile(m, 97.5)

def main_tables():
    P, notes = readers(); S = {s: outside(s) for s, _ in SETS}; lines = []; say = lines.append
    conf = {r["id"]: r for r in csv.DictReader(open(os.path.join(kt.HERE, "bench_readers.tsv")), delimiter="\t")} if os.path.exists(os.path.join(kt.HERE, "bench_readers.tsv")) else {}
    def cat(d, sets=POOL): return np.concatenate([d[s] for s in sets])
    Y = np.concatenate([S[s][1] for s in POOL]); A = np.concatenate([S[s][2] for s in POOL])
    say("# Key trial X34: results (written by kt_x34.py tables)\n")
    say(f"Readers: S the published file; C0 to C3 round-1 students; E1 those four together; D0 to D3 round-2 students; E2 those four together (the candidate).\n")
    say("| reader | lean | temperature | validation exact |\n|---|---:|---:|---:|")
    for k, v in notes.items(): say(f"| {k} | {v['lean']:.4f} | {v['temperature']:.4f} | {100 * v['validation_exact']:.1f} |")
    say("\n## Every clip given its likeliest key: exact, percent (M1 is the pooled column, M2 the last)\n")
    say("| reader | MTG 1,270 | GiantSteps Key | GTZAN | pooled (M1) | pooled home note | pooled mode given home | GiantSteps+ (M2) | its 95 % interval |\n|---|---:|---:|---:|---:|---:|---:|---:|---|")
    def row(name, top):
        t = cat(top); h = (t % 12 == Y % 12); g = top["gsplus"] == S["gsplus"][1]; lo, hi = wilson(int(g.sum()), len(g))
        return (f"| {name} | " + " | ".join(f"{100 * (top[s] == S[s][1]).mean():.1f}" for s in POOL) + f" | **{100 * (t == Y).mean():.1f}** | {100 * h.mean():.1f} | {100 * (t[h] == Y[h]).mean():.1f} | **{100 * g.mean():.1f}** | {lo:.1f} to {hi:.1f} |")
    for k, d in P.items(): say(row(k, {s: d[s].argmax(1) for s in d}))
    say(row("Apple (clips it read)", {s: np.where(S[s][2] >= 0, S[s][2], -1) for s, _ in SETS}))
    if "E2" in P:
        Q = {s: em_prior(P["E2"][s], share())[0] for s, _ in SETS}; say(row("E2, the set's own share of minor (designed after a look)", {s: Q[s].argmax(1) for s in Q}))
        say("\n## E2 against the published file and against Apple, every clip, pooled (paired bootstrap, 95 %)\n")
        e = cat({s: P["E2"][s].argmax(1) for s in POOL}) == Y; s0 = cat({s: P["S"][s].argmax(1) for s in POOL}) == Y; m = A >= 0
        d, lo, hi = boot(e, s0); say(f"- E2 minus S: {d:+.1f} points ({lo:+.1f} to {hi:+.1f}) on {len(Y)} clips.")
        d, lo, hi = boot(e[m], (A == Y)[m]); say(f"- E2 minus Apple: {d:+.1f} points ({lo:+.1f} to {hi:+.1f}) on {int(m.sum())} clips.")
    say("\n## Keys shown (top probability at least 0.5): percent of clips shown, percent of shown keys right (M3 is the pooled column)\n")
    say("| reader | MTG | GiantSteps Key | GTZAN | pooled (M3) | GiantSteps+ | pooled: most clips that can be shown with 80 % right |\n|---|---|---|---|---|---|---:|")
    for k, d in P.items():
        cells = []
        for grp in [(s,) for s in POOL] + [POOL, ("gsplus",)]:
            p = cat(d, grp); y = np.concatenate([S[s][1] for s in grp]); sh = p.max(1) >= 0.5
            cells.append(f"{100 * sh.mean():.1f}, {100 * (p.argmax(1)[sh] == y[sh]).mean():.1f}")
        p = cat(d); o = np.argsort(-p.max(1)); cum = np.cumsum((p.argmax(1) == Y)[o]) / np.arange(1, len(o) + 1); ge = np.where(cum[20:] >= 0.8)[0]
        say(f"| {k} | " + " | ".join(cells) + f" | {100 * (ge.max() + 21) / len(o) if len(ge) else 0:.1f} |")
    say("\n## Where the labels are surest: exact on every clip, percent\n")
    say("| reader | MTG, confidence 2 | GiantSteps clips where both labellings agree | major-labelled, pooled | minor-labelled, pooled |\n|---|---:|---:|---:|---:|")
    ids_m = S["mtg"][0]; c2 = np.array([conf.get(i, {}).get("conf", conf.get(i, {}).get("confidence", "")) == "2" for i in ids_m])
    gp = dict(zip(S["gsplus"][0], S["gsplus"][1])); agree = np.array([gp.get(i, -9) == y for i, y in zip(S["gs"][0], S["gs"][1])])
    for k, d in list(P.items()) + [("Apple", None)]:
        top = {s: (d[s].argmax(1) if d else S[s][2]) for s, _ in SETS}; t = cat(top)
        say(f"| {k} | {100 * (top['mtg'] == S['mtg'][1])[c2].mean() if c2.any() else float('nan'):.1f} ({int(c2.sum())}) | {100 * (top['gs'] == S['gs'][1])[agree].mean():.1f} ({int(agree.sum())}) | {100 * (t == Y)[Y < 12].mean():.1f} | {100 * (t == Y)[Y >= 12].mean():.1f} |")
    open(RESULTS, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
    if "E2" in P:
        for s, _ in SETS:
            with open(os.path.join(kt.HERE, f"x34_clips_{s}.tsv"), "w", newline="") as fh:
                w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["id", "label", "apple"] + [kt.key_name(k) for k in range(24)])
                for i, cid in enumerate(S[s][0]): w.writerow([cid, kt.key_name(int(S[s][1][i])), kt.key_name(int(S[s][2][i])) if S[s][2][i] >= 0 else ""] + [f"{x:.6f}" for x in P["E2"][s][i]])

if __name__ == "__main__":
    a = sys.argv; n = lambda flag, d: int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"]: main_train(int(a[2]), a[3], n("--threads", 1))
    elif a[1:2] == ["teacher"]: main_teacher(n("--jobs", 4))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
