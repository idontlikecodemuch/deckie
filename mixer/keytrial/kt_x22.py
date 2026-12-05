#!/usr/bin/env python3
"""Key trial X22: a dedicated ear for the bass.

  python kt_x22.py feats [--jobs 4]       the bass spectrogram (below) of every training, validation and test recording,
                                          and the test sets' main spectrogram -> $CACHE/x22b/<id>.npz, $CACHE/feat/<id>.npz
  python kt_x22.py train <recipe> <seed> [--threads 1]    recipe "bass" (below) or "shipped" (kt_x4.py cnn mix);
                                          seed 400, 1 or 2 -> $CACHE/x22_<recipe>_<seed>.pt and .json; the state is
                                          saved after every validation pass and a stopped run picks up from there
  python kt_x22.py read [--jobs 4]        the published file and every trained model, read as shipped on the validation
                                          recordings and the three test sets -> x22_clips_<set>.tsv
  python kt_x22.py cost                   numbers, bytes, multiply-adds and reading time of the two designs
  python kt_x22.py tables                 every table, from the sheets alone -> x22_bass_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels, Apple's keys and the readers' 24 probabilities.

FIXED BEFORE ANY TEST SCORE WAS LOOKED AT (Dec 5, 2026), and committed before any model was trained. Nothing below is
fitted, tuned or chosen on the test clips (MTG, GiantSteps Key, GTZAN). Every setting is the shipped recipe's or
follows from a stated principle; the stopping pass and the temperature come from the shipped recipe's validation
recordings, as in letter X4.

WHY THE BASS. Key trial X19 found Apple's lead is the home note (73.9 against 77.4 percent, every clip given a key),
that the wrong home notes are mostly "right notes, wrong home" (a neighbouring scale or the relative key), and that
they sit in the clips the shipped reader is not sure of. In dance music and hip-hop the bass line mostly rests on the
home note: the notes above say which scale, the bass says which of its notes is home.

WHAT THE SHIPPED MODEL HEARS OF THE BASS, and the principle of the change. Its input is one log-frequency spectrogram
from a 16,384-sample window (0.37 s; FFT bins 2.7 Hz apart), 24 bands to the octave from 55 Hz (A1). Two things
follow from that window, and they are the whole argument:
  1. Below 55 Hz it hears nothing (at no shift). The sub-bass of dance music sits from about 30 Hz (B0) to 60 Hz.
  2. From 55 Hz to about 110 Hz it cannot tell neighbouring semitones apart. A Hann window's main lobe is four FFT bins
     wide (two either side, 5.4 Hz here); a semitone is 3.3 Hz at 55 Hz and 6.5 Hz at 110 Hz. So the lowest octave it
     hears is smeared over about three semitones, which is the octave where the bass's home note is.
  To part two neighbouring semitones the main lobe's half-width (2 x 44,100 / N Hz) must be no wider than a semitone
  (0.0595 f). At 27.5 Hz (A0, the lowest note of a piano, below which pitch is hardly heard) that needs N >= 54,000:
  the next power of two, N = 65,536 (1.49 s; bins 0.67 Hz apart), parts semitones down to 22.6 Hz. The price is time:
  a 1.5 s window blurs short notes. That is wanted here: the question is which bass pitch is HELD, where the line
  rests, not every passing note. The main input keeps its 0.37 s window for the notes above.

THE CHANGE: A SECOND INPUT AND ITS OWN BRANCH. Everything else is the shipped recipe.
  * The bass spectrogram. Mono 44.1 kHz audio decoded exactly as the main spectrogram is, Hann frames of 65,536 samples
    centred on the main spectrogram's frames (the same hop, 8,820 samples, the same padding of half a window: so the
    two have the same number of frames, checked for every recording), magnitude divided by 4 (the window's length
    against the main one's, so a steady tone reads the same in both), triangular filters 24 to the octave built as
    kt_extract.filterbank builds them, log(1 + magnitude). The model reads 72 bands: 27.5 Hz (A0) to 213.6 Hz, three
    octaves, from the sub-bass to above where bass lines sit, overlapping the main input from 55 Hz. 22 spare bands
    (94 stored, from 18.4 Hz) let it move with the same pitch shift as the main input (-4 to +7 semitones, two bands a
    semitone): both windows move together and the label moves with them, as in the shipped training.
  * The branch. Batch normalisation of the input, then three blocks of two convolutions (5x5 then 3x3 in the first
    block, 3x3 after; batch normalisation and ELU after each, as in the main path), with 8, 16 and 16 feature maps,
    each block followed by 2x1 max pooling (in time only: the semitone resolution is the point, so frequency is never
    pooled) and the main path's dropout (0.2). Time is pooled three times, as in the main path, so both paths come out
    at one step every 1.6 s, aligned. Then one layer that reads the whole bass axis at each time step (16 maps x 72
    bands -> 24, batch normalisation, ELU): the bass path's counterpart of the main path's projection. The two paths
    meet at the last layer: the main path's 48 numbers and the bass path's 24 at each time step, one 1x1 layer to the
    24 keys (72 -> 24 in place of 48 -> 24), the mean over time. The widths are about the main path's first two
    blocks' (12, 24), held down so the branch adds under a fifth of the model's numbers.
  * What it adds, fixed by the shapes (`python kt_x22.py cost`): 37,170 numbers to the shipped 235,598 (+15.8 percent;
    272,768 numbers, 545,536 bytes as 16-bit numbers); about 267 thousand multiply-adds a frame of input to 929 thousand
    (+29 percent); and one 65,536-point FFT a frame (five a second of audio, about 1,500 for a five-minute song). On one
    thread of this machine, for a five-minute song: the model 0.08 s as shipped, 0.12 s with the branch; the main
    spectrogram 0.41 s, the bass spectrogram 1.06 s (NumPy). The plain-Swift core's RealFFT (DSP/FFT.swift, which
    LearnedKey.swift already uses) can do that FFT; it is the larger part of the added reading time. The Swift reader
    itself is NOT changed by this trial (see "What I could not verify").
  * Why one model and not a separate bass reader beside it: key trial X19 found that splitting the decision does
    nothing by itself (experiment 3a), and that one model trained on all the labels is the design to work on. The
    branch gives the one model another view of the sound; the 24 keys are still decided together.

WHAT IS NOT DIFFERENT. The data (the 941 or so human-labelled training recordings of the validation split group % 5 !=
0 and the 2,000 clips labelled by the untrained reader, drawn with default_rng(0)), the snippets (30 s, the same
frames in both inputs), the pitch shifts (the same shift for both inputs), the batches, the loss (cross-entropy on
the 24 keys), the optimiser, the learning-rate schedule, the steps, the validation every 4 passes and the stopping
rule (best validation exact from pass 40 on), the lean (x4_lean.json against the training mix's share of minor), the
temperature (fitted as kt_x4.main_export fits it, on the validation recordings read as shipped), the reading (16-bit
numbers, batch normalisation folded in, stretches of 600 frames, the same stretches for both inputs) and the three
answers (a key at 0.5, else the home note at 0.5, else not sure).

THE RUNS. Three trainings of each recipe, in this environment, one thread each:
  bass recipe     B0 (seeds as kt_x4.py cnn mix sets them: the main path built from torch's default generator, then
                  torch.manual_seed(400); numpy default_rng(0)), B1, B2
  shipped recipe  R0 (kt_x4.py cnn mix unchanged), R1, R2
  Seeds 1 and 2: torch.manual_seed and the training default_rng both 1, then 2; the 2,000 clips always drawn with
  default_rng(0) (kt_x10.py's scheme). B_i's main path starts from the same random numbers as R_i's, and B_i and R_i see
  the same batches, snippets and shifts; the bass path and the last layer are drawn after the main path.
  S is the published file deckie-key-2b4fe8fa.f16 (SHA-256 checked).

THE CANDIDATE, named here before any training: B0. It is the one model scored against Apple and against S. Nothing
is chosen among B0, B1, B2.

THE MEASURES. Test sets: MTG (the 1,270 clips with a plain label and an Apple key), GiantSteps Key (the 604 with a
plain label; 603 have an Apple key), GTZAN (the 837 with a key; 836 have an Apple key). Apple's keys: x5_same_songs.tsv
(through kt_x5.the_clips), x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv. A shown key is the likeliest key with
probability at least 0.5.
  1. THE PART THIS IS AIMED AT (key trial X19's measures, its definitions: kt_x19.kind). Over the 2,709 clips with an
     Apple key, every clip given a key (the likeliest key, shown or not), for S, every run, the mean and spread of
     each recipe, and Apple: the home note right (pooled and each set); the home note right on the clips S is not
     sure of (no key and no home note at 0.5; pooled and each set); the scale right (the Camelot number, pooled and
     each set); every answer by kind (right, parallel, relative, a neighbouring scale, further away; pooled).
  2. MAIN (kt_x9.py compare's measure): pooled over the three sets, on the clips with an Apple key where the reader
     shows a key, the reader's share right minus Apple's on those same clips; kt_x5.compare's paired bootstrap (95
     percent interval, 10,000 draws, seed 20261204) and exact sign test; split by the label's mode; per set. For B0
     and S, and the pooled row for every run.
  3. ON EACH TEST SET AND POOLED, for S, every run with the spread, and Apple: the share of clips shown a key; shown
     keys right; the key right on every clip; the mode right when the home note is right (major-labelled,
     minor-labelled, the mean of the two).
  4. THE CHECK OF THE SET-UP: S read here, pooled, against x6_apple_gs_results.md (2,016 clips shown, 72.8 against
     74.3); and R0 against S on MTG (a key shown, shown keys right, every clip exact), as kt_x16.py checks it.

WHAT COUNTS, fixed here.
  Ahead of Apple: B0's pooled difference (measure 2) is above zero and its interval excludes zero.
  A gain from the design, beyond one training's luck: the lowest of B0, B1, B2 above the highest of R0, R1, R2. Read on
    two figures, each on its own: the home note right on every clip, pooled (the aimed part), and the pooled difference
    with Apple (main).
  A loss from the design: the reverse (the highest B below the lowest R) on either figure.
  Otherwise: flat, and reported as flat. The same comparison is reported, not ruled on, for the home note on the clips
  S is not sure of, for the scale right, and for the mode right given the home note (mean of major and minor)."""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2)}     # name -> torch seed, numpy seed for training
RUNS = [("R0", "shipped", "400"), ("R1", "shipped", "1"), ("R2", "shipped", "2"), ("B0", "bass", "400"), ("B1", "bass", "1"), ("B2", "bass", "2")]
CAND = "B0"
SETS = (("mtg", "MTG, 1,270"), ("gs", "GiantSteps Key, 604"), ("gtzan", "GTZAN, 837"))
RESULTS = os.path.join(kt.HERE, "x22_bass_results.md")
BEGIN, END = "<!-- tables: written by kt_x22.py tables; begin -->", "<!-- tables: end -->"

# ------------------------------------------------------------------------------------------------ the bass spectrogram
SR, HL = 44100, 8820                          # the main spectrogram's rate and hop (kt_extract)
NLB = 65536                                   # the bass window (see the top)
BPO, NB_BASS, SHIFT_LO, SHIFT_HI = 24, 72, -4, 7
NB_BASS_ALL = NB_BASS + 2 * (SHIFT_HI - SHIFT_LO)      # 94
F0B = 27.5 * 2 ** (-SHIFT_HI / 12)            # centre of stored band 0 (18.4 Hz)
BASE_B = 2 * SHIFT_HI                         # first band the model reads at no shift (27.5 Hz)
LEVEL = 4.0                                   # NLB / 16,384

_FBB = None
def filterbank_bass():
    """(94, K) triangular filters on a log-frequency axis, built as kt_extract.filterbank builds the main ones, over the
    first K FFT bins of the 65,536-point window (K covers every filter)."""
    global _FBB
    if _FBB is not None: return _FBB
    fc = F0B * 2 ** (np.arange(-1, NB_BASS_ALL + 1) / BPO); K = int(np.ceil(fc[-1] * NLB / SR)) + 2; k = np.arange(K) * SR / NLB
    W = np.zeros((NB_BASS_ALL, K))
    for j in range(NB_BASS_ALL):
        lo, c, hi = fc[j], fc[j + 1], fc[j + 2]
        w = np.clip(np.minimum((k - lo) / (c - lo), (hi - k) / (hi - c)), 0, None)
        kc = c * NLB / SR; i0 = int(np.floor(kc)); fr = kc - i0
        if w.sum() < 0.5: w = np.zeros(len(k)); w[i0] = 1 - fr; w[i0 + 1] = fr
        W[j] = w / w.sum()
    _FBB = W.astype(np.float32); return _FBB

def bass_spec(y):
    """(frames, 94) bass spectrogram of mono 44.1 kHz audio; frames centred where kt_extract.logspec's are."""
    W = filterbank_bass(); K = W.shape[1]
    pad = NLB // 2; y = np.concatenate([np.zeros(pad, np.float32), np.asarray(y, np.float32), np.zeros(pad, np.float32)])
    n = 1 + (len(y) - NLB) // HL; win = np.hanning(NLB + 1)[:-1].astype(np.float32); out = np.zeros((n, NB_BASS_ALL), np.float32)
    view = np.lib.stride_tricks.sliding_window_view(y, NLB)[::HL][:n]
    for a in range(0, n, 32):
        X = np.abs(np.fft.rfft(view[a:a + 32] * win, axis=1)[:, :K]).astype(np.float32) / LEVEL
        out[a:a + 32] = np.log1p(X @ W.T)
    return out

def crop_bass(B, shift=0): return B[:, BASE_B - 2 * shift: BASE_B - 2 * shift + NB_BASS]

def _decode(kind, path):
    """the audio exactly as the recording's main spectrogram was made from it."""
    import soundfile as sf, librosa
    if kind == "test":
        import key_parity as KP; return KP.load44(path)[0]
    y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
    if sr != 44100: y = librosa.resample(y, orig_sr=sr, target_sr=44100, res_type="soxr_hq")
    if kind == "real":                                                    # kt_ship.feat_one: a loop repeated to 24 s
        if len(y) / 44100 < 0.75: raise ValueError("shorter than 0.75 s")
        y = np.tile(y, int(np.ceil(24 * 44100 / len(y))))[:max(len(y), 24 * 44100)]
    return y

def _feat_one(job):
    cid, kind, path, Lpath = job
    import kt_extract as KE
    out = os.path.join(CACHE, "x22b", cid + ".npz")
    if os.path.exists(out): return cid, None
    try:
        y = _decode(kind, path)
        if kind == "test" and not os.path.exists(Lpath):                  # kt_x10._test_one's main spectrogram, the same decode
            np.savez_compressed(Lpath + ".tmp.npz", L=KE.logspec(y).astype(np.float16), dur=np.float32(len(y) / 44100)); os.replace(Lpath + ".tmp.npz", Lpath)
        B = bass_spec(y); nL = np.load(Lpath)["L"].shape[0]
        if B.shape[0] != nL: return cid, f"frames {B.shape[0]} against {nL}"
        np.savez_compressed(out + ".tmp.npz", B=B.astype(np.float16)); os.replace(out + ".tmp.npz", out); return cid, None
    except Exception as ex:
        return cid, str(ex)[:60]

def training_rows():
    """the human-labelled recordings (training and validation) and the 2,000 pseudo-labelled clips, as kt_x4.py cnn mix
    draws them."""
    import kt_ship as KS, kt_x4 as X4
    real = KS.load_real(); paths = {**{s: os.path.join(KS.FSL, "audio", s + ".wav") for s in KS.fsl_usable()}, **{s: v["path"] for s, v in {**KS.fmak_usable(), **KS.wtc_usable()}.items()}}
    rng = np.random.default_rng(0)
    pse = [r for r in X4.load_open() if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]
    return real, pse, paths, rng                                          # rng: after the draw, as kt_x4.main_cnn goes on with it

def main_feats(n):
    from multiprocessing import Pool
    import kt_x9, kt_x4 as X4
    for d in ("x22b", "feat"): os.makedirs(os.path.join(CACHE, d), exist_ok=True)
    real, pse, paths, _ = training_rows(); jobs = []
    for r in real: jobs.append((r["id"], "real", paths[r["id"]], os.path.join(CACHE, "fsl", r["id"] + ".npz")))
    for r in pse: jobs.append((r["id"], "open", os.path.join(X4.FMA, "audio", r["id"][4:] + ".mp3"), r["path"]))
    todo = {}
    for s in ("mtg", "gs"):
        for c in kt.load(s): todo.setdefault(c["id"], c["path"])
    todo.update(kt_x9.gtzan_recordings(DATA))
    for cid, p in sorted(todo.items()): jobs.append((cid, "test", p, os.path.join(CACHE, "feat", cid + ".npz")))
    bad = []; t0 = time.time()
    with Pool(n) as pool:
        for k, (cid, err) in enumerate(pool.imap_unordered(_feat_one, jobs, chunksize=4), 1):
            if err: bad.append((cid, err))
            if k % 500 == 0: print(f"  {k}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    print(f"recordings {len(jobs)} (human-labelled {len(real)}, pseudo-labelled {len(pse)}, test {len(todo)}), not read {len(bad)} {bad[:3]}")

# ------------------------------------------------------------------------------------------------ the model
def bass_net():
    """kt_cnn.Net with the bass branch (see the top). Built in this order: the main path (so it draws the same random
    numbers as the shipped recipe's model), then the branch, then the joint last layer."""
    import torch, torch.nn as nn, torch.nn.functional as Fn, kt_cnn as C
    class BassNet(nn.Module):
        def __init__(self, drop=C.DROP):
            super().__init__()
            self.main = C.Net()
            def block(i, o, k1=3):
                return nn.Sequential(nn.Conv2d(i, o, k1, padding=k1 // 2, bias=False), nn.BatchNorm2d(o), nn.ELU(),
                                     nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ELU())
            self.bnorm = nn.BatchNorm2d(1)
            self.c1, self.c2, self.c3 = block(1, 8, 5), block(8, 16), block(16, 16)
            self.bdrop = nn.Dropout2d(drop)
            self.bproj = nn.Conv2d(16, 24, (1, NB_BASS), bias=False); self.bpbn = nn.BatchNorm2d(24)
            self.out = nn.Conv2d(48 + 24, 24, 1)
            self.main.out = None                                          # replaced by the joint last layer
        def forward(self, x, b):                                          # x: (N, 1, T, 126); b: (N, 1, T, 72)
            m = self.main; x = m.norm(x)
            x = m.drop(Fn.max_pool2d(m.b1(x), 2)); x = m.drop(Fn.max_pool2d(m.b2(x), 2)); x = m.drop(Fn.max_pool2d(m.b3(x), 2)); x = m.drop(m.b4(x))
            x = Fn.elu(m.pbn(m.proj(x)))                                  # (N, 48, T/8, 1)
            b = self.bnorm(b)
            for blk in (self.c1, self.c2, self.c3): b = self.bdrop(Fn.max_pool2d(blk(b), (2, 1)))
            b = Fn.elu(self.bpbn(self.bproj(b)))                          # (N, 24, T/8, 1)
            return self.out(torch.cat([x, b], dim=1)).mean(dim=(2, 3))
    return BassNet()

def folded_bass(model):
    """the numbers as a reader loads them, float16: kt_x4.folded's order for the main path up to its projection, then
    the bass input's scale and shift, the branch's six convolutions and its projection (batch normalisation folded in),
    then the joint last layer."""
    import torch
    def bn(b): sc = b.weight / torch.sqrt(b.running_var + b.eps); return sc, b.bias - b.running_mean * sc
    m = model.main; out = []; sc, sh = bn(m.norm); out += [sc.detach().numpy().ravel(), sh.detach().numpy().ravel()]
    for blk in (m.b1, m.b2, m.b3, m.b4):
        for ci, bi in ((0, 1), (3, 4)):
            sc, sh = bn(blk[bi]); out += [(blk[ci].weight * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    sc, sh = bn(m.pbn); out += [(m.proj.weight * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    sc, sh = bn(model.bnorm); out += [sc.detach().numpy().ravel(), sh.detach().numpy().ravel()]
    for blk in (model.c1, model.c2, model.c3):
        for ci, bi in ((0, 1), (3, 4)):
            sc, sh = bn(blk[bi]); out += [(blk[ci].weight * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    sc, sh = bn(model.bpbn); out += [(model.bproj.weight * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    out += [model.out.weight.detach().numpy().ravel(), model.out.bias.detach().numpy().ravel()]
    return np.concatenate(out).astype(np.float16)

MAIN_SHAPES = [(12, 1, 5, 5), (12, 12, 3, 3), (24, 12, 3, 3), (24, 24, 3, 3), (48, 24, 3, 3), (48, 48, 3, 3), (96, 48, 3, 3), (96, 96, 3, 3), (48, 96, 1, 15)]
BASS_SHAPES = [(8, 1, 5, 5), (8, 8, 3, 3), (16, 8, 3, 3), (16, 16, 3, 3), (16, 16, 3, 3), (16, 16, 3, 3), (24, 16, 1, NB_BASS)]
OUT_SHAPE = (24, 72, 1, 1)

def shipped_scores_bass(L126, B72, flat):
    """(24,) scores of one recording from the folded float16 numbers, read as LearnedKey.swift reads the shipped model:
    stretches of 600 frames (the same stretches of both inputs), each stretch's mean score weighed by its length."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    v = torch.from_numpy(flat.astype(np.float32)); at = 0
    def take(n):
        nonlocal at; t = v[at:at + n]; at += n; return t
    def layer(o, i, kh, kw): return take(o * i * kh * kw).reshape(o, i, kh, kw), take(o)
    s0, h0 = take(1), take(1); ML = [layer(*s) for s in MAIN_SHAPES]; s1, h1 = take(1), take(1); BL = [layer(*s) for s in BASS_SHAPES]; OW = layer(*OUT_SHAPE)
    assert at == len(v)
    def stretch(x, b):
        x = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None, None] * s0 + h0
        for blk in range(4):
            for j in (0, 1):
                w, bb = ML[2 * blk + j]; x = Fn.elu(Fn.conv2d(x, w, bb, padding=(w.shape[2] // 2, w.shape[3] // 2)))
            if blk < 3: x = Fn.max_pool2d(x, 2)
        x = Fn.elu(Fn.conv2d(x, *ML[8]))
        b = torch.from_numpy(np.ascontiguousarray(b, dtype=np.float32))[None, None] * s1 + h1
        for blk in range(3):
            for j in (0, 1):
                w, bb = BL[2 * blk + j]; b = Fn.elu(Fn.conv2d(b, w, bb, padding=(w.shape[2] // 2, w.shape[3] // 2)))
            b = Fn.max_pool2d(b, (2, 1))
        b = Fn.elu(Fn.conv2d(b, *BL[6]))
        return Fn.conv2d(torch.cat([x, b], dim=1), *OW).mean(dim=(2, 3))[0].numpy().astype(np.float64)
    n = L126.shape[0]
    if n < 8: return None
    tot = np.zeros(24); wsum = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(X4.STRETCH, n - a)
            if m < X4.SHORTEST and a > 0: break
            tot += stretch(L126[a:a + m], B72[a:a + m]) * m; wsum += m; a += m
    return tot / wsum

# ------------------------------------------------------------------------------------------------ training
def _state_path(recipe, seed): return os.path.join(CACHE, f"x22_{recipe}_{seed}.state.pt")

def main_train(recipe, seed, threads):
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]; bass = recipe == "bass"
    real, pse, _, rng0 = training_rows(); real = KS.with_L(real)
    for r in pse: r["L"] = np.load(r["path"])["L"]
    if bass:
        for r in real + pse: r["B"] = np.load(os.path.join(CACHE, "x22b", r["id"] + ".npz"))["B"]
    va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    build = bass_net if bass else C.Net
    if seed == "400": model = build(); torch.manual_seed(400); rng = rng0                           # exactly kt_x4.main_cnn's order
    else: torch.manual_seed(ts); model = build(); rng = np.random.default_rng(ns)
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    per_pass = (len(tr) + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    print(f"[{recipe} {seed}] human-labelled {H}, pseudo-labelled {len(pse)}, validation {len(va)}; training mix {100 * tm:.1f} % minor; {steps} steps; numbers {sum(p.numel() for p in model.parameters())}", flush=True)
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32); XB = np.zeros((len(rows), 1, C.SNIP, NB_BASS), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            if bass:
                Bc = crop_bass(r["B"], s); XB[i, 0] = Bc[t0:t0 + C.SNIP] if n >= C.SNIP else np.resize(Bc, (C.SNIP, NB_BASS))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y), torch.from_numpy(XB)
    def fwd(X, XB): return model(X, XB) if bass else model(X)
    @torch.no_grad()
    def validate():
        model.eval(); hit = 0
        for r, y in zip(va, yv):
            x = torch.from_numpy(C.crop(r["L"]).astype(np.float32))[None, None]
            xb = torch.from_numpy(crop_bass(r["B"]).astype(np.float32))[None, None] if bass else None
            hit += int(fwd(x, xb)[0].argmax()) == y
        model.train(); return hit / len(va)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); start = 1; spent = 0.0; sp = _state_path(recipe, seed)
    if os.path.exists(sp):                                                # pick up where a stopped run saved itself
        st = torch.load(sp, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"]); best = st["best"]; start = st["epoch"] + 1; spent = st["seconds"]
        print(f"[{recipe} {seed}] resumed after pass {st['epoch']}", flush=True)
    t0 = time.time() - spent; model.train()
    for ep in range(start, C.EPOCHS + 1):
        order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y, XB = make([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * Fn.log_softmax(fwd(X, XB), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = validate()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            print(f"[{recipe} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state(),
                        "best": best, "epoch": ep, "seconds": time.time() - t0}, sp + ".tmp"); os.replace(sp + ".tmp", sp)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), os.path.join(CACHE, f"x22_{recipe}_{seed}.pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "numpy": np.__version__,
               "pseudo_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in pse)).encode()).hexdigest(),
               "human_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr_real)).encode()).hexdigest()},
              open(os.path.join(CACHE, f"x22_{recipe}_{seed}.json"), "w"))

# ------------------------------------------------------------------------------------------------ reading as shipped
def apple_of(source):
    return {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, f"x9_{source}_apple.tsv")), delimiter="\t")}

def outside(name):
    """(ids, labels as written, keys 0..23, Apple's keys or -1) of one test set, in its sheet's order."""
    if name == "mtg":
        import kt_x5; c = kt_x5.the_clips(); return [x[0] for x in c], [x[1] for x in c], np.array([kt.key_of(x[1]) for x in c]), np.array([kt.key_of(x[2]) for x in c])
    f, col, ap = {"gs": ("x_clips_gs_key.tsv", "key", "giantsteps"), "gtzan": ("x9_gtzan.tsv", "label", "gtzan")}[name]
    rows = [r for r in csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t") if kt.key_of(r[col]) is not None]; a = apple_of(ap)
    ak = lambda i: kt.key_of(a.get(i, "")) if kt.key_of(a.get(i, "")) is not None else -1
    return [r["id"] for r in rows], [r[col] for r in rows], np.array([kt.key_of(r[col]) for r in rows]), np.array([ak(r["id"]) for r in rows])

def _read_model(job):
    """one model, read as shipped on the validation recordings (its temperature) and the three test sets -> its final
    24 probabilities per clip."""
    tag, recipe, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    Bof = lambda cid: crop_bass(np.load(os.path.join(CACHE, "x22b", cid + ".npz"))["B"].astype(np.float32))
    if tag == "S": flat, lean, T = X10.published(); info = {"lean": lean, "temperature": T}
    else:
        info = json.load(open(os.path.join(CACHE, f"x22_{recipe}_{seed}.json"))); tm = info["train_minor"]
        lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        model = bass_net() if recipe == "bass" else C.Net(); model.load_state_dict(torch.load(os.path.join(CACHE, f"x22_{recipe}_{seed}.pt"))); model.eval()
        flat = folded_bass(model) if recipe == "bass" else X4.folded(model)
    def scores(cid, L):
        L = C.crop(L.astype(np.float32))
        return shipped_scores_bass(L, Bof(cid), flat) if recipe == "bass" else X4.shipped_scores(L, flat)
    if tag != "S":
        va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
        lp = np.array([X10.logp(scores(r["id"], r["L"])) for r in va]); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
        info.update(lean=lean, temperature=T, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS:
        ids = outside(name)[0]
        out[name] = np.array([X4.shipped_probs(X10.logp(scores(i, np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"])), lean, T) for i in ids])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    jobs = [("S", "shipped", None)] + [(t, r, s) for t, r, s in RUNS if os.path.exists(os.path.join(CACHE, f"x22_{r}_{s}.pt"))]; got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(os.path.join(CACHE, "x22_models.json"), "w"), indent=1)
    for name, _ in SETS:
        ids, labels, y, apple = outside(name); others = [t for t, _, _ in RUNS if t != CAND and t in got]
        head = ["id", "label", "apple"] + [f"S {kt.key_name(k)}" for k in range(24)] + [f"{CAND} {kt.key_name(k)}" for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x22_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for x in got["S"][0][name][i]] + [f"{x:.6f}" for x in got[CAND][0][name][i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x22_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ cost
def macs(shapes_at):
    """multiply-adds a frame of input: (out, in, kh, kw, share of the input's frames, frequency positions)."""
    return sum(o * i * kh * kw * fr * nf for o, i, kh, kw, fr, nf in shapes_at)

def main_cost():
    import torch, kt_cnn as C, kt_x4 as X4
    torch.set_num_threads(1)
    m0 = C.Net(); m1 = bass_net(); n0 = sum(p.numel() for p in m0.parameters()); n1 = sum(p.numel() for p in m1.parameters())
    f0 = X4.folded(m0.eval()); f1_ = folded_bass(m1.eval())
    main = [(12, 1, 5, 5, 1, 126), (12, 12, 3, 3, 1, 126), (24, 12, 3, 3, 1 / 2, 63), (24, 24, 3, 3, 1 / 2, 63), (48, 24, 3, 3, 1 / 4, 31), (48, 48, 3, 3, 1 / 4, 31),
            (96, 48, 3, 3, 1 / 8, 15), (96, 96, 3, 3, 1 / 8, 15), (48, 96, 1, 15, 1 / 8, 1)]
    br = [(8, 1, 5, 5, 1, 72), (8, 8, 3, 3, 1, 72), (16, 8, 3, 3, 1 / 2, 72), (16, 16, 3, 3, 1 / 2, 72), (16, 16, 3, 3, 1 / 4, 72), (16, 16, 3, 3, 1 / 4, 72), (24, 16, 1, 72, 1 / 8, 1)]
    a0 = macs(main + [(24, 48, 1, 1, 1 / 8, 1)]); a1 = macs(main + br + [(24, 72, 1, 1, 1 / 8, 1)])
    rng = np.random.default_rng(0); T = 1500; L = rng.random((T, 126)).astype(np.float32); B = rng.random((T, 72)).astype(np.float32); y = rng.standard_normal(300 * 44100).astype(np.float32) * 0.1
    def clock(f, k=3):
        best = 1e9
        for _ in range(k): t = time.time(); f(); best = min(best, time.time() - t)
        return best
    import kt_extract as KE
    t_main = clock(lambda: X4.shipped_scores(L, f0)); t_bass = clock(lambda: shipped_scores_bass(L, B, f1_)); t_spec = clock(lambda: KE.logspec(y), 1); t_bspec = clock(lambda: bass_spec(y), 1)
    print(f"numbers: shipped {n0:,} ({len(f0) * 2:,} bytes as 16-bit), bass {n1:,} ({len(f1_) * 2:,} bytes), added {n1 - n0:,} ({100 * (n1 - n0) / n0:+.1f} percent)")
    print(f"multiply-adds a frame of input: shipped {a0 / 1e3:,.0f} thousand, bass {a1 / 1e3:,.0f} thousand ({100 * (a1 - a0) / a0:+.1f} percent)")
    print(f"a five-minute song (1,500 frames), one thread of this machine, Python and PyTorch: the model as shipped {t_main:.2f} s, with the bass branch {t_bass:.2f} s; "
          f"main spectrogram {t_spec:.2f} s, bass spectrogram {t_bspec:.2f} s (NumPy FFT)")
    return {"numbers": (n0, n1), "macs": (a0, a1), "seconds": (t_main, t_bass, t_spec, t_bspec)}

# ------------------------------------------------------------------------------------------------ the tables
def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x22_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x22_clips_{name}.tsv: the clips or labels are not the fixed ones")
    D = {"y": y, "apple": apple, "has": apple >= 0, "P": {}, "top": {}, "conf": {}, "ids": ids}
    for t in ("S", CAND):
        P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"][t] = P; D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
    for t, _, _ in RUNS:
        if t != CAND and f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    Ps = D["P"]["S"]; D["unsure"] = (Ps.max(1) < 0.5) & ((Ps[:, :12] + Ps[:, 12:]).max(1) < 0.5)
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x is None or x != x else f"{x:.1f}"

def measures(y, top, conf=None):
    """one reader on a set of clips. conf None: a reader that gives every clip a key (Apple)."""
    import kt_x19 as X19
    n = len(y); shown = np.ones(n, bool) if conf is None else conf >= 0.5; ok = top == y; ma = y < 12; home = top % 12 == y % 12; m = {}
    m["shown"] = pct(shown.sum(), n); m["right"] = pct(ok[shown].sum(), shown.sum()); m["exact"] = pct(ok.sum(), n); m["home"] = pct(home.sum(), n)
    m["scale"] = pct((X19.scale(top) == X19.scale(y)).sum(), n)
    m["mode_maj"] = pct((ok & ma).sum(), (home & ma).sum()); m["mode_min"] = pct((ok & ~ma).sum(), (home & ~ma).sum()); m["mode_mean"] = (m["mode_maj"] + m["mode_min"]) / 2
    k = X19.kind(top, y)
    for i, nm in enumerate(X19.KINDS): m["kind" + str(i)] = pct((k == i).sum(), n)
    return m

def main_tables():
    import kt_x5 as X5, kt_x19 as X19
    out = []; models = json.load(open(os.path.join(CACHE, "x22_models.json"))) if os.path.exists(os.path.join(CACHE, "x22_models.json")) else {}
    Ds = {name: sheet(name) for name, _ in SETS}; tags = ["S"] + [t for t, _, _ in RUNS if all(t in D["top"] for D in Ds.values())]
    R = [t for t in tags if t[0] == "R"]; Bs = [t for t in tags if t[0] == "B"]
    names = {"S": "Published file (S)", CAND: f"Candidate ({CAND})"}
    short = dict(SETS)
    def over(only=None, unsure=False):
        """y, Apple, each reader's top key and confidence over the clips with an Apple key (one set or all)."""
        y, a, top, conf = [], [], collections.defaultdict(list), collections.defaultdict(list)
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sel = D["has"] & (D["unsure"] if unsure else True); y += list(D["y"][sel]); a += list(D["apple"][sel])
            for t in tags: top[t] += list(D["top"][t][sel]); conf[t] += list(D["conf"][t][sel])
        return np.array(y), np.array(a), {t: np.array(v) for t, v in top.items()}, {t: np.array(v) for t, v in conf.items()}
    def pooled(t, sel=None, only=None):
        d, a = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sh = D["has"] & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True)
            d += list((D["top"][t] == D["y"])[sh]); a += list((D["apple"] == D["y"])[sh])
        return X5.compare(d, a)
    def spread_cells(vals_R, vals_B):
        cells = " | ".join(f1(vals_R[t]) for t in R) + f" | {f1(np.mean([vals_R[t] for t in R]))} | {f1(max(vals_R[t] for t in R) - min(vals_R[t] for t in R))} | "
        cells += " | ".join(f1(vals_B[t]) for t in Bs) + f" | {f1(np.mean([vals_B[t] for t in Bs]))} | {f1(max(vals_B[t] for t in Bs) - min(vals_B[t] for t in Bs))} | "
        return cells + f"{np.mean([vals_B[t] for t in Bs]) - np.mean([vals_R[t] for t in R]):+.1f}"
    RUNHEAD = "| Clips | Measure | Apple | S | " + " | ".join(R) + " | R mean | R spread | " + " | ".join(Bs) + " | B mean | B spread | B mean minus R mean |\n|---|---|" + "---:|" * (8 + len(R) + len(Bs))

    # the check of the set-up
    c = pooled("S"); M = over("mtg"); s = measures(M[0], M[2]["S"], M[3]["S"])
    out += ["### The check of the set-up", "", f"The published file read here, pooled: {c['n']:,} clips shown, right on {c['deckie']:.1f} percent against Apple's {c['apple']:.1f} (x6_apple_gs_results.md: 2,016 clips, 72.8 against 74.3).", ""]
    if "R0" in tags:
        r0 = measures(M[0], M[2]["R0"], M[3]["R0"]); ok = True
        out += ["| On MTG | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |", "|---|---:|---:|---:|"]
        for key, nm in (("shown", "a key shown, percent of clips"), ("right", "shown keys right"), ("exact", "every clip given a key: exact")):
            d = r0[key] - s[key]; ok = ok and abs(d) <= 1.0; out.append(f"| {nm} | {f1(s[key])} | {f1(r0[key])} | {d:+.1f} |")
        out += ["", "R0 is within 1.0 point of the published file on each of the three: the set-up is the shipped one." if ok else
                "R0 is more than 1.0 point from the published file on a checked measure: the retraining here is not the shipped file's exactly (see the spread of R0 to R2).", ""]

    # 1. the aimed part
    out += ["### 1. The part this is aimed at: the home note, every clip given a key", "",
            "Over the clips with an Apple key; every clip given the reader's likeliest key, shown or not (key trial X19's measure). \"S not sure\": the published file shows neither a key nor a home note. R: the shipped recipe retrained here; B: the bass recipe; 0, 1, 2 the seeds. Spread: highest minus lowest of three.", "", RUNHEAD]
    groups = [(None, False, "All three"), ("mtg", False, "MTG"), ("gs", False, "GiantSteps Key"), ("gtzan", False, "GTZAN"),
              (None, True, "All three, S not sure"), ("mtg", True, "MTG, S not sure"), ("gs", True, "GiantSteps Key, S not sure"), ("gtzan", True, "GTZAN, S not sure")]
    MS = {}
    for only, uns, lab in groups:
        y, a, top, conf = over(only, uns); ms = {t: measures(y, top[t], conf[t]) for t in tags}; ap = measures(y, a); MS[(only, uns)] = (ms, ap, len(y))
        for key, nm in (("home", "home note right"), ("scale", "scale right (the Camelot number)")):
            out.append(f"| {lab}, {len(y):,} | {nm} | {f1(ap[key])} | {f1(ms['S'][key])} | " + spread_cells({t: ms[t][key] for t in R}, {t: ms[t][key] for t in Bs}) + " |")
    out += ["", "Every answer by kind, percent of the 2,709 clips (every clip given a key):", "", RUNHEAD]
    ms, ap, nall = MS[(None, False)]
    for i, nm in enumerate(X19.KINDS):
        out.append(f"| All three, {nall:,} | {nm} | {f1(ap['kind' + str(i)])} | {f1(ms['S']['kind' + str(i)])} | " + spread_cells({t: ms[t]["kind" + str(i)] for t in R}, {t: ms[t]["kind" + str(i)] for t in Bs}) + " |")
    out += ["", "The same by set, the candidate beside the published file and Apple:", "", "| Set | Reader | " + " | ".join(k.capitalize() for k in X19.KINDS) + " |", "|---|---|" + "---:|" * 5]
    for only, _, lab in groups[:4]:
        ms, ap, n = MS[(only, False)]
        for nm, m in (("Apple", ap), ("S", ms["S"]), (CAND, ms[CAND])): out.append(f"| {lab}, {n:,} | {nm} | " + " | ".join(f1(m['kind' + str(i)]) for i in range(5)) + " |")
    out.append("")

    # 2. the main measure
    out += ["### 2. Main measure: against Apple, on the clips where the reader shows a key", "", X5.HEAD.format(what="Reader, set")]
    for t in ("S", CAND):
        for name, title in SETS: out.append(X5.row(f"{names[t]}, {title.split(',')[0]}", pooled(t, only=name)))
        out.append(X5.row(f"**{names[t]}, pooled**", pooled(t)))
        out.append(X5.row(f"{names[t]}, pooled, major-labelled", pooled(t, lambda y: y < 12)))
        out.append(X5.row(f"{names[t]}, pooled, minor-labelled", pooled(t, lambda y: y >= 12)))
    out += ["", "Every run, pooled:", "", X5.HEAD.format(what="Run")]
    P = {t: pooled(t) for t in tags}
    for t in tags: out.append(X5.row(t, P[t]))
    out.append("")

    # 3. each set and pooled
    out += ["### 3. The mode, the key and the share shown, each set and pooled", "", "Over the clips with an Apple key. Apple gives every clip a key.", "", RUNHEAD]
    for only, _, lab in groups[:4]:
        ms, ap, n = MS[(only, False)]
        for key, nm in (("shown", "a key shown, percent of clips"), ("right", "shown keys right"), ("exact", "the key right, every clip given a key"),
                        ("mode_maj", "mode right when the home note is right: major-labelled"), ("mode_min", "the same, minor-labelled"), ("mode_mean", "the same, mean of the two")):
            out.append(f"| {lab}, {n:,} | {nm} | {f1(ap[key])} | {f1(ms['S'][key])} | " + spread_cells({t: ms[t][key] for t in R}, {t: ms[t][key] for t in Bs}) + " |")
    out.append("")

    # the trained files
    if models:
        import kt_x10 as X10
        out += ["### The trained files (none committed)", "", "Each is remade by `python kt_x22.py train <recipe> <seed> --threads 1` and read by `python kt_x22.py read`.", "",
                "| Run | Command | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Numbers | Bytes | Hours | SHA-256 of the file (16-bit numbers, as read) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        if "S" in models: out.append(f"| S | the published file | | | | {models['S']['lean']:.4f} | {models['S']['temperature']:.4f} | 235,598 | 471,196 | | `{X10.MODEL_SHA256}` |")
        for t, r, sd in RUNS:
            if t in models:
                v = models[t]; out.append(f"| {t} | `train {r} {sd}` | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} | {100 * v['validation_exact_as_shipped']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['numbers']:,} | {v['bytes']:,} | {v['seconds'] / 3600:.1f} | `{v['sha256']}` |")
        out.append("")

    # the verdict
    ms_all = MS[(None, False)][0]; c = P[CAND]; ahead = c["diff"] > 0 and c["lo"] > 0
    out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|",
            f"| Ahead of Apple: {CAND}'s pooled difference above zero, interval excluding zero | {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {'yes' if ahead else 'no'} |"]
    verdicts = []
    if len(R) == 3 and len(Bs) == 3:
        rng_ = lambda v: f"{min(v):.1f} to {max(v):.1f}"
        for what, vB, vR, ruled in (("The home note right, every clip, pooled", [ms_all[t]["home"] for t in Bs], [ms_all[t]["home"] for t in R], True),
                                    ("The pooled difference with Apple on shown keys", [P[t]["diff"] for t in Bs], [P[t]["diff"] for t in R], True),
                                    ("The home note right where S is not sure, pooled (reported, not ruled on)", [MS[(None, True)][0][t]["home"] for t in Bs], [MS[(None, True)][0][t]["home"] for t in R], False),
                                    ("The scale right, every clip, pooled (reported, not ruled on)", [ms_all[t]["scale"] for t in Bs], [ms_all[t]["scale"] for t in R], False),
                                    ("The mode right given the home note, mean of major and minor, pooled (reported, not ruled on)", [ms_all[t]["mode_mean"] for t in Bs], [ms_all[t]["mode_mean"] for t in R], False)):
            g = min(vB) > max(vR); l = max(vB) < min(vR); v = "a gain" if g else "a loss" if l else "flat"
            out.append(f"| {what}: lowest B above highest R (gain), highest B below lowest R (loss) | B {rng_(vB)}; R {rng_(vR)} | {v} |")
            if ruled: verdicts.append(v)
        overall = "a gain" if "a gain" in verdicts and "a loss" not in verdicts else "a loss" if "a loss" in verdicts and "a gain" not in verdicts else "mixed" if "a gain" in verdicts else "flat"
        out += ["", f"**Ahead of Apple: {'yes' if ahead else 'no'}. The bass branch against the shipped design: on the home note {verdicts[0]}, on the main measure {verdicts[1]}.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X22: a dedicated ear for the bass\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "feats": main_feats(n)
    elif a[1] == "train": main_train(a[2], a[3], int(a[a.index("--threads") + 1]) if "--threads" in a else 1)
    elif a[1] == "read": main_read(n)
    elif a[1] == "cost": main_cost()
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
