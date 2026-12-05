#!/usr/bin/env python3
"""Key trial X13: two models in place of one. Does splitting the key reader's job make the mode (major or minor)
better heard, and does it put Deckie's shown keys ahead of Apple's on the same songs?

  python kt_x13.py twins [--jobs 4]          the made twins of key trial X8 (kt_x8_made.py at its pinned commit)
  python kt_x13.py train R <seed>            the shipped recipe (kt_x10.py's "shipped", unchanged); seeds 0, 1, 2
  python kt_x13.py train BM <seed>           design B's major model; train Bm <seed>: its minor model
  python kt_x13.py train J1 <seed>           design A's mode judge, fed as the shipped recipe is; J2: fed for the mode
  python kt_x13.py choose                    which judge is design A's, on the validation recordings -> x13_choice.json
  python kt_x13.py read [--jobs 4]           every reader as shipped on the four test sets -> x13_clips_<set>.tsv
  python kt_x13.py tables                    every table, from the sheets -> x13_two_models_results.md
  python kt_x13.py cost                      numbers, bytes and reading time of each design
  python kt_x13.py sources                   what each model was taught on, counted by source and licence
  (each train takes [--threads 1]; before them: kt_x10.py fetch, kt_ship.py feats, kt_x4.py feats, kt_x10.py feats,
   kt_x10.py teacher, as key trial X10 ran them; see README.md)

EVALUATION ONLY. No audio, data set or trained number is written into the repository and no model file is
published. The sheets hold clip ids, labels and the readers' probabilities.

=====================================================================================================================
FIXED ON DEC 5, 2026, BEFORE ANY TEST SCORE OF THIS TRIAL WAS LOOKED AT (committed before the first training ran).
Nothing below is fitted, tuned or chosen on a test clip. Every choice is from a stated principle or from the
training side's validation recordings (the shipped recipe's validation artists, group % 5 == 0).
=====================================================================================================================
WHAT IS KNOWN. Against Apple on the same songs the shipped model (S, deckie-key-2b4fe8fa.f16) is level pooled (-1.5
  points), ahead on major-labelled clips and behind on minor-labelled ones. Both find the home note about equally
  often; the difference is the mode. On Dec 4, 2026 the owner proposed two models in place of one. Two designs:

DESIGN A, HOME NOTE THEN MODE.
  The home note: the shipped model's own home-note probabilities (for each of the twelve notes, its major key's
    probability plus its minor key's, after the pinned lean and temperature). Why not a new 12-answer model: the home
    note is not where Deckie is behind, a new model of the same shape taught on the same recordings would learn it
    again at a second model's cost, and with the shipped model kept, design A is the published file plus one more
    file, and any change in the answers is the judge's doing alone.
  The mode judge: a second, separate model with two answers (major, minor). It is shown the recording with the
    spectrogram's window moved so the named home note is always the note A, the lowest band of the window and every
    24th band above it: shift s = ((9 - home) + 4) mod 12 - 4, one of the twelve shifts -4 to +7 the cached
    spectrogram (148 bands) allows, so no band wraps round. (The brief calls it a roll of bands; a moved window is the
    same shift without the wrap.) In training the home note is the label's; in reading it is the likeliest home
    note of the shipped model.
  Its size: kt_cnn.Net unchanged but for the last layer (2 answers in place of 24). Why: the first cycle should
    test the split, not a smaller model at the same time; the layers are those LearnedKey.swift already computes.
    The cost (a second model's size and time) is reported; a smaller judge is a refinement for later.
  Equal numbers: every batch of 32 holds as much major as minor (below), so the judge has no lean of its own. The
    lean is applied afterwards as the shipped one: THE LEAN (x4_lean.json, 55.2 percent minor) against the judge's
    training mix, log(share / (1 - share)) - log(m / (1 - m)) added to its minor answer, m the mean minor share of
    its batches (0.5 but for the soft targets). Then one temperature, fitted as kt_x4 fits the shipped model's: on
    the validation recordings, each shown at its true home note and read as shipped, weighed to THE LEAN.
  What it is taught on: two judges are trained with seed 0 and ONE is chosen on the validation recordings.
    J1, fed as the shipped recipe is: the shipped recipe's own training list (the human-labelled training
      recordings and the same 2,000 open clips labelled by the untrained reader), each at its labelled home note;
      16 major-labelled and 16 minor-labelled a batch. This judge differs from the shipped model in the split
      alone, not in what it heard.
    J2, fed for the mode: the human-labelled training recordings (exact labels); the made twins of key trial X8
      (kt_x8_made.py at commit aab1576: 1,200 pairs, each pair one piece rendered in a major and in a minor scale
      on the same home note, nothing else different; the generator ran here when this trial began, 3 seconds a
      pair); and the open recordings labelled by the shipped model as in key trial X10 (kt_x10.teacher_labels: read
      at twelve pitch shifts, kept where it shows a key, validation uploaders and artists left out), each at the
      teacher's likeliest home note with the teacher's share of minor on that note as a soft target. The 2,000
      clips labelled by the untrained reader are left out: letter X4 found those labels weakest on the mode, and
      the mode is this model's whole job. A batch of 32: h human-labelled (h = round(32 H / (H + 2000)), the share
      they have in the shipped recipe, half major half minor), 3 twin pairs (6 pieces, 20 percent of the batch, the
      share key trial X8 chose on the validation artists), and the rest teacher-labelled, half from the recordings
      the teacher calls minor and half from those it calls major.
    Both: the shipped recipe's number of steps (120 passes of ceil((H + 2000) / 32) steps), snippets of 30
      seconds, optimiser, learning rate, schedule and loss; no pitch shifts (the home note is fixed in place);
      validation every 4 passes on the validation recordings at their true home notes; kept: the pass from 40 on
      with the best balanced mode accuracy there (the mean of major right and minor right).
    The choice (`choose`): both judges folded and read as shipped on the validation recordings at their true home
      notes; the one with the higher balanced mode accuracy is design A's judge; a tie goes to J1. It is then
      trained at seeds 1 and 2. The other is reported at seed 0 only.
  The 24 probabilities: the shipped model's, with the likeliest home note's probability divided between its major
    and minor key by the judge's calibrated answer. The other eleven notes keep the shipped model's own division
    (only the likeliest home note can hold a key of 0.5 or more, so the three answers need the judge once a song).

DESIGN B, THE OWNER'S PROPOSAL AS WRITTEN.
  Two models of the present shape (kt_cnn.Net, the last layer 12 answers in place of 24). BM is taught only on the
    major-labelled recordings of the shipped recipe's training list (human-labelled and the untrained reader's),
    Bm only on the minor-labelled ones. Everything else is the shipped recipe: pitch shifts -4 to +7, snippets,
    optimiser, 120 passes over its own list, validation every 4 passes on the validation recordings of its own mode
    (home note right), the best pass from 40 on kept.
  The answer, two ways, both read as shipped:
    B literal: each model's temperature fitted on the validation recordings of its own mode alone; each model's
      confidence is its likeliest home note's probability; the 24 probabilities are each model's twelve weighed by
      its confidence over the two confidences' sum, so the likeliest key is the more confident model's. No lean.
    B joint (the fair run): a model that never heard the other mode cannot say "this is not mine", so its
      confidence calibrated on its own mode alone does not compare with the other's. What can be compared is how
      strongly each model's twelve scores respond at all (the logarithm of the sum of their exponentials, the usual
      measure of whether a model has met such an input before: Liu et al., NeurIPS 2020). The two models' twelve
      scores are laid side by side as 24, the major twelve divided by one temperature, the minor twelve by another
      and raised by one number, and those three numbers are fitted on the validation recordings of BOTH modes,
      weighed to THE LEAN (so the lean is the shipped one). They are the only numbers in design B fitted on
      recordings of both modes; no test clip is used.
  Design B's candidate is B joint, by the reasoning above; B literal is reported beside it.

SEEDS AND CANDIDATES, named here. Seed 0: torch.manual_seed(400), numpy default_rng(0); seeds 1, 2: both 1, both 2
  (key trial X10's seeds). The shipped recipe R0, R1, R2 is kt_x10.py's "shipped" recipe unchanged.
  Candidate A: the published file with the chosen judge, seed 0 (A0). A1, A2: the published file with that judge at
    seeds 1 and 2 (the published file is what would stay, so design A's spread is the judge's).
  Candidate B: BM and Bm of seed 0, joint (B0). B1, B2: seeds 1 and 2. BL0 to BL2: B literal.
  Nothing is chosen among seeds.

THE CHECK BEFORE THE COMPARISON (key trial X7's revised rule). The published file read here must give key trial
  X10's sheet of it (every probability within 0.001), and R0 read as shipped must land within 1.0 point of the
  published file on MTG, every song given a key. If not, the report says so and the designs are compared with R0 to
  R2 only.

THE TEST SETS, as key trials X9 and X10 fixed them: MTG (1,270 clips with a plain label and an Apple key),
  GiantSteps Key (604), GTZAN (837); pooled means these three. GiantSteps+ (468, the same recordings as GiantSteps
  Key with revised labels) is shown and not pooled.

THE MEASURES.
  1. The one the designs are about: every clip given its likeliest key; of the clips whose home note is right, the
     share whose mode is right, on major-labelled clips, on minor-labelled clips, and the mean of the two
     (balanced); on each set and pooled.
  2. The main one: pooled, on the clips with an Apple key where the reader shows a key at 0.5, its share right minus
     Apple's on those clips, kt_x5.compare's paired interval (10,000 draws, seed 20261204) and exact sign test;
     the same by the label's mode; each set alone.
  3. Every clip given a key (exact; major-labelled; minor-labelled); the share shown a key; shown keys right; wrong
     keys shown per 100 songs; home note only and not sure for the candidates.
  4. Each of the above for every training (R0 to R2, A0 to A2, B0 to B2, BL0 to BL2), with the mean and the range.

WHAT COUNTS, fixed here.
  Hears the mode better: on the pooled balanced figure of measure 1, the design's mean over its three trainings
    minus the shipped recipe's mean over R0 to R2 is greater than the larger of the two ranges.
  Ahead of Apple: the candidate's pooled difference is above zero and its interval excludes zero.
  Beyond one training's luck against Apple: each of the design's three trainings has a higher pooled difference
    than each of R0, R1, R2.
  A missing key is better than a wrong one: the candidate's wrong keys shown per 100 songs, pooled, are set beside
    the published file's; more of them is reported as a cost whatever else is gained.
=====================================================================================================================
ADDED ON DEC 5, 2026, AFTER EVERY READER ABOVE HAD BEEN SCORED (not part of the plan, and nothing is chosen from it).
  Asked for by the session keeping the key trials in step, after key trial X19 (on main) found that over every clip
  Apple's lead is the home note. For each reader, on the clips with an Apple key (X19's clips): the home note of its
  likeliest key right, on every clip, and on the clips where the published file's answer is "not sure" (neither a
  key nor a home note reaches 0.5). One table, marked as added; no design, candidate, rule or other table changed.
  Also after scoring: `cost` times each reading as the best of fifteen in place of the middle of seven (the first
  timing, taken while other work ran, put design B at 1.4 and 2.2 times the shipped reader on two runs; it is two
  models of the shipped size).
====================================================================================================================="""
import os, sys, json, csv, time, hashlib, collections, subprocess, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
SEEDS = {"0": (400, 0), "1": (1, 1), "2": (2, 2)}            # name -> torch seed, numpy seed
X10_SEED = {"0": "400", "1": "1", "2": "2"}                  # kt_x10.py's names for the same seeds
REF = 9                                                      # the note the judge's home note is moved to (A)
TWIN_PAIRS, TWINS_A_BATCH = 1200, 3
X8_COMMIT = "aab15764ee2048d4c446a2eb7abf7be883440e76"       # branch key/x8-made-music when this trial began
X8_SHA256 = "5a7974223e95bb55d24d0ab88479359aa128bb381423ee6379cfdfe3788c4455"   # of kt_x8_made.py there
CHOICE = os.path.join(kt.HERE, "x13_choice.json")
RESULTS = os.path.join(kt.HERE, "x13_two_models_results.md")
BEGIN, END = "<!-- tables: written by kt_x13.py tables; begin -->", "<!-- tables: end -->"
SETS = (("mtg", "MTG, 1,270"), ("gs", "GiantSteps Key, 604"), ("gtzan", "GTZAN, 837"), ("gsplus", "GiantSteps+, 468 (not pooled)"))
POOLED = ("mtg", "gs", "gtzan")

def align(home): return (REF - int(home) + 4) % 12 - 4

def share_minor(): return json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]

def lean_of(m):
    s = share_minor(); return float(np.log(s / (1 - s)) - np.log(m / (1 - m)))

# ------------------------------------------------------------------------------------------------ the made twins
def made():
    """kt_x8_made.py as it stands at X8_COMMIT (git show; its SHA-256 checked), kept outside the repository."""
    d = os.path.join(CACHE, "x13_made"); p = os.path.join(d, "kt_x8_made.py"); os.makedirs(d, exist_ok=True)
    if not os.path.exists(p):
        src = subprocess.check_output(["git", "-C", kt.HERE, "show", f"{X8_COMMIT}:mixer/keytrial/kt_x8_made.py"])
        open(p, "wb").write(src)
    if hashlib.sha256(open(p, "rb").read()).hexdigest() != X8_SHA256: sys.exit("kt_x8_made.py is not the pinned one")
    sys.path.insert(0, d); import kt_x8_made as M; return M

def main_twins(n):
    M = made(); M.main_make(TWIN_PAIRS, 0, n); print(f"made pieces in place: {len(M.load(n_pairs=TWIN_PAIRS))} ({TWIN_PAIRS} pairs asked)")

# ------------------------------------------------------------------------------------------------ the training lists
def lists():
    """the shipped recipe's lists, as kt_x10.main_train builds them: human-labelled training recordings, the
    validation recordings, and the 2,000 open clips labelled by the untrained reader (default_rng(0), as shipped)."""
    import kt_ship as KS, kt_x4 as X4
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr = [r for r in real if r["group"] % 5 != 0]
    rng = np.random.default_rng(0); opened = X4.load_open(with_L=True)
    pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]
    return tr, va, pse

def validation():
    import kt_ship as KS
    return [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]

def key_of_row(r): return int(np.asarray(r["target"]).argmax())

def net(n_out, torch_seed):
    import torch, kt_cnn as C
    torch.manual_seed(torch_seed); m = C.Net(); m.out = torch.nn.Conv2d(48, n_out, 1); return m

def snippet(L, rng, X, i):
    import kt_cnn as C
    n = L.shape[0]
    if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
    else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))

def fit(tag, model, batches, make, steps, per_pass, validate):
    """the shipped recipe's loop (kt_x10.main_train's): Adam, one-cycle schedule, soft-target cross-entropy,
    validation every VAL_EVERY passes, the best pass from a third of the way on kept."""
    import torch, torch.nn.functional as Fn, kt_cnn as C
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time(); model.train()
    for k, rows in enumerate(batches, 1):
        X, Y = make(rows); loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        ep = k / per_pass
        if k % per_pass == 0 and (int(ep) % C.VAL_EVERY == 0 or k == steps):
            model.eval(); acc = validate(model); model.train()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, int(ep))
            print(f"[{tag}] pass {int(ep)} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
        if k >= steps: break
    model.load_state_dict(best[1]); model.eval(); return best[0], best[2], time.time() - t0

def raw(model, L126):
    import torch
    with torch.no_grad(): return model(torch.from_numpy(np.ascontiguousarray(L126, dtype=np.float32))[None, None])[0].numpy()

# ------------------------------------------------------------------------------------------------ design B
def train_b(which, seed, threads):
    import torch, kt_cnn as C
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]; half = 0 if which == "BM" else 1
    tr_real, va, pse = lists(); mine = lambda r: (key_of_row(r) >= 12) == bool(half)
    tr = [r for r in tr_real + pse if mine(r)]; va = [r for r in va if mine(r)]; yv = np.array([key_of_row(r) % 12 for r in va])
    model = net(12, ts); rng = np.random.default_rng(ns); per_pass = (len(tr) + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    print(f"[{which} {seed}] {'minor' if half else 'major'}-labelled: human {sum(mine(r) for r in tr_real)}, untrained reader's {sum(mine(r) for r in pse)}; validation {len(va)}; {steps} steps", flush=True)
    def batches():
        for _ in range(C.EPOCHS):
            order = rng.permutation(len(tr))
            for b in range(0, len(tr), C.BATCH): yield [tr[i] for i in order[b:b + C.BATCH]]
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 12), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); snippet(C.crop(r["L"], s), rng, X, i); Y[i] = np.roll(np.asarray(r["target"])[12 * half:12 * half + 12], s)
        return torch.from_numpy(X), torch.from_numpy(Y)
    validate = lambda m: float(np.mean([raw(m, C.crop(r["L"])).argmax() == y for r, y in zip(va, yv)]))
    acc, at, secs = fit(f"{which} {seed}", model, batches(), make, steps, per_pass, validate)
    torch.save(model.state_dict(), os.path.join(CACHE, f"x13_{which}_{seed}.pt"))
    json.dump({"human": int(sum(mine(r) for r in tr_real)), "untrained_readers": int(sum(mine(r) for r in pse)), "validation_recordings": len(va), "stopped_at_pass": at,
               "validation": acc, "seconds": secs, "steps": steps}, open(os.path.join(CACHE, f"x13_{which}_{seed}.json"), "w"))

# ------------------------------------------------------------------------------------------------ design A's judge
def judge_row(r, home, q, kind): return {"L": r["L"], "home": int(home), "q": float(q), "kind": kind}

def hard_rows(rows, kind): return [judge_row(r, key_of_row(r) % 12, 1.0 if key_of_row(r) >= 12 else 0.0, kind) for r in rows]

def teacher_rows():
    import kt_x10 as X10
    rows, why = X10.teacher_labels(); out = []
    for r in rows:
        p = r["target"].astype(np.float64); ph = p[:12] + p[12:]; h = int(ph.argmax())
        out.append(judge_row({"L": np.load(r["path"])["L"]}, h, p[12 + h] / ph[h], "teacher " + r["kind"]))
    return out, dict(why)

def twin_pairs():
    M = made(); rows = M.load(n_pairs=TWIN_PAIRS)
    if len(rows) != 2 * TWIN_PAIRS: sys.exit(f"made pieces: {len(rows)} in place, {2 * TWIN_PAIRS} needed (run: kt_x13.py twins)")
    rows = hard_rows(rows, "made"); return [(rows[i], rows[i + 1]) for i in range(0, len(rows), 2)]

def cycle(pool, rng):
    while True:
        for i in rng.permutation(len(pool)): yield pool[i]

def train_judge(which, seed, threads):
    import torch, kt_cnn as C, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]
    tr_real, va, pse = lists(); H = len(tr_real); model = net(2, ts); rng = np.random.default_rng(ns)
    per_pass = (H + X4.PSEUDO_CAP + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    human = hard_rows(tr_real, "human"); hmaj = [r for r in human if r["q"] < 0.5]; hmin = [r for r in human if r["q"] >= 0.5]
    if which == "J1":
        rows = human + hard_rows(pse, "untrained reader's"); ma = [r for r in rows if r["q"] < 0.5]; mi = [r for r in rows if r["q"] >= 0.5]
        parts = [(cycle(ma, rng), C.BATCH // 2, 1), (cycle(mi, rng), C.BATCH // 2, 1)]; m = 0.5
        info = {"human": H, "untrained_readers": len(pse), "major_labelled": len(ma), "minor_labelled": len(mi)}
    else:
        del pse
        teach, why = teacher_rows(); tma = [r for r in teach if r["q"] < 0.5]; tmi = [r for r in teach if r["q"] >= 0.5]; pairs = twin_pairs()
        h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); h -= h % 2; t = C.BATCH - h - 2 * TWINS_A_BATCH; t -= t % 2
        parts = [(cycle(hmaj, rng), h // 2, 1), (cycle(hmin, rng), h // 2, 1), (cycle(pairs, rng), TWINS_A_BATCH, 2), (cycle(tma, rng), t // 2, 1), (cycle(tmi, rng), t // 2, 1)]
        n = h + 2 * TWINS_A_BATCH + t
        m = (h / 2 + TWINS_A_BATCH + t / 2 * float(np.mean([r["q"] for r in tma])) + t / 2 * float(np.mean([r["q"] for r in tmi]))) / n
        info = {"human": H, "human_a_batch": h, "twin_pairs": len(pairs), "twin_pieces_a_batch": 2 * TWINS_A_BATCH, "teacher_labelled": len(teach), "teacher_a_batch": t,
                "teacher_calls_major": len(tma), "teacher_calls_minor": len(tmi), "teacher_left_out": {k: v for k, v in why.items() if k != "used"},
                "teacher_by_kind": dict(collections.Counter(r["kind"] for r in teach)), "batch": n}
    print(f"[{which} {seed}] {info}; training mix {100 * m:.1f} % minor; {steps} steps", flush=True)
    def batches():
        while True:
            rows = []
            for gen, count, width in parts:
                for _ in range(count):
                    x = next(gen); rows += list(x) if width == 2 else [x]
            yield rows
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 2), np.float32)
        for i, r in enumerate(rows): snippet(C.crop(r["L"], align(r["home"])), rng, X, i); Y[i] = (1 - r["q"], r["q"])
        return torch.from_numpy(X), torch.from_numpy(Y)
    yv = np.array([key_of_row(r) for r in va])
    def validate(mo):
        pred = np.array([raw(mo, C.crop(r["L"], align(y % 12))).argmax() for r, y in zip(va, yv)]); mi_ = yv >= 12
        return float(((pred[~mi_] == 0).mean() + (pred[mi_] == 1).mean()) / 2)
    acc, at, secs = fit(f"{which} {seed}", model, batches(), make, steps, per_pass, validate)
    torch.save(model.state_dict(), os.path.join(CACHE, f"x13_{which}_{seed}.pt"))
    json.dump({**info, "train_minor": m, "stopped_at_pass": at, "validation": acc, "seconds": secs, "steps": steps}, open(os.path.join(CACHE, f"x13_{which}_{seed}.json"), "w"))

# ------------------------------------------------------------------------------------------------ reading as shipped
def scores(L126, flat, n_out):
    """kt_x4.shipped_scores for a model whose last layer has n_out answers: the folded 16-bit numbers, the clip read
    whole in stretches of 600 frames, the scores averaged by length."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    if n_out == 24: return X4.shipped_scores(L126, flat)
    v = torch.from_numpy(flat.astype(np.float32)); at = 2; layers = []
    for o, i, kh, kw in X4.SHAPES[:-1] + [(n_out, 48, 1, 1)]:
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; layers.append((w, b))
    assert at == len(v)
    def stretch(x):
        x = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None, None] * v[0] + v[1]
        for blk in range(4):
            for j in (0, 1):
                w, b = layers[2 * blk + j]; x = Fn.elu(Fn.conv2d(x, w, b, padding=(w.shape[2] // 2, w.shape[3] // 2)))
            if blk < 3: x = Fn.max_pool2d(x, 2)
        x = Fn.elu(Fn.conv2d(x, *layers[8])); return Fn.conv2d(x, *layers[9]).mean(dim=(2, 3))[0].numpy().astype(np.float64)
    n = L126.shape[0]; tot = np.zeros(n_out); wsum = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(X4.STRETCH, n - a)
            if m < X4.SHORTEST and a > 0: break
            tot += stretch(L126[a:a + m]) * m; wsum += m; a += m
    return tot / wsum

def flat_of(which, seed, n_out):
    import torch, kt_cnn as C, kt_x4 as X4
    m = C.Net(); m.out = torch.nn.Conv2d(48, n_out, 1); m.load_state_dict(torch.load(os.path.join(CACHE, f"x13_{which}_{seed}.pt"))); m.eval()
    flat = X4.folded(m); raw_ = flat.astype("<f2").tobytes()
    return flat, {"sha256": hashlib.sha256(raw_).hexdigest(), "bytes": len(raw_), "numbers": int(len(flat))}

def lsm(z):
    z = z - z.max(-1, keepdims=True); return z - np.log(np.exp(z).sum(-1, keepdims=True))

def lean_w(minor, share):
    m = np.asarray(minor, float); return m * (share / m.mean()) + (1 - m) * ((1 - share) / (1 - m.mean()))

def judge_calibration(flat, info, va):
    """lean (the shipped one against the judge's own training mix) and temperature (kt_x4.temperature, on the
    validation recordings at their true home notes, weighed to THE LEAN) -> lean, T, balanced accuracy as shipped."""
    import kt_cnn as C, kt_x4 as X4
    yv = np.array([key_of_row(r) for r in va]); mi = (yv >= 12).astype(int); lean = lean_of(info["train_minor"])
    lp = lsm(np.array([scores(C.crop(r["L"].astype(np.float32), align(y % 12)), flat, 2) for r, y in zip(va, yv)])); pred = lp.argmax(1)
    bal = float(((pred[mi == 0] == 0).mean() + (pred[mi == 1] == 1).mean()) / 2)
    lp[:, 1] += lean; T = X4.temperature(lp, mi, lean_w(mi, share_minor()))
    return lean, T, bal

def judge_q(z, lean, T): return float(1 / (1 + np.exp(-((z[1] - z[0]) + lean) / T)))

def with_judge(P, q):
    """the home-note model's 24 probabilities with the likeliest home note's share divided by the judge."""
    P = P.copy(); ph = P[:, :12] + P[:, 12:]; h = ph.argmax(1); i = np.arange(len(P))
    P[i, h] = ph[i, h] * (1 - q); P[i, 12 + h] = ph[i, h] * q; return P

def joint_fit(zM, zm, y, w, TM, Tm):
    """design B joint: the three numbers (two temperatures, one offset) by weighted least negative log-likelihood."""
    from scipy.optimize import minimize
    def u(v): return np.concatenate([zM / np.clip(np.exp(v[0]), 0.05, 20), zm / np.clip(np.exp(v[1]), 0.05, 20) + v[2]], 1)
    def nll(v): return float(-(w * lsm(u(v))[np.arange(len(y)), y]).sum() / w.sum())
    lse = lambda z: np.log(np.exp(z - z.max(1, keepdims=True)).sum(1)) + z.max(1)
    v0 = [np.log(TM), np.log(Tm), float(np.mean(lse(zM / TM) - lse(zm / Tm)))]
    r = minimize(nll, v0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-9, "maxiter": 5000})
    return float(np.clip(np.exp(r.x[0]), 0.05, 20)), float(np.clip(np.exp(r.x[1]), 0.05, 20)), float(r.x[2])

def b_joint(zM, zm, TM, Tm, b):
    p = np.exp(lsm(np.concatenate([zM / TM, zm / Tm + b], -1))); return p

def b_literal(zM, zm, TM, Tm):
    pM, pm = np.exp(lsm(zM / TM)), np.exp(lsm(zm / Tm)); cM, cm = pM.max(-1, keepdims=True), pm.max(-1, keepdims=True)
    return np.concatenate([pM * cM / (cM + cm), pm * cm / (cM + cm)], -1)

def outside(name):
    """kt_x10.outside, with Apple's keys for the GiantSteps recordings too (key trial X9's sheet); -1: none."""
    import kt_x10 as X10
    ids, labels, y, apple = X10.outside(name)
    if name in ("gs", "gsplus"):
        ap = X10.apple_of("giantsteps"); apple = np.array([kt.key_of(ap.get(i, "")) if kt.key_of(ap.get(i, "")) is not None else -1 for i in ids])
    return ids, labels, y, np.asarray(apple)

_LS = {}
def set_L(name):
    if name not in _LS: _LS[name] = [np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"] for i in outside(name)[0]]
    return _LS[name]

def _job(job):
    """one model's part of the reading, in its own process."""
    import torch, kt_cnn as C, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1); kind, tag, seed = job
    if kind == "x10":                                                        # the published file, or a retrain of the shipped recipe
        t, out, info = X10._read_model((tag, "shipped", X10_SEED.get(seed)) if tag != "S" else ("S", None, None)); return job, out, info
    if kind == "B":
        va = validation(); yv = np.array([key_of_row(r) for r in va]); out = {}; info = {}
        for which in ("BM", "Bm"):
            flat, meta = flat_of(which, seed, 12); info[which] = {**json.load(open(os.path.join(CACHE, f"x13_{which}_{seed}.json"))), **meta}
            out[which + " va"] = np.array([scores(C.crop(r["L"].astype(np.float32)), flat, 12) for r in va])
            for name, _ in SETS: out[which + " " + name] = np.array([scores(C.crop(L.astype(np.float32)), flat, 12) for L in set_L(name)])
        zM, zm = out["BM va"], out["Bm va"]; ma = yv < 12
        TM = X4.temperature(lsm(zM[ma]), yv[ma], np.ones(ma.sum())); Tm = X4.temperature(lsm(zm[~ma]), yv[~ma] - 12, np.ones((~ma).sum()))
        jM, jm, b = joint_fit(zM, zm, yv, X4.lean_weights(yv, share_minor()), TM, Tm)
        info.update(T_major_alone=TM, T_minor_alone=Tm, T_major_joint=jM, T_minor_joint=jm, offset_joint=b,
                    validation_exact_joint=float((b_joint(zM, zm, jM, jm, b).argmax(1) == yv).mean()), validation_exact_literal=float((b_literal(zM, zm, TM, Tm).argmax(1) == yv).mean()))
        return job, {name: (b_joint(out["BM " + name], out["Bm " + name], jM, jm, b), b_literal(out["BM " + name], out["Bm " + name], TM, Tm)) for name, _ in SETS}, info
    if kind == "J":                                                          # tag: J1 or J2; the home note is the published file's
        flat, meta = flat_of(tag, seed, 2); info = {**json.load(open(os.path.join(CACHE, f"x13_{tag}_{seed}.json"))), **meta}
        lean, T, bal = judge_calibration(flat, info, validation()); info.update(lean=lean, temperature=T, validation_balanced_as_shipped=bal)
        S = np.load(os.path.join(CACHE, "x13_S.npz")); out = {}
        for name, _ in SETS:
            P = S[name]; h = (P[:, :12] + P[:, 12:]).argmax(1)
            q = np.array([judge_q(scores(C.crop(L.astype(np.float32), align(hh)), flat, 2), lean, T) for L, hh in zip(set_L(name), h)]); out[name] = with_judge(P, q)
        return job, out, info

def choice():
    if not os.path.exists(CHOICE): sys.exit("no judge chosen yet (run: kt_x13.py choose)")
    return json.load(open(CHOICE))

def main_choose():
    va = validation(); res = {}
    for which in ("J1", "J2"):
        flat, meta = flat_of(which, "0", 2); info = json.load(open(os.path.join(CACHE, f"x13_{which}_0.json")))
        res[which] = judge_calibration(flat, info, va)[2]
    pick = "J2" if res["J2"] > res["J1"] else "J1"
    json.dump({"judge": pick, "other": "J1" if pick == "J2" else "J2", "validation_balanced_mode_accuracy_as_shipped": res, "validation_recordings": len(va),
               "rule": "higher balanced mode accuracy on the validation recordings at their true home notes, read as shipped; a tie goes to J1"}, open(CHOICE, "w"), indent=1)
    print(json.load(open(CHOICE)))

FULL = ("S", "A0", "B0")                                                     # the readers whose 24 probabilities the sheets hold
OTHERS = ("R0", "R1", "R2", "A1", "A2", "AX", "B1", "B2", "BL0", "BL1", "BL2")

def main_read(n):
    from multiprocessing import Pool
    ch = choice(); J, JX = ch["judge"], ch["other"]; have = lambda f: os.path.exists(os.path.join(CACHE, f))
    first = [("x10", "S", None)] + [("x10", f"R{s}", s) for s in SEEDS if have(f"x10_shipped_{X10_SEED[s]}.pt")] + [("B", f"B{s}", s) for s in SEEDS if have(f"x13_BM_{s}.pt") and have(f"x13_Bm_{s}.pt")]
    got, models = {}, {}
    with Pool(min(n, len(first))) as pool:
        for job, out, info in pool.imap_unordered(_job, first):
            kind, tag, seed = job; models[tag] = info; print(tag, "read", flush=True)
            if kind == "B": got[tag] = {k: v[0] for k, v in out.items()}; got["BL" + seed] = {k: v[1] for k, v in out.items()}
            else: got[tag] = out
    np.savez_compressed(os.path.join(CACHE, "x13_S.npz"), **got["S"])
    second = [("J", J, s) for s in SEEDS if have(f"x13_{J}_{s}.pt")] + ([("J", JX, "0")] if have(f"x13_{JX}_0.pt") else [])
    with Pool(min(n, len(second))) as pool:
        for job, out, info in pool.imap_unordered(_job, second):
            kind, which, seed = job; tag = f"A{seed}" if which == J else "AX"; got[tag] = out; models[tag] = {**info, "judge": which, "seed": seed}; print(tag, "read", flush=True)
    json.dump(models, open(os.path.join(CACHE, "x13_models.json"), "w"), indent=1)
    for name, _ in SETS:
        ids, labels, y, apple = outside(name); others = [t for t in OTHERS if t in got]
        head = ["id", "label", "apple"] + [f"{t} {kt.key_name(k)}" for t in FULL for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x13_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""]
                for t in FULL: row += [f"{x:.6f}" for x in got[t][name][i]]
                for t in others: R = got[t][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x13_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ the tables
def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x13_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x13_clips_{name}.tsv: the clips or labels are not the fixed ones")
    D = {"y": y, "apple": apple, "P": {}, "top": {}, "conf": {}, "ids": ids}
    for t in FULL:
        P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"][t] = P; D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
    for t in OTHERS:
        if f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.1f}"

def figures(y, top, conf):
    """measures 1 and 3 for one reader on one list of clips."""
    shown = conf >= 0.5; ok = top == y; ma = y < 12; home = top % 12 == y % 12
    a, b = pct(ok[ma & home].sum(), (ma & home).sum()), pct(ok[~ma & home].sum(), (~ma & home).sum())
    return {"shown": pct(shown.sum(), len(y)), "right": pct(ok[shown].sum(), shown.sum()), "wrong100": pct((shown & ~ok).sum(), len(y)), "exact": pct(ok.sum(), len(y)),
            "major": pct(ok[ma].sum(), ma.sum()), "minor": pct(ok[~ma].sum(), (~ma).sum()), "home": pct(home.sum(), len(y)), "mode_major": a, "mode_minor": b, "balanced": (a + b) / 2}

COLS = (("shown", "A key shown, percent of songs"), ("right", "Shown keys right"), ("wrong100", "Wrong keys shown per 100 songs"), ("exact", "Every song given a key: exact"), ("major", "Major-labelled"),
        ("minor", "Minor-labelled"), ("home", "Home note right"), ("mode_major", "Mode right when the home note is right: major-labelled"), ("mode_minor", "The same: minor-labelled"), ("balanced", "The same: balanced"))
FAMILIES = (("R", "the shipped recipe retrained", ("R0", "R1", "R2")), ("A", "design A", ("A0", "A1", "A2")), ("B", "design B joint", ("B0", "B1", "B2")), ("BL", "design B literal", ("BL0", "BL1", "BL2")))

def names(ch):
    j = {"J1": "judge fed as the shipped recipe is", "J2": "judge fed for the mode"}
    n = {"S": "Published file (S)", "A0": f"**Design A candidate (A0)**: S with the {j[ch['judge']]}, seed 0", "A1": "A1: the same, seed 1", "A2": "A2: the same, seed 2",
         "AX": f"AX: S with the {j[ch['other']]} (not chosen), seed 0", "B0": "**Design B candidate (B0)**: joint, seed 0", "B1": "B1: joint, seed 1", "B2": "B2: joint, seed 2",
         "BL0": "BL0: design B literal, seed 0", "BL1": "BL1: literal, seed 1", "BL2": "BL2: literal, seed 2", "R0": "R0: the shipped recipe retrained, seed 0", "R1": "R1: seed 1", "R2": "R2: seed 2"}
    return n
ORDER = ("S", "R0", "R1", "R2", "A0", "A1", "A2", "AX", "B0", "B1", "B2", "BL0", "BL1", "BL2")

def main_tables():
    import kt_x5, kt_x10 as X10
    ch = choice(); nm = names(ch); Ds = {name: sheet(name) for name, _ in SETS}; out = []
    models = json.load(open(os.path.join(CACHE, "x13_models.json"))) if os.path.exists(os.path.join(CACHE, "x13_models.json")) else {}
    tags = [t for t in ORDER if all(t in Ds[n]["top"] for n, _ in SETS)]
    def cat(t, key, names_=POOLED): return np.concatenate([Ds[n][key][t] if key != "y" else Ds[n]["y"] for n in names_])
    pool = {"y": np.concatenate([Ds[n]["y"] for n in POOLED]), "apple": np.concatenate([Ds[n]["apple"] for n in POOLED])}
    fig = {(n, t): figures(Ds[n]["y"], Ds[n]["top"][t], Ds[n]["conf"][t]) for n, _ in SETS for t in tags}
    for t in tags: fig[("pooled", t)] = figures(pool["y"], cat(t, "top"), cat(t, "conf"))
    def versus(t, part=None, sel=None):
        d, a = [], []
        for n in ([part] if part else POOLED):
            D = Ds[n]; sh = (D["apple"] >= 0) & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True); d += list((D["top"][t] == D["y"])[sh]); a += list((D["apple"] == D["y"])[sh])
        return kt_x5.compare(d, a)
    vs = {t: versus(t) for t in tags}
    # the check
    M = Ds["mtg"]; worst = 0.0
    for n, _ in SETS:
        Z = X10.sheet(n) if os.path.exists(os.path.join(kt.HERE, f"x10_clips_{n}.tsv")) else None
        if Z is not None and Z["ids"] == Ds[n]["ids"]: worst = max(worst, float(np.abs(Z["P"]["S"] - Ds[n]["P"]["S"]).max()))
    s = fig[("mtg", "S")]; r0 = fig.get(("mtg", "R0")); ok_r = r0 is not None and abs(r0["exact"] - s["exact"]) <= 1.0; ok_s = worst <= 0.001
    out += ["### The check before the comparison", "",
            f"The published file read here against key trial X10's sheet of it, over the four sets: the largest difference in any probability is {worst:.6f} ({'the same reading' if ok_s else 'NOT THE SAME READING'}).", "",
            "| On MTG, 1,270 | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |", "|---|---:|---:|---:|"]
    for k, title in (("exact", "every song given a key: exact"), ("right", "shown keys right"), ("shown", "a key shown, percent of songs")):
        out.append(f"| {title} | {f1(s[k])} | {f1(r0[k]) if r0 else ''} | {f'{r0[k] - s[k]:+.1f}' if r0 else ''} |")
    out += ["", ("R0 is within 1.0 point of the published file on every song given a key: the set-up is the shipped one." if ok_r else
                 "R0 IS NOT WITHIN 1.0 POINT OF THE PUBLISHED FILE ON EVERY SONG GIVEN A KEY (or is missing): the designs are to be compared with R0 to R2 only."), ""]
    # measures 1 and 3, per set and pooled
    out += ["### Each reader on each set: the mode when the home note is right, and every clip given a key", "",
            "Every clip is given its likeliest key for the columns from \"Every song given a key\" on; the first three columns use the 0.5 rule. Apple gives every clip a key.", ""]
    for n, title in (("pooled", "Pooled: MTG, GiantSteps Key and GTZAN, 2,711"),) + SETS:
        out += [f"**{title}**", "", "| Reader | " + " | ".join(c[1] for c in COLS) + " |", "|---|" + "---:|" * len(COLS)]
        for t in tags: out.append(f"| {nm[t]} | " + " | ".join(f1(fig[(n, t)][k]) for k, _ in COLS) + " |")
        for fam, what, ts in FAMILIES:
            if all(t in tags for t in ts):
                out.append(f"| Mean of {ts[0]} to {ts[2]} ({what}) | " + " | ".join(f1(float(np.mean([fig[(n, t)][k] for t in ts]))) for k, _ in COLS) + " |")
                out.append(f"| Range of {ts[0]} to {ts[2]} | " + " | ".join(f1(float(np.ptp([fig[(n, t)][k] for t in ts]))) for k, _ in COLS) + " |")
        y, a = (pool["y"], pool["apple"]) if n == "pooled" else (Ds[n]["y"], Ds[n]["apple"]); has = a >= 0; fa = figures(y[has], a[has], np.ones(has.sum()))
        out.append(f"| Apple ({int(has.sum()):,} clips it gave a key) | 100.0 | {f1(fa['exact'])} | {f1(100 - fa['exact'])} | " + " | ".join(f1(fa[k]) for k, _ in COLS[3:]) + " |"); out.append("")
    # ADDED AFTER SCORING (see the top): the home note, on X19's clips
    out += ["### Added after every reader was scored: the home note (key trial X19's measure)", "",
            "Asked for on Dec 5, 2026, after the tables above existed; nothing was chosen from it. On the clips with an Apple key, the home note of each reader's likeliest key right: on every clip, and on the clips where the published file is not sure (neither a key nor a home note reaches 0.5).", ""]
    ns = {}
    for n in POOLED: P = Ds[n]["P"]["S"]; ns[n] = (P.max(1) < 0.5) & ((P[:, :12] + P[:, 12:]).max(1) < 0.5) & (Ds[n]["apple"] >= 0)
    cnt = lambda sel: sum(int(sel(n).sum()) for n in POOLED)
    hd = ["Pooled", "MTG", "GiantSteps Key", "GTZAN"]
    out += ["| Reader | " + " | ".join(f"{h}, every clip" for h in hd) + " | " + " | ".join(f"{h}, the file not sure" for h in hd) + " |", "|---|" + "---:|" * 8,
            "| Clips | " + " | ".join(f"{x:,}" for x in [cnt(lambda n: Ds[n]["apple"] >= 0)] + [int((Ds[n]["apple"] >= 0).sum()) for n in POOLED] + [cnt(lambda n: ns[n])] + [int(ns[n].sum()) for n in POOLED]) + " |"]
    def home_row(name, top):
        cells = []
        for sel in (lambda n: Ds[n]["apple"] >= 0, lambda n: ns[n]):
            hit = {n: (top(n) % 12 == Ds[n]["y"] % 12)[sel(n)] for n in POOLED}
            cells += [f1(pct(sum(int(h.sum()) for h in hit.values()), sum(len(h) for h in hit.values())))] + [f1(pct(int(hit[n].sum()), len(hit[n]))) for n in POOLED]
        return f"| {name} | " + " | ".join(cells) + " |"
    for t in tags: out.append(home_row(nm[t], lambda n, t=t: Ds[n]["top"][t]))
    out.append(home_row("Apple", lambda n: Ds[n]["apple"])); out.append("")
    # the candidates' three answers
    out += ["### The candidates' three answers, pooled and on each set", "", "| Set | Reader | A key, percent of songs | Home note only | Those home notes right | Not sure |", "|---|---|---:|---:|---:|---:|"]
    for n, title in (("pooled", "Pooled, 2,711"),) + SETS:
        for t in FULL:
            P = np.concatenate([Ds[k]["P"][t] for k in POOLED]) if n == "pooled" else Ds[n]["P"][t]; y = pool["y"] if n == "pooled" else Ds[n]["y"]
            m = X10.measures(y, P.argmax(1), P.max(1), P); out.append(f"| {title} | {t} | {f1(m['shown'])} | {f1(m['home_only'])} | {f1(m['home_right'])} | {f1(m['none'])} |")
    out.append("")
    # measure 2
    out += ["### The main measure: against Apple on the same songs, where the reader shows a key", "",
            "kt_x9.py compare's measure: every clip with an Apple key where the reader shows a key at 0.5; Deckie's share right minus Apple's on those clips.", "", kt_x5.HEAD.format(what="Reader, clips")]
    for t in FULL:
        for n, title in SETS[:3]: out.append(kt_x5.row(f"{t}, {title.split(',')[0]}", versus(t, n)))
        out.append(kt_x5.row(f"**{t}, pooled**", vs[t])); out.append(kt_x5.row(f"{t}, pooled, major-labelled", versus(t, sel=lambda y: y < 12))); out.append(kt_x5.row(f"{t}, pooled, minor-labelled", versus(t, sel=lambda y: y >= 12)))
        out.append(kt_x5.row(f"{t}, GiantSteps+ (not pooled)", versus(t, "gsplus")))
    out += ["", "Every training, pooled:", "", kt_x5.HEAD.format(what="Reader")] + [kt_x5.row(nm[t], vs[t]) for t in tags]
    if os.path.exists(os.path.join(kt.HERE, "x10_clips_gtzan.tsv")):
        Z = {n: X10.sheet(n) for n in POOLED}; d, a = [], []
        for n in POOLED:
            sh = (Ds[n]["apple"] >= 0) & (Z[n]["conf"]["C0"] >= 0.5); d += list((Z[n]["top"]["C0"] == Ds[n]["y"])[sh]); a += list((Ds[n]["apple"] == Ds[n]["y"])[sh])
        out.append(kt_x5.row("For reference, key trial X10's candidate (one model, taught again by the shipped model), from its sheets", kt_x5.compare(d, a)))
    out += ["", "| Wrong-mode keys (right home note, other mode) per 100 shown keys, pooled, on the clips the reader shows | Clips | Deckie | Apple |", "|---|---:|---:|---:|"]
    for t in FULL:
        sh = (pool["apple"] >= 0) & (cat(t, "conf") >= 0.5); par = lambda k: sum(kt.relation(int(p), int(q)) == "parallel" for p, q in zip(k[sh], pool["y"][sh]))
        out.append(f"| {t} | {int(sh.sum()):,} | {f1(pct(par(cat(t, 'top')), sh.sum()))} | {f1(pct(par(pool['apple']), sh.sum()))} |")
    out.append("")
    # the candidates against the published file, clip by clip
    out += ["### The candidates against the published file, clip by clip (every song given a key, pooled)", "", "| Candidate | Clips only the candidate has right | Clips only the published file has right | Sign test, p |", "|---|---:|---:|---:|"]
    for t in ("A0", "B0"):
        g, l, pv = kt.paired(cat("S", "top") == pool["y"], cat(t, "top") == pool["y"]); out.append(f"| {t} | {g} | {l} | {kt_x5.p_text(pv)} |")
    out.append("")
    # the models
    if models:
        cmd = {"R": "kt_x13.py train R {s}", "BM": "kt_x13.py train BM {s}", "Bm": "kt_x13.py train Bm {s}", "J1": "kt_x13.py train J1 {s}", "J2": "kt_x13.py train J2 {s}"}
        out += ["### The trained files (kept outside the repository; none published)", "", "| File | Remade by | Stopped at pass | Validation figure in training | Bytes | SHA-256 |", "|---|---|---:|---:|---:|---|"]
        for s in SEEDS:
            v = models.get(f"R{s}")
            if v: out.append(f"| R{s} | `{cmd['R'].format(s=s)}` | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} (exact key) | {v['bytes']:,} | `{v['sha256']}` |")
        for s in SEEDS:
            v = models.get(f"B{s}")
            for which in ("BM", "Bm"):
                if v: w = v[which]; out.append(f"| {which}, seed {s} | `{cmd[which].format(s=s)}` | {w['stopped_at_pass']} | {100 * w['validation']:.1f} (home note, its own mode) | {w['bytes']:,} | `{w['sha256']}` |")
        for t in ("A0", "A1", "A2", "AX"):
            v = models.get(t)
            if v: out.append(f"| {v['judge']}, seed {v['seed']} (the judge of {t}) | `{cmd[v['judge']].format(s=v['seed'])}` | {v['stopped_at_pass']} | {100 * v['validation']:.1f} (balanced mode) | {v['bytes']:,} | `{v['sha256']}` |")
        out += ["", "| Reader | Numbers fitted on the validation recordings |", "|---|---|"]
        for s in SEEDS:
            v = models.get(f"R{s}")
            if v: out.append(f"| R{s} | lean {v['lean']:+.4f}, temperature {v['temperature']:.3f}; exact key as shipped there {100 * v['validation_exact_as_shipped']:.1f} |")
        for t in ("A0", "A1", "A2", "AX"):
            v = models.get(t)
            if v: out.append(f"| {t} | training mix {100 * v['train_minor']:.1f} percent minor, lean {v['lean']:+.4f}, temperature {v['temperature']:.3f}; balanced mode accuracy as shipped there {100 * v['validation_balanced_as_shipped']:.1f} |")
        for s in SEEDS:
            v = models.get(f"B{s}")
            if v: out.append(f"| B{s} and BL{s} | literal: temperatures {v['T_major_alone']:.3f} (major), {v['T_minor_alone']:.3f} (minor), exact key there {100 * v['validation_exact_literal']:.1f}; joint: {v['T_major_joint']:.3f}, {v['T_minor_joint']:.3f}, offset {v['offset_joint']:+.3f}, exact key there {100 * v['validation_exact_joint']:.1f} |")
        out.append("")
    out += [f"Design A's judge, chosen on the {ch['validation_recordings']} validation recordings (balanced mode accuracy at the true home note, read as shipped): J1 {100 * ch['validation_balanced_mode_accuracy_as_shipped']['J1']:.1f}, J2 {100 * ch['validation_balanced_mode_accuracy_as_shipped']['J2']:.1f}; chosen: {ch['judge']}.", ""]
    cp = os.path.join(CACHE, "x13_cost.json")
    if os.path.exists(cp):
        c = json.load(open(cp)); out += ["### What each design costs", "", "| Reader | Files | Numbers | Bytes as 16-bit numbers | Model time for a two-minute song, this machine, one thread, the Python reference, best of fifteen | Against the shipped reader |", "|---|---:|---:|---:|---:|---:|"]
        for k in ("shipped", "A", "B"):
            v = c[k]; out.append(f"| {v['name']} | {v['files']} | {v['numbers']:,} | {v['bytes']:,} | {v['seconds']:.3f} s | {v['seconds'] / c['shipped']['seconds']:.2f} times |")
        out += ["", f"The spectrogram (shared by every design) takes {c['front_seconds']:.3f} s for the same song here. Design A's judge reads 126 of the 148 bands the trial caches, so the shipped front end's 126 bands would become 148 (the same transform, 22 more band sums a frame).", ""]
    # the verdict
    out += ["### By the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|"]; R = [t for t in ("R0", "R1", "R2") if t in tags]
    for fam, what, ts in FAMILIES[1:3]:
        if not (all(t in tags for t in ts) and len(R) == 3): continue
        b = [fig[("pooled", t)]["balanced"] for t in ts]; r = [fig[("pooled", t)]["balanced"] for t in R]; gain = float(np.mean(b) - np.mean(r)); need = float(max(np.ptp(b), np.ptp(r)))
        out.append(f"| {what} hears the mode better: mean balanced figure above the shipped recipe's by more than the larger range | {np.mean(b):.1f} against {np.mean(r):.1f}: {gain:+.1f}; larger range {need:.1f} | {'yes' if gain > need else 'no'} |")
        c = vs[ts[0]]; out.append(f"| {what}: the candidate ahead of Apple, pooled | {kt_x5.signed(c['diff'])} points, interval {kt_x5.signed(c['lo'])} to {kt_x5.signed(c['hi'])} | {'yes' if c['diff'] > 0 and c['lo'] > 0 else 'no'} |")
        d = [vs[t]["diff"] for t in ts]; rr = [vs[t]["diff"] for t in R]
        out.append(f"| {what}: each training above each of R0 to R2 against Apple | {', '.join(kt_x5.signed(x) for x in d)} against {', '.join(kt_x5.signed(x) for x in rr)} | {'yes' if min(d) > max(rr) else 'no'} |")
        w, ws = fig[("pooled", ts[0])]["wrong100"], fig[("pooled", "S")]["wrong100"]
        out.append(f"| {what}: the candidate shows no more wrong keys per 100 songs than the published file | {w:.1f} against {ws:.1f} | {'yes' if w <= ws else 'no'} |")
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X13: two models in place of one\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END); open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

# ------------------------------------------------------------------------------------------------ cost, sources
def main_cost():
    import torch, kt_x4 as X4, kt_x10 as X10, kt_extract as KE
    torch.set_num_threads(1); rng = np.random.default_rng(0); L = rng.random((600, KE.NB_MODEL)).astype(np.float32); flat = X10.published()[0]
    cut = lambda n: np.concatenate([flat[:len(flat) - 48 * 24 - 24], np.zeros(48 * n + n, np.float16)])   # the same shape with n answers (time and size only)
    def secs(f):
        f(); t = []
        for _ in range(15): t0 = time.time(); f(); t.append(time.time() - t0)
        return float(min(t))
    one = secs(lambda: scores(L, flat, 24)); two = secs(lambda: scores(L, cut(2), 2)); twelve = secs(lambda: scores(L, cut(12), 12))
    y = rng.standard_normal(44100 * 120).astype(np.float32); KE.logspec(y[:44100]); front = secs(lambda: KE.logspec(y))
    c = {"shipped": {"name": "The shipped reader: one model", "files": 1, "numbers": int(len(flat)), "bytes": 2 * int(len(flat)), "seconds": one},
         "A": {"name": "Design A: the shipped model and the mode judge", "files": 2, "numbers": int(len(flat) + len(cut(2))), "bytes": 2 * int(len(flat) + len(cut(2))), "seconds": one + two},
         "B": {"name": "Design B: a major model and a minor model", "files": 2, "numbers": 2 * int(len(cut(12))), "bytes": 4 * int(len(cut(12))), "seconds": 2 * twelve}, "front_seconds": front}
    json.dump(c, open(os.path.join(CACHE, "x13_cost.json"), "w"), indent=1); print(json.dumps(c, indent=1))

def main_sources():
    """what each model learned from, by source and licence (counts only; the list with titles and pages is
    kt_x4.py record's and kt_x10.py record's, outside the repository because it names people)."""
    import kt_ship as KS, kt_x10 as X10
    tr, va, pse = lists(); use = json.load(open(os.path.join(DATA, "fma", "usable.json"))); fsl = json.load(open(os.path.join(KS.FSL, "metadata.json")))
    short = lambda t: X10.open_licence(t) or t
    def show(title, rows):
        print(f"\n{title}: {len(rows)}"); [print(f"| {k[0]} | {k[1]} | {v:,} |") for k, v in sorted(collections.Counter(rows).items())]
    src = {"fsl": "Freesound Loop Dataset, human key", "fmak": "Free Music Archive, FMAK human key", "wtc": "Open Well-Tempered Clavier, key from the title"}
    show("human-labelled training recordings (R, BM, Bm, J1, J2)", [(src[r["source"]], short(r["licence"])) for r in tr])
    show("validation recordings (stopping pass, temperatures, the judge's choice; never trained on)", [(src[r["source"]], short(r["licence"])) for r in va])
    show("open clips labelled by the untrained reader (R, BM, Bm, J1)", [("Free Music Archive", short(use[r["id"][4:]]["licence"])) for r in pse])
    print("  of them major-labelled", sum(r["key"] < 12 for r in pse), "minor-labelled", sum(r["key"] >= 12 for r in pse))
    rows, why = X10.teacher_labels(); lic = lambda i: short(use[i[4:]]["licence"]) if i.startswith("open") else ("CC0" if "zero" in fsl[i[4:]].get("license", "") else "CC BY")
    show("open recordings labelled by the shipped model (J2)", [("Free Music Archive" if r["id"].startswith("open") else "Freesound Loop Dataset, no human key", lic(r["id"])) for r in rows]); print("  left out:", dict(why))
    print(f"\nmade twins (J2): {TWIN_PAIRS} pairs, synthesised by kt_x8_made.py at {X8_COMMIT[:7]}; no outside sound")

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4; th = int(a[a.index("--threads") + 1]) if "--threads" in a else 1
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "twins": main_twins(n)
    elif a[1] == "train" and a[2] == "R": import kt_x10; kt_x10.main_train("shipped", X10_SEED[a[3]], th)
    elif a[1] == "train" and a[2] in ("BM", "Bm"): train_b(a[2], a[3], th)
    elif a[1] == "train" and a[2] in ("J1", "J2"): train_judge(a[2], a[3], th)
    elif a[1] == "choose": main_choose()
    elif a[1] == "read": main_read(n)
    elif a[1] == "tables": main_tables()
    elif a[1] == "cost": main_cost()
    elif a[1] == "sources": main_sources()
    else: sys.exit(__doc__)
