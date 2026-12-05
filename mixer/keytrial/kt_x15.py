#!/usr/bin/env python3
"""Key trial X15: the key model weighs the moments of a song, in place of a plain average.

EVALUATION ONLY. Nothing that ships changes: no model file is published, no threshold or setting of the shipped
reader moves. No audio, data set or trained number is committed; the per-clip sheets hold ids, labels and
probabilities only.

  python kt_x15.py feats [--jobs 4]             the model's spectrogram of every clip of the three test sets
  python kt_x15.py train <arm> <seed> [--threads 1]
        arm: base (the shipped recipe, unchanged) or gate (the shipped recipe with the weighing of moments);
        seed: 1, 2 or 3. -> $CACHE/x15_<arm>_<seed>.pt and .json (the validation artists only; no test clip is read)
  python kt_x15.py candidate                    names the candidate from the validation artists only -> x15_candidate.json
  python kt_x15.py score <arm> <seed>           the reader as shipped on the three test sets (refused until the
        candidate is named); `score S 0` reads the published file the same way, for the check of the set-up
  python kt_x15.py look                         what the weights do, on the validation artists' recordings only
  python kt_x15.py report                       every table -> x15_right_moments_results.md (between its marks) and the
                                                candidate's per-clip sheets x15_clips_<set>.tsv
  python kt_x15.py compare                      the candidate's main measure again, from the committed sheets alone

=====================================================================================================================
FIXED ON DEC 5, 2026, BEFORE ANY TEST SCORE OF THIS TRIAL WAS LOOKED AT (committed before the first training ran)
=====================================================================================================================
WHAT THE SHIPPED MODEL DOES. kt_cnn.Net turns the spectrogram into one set of 24 key scores for every moment (one
  moment is 8 frames, 1.6 seconds) and gives the song the plain mean of those sets. Every moment counts the same: a
  bar of drums and one bass note counts as much as a bar of the breakdown's chords.

THE CHANGE (arm `gate`). Each moment also gets one weight between 0 and 1, and the song's scores are the weighted
  mean of the moments' scores:

      weight(t) = 1 / (1 + exp(-(v . h(t) + c)))            h(t): the 48 numbers the model already holds for moment t,
      song score = sum_t weight(t) * score(t) / sum_t weight(t)        the ones its 24 scores are computed from

  v (48 numbers) and c (one number) are learned with everything else, by the same loss, from the same data. The model
  grows from 235,598 numbers to 235,647 (98 bytes more as 16-bit floats). Nothing else in the model changes.

  The principle, and why this form and not another:
  1. The weight is learned, not written by hand. A hand-made measure of "how tonal a frame is" would need a rule and a
     setting of ours, fitted to nothing; the model's own 48 numbers already describe the harmony of the moment, and
     the loss says which moments helped. So the weight is one more reading of those numbers.
  2. The weight lies between 0 and 1 and the weights are divided by their sum. A moment can count for nothing, or
     for one full moment, never for more. Where every moment carries harmony the weights are all near 1 and the
     answer is the plain mean, as shipped; where harmony sounds only in a breakdown, the drum-only moments fall toward
     0 and the breakdown decides. This is why the weight is not a softmax over time (the usual "attention"): a softmax
     can put a whole song on one moment, and one moment is easier to get wrong than many. A missing key is better
     than a wrong one.
  3. One weight for a moment, not one for each key: the question is whether the moment carries harmony at all.
  4. It starts as the shipped model. v and c start at zero, so every weight starts at one half and the first answer
     is the plain mean; the weights move away from it only where the training finds that it helps. The other layers
     start from the same numbers as arm `base` at the same seed (the weight's layer is made last and the random
     state is put back after it), and the two arms see the same clips, snippets and shifts in the same order.
  What plain averaging already does, said plainly: with a plain mean a moment whose scores are flat pulls no key
  ahead, so the model can already let a drum-only moment count for little. What it cannot do is leave such moments out
  of the count: they still dilute the mean, so a song that is mostly drums gets weak scores however clear its
  breakdown is, and in training every moment of a snippet is pushed to name the key, drums included. The weight
  removes both. Whether that matters is what this trial measures.

A LONG SONG. The shipped reader reads a song in stretches of 600 frames (two minutes) and averages the stretches'
  scores by their length. Arm `gate` reads the same stretches; each stretch hands back the sum of its weighted
  scores and the sum of its weights, and the song's scores are the first sums added up, divided by the second sums
  added up. So a moment counts the same whichever stretch it falls in, and a two-minute stretch of drums counts for
  less than a two-minute stretch with chords (with a plain mean of stretch means it would count the same). A last
  stretch shorter than 16 frames is left out unless it is the only one, as shipped. For safety in 32-bit arithmetic
  the number inside the weight is held between -30 and +30 when reading.

THE RECIPE, otherwise unchanged: `kt_x4.py cnn mix`. The same human-labelled recordings (Freesound loops, FMAK
  songs, the Well-Tempered Clavier; artist groups with group % 5 == 0 held out as the validation artists), the same
  2,000 Free Music Archive clips labelled by the untrained reader (drawn with numpy default_rng(0), as shipped), the
  same input, snippets, pitch shifts, 120 passes, optimiser and stopping rule (the pass with the best exact key on
  the validation artists, read whole). train() below is kt_x8.train (arm base) with the model's class as the only
  thing that differs between the arms.
SEEDS. 1, 2 and 3 for each arm, by key trial X8's rule: the training's random draws from numpy default_rng(seed),
  torch.manual_seed(400 + seed) before the model is made. Six trainings, each on one thread.
READING AS SHIPPED, every trained model: its numbers folded and rounded to 16-bit floats (kt_x4.folded; arm gate adds
  v and c at the end), each clip read whole in stretches of 600 frames, no pitch shifts, the minor lean of kt_x4
  (THE LEAN, 55.2 percent minor, against the training mix's minor share), a temperature fitted on the validation
  artists' recordings only, read the same way (kt_x4.temperature). A key is shown when its probability is at least
  0.5. The threshold does not move.
THE CANDIDATE: one trained file of arm `gate`, the seed whose reader, read as shipped, has the highest exact key on
  the validation artists' recordings; a tie goes to the lower seed. `candidate` writes the choice to
  x15_candidate.json, and `score` refuses to read a test set until that file exists. It is one file, so it could
  ship as it is. The three seeds averaged (each seed's 24 probabilities after its own lean and temperature, a key
  shown when the average reaches 0.5) are reported for both arms beside it; they are not candidates.
THE CHECKS OF THE SET-UP. (a) The published file deckie-key-2b4fe8fa.f16, read here, must give letter X4's figures on
  MTG within 0.2: a key shown on 73.1 percent, shown keys right 69.9, every song given a key 60.9. (b) Arm base, seeds
  1 to 3, is key trial X8's arm base, seeds 1 to 3: the SHA-256 of each file is compared with X8's record, and the
  mean of the three on MTG, every song given a key, must lie within one point of the shipped 60.9. If (a) or (b)
  fails, the set-up is not the shipped one; that is reported and nothing below is to be read.

THE MEASURES (MTG: the 1,270 clips with a plain label and an Apple reading, x_clips_mtg_key.tsv; GiantSteps Key:
  604, x_clips_gs_key.tsv, Apple's keys x9_giantsteps_apple.tsv; GTZAN: the 837 clips with a plain label, x9_gtzan.tsv,
  Apple's keys x9_gtzan_apple.tsv; its hip-hop clips are the ids that begin with "hiphop."):
  1. THE MAIN MEASURE, pooled over MTG, GiantSteps Key and GTZAN: on every clip that has an Apple key and where the
     reader shows a key, the share the reader has right minus the share Apple has right on those same clips; the
     paired bootstrap's 95 percent interval (10,000 draws, seed 20261204) and the exact sign test (kt_x5.compare,
     which `kt_x9.py compare` uses); the same on the major-labelled and the minor-labelled clips, and on each set
     alone. AHEAD means the difference is above zero and its interval excludes zero. The verdict is the candidate's.
  2. On each test set and on GTZAN's hip-hop clips alone, every reader: the share of clips shown a key, the shown
     keys right, wrong keys shown for every 100 clips, every clip given its likeliest key (exact, major-labelled,
     minor-labelled), and the mode right when the home note is right (major-labelled, minor-labelled, and the mean of
     the two).
  3. THE SPREAD. Each of those for the three seeds of each arm, with the arm's mean and range (largest minus
     smallest). A difference between the arms is called more than one training's luck only if the mean of arm gate
     minus the mean of arm base is larger in size than the larger of the two ranges (key trial X8's rule).
  Nothing is fitted, tuned or chosen on a test clip. Results are reported whichever way they fall.
A LOOK AT THE WEIGHTS (not a measure; the validation artists' recordings only, no test clip). (i) How the weights are
  spread over those recordings. (ii) Thirty seconds of drums made by rule (a kick, a clap and a hat, no pitched
  part) put in front of thirty seconds of each validation recording: the mean weight on the drum half and on the
  music half, and what the drums in front do to each arm's answer. (iii) The validation recordings longer than two
  minutes read in stretches and read whole: the largest difference in a probability.
NOT DONE IN THIS CYCLE. The Swift reader (LearnedKey.swift) is not changed and no file is exported for it; the reading
  here is the Python reference of that reader's arithmetic with the weight added. What the port needs is written in
  the results.
=====================================================================================================================
ADDED ON DEC 5, 2026, AT 14:55 UTC, BEFORE THE CANDIDATE WAS NAMED AND BEFORE ANY TEST CLIP WAS READ. The machine was
paused during the first trainings and all six were lost unfinished (passes 64 to 72 of 120); they were started again
from nothing with the same seeds, with a save point every fourth pass. While they ran, key trial X19 arrived on main
(x19_three_parts_results.md): over every clip given a key, Apple's lead is mostly the home note, not the mode, and it
sits in the clips the shipped reader is not sure of. The session that wrote this trial's brief asked for one more
measure. It changes no reader, rule, candidate or verdict above.
  4. THE HOME NOTE (X19's measure). Every clip that has an Apple key (2,709: MTG 1,270, GiantSteps Key 603, GTZAN 836)
     given its likeliest key, shown or not: the home note right, pooled and on each set, for every training, both
     averaged readers, the shipped reader and Apple; and the same on the clips where the shipped reader's answer is
     "not sure" (the answer column of x5_same_songs.tsv, x9_gs_key.tsv and x9_gtzan.tsv is "none"). The spread over
     the three seeds of each arm is read by measure 3's rule.
=====================================================================================================================
"""
import os, sys, json, csv, time, hashlib, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

ARMS = ("base", "gate")
SEEDS = (1, 2, 3)
THRESHOLD = 0.5
SETS = (("mtg", "MTG, 1,270"), ("gs", "GiantSteps Key, 604"), ("gtzan", "GTZAN, 837"))
POOLED = ("mtg", "gs", "gtzan")
HIPHOP = "hiphop."
SHIPPED = "deckie-key-2b4fe8fa.f16"
SHIPPED_SHA256 = "2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d"
X4_MTG = (("a key shown, percent of songs", 73.1), ("shown keys right", 69.9), ("every song given a key: exact", 60.9))
X4_TOL, BASE_TOL = 0.2, 1.0
X8_BASE_SHA256 = {1: "83335dd5cd1673987ca081cb46b9dceb2db4ef3cc1f062caeccb64f98b28d616", 2: "980e622db9646391f367d0d85db1d24c01effa82bf06424bb337c812f5cd7ecb",
                  3: "83a2f73e8a6173e7fa8dfb05ed3045a5c52d31a3fa0c63d3130422584fdba85f"}      # x8_made_music_results.md, arm base
GATE_SHAPE = (1, 48, 1, 1)
GATE_CLAMP = 30.0
CANDIDATE = os.path.join(kt.HERE, "x15_candidate.json")
RESULTS = os.path.join(kt.HERE, "x15_right_moments_results.md")
BEGIN, END = "<!-- tables: written by kt_x15.py report; begin -->", "<!-- tables: end -->"

def cache(*p): return os.path.join(kt.CACHE, *p)

# ------------------------------------------------------------------------------------------ the model
def make_model(arm):
    """arm base: kt_cnn.Net, unchanged. arm gate: the same layers, and one weight for every moment (see the top)."""
    import torch, torch.nn as nn, torch.nn.functional as Fn, kt_cnn as C
    if arm == "base": return C.Net()
    class GateNet(C.Net):
        def __init__(self):
            super().__init__()
            state = torch.get_rng_state(); self.gate = nn.Conv2d(48, 1, 1); torch.set_rng_state(state)   # made last; the random state put back
            nn.init.zeros_(self.gate.weight); nn.init.zeros_(self.gate.bias)                            # every weight starts at one half
        def moments(self, x):                      # x: (N, 1, T, 126) -> scores (N, 24, T // 8, 1), weights (N, 1, T // 8, 1)
            x = self.norm(x)
            x = self.drop(Fn.max_pool2d(self.b1(x), 2))
            x = self.drop(Fn.max_pool2d(self.b2(x), 2))
            x = self.drop(Fn.max_pool2d(self.b3(x), 2))
            x = self.drop(self.b4(x))
            h = Fn.elu(self.pbn(self.proj(x)))
            return self.out(h), torch.sigmoid(self.gate(h))
        def forward(self, x):
            z, w = self.moments(x); return (w * z).sum(dim=(2, 3)) / w.sum(dim=(2, 3))    # (N, 24)
    return GateNet()

def flat_of(model, arm):
    """the model's numbers as its file would hold them (16-bit floats): kt_x4.folded, and for arm gate v and c after them."""
    import kt_x4 as X4
    flat = X4.folded(model)
    if arm == "gate": flat = np.concatenate([flat, model.gate.weight.detach().numpy().ravel().astype(np.float16), model.gate.bias.detach().numpy().ravel().astype(np.float16)])
    return flat

def sha(flat): return hashlib.sha256(flat.astype("<f2").tobytes()).hexdigest()

# ------------------------------------------------------------------------------------------ training
def train(arm, seed, threads):
    """kt_x8.train('base', seed) with the model's class chosen by the arm. The validation artists only; no test set."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    if arm not in ARMS or seed not in SEEDS: sys.exit(__doc__)
    torch.set_num_threads(threads)
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    rng = np.random.default_rng(0)
    opened = X4.load_open(with_L=True)
    pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]
    del opened
    rng = np.random.default_rng(seed)
    yv = np.array([int(r["target"].argmax()) for r in va])
    def batch(rows, rng, snip=C.SNIP):
        X = np.zeros((len(rows), 1, snip, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= snip: t0 = int(rng.integers(0, n - snip + 1)); X[i, 0] = L[t0:t0 + snip]
            else: X[i, 0] = np.resize(L, (snip, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    torch.manual_seed(400 + seed); model = make_model(arm)
    tr = list(tr_real) + list(pse)
    print(f"[{arm} {seed}] training clips {len(tr)}: human-labelled {len(tr_real)}, pseudo-labelled {len(pse)}; validation {len(va)}; numbers {sum(p.numel() for p in model.parameters())}", flush=True)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD)
    steps = C.EPOCHS * ((len(tr) + C.BATCH - 1) // C.BATCH); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time(); first = 1; keep = cache(f"x15_{arm}_{seed}.keep")
    if os.path.exists(keep):
        # a save point (added Dec 5, 2026, after the machine was paused mid-training): everything the training's next
        # pass depends on, so a training picked up again gives the numbers an unbroken one would
        k = torch.load(keep, weights_only=False); model.load_state_dict(k["model"]); opt.load_state_dict(k["opt"]); sched.load_state_dict(k["sched"])
        rng.bit_generator.state = k["numpy"]; torch.set_rng_state(k["torch"]); best = k["best"]; first = k["pass"] + 1; t0 = time.time() - k["seconds"]
        print(f"[{arm} {seed}] picked up again after pass {k['pass']}", flush=True)
    for ep in range(first, C.EPOCHS + 1):
        model.train(); order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = batch([tr[i] for i in order[b:b + C.BATCH]], rng)
            loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = float((C.predict(model, va).argmax(1) == yv).mean())
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {k: v.clone() for k, v in model.state_dict().items()}, ep)
            print(f"[{arm} {seed}] pass {ep} real validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "numpy": rng.bit_generator.state, "torch": torch.get_rng_state(),
                        "best": best, "pass": ep, "seconds": time.time() - t0}, keep + ".tmp"); os.replace(keep + ".tmp", keep)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), cache(f"x15_{arm}_{seed}.pt"))
    flat = flat_of(model, arm)
    info = {"arm": arm, "seed": seed, "train": len(tr), "human": len(tr_real), "pseudo": len(pse), "validation": len(va), "stop_pass": best[2],
            "val_exact_as_trained": best[0], "seconds": time.time() - t0, "train_minor": float(np.mean([r["target"][12:].sum() for r in tr])),
            "numbers": int(len(flat)), "sha256": sha(flat), "train_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr)).encode()).hexdigest(),
            "torch": torch.__version__, "numpy": np.__version__, "threads": threads}
    json.dump(info, open(cache(f"x15_{arm}_{seed}.json"), "w"))
    print(f"[{arm} {seed}] stopped at pass {best[2]}; {len(flat)} numbers, SHA-256 {info['sha256']}", flush=True)
    os.remove(keep)

# ------------------------------------------------------------------------------------------ reading as shipped
def gate_scores(L126, flat, stretch_frames=None, want_weights=False):
    """kt_x4.shipped_scores for arm gate: (24,) scores of one spectrogram (frames, 126) from the 16-bit numbers. Each
    stretch gives the sum of its weighted scores and the sum of its weights; the song is the ratio of the totals."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    v = torch.from_numpy(flat.astype(np.float32)); at = 2; layers = []
    for o, i, kh, kw in list(X4.SHAPES) + [GATE_SHAPE]:
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; layers.append((w, b))
    assert at == len(v)
    def stretch(x):
        x = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None, None] * v[0] + v[1]
        for blk in range(4):
            for j in (0, 1):
                w, b = layers[2 * blk + j]; x = Fn.elu(Fn.conv2d(x, w, b, padding=(w.shape[2] // 2, w.shape[3] // 2)))
            if blk < 3: x = Fn.max_pool2d(x, 2)
        h = Fn.elu(Fn.conv2d(x, *layers[8]))
        z = Fn.conv2d(h, *layers[9])[0, :, :, 0].numpy().astype(np.float64)                                          # (24, moments)
        g = torch.sigmoid(Fn.conv2d(h, *layers[10]).clamp(-GATE_CLAMP, GATE_CLAMP))[0, 0, :, 0].numpy().astype(np.float64)   # (moments,)
        return z, g
    n = L126.shape[0]; S = stretch_frames or X4.STRETCH
    if n < 8: return None
    num = np.zeros(24); den = 0.0; a = 0; ws = []
    with torch.no_grad():
        while a < n:
            m = min(S, n - a)
            if m < X4.SHORTEST and a > 0: break
            z, g = stretch(L126[a:a + m]); num += z @ g; den += g.sum(); ws.append(g); a += m
    return (num / den, np.concatenate(ws)) if want_weights else num / den

def scores_of(L126, flat, arm):
    import kt_x4 as X4
    return gate_scores(L126, flat) if arm == "gate" else X4.shipped_scores(L126, flat)

def pinned(name):
    swift = os.path.join(kt.HERE, "..", "..", "core", "Sources", "DeckieCore", "Key", "LearnedKey.swift")
    return float(open(swift).read().split(f"{name} = ")[1].split("\n")[0])

def validation():
    import kt_ship as KS
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]
    return va, np.array([int(r["target"].argmax()) for r in va])

def reader(arm, seed):
    """The trained model as shipped: (flat numbers, lean, temperature, validation exact as shipped, info). Arm S: the
    published file with its pinned lean and temperature."""
    import torch, kt_cnn as C, kt_x4 as X4
    torch.set_num_threads(1)
    if arm == "S":
        raw = open(cache(SHIPPED), "rb").read()
        if hashlib.sha256(raw).hexdigest() != SHIPPED_SHA256: sys.exit("the model's file is not the published one")
        return np.frombuffer(raw, dtype="<f2").copy(), pinned("pinnedMinorLean"), pinned("pinnedTemperature"), float("nan"), {"sha256": SHIPPED_SHA256}
    info = json.load(open(cache(f"x15_{arm}_{seed}.json")))
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]; tm = info["train_minor"]
    lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
    model = make_model(arm); model.load_state_dict(torch.load(cache(f"x15_{arm}_{seed}.pt"))); model.eval(); flat = flat_of(model, arm)
    if sha(flat) != info["sha256"]: sys.exit(f"[{arm} {seed}] the file read is not the one the training wrote")
    va, yv = validation()
    S = np.array([scores_of(C.crop(r["L"].astype(np.float32)), flat, arm) for r in va])
    lp = S - S.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); lp[:, 12:] += lean
    T = X4.temperature(lp, yv, X4.lean_weights(yv, share))
    return flat, lean, T, float((lp.argmax(1) == yv).mean()), info

def main_candidate():
    """The candidate, from the validation artists only (see the top). Refuses to choose again."""
    if os.path.exists(CANDIDATE): sys.exit("the candidate is already named: " + open(CANDIDATE).read())
    got = {}
    for arm in ARMS:
        for seed in SEEDS:
            _, lean, T, v, info = reader(arm, seed); got[f"{arm} {seed}"] = v
            print(f"{arm} seed {seed}: validation exact as shipped {100 * v:.1f} on {info['validation']} recordings (as trained {100 * info['val_exact_as_trained']:.1f}; temperature {T:.3f}; stopped at pass {info['stop_pass']})")
    seed = max(SEEDS, key=lambda s: (got[f"gate {s}"], -s))
    json.dump({"arm": "gate", "seed": seed, "validation_exact_as_shipped": got,
               "rule": "arm gate, the seed with the highest exact key on the validation artists' recordings, read as shipped; a tie goes to the lower seed"},
              open(CANDIDATE, "w"), indent=1)
    print(f"the candidate: arm gate, seed {seed}")

# ------------------------------------------------------------------------------------------ the test sets
def test_clips(name):
    import kt_x8 as X8
    return X8.test_clips(name)

def main_feats(jobs):
    """Only the model's spectrogram (kt_extract.logspec), decoded as kt_extract decodes: kt_x8's step, on this trial's sets."""
    import kt_x8 as X8
    from multiprocessing import Pool
    os.makedirs(cache("feat"), exist_ok=True); todo = {}
    for name, _ in SETS:
        files = X8.clip_paths(name)
        for cid, _, _ in test_clips(name): todo[cid] = files[cid]
    with Pool(jobs) as pool: bad = [x for x in pool.imap_unordered(X8.feat_one, sorted(todo.items()), chunksize=4) if x[1]]
    print(f"clips {len(todo)}, not read {len(bad)} {bad[:3]}")

def main_score(arm, seed):
    import kt_cnn as C, kt_x4 as X4
    if not os.path.exists(CANDIDATE): sys.exit("no test set is read until `candidate` has named the candidate")
    out = cache(f"x15_scored_{arm}_{seed}.npz")
    flat, lean, T, v, info = reader(arm, seed); res = {"lean": lean, "T": T, "val_exact_shipped": v}
    for name, _ in SETS:
        cl = test_clips(name); P = np.zeros((len(cl), 24))
        for i, (cid, _, _) in enumerate(cl):
            L = np.load(cache("feat", cid + ".npz"))["L"].astype(np.float32); P[i] = X4.shipped_probs(scores_of(C.crop(L), flat, arm), lean, T)
        res[name] = P
    np.savez_compressed(out + ".tmp.npz", **res); os.replace(out + ".tmp.npz", out)
    print(f"[{arm} {seed}] scored; temperature {T:.3f}, lean {lean:+.4f}")

# ------------------------------------------------------------------------------------------ a look at the weights
def drums(seconds=30, bpm=125, seed=0):
    """A kick on every beat, a clap on beats two and four, a hat on the off-beats: no pitched part. Mono, 44.1 kHz."""
    sr = 44100; rng = np.random.default_rng(seed); y = np.zeros(seconds * sr, np.float32); beat = 60.0 / bpm
    def put(t0, x):
        a = int(t0 * sr); x = x[:max(0, len(y) - a)]; y[a:a + len(x)] += x.astype(np.float32)
    t = np.arange(int(0.30 * sr)) / sr; kick = np.sin(2 * np.pi * (45 * t + (120 - 45) * 0.03 * (1 - np.exp(-t / 0.03)))) * np.exp(-t / 0.09)
    for k in range(int(seconds / beat)):
        put(k * beat, kick)
        n = rng.standard_normal(int(0.05 * sr)); hat = np.diff(n, prepend=0) * np.exp(-np.arange(len(n)) / (0.012 * sr)) * 0.25; put((k + 0.5) * beat, hat)
        if k % 2 == 1:
            n = rng.standard_normal(int(0.18 * sr)); clap = (n - np.convolve(n, np.ones(40) / 40, "same")) * np.exp(-np.arange(len(n)) / (0.05 * sr)) * 0.5; put(k * beat, clap)
    return y

def _look_one(item):
    """One validation recording: its spectrogram with thirty seconds of drums in front (equal loudness), and alone."""
    sid, path = item
    import soundfile as sf, librosa, kt_extract as KE
    y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
    if sr != 44100: y = librosa.resample(y, orig_sr=sr, target_sr=44100, res_type="soxr_hq")
    n = 30 * 44100; y = np.tile(y, int(np.ceil(n / len(y))))[:n]; d = drums(); rms = lambda x: float(np.sqrt(np.mean(x ** 2)) + 1e-9)
    d = d * (rms(y) / rms(d))
    cut = lambda x: KE.logspec(x)[:, KE.BASE:KE.BASE + KE.NB_MODEL].astype(np.float32)
    return sid, cut(y), cut(np.concatenate([d, y]))

def main_look(jobs=4):
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4
    from multiprocessing import Pool
    seed = json.load(open(CANDIDATE))["seed"]; va, yv = validation(); R = {arm: reader(arm, seed) for arm in ARMS}
    out = {"seed": seed, "recordings": len(va)}
    # (i) the weights over the validation recordings
    W = [gate_scores(C.crop(r["L"].astype(np.float32)), R["gate"][0], want_weights=True)[1] for r in va]; allw = np.concatenate(W)
    out["weights"] = {"moments": int(len(allw)), "mean": float(allw.mean()), "under_0.1": float((allw < 0.1).mean()), "under_0.5": float((allw < 0.5).mean()),
                      "over_0.9": float((allw > 0.9).mean()), "percentiles_5_25_50_75_95": [float(x) for x in np.percentile(allw, [5, 25, 50, 75, 95])],
                      "smallest_share_of_a_recording_that_holds_half_its_weight": float(np.median([_half(w) for w in W]))}
    # (ii) drums in front
    use = {**KS.fsl_usable(), **KS.fmak_usable(), **KS.wtc_usable()}
    items = [(r["id"], use[r["id"]].get("path") or os.path.join(KS.FSL, "audio", r["id"] + ".wav")) for r in va]
    with Pool(jobs) as pool: got = {sid: (a, b) for sid, a, b in pool.map(_look_one, items, chunksize=4)}
    rows = {arm: [] for arm in ARMS}; wd, wm = [], []
    for r, y in zip(va, yv):
        alone, spliced = got[r["id"]]
        for arm in ARMS:
            flat, lean, T, _, _ = R[arm]
            pa = X4.shipped_probs(scores_of(alone, flat, arm), lean, T); ps = X4.shipped_probs(scores_of(spliced, flat, arm), lean, T)
            rows[arm].append((pa.argmax() == y, pa.max() >= THRESHOLD, pa[y], ps.argmax() == y, ps.max() >= THRESHOLD, ps[y], ps.argmax() == pa.argmax()))
        w = gate_scores(spliced, R["gate"][0], want_weights=True)[1]; half = len(w) // 2; wd.append(w[:half - 1].mean()); wm.append(w[half + 1:].mean())
    wd, wm = np.array(wd), np.array(wm)
    out["drums"] = {"weight_on_drum_half": float(wd.mean()), "weight_on_music_half": float(wm.mean()), "recordings_where_music_weighs_more": float((wm > wd).mean())}
    for arm in ARMS:
        a = np.array(rows[arm], dtype=float)
        out["drums"][arm] = {"alone_exact": float(a[:, 0].mean()), "alone_shown": float(a[:, 1].mean()), "alone_p_label": float(a[:, 2].mean()),
                             "with_drums_exact": float(a[:, 3].mean()), "with_drums_shown": float(a[:, 4].mean()), "with_drums_p_label": float(a[:, 5].mean()),
                             "same_key_as_alone": float(a[:, 6].mean())}
    # (iii) long recordings: read in stretches against read whole
    long = [r for r in va if r["L"].shape[0] > X4.STRETCH + X4.SHORTEST]; d = {arm: [] for arm in ARMS}; same = {arm: 0 for arm in ARMS}
    for r in long:
        L = C.crop(r["L"].astype(np.float32))
        for arm in ARMS:
            flat, lean, T, _, _ = R[arm]
            if arm == "gate": whole = gate_scores(L, flat, stretch_frames=10 ** 9)
            else:
                keep = X4.STRETCH; X4.STRETCH = 10 ** 9
                try: whole = X4.shipped_scores(L, flat)
                finally: X4.STRETCH = keep
            p1 = X4.shipped_probs(scores_of(L, flat, arm), lean, T); p2 = X4.shipped_probs(whole, lean, T)
            d[arm].append(float(np.abs(p1 - p2).max())); same[arm] += int(p1.argmax() == p2.argmax() and (p1.max() >= THRESHOLD) == (p2.max() >= THRESHOLD))
    out["long"] = {"recordings": len(long), "longest_minutes": float(max([r["L"].shape[0] for r in long] or [0]) / 300),
                   **{arm: {"largest_difference": float(max(d[arm] or [0])), "median_difference": float(np.median(d[arm] or [0])), "same_answer": same[arm]} for arm in ARMS}}
    json.dump(out, open(cache("x15_look.json"), "w"), indent=1); print(json.dumps(out, indent=1))

def _half(w):
    """the smallest share of a recording's moments that holds half of its total weight (0.5 for equal weights)."""
    s = np.sort(w)[::-1]; return float((np.searchsorted(np.cumsum(s), 0.5 * s.sum()) + 1) / len(s))

# ------------------------------------------------------------------------------------------ measures
def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.1f}"

def figures(P, y):
    """measure 2 on one set of clips: P (N, 24) probabilities, y (N,) labels."""
    k = P.argmax(1); ok = k == y; home = k % 12 == y % 12; ma = y < 12; s = P.max(1) >= THRESHOLD
    mh = lambda m: pct((ok & m).sum(), (home & m).sum())
    return {"n": len(y), "shown": pct(s.sum(), len(y)), "shown_right": pct(ok[s].sum(), s.sum()), "wrong_shown": pct((s & ~ok).sum(), len(y)),
            "exact": pct(ok.sum(), len(y)), "major": pct(ok[ma].sum(), ma.sum()), "minor": pct(ok[~ma].sum(), (~ma).sum()),
            "mh_major": mh(ma), "mh_minor": mh(~ma), "mh_mean": (mh(ma) + mh(~ma)) / 2}

FIG = (("shown", "key shown, percent of clips"), ("shown_right", "shown keys right"), ("wrong_shown", "wrong keys shown for every 100 clips"),
       ("exact", "every clip given a key: exact"), ("major", "the same, major-labelled"), ("minor", "the same, minor-labelled"),
       ("mh_major", "mode right when the home note is right: major-labelled"), ("mh_minor", "the same: minor-labelled"), ("mh_mean", "the same: mean of the two"))

def loaded(arm, seed):
    p = cache(f"x15_scored_{arm}_{seed}.npz")
    return dict(np.load(p)) if os.path.exists(p) else None

def pooled(R, y, apple, sets=POOLED):
    """measure 1's clips: reader right, Apple right, labels, and the share of clips with an Apple key that are shown."""
    d, a, lab, n_apple = [], [], [], 0
    for n in sets:
        P = R[n]; k = P.argmax(1); s = (P.max(1) >= THRESHOLD) & (apple[n] >= 0)
        d += list((k == y[n])[s]); a += list((apple[n] == y[n])[s]); lab += list(y[n][s]); n_apple += int((apple[n] >= 0).sum())
    return np.array(d), np.array(a), np.array(lab), pct(len(d), n_apple)

def labels_and_apple():
    y = {n: np.array([c[1] for c in test_clips(n)]) for n, _ in SETS}
    apple = {n: np.array([-1 if c[2] is None else c[2] for c in test_clips(n)]) for n, _ in SETS}
    return y, apple

def shipped_answers():
    """{set: (the shipped reader is not sure, its likeliest key)} per clip of test_clips, from the Swift reader's sheets."""
    out = {}
    for n, f in (("mtg", "x5_same_songs.tsv"), ("gs", "x9_gs_key.tsv"), ("gtzan", "x9_gtzan.tsv")):
        rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t")}
        out[n] = (np.array([rows[c[0]]["answer"] == "none" for c in test_clips(n)]), np.array([kt.key_of(rows[c[0]]["top_key"]) for c in test_clips(n)]))
    return out

def write_sheets(P):
    names = [kt.key_name(k) for k in range(24)]
    for name, _ in SETS:
        with open(os.path.join(kt.HERE, f"x15_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["id", "label"] + names)
            for (cid, lab, _), p in zip(test_clips(name), P[name]): w.writerow([cid, kt.key_name(lab)] + [f"{x:.6f}" for x in p])

def read_sheets():
    out = {}
    for name, _ in SETS:
        rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x15_clips_{name}.tsv")), delimiter="\t"))
        if [r["id"] for r in rows] != [c[0] for c in test_clips(name)]: sys.exit(f"x15_clips_{name}.tsv: the clips are not the set's, in order")
        out[name] = np.array([[float(r[kt.key_name(k)]) for k in range(24)] for r in rows])
    return out

def main_compare():
    """The candidate's main measure from the committed sheets alone (no audio, no model)."""
    import kt_x5 as X5
    y, apple = labels_and_apple(); P = read_sheets(); d, a, lab, sh = pooled(P, y, apple)
    print(X5.HEAD.format(what="The candidate, on the clips where it shows a key"))
    print(X5.row(f"MTG, GiantSteps Key and GTZAN together: {sh:.1f} percent shown", X5.compare(d, a)))
    print(X5.row("major-labelled", X5.compare(d[lab < 12], a[lab < 12]))); print(X5.row("minor-labelled", X5.compare(d[lab >= 12], a[lab >= 12])))
    for n, title in SETS:
        dd, aa, _, s1 = pooled(P, y, apple, (n,)); print(X5.row(f"{title.split(',')[0]}: {s1:.1f} percent shown", X5.compare(dd, aa)))

# ------------------------------------------------------------------------------------------ the report
def main_report():
    import kt_x5 as X5
    cand = json.load(open(CANDIDATE)); cs = cand["seed"]; y, apple = labels_and_apple()
    runs = {(arm, s): loaded(arm, s) for arm in ARMS for s in SEEDS}; S = loaded("S", 0)
    if any(v is None for v in runs.values()): sys.exit("not every run is scored")
    avg = {arm: {n: np.mean([runs[(arm, s)][n] for s in SEEDS], axis=0) for n, _ in SETS} for arm in ARMS}
    info = {k: json.load(open(cache(f"x15_{k[0]}_{k[1]}.json"))) for k in runs}
    label = lambda arm, s: f"{'the weighing' if arm == 'gate' else 'the shipped recipe'}, seed {s}" + (" (THE CANDIDATE)" if (arm, s) == ("gate", cs) else "")
    readers = ([("the published file, read here", S)] if S is not None else []) + [(label(arm, s), runs[(arm, s)]) for arm in ARMS for s in SEEDS] + \
              [("the shipped recipe, three seeds averaged", avg["base"]), ("the weighing, three seeds averaged", avg["gate"])]
    out = [BEGIN, ""]
    # the checks of the set-up
    out += ["### The checks of the set-up", ""]; ok_a = None
    if S is not None:
        f = figures(S["mtg"], y["mtg"]); got = (f["shown"], f["shown_right"], f["exact"]); ok_a = all(abs(g - w) <= X4_TOL for g, (_, w) in zip(got, X4_MTG))
        out += ["(a) The published file read here, on the 1,270 MTG clips:", "", "| | Letter X4 | Read here | Difference |", "|---|---:|---:|---:|"]
        out += [f"| {nm} | {w:.1f} | {g:.2f} | {g - w:+.2f} |" for g, (nm, w) in zip(got, X4_MTG)]
        out += ["", ("Every figure is within 0.2: the clips, the decoding and the reading are the shipped ones." if ok_a else "A FIGURE IS MORE THAN 0.2 AWAY: THE SET-UP IS NOT THE SHIPPED ONE, AND NOTHING BELOW IS TO BE READ."), ""]
    else: out += ["(a) The published file was not read here (see \"What I could not verify\").", ""]
    same = {s: info[("base", s)]["sha256"] == X8_BASE_SHA256[s] for s in SEEDS}; be = [figures(runs[("base", s)]["mtg"], y["mtg"])["exact"] for s in SEEDS]
    ok_b = abs(np.mean(be) - X4_MTG[2][1]) <= BASE_TOL
    out += ["(b) The shipped recipe retrained here, seeds 1 to 3, against key trial X8's record of the same three trainings: the file's SHA-256 is "
            + ", ".join(f"seed {s} {'the same' if same[s] else 'different'}" for s in SEEDS) + f". On MTG, every song given a key: {', '.join(f'{v:.1f}' for v in be)}; mean {np.mean(be):.1f} "
            f"against the shipped 60.9 (X8's three: 62.0, 59.8, 59.7): " + ("within one point." if ok_b else "MORE THAN ONE POINT AWAY: THE SET-UP IS NOT THE SHIPPED ONE, AND NOTHING BELOW IS TO BE READ."), ""]
    # the candidate
    v = cand["validation_exact_as_shipped"]
    out += ["### The candidate", "", f"Named from the validation artists' recordings only ({info[('gate', cs)]['validation']}), before any test set was read: the weighing, seed {cs}. "
            "Exact key there, read as shipped: the weighing " + ", ".join(f"seed {s} {100 * v[f'gate {s}']:.1f}" for s in SEEDS) + "; the shipped recipe " + ", ".join(f"seed {s} {100 * v[f'base {s}']:.1f}" for s in SEEDS) + ".", ""]
    # 1. the main measure
    n_apple = sum(int((apple[n] >= 0).sum()) for n in POOLED); keep = {}
    out += [f"### 1. The main measure: MTG, GiantSteps Key and GTZAN together ({n_apple:,} clips with an Apple key)", "",
            "The shipped reader on these clips (letter X9, the Swift reader): 2,016 shown, 72.8 percent right against Apple's 74.3, difference -1.5 points (interval -3.3 to +0.3).", "",
            X5.HEAD.format(what="Reader, on the clips where it shows a key").replace("Deckie", "Reader")]
    for nm, R in readers:
        d, a, lab, sh = pooled(R, y, apple); c = X5.compare(d, a); keep[nm] = (c, X5.compare(d[lab < 12], a[lab < 12]), X5.compare(d[lab >= 12], a[lab >= 12]), sh)
        out.append(X5.row(f"{nm}: {sh:.1f} percent shown", c))
    out += ["", "By the label's mode, and each set alone (reader minus Apple on the clips the reader shows, points, with the interval and the number of clips):", "",
            "| Reader | Major-labelled | Minor-labelled | MTG | GiantSteps Key | GTZAN |", "|---|---:|---:|---:|---:|---:|"]
    cell = lambda c: f"{X5.signed(c['diff'])} ({X5.signed(c['lo'])} to {X5.signed(c['hi'])}), {c['n']:,}"
    for nm, R in readers:
        per = [X5.compare(*pooled(R, y, apple, (n,))[:2]) for n in POOLED]
        out.append(f"| {nm} | {cell(keep[nm][1])} | {cell(keep[nm][2])} | " + " | ".join(cell(c) for c in per) + " |")
    cc = keep[label("gate", cs)][0]; ahead = cc["diff"] > 0 and cc["lo"] > 0
    out += ["", f"**The verdict, by the rule fixed before scoring.** The candidate is {'AHEAD of' if ahead else 'NOT ahead of'} Apple: {X5.signed(cc['diff'])} points "
            f"(interval {X5.signed(cc['lo'])} to {X5.signed(cc['hi'])}) on {cc['n']:,} shown clips; only the candidate right on {cc['only_d']}, only Apple right on {cc['only_a']}, sign test p = {X5.p_text(cc['p'])}.", ""]
    # 3. the spread
    def spread_rows(title, value):
        b = [value(runs[("base", s)]) for s in SEEDS]; g = [value(runs[("gate", s)]) for s in SEEDS]
        gain = np.mean(g) - np.mean(b); rng_ = max(max(b) - min(b), max(g) - min(g))
        return (f"| {title} | " + " | ".join(f1(x) for x in b) + f" | {np.mean(b):.1f} | {max(b) - min(b):.1f} | " + " | ".join(f1(x) for x in g) +
                f" | {np.mean(g):.1f} | {max(g) - min(g):.1f} | {X5.signed(gain)} | {'yes' if abs(gain) > rng_ else 'no'} |"), gain, rng_
    SPREAD_HEAD = ["| Measure | Shipped recipe: seed 1 | seed 2 | seed 3 | mean | range | Weighing: seed 1 | seed 2 | seed 3 | mean | range | Weighing minus shipped recipe | More than one training's luck |",
                   "|---|" + "---:|" * 11 + "---|"]
    sp = ["### 3. The spread: three trainings of each recipe", "", "**The main measure** (reader minus Apple, points, on the clips each reader shows)", ""] + SPREAD_HEAD
    def pd(R, part=None, sets=POOLED):
        d, a, lab, sh = pooled(R, y, apple, sets)
        if part == "shown": return sh
        m = np.ones(len(d), bool) if part is None else (lab < 12 if part == "major" else lab >= 12); return X5.compare(d[m], a[m])["diff"]
    main_gain = None
    for title, fn in (("pooled", lambda R: pd(R)), ("pooled, major-labelled", lambda R: pd(R, "major")), ("pooled, minor-labelled", lambda R: pd(R, "minor")),
                      ("MTG", lambda R: pd(R, None, ("mtg",))), ("GiantSteps Key", lambda R: pd(R, None, ("gs",))), ("GTZAN", lambda R: pd(R, None, ("gtzan",))),
                      ("pooled: clips shown, percent of those with an Apple key", lambda R: pd(R, "shown"))):
        row, gain, rng_ = spread_rows(title, fn); sp.append(row)
        if title == "pooled": main_gain = (gain, rng_)
    sp += ["", "\"More than one training's luck\": the difference of the means is larger in size than the larger of the two ranges (the rule fixed before scoring).", ""]
    # 2. each set
    hip = np.array([c[0].startswith(HIPHOP) for c in test_clips("gtzan")])
    parts = [(title, n, np.ones(len(y[n]), bool)) for n, title in SETS] + [(f"GTZAN, hip-hop alone, {int(hip.sum())}", "gtzan", hip)]
    out += ["### 2. Each test set, every reader", ""]
    for title, n, m in parts:
        out += [f"**{title}**", "", "| Reader | " + " | ".join(t.capitalize() if i == 0 else t for i, (_, t) in enumerate(FIG)) + " |", "|---|" + "---:|" * len(FIG)]
        if n in apple and (apple[n] >= 0).any():
            am = m & (apple[n] >= 0); ak, yy = apple[n][am], y[n][am]; ok = ak == yy; home = ak % 12 == yy % 12; ma = yy < 12; mh = lambda q: pct((ok & q).sum(), (home & q).sum())
            out.append(f"| Apple (every clip given a key; {int(am.sum())} clips) | 100.0 | {pct(ok.sum(), len(ok)):.1f} | {pct((~ok).sum(), len(ok)):.1f} | {pct(ok.sum(), len(ok)):.1f} | {f1(pct(ok[ma].sum(), ma.sum()))} | "
                       f"{f1(pct(ok[~ma].sum(), (~ma).sum()))} | {f1(mh(ma))} | {f1(mh(~ma))} | {f1((mh(ma) + mh(~ma)) / 2)} |")
        for nm, R in readers:
            f = figures(R[n][m], y[n][m]); out.append(f"| {nm} | " + " | ".join(f1(f[k]) for k, _ in FIG) + " |")
        out.append("")
    out += sp
    for title, n, m in parts:
        out += [f"**{title}**", ""] + SPREAD_HEAD
        for k, t in FIG: out.append(spread_rows(t, lambda R, k=k: figures(R[n][m], y[n][m])[k])[0])
        out.append("")
    # 4. the home note (added; see the top)
    unsure = shipped_answers(); hm = lambda k, yy: k % 12 == yy % 12
    cols = [("every clip given a key: all " + f"{sum(int((apple[n] >= 0).sum()) for n in POOLED):,}", POOLED, False)] + [(f"{t.split(',')[0]}, {int((apple[n] >= 0).sum()):,}", (n,), False) for n, t in SETS] + \
           [("the shipped reader not sure: all " + f"{sum(int(((apple[n] >= 0) & unsure[n][0]).sum()) for n in POOLED):,}", POOLED, True)] + [(f"not sure: {t.split(',')[0]}, {int(((apple[n] >= 0) & unsure[n][0]).sum()):,}", (n,), True) for n, t in SETS]
    def home_right(key_of_set, sets, only_unsure):
        ok = []
        for n in sets:
            m = (apple[n] >= 0) & (unsure[n][0] if only_unsure else True); ok += list(hm(key_of_set(n), y[n])[m])
        return pct(sum(ok), len(ok))
    out += ["### 4. The home note right (key trial X19's measure, added before the candidate was named and before any test clip was read)", "",
            "Every clip that has an Apple key, given its likeliest key, shown or not. \"Not sure\": the clips where the shipped reader (the Swift reader's sheets of letters X5 and X9) answers neither a key nor a home note.", "",
            "| Reader | " + " | ".join(c[0][0].upper() + c[0][1:] for c in cols) + " |", "|---|" + "---:|" * len(cols),
            "| Apple | " + " | ".join(f1(home_right(lambda n: apple[n], st, u)) for _, st, u in cols) + " |",
            "| the shipped reader (the Swift reader's sheets) | " + " | ".join(f1(home_right(lambda n: unsure[n][1], st, u)) for _, st, u in cols) + " |"]
    for nm, R in readers: out.append(f"| {nm} | " + " | ".join(f1(home_right(lambda n: R[n].argmax(1), st, u)) for _, st, u in cols) + " |")
    out += ["", "The spread:", ""] + SPREAD_HEAD
    for title, st, u in cols: out.append(spread_rows("home note right, " + title, lambda R, st=st, u=u: home_right(lambda n: R[n].argmax(1), st, u))[0])
    out.append("")
    # the look
    p = cache("x15_look.json")
    if os.path.exists(p):
        L = json.load(open(p)); w = L["weights"]; d = L["drums"]; lg = L["long"]
        out += ["### A look at the weights (not a measure; the validation artists' recordings only)", "",
                f"The candidate's weights over the {L['recordings']} validation recordings ({w['moments']:,} moments): mean {w['mean']:.2f}; "
                f"5th, 25th, 50th, 75th and 95th percentiles {', '.join(f'{x:.2f}' for x in w['percentiles_5_25_50_75_95'])}; under 0.1 on {100 * w['under_0.1']:.1f} percent of moments, "
                f"under 0.5 on {100 * w['under_0.5']:.1f}, over 0.9 on {100 * w['over_0.9']:.1f}. In the median recording, half of the weight lies on the heaviest "
                f"{100 * w['smallest_share_of_a_recording_that_holds_half_its_weight']:.0f} percent of its moments (50 percent would be a plain mean).", "",
                f"Thirty seconds of made drums in front of thirty seconds of each recording, equally loud: the mean weight is {d['weight_on_drum_half']:.2f} on the drum half and "
                f"{d['weight_on_music_half']:.2f} on the music half; the music half weighs more on {100 * d['recordings_where_music_weighs_more']:.0f} percent of recordings.", "",
                "| Reader (seed " + str(L["seed"]) + ") | Music alone: exact | key shown | probability of the labelled key | Drums in front: exact | key shown | probability of the labelled key | Same likeliest key as alone |", "|---|" + "---:|" * 7]
        for arm in ARMS:
            a = d[arm]; out.append(f"| {'the weighing (the candidate)' if arm == 'gate' else 'the shipped recipe'} | " + " | ".join(f"{100 * a[k]:.1f}" for k in
                                   ("alone_exact", "alone_shown", "alone_p_label", "with_drums_exact", "with_drums_shown", "with_drums_p_label", "same_key_as_alone")) + " |")
        out += ["", f"Long recordings ({lg['recordings']} validation recordings longer than two minutes, the longest {lg['longest_minutes']:.1f} minutes), read in two-minute stretches against read whole: "
                + "; ".join(f"{'the weighing' if arm == 'gate' else 'the shipped recipe'}: largest difference in any probability {lg[arm]['largest_difference']:.3f} (median {lg[arm]['median_difference']:.3f}), "
                            f"the same answer on {lg[arm]['same_answer']} of {lg['recordings']}" for arm in ARMS) + ".", ""]
    # the trained files
    out += ["### The trained files (none published, none committed)", "",
            "| Recipe | Seed | Training clips (human, pseudo) | Numbers | Stopping pass | Validation exact as trained | as shipped | Temperature | Lean | SHA-256 of the 16-bit numbers | Remade by |", "|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|"]
    for (arm, s), R in runs.items():
        i = info[(arm, s)]
        out.append(f"| {'the weighing' if arm == 'gate' else 'the shipped recipe'} | {s} | {i['train']} ({i['human']}, {i['pseudo']}) | {i['numbers']:,} | {i['stop_pass']} | {100 * i['val_exact_as_trained']:.1f} | "
                   f"{100 * float(R['val_exact_shipped']):.1f} | {float(R['T']):.3f} | {float(R['lean']):+.4f} | `{i['sha256']}` | `python kt_x15.py train {arm} {s} --threads {i['threads']}` |")
    i0 = info[("gate", cs)]
    out += ["", f"Every training: torch {i0['torch']}, numpy {i0['numpy']}, one thread; the seed is the command's last number (numpy default_rng(seed), torch.manual_seed(400 + seed)). "
            f"The training list is the same for all six (SHA-256 of its sorted ids `{i0['train_ids_sha256']}`: " + ("the same in every run" if len({v['train_ids_sha256'] for v in info.values()}) == 1 else "NOT the same in every run") + ").", ""]
    # cost
    tm = timing(cs)
    out += ["### What the weighing costs", "", "| Reader | Numbers | Bytes as 16-bit floats | Python here, one thread, a two-minute clip, seconds |", "|---|---:|---:|---:|",
            f"| the shipped recipe | {info[('base', cs)]['numbers']:,} | {2 * info[('base', cs)]['numbers']:,} | {tm['base']:.2f} |", f"| the weighing | {i0['numbers']:,} | {2 * i0['numbers']:,} | {tm['gate']:.2f} |", ""]
    write_sheets(runs[("gate", cs)]); back = read_sheets(); dd = sum(int(((back[n].argmax(1) != runs[("gate", cs)][n].argmax(1)) | ((back[n].max(1) >= THRESHOLD) != (runs[("gate", cs)][n].max(1) >= THRESHOLD))).sum()) for n, _ in SETS)
    out += [f"The sheets `x15_clips_mtg.tsv`, `x15_clips_gs.tsv` and `x15_clips_gtzan.tsv` hold the candidate's 24 probabilities for every clip to six decimals; read back from them, the likeliest key or the shown-or-not differs from the full numbers on {dd} clips. "
            "`python kt_x15.py compare` remakes the candidate's main measure from them without audio or a model.", "", END]
    head = "# Key trial X15: the key model weighs the moments of a song\n\n"
    text = open(RESULTS).read() if os.path.exists(RESULTS) else head + BEGIN + "\n" + END + "\n"
    a, b = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a] + "\n".join(out) + text[b:]); print("\n".join(out))
    if ok_a is False or not ok_b: sys.exit(1)

def timing(seed):
    """Python reading time of one two-minute clip (600 frames) on one thread, each arm."""
    import torch, kt_cnn as C, kt_x4 as X4
    torch.set_num_threads(1); L = np.random.default_rng(0).standard_normal((600, C.NB_MODEL)).astype(np.float32); out = {}
    for arm in ARMS:
        model = make_model(arm); model.load_state_dict(torch.load(cache(f"x15_{arm}_{seed}.pt"))); model.eval(); flat = flat_of(model, arm)
        scores_of(L, flat, arm); t = time.time()
        for _ in range(5): scores_of(L, flat, arm)
        out[arm] = (time.time() - t) / 5
    return out

if __name__ == "__main__":
    a = sys.argv; opt = lambda name, d: int(a[a.index(name) + 1]) if name in a else d
    if len(a) >= 2 and a[1] == "feats": main_feats(opt("--jobs", 4))
    elif len(a) >= 4 and a[1] == "train": train(a[2], int(a[3]), opt("--threads", 1))
    elif len(a) == 2 and a[1] == "candidate": main_candidate()
    elif len(a) == 4 and a[1] == "score": main_score(a[2], int(a[3]))
    elif len(a) >= 2 and a[1] == "look": main_look(opt("--jobs", 4))
    elif len(a) == 2 and a[1] == "report": main_report()
    elif len(a) == 2 and a[1] == "compare": main_compare()
    else: sys.exit(__doc__)
