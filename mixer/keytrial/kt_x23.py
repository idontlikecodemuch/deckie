#!/usr/bin/env python3
"""Key trial X23: the key model reads the song's moments in order, in place of averaging them.

  python kt_x23.py feats [--jobs 4]          spectrograms of the three test sets (as kt_x16.py feats)
  python kt_x23.py reach                     how far in time one unit of the shipped model sees, measured on the model
  python kt_x23.py train <recipe> <seed> [--threads 1]   recipe "order" (below) or "shipped" (kt_x4.py cnn mix);
                                             seed 1, 2 or 3 -> $CACHE/x23_<recipe>_<seed>.pt and .json; the state is
                                             saved after every validation pass and a stopped run picks up from there
  python kt_x23.py read [--jobs 4]           every trained model read as shipped on the validation recordings and the
                                             three test sets -> $CACHE/x23_probs.npz, x23_clips_<set>.tsv
  python kt_x23.py cost                      numbers, bytes, arithmetic and CPU time of the added layer
  python kt_x23.py tables                    every table, from the sheets alone -> x23_in_order_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels, Apple's keys and the readers' probabilities.

FIXED BEFORE ANY MODEL WAS TRAINED OR ANY TEST SCORE WAS LOOKED AT (Dec 5, 2026), and committed before training.
Nothing below is fitted, tuned or chosen on the test clips (MTG, GiantSteps Key, GTZAN). Every setting is the shipped
recipe's or follows from a principle stated here; the stopping pass and the temperature come from the shipped
recipe's validation recordings, as in letter X4.

WHAT ONE UNIT OF THE SHIPPED MODEL SEES. The input is five frames a second. Four blocks of two convolutions (5x5 then
3x3 in the first, 3x3 after), with 2x2 pooling after the first three blocks, then a layer that reads the whole pitch
axis at one time step, a 1x1 layer to 24 scores, and the mean over time. Worked out layer by layer, one unit at the
end sees 70 frames, 14 seconds, and there is one unit every 8 frames, 1.6 seconds. (`reach` checks this on the model
itself: it changes one input frame and finds which outputs move.) So the shipped model hears each 14-second window on
its own; the windows' 24 scores are then averaged over the song, and the mean is the same whatever order the windows
come in. Anything longer than 14 seconds, such as which chord an eight- or sixteen-bar phrase returns to, it cannot
use, except as how often each window's answer comes up.

THE CHANGE. One layer is put between the per-moment features and the answer: a recurrent layer that reads the
1.6-second steps in order. At each step the shipped model has 48 numbers (after the layer that reads the whole pitch
axis). A gated recurrent unit (GRU) with 24 numbers of memory reads those 48 forward through the song, a second one
reads them backward, and the two give 48 numbers per step. They are ADDED to the step's own 48 numbers, and the
shipped 1x1 layer turns the sum into 24 scores, averaged over the song as before. So each step's answer can now
depend on what came before it and what comes after, in order, as far as the stretch read goes.
  Why a recurrent layer and not attention across the song: attention with no sense of position treats the song as a
  set, the same in any order; giving it positions means choosing how far apart is far, tied to a length, and the
  model is taught on 30-second snippets and read on two-minute stretches. A recurrent layer reads order by what it
  is, works at any length with the same numbers, and costs the same per step at any length. Both directions because
  a listener judges a chord as home by what leads to it and what follows it (it is returned to).
  Why added to the step's own numbers (a residual) and not in place of them: the shipped evidence stays as it is and
  the layer can only add to it; at the start of training the added part is small and the model starts close to the
  shipped one. Why 24 numbers of memory a direction: the two directions together give back the 48 the step had, so
  nothing else in the model changes shape. No other size was tried.
  Nothing else changes: the convolutions, the 48-number layer, the dropout, the 1x1 layer, the mean over the song.

A LONG SONG. The shipped reader reads a song in stretches of 600 frames (two minutes) and averages the stretches'
scores by their lengths. The new reader does the same: each stretch is read as one sequence of up to 75 steps, the
memory starting empty at the stretch's start in each direction; order counts inside a stretch, not across stretches.
Every test clip is two minutes or shorter, so each test clip is one stretch. The model is taught on 30-second snippets
(18 steps), as the shipped model is, and read on stretches up to 75 steps; a gated memory is made to run at any length,
but how well it does past what it was taught on is not known beforehand. One check, reported only and never used to
choose: the candidate read in stretches of 150 frames (the taught length) beside its reading as shipped.

SIZE AND TIME (worked out here; `cost` measures them). The two directions hold 2 x 3 x (24 x 48 + 24 x 24 + 2 x 24)
= 10,656 numbers: 235,598 become 246,254 (+4.5 percent), 471,196 bytes become 492,508 as 16-bit numbers. Per step
the layer does 2 x 3 x (24 x 48 + 24 x 24) = 10,368 multiply-adds, about 0.8 million for a two-minute stretch; the
convolutions do far more (`cost` gives the figure). The layer's steps are in order and cannot run side by side, but
each is small. In plain Swift: one matrix-times-vector of 72 x 48 and one of 72 x 24 per step per direction, a
logistic and a tanh; about forty lines in LearnedKey.swift. (Not written in this trial.)

TEACHING. The shipped recipe, kt_x4.py cnn mix, unchanged: the human-labelled training recordings of the validation
split (group % 5 != 0) and 2,000 clips labelled by the untrained reader (drawn with default_rng(0)); 30-second
snippets, pitch shifts -4 to +7, batches of 32, Adam, the one-cycle schedule, 120 passes, validation every 4 passes,
the stopping rule (best validation exact from pass 40 on). Lean: THE LEAN (x4_lean.json) against the training mix's
share of minor. Temperature: fitted as kt_x4.main_export fits it, on the validation recordings read as shipped. Each
model is turned into 16-bit numbers (kt_x4.folded's order, then the recurrent layer's numbers) and read from them.

THE RUNS. Three trainings of each recipe, in this environment, one thread each:
  order recipe    O1, O2, O3          shipped recipe   R1, R2, R3
  Seed s: torch.manual_seed(s) before the model is made, and the training's numpy default_rng(s); the 2,000 clips
  always drawn with default_rng(0). O_s and R_s start from the same convolution numbers (the recurrent layer is made
  after them) and see the same snippets; they differ in the layer. (The published file's own run set its seed after
  making its model, so its start cannot be made again; seeds 1 to 3 are set first so every run can be.)
  S is the published file deckie-key-2b4fe8fa.f16 as the committed sheets have it (x5_same_songs.tsv, x9_gs_key.tsv,
  x9_gtzan.tsv; key trial X19 read the same): its likeliest key and its answer per clip. The file itself is not here.

THE CANDIDATE, named here before any training: O1. It is the one model scored against Apple. Nothing is chosen among
O1, O2, O3.

THE MEASURES. Test sets: MTG (the 1,270 clips with a plain label and an Apple key), GiantSteps Key (604 with a plain
label; 603 have an Apple key), GTZAN (837 with a key; 836 have an Apple key). Apple's keys: x5_same_songs.tsv (through
kt_x5.the_clips), x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv. A shown key is the likeliest key at probability 0.5 or
more. Paired tests are kt_x5.compare's (bootstrap 95 percent interval, 10,000 draws, seed 20261204; exact sign test).
  1. THE PART THIS IS AIMED AT, every clip given its likeliest key, over the 2,709 clips with an Apple key (key trial
     X19's clips): the home note right, pooled and on each set; the same on the clips S is not sure of (S's answer
     "none" in the committed sheets: no key and no home note at 0.5); the scale right (the Camelot number); and every
     answer by kind (right, parallel, relative, a neighbouring scale, further away; kt_x19.kind). For S, Apple, O1
     and every run. O1's home note right against Apple's and against S's, paired, pooled and on the not-sure clips.
  2. MAIN: pooled over the three sets, on the clips with an Apple key where the reader shows a key, its share right
     minus Apple's on those clips, with the interval and sign test; split by the label's mode; each set. For O1, and
     the pooled row for every run.
  3. On each test set and pooled, for Apple, S and every run with the spread: the share shown a key; shown keys
     right; the key right on every clip; the mode right when the home note is right (major-labelled, minor-labelled,
     the mean of the two).

WHAT COUNTS, fixed here.
  Ahead of Apple: O1's pooled difference (measure 2) is above zero and its interval excludes zero.
  The design moves the home note, beyond one training's luck: over the 2,709 clips, the lowest of O1, O2, O3's home
    note right is above the highest of R1, R2, R3's. Worse: the highest O below the lowest R. Otherwise flat.
  The same rule on measure 2's pooled difference with Apple, and on the home note on the clips S is not sure of.
  Anything else is described, not counted as a gain."""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
RUNS = [("R1", "shipped", "1"), ("R2", "shipped", "2"), ("R3", "shipped", "3"), ("O1", "order", "1"), ("O2", "order", "2"), ("O3", "order", "3")]
CAND = "O1"
SETS = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"))
RESULTS = os.path.join(kt.HERE, "x23_in_order_results.md")
BEGIN, END = "<!-- tables: written by kt_x23.py tables; begin -->", "<!-- tables: end -->"
MEM = 24                       # numbers of memory in each direction of the recurrent layer
STRETCH, SHORTEST, TAUGHT = 600, 16, 150

# ------------------------------------------------------------------------------------------------ the model
def make_net(recipe):
    import torch, torch.nn as nn, torch.nn.functional as Fn, kt_cnn as C
    if recipe == "shipped": return C.Net()
    class InOrder(C.Net):
        """kt_cnn.Net with a two-way GRU over the time steps, added to the steps' own 48 numbers before the 1x1 layer."""
        def __init__(self):
            super().__init__(); self.gru = nn.GRU(48, MEM, batch_first=True, bidirectional=True)
        def forward(self, x):
            x = self.norm(x)
            x = self.drop(Fn.max_pool2d(self.b1(x), 2)); x = self.drop(Fn.max_pool2d(self.b2(x), 2)); x = self.drop(Fn.max_pool2d(self.b3(x), 2))
            x = self.drop(self.b4(x)); x = Fn.elu(self.pbn(self.proj(x)))            # (N, 48, steps, 1)
            z = x[..., 0].transpose(1, 2); g, _ = self.gru(z)                         # (N, steps, 48)
            return self.out((z + g).transpose(1, 2)[..., None]).mean(dim=(2, 3))
    return InOrder()

GRU_NAMES = ("weight_ih_l0", "weight_hh_l0", "bias_ih_l0", "bias_hh_l0")
def flat_of(model, recipe):
    """the numbers as 16-bit floats: kt_x4.folded's order, then (order recipe) the GRU's, forward then backward."""
    import kt_x4 as X4
    f = X4.folded(model)
    if recipe == "order":
        g = [getattr(model.gru, n + sfx).detach().numpy().ravel() for sfx in ("", "_reverse") for n in GRU_NAMES]
        f = np.concatenate([f, np.concatenate(g).astype(np.float16)])
    return f

def scores_as_shipped(L126, flat, recipe, stretch=STRETCH):
    """(24,) scores of one spectrogram (frames, 126) from the 16-bit numbers, read in stretches as shipped."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    v = torch.from_numpy(flat.astype(np.float32)); at = 2; layers = []
    for o, i, kh, kw in X4.SHAPES:
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; layers.append((w, b))
    gru = None
    if recipe == "order":
        gru = torch.nn.GRU(48, MEM, batch_first=True, bidirectional=True)
        for sfx in ("", "_reverse"):
            for n in GRU_NAMES:
                p = getattr(gru, n + sfx); k = p.numel(); p.data = v[at:at + k].reshape(p.shape).clone(); at += k
    assert at == len(v)
    def one(x):
        x = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None, None] * v[0] + v[1]
        for blk in range(4):
            for j in (0, 1):
                w, b = layers[2 * blk + j]; x = Fn.elu(Fn.conv2d(x, w, b, padding=(w.shape[2] // 2, w.shape[3] // 2)))
            if blk < 3: x = Fn.max_pool2d(x, 2)
        x = Fn.elu(Fn.conv2d(x, *layers[8]))
        if gru is not None:
            z = x[..., 0].transpose(1, 2); g, _ = gru(z); x = (z + g).transpose(1, 2)[..., None]
        return Fn.conv2d(x, *layers[9]).mean(dim=(2, 3))[0].numpy().astype(np.float64)
    n = L126.shape[0]; tot = np.zeros(24); wsum = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(stretch, n - a)
            if m < SHORTEST and a > 0: break
            tot += one(L126[a:a + m]) * m; wsum += m; a += m
    return tot / wsum

def logp(s): s = s - s.max(); return s - np.log(np.exp(s).sum())

# ------------------------------------------------------------------------------------------------ reach
def main_reach():
    """the frames one output step of the shipped model sees: change input frame t, see which steps move."""
    import torch, torch.nn.functional as F, kt_cnn as C
    torch.manual_seed(0); m = C.Net().eval(); T = 600
    def steps(x):
        x = m.norm(x)
        for b in (m.b1, m.b2, m.b3): x = F.max_pool2d(b(x), 2)
        return F.elu(m.pbn(m.proj(m.b4(x))))[0, :, :, 0]
    with torch.no_grad():
        x = torch.randn(1, 1, T, 126); base = steps(x); seen = collections.defaultdict(list)
        for t in range(T):
            y = x.clone(); y[0, 0, t] += 10.0; moved = ((steps(y) - base).abs().max(0).values > 1e-6).nonzero().ravel().tolist()
            for s in moved: seen[s].append(t)
    mid = len(base[0]) // 2; fr = seen[mid]
    print(f"output steps {base.shape[1]} for {T} frames (one every {T / base.shape[1]:.1f} frames); step {mid} sees frames {min(fr)} to {max(fr)}: {max(fr) - min(fr) + 1} frames, {(max(fr) - min(fr) + 1) / 5:.1f} seconds")

# ------------------------------------------------------------------------------------------------ training
def main_train(recipe, seed, threads):
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); s = int(seed); lsm = torch.nn.functional.log_softmax
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    rng0 = np.random.default_rng(0)
    pse = [r for r in X4.load_open() if r["key"] >= 0]; pse = [pse[i] for i in rng0.permutation(len(pse))[:X4.PSEUDO_CAP]]   # kt_x4's draw
    for r in pse: r["L"] = np.load(r["path"])["L"]
    torch.manual_seed(s); model = make_net(recipe); rng = np.random.default_rng(s)
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    steps = C.EPOCHS * ((len(tr) + C.BATCH - 1) // C.BATCH)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    tag = f"x23_{recipe}_{seed}"; ck = os.path.join(CACHE, tag + ".state.pt"); best = (-1, None, 0); first = 1; spent = 0.0
    if os.path.exists(ck):                                  # pick up where a stopped run left off
        st = torch.load(ck, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"]); best = st["best"]; first = st["epoch"] + 1; spent = st["seconds"]
        print(f"[{recipe} {seed}] resumed after pass {st['epoch']}", flush=True)
    print(f"[{recipe} {seed}] human-labelled {H}, pseudo-labelled {len(pse)}, validation {len(va)}; mix {100 * tm:.1f} % minor; {steps} steps; numbers {sum(p.numel() for p in model.parameters())}", flush=True)
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            sh = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], sh); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], sh), np.roll(r["target"][12:], sh)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    @torch.no_grad()
    def validate():
        model.eval(); hit = sum(int(model(torch.from_numpy(C.crop(r["L"]).astype(np.float32))[None, None])[0].argmax()) == y for r, y in zip(va, yv))
        model.train(); return hit / len(va)
    t0 = time.time() - spent; model.train()
    for ep in range(first, C.EPOCHS + 1):
        order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = make([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * lsm(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = validate()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            print(f"[{recipe} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state(),
                        "best": best, "epoch": ep, "seconds": time.time() - t0}, ck + ".tmp"); os.replace(ck + ".tmp", ck)
    model.load_state_dict(best[1]); model.eval(); torch.save(model.state_dict(), os.path.join(CACHE, tag + ".pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "numpy": np.__version__,
               "pseudo_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in pse)).encode()).hexdigest(),
               "human_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr_real)).encode()).hexdigest()}, open(os.path.join(CACHE, tag + ".json"), "w"))

# ------------------------------------------------------------------------------------------------ reading as shipped
def _read_model(job):
    tag, recipe, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x16 as X16
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    info = json.load(open(os.path.join(CACHE, f"x23_{recipe}_{seed}.json"))); tm = info["train_minor"]
    lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
    model = make_net(recipe); model.load_state_dict(torch.load(os.path.join(CACHE, f"x23_{recipe}_{seed}.pt"))); model.eval(); flat = flat_of(model, recipe)
    va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
    lp = np.array([logp(scores_as_shipped(C.crop(r["L"].astype(np.float32)), flat, recipe)) for r in va]); lp[:, 12:] += lean
    T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
    info.update(lean=lean, temperature=T, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS:
        Ls = [C.crop(np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"].astype(np.float32)) for i in X16.outside(name)[0]]
        out[name] = np.array([X4.shipped_probs(logp(scores_as_shipped(L, flat, recipe)), lean, T) for L in Ls])
        if tag == CAND: out[name + "_taught"] = np.array([X4.shipped_probs(logp(scores_as_shipped(L, flat, recipe, TAUGHT)), lean, T) for L in Ls])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    import kt_x16 as X16
    jobs = [(t, r, s) for t, r, s in RUNS if os.path.exists(os.path.join(CACHE, f"x23_{r}_{s}.pt"))]; got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(os.path.join(CACHE, "x23_models.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(CACHE, "x23_probs.npz"), **{f"{t}_{k}": v for t in got for k, v in got[t][0].items()})
    for name, _ in SETS:
        ids, labels, y, apple = X16.outside(name); others = [t for t, _, _ in RUNS if t != CAND and t in got]
        head = ["id", "label", "apple"] + [f"{CAND} {kt.key_name(k)}" for k in range(24)] + [f"{CAND} read in 30-second stretches: top key", f"{CAND} read in 30-second stretches: probability"]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x23_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                P = got[CAND][0][name][i]; Q = got[CAND][0][name + "_taught"][i]
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for x in P] + [kt.key_name(int(Q.argmax())), f"{Q.max():.6f}"]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x23_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ cost
def main_cost():
    import torch, kt_cnn as C
    torch.set_num_threads(1); out = {}
    for recipe in ("shipped", "order"):
        torch.manual_seed(0); m = make_net(recipe).eval(); f = flat_of(m, recipe); out[recipe] = (sum(p.numel() for p in m.parameters()), len(f), len(f) * 2)
    macs = 0; t = STRETCH; fq = C.NB_MODEL
    for (o, i, kh, kw), pool in zip(__import__("kt_x4").SHAPES, (0, 1, 0, 1, 0, 1, 0, 0, 0, 0)):
        if (o, i, kh, kw) == (48, 96, 1, 15): macs += o * i * kh * kw * t; fq = 1
        elif kh == 1 and kw == 1: macs += o * i * t
        else: macs += o * i * kh * kw * t * fq
        if pool: t //= 2; fq //= 2
    steps = STRETCH // 8; gm = 2 * 3 * (MEM * 48 + MEM * MEM) * steps
    flats = {r: flat_of((torch.manual_seed(0), make_net(r).eval())[1], r) for r in ("shipped", "order")}
    L = np.random.default_rng(0).standard_normal((STRETCH, 126)).astype(np.float32); times = {}
    for r, f in flats.items():
        scores_as_shipped(L, f, r); t0 = time.time()
        for _ in range(10): scores_as_shipped(L, f, r)
        times[r] = (time.time() - t0) / 10
    print(f"numbers in the file: shipped {out['shipped'][1]:,} ({out['shipped'][2]:,} bytes); in order {out['order'][1]:,} ({out['order'][2]:,} bytes); added {out['order'][1] - out['shipped'][1]:,}")
    print(f"multiply-adds for one two-minute stretch: convolutions and the two 1-step layers {macs / 1e6:.1f} million; the recurrent layer {gm / 1e6:.2f} million ({100 * gm / macs:.2f} percent more)")
    print(f"CPU time, one thread, PyTorch, one two-minute stretch read from the 16-bit numbers: shipped {1000 * times['shipped']:.1f} ms, in order {1000 * times['order']:.1f} ms")

# ------------------------------------------------------------------------------------------------ the tables
def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x is None or x != x else f"{x:.1f}"

def load_sheets():
    """per set: ids, y, apple, has (an Apple key), S's top key and answer (the committed sheets), every run's top key
    and confidence, O1's 24 probabilities, O1 read in 30-second stretches."""
    import kt_x16 as X16, kt_x5
    sS = {}
    for r in csv.DictReader(open(os.path.join(kt.HERE, "x5_same_songs.tsv")), delimiter="\t"): sS[("mtg", r["id"])] = (r["top_key"], r["answer"])
    for f, nm in (("x9_gs_key.tsv", "gs"), ("x9_gtzan.tsv", "gtzan")):
        for r in csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t"): sS[(nm, r["id"])] = (r["top_key"], r["answer"])
    Ds = {}
    for name, _ in SETS:
        rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x23_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = X16.outside(name)
        if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x23_clips_{name}.tsv: the clips or labels are not the fixed ones")
        D = {"ids": ids, "y": y, "apple": apple, "has": apple >= 0, "top": {}, "conf": {}}
        P = np.array([[float(r[f"{CAND} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"] = P; D["top"][CAND] = P.argmax(1); D["conf"][CAND] = P.max(1)
        D["top"]["taught"] = np.array([kt.key_of(r[f"{CAND} read in 30-second stretches: top key"]) for r in rows]); D["conf"]["taught"] = np.array([float(r[f"{CAND} read in 30-second stretches: probability"]) for r in rows])
        for t, _, _ in RUNS:
            if t != CAND and f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
        st = [sS.get((name, i), ("", "")) for i in ids]
        D["top"]["S"] = np.array([kt.key_of(a) if kt.key_of(a) is not None else -1 for a, _ in st]); D["answer_S"] = np.array([b for _, b in st])
        D["conf"]["S"] = np.where(D["answer_S"] == "key", 1.0, 0.0)          # S shows a key where its answer is a key
        Ds[name] = D
    return Ds

def main_tables():
    import kt_x5 as X5, kt_x19 as X19
    Ds = load_sheets(); models = json.load(open(os.path.join(CACHE, "x23_models.json"))) if os.path.exists(os.path.join(CACHE, "x23_models.json")) else {}
    tags = [t for t, _, _ in RUNS if all(t in D["top"] for D in Ds.values())]; R = [t for t in tags if t[0] == "R"]; O = [t for t in tags if t[0] == "O"]
    for D in Ds.values():
        if (D["has"] & (D["top"]["S"] < 0)).any(): sys.exit("a clip with an Apple key has no key from S in the committed sheets")
    out = []
    def sel_of(D, unsure=False): return D["has"] & ((D["answer_S"] == "none") if unsure else True)
    def gather(t, only=None, unsure=False, shown=False, mode=None):
        k, a, y = [], [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; s = sel_of(D, unsure)
            if shown: s = s & (D["conf"][t] >= 0.5)
            if mode == "major": s = s & (D["y"] < 12)
            if mode == "minor": s = s & (D["y"] >= 12)
            k += list(D["top"][t][s]); a += list(D["apple"][s]); y += list(D["y"][s])
        return np.array(k), np.array(a), np.array(y)
    home_ok = lambda k, y: k % 12 == y % 12
    names = {"S": "S (published file)", CAND: f"{CAND} (candidate)"}

    # ---------- 1. the part this is aimed at
    out += ["### 1. The part this is aimed at: the home note, every clip given its likeliest key", "",
            "Over the clips with an Apple key (2,709: key trial X19's). Not sure: S's answer is neither a key nor a home note (the committed sheets).", "",
            "| Reader | All: home note right | MTG | GiantSteps Key | GTZAN | S not sure: clips | home note right | GiantSteps Key, S not sure: clips | home note right | All: scale right | S not sure: scale right |", "|---|" + "---:|" * 10]
    def aimed(t):
        cells = []
        get = (lambda **kw: (lambda k, a, y: (a, y))(*gather(CAND, **kw))) if t == "Apple" else (lambda **kw: (lambda k, a, y: (k, y))(*gather(t, **kw)))
        k, y = get(); cells.append(f1(pct(home_ok(k, y).sum(), len(y))))
        for name, _ in SETS: k, y = get(only=name); cells.append(f1(pct(home_ok(k, y).sum(), len(y))))
        k, y = get(unsure=True); cells += [f"{len(y):,}", f1(pct(home_ok(k, y).sum(), len(y)))]
        k, y = get(unsure=True, only="gs"); cells += [f"{len(y):,}", f1(pct(home_ok(k, y).sum(), len(y)))]
        k, y = get(); cells.append(f1(pct((X19.scale(k) == X19.scale(y)).sum(), len(y))))
        k, y = get(unsure=True); cells.append(f1(pct((X19.scale(k) == X19.scale(y)).sum(), len(y))))
        return cells
    for t in ["Apple", "S"] + tags: out.append(f"| {names.get(t, t)} | " + " | ".join(aimed(t)) + " |")
    out += ["", "Every answer by kind, percent of the clips (all 2,709, and the clips S is not sure of):", "",
            "| Reader | Clips | " + " | ".join(k.capitalize() for k in X19.KINDS) + " |", "|---|---|" + "---:|" * len(X19.KINDS)]
    for unsure in (False, True):
        for t in ["Apple", "S"] + tags:
            k, a, y = gather(CAND if t == "Apple" else t, unsure=unsure); k = a if t == "Apple" else k; kd = X19.kind(k, y)
            out.append(f"| {names.get(t, t)} | {'S not sure' if unsure else 'all'}, {len(y):,} | " + " | ".join(f1(pct((kd == i).sum(), len(y))) for i in range(5)) + " |")
    out += ["", f"{CAND}'s home note right, paired, against Apple's and against S's on the same clips:", "", "| Comparison | Clips | The first right, percent | The second right, percent | First minus second, points | 95 percent interval | Only the first right | Only the second right | Sign test, p |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for lab, kw in (("all", {}), ("S not sure", {"unsure": True}), ("GiantSteps Key", {"only": "gs"}), ("GiantSteps Key, S not sure", {"only": "gs", "unsure": True})):
        k, a, y = gather(CAND, **kw); ks, _, _ = gather("S", **kw)
        out.append(X5.row(f"{CAND} against Apple, {lab}", X5.compare(home_ok(k, y), home_ok(a, y))))
        out.append(X5.row(f"{CAND} against S, {lab}", X5.compare(home_ok(k, y), home_ok(ks, y))))
    out.append("")

    # ---------- 2. main
    out += ["### 2. Main measure: against Apple, on the clips where the reader shows a key", "", X5.HEAD.format(what="Reader, set")]
    def vs_apple(t, **kw): k, a, y = gather(t, shown=True, **kw); return X5.compare(k == y, a == y)
    for name, title in SETS: out.append(X5.row(f"{names[CAND]}, {title}", vs_apple(CAND, only=name)))
    out.append(X5.row(f"**{names[CAND]}, pooled**", vs_apple(CAND)))
    out.append(X5.row(f"{names[CAND]}, pooled, major-labelled", vs_apple(CAND, mode="major")))
    out.append(X5.row(f"{names[CAND]}, pooled, minor-labelled", vs_apple(CAND, mode="minor")))
    out.append(X5.row(f"{names['S']}, pooled (its answers in the committed sheets)", vs_apple("S")))
    out.append(X5.row(f"{CAND} read in 30-second stretches, pooled (reported only)", vs_apple("taught")))
    out += ["", "Every run, pooled (R: the shipped recipe trained here; O: in order; 1 to 3 the seeds):", "", X5.HEAD.format(what="Run")]
    Pm = {t: vs_apple(t) for t in tags}
    for t in tags: out.append(X5.row(t, Pm[t]))
    out.append("")

    # ---------- 3. each set and pooled
    def measures(k, y, conf):
        shown = conf >= 0.5; ok = k == y; ma = y < 12; hm = home_ok(k, y); m = {}
        m["shown"] = pct(shown.sum(), len(y)); m["right"] = pct(ok[shown].sum(), shown.sum()); m["exact"] = pct(ok.sum(), len(y)); m["home"] = pct(hm.sum(), len(y))
        m["mode_maj"] = pct((ok & ma).sum(), (hm & ma).sum()); m["mode_min"] = pct((ok & ~ma).sum(), (hm & ~ma).sum()); m["mode_mean"] = (m["mode_maj"] + m["mode_min"]) / 2
        return m
    PER = (("shown", "A key shown, percent of clips"), ("right", "Shown keys right"), ("exact", "Every clip given a key: key right"), ("home", "Every clip: home note right"),
           ("mode_maj", "Mode right when the home note is right: major-labelled"), ("mode_min", "The same, minor-labelled"), ("mode_mean", "The same, mean of the two"))
    for only, title in list(SETS) + [(None, "Pooled over the three sets")]:
        def m_of(t):
            k, a, y = [], [], []; c = []
            for name, _ in SETS:
                if only and name != only: continue
                D = Ds[name]; s = D["has"]; k += list((D["apple"] if t == "Apple" else D["top"][t])[s]); y += list(D["y"][s]); c += list(np.ones(s.sum()) if t == "Apple" else D["conf"][t][s])
            return measures(np.array(k), np.array(y), np.array(c))
        ms = {t: m_of(t) for t in ["Apple", "S"] + tags}
        out += [f"### 3. {title}", "", "Over the clips with an Apple key. Apple gives every clip a key. S's 'shown' is its answer 'key' in the committed sheets. Spread: highest minus lowest of three trainings.", "",
                "| Measure | Apple | S | " + " | ".join(R) + " | R spread | " + " | ".join(O) + " | O spread | O mean minus R mean |", "|---|" + "---:|" * (5 + len(R) + len(O))]
        for key, nm in PER:
            r = [ms[t][key] for t in R]; o = [ms[t][key] for t in O]
            out.append(f"| {nm} | {f1(ms['Apple'][key])} | {f1(ms['S'][key])} | " + " | ".join(f1(x) for x in r) + f" | {f1(max(r) - min(r)) if r else ''} | " + " | ".join(f1(x) for x in o) +
                       f" | {f1(max(o) - min(o)) if o else ''} | {f'{np.mean(o) - np.mean(r):+.1f}' if r and o else ''} |")
        out.append("")

    # ---------- the trained files
    if models:
        out += ["### The trained files (none committed)", "", "Each is remade by `python kt_x23.py train <recipe> <seed> --threads 1` and read by `python kt_x23.py read`.", "",
                "| Run | Command | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Numbers | Bytes | Training, hours | SHA-256 of the 16-bit numbers |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for t, r, sd in RUNS:
            if t in models:
                v = models[t]; out.append(f"| {t} | `train {r} {sd}` | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} | {100 * v['validation_exact_as_shipped']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['numbers']:,} | {v['bytes']:,} | {v['seconds'] / 3600:.1f} | `{v['sha256']}` |")
        out.append("")

    # ---------- the verdict
    def homes(t, **kw): k, a, y = gather(t, **kw); return pct(home_ok(k, y).sum(), len(y))
    c = Pm[CAND]; ahead = c["diff"] > 0 and c["lo"] > 0
    out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|",
            f"| Ahead of Apple: {CAND}'s pooled difference above zero, interval excluding zero | {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {'yes' if ahead else 'no'} |"]
    verdicts = []
    if len(R) == 3 and len(O) == 3:
        for what, f in (("home note right, all 2,709 clips", lambda t: homes(t)), ("pooled difference with Apple on shown keys", lambda t: Pm[t]["diff"]), ("home note right, the clips S is not sure of", lambda t: homes(t, unsure=True))):
            vo, vr = [f(t) for t in O], [f(t) for t in R]; g = min(vo) > max(vr); l = max(vo) < min(vr); v = "a gain" if g else "a loss" if l else "flat"; verdicts.append((what, v))
            out.append(f"| The design on the {what}: lowest O above highest R (gain), highest O below lowest R (loss) | O {min(vo):.2f} to {max(vo):.2f}; R {min(vr):.2f} to {max(vr):.2f} | {v} |")
    out += ["", f"**Ahead of Apple: {'yes' if ahead else 'no'}. " + " ".join(f"On the {w}: {v}." for w, v in verdicts) + "**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X23: the song's moments read in order\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "feats": import kt_x16; kt_x16.main_feats(n)
    elif a[1] == "reach": main_reach()
    elif a[1] == "train": main_train(a[2], a[3], int(a[a.index("--threads") + 1]) if "--threads" in a else 1)
    elif a[1] == "read": main_read(n)
    elif a[1] == "cost": main_cost()
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
