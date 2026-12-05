#!/usr/bin/env python3
"""Key trial X14: the drums taken out before the key model listens.

  python kt_x14.py made                    the separation on a made-up mix of held notes and drums (no recording), and
                                           the check that this file reads a one-layer model exactly as kt_x4.py does
  python kt_x14.py feats [--jobs 4]        spectrograms of the three test sets -> $CACHE/feat/<id>.npz
  python kt_x14.py sustain [--jobs 2]      the sustained part of every training and validation recording at each of the
                                           twelve pitch shifts -> $CACHE/x14_sus/<id>.npy (16 bits, about 2.4 GB), so
                                           that the trainings share one copy on disk instead of each holding its own
  python kt_x14.py train <recipe> <seed> [--threads 1]    recipe "shipped" (kt_x4.py cnn mix, unchanged) or "sustained"
                                           (below); seed 400, 1 or 2 -> $CACHE/x14_<recipe>_<seed>.pt and .json
  python kt_x14.py read [--jobs 4]         every trained model and the published file, read as shipped, on the
                                           validation recordings and the three test sets -> x14_clips_mtg.tsv,
                                           x14_clips_gs.tsv, x14_clips_gtzan.tsv, x14_runs.tsv
  python kt_x14.py tables                  every table, from those sheets alone -> x14_drums_out_results.md
  python kt_x14.py cost                    what the separation adds in reading time (a plain C loop, and Python)

EVALUATION ONLY. No audio, data set or trained number is written into the repository and no model file is published.
The sheets hold clip ids, labels, Apple's keys and the readers' probabilities.

FIXED BEFORE ANY TEST SCORE WAS LOOKED AT (Dec 5, 2026). Nothing below is fitted, tuned or chosen on the test sets
(MTG, GiantSteps Key, GTZAN). The separation's two lengths come from the reasons given beside them; every other
setting is the shipped recipe's. The stopping pass and the temperature come from the shipped recipe's validation
recordings, as in letter X4. The separation was tried once on a made-up mix (`made`) before this was written.

THE QUESTION. The shipped model and Apple's reader find the home note about equally often; Apple is better at the
mode on minor-labelled songs. Apple's reader very likely separates drums, bass, vocals and other instruments before
it judges the key. Deckie's model hears everything at once. Does it read the key better when it is also shown the
music with the drums turned down?

THE SEPARATION ("sustained part"). On the model's own spectrogram (frames of 0.37 s, five a second, 126 bands, 24 to
the octave from 55 Hz, log(1 + magnitude)), the standard median-filter split (Fitzgerald, DAFx 2010):
  a = for each band, the median over NT = 5 frames in time (the frame, two before, two after);
  b = for each frame, the median over NF = 25 bands in frequency (the band, twelve below, twelve above);
  both medians taken on the magnitudes (a median is the same whether taken before or after the logarithm);
  share = a^2 / (a^2 + b^2 + 1e-12), each band of each frame; sustained = log(1 + magnitude * share).
  At the edges the window is filled by mirroring (the first value twice, then the second, and so on).
  A note that holds shows in a (it is still there a moment later) and not in b (its neighbours in pitch are quiet), so
  its share is near 1. A drum hit shows in b (it covers many bands at once) and not in a (it is gone a moment later),
  so its share is near 0. Steady noise gets a half.
  Why 5 frames: frames are 0.2 s apart and each hears 0.37 s, so one hit lands in at most two neighbouring frames;
  five (1.0 s) is the shortest odd window in which a single hit is always outvoted.
  Why 25 bands: half an octave either side. A held note's peak, even a bass note at 55 Hz smeared by the frame's
  length to about 7 bands, is narrower than half the window, so the median sits on the floor beside it; a drum's
  energy covers an octave or more.
  What it cannot do, known beforehand: a kick on every beat of a fast track falls in three frames of five and looks
  steady in time (only the frequency median acts on it); a kick tuned to a note is a note; and notes shorter than
  about 0.4 s lose part of their energy. It is a rough split, far short of separating instruments.
  It is computed on the 126 bands the reader has (after the pitch-shift crop in training), over the whole recording,
  before the recording is cut into snippets or stretches: training and reading compute the same thing.

THE CHOICE: THE SUSTAINED PART BESIDE THE FULL SOUND, AS A SECOND LAYER. The principle: take nothing away. A split
this rough removes some of the music with the drums, and a model cannot put back what a filter threw out, while a
layer it does not need costs it nothing to ignore. With both layers the new model can do everything the shipped one
can, so any difference between them comes from what the sustained layer adds, not from what a filter lost.

THE MODEL ("sustained" recipe). kt_cnn.Net with two input layers instead of one: layer 0 the spectrogram as shipped,
layer 1 its sustained part. Only the input's normalisation (one scale and shift per layer) and the first
convolution (12 x 2 x 5 x 5 numbers instead of 12 x 1 x 5 x 5) change: 235,900 numbers against 235,598. Everything
else is `kt_x4.py cnn mix`: the same human-labelled recordings and the same 2,000 pseudo-labelled clips, the same
snippets, pitch shifts, optimiser, schedule, 120 passes, loss, validation every 4 passes and stopping rule, the same
lean (THE LEAN, x4_lean.json, against the training mix) and temperature rule, read once as shipped (numbers rounded
to 16 bits, long songs in stretches of 600 frames), the same threshold 0.5 for showing a key.

SIX TRAININGS, in one environment. The shipped recipe R0, R1, R2 and the sustained recipe D0, D1, D2. Seed 400 is the
shipped recipe's own seeding (kt_x4.main_cnn's order: torch.manual_seed(400), numpy default_rng(0)); seeds 1 and 2 set
both to 1, then 2 (as key trial X10). The 2,000 pseudo-labelled clips are drawn with default_rng(0) every time, as
kt_x4 draws them. With one seed, both recipes see the same snippets at the same shifts in the same order.

THE CANDIDATE, named here: D0, the sustained recipe with the shipped seeding. It is the one model scored against
Apple. D1 and D2 are never candidates; they and R0 to R2 show how much one training's luck moves each figure.

THE MEASURES.
  Main. Pooled over MTG (the 1,270 clips with a plain label and an Apple key), GiantSteps Key (604) and GTZAN (837):
    on the clips where the reader shows a key at 0.5, its share right minus Apple's on those same clips, kt_x5's
    paired bootstrap interval (10,000 draws, seed 20261204) and exact sign test, and the same split by the label's
    mode (kt_x9.py compare's measure). AHEAD means the difference is above zero and its interval excludes zero.
  On each test set and pooled, for every run and the published file: the share shown a key; shown keys right; every
    clip given a key: exact, major-labelled, minor-labelled; the mode right when the home note is right:
    major-labelled, minor-labelled, and the mean of the two.
  One training's luck. Each figure is given for R0 to R2 and D0 to D2 with each recipe's mean and spread (highest
    minus lowest). A gain is BEYOND LUCK on a figure only if the lowest of D0 to D2 is above the highest of R0 to R2.
    It is read on two figures: the pooled difference from Apple, and the pooled mean of the two mode rates.
  D0 against R0 (the same seeding), every clip given a key: clips only one has right, exact sign test, pooled.
  The check of the set-up, for information: the published file read here against letter X4's MTG figures, and R0
    against the published file. The comparison that counts is D against R, trained here side by side.
  The result is reported whichever way it falls.

ADDED ON DEC 5, 2026, AFTER THE PLAN ABOVE WAS FIXED AND BEFORE ANY TRAINED MODEL HAD READ A TEST CLIP. Nothing above
changed: not the design, the candidate or the measures.
  * Two more figures are reported for every run, asked for by the session that coordinates the key trials after key
    trial X19 found that over every clip Apple's lead is the home note more than the mode: the home note right on
    every clip given a key, and the home note right on the clips the shipped reader is not sure of (its answer "none"
    in the sheets of letters X5 and X9: 217 MTG clips, 89 GiantSteps Key, 163 GTZAN), each beside Apple's. Both are
    read with the same BEYOND LUCK rule. They are reported, and nothing is chosen from them.
  * The machine was paused during the first attempt, about ten minutes after the last command, and all six
    trainings were lost between passes 64 and 72 of 120. No model had been saved and no test clip had been read. All
    six were started again from nothing with the same seeds. The training loop now saves its state at every
    validation pass and picks up from there if it is cut off again; a run that did so says so in x14_runs.tsv."""
import os, sys, json, csv, time, hashlib, collections, subprocess, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
NT, NF = 5, 25                                            # the separation's two lengths (see the top)
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2)}       # name -> torch seed, numpy seed for training
RUNS = [("R0", "shipped", "400"), ("R1", "shipped", "1"), ("R2", "shipped", "2"), ("D0", "sustained", "400"), ("D1", "sustained", "1"), ("D2", "sustained", "2")]
CANDIDATE = "D0"
SETS = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"))
KEYS = [kt.key_name(k) for k in range(24)]

# ------------------------------------------------------------------------------------------------ the separation
def sustained(L):
    """(frames, 126) log(1 + magnitude) -> its sustained part, the same shape, float32 (see the top)."""
    from scipy.ndimage import median_filter
    L = np.ascontiguousarray(L, dtype=np.float32)
    a = np.expm1(median_filter(L, size=(NT, 1), mode="reflect").astype(np.float64))
    b = np.expm1(median_filter(L, size=(1, NF), mode="reflect").astype(np.float64))
    return np.log1p(np.expm1(L.astype(np.float64)) * (a * a / (a * a + b * b + 1e-12))).astype(np.float32)

def layers(L148, two, shift=0):
    """the model's input for one recording at one pitch shift: (1 or 2, frames, 126), float32."""
    import kt_cnn as C
    L = np.ascontiguousarray(C.crop(L148, shift), dtype=np.float32)
    return np.stack([L, sustained(L)]) if two else L[None]

C_SOURCE = r"""
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
/* the separation of kt_x14.py as plain loops: reads T x 126 floats, writes T x 126 floats, prints seconds to stderr */
static float med(float *w, int n) { for (int i = 1; i < n; i++) { float v = w[i]; int j = i - 1; while (j >= 0 && w[j] > v) { w[j + 1] = w[j]; j--; } w[j + 1] = v; } return w[n / 2]; }
static int refl(int i, int n) { while (i < 0 || i >= n) i = i < 0 ? -i - 1 : 2 * n - 1 - i; return i; }
int main(int argc, char **argv) {
    int T = atoi(argv[1]), B = 126, NT = atoi(argv[2]), NF = atoi(argv[3]); float *L = malloc(sizeof(float) * T * B), *S = malloc(sizeof(float) * T * B), w[64];
    if (fread(L, sizeof(float), T * B, stdin) != (size_t)(T * B)) return 1;
    clock_t t0 = clock();
    for (int t = 0; t < T; t++) for (int k = 0; k < B; k++) {
        for (int j = 0; j < NT; j++) w[j] = L[refl(t + j - NT / 2, T) * B + k];
        double a = expm1((double)med(w, NT));
        for (int j = 0; j < NF; j++) w[j] = L[t * B + refl(k + j - NF / 2, B)];
        double b = expm1((double)med(w, NF));
        S[t * B + k] = (float)log1p(expm1((double)L[t * B + k]) * (a * a / (a * a + b * b + 1e-12)));
    }
    fprintf(stderr, "%.6f\n", (double)(clock() - t0) / CLOCKS_PER_SEC); fwrite(S, sizeof(float), T * B, stdout); return 0;
}
"""

# ------------------------------------------------------------------------------------------------ the model
def net(two):
    import torch.nn as nn, kt_cnn as C
    model = C.Net()
    if two: model.norm = nn.BatchNorm2d(2); model.b1[0] = nn.Conv2d(2, C.WIDTH, 5, padding=2, bias=False)
    return model

def folded(model):
    """kt_x4.folded for one or two input layers: the scales of the input layers, their shifts, then the rest."""
    import kt_x4 as X4
    return X4.folded(model)        # its first two entries are the input's scale and shift, one value per layer

def scores(X, flat):
    """kt_x4.shipped_scores for an input of one or two layers: X (layers, frames, 126) -> (24,) scores, read in
    stretches of 600 frames from the folded 16-bit numbers. For one layer it is kt_x4.shipped_scores (`made` checks)."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    ch = X.shape[0]; v = torch.from_numpy(flat.astype(np.float32)); at = 2 * ch; ls = []
    for n, (o, i, kh, kw) in enumerate(X4.SHAPES):
        if n == 0: i = ch
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; ls.append((w, b))
    assert at == len(v)
    def stretch(x):
        x = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None] * v[:ch].view(1, ch, 1, 1) + v[ch:2 * ch].view(1, ch, 1, 1)
        for blk in range(4):
            for j in (0, 1):
                w, b = ls[2 * blk + j]; x = Fn.elu(Fn.conv2d(x, w, b, padding=(w.shape[2] // 2, w.shape[3] // 2)))
            if blk < 3: x = Fn.max_pool2d(x, 2)
        x = Fn.elu(Fn.conv2d(x, *ls[8])); return Fn.conv2d(x, *ls[9]).mean(dim=(2, 3))[0].numpy().astype(np.float64)
    n = X.shape[1]
    if n < 8: return None
    tot = np.zeros(24); wsum = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(X4.STRETCH, n - a)
            if m < X4.SHORTEST and a > 0: break
            tot += stretch(X[:, a:a + m]) * m; wsum += m; a += m
    return tot / wsum

# ------------------------------------------------------------------------------------------------ made-up check
def made_mix(seconds=20, beat=0.48):
    """a made-up mix (no recording): a held chord, a short off-beat bass note, a kick on every beat, a snare on
    every second beat, a hat on every half beat. -> the stems, mono 44.1 kHz."""
    sr = 44100; n = sr * seconds; t = np.arange(n) / sr; rng = np.random.default_rng(0)
    tone = lambda f, a, h: sum(a / k * np.sin(2 * np.pi * f * k * t) for k in range(1, h + 1))
    def hits(start, step, dur, f):
        y = np.zeros(n)
        for s in np.arange(start, seconds, step):
            i0 = int(s * sr); m = min(n - i0, int(dur * sr)); y[i0:i0 + m] += f(np.arange(m) / sr, m)
        return y
    gate = hits(beat / 2, beat, 0.2, lambda tt, m: np.minimum(1, np.minimum(tt, tt[::-1]) / 0.01))
    return {"held chord (A, C, E)": tone(220, .3, 6) + tone(261.63, .3, 6) + tone(329.63, .3, 6),
            "short bass note (0.2 s, off the beat)": tone(55, .8, 4) * gate,
            "kick on every beat": hits(0, beat, 0.25, lambda tt, m: 1.2 * np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-tt / .03)) / sr) * np.exp(-tt / .08)),
            "snare on every second beat": hits(beat, 2 * beat, 0.2, lambda tt, m: (.6 * rng.standard_normal(m) + .5 * np.sin(2 * np.pi * 190 * tt)) * np.exp(-tt / .05)),
            "hat on every half beat": hits(beat / 2, beat / 2, 0.05, lambda tt, m: .3 * rng.standard_normal(m) * np.exp(-tt / .01))}

def main_made():
    import kt_extract as KE, kt_x4 as X4
    crop = lambda y: KE.logspec(y.astype(np.float32))[:, KE.BASE:KE.BASE + KE.NB_MODEL]
    stems = made_mix(); L = crop(sum(stems.values())); M = np.expm1(L.astype(np.float64)); share = np.expm1(sustained(L).astype(np.float64)) / np.maximum(M, 1e-12)
    print("| Part of the made-up mix | Its energy kept in the sustained layer, percent |\n|---|---:|")
    for k, y in stems.items():
        P = np.expm1(crop(y).astype(np.float64)) ** 2; print(f"| {k} | {100 * (P * share ** 2).sum() / P.sum():.0f} |")
    flat = X4.synthetic_flat(); x = np.random.default_rng(0).random((700, 126)).astype(np.float32)
    print(f"one-layer model of made-up numbers: largest difference between this file's reading and kt_x4.shipped_scores {np.abs(scores(x[None], flat) - X4.shipped_scores(x, flat)).max():.2e}")
    print(f"numbers: shipped shape {sum(p.numel() for p in net(False).parameters())}, two layers {sum(p.numel() for p in net(True).parameters())} (batch normalisation not yet folded)")

# ------------------------------------------------------------------------------------------------ features
def outside(name):
    """(ids, labels as written, keys 0..23, Apple's keys or -1) of one test set, in its sheet's order."""
    import kt_x10 as X10
    ids, labels, y, apple = X10.outside(name)
    if name == "gs":
        ap = X10.apple_of("giantsteps"); apple = np.array([kt.key_of(ap.get(i, "")) if kt.key_of(ap.get(i, "")) is not None else -1 for i in ids])
    return ids, labels, np.asarray(y, dtype=int), np.asarray(apple, dtype=int)

def main_feats(n):
    from multiprocessing import Pool
    import kt_x10 as X10, kt_x9
    os.makedirs(os.path.join(CACHE, "feat"), exist_ok=True); todo = {}
    for s in ("mtg", "gs"):
        for c in kt.load(s): todo.setdefault(c["id"], c["path"])
    todo.update(kt_x9.gtzan_recordings(DATA)); bad = []
    with Pool(n) as pool:
        for cid, err in pool.imap_unordered(X10._test_one, sorted(todo.items()), chunksize=4):
            if err: bad.append((cid, err))
    need = [i for name, _ in SETS for i in outside(name)[0] if not os.path.exists(os.path.join(CACHE, "feat", i + ".npz"))]
    print(f"test clips {len(todo)}, not read {len(bad)} {bad[:3]}; clips of the three sets without a spectrogram: {len(need)} {need[:5]}")

# ------------------------------------------------------------------------------------------------ training
def training_rows():
    """id -> path of the spectrogram, for the shipped recipe's human-labelled recordings (training and validation)
    and its 2,000 pseudo-labelled clips (kt_x4's draw)."""
    import kt_ship as KS, kt_x4 as X4
    out = {r["id"]: os.path.join(CACHE, "fsl", r["id"] + ".npz") for r in KS.load_real()}
    pse = [r for r in X4.load_open() if r["key"] >= 0]; rng = np.random.default_rng(0)
    out.update({pse[i]["id"]: pse[i]["path"] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]}); return out

def _sustain_one(item):
    import kt_cnn as C
    rid, path = item; out = os.path.join(CACHE, "x14_sus", rid + ".npy")
    if not os.path.exists(out):
        L = np.load(path)["L"]; S = np.stack([sustained(C.crop(L, s)).astype(np.float16) for s in range(C.SHIFT_LO, C.SHIFT_HI + 1)])
        np.save(out + ".tmp.npy", S); os.replace(out + ".tmp.npy", out)
    return rid

def main_sustain(n):
    from multiprocessing import Pool
    os.makedirs(os.path.join(CACHE, "x14_sus"), exist_ok=True); todo = sorted(training_rows().items())
    with Pool(n) as pool:
        for k, _ in enumerate(pool.imap_unordered(_sustain_one, todo, chunksize=8), 1):
            if k % 500 == 0: print(f"  {k}/{len(todo)}", flush=True)
    print(f"sustained parts written for {len(todo)} recordings")

def main_train(recipe, seed, threads):
    """kt_x4.main_cnn("mix") for both recipes; the sustained recipe differs only in the model's input."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]; two = recipe == "sustained"
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    rng = np.random.default_rng(0)
    opened = X4.load_open(with_L=True)
    pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]  # kt_x4's draw, always seed 0
    del opened
    if seed == "400": model = net(two); torch.manual_seed(400)               # kt_x4.main_cnn's order
    else: torch.manual_seed(ts); model = net(two); rng = np.random.default_rng(ns)
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    per_pass = (len(tr) + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    print(f"[{recipe} {seed}] human-labelled {H}, pseudo-labelled {len(pse)}, validation {len(va)}; training mix {100 * tm:.1f} % minor; {steps} steps; numbers {sum(p.numel() for p in model.parameters())}", flush=True)
    def sus(r, s):
        """the sustained part of a recording at a pitch shift (16 bits, as the spectrogram is): read from `sustain`'s
        file when there is one, else computed here once and kept."""
        if "Smap" not in r:
            p = os.path.join(CACHE, "x14_sus", r["id"] + ".npy"); r["Smap"] = np.load(p, mmap_mode="r") if os.path.exists(p) else {}
        if not isinstance(r["Smap"], dict): return r["Smap"][s - C.SHIFT_LO]
        if s not in r["Smap"]: r["Smap"][s] = sustained(C.crop(r["L"], s)).astype(np.float16)
        return r["Smap"][s]
    def make(rows):
        X = np.zeros((len(rows), 2 if two else 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP:
                t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
                if two: X[i, 1] = sus(r, s)[t0:t0 + C.SNIP]
            else:
                X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
                if two: X[i, 1] = np.resize(sus(r, s), (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    vx = [torch.from_numpy(np.stack([C.crop(r["L"]).astype(np.float32), sus(r, 0).astype(np.float32)]) if two else C.crop(r["L"]).astype(np.float32)[None])[None] for r in va]
    @torch.no_grad()
    def validate():
        model.eval(); k = np.array([int(model(x)[0].argmax()) for x in vx]); model.train(); return float((k == yv).mean())
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); model.train(); first = 1; spent = 0.0; resumed = []
    # a training that is cut off (the machine paused) picks up from its last validation pass: the model, the optimiser,
    # the schedule and both random states are kept there, so the passes that follow are the ones it would have made
    ck = os.path.join(CACHE, f"x14_{recipe}_{seed}.ckpt")
    if os.path.exists(ck):
        st = torch.load(ck, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        best, first, spent, resumed = st["best"], st["ep"] + 1, st["seconds"], st["resumed"] + [st["ep"]]
        rng.bit_generator.state = st["numpy"]; torch.set_rng_state(st["torch"]); print(f"[{recipe} {seed}] picked up after pass {st['ep']}", flush=True)
    t0 = time.time() - spent
    for ep in range(first, C.EPOCHS + 1):
        order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = make([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = validate()                                                # the human-labelled validation recordings only
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            print(f"[{recipe} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "best": best, "ep": ep, "seconds": time.time() - t0,
                        "resumed": resumed, "numpy": rng.bit_generator.state, "torch": torch.get_rng_state()}, ck + ".tmp"); os.replace(ck + ".tmp", ck)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), os.path.join(CACHE, f"x14_{recipe}_{seed}.pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "picked_up_after_passes": resumed}, open(os.path.join(CACHE, f"x14_{recipe}_{seed}.json"), "w"))
    os.remove(ck)

# ------------------------------------------------------------------------------------------------ reading as shipped
def _read_model(job):
    """one model read as shipped (kt_x4.main_export's way): its lean, its temperature on the validation recordings,
    then the three test sets."""
    tag, recipe, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]; two = recipe == "sustained"
    if tag == "S": flat, lean, T = X10.published(); info = {"lean": lean, "temperature": T, "sha256": X10.MODEL_SHA256, "bytes": 2 * len(flat), "numbers": int(len(flat))}
    else:
        info = json.load(open(os.path.join(CACHE, f"x14_{recipe}_{seed}.json"))); tm = info["train_minor"]
        lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        model = net(two); model.load_state_dict(torch.load(os.path.join(CACHE, f"x14_{recipe}_{seed}.pt"))); model.eval(); flat = folded(model)
        va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
        S = np.array([scores(layers(r["L"], two), flat) for r in va]); lp = S - S.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
        info.update(lean=lean, temperature=T, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS:
        out[name] = np.array([X4.shipped_probs(scores(layers(np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"], two), flat), lean, T) for i in outside(name)[0]])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    jobs = [("S", None, None)] + list(RUNS); got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    others = ["S"] + [t for t, _, _ in RUNS if t != CANDIDATE]
    for name, _ in SETS:
        ids, labels, y, apple = outside(name); P = got[CANDIDATE][0][name]
        head = ["id", "label", "apple"] + [f"{CANDIDATE} {k}" for k in KEYS]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x14_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for x in P[i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x14_clips_{name}.tsv ({len(ids)} clips)")
    with open(os.path.join(kt.HERE, "x14_runs.tsv"), "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["run", "recipe", "seed", "command", "numbers", "bytes", "sha256", "stopped_at_pass", "validation_exact", "validation_exact_as_shipped", "lean", "temperature", "training_minutes", "picked_up_after_passes"])
        v = got["S"][1]; w.writerow(["S", "published file", "", "core/Tools/fetch-key-model.sh", v["numbers"], v["bytes"], v["sha256"], "", "", "", f"{v['lean']:.4f}", f"{v['temperature']:.4f}", ""])
        for t, recipe, seed in RUNS:
            v = got[t][1]
            w.writerow([t, recipe, seed, f"python kt_x14.py train {recipe} {seed} --threads {v['threads']}", v["numbers"], v["bytes"], v["sha256"], v["stopped_at_pass"], f"{100 * v['validation_exact']:.1f}",
                        f"{100 * v['validation_exact_as_shipped']:.1f}", f"{v['lean']:.4f}", f"{v['temperature']:.4f}", f"{v['seconds'] / 60:.0f}", " ".join(str(x) for x in v.get("picked_up_after_passes", [])) or "none"])
    print("wrote x14_runs.tsv")

# ------------------------------------------------------------------------------------------------ the tables
RESULTS = os.path.join(kt.HERE, "x14_drums_out_results.md")
BEGIN, END = "<!-- tables: written by kt_x14.py tables; begin -->", "<!-- tables: end -->"
TAGS = ["S"] + [t for t, _, _ in RUNS]
X4_SHIPPED = (("a key shown, percent of clips", "shown", 73.1), ("shown keys right", "right", 69.9), ("every clip given a key: exact", "exact", 60.9))

UNSURE = {"mtg": "x5_same_songs.tsv", "gs": "x9_gs_key.tsv", "gtzan": "x9_gtzan.tsv"}
def unsure(name):
    """ids of the clips of one set the shipped reader is not sure of (letters X5 and X9's sheets, answer "none")."""
    return {r["id"] for r in csv.DictReader(open(os.path.join(kt.HERE, UNSURE[name])), delimiter="\t") if r["answer"] == "none"}

def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x14_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x14_clips_{name}.tsv: the clips or labels are not the fixed ones")
    u = unsure(name); D = {"y": y, "apple": apple, "top": {}, "conf": {}, "unsure": np.array([i in u for i in ids])}
    P = np.array([[float(r[f"{CANDIDATE} {k}"]) for k in KEYS] for r in rows]); D["top"][CANDIDATE] = P.argmax(1); D["conf"][CANDIDATE] = P.max(1)
    for t in TAGS:
        if t != CANDIDATE: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")

MEASURES = (("shown", "Key shown, percent of clips"), ("right", "Shown keys right"), ("exact", "Every clip given a key: exact"), ("major", "Major-labelled"), ("minor", "Minor-labelled"), ("home", "Home note right"),
            ("mode_major", "Mode right when the home note is right: major-labelled"), ("mode_minor", "Minor-labelled"), ("mode_mean", "Mean of the two"))
def measures(y, top, conf=None):
    ok = top == y; ma = y < 12; home = top % 12 == y % 12; m = {}
    if conf is not None: shown = conf >= 0.5; m["shown"] = pct(shown.sum(), len(y)); m["right"] = pct(ok[shown].sum(), shown.sum())
    m["exact"] = pct(ok.sum(), len(y)); m["major"] = pct(ok[ma].sum(), ma.sum()); m["minor"] = pct(ok[~ma].sum(), (~ma).sum())
    m["home"] = pct(home.sum(), len(y))
    m["mode_major"] = pct((ok & ma).sum(), (home & ma).sum()); m["mode_minor"] = pct((ok & ~ma).sum(), (home & ~ma).sum()); m["mode_mean"] = (m["mode_major"] + m["mode_minor"]) / 2
    return m

def main_tables():
    import kt_x5
    out = []; f1 = lambda x: "" if x is None or x != x else f"{x:.1f}"; sg = kt_x5.signed
    Ds = {name: sheet(name) for name, _ in SETS}; R, Dn = ["R0", "R1", "R2"], ["D0", "D1", "D2"]
    cat = lambda f: np.concatenate([f(Ds[name]) for name, _ in SETS])
    pool = {"y": cat(lambda D: D["y"]), "apple": cat(lambda D: D["apple"]), "unsure": cat(lambda D: D["unsure"]), "top": {t: cat(lambda D: D["top"][t]) for t in TAGS}, "conf": {t: cat(lambda D: D["conf"][t]) for t in TAGS}}
    def against(D, t, sel=None):
        sh = (D["apple"] >= 0) & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True); return kt_x5.compare((D["top"][t] == D["y"])[sh], (D["apple"] == D["y"])[sh])
    MA, MI = (lambda y: y < 12), (lambda y: y >= 12)
    names = {"S": "Published file (S)", **{t: f"{t}, {'shipped' if r == 'shipped' else 'sustained'} recipe, seed {s}" + (" (the candidate)" if t == CANDIDATE else "") for t, r, s in RUNS}}
    # the main measure
    c = against(pool, CANDIDATE); ahead = c["diff"] > 0 and c["lo"] > 0
    out += ["### The main measure: the candidate's shown keys against Apple's on the same clips", "",
            "Clips with a plain label and an Apple key: " + "; ".join(f"{title} {int((Ds[name]['apple'] >= 0).sum()):,}" for name, title in SETS) + ". A key is shown at 0.5, as shipped. Intervals: paired bootstrap, 10,000 draws, seed 20261204.", "",
            kt_x5.HEAD.format(what="Clips where the reader shows a key")]
    for t in (CANDIDATE, "S"):
        for name, title in SETS: out.append(kt_x5.row(f"{names[t]}: {title}", against(Ds[name], t)))
        out += [kt_x5.row(f"**{names[t]}: pooled**", against(pool, t)), kt_x5.row(f"{names[t]}: pooled, major-labelled", against(pool, t, MA)), kt_x5.row(f"{names[t]}: pooled, minor-labelled", against(pool, t, MI))]
    out += ["", f"**Ahead of Apple (the difference above zero and its interval excluding zero): {'yes' if ahead else 'no'}.** The candidate's pooled difference is {sg(c['diff'])} points, interval {sg(c['lo'])} to {sg(c['hi'])}.", ""]
    # every run against Apple, pooled
    out += ["### Every training against Apple, pooled over the three sets", "",
            "| Run | Clips shown a key | Deckie minus Apple, points | 95 percent interval | Major-labelled | Minor-labelled |", "|---|---:|---:|---:|---:|---:|"]
    diff = {}
    for t in TAGS:
        c = against(pool, t); a, b = against(pool, t, MA), against(pool, t, MI); diff[t] = (c["diff"], a["diff"], b["diff"])
        out.append(f"| {names[t]} | {c['n']:,} | {sg(c['diff'])} | {sg(c['lo'])} to {sg(c['hi'])} | {sg(a['diff'])} | {sg(b['diff'])} |")
    def summary(vals_r, vals_d):
        return (np.mean(vals_r), max(vals_r) - min(vals_r), np.mean(vals_d), max(vals_d) - min(vals_d), np.mean(vals_d) - np.mean(vals_r), min(vals_d) > max(vals_r))
    for nm, i in (("all", 0), ("major-labelled", 1), ("minor-labelled", 2)):
        s = summary([diff[t][i] for t in R], [diff[t][i] for t in Dn])
        out.append(("" if i else "\n") + f"Pooled difference from Apple, {nm}: shipped recipe mean {sg(s[0])} (spread {s[1]:.1f}), sustained recipe mean {sg(s[2])} (spread {s[3]:.1f}), sustained minus shipped {sg(s[4])}; beyond luck: {'yes' if s[5] else 'no'}.")
    out.append("")
    # every figure, per set and pooled
    luck = {}
    for name, title, D in [(n, t, Ds[n]) for n, t in SETS] + [("pooled", "The three sets pooled", pool)]:
        y = D["y"]; ms = {t: measures(y, D["top"][t], D["conf"][t]) for t in TAGS}; n = len(y)
        out += [f"### {title}: {n:,} clips ({int((y < 12).sum())} major-labelled, {int((y >= 12).sum())} minor-labelled)", "",
                "| Reader | " + " | ".join(nm for _, nm in MEASURES) + " |", "|---|" + "---:|" * len(MEASURES)]
        hasa = D["apple"] >= 0
        a = measures(y[hasa], D["apple"][hasa])
        out.append(f"| Apple (names a key for every clip; {int(hasa.sum()):,} clips it read) | 100.0 | " + f1(a["exact"]) + " | " + " | ".join(f1(a[k]) for k, _ in MEASURES[2:]) + " |")
        for t in TAGS: out.append(f"| {names[t]} | " + " | ".join(f1(ms[t][k]) for k, _ in MEASURES) + " |")
        rows = {"Shipped recipe, mean of three": 0, "Sustained recipe, mean of three": 2, "Sustained minus shipped": 4, "Shipped recipe, spread (highest minus lowest)": 1, "Sustained recipe, spread": 3}
        S = {k: summary([ms[t][k] for t in R], [ms[t][k] for t in Dn]) for k, _ in MEASURES}; luck[name] = S
        for nm, i in rows.items(): out.append(f"| {nm} | " + " | ".join((sg(S[k][i]) if i == 4 else f1(S[k][i])) for k, _ in MEASURES) + " |")
        out.append("| Beyond luck (lowest sustained above highest shipped) | " + " | ".join("yes" if S[k][5] else "no" for k, _ in MEASURES) + " |")
        out.append("")
    # added before scoring: the home note (key trial X19's figures), on the clips Apple has read
    cols = [(t, Ds[n]) for n, t in SETS] + [("Pooled", pool)]; hr = lambda D, k, sel: pct(((k % 12 == D["y"] % 12) & sel).sum(), sel.sum())
    for title, pick in (("every clip given a key", lambda D: D["apple"] >= 0), ("the clips the shipped reader is not sure of", lambda D: (D["apple"] >= 0) & D["unsure"])):
        out += [f"### Added before scoring: the home note right, {title}", "", "Clips with an Apple key only, so that Apple's row is on the same clips.", "",
                "| Reader | " + " | ".join(f"{t} ({int(pick(D).sum()):,} clips)" for t, D in cols) + " |", "|---|" + "---:|" * len(cols)]
        H = {t: [hr(D, D["top"][t], pick(D)) for _, D in cols] for t in TAGS}
        out.append("| Apple | " + " | ".join(f1(hr(D, D["apple"], pick(D))) for _, D in cols) + " |")
        for t in TAGS: out.append(f"| {names[t]} | " + " | ".join(f1(x) for x in H[t]) + " |")
        S = [summary([H[t][i] for t in R], [H[t][i] for t in Dn]) for i in range(len(cols))]
        for nm, i in (("Shipped recipe, mean of three", 0), ("Sustained recipe, mean of three", 2), ("Sustained minus shipped", 4), ("Shipped recipe, spread (highest minus lowest)", 1), ("Sustained recipe, spread", 3)):
            out.append(f"| {nm} | " + " | ".join((sg(x[i]) if i == 4 else f1(x[i])) for x in S) + " |")
        out += ["| Beyond luck (lowest sustained above highest shipped) | " + " | ".join("yes" if x[5] else "no" for x in S) + " |", ""]
    # the candidate against the same seeding of the shipped recipe
    out += ["### D0 against R0 (the same seeding), every clip given a key", "", "| Set | Clips | Only D0 right | Only R0 right | Sign test, p |", "|---|---:|---:|---:|---:|"]
    for title, D in [(t, Ds[n]) for n, t in SETS] + [("Pooled", pool)]:
        g, l, pv = kt.paired(D["top"]["R0"] == D["y"], D["top"]["D0"] == D["y"]); out.append(f"| {title} | {len(D['y']):,} | {g} | {l} | {kt_x5.p_text(pv)} |")
    out.append("")
    # the check of the set-up
    M = Ds["mtg"]; s = measures(M["y"], M["top"]["S"], M["conf"]["S"]); r0 = measures(M["y"], M["top"]["R0"], M["conf"]["R0"])
    out += ["### The check of the set-up (for information), on MTG", "", "| On MTG | Letter X4 | Published file read here | R0, retrained here | R0 minus the file |", "|---|---:|---:|---:|---:|"]
    for nm, key, want in X4_SHIPPED: out.append(f"| {nm} | {want:.1f} | {f1(s[key])} | {f1(r0[key])} | {sg(r0[key] - s[key])} |")
    out.append("")
    # the trained files
    p = os.path.join(kt.HERE, "x14_runs.tsv")
    if os.path.exists(p):
        out += ["### The trained files (none committed)", "", "| Run | Command that remakes it | Numbers | Bytes at 16 bits | Stopped at pass | Validation exact | The same, as shipped | Lean | Temperature | Cut off and picked up after pass | SHA-256 of the file as shipped |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|"]
        for r in csv.DictReader(open(p), delimiter="\t"):
            out.append(f"| {r['run']} | `{r['command']}` | {int(r['numbers']):,} | {int(r['bytes']):,} | {r['stopped_at_pass']} | {r['validation_exact']} | {r['validation_exact_as_shipped']} | {r['lean']} | {r['temperature']} | {r['picked_up_after_passes']} | `{r['sha256']}` |")
        out.append("")
    # the verdict
    c0 = against(pool, CANDIDATE); pl = luck["pooled"]["mode_mean"]; dd = summary([diff[t][0] for t in R], [diff[t][0] for t in Dn])
    out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|",
            f"| Ahead of Apple: the candidate's pooled difference above zero, its interval excluding zero | {sg(c0['diff'])} points, interval {sg(c0['lo'])} to {sg(c0['hi'])} | {'yes' if ahead else 'no'} |",
            f"| Beyond luck on the pooled difference from Apple: lowest of D0 to D2 above highest of R0 to R2 | sustained {', '.join(sg(diff[t][0]) for t in Dn)}; shipped {', '.join(sg(diff[t][0]) for t in R)} | {'yes' if dd[5] else 'no'} |",
            f"| Beyond luck on the pooled mean of the two mode rates | sustained {', '.join(f1(measures(pool['y'], pool['top'][t])['mode_mean']) for t in Dn)}; shipped {', '.join(f1(measures(pool['y'], pool['top'][t])['mode_mean']) for t in R)} | {'yes' if pl[5] else 'no'} |"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X14: the drums taken out before the key model listens\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

# ------------------------------------------------------------------------------------------------ the cost
def main_cost():
    import tempfile, torch, kt_extract as KE, kt_x4 as X4
    torch.set_num_threads(1); d = tempfile.mkdtemp(); src = os.path.join(d, "sus.c"); exe = os.path.join(d, "sus"); open(src, "w").write(C_SOURCE)
    subprocess.run(["gcc", "-O2", "-o", exe, src, "-lm"], check=True); rng = np.random.default_rng(0)
    y = sum(made_mix(120).values()).astype(np.float32); t0 = time.time(); L = KE.logspec(y)[:, KE.BASE:KE.BASE + KE.NB_MODEL].astype(np.float32); t_front = time.time() - t0
    print(f"a two-minute made-up mix: {L.shape[0]} frames; the spectrogram (numpy, one thread) {t_front:.3f} s")
    best = 9;
    for _ in range(5):
        p = subprocess.run([exe, str(L.shape[0]), str(NT), str(NF)], input=L.tobytes(), capture_output=True); best = min(best, float(p.stderr.decode().strip()))
    S = np.frombuffer(p.stdout, dtype=np.float32).reshape(L.shape); t0 = time.time(); ref = sustained(L); t_py = time.time() - t0
    print(f"the separation as plain C loops (gcc -O2, one thread): {1000 * best:.1f} ms; largest difference from this file's sustained(): {np.abs(S - ref).max():.2e}; scipy: {1000 * t_py:.1f} ms")
    for two in (False, True):
        f = X4.synthetic_flat()                          # one layer: scale, shift, 300 first-layer numbers, the rest
        flat = np.concatenate([[1, 1, 0, 0], f[2:302], f[2:302], f[302:]]).astype(np.float32) if two else f
        X = np.stack([L, ref]) if two else L[None]; scores(X, flat); t0 = time.time()
        for _ in range(3): scores(X, flat)
        print(f"the model on it, {'two layers' if two else 'one layer (as shipped)'} (torch, one thread, made-up numbers): {(time.time() - t0) / 3:.3f} s")
    mul = lambda two: 150 * 126 * 12 * (2 if two else 1) * 25
    print(f"first convolution, multiply-adds for 30 s: {mul(False):,} as shipped, {mul(True):,} with two layers (the whole model: about 135 million)")

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "made": main_made()
    elif a[1] == "feats": main_feats(n)
    elif a[1] == "sustain": main_sustain(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 2)
    elif a[1] == "train": main_train(a[2], a[3], int(a[a.index("--threads") + 1]) if "--threads" in a else 1)
    elif a[1] == "read": main_read(n)
    elif a[1] == "tables": main_tables()
    elif a[1] == "cost": main_cost()
    else: sys.exit(__doc__)
