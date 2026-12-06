#!/usr/bin/env python3
"""Key trial X24: can the key model learn the home note from music nobody has labelled?

  python kt_x24.py pool [--jobs 4]          spectrograms of the open songs of key trial X20's training batch, and the
                                            unlabelled pool (below) -> $CACHE/x24_open/, $CACHE/x24_pool.json
  python kt_x24.py pretrain <0|1|2> [--threads 1]   the pretraining with no labels (resumes where it stopped)
                                            -> $CACHE/x24_pre_<n>.pt, .json
  python kt_x24.py check <0|1|2>            the check that the pretraining learned something (below) -> $CACHE/x24_check_<n>.json
  python kt_x24.py train <shipped|pre> <400|1|2> [--threads 1]   the shipped recipe (kt_x4.py cnn mix), from random
                                            numbers or from the pretrained model (resumes) -> $CACHE/x24_<recipe>_<seed>.pt
  python kt_x24.py feats [--jobs 4]         spectrograms of the three test sets
  python kt_x24.py read [--jobs 4]          the published file and every training, read as shipped -> x24_clips_<set>.tsv
  python kt_x24.py tables                   every table, from the sheets -> x24_unlabelled_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels, Apple's keys and readers' 24 probabilities.

FIXED ON DEC 5, 2026, BEFORE ANY PRETRAINING (BEYOND THE SMOKE TESTS BELOW) OR TRAINING RAN AND BEFORE ANY TEST SCORE WAS LOOKED AT; committed then.
Nothing below is fitted, tuned or chosen on the test clips (MTG, GiantSteps Key, GTZAN).

WHY THIS, AND WHAT IS DIFFERENT FROM THE ATTEMPT THAT FAILED (letter X4's `cnn ssl`; x5_view.md on key/x5-view).
  The published method is S-KEY (Kong, Meseguer-Brocal, Lostanlen, Lagrange, Hennequin, ICASSP 2025,
  arXiv 2501.12907), built on STONE (ISMIR 2024, arXiv 2407.07408): two places of one song are in the same key, and
  a place moved by c semitones is in the key c semitones away, read on the circle of fifths. It is rebuilt here from
  the papers; no code or model of theirs is used (S-KEY's code is MIT, its weights non-commercial; STONE's repository
  has no licence). S-KEY, with no key labels, reports 71.7 (MIREX score) on GiantSteps Key with a model of about
  47,000 numbers, so the shipped model's size (235,598) is not the obstacle. Its structure is. STONE's model sums its
  pitch axis over octaves by construction, so its answer moves with the pitch for free, and the authors report that
  without that it collapses to one answer. The shipped model is not built that way; it has to learn to move its
  answer with the pitch, and nothing in an agreement objective rewards that until it already does.
  SMOKE TESTS, Dec 5, 2026, before this plan was fixed (20 of X20's open songs, no label, no test clip, a few hundred
  steps each; they decided the form below and nothing else): (1) S-KEY's loss as published, with S-KEY's batch
  normalisation of the 24 scores: the answers went undecided and the loss sat at its dead value (1.5 = three pairs x
  1/2), as in X4. (2) The same plus X4's second remedy, a term asking every answer to be decided: still undecided. (3)
  A teacher-student form (DINO, Caron et al., ICCV 2021, arXiv 2104.14294: the target is a slowly-moving copy of the
  model, sharpened and centred): undecided too (loss ln 12). (4) The same, started from a rule: for the first
  BOOT steps each view's target is mixed with the scale a plain seven-note template hears in the other view, the
  template's weight falling from 1 to 0. The model then moved with the pitch (the same place at two pitches gave the
  same scale on 52 percent of views at step 500) and kept improving after the template was gone (67 percent at step
  1,500, the loss still falling), and the home term below learned (its loss from 0.69 to 0.45). Form (4) is used.
  What is different from X4's attempt, then:
  1. X4 taught the twelve scales only. Scale learning cannot decide which of the two relatives is home, and the home
     note is the part this trial is aimed at. S-KEY's second term teaches the home within the scale without labels:
     of the two candidate homes of the model's scale (the major key's note and the relative minor's, three semitones
     below), the one that sounds more in the recording is taken as home. All 24 outputs are taught.
  2. X4's objective had no way off its dead point on this model (see the smoke tests). Here the start comes from a
     rule, and the rule is then removed: what the model learns afterwards comes from agreement across places and
     pitches of 100 or more hours of music, half of it club music.
  3. X4 pretrained for 3,132 steps of 32 clips of 14 s with no same-place pair. Here PRE_STEPS steps of 32
     recordings, three views each, one pair the same place at two pitches (the clean signal for moving with the
     pitch), and half of every batch from X20's whole club songs.
  4. X4 had no check that the pretraining learned anything. Here there is one, fixed below, before labels are used.
  Expected: the scale learned across a whole song mends neighbouring-scale mistakes (two thirds of Apple's home-note
  lead, letter X19); the home term mends some relative mistakes. Risks: what the model learns may be little more
  than the template it started from (the check reads it beside the untrained reader); and the fine-tuning, the
  shipped recipe unchanged, may wash out what was learned.

THE UNLABELLED AUDIO (CC BY, CC0 or public domain only, each source recorded; no label of any kind is read):
  * the Free Music Archive's open 30-second clips (letter X4's 8,352; fma/usable.json; kt_fetch.py fma);
  * the open songs of key trial X20's training batch (x20_train.tsv, 2,000 songs: Internet Archive netlabels and the
    Free Music Archive's whole tracks, mostly club styles and hip-hop; fetched by `kt_x20.py fetch`). The sealed test
    batch (x20_test.tsv) is not touched.
  Left out: the FMAK songs (they carry a human key), every recording by an artist of a human-labelled validation
  recording (as letter X11), a 30-second clip whose whole song is in X20's batch (the song is kept), and recordings
  shorter than two views. One recording in 20 (by a hash of its id, HOLD below) is held out of the pretraining and
  used only for the check. Each batch: 16 recordings from X20's songs and 16 from the 30-second clips, at random.

THE PRETRAINING (seed n of 0, 1, 2; torch and numpy seeded 1000 + n). Model: kt_cnn.Net unchanged, dropout on. Each
  of the 32 recordings gives three views of SEG frames (15 s): A, from one place; A2, the same place at another
  pitch; B, from another place that does not overlap A. Pitch shifts: uniform over the spectrogram's -4..+7
  semitones (kt_cnn's range), A2's different from A's. The model's 24 scores, divided by TAU_S = 0.1, through a
  softmax; the scale profile is a key's probability added to its relative's (scale q = major key q plus minor key
  q - 3). The teacher is a copy of the model whose numbers follow the model's slowly (EMA = 0.996 a step); its
  scores, less a running centre (CENTER_M = 0.9), divided by TAU_T = 0.04 (DINO's published values throughout).
  Losses:
    scale: every view learns from the teacher's scale profile on each other view of its recording, turned by the
      known pitch difference (cross-entropy; six pairs). For the first BOOT = 2,000 steps the teacher's profile is
      mixed with the template's answer on that view (the seven notes of each major scale, summed pitch-class energy
      of the view's semitone bins; no fitted number), its weight falling from 1 at step 0 to 0 at step BOOT.
    home, from step MODE_FROM = 1,000 on: for each view, the model's likeliest scale q, turned to the music's own
      pitch by the offset r (below); the pitch-class energy of the view at q (home of the major key) and at q - 3
      (home of the relative minor); the target is minor when the second is larger. Binary cross-entropy on the
      model's minor share (the sum of its 12 minor probabilities), weight 1.5.
    balance, from step MODE_FROM on: 15 x (the batch's mean minor share - 1/2)^2, so that the home term cannot make
      every answer one mode (S-KEY's weights 1.5 and 15).
  The offset r: the commonest difference between each view's template scale and the model's likeliest scale,
  counted over the running pretraining with decay 0.999 a step (the template start makes it 0; it is kept in case it
  drifts). No label is read.
  Optimiser: AdamW, learning rate 1e-3, weight decay 1e-4 (the shipped value), 500 steps of warm-up then a cosine
  fall to zero at PRE_STEPS = 12,000 (set by the time on hand: about six hours a pretraining on one thread). At the
  end the student's TAU_S is folded into the last layer. State saved every 250 steps; a run resumes where it stopped.

THE CHECK THAT THE PRETRAINING LEARNED ANYTHING, before any label is used, on the training side only (never a test
  clip). Two parts, both computed once at the end, for the pretrained model and for the same network with random
  numbers (the floor):
  (a) no labels: on the held-out unlabelled recordings, four fixed pairs each (seed 24): two non-overlapping views at
      two random pitch shifts; the share where the likeliest scale, each turned back by its own shift, is the same.
      A model that says one scale whatever it hears scores 1 in 12; one that ignores the music scores about that.
      Also the same view at two pitches.
  (b) for reading only, nothing chosen: the human-labelled validation recordings (letter X4's validation artists,
      group % 5 == 0), read whole at no shift and turned by r found on the held-out unlabelled recordings: scale
      right, home note right, key right; beside the random network and the untrained three-answer reader.
  THE PRETRAINING COUNTS AS HAVING LEARNED if (a) is at least 50 percent and at least 30 points above the random
  network's. Whether or not it does, the fine-tuning and the full cycle below are run and reported.

THE FINE-TUNING: kt_x4.py cnn mix unchanged (the 941 or so human-labelled training recordings of the split
  group % 5 != 0 and the 2,000 clips labelled by the untrained reader drawn with default_rng(0); 120 passes, Adam,
  one-cycle learning rate to 1e-3, batches of 32, 30-second snippets with a random pitch shift; stopping pass by the
  validation recordings from pass 40 on), exactly as kt_x16.py's `shipped` recipe runs it, starting from the
  pretrained numbers in place of random ones. The lean (THE LEAN, x4_lean.json, against the training mix), the
  temperature (on the validation recordings, read as shipped) and the reader (a key at 0.5, else the home note at
  0.5, else not sure; stretches of 600 frames, 16-bit numbers) are the shipped ones. State saved every pass.

THE RUNS, in this environment, one thread each:
  shipped recipe  R0 (seed 400: kt_x4.py cnn mix as it is), R1 (seed 1), R2 (seed 2)
  this design     U0 (pretraining 0, then seed 400), U1 (pretraining 1, then seed 1), U2 (pretraining 2, then seed 2)
  U_i and R_i see the same batches in fine-tuning; they differ only in the starting numbers.
  S: the published file deckie-key-2b4fe8fa.f16 (SHA-256 checked).
THE CANDIDATE, named now: U0. Nothing is chosen among U0, U1, U2.

THE MEASURES. Test sets: MTG (1,270 clips with a plain label and an Apple key), GiantSteps Key (604 with a plain
label), GTZAN (837 with a key). Apple's keys: x5_same_songs.tsv (kt_x5.the_clips), x9_giantsteps_apple.tsv,
x9_gtzan_apple.tsv.
  * FIRST, THE PART THIS IS AIMED AT. Every clip given a key (the likeliest key), over the clips with an Apple key:
    the home note right, pooled and on each set, and pooled on the clips the published file is not sure of (no key and
    no home note at 0.5); the scale right; the wrong answers by kind as kt_x19.kind counts them (parallel, relative,
    a neighbouring scale, further away), per 100 clips. For Apple, S, and every run with the spread.
  * MAIN (kt_x9.py compare's measure): pooled over the three sets, on the clips with an Apple key where the reader
    shows a key, its share right minus Apple's on the same clips; kt_x5.compare (paired bootstrap, 95 percent
    interval, 10,000 draws, seed 20261204; exact sign test); split by the label's mode; per set. For U0 and S, and
    the pooled row for every run.
  * On each set: the mode right when the home note is right (major-labelled, minor-labelled, the mean of the two),
    the key right on every clip, the share shown a key; every run with the spread.
WHAT COUNTS, fixed here.
  Ahead of Apple: U0's pooled difference is above zero and its interval excludes zero.
  A gain from the design, beyond one training's luck, on the part it is aimed at: the home note right over every
    clip with an Apple key, pooled, lowest of U0..U2 above highest of R0..R2. The same rule is reported for the main
    pooled difference with Apple.
  A loss: the reverse (highest U below lowest R). Otherwise flat, and reported as flat."""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
X20 = os.path.join(DATA, "x20")                    # kt_x20.py's <data> folder: catalogue/, audio/
HOLD = 20                                          # one recording in HOLD held out for the check
SEG, PRE_STEPS, PRE_BATCH, WARM, MODE_FROM = 75, 12000, 32, 500, 1000
PRE_LR, PRE_WD, W_MODE, W_BAL, R_DECAY, CKPT = 1e-3, 1e-4, 1.5, 15.0, 0.999, 250
TAU_S, TAU_T, CENTER_M, EMA = 0.1, 0.04, 0.9, 0.996     # DINO's published defaults
BOOT = 2000                                        # steps over which the template's start fades out
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2)}
PRE_OF = {"400": 0, "1": 1, "2": 2}
RUNS = [("R0", "shipped", "400"), ("R1", "shipped", "1"), ("R2", "shipped", "2"), ("U0", "pre", "400"), ("U1", "pre", "1"), ("U2", "pre", "2")]
CAND = "U0"
SETS = (("mtg", "MTG, 1,270"), ("gs", "GiantSteps Key, 604"), ("gtzan", "GTZAN, 837"))
RESULTS = os.path.join(kt.HERE, "x24_unlabelled_results.md")
BEGIN, END = "<!-- tables: written by kt_x24.py tables; begin -->", "<!-- tables: end -->"
cpath = lambda name: os.path.join(CACHE, name)

def atomic_save(obj, path):
    import torch
    torch.save(obj, path + ".tmp"); os.replace(path + ".tmp", path)

def held(rid): return int(hashlib.sha1(rid.encode()).hexdigest(), 16) % HOLD == 0

# ------------------------------------------------------------------------------------------------ the unlabelled pool
def _x20_one(item):
    rid, path = item
    import key_parity as KP, kt_extract as KE
    out = cpath(os.path.join("x24_open", rid + ".npz"))
    if os.path.exists(out): return rid, None
    try:
        y, _ = KP.load44(path); np.savez_compressed(out + ".tmp.npz", L=KE.logspec(y).astype(np.float16), dur=np.float32(len(y) / 44100)); os.replace(out + ".tmp.npz", out)
        return rid, None
    except Exception as ex:
        return rid, str(ex)[:60]

def main_pool(n):
    from multiprocessing import Pool
    import kt_ship as KS, kt_x20 as X
    os.makedirs(cpath("x24_open"), exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, "x20_train.tsv")), delimiter="\t"))
    todo = [(r["id"], os.path.join(X20, "audio", r["id"] + ".mp3")) for r in rows if os.path.exists(os.path.join(X20, "audio", r["id"] + ".mp3"))]
    bad = []
    with Pool(n) as pool:
        for k, (rid, err) in enumerate(pool.imap_unordered(_x20_one, todo, chunksize=2), 1):
            if err: bad.append((rid, err))
            if k % 200 == 0: print(f"  {k}/{len(todo)}", flush=True)
    print(f"X20 training songs {len(rows)}, fetched {len(todo)}, not read {len(bad)} {bad[:3]}")
    # the pool, with its exclusions
    real = KS.load_real(); fma = json.load(open(os.path.join(DATA, "fma", "usable.json")))
    fmak = {r["id"][4:] for r in real if r["source"] == "fmak"}
    hold_artists = {fma[r["id"][4:]]["artist"] for r in real if r["source"] == "fmak" and r["group"] % 5 == 0 and r["id"][4:] in fma}
    names = X.fma_names(X20); left = collections.Counter(); pool_ = []
    x20 = {r["id"]: r for r in rows}; whole = set()
    for rid, _ in todo:
        p = cpath(os.path.join("x24_open", rid + ".npz"))
        if not os.path.exists(p): continue
        r = x20[rid]
        if r["source"] == "fma":
            tid = rid[4:]
            if tid in fmak: left["X20 song with a human key (FMAK)"] += 1; continue
            if names.get(tid, ("", "", ""))[1] in hold_artists: left["by an artist of a validation recording"] += 1; continue
            whole.add(tid)
        z = np.load(p); nf = int(z["L"].shape[0])
        if nf < 2 * SEG: left["shorter than two views"] += 1; continue
        pool_.append({"id": "x20:" + rid, "body": "x20", "path": p, "frames": nf, "licence": r["licence"], "style": r["style"], "source": r["source"]})
    for tid, v in fma.items():
        p = cpath(os.path.join("open", tid + ".npz"))
        if not os.path.exists(p): continue
        if tid in fmak: left["30 s clip with a human key (FMAK)"] += 1; continue
        if v["artist"] in hold_artists: left["by an artist of a validation recording"] += 1; continue
        if tid in whole: left["30 s clip whose whole song is in X20's batch"] += 1; continue
        nf = int(np.load(p)["L"].shape[0])
        if nf < 2 * SEG: left["shorter than two views"] += 1; continue
        pool_.append({"id": "fma:" + tid, "body": "fma", "path": p, "frames": nf, "licence": v["licence"], "style": "Electronic" if "Electronic" in v["tops"] else "other", "source": "fma"})
    for r in pool_: r["held"] = held(r["id"])
    json.dump({"rows": pool_, "left": dict(left)}, open(cpath("x24_pool.json"), "w"))
    for b in ("x20", "fma"):
        for h in (False, True):
            s = [r for r in pool_ if r["body"] == b and r["held"] == h]
            print(f"{b} {'held out' if h else 'pretraining'}: {len(s)} recordings, {sum(r['frames'] for r in s) / 5 / 3600:.1f} hours; licences {dict(collections.Counter(r['licence'] for r in s))}; styles {dict(collections.Counter(r['style'] for r in s).most_common(6))}")
    print("left out:", dict(left))

def load_pool():
    return json.load(open(cpath("x24_pool.json")))["rows"]

# ------------------------------------------------------------------------------------------------ the pretraining
PC_OF_BIN = None
def pcp_matrix():
    """(126, 12) sums a crop's semitone-centre bins into pitch classes in the label frame (C = 0): crop bin 2m is
    pitch class (9 + m) mod 12 at every shift (bin 0 of an unshifted crop is 55 Hz, A)."""
    M = np.zeros((126, 12), np.float32)
    for m in range(63): M[2 * m, (9 + m) % 12] = 1
    return M

DIATONIC = np.zeros((12, 12), np.float32)          # [scale q, pitch class]: the seven notes of q major
for q in range(12):
    for d in (0, 2, 4, 5, 7, 9, 11): DIATONIC[q, (q + d) % 12] = 1

def scale_of(p):
    """(N, 24) probabilities -> (N, 12) scale profile: major q plus its relative minor (minor key q - 3 = q + 9)."""
    import torch
    return p[:, :12] + torch.roll(p[:, 12:], shifts=-9, dims=1)

def turn24(p, r):
    """(N, 24) numpy probabilities in the model's frame -> the music's frame (every key turned up by r)."""
    return np.concatenate([np.roll(p[:, :12], r, axis=1), np.roll(p[:, 12:], r, axis=1)], axis=1)

def main_pretrain(n, threads):
    import copy, torch, torch.nn.functional as Fn, kt_cnn as C
    torch.set_num_threads(threads); torch.manual_seed(1000 + n); rng = np.random.default_rng(1000 + n)
    rows = [r for r in load_pool() if not r["held"]]; X20r = [r for r in rows if r["body"] == "x20"]; FMr = [r for r in rows if r["body"] == "fma"]
    for r in rows: r["L"] = np.load(r["path"])["L"]
    model = C.Net(); teacher = copy.deepcopy(model); teacher.eval()
    for q in teacher.parameters(): q.requires_grad_(False)
    center = torch.zeros(24)
    opt = torch.optim.AdamW(model.parameters(), lr=PRE_LR, weight_decay=PRE_WD)
    lam = lambda s: (s + 1) / WARM if s < WARM else 0.5 * (1 + np.cos(np.pi * (s - WARM) / (PRE_STEPS - WARM)))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lam)
    M = torch.from_numpy(pcp_matrix()); T = torch.from_numpy(DIATONIC)
    counts = np.zeros(12); step = 0; log = []; t_used = 0.0
    ck = cpath(f"x24_pre_{n}.ckpt")
    if os.path.exists(ck):
        st = torch.load(ck, weights_only=False); model.load_state_dict(st["model"]); teacher.load_state_dict(st["teacher"]); center = st["center"]
        opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        counts, step, log, t_used = st["counts"], st["step"], st["log"], st["seconds"]; rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"])
        print(f"[pre {n}] resumed at step {step}", flush=True)
    half = PRE_BATCH // 2; t0 = time.time() - t_used; model.train(); acc = collections.defaultdict(float); na = 0
    def roll_rows(P, k):
        """turn each row of (N, 12) by its own k (a tensor of integers)."""
        idx = (torch.arange(12)[None, :] - k[:, None]) % 12; return P.gather(1, idx)
    while step < PRE_STEPS:
        pick = [X20r[i] for i in rng.integers(0, len(X20r), half)] + [FMr[i] for i in rng.integers(0, len(FMr), half)]
        XA, XA2, XB, sh = [], [], [], []
        for r in pick:
            L = r["L"]; nf = L.shape[0]
            while True:
                ta, tb = int(rng.integers(0, nf - SEG + 1)), int(rng.integers(0, nf - SEG + 1))
                if abs(ta - tb) >= SEG: break
            a = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); a2 = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI))
            if a2 >= a: a2 += 1
            b = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1))
            XA.append(C.crop(L, a)[ta:ta + SEG]); XA2.append(C.crop(L, a2)[ta:ta + SEG]); XB.append(C.crop(L, b)[tb:tb + SEG]); sh.append((a, a2, b))
        X = torch.from_numpy(np.stack(XA + XA2 + XB).astype(np.float32))[:, None]; B = len(pick)
        s3 = torch.tensor(sh, dtype=torch.long).T.reshape(-1)                            # each view's shift, in the order A, A2, B
        logits = model(X); p = Fn.softmax(logits / TAU_S, dim=1); ls = torch.log(scale_of(p).clamp_min(1e-8))
        with torch.no_grad():
            tl = teacher(X); tp = scale_of(Fn.softmax((tl - center) / TAU_T, dim=1)); center = CENTER_M * center + (1 - CENTER_M) * tl.mean(0)
            pcv = torch.expm1(X[:, 0].float()).mean(1) @ M                              # the start: the template's scale, mixed in and faded out
            w = max(0.0, 1.0 - step / BOOT); tp = (1 - w) * tp + w * Fn.one_hot((pcv @ T.T).argmax(1), 12).float()
        # every view learns from the teacher's answer on each other view of its recording, turned by the pitch difference
        l_scale = 0.0; v = lambda i: slice(i * B, (i + 1) * B)
        for i in range(3):
            for j in range(3):
                if i == j: continue
                tgt = roll_rows(tp[v(j)], s3[v(i)] - s3[v(j)]); l_scale = l_scale - (tgt * ls[v(i)]).sum(1).mean() / 6
        # pitch-class energy of each view, the template's scale, and the offset r
        pc = torch.expm1(X[:, 0].float()).mean(1) @ M
        tsc = (pc @ T.T).argmax(1).numpy(); msc = scale_of(p).argmax(1).detach().numpy()
        counts *= R_DECAY ** len(tsc); np.add.at(counts, (tsc - msc) % 12, 1.0); r = int(counts.argmax())
        loss = l_scale; l_mode = l_bal = torch.zeros(())
        mu = p[:, 12:].sum(1).clamp(1e-6, 1 - 1e-6)
        if step >= MODE_FROM:
            q = torch.from_numpy((msc + r) % 12); e_maj = pc.gather(1, q[:, None])[:, 0]; e_min = pc.gather(1, ((q + 9) % 12)[:, None])[:, 0]
            tgt = (e_min > e_maj).float(); l_mode = Fn.binary_cross_entropy(mu, tgt); l_bal = (mu.mean() - 0.5) ** 2
            loss = loss + W_MODE * l_mode + W_BAL * l_bal
        opt.zero_grad(); loss.backward(); opt.step(); sched.step(); step += 1
        with torch.no_grad():
            sd, td = model.state_dict(), teacher.state_dict()
            for k in td:
                if td[k].dtype.is_floating_point: td[k].mul_(EMA).add_((1 - EMA) * sd[k])
                else: td[k].copy_(sd[k])
        acc["scale"] += float(l_scale); acc["mode"] += float(l_mode); acc["bal"] += float(l_bal); acc["minor"] += float(mu.mean()); acc["sharp"] += float(scale_of(p).max(1)[0].mean())
        acc["agree"] += float(((msc[v(0)] - sh_np(s3, v(0))) % 12 == (msc[v(1)] - sh_np(s3, v(1))) % 12).mean()); na += 1
        if step % 100 == 0:
            e = {k: x / na for k, x in acc.items()}; e.update(step=step, r=r, r_share=float(counts.max() / counts.sum()), seconds=time.time() - t0); log.append(e)
            print(f"[pre {n}] step {step} scale {e['scale']:.4f} home {e['mode']:.4f} balance {e['bal']:.4f} minor share {e['minor']:.2f} top scale prob {e['sharp']:.2f} "
                  f"two pitches agree {100 * e['agree']:.0f} % r {r} ({100 * e['r_share']:.0f} %) {e['seconds']:.0f}s", flush=True)
            acc.clear(); na = 0
        if step % CKPT == 0 or step == PRE_STEPS:
            atomic_save({"model": model.state_dict(), "teacher": teacher.state_dict(), "center": center, "opt": opt.state_dict(), "sched": sched.state_dict(), "counts": counts, "step": step,
                         "log": log, "seconds": time.time() - t0, "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state()}, ck)
    model.eval()
    with torch.no_grad(): model.out.weight.div_(TAU_S); model.out.bias.div_(TAU_S)      # the student's sharpening folded in
    atomic_save(model.state_dict(), cpath(f"x24_pre_{n}.pt"))
    json.dump({"steps": step, "seconds": time.time() - t0, "recordings": len(rows), "x20": len(X20r), "fma": len(FMr),
               "hours": sum(r["frames"] for r in rows) / 5 / 3600, "r": int(counts.argmax()), "r_share": float(counts.max() / counts.sum()), "log": log,
               "torch": torch.__version__, "numpy": np.__version__}, open(cpath(f"x24_pre_{n}.json"), "w"))
    print(f"[pre {n}] done", flush=True)

def sh_np(s3, sl): return s3[sl].numpy()

# ------------------------------------------------------------------------------------------------ the check
def main_check(n):
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_three as T3
    torch.set_num_threads(1)
    pre = C.Net(); pre.load_state_dict(torch.load(cpath(f"x24_pre_{n}.pt"))); pre.eval()
    torch.manual_seed(1000 + n); rnd = C.Net(); rnd.eval()
    hold = [r for r in load_pool() if r["held"]]; M = pcp_matrix()
    rng = np.random.default_rng(24); pairs = []
    for r in hold:
        nf = r["frames"]
        for _ in range(4):
            while True:
                ta, tb = int(rng.integers(0, nf - SEG + 1)), int(rng.integers(0, nf - SEG + 1))
                if abs(ta - tb) >= SEG: break
            a, a2, b = (int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)) for _ in range(3))
            pairs.append((r["path"], ta, tb, a, a2, b))
    out = {"held_recordings": len(hold), "pairs": len(pairs)}
    for name, model in (("pretrained", pre), ("random", rnd)):
        same = eqv = 0; diffs = []; cache = {}
        with torch.no_grad():
            for path, ta, tb, a, a2, b in pairs:
                L = cache.get(path)
                if L is None: cache.clear(); L = cache[path] = np.load(path)["L"].astype(np.float32)
                V = np.stack([C.crop(L, a)[ta:ta + SEG], C.crop(L, a2)[ta:ta + SEG], C.crop(L, b)[tb:tb + SEG]])
                p = Fn.softmax(model(torch.from_numpy(V)[:, None]), dim=1)
                sc = scale_of(p).argmax(1).numpy(); same += int((sc[0] - a) % 12 == (sc[2] - b) % 12); eqv += int((sc[0] - a) % 12 == (sc[1] - a2) % 12)
                tsc = ((np.expm1(V).mean(1) @ M) @ DIATONIC.T).argmax(1); diffs += list((tsc - sc) % 12)
        r = collections.Counter(diffs).most_common(1)[0][0]
        out[name] = {"two_places_agree": same / len(pairs), "two_pitches_agree": eqv / len(pairs), "r": int(r), "r_share": collections.Counter(diffs)[r] / len(diffs)}
        # (b) the validation recordings, for reading only
        va = [x for x in KS.with_L(KS.load_real()) if x["group"] % 5 == 0]; y = np.array([int(x["target"].argmax()) for x in va])
        P = turn24(np.exp(C.predict(model, va)), r); k = P.argmax(1)
        out[name].update(validation=len(va), scale=float((T_scale(k) == T_scale(y)).mean()), home=float((k % 12 == y % 12).mean()), key=float((k == y).mean()))
    u = np.array([np.argmax(T3.scores24(x["pb"])) for x in va])
    out["untrained_reader"] = {"scale": float((T_scale(u) == T_scale(y)).mean()), "home": float((u % 12 == y % 12).mean()), "key": float((u == y).mean())}
    a, b = out["pretrained"]["two_places_agree"], out["random"]["two_places_agree"]
    out["learned"] = bool(a >= 0.5 and a - b >= 0.3)
    json.dump(out, open(cpath(f"x24_check_{n}.json"), "w"), indent=1); print(json.dumps(out, indent=1))

def T_scale(k):
    k = np.asarray(k); return np.where(k < 12, k, (k - 12 + 3) % 12)

# ------------------------------------------------------------------------------------------------ the fine-tuning
def run_name(recipe, seed):
    """the fine-tuned files: x24_shipped_<seed> (R runs) and x24_tuned_<seed> (U runs; not x24_pre_<n>, the pretraining's)."""
    return f"x24_shipped_{seed}" if recipe == "shipped" else f"x24_tuned_{seed}"

def main_train(recipe, seed, threads):
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]; tag = run_name(recipe, seed)
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    rng = np.random.default_rng(0)
    pse = [r for r in X4.load_open() if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]   # kt_x4's draw, always seed 0
    for r in pse: r["L"] = np.load(r["path"])["L"]
    if seed == "400": model = C.Net(); torch.manual_seed(400)                # exactly kt_x4.main_cnn's order
    else: torch.manual_seed(ts); model = C.Net(); rng = np.random.default_rng(ns)
    if recipe == "pre": model.load_state_dict(torch.load(cpath(f"x24_pre_{PRE_OF[seed]}.pt")))
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    per_pass = (len(tr) + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    @torch.no_grad()
    def validate():
        model.eval(); hit = 0
        for r, y in zip(va, yv): hit += int(model(torch.from_numpy(C.crop(r["L"]).astype(np.float32))[None, None])[0].argmax()) == y
        model.train(); return hit / len(va)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); ep0 = 0; t_used = 0.0; ck = cpath(tag + ".ckpt")
    if os.path.exists(ck):
        st = torch.load(ck, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        best, ep0, t_used = st["best"], st["epoch"], st["seconds"]; rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"])
        print(f"[{recipe} {seed}] resumed after pass {ep0}", flush=True)
    print(f"[{recipe} {seed}] human-labelled {H}, pseudo-labelled {len(pse)}, validation {len(va)}; training mix {100 * tm:.1f} % minor; {steps} steps", flush=True)
    t0 = time.time() - t_used; model.train()
    for ep in range(ep0 + 1, C.EPOCHS + 1):
        order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = make([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * torch.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = validate()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            print(f"[{recipe} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
        atomic_save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "best": best, "epoch": ep, "seconds": time.time() - t0,
                     "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state()}, ck)
    model.load_state_dict(best[1]); model.eval()
    atomic_save(model.state_dict(), cpath(tag + ".pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "numpy": np.__version__,
               "pretrained_from": f"x24_pre_{PRE_OF[seed]}.pt" if recipe == "pre" else None,
               "pseudo_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in pse)).encode()).hexdigest(),
               "human_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr_real)).encode()).hexdigest()}, open(cpath(tag + ".json"), "w"))

# ------------------------------------------------------------------------------------------------ test features, reading
def main_feats(n):
    import kt_x16; kt_x16.main_feats(n)

def outside(name):
    import kt_x16; return kt_x16.outside(name)

def _read_model(job):
    tag, recipe, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    if tag == "S": flat, lean, T = X10.published(); info = {"lean": lean, "temperature": T}
    else:
        info = json.load(open(cpath(run_name(recipe, seed) + ".json"))); tm = info["train_minor"]
        lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        model = C.Net(); model.load_state_dict(torch.load(cpath(run_name(recipe, seed) + ".pt"))); model.eval(); flat = X4.folded(model)
        va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
        lp = np.array([X10.logp(X4.shipped_scores(C.crop(r["L"].astype(np.float32)), flat)) for r in va]); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
        info.update(lean=lean, temperature=T, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS:
        ids = outside(name)[0]
        out[name] = np.array([X4.shipped_probs(X10.logp(X4.shipped_scores(C.crop(np.load(cpath(os.path.join("feat", i + ".npz")))["L"].astype(np.float32)), flat)), lean, T) for i in ids])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    jobs = [("S", "shipped", None)] + [(t, r, s) for t, r, s in RUNS if os.path.exists(cpath(run_name(r, s) + ".pt"))]; got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(cpath("x24_models.json"), "w"), indent=1)
    for name, _ in SETS:
        ids, labels, y, apple = outside(name); others = [t for t, _, _ in RUNS if t != CAND and t in got]
        head = ["id", "label", "apple"] + [f"S {kt.key_name(k)}" for k in range(24)] + [f"{CAND} {kt.key_name(k)}" for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x24_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for x in got["S"][0][name][i]] + [f"{x:.6f}" for x in got[CAND][0][name][i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x24_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ the tables
def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x24_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x24_clips_{name}.tsv: the clips or labels are not the fixed ones")
    D = {"y": y, "apple": apple, "has": apple >= 0, "P": {}, "top": {}, "conf": {}}
    for t in ("S", CAND):
        P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"][t] = P; D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
    for t, _, _ in RUNS:
        if t != CAND and f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    Ps = D["P"]["S"]; D["unsure"] = (Ps.max(1) < 0.5) & ((Ps[:, :12] + Ps[:, 12:]).max(1) < 0.5)
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x is None or x != x else f"{x:.1f}"

def measures(y, top, conf=None):
    n = len(y); shown = np.ones(n, bool) if conf is None else conf >= 0.5; ok = top == y; ma = y < 12; home = top % 12 == y % 12; m = {}
    m["shown"] = pct(shown.sum(), n); m["right"] = pct(ok[shown].sum(), shown.sum()); m["exact"] = pct(ok.sum(), n); m["home"] = pct(home.sum(), n)
    m["mode_maj"] = pct((ok & ma).sum(), (home & ma).sum()); m["mode_min"] = pct((ok & ~ma).sum(), (home & ~ma).sum()); m["mode_mean"] = (m["mode_maj"] + m["mode_min"]) / 2
    return m

def main_tables():
    import kt_x5 as X5, kt_x19 as X19
    out = []; models = json.load(open(cpath("x24_models.json"))) if os.path.exists(cpath("x24_models.json")) else {}
    Ds = {name: sheet(name) for name, _ in SETS}; tags = ["S"] + [t for t, _, _ in RUNS if all(t in D["top"] for D in Ds.values())]
    R = [t for t in tags if t[0] == "R"]; U = [t for t in tags if t[0] == "U"]
    names = {"S": "Published file (S)", CAND: f"Candidate ({CAND})"}
    def gather(top_of, only=None, unsure=False):
        k, y = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sel = D["has"] & (D["unsure"] if unsure else True); k += list(top_of(D)[sel]); y += list(D["y"][sel])
        return np.array(k), np.array(y)
    readers = [("Apple", lambda D: D["apple"])] + [(t, (lambda D, t=t: D["top"][t])) for t in tags]
    def spread_cols(vals):
        r = [vals[t] for t in R]; u = [vals[t] for t in U]
        return (f" {f1(max(r) - min(r))} |" if len(r) > 1 else " |") + (f" {f1(max(u) - min(u))} |" if len(u) > 1 else " |") + (f" {np.mean(u) - np.mean(r):+.1f} |" if r and u else " |")
    hdr = "| Measure | Apple | S | " + " | ".join(R) + " | " + " | ".join(U) + " | R spread | U spread | U mean minus R mean |\n|---|" + "---:|" * (5 + len(R) + len(U))

    # 1. the part this is aimed at
    out += ["### 1. The part this is aimed at: the home note, every clip given a key", "",
            "Over the clips with an Apple key; every reader's likeliest key. Not sure: the published file shows neither a key nor a home note at 0.5. Wrong answers by kind (kt_x19.kind), per 100 clips.", "", hdr]
    HN = {}
    rowsdef = [("Home note right, pooled", None, False, "home"), ("Home note right, MTG", "mtg", False, "home"), ("Home note right, GiantSteps Key", "gs", False, "home"),
               ("Home note right, GTZAN", "gtzan", False, "home"), ("Home note right, pooled, S not sure", None, True, "home"), ("Home note right, GiantSteps Key, S not sure", "gs", True, "home"),
               ("Scale right, pooled", None, False, "scale"), ("Scale right, pooled, S not sure", None, True, "scale")]
    rowsdef += [(f"Wrong: {X19.KINDS[j]}, per 100, pooled", None, False, j) for j in (1, 2, 3, 4)]
    nclips = {}
    for label, only, uns, what in rowsdef:
        vals = {}
        for nm, f in readers:
            k, y = gather(f, only, uns); nclips[(only, uns)] = len(y)
            vals[nm] = pct((k % 12 == y % 12).sum(), len(y)) if what == "home" else pct((X19.scale(k) == X19.scale(y)).sum(), len(y)) if what == "scale" else pct((X19.kind(k, y) == what).sum(), len(y))
        if label == "Home note right, pooled": HN = vals
        out.append(f"| {label} ({nclips[(only, uns)]:,} clips) | " + " | ".join(f1(vals[t]) for t in ["Apple"] + tags) + " |" + spread_cols(vals))
    out.append("")

    # 2. main
    exact = lambda k, y: k == y
    def pooled(t, sel=None, only=None):
        d, a = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sh = D["has"] & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True)
            d += list((D["top"][t] == D["y"])[sh]); a += list((D["apple"] == D["y"])[sh])
        return X5.compare(d, a)
    out += ["### 2. Main measure: against Apple, on the clips where the reader shows a key", "", X5.HEAD.format(what="Reader, set")]
    for t in ("S", CAND):
        if t not in tags: continue
        for name, title in SETS: out.append(X5.row(f"{names[t]}, {title.split(',')[0]}", pooled(t, only=name)))
        out.append(X5.row(f"**{names[t]}, pooled**", pooled(t)))
        out.append(X5.row(f"{names[t]}, pooled, major-labelled", pooled(t, lambda y: y < 12)))
        out.append(X5.row(f"{names[t]}, pooled, minor-labelled", pooled(t, lambda y: y >= 12)))
    out += ["", "Every run, pooled (R: the shipped recipe retrained here; U: pretrained without labels, then the shipped recipe; 0, 1, 2 the seeds):", "", X5.HEAD.format(what="Run")]
    P = {t: pooled(t) for t in tags}
    for t in tags: out.append(X5.row(t, P[t]))
    out.append("")

    # 3. each set
    PER = (("shown", "A key shown, percent of clips"), ("right", "Shown keys right"), ("exact", "Every clip given a key: key right"), ("home", "Every clip: home note right"),
           ("mode_maj", "Mode right when the home note is right: major-labelled"), ("mode_min", "The same, minor-labelled"), ("mode_mean", "The same, mean of the two"))
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; ms = {t: measures(y, D["top"][t], D["conf"][t]) for t in tags}; ha = D["has"]; ap = measures(y[ha], D["apple"][ha])
        out += [f"### 3. {title}", "", f"Apple gives every clip a key; its column is over the {int(ha.sum()):,} clips it read; the others over every clip of the set.", "", hdr]
        for key, nm in PER:
            vals = {t: ms[t][key] for t in tags}; vals["Apple"] = ap[key] if key not in ("shown", "right") else (100.0 if key == "shown" else ap["exact"])
            out.append(f"| {nm} | " + " | ".join(f1(vals[t]) for t in ["Apple"] + tags) + " |" + spread_cols(vals))
        out.append("")

    # 4. the pretraining and its check
    out += ["### 4. The pretraining and the check fixed before any label was used", "",
            "| Pretraining | Recordings | Hours | Steps | Hours of computing | Offset r (share of votes) | (a) two places agree: pretrained | random network | the same place at two pitches: pretrained | random | Learned, by the rule | (b) validation: scale right | home note right | key right | random: scale | home | key |",
            "|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
    unt = None
    for n in (0, 1, 2):
        pj, cj = cpath(f"x24_pre_{n}.json"), cpath(f"x24_check_{n}.json")
        if not (os.path.exists(pj) and os.path.exists(cj)): continue
        p, c = json.load(open(pj)), json.load(open(cj)); a, b = c["pretrained"], c["random"]; unt = c["untrained_reader"]
        out.append(f"| {n} | {p['recordings']:,} | {p['hours']:.0f} | {p['steps']:,} | {p['seconds'] / 3600:.1f} | {a['r']} ({100 * a['r_share']:.0f} %) | {100 * a['two_places_agree']:.1f} | {100 * b['two_places_agree']:.1f} | "
                   f"{100 * a['two_pitches_agree']:.1f} | {100 * b['two_pitches_agree']:.1f} | {'yes' if c['learned'] else 'no'} | {100 * a['scale']:.1f} | {100 * a['home']:.1f} | {100 * a['key']:.1f} | {100 * b['scale']:.1f} | {100 * b['home']:.1f} | {100 * b['key']:.1f} |")
    if unt: out += ["", f"The untrained three-answer reader on the same validation recordings: scale right {100 * unt['scale']:.1f}, home note {100 * unt['home']:.1f}, key {100 * unt['key']:.1f}."]
    out.append("")

    # 5. trained files
    if models:
        out += ["### 5. The trained files (none committed)", "", "Remade by `python kt_x24.py pretrain <n> --threads 1` (U runs only), then `python kt_x24.py train <recipe> <seed> --threads 1`, and read by `python kt_x24.py read`.", "",
                "| Run | Command | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Bytes | SHA-256 of the file (16-bit numbers, kt_x4.folded's order) |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
        import kt_x10 as X10
        if "S" in models: out.append(f"| S | the published file | | | | {models['S']['lean']:.4f} | {models['S']['temperature']:.4f} | 471,196 | `{X10.MODEL_SHA256}` |")
        for t, r, sd in RUNS:
            if t in models:
                v = models[t]; cmd = (f"`pretrain {PRE_OF[sd]}`, " if r == "pre" else "") + f"`train {r} {sd}`"
                out.append(f"| {t} | {cmd} | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} | {100 * v['validation_exact_as_shipped']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['bytes']:,} | `{v['sha256']}` |")
        out.append("")

    # the verdict
    c = P[CAND] if CAND in P else None
    if c and len(R) == 3 and len(U) == 3:
        ahead = c["diff"] > 0 and c["lo"] > 0; rng_ = lambda v: f"{X5.signed(min(v))} to {X5.signed(max(v))}"
        hU, hR = [HN[t] for t in U], [HN[t] for t in R]; dU, dR = [P[t]["diff"] for t in U], [P[t]["diff"] for t in R]
        gain_h, loss_h = min(hU) > max(hR), max(hU) < min(hR); gain_d, loss_d = min(dU) > max(dR), max(dU) < min(dR)
        out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|",
                f"| Ahead of Apple: {CAND}'s pooled difference above zero, interval excluding zero | {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {'yes' if ahead else 'no'} |",
                f"| The aimed part: home note right, pooled, lowest U above highest R | U {min(hU):.1f} to {max(hU):.1f}; R {min(hR):.1f} to {max(hR):.1f}; Apple {HN['Apple']:.1f} | {'gain' if gain_h else 'loss' if loss_h else 'flat'} |",
                f"| The main difference with Apple: lowest U above highest R | U {rng_(dU)}; R {rng_(dR)} | {'gain' if gain_d else 'loss' if loss_d else 'flat'} |", "",
                f"**Ahead of Apple: {'yes' if ahead else 'no'}. The home note against the shipped recipe: {'a gain' if gain_h else 'a loss' if loss_h else 'flat'}.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X24: the home note from music nobody labelled\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4; th = int(a[a.index("--threads") + 1]) if "--threads" in a else 1
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "pool": main_pool(n)
    elif a[1] == "pretrain": main_pretrain(int(a[2]), th)
    elif a[1] == "check": main_check(int(a[2]))
    elif a[1] == "train": main_train(a[2], a[3], th)
    elif a[1] == "feats": main_feats(n)
    elif a[1] == "read": main_read(n)
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
