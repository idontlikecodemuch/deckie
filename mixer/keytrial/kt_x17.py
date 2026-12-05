#!/usr/bin/env python3
"""Key trial X17: one set of weights for all twelve keys.

  python kt_x17.py selftest               the test that a shifted input gives exactly the shifted answer (made-up
                                          numbers, no audio, no trained model), and the shipped shape under the same
                                          test as a control; the design's size and reading time beside the shipped one's
  python kt_x17.py feats [--jobs 4]       spectrograms of the three test sets -> $CACHE/feat/<id>.npz
  python kt_x17.py train <design> <seed> [--threads 1]    design "shipped" (kt_x4.py cnn mix, unchanged) or "shared"
                                          (below); seed 400, 1 or 2 -> $CACHE/x17_<design>_<seed>.pt and .json
  python kt_x17.py read [--jobs 4]        every run read as shipped on the validation recordings and the three test
                                          sets -> x17_clips_mtg.tsv, x17_clips_gs.tsv, x17_clips_gtzan.tsv, x17_runs.tsv
  python kt_x17.py tables                 every table, from the sheets alone -> x17_shared_weights_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository and no model file is published.
The sheets hold clip ids, labels, Apple's key and the readers' probabilities.

FIXED BEFORE ANY TEST SCORE WAS LOOKED AT (Dec 5, 2026). Nothing below is fitted, tuned or chosen on the test clips
(MTG, GiantSteps Key, GTZAN). This text, the code of the design and its test were committed before any trained model
read a test clip.

THE QUESTION. The shipped model (kt_cnn.Net) has separate numbers for each of its 24 answers and for each height on
the pitch axis. It learns that a key moved up a semitone is the next key only from pitch-shifted copies of its
training recordings. This trial builds that fact into the model's shape and asks whether its shown keys then beat
Apple's on the same songs.

THE PRINCIPLE. The model's input is a picture: time across, pitch up, two rows to a semitone. A key is a home note,
one of twelve on a circle, and a mode. If every step of the model treats every height on the pitch axis alike, and
the last step wraps the pitch axis onto the circle of twelve, then sliding the picture up a semitone can do one thing
only to the answer: turn it one place round the circle. Nothing has to be learned for that, and no number in the
model belongs to one key. Three steps of the shipped model treat heights differently. Only those three are changed.

THE DESIGN ("shared"). kt_cnn.Net with its layers, widths (12, 24, 48, 96 feature maps), kernel sizes, batch
normalisation, ELU, dropout, time pooling and mean over time unchanged, except:
  1. The pitch axis is a ring. The 126 rows the shipped model reads (55 Hz to 2,093 Hz) are laid on a ring of 144
     rows, six octaves round; the 18 spare rows are silence (zeros). Every convolution wraps round the ring along
     pitch where the shipped one pads its top and bottom edge with zeros. (Along time nothing changes.) On a ring
     every height has the same neighbours, so a convolution's answer slides when its input slides.
  2. Pitch is pooled once. The shipped model halves the pitch axis three times, to steps of four semitones; a slide
     of one semitone is then a quarter of a step and the answer cannot slide with it. Here the first pooling takes two
     rows to one semitone and the other two poolings halve time only. From there the ring has 72 places, one a
     semitone.
  3. One pattern, slid round twelve places. The shipped model ends with a layer that reads all 15 remaining heights
     with separate numbers for each and then 24 separate outputs. Here the six octaves of the ring are averaged onto
     a circle of twelve places; one layer, twelve places wide, is slid round that circle (48 feature maps, as shipped);
     and one small layer gives two numbers at each place: major on this home note, minor on this home note. The 24
     scores are those two numbers at the twelve places. The mean over time and everything after it (the lean to
     minor, the temperature, the threshold) are as shipped.
  Folded as the shipped file is, it is 220,696 numbers (441,392 bytes as 16-bit floats) against 235,598. It does
  more arithmetic (the deeper layers keep 72 pitch places where the shipped ones keep 31 and 15); `selftest` prints
  how much. Every operation is one LearnedKey.swift already has (convolution, ELU, maximum pooling, mean), with
  wrap-round padding and the octave average added. No Swift toolchain was available here, so the port was not made.

THE TEST THAT THE ANSWER MOVES EXACTLY (`selftest`, and again on every trained "shared" run in `read`). A picture on
  the ring turned by two rows (one semitone), for every turn from 1 to 11 semitones: the 24 scores must be the
  unturned picture's scores moved that many places round, major with major and minor with minor, to rounding error
  (64-bit arithmetic: under 1e-9; the folded 16-bit numbers read in 32-bit arithmetic: under a thousandth of how far
  the twelve places differ). The picture has notes in it and the made-up model is alive, so the twelve places do
  differ. Two controls show the test can fail: the same model turned by one row (a quarter tone) and the shipped
  shape slid by a semitone must both miss by more than a tenth of that.
  WHAT THE TEST DOES NOT COVER. A real recording moved up a semitone is not the same picture slid: what was above
  2,093 Hz leaves the 126 rows and what was below 55 Hz enters. No model that reads a band can be exact about that.
  It is measured, not built in: on the validation recordings (never the test clips) each run reads the window at each
  of the recipe's shifts (-4 to +7 semitones); reported is the share of readings whose likeliest key is the unshifted
  reading's key moved by the shift, for both designs.

THE TRAINING, for both designs: kt_x4.py cnn mix, unchanged: the human-labelled recordings of the training uploaders
  and artists, the same 2,000 recordings whose key the untrained reader named, the same 30-second snippets, the
  same random window shifts of -4 to +7 semitones, optimiser, schedule, loss, 120 passes, validation every 4 passes
  on the validation recordings, the stopping rule (best validation exact from pass 40 on). The window shifts are
  kept for the shared design although its answer already moves with the picture: they still teach what enters and
  leaves at the band's edges, and keeping them leaves the model's shape as the only change. Lean: THE LEAN
  (x4_lean.json) against the training mix. Temperature: fitted as kt_x4.main_export fits it, on the validation
  recordings read as shipped. Read as shipped: batch normalisation folded in, numbers rounded to 16-bit floats, the
  recording read once in stretches of 600 frames, a key shown at 0.5.

THE RUNS. Each design trained three times in this environment, one thread each:
  R0, R1, R2: the shipped recipe (kt_cnn.Net); E0, E1, E2: the shared design. Seed "400" (R0, E0): the shipped
  seeds, in kt_x4.main_cnn's order (the model made, then torch.manual_seed(400); numpy default_rng(0) for the order,
  snippets and shifts). Seeds "1" and "2": torch.manual_seed and the training default_rng both 1, then 2, set before
  the model is made. The 2,000 recordings are always drawn with default_rng(0), as kt_x4 draws them.
  S is the published file (deckie-key-2b4fe8fa.f16, SHA-256 checked), read here by the same Python reference.
THE CANDIDATE, named here: E0. It is chosen by its seed, before training; nothing is chosen among the runs.

THE CLIPS. MTG: the 1,270 clips with a plain label and an Apple key (kt_x5.the_clips). GiantSteps Key: the 604 with a
  plain label (x_clips_gs_key.tsv); Apple's keys from x9_giantsteps_apple.tsv. GTZAN: the 837 with a key label
  (x9_gtzan.tsv); Apple's keys from x9_gtzan_apple.tsv. Right: home note and mode both match the label.

THE MEASURES.
  Main (kt_x9.py compare's measure). Pooled over the three sets, on the clips with an Apple key where the reader
    shows a key (its likeliest key's probability at least 0.5): the reader's share right minus Apple's on those same
    clips, kt_x5.compare's paired bootstrap interval (10,000 draws, seed 20261204) and exact sign test; the same on
    the major-labelled and on the minor-labelled clips; the same for each set alone. For E0, and beside it S and
    every other run.
    AHEAD OF APPLE: E0's pooled difference is above zero and its interval excludes zero.
    BEYOND ONE TRAINING'S LUCK (against the shipped recipe): each of E0, E1, E2 is above each of R0, R1, R2 on the
    pooled difference.
  The check before the comparison. S read here, pooled, must show a key on 2,016 clips and stand at 72.8 against
    Apple's 74.3 (x6_apple_gs_results.md) within 0.3 points and 10 clips (that figure was read by the Swift reader;
    this is its Python reference on a fresh decode). If not, the report says so and S's row here is the one to read.
  On each set, for every run: the share of clips shown a key and the share of those right; every clip given a key:
    exact, major-labelled, minor-labelled; the mode right when the home note is right (of the clips whose likeliest
    key has the label's home note, the share with the label's mode): major-labelled, minor-labelled, and the mean of
    those two.
  The twelve home notes. Every clip of the three sets given a key, grouped by the label's home note: the share with
    the exact key right and the share with the home note right, for S and every run; and how uneven each reader is:
    the gap between its best and worst home note and the standard deviation over the twelve.
  The spread. On every measure, the gap between the highest and lowest of R0 to R2 and of E0 to E2, and the mean
    of the E runs minus the mean of the R runs.

ADDED ON DEC 5, 2026, AFTER THE PLAN WAS COMMITTED AND BEFORE ANY TRAINED RUN HAD READ A TEST CLIP (nothing above
changes; nothing is chosen from these):
  * The machine was stopped with the three shared runs at pass 76 of 120; they were lost and were started again from
    nothing with the same seeds. The three shipped-recipe runs had finished. A run now keeps its state after every
    validation so that a stop cannot lose it (see main_train).
  * One more measure, asked for by the session that set this trial, after key trial X19
    (x19_three_parts_results.md) found that over every clip Apple's lead is the home note: for every run, on every
    clip given a key, the home note right, pooled over the clips Apple has read and on GiantSteps Key, beside
    Apple's; and the same on the clips where the published file is not sure (it shows neither a key nor a home note).
"""
import os, sys, csv, json, time, hashlib, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
RING, OCTAVES = 144, 6                                # rows on the ring (two to a semitone), octaves round it
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2)}   # name -> torch seed, numpy seed for training
RUNS = [("R0", "shipped", "400"), ("R1", "shipped", "1"), ("R2", "shipped", "2"), ("E0", "shared", "400"), ("E1", "shared", "1"), ("E2", "shared", "2")]
CANDIDATE = "E0"
SETS = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"))
SHAPES = [(12, 1, 5, 5), (12, 12, 3, 3), (24, 12, 3, 3), (24, 24, 3, 3), (48, 24, 3, 3), (48, 48, 3, 3), (96, 48, 3, 3), (96, 96, 3, 3), (48, 96, 1, 12), (2, 48, 1, 1)]
A_TO_C = -3          # the ring's place 0 is A (55 Hz); the answers are written from C: answer[c] = place[(c + 3) % 12]

# ------------------------------------------------------------------------------------------------ the design
def Shared(c=12, drop=0.2):
    """the shared design as a torch module; its forward takes what kt_cnn.Net takes, (N, 1, T, 126), and gives (N, 24)."""
    import torch, torch.nn as nn, torch.nn.functional as Fn
    class RingConv(nn.Module):
        """a convolution that wraps round the ring along pitch and pads with zeros along time."""
        def __init__(self, i, o, k):
            super().__init__(); self.k = k; self.conv = nn.Conv2d(i, o, k, padding=(k // 2, 0), bias=False)
        def forward(self, x): return self.conv(Fn.pad(x, (self.k // 2, self.k // 2, 0, 0), mode="circular"))
    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            def block(i, o, k1=3):
                return nn.Sequential(RingConv(i, o, k1), nn.BatchNorm2d(o), nn.ELU(), RingConv(o, o, 3), nn.BatchNorm2d(o), nn.ELU())
            self.norm = nn.BatchNorm2d(1)
            self.b1, self.b2, self.b3, self.b4 = block(1, c, 5), block(c, 2 * c), block(2 * c, 4 * c), block(4 * c, 8 * c)
            self.drop = nn.Dropout2d(drop)
            self.proj = nn.Conv2d(8 * c, 48, (1, 12), bias=False)             # one pattern, twelve places wide
            self.pbn = nn.BatchNorm2d(48)
            self.out = nn.Conv2d(48, 2, 1)                                    # major and minor on this home note
        def ring(self, x):                                                    # x: (N, 1, T, 144), a picture on the ring
            x = self.norm(x)
            x = self.drop(Fn.max_pool2d(self.b1(x), 2))                       # two rows to one semitone: 72 places
            x = self.drop(Fn.max_pool2d(self.b2(x), (2, 1)))                  # time only
            x = self.drop(Fn.max_pool2d(self.b3(x), (2, 1)))
            x = self.drop(self.b4(x))
            n, ch, t, f = x.shape
            x = x.reshape(n, ch, t, f // 12, 12).mean(3)                      # the octaves averaged onto the circle of twelve
            x = torch.cat([x, x[..., :11]], 3)                                # wrap, so the pattern slides right round
            y = self.out(Fn.elu(self.pbn(self.proj(x)))).mean(2)              # (N, 2, 12): mode by place, mean over time
            return torch.roll(y, A_TO_C, 2).reshape(n, 24)                    # 12 majors from C, then 12 minors from C
        def forward(self, x):                                                 # x: (N, 1, T, 126)
            return self.ring(Fn.pad(x, (0, RING - x.shape[3])))               # the spare rows are silence
    return Net()

def folded(model):
    """the shared design's numbers in the order `shared_scores` reads them, as float16 (as kt_x4.folded does for the
    shipped shape): the input's scale and shift, then each convolution with its batch normalisation folded in."""
    import torch
    def bn(b): sc = b.weight / torch.sqrt(b.running_var + b.eps); return sc, b.bias - b.running_mean * sc
    out = []; sc, sh = bn(model.norm); out += [sc.detach().numpy().ravel(), sh.detach().numpy().ravel()]
    for blk in (model.b1, model.b2, model.b3, model.b4):
        for ci, bi in ((0, 1), (3, 4)):
            sc, sh = bn(blk[bi]); out += [(blk[ci].conv.weight * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    sc, sh = bn(model.pbn); out += [(model.proj.weight * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    out += [model.out.weight.detach().numpy().ravel(), model.out.bias.detach().numpy().ravel()]
    return np.concatenate(out).astype(np.float16)

def shared_scores(L, flat, double=False):
    """(24,) scores of one spectrogram (frames, 126), or of a picture already on the ring (frames, 144), from the
    folded numbers: the shared design read as kt_x4.shipped_scores reads the shipped one (stretches of 600 frames)."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    dt = torch.float64 if double else torch.float32
    v = torch.from_numpy(flat.astype(np.float64)).to(dt); at = 2; layers = []
    for o, i, kh, kw in SHAPES:
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; layers.append((w, b))
    assert at == len(v)
    def conv(x, w, b): return Fn.conv2d(Fn.pad(x, (w.shape[3] // 2, w.shape[3] // 2, 0, 0), mode="circular"), w, b, padding=(w.shape[2] // 2, 0))
    def stretch(x):
        x = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float64)).to(dt)[None, None]
        x = Fn.pad(x, (0, RING - x.shape[3])) * v[0] + v[1]
        for blk in range(4):
            for j in (0, 1): x = Fn.elu(conv(x, *layers[2 * blk + j]))
            if blk == 0: x = Fn.max_pool2d(x, 2)
            elif blk < 3: x = Fn.max_pool2d(x, (2, 1))
        n, ch, t, f = x.shape; x = x.reshape(n, ch, t, f // 12, 12).mean(3); x = torch.cat([x, x[..., :11]], 3)
        y = Fn.conv2d(Fn.elu(Fn.conv2d(x, *layers[8])), *layers[9]).mean(2)
        return torch.roll(y, A_TO_C, 2).reshape(24).numpy().astype(np.float64)
    n = L.shape[0]
    if n < 8: return None
    tot = np.zeros(24); wsum = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(X4.STRETCH, n - a)
            if m < X4.SHORTEST and a > 0: break
            tot += stretch(L[a:a + m]) * m; wsum += m; a += m
    return tot / wsum

def turned(s24, k):
    """24 scores moved k places round the circle: major with major, minor with minor."""
    return np.concatenate([np.roll(s24[:12], k), np.roll(s24[12:], k)])

# ------------------------------------------------------------------------------------------------ the test
def ring_miss(flat, pic, double, rows_per_turn=2):
    """the largest miss, over turns of 1 to 11 steps, between the turned picture's scores and the unturned picture's
    scores moved round; and the scores' spread, to judge it by."""
    s0 = shared_scores(pic, flat, double); worst = 0.0
    for k in range(1, 12):
        worst = max(worst, float(np.abs(shared_scores(np.roll(pic, rows_per_turn * k, 1), flat, double) - turned(s0, k)).max()))
    return worst, float(min(np.ptp(s0[:12]), np.ptp(s0[12:])))           # how far the twelve places differ, within a mode

def test_picture(rng, frames, rows):
    """a made-up picture whose pitches differ: faint noise, and a few notes (a row and its overtones' rows) that come
    and go, so that the answers at the twelve places are not all alike and a wrong turn shows."""
    pic = 0.05 * rng.random((frames, RING))
    for note in (6, 14, 20, 38, 44, 62):                                       # rows of the notes' lowest partials
        on = rng.random(frames) < 0.7
        for h in (1, 2, 3, 4): pic[on, (note + int(round(24 * np.log2(h)))) % RING] += 2.0 / h
    return pic[:, :rows] if rows < RING else pic

def random_model(seed, make=None):
    """a model of made-up numbers that is alive: its batch normalisations take their statistics from made-up pictures
    (so no layer's output dies away) and then made-up scales and shifts (so none is a no-op)."""
    import torch
    torch.manual_seed(seed); m = (make or Shared)(); m.drop.p = 0.0; rng = np.random.default_rng(seed)
    bns = [mod for mod in m.modules() if isinstance(mod, torch.nn.BatchNorm2d)]
    for mod in bns: mod.momentum = 1.0
    m.train()
    with torch.no_grad(): m(torch.from_numpy(np.stack([test_picture(rng, 70, 126) for _ in range(8)]).astype(np.float32))[:, None])
    for mod in bns: mod.weight.data.uniform_(0.5, 1.5); mod.bias.data.normal_(0, 0.3)
    return m.eval()

def main_selftest():
    import torch, kt_cnn as C, kt_x4 as X4
    torch.set_num_threads(1); rng = np.random.default_rng(17); ok = True
    m = random_model(17); flat64 = np.concatenate([p.astype(np.float64) for p in [folded_exact(m)]]); flat16 = folded(m)
    pic = test_picture(rng, 70, RING)                                          # a picture that goes right round the ring
    # the module and the folded numbers must be the same model
    with torch.no_grad(): a = m.double().ring(torch.from_numpy(pic)[None, None])[0].numpy()
    b = shared_scores(pic, flat64, True); same = float(np.abs(a - b).max()); m.float()
    print(f"the module and its folded numbers agree to {same:.2e} (64-bit)"); ok &= same < 1e-9
    w64, sp = ring_miss(flat64, pic, True); print(f"turned 1 to 11 semitones, 64-bit arithmetic: largest miss {w64:.2e} (the twelve places differ by {sp:.3f})"); ok &= w64 < 1e-9 and sp > 0.01
    w32, sp = ring_miss(flat16, pic, False); print(f"turned 1 to 11 semitones, the 16-bit numbers read in 32-bit arithmetic: largest miss {w32:.2e} (the twelve places differ by {sp:.3f})"); ok &= w32 < 1e-3 * sp
    # through the 126-row door: a picture whose top 22 rows are silent, slid up k semitones with silence below
    L = np.zeros((70, 126)); L[:, :104] = test_picture(rng, 70, 104); s0 = shared_scores(L, flat64, True); w = 0.0
    for k in range(1, 12):
        Lk = np.zeros_like(L); Lk[:, 2 * k:104 + 2 * k] = L[:, :104]; w = max(w, float(np.abs(shared_scores(Lk, flat64, True) - turned(s0, k)).max()))
    print(f"126 rows, slid up 1 to 11 semitones inside the band: largest miss {w:.2e}"); ok &= w < 1e-9
    # long recordings are read in stretches: the same holds
    wl, _ = ring_miss(flat64, test_picture(rng, 1300, RING), True); print(f"a recording of 1,300 frames (three stretches): largest miss {wl:.2e}"); ok &= wl < 1e-9
    # controls: the test must be able to fail
    wq, sp = ring_miss(flat64, pic, True, rows_per_turn=1); print(f"control, turned by one row (a quarter tone) a step: largest miss {wq:.4f} (must miss)"); ok &= wq > 0.1 * sp
    net = random_model(17, C.Net)
    sflat = X4.folded(net); s0 = X4.shipped_scores(L.astype(np.float32), sflat); wc = 0.0
    for k in range(1, 12):
        Lk = np.zeros_like(L); Lk[:, 2 * k:104 + 2 * k] = L[:, :104]; wc = max(wc, float(np.abs(X4.shipped_scores(Lk.astype(np.float32), sflat) - turned(s0, k)).max()))
    print(f"control, the shipped shape (made-up numbers) on the same slid pictures: largest miss {wc:.4f} where the twelve places differ by {min(np.ptp(s0[:12]), np.ptp(s0[12:])):.4f} (must miss)"); ok &= wc > 0.1 * min(np.ptp(s0[:12]), np.ptp(s0[12:]))
    print("THE TEST PASSES: a shifted input gives exactly the shifted answer." if ok else "THE TEST FAILS.")
    cost(flat16, sflat)
    if not ok: sys.exit(1)

def folded_exact(model):
    """`folded` without the rounding to 16 bits (for the 64-bit test only)."""
    import torch
    def bn(b): sc = b.weight.double() / torch.sqrt(b.running_var.double() + b.eps); return sc, b.bias.double() - b.running_mean.double() * sc
    out = []; sc, sh = bn(model.norm); out += [sc.detach().numpy().ravel(), sh.detach().numpy().ravel()]
    for blk in (model.b1, model.b2, model.b3, model.b4):
        for ci, bi in ((0, 1), (3, 4)):
            sc, sh = bn(blk[bi]); out += [(blk[ci].conv.weight.double() * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    sc, sh = bn(model.pbn); out += [(model.proj.weight.double() * sc[:, None, None, None]).detach().numpy().ravel(), sh.detach().numpy().ravel()]
    out += [model.out.weight.double().detach().numpy().ravel(), model.out.bias.double().detach().numpy().ravel()]
    return np.concatenate(out)

def cost(flat, sflat):
    """size, multiplications and reading time of both shapes (the Python reference, one thread, model only)."""
    import kt_x4 as X4
    def mults(shapes, places):                                                # multiplications a frame of input
        return sum(o * i * kh * kw * p for (o, i, kh, kw), p in zip(shapes, places))
    ship = mults(X4.SHAPES, [126, 126, 63 / 2, 63 / 2, 31 / 4, 31 / 4, 15 / 8, 15 / 8, 1 / 8, 1 / 8])
    mine = mults(SHAPES, [144, 144, 72 / 2, 72 / 2, 72 / 4, 72 / 4, 72 / 8, 72 / 8, 12 / 8, 12 / 8])
    L = np.random.default_rng(0).random((600, 126)).astype(np.float32); t = {}
    for name, f, fl in (("shipped", X4.shipped_scores, sflat), ("shared", shared_scores, flat)):
        f(L, fl); t0 = time.time()
        for _ in range(5): f(L, fl)
        t[name] = (time.time() - t0) / 5
    print(f"size: shared {len(flat):,} numbers ({2 * len(flat):,} bytes as 16-bit floats), shipped {len(sflat):,} ({2 * len(sflat):,})")
    print(f"multiplications a frame: shared {mine / 1e6:.2f} million, shipped {ship / 1e6:.2f} million ({mine / ship:.1f} times)")
    print(f"a two-minute recording (600 frames), model only, one thread here: shared {t['shared']:.3f} s, shipped {t['shipped']:.3f} s ({t['shared'] / t['shipped']:.1f} times)")

# ------------------------------------------------------------------------------------------------ features
def outside(name):
    """(ids, labels as written, keys 0..23, Apple's keys or -1) of one test set, in its sheet's order."""
    import kt_x10 as X10
    if name == "gs":
        ids, labels, y, _ = X10.outside("gs"); ap = X10.apple_of("giantsteps")
        return ids, labels, y, np.array([kt.key_of(ap.get(i, "")) if kt.key_of(ap.get(i, "")) is not None else -1 for i in ids])
    return X10.outside(name)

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
    need = [i for name, _ in SETS for i in outside(name)[0]]
    print(f"test clips decoded {len(todo)}, not read {len(bad)} {bad[:3]}; of the {len(need)} clips the measures use, without a spectrogram: {sum(not os.path.exists(os.path.join(CACHE, 'feat', i + '.npz')) for i in need)}")

# ------------------------------------------------------------------------------------------------ training
def main_train(design, seed, threads):
    """kt_x4.main_cnn("mix") with the model's shape and the seeds as the only things that vary (see THE RUNS)."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]; make = C.Net if design == "shipped" else Shared
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va])
    rng = np.random.default_rng(0)
    opened = X4.load_open(with_L=True)
    pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]   # kt_x4's draw, always seed 0
    del opened
    if seed == "400": model = make(); torch.manual_seed(400)                 # exactly kt_x4.main_cnn's order
    else: torch.manual_seed(ts); model = make(); rng = np.random.default_rng(ns)
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    print(f"[{design} {seed}] human-labelled {len(tr_real)}, named by the untrained reader {len(pse)}, validation {len(va)}; training mix {100 * tm:.1f} % minor; numbers {sum(p.numel() for p in model.parameters()):,}", flush=True)
    def batch(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD)
    steps = C.EPOCHS * ((len(tr) + C.BATCH - 1) // C.BATCH); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time(); first = 1; spent = 0.0; resumed = 0
    # ADDED ON DEC 5, 2026, AFTER THE PLAN WAS COMMITTED AND BEFORE ANY TEST CLIP WAS READ: the machine was stopped
    # with the three shared runs at pass 76 of 120 and they were lost. A run now keeps its whole state (the model,
    # the optimiser, the schedule, both random generators, the best pass so far) after every validation, and a run
    # started again goes on from there with the same draws as an unbroken run. Nothing that is trained changes.
    ck = os.path.join(CACHE, f"x17_{design}_{seed}.state")
    if os.path.exists(ck):
        st = torch.load(ck, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"]); best = st["best"]; first = st["pass"] + 1; spent = st["seconds"]; resumed = st["resumed"] + 1
        print(f"[{design} {seed}] going on from pass {st['pass']}", flush=True)
    for ep in range(first, C.EPOCHS + 1):
        model.train(); order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = batch([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = float((C.predict(model, va).argmax(1) == yv).mean())
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {k: v.clone() for k, v in model.state_dict().items()}, ep)
            print(f"[{design} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {spent + time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state(),
                        "best": best, "pass": ep, "seconds": spent + time.time() - t0, "resumed": resumed}, ck + ".part"); os.replace(ck + ".part", ck)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), os.path.join(CACHE, f"x17_{design}_{seed}.pt"))
    json.dump({"design": design, "seed": seed, "human_labelled": len(tr_real), "named_by_reader": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2],
               "validation_exact": best[0], "seconds": spent + time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "resumed": resumed},
              open(os.path.join(CACHE, f"x17_{design}_{seed}.json"), "w"))
    if os.path.exists(ck): os.remove(ck)

# ------------------------------------------------------------------------------------------------ reading as shipped
def _read_model(job):
    """one run read as shipped (kt_x4.main_export's way) on the validation recordings (its temperature, and the
    window-shift measure) and on the three test sets."""
    tag, design, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    scores = shared_scores if design == "shared" else X4.shipped_scores
    va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
    if tag == "S": flat, lean, T = X10.published(); info = {"design": "shipped", "seed": "published", "sha256": X10.MODEL_SHA256, "numbers": int(len(flat)), "bytes": 2 * int(len(flat))}
    else:
        info = json.load(open(os.path.join(CACHE, f"x17_{design}_{seed}.json"))); tm = info["train_minor"]
        lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        model = (Shared if design == "shared" else C.Net)(); model.load_state_dict(torch.load(os.path.join(CACHE, f"x17_{design}_{seed}.pt"))); model.eval()
        flat = folded(model) if design == "shared" else X4.folded(model)
        Sv = np.array([scores(C.crop(r["L"].astype(np.float32)), flat) for r in va]); lp = Sv - Sv.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
        info.update(sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()))
    info.update(lean=lean, temperature=T)
    # a real window shift, on the validation recordings: does the likeliest key move with it?
    hit = tot = 0
    for r in va:
        k0 = int(X4.shipped_probs(scores(C.crop(r["L"].astype(np.float32)), flat), lean, T).argmax())
        for s in C.TTA:
            if s == 0: continue
            ks = int(X4.shipped_probs(scores(C.crop(r["L"].astype(np.float32), s), flat), lean, T).argmax()); tot += 1; hit += int(ks == (k0 % 12 + s) % 12 + 12 * (k0 // 12))
    info["window_shift_moves_key"] = hit / tot
    if design == "shared":                                                     # the exact test again, on trained numbers and real pictures
        worst = 0.0; spread = 1e9
        for r in va[:10]:
            pic = np.zeros((r["L"].shape[0], RING), np.float32); pic[:, :C.NB_MODEL] = C.crop(r["L"].astype(np.float32)); w, sp = ring_miss(flat, pic, False); worst = max(worst, w); spread = min(spread, sp)
        info["ring_turn_miss"] = worst; info["ring_turn_spread"] = spread          # spread: how far the twelve places differ
    out = {}
    for name, _ in SETS:
        out[name] = np.array([X4.shipped_probs(scores(C.crop(np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"].astype(np.float32)), flat), lean, T) for i in outside(name)[0]])
    return tag, out, info

RUNS_SHEET = os.path.join(kt.HERE, "x17_runs.tsv")
RUN_COLUMNS = ["run", "design", "seed", "stopped_at_pass", "validation_exact", "validation_exact_as_shipped", "lean", "temperature", "numbers", "bytes", "sha256",
               "window_shift_moves_key", "ring_turn_miss", "ring_turn_spread", "seconds", "threads", "torch"]

def main_read(n):
    from multiprocessing import Pool
    jobs = [("S", "shipped", None)] + [(t, d, s) for t, d, s in RUNS if os.path.exists(os.path.join(CACHE, f"x17_{d}_{s}.pt"))]
    if CANDIDATE not in [j[0] for j in jobs]: sys.exit("the candidate is not trained yet")
    got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    with open(RUNS_SHEET, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(RUN_COLUMNS)
        for t in ["S"] + [t for t, _, _ in RUNS]:
            if t in got: v = got[t][1]; w.writerow([t] + [("" if v.get(k) is None else f"{v[k]:.6g}" if isinstance(v[k], float) else v[k]) for k in RUN_COLUMNS[1:]])
    others = [t for t in ["S"] + [t for t, _, _ in RUNS] if t != CANDIDATE and t in got]
    for name, _ in SETS:
        ids, labels, y, apple = outside(name); Q = got[CANDIDATE][0][name]
        head = ["id", "label", "apple"] + [f"{CANDIDATE} {kt.key_name(k)}" for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        head.append("S answer"); P = got["S"][0][name]; ph = P[:, :12] + P[:, 12:]      # the published file's answer: key, home (note only) or none (not sure)
        s_answer = np.where(P.max(1) >= 0.5, "key", np.where(ph.max(1) >= 0.5, "home", "none"))
        with open(os.path.join(kt.HERE, f"x17_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for x in Q[i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row + [s_answer[i]])
        print(f"wrote x17_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ the tables
RESULTS = os.path.join(kt.HERE, "x17_shared_weights_results.md")
BEGIN, END = "<!-- tables: written by kt_x17.py tables; begin -->", "<!-- tables: end -->"
MAIN_SAYS = (2016, 72.8, 74.3)             # x6_apple_gs_results.md: the shipped model pooled, clips shown, Deckie, Apple

def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x17_clips_{name}.tsv")), delimiter="\t"))
    ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x17_clips_{name}.tsv: the clips or labels are not the fixed ones")
    P = np.array([[float(r[f"{CANDIDATE} {kt.key_name(k)}"]) for k in range(24)] for r in rows])
    D = {"ids": ids, "y": y, "apple": apple, "top": {CANDIDATE: P.argmax(1)}, "conf": {CANDIDATE: P.max(1)}, "s_answer": np.array([r["S answer"] for r in rows])}
    for t in ["S"] + [t for t, _, _ in RUNS]:
        if f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")

def measures(y, top, conf):
    shown = conf >= 0.5; ok = top == y; ma = y < 12; home = top % 12 == y % 12
    m = {"shown": pct(shown.sum(), len(y)), "right": pct(ok[shown].sum(), shown.sum()), "exact": pct(ok.sum(), len(y)), "major": pct(ok[ma].sum(), ma.sum()), "minor": pct(ok[~ma].sum(), (~ma).sum()),
         "home": pct(home.sum(), len(y)), "mode_major": pct(ok[ma].sum(), (home & ma).sum()), "mode_minor": pct(ok[~ma].sum(), (home & ~ma).sum())}
    m["mode_mean"] = (m["mode_major"] + m["mode_minor"]) / 2
    return m

MEASURES = (("shown", "a key shown, percent of clips"), ("right", "shown keys right"), ("exact", "every clip given a key: exact"), ("major", "the same, major-labelled"), ("minor", "the same, minor-labelled"),
            ("home", "every clip given a key: home note right"), ("mode_major", "mode right when the home note is right, major-labelled"), ("mode_minor", "the same, minor-labelled"), ("mode_mean", "the mean of those two"))

def main_tables():
    import kt_x5 as X5
    f1 = lambda x: "" if x is None or x != x else f"{x:.1f}"
    Ds = {name: sheet(name) for name, _ in SETS}; tags = [t for t in ["S"] + [t for t, _, _ in RUNS] if all(t in D["top"] for D in Ds.values())]
    Rs = [t for t in ("R0", "R1", "R2") if t in tags]; Es = [t for t in ("E0", "E1", "E2") if t in tags]; out = []
    def versus(t, sets=None, sel=None):
        d, a = [], []
        for name, _ in SETS:
            if sets and name not in sets: continue
            D = Ds[name]; sh = (D["apple"] >= 0) & (D["conf"][t] >= 0.5)
            if sel is not None: sh = sh & sel(D["y"])
            d += list((D["top"][t] == D["y"])[sh]); a += list((D["apple"] == D["y"])[sh])
        return X5.compare(d, a)
    MAJ, MIN = (lambda y: y < 12), (lambda y: y >= 12)
    # the check
    c = versus("S"); ok = abs(c["n"] - MAIN_SAYS[0]) <= 10 and abs(c["deckie"] - MAIN_SAYS[1]) <= 0.3 and abs(c["apple"] - MAIN_SAYS[2]) <= 0.3
    out += ["### The check before the comparison", "",
            f"The published file read here, pooled over the three sets: a key shown on {c['n']:,} clips with an Apple key, right on {c['deckie']:.1f} percent against Apple's {c['apple']:.1f} "
            f"(difference {X5.signed(c['diff'])}). On `main` (`x6_apple_gs_results.md`, read by the Swift reader): {MAIN_SAYS[0]:,} clips, {MAIN_SAYS[1]} against {MAIN_SAYS[2]}. "
            + ("The two agree within the tolerance fixed beforehand (10 clips, 0.3 points)." if ok else "THE TWO DIFFER BY MORE THAN THE TOLERANCE FIXED BEFOREHAND: read S's row here, not `main`'s figure."), ""]
    # the main measure
    out += ["### The main measure: shown keys against Apple's on the same clips, pooled over MTG, GiantSteps Key and GTZAN", "",
            "Clips with a plain label and an Apple key where the reader shows a key at 0.5. E0 is the candidate (the shared design); S is the published file.", "", X5.HEAD.format(what="Reader, clips")]
    for t, nm in ((CANDIDATE, "Candidate (E0)"), ("S", "Published file (S)")):
        for name, title in SETS: out.append(X5.row(f"{nm}, {title}", versus(t, (name,))))
        out.append(X5.row(f"**{nm}, pooled**", versus(t))); out.append(X5.row(f"{nm}, pooled, major-labelled", versus(t, sel=MAJ))); out.append(X5.row(f"{nm}, pooled, minor-labelled", versus(t, sel=MIN)))
    out += ["", "Every run, pooled (R: the shipped recipe retrained here; E: the shared design):", "",
            "| Run | Clips shown | Right, percent | Apple right, percent | Minus Apple, points | 95 percent interval | Sign test, p | Major-labelled, minus Apple | Minor-labelled, minus Apple |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    pooled = {}
    for t in tags:
        c = versus(t); a, b = versus(t, sel=MAJ), versus(t, sel=MIN); pooled[t] = (c["diff"], a["diff"], b["diff"])
        out.append(f"| {t} | {c['n']:,} | {c['deckie']:.1f} | {c['apple']:.1f} | {X5.signed(c['diff'])} | {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {X5.p_text(c['p'])} | {X5.signed(a['diff'])} | {X5.signed(b['diff'])} |")
    if Rs and Es:
        rng = lambda ts, k: f"{X5.signed(min(pooled[t][k] for t in ts))} to {X5.signed(max(pooled[t][k] for t in ts))}"
        out += ["", "| Pooled, minus Apple | The shipped recipe's runs (R) | The shared design's runs (E) | Mean of E minus mean of R |", "|---|---:|---:|---:|"]
        for k, nm in ((0, "all clips shown"), (1, "major-labelled"), (2, "minor-labelled")):
            out.append(f"| {nm} | {rng(Rs, k)} | {rng(Es, k)} | {X5.signed(np.mean([pooled[t][k] for t in Es]) - np.mean([pooled[t][k] for t in Rs]))} |")
    out.append("")
    # each set
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; ms = {t: measures(y, D["top"][t], D["conf"][t]) for t in tags}
        out += [f"### {title}, {len(y):,} clips ({int((y < 12).sum())} major-labelled, {int((y >= 12).sum())} minor-labelled)", "",
                "| Measure | " + " | ".join(tags) + " | R spread | E spread | Mean of E minus mean of R |", "|---|" + "---:|" * (len(tags) + 3)]
        for key, nm in MEASURES:
            R = [ms[t][key] for t in Rs]; E = [ms[t][key] for t in Es]
            out.append(f"| {nm} | " + " | ".join(f1(ms[t][key]) for t in tags) + f" | {f1(max(R) - min(R)) if len(R) > 1 else ''} | {f1(max(E) - min(E)) if len(E) > 1 else ''} | {X5.signed(np.mean(E) - np.mean(R)) if R and E else ''} |")
        ap = D["apple"] >= 0; a = measures(y[ap], D["apple"][ap], np.ones(int(ap.sum())))
        out += ["", f"Apple on the {int(ap.sum()):,} clips it gave a key (every clip given a key): exact {a['exact']:.1f}, major-labelled {a['major']:.1f}, minor-labelled {a['minor']:.1f}; "
                    f"mode right when the home note is right: major-labelled {a['mode_major']:.1f}, minor-labelled {a['mode_minor']:.1f}, mean {a['mode_mean']:.1f}.", ""]
    # the twelve home notes
    y = np.concatenate([Ds[n]["y"] for n, _ in SETS]); top = {t: np.concatenate([Ds[n]["top"][t] for n, _ in SETS]) for t in tags}
    for what, right in (("the exact key right", lambda t: top[t] == y), ("the home note right", lambda t: top[t] % 12 == y % 12)):
        out += [f"### The twelve home notes: {what}, percent (every clip of the three sets given a key, {len(y):,} clips)", "", "| Label's home note | Clips | " + " | ".join(tags) + " |", "|---|---:|" + "---:|" * len(tags)]
        per = {t: [pct(right(t)[y % 12 == h].sum(), (y % 12 == h).sum()) for h in range(12)] for t in tags}
        for h in range(12): out.append(f"| {kt.NOTE[h]} | {int((y % 12 == h).sum())} | " + " | ".join(f1(per[t][h]) for t in tags) + " |")
        out.append("| best minus worst | | " + " | ".join(f1(max(per[t]) - min(per[t])) for t in tags) + " |")
        out.append("| standard deviation over the twelve | | " + " | ".join(f1(float(np.std(per[t]))) for t in tags) + " |")
        out.append("")
    # ADDED (see the top): the home note on every clip, key trial X19's measure
    ap = np.concatenate([Ds[n]["apple"] for n, _ in SETS]); unsure = np.concatenate([Ds[n]["s_answer"] for n, _ in SETS]) == "none"; has = ap >= 0
    isgs = np.concatenate([np.full(len(Ds[n]["y"]), n == "gs") for n, _ in SETS])
    out += ["### Added: the home note right, every clip given a key (key trial X19's measure)", "",
            "Added on Dec 5, 2026, after the plan was committed and before any trained run had read a test clip. The clips are those Apple has read. \"Not sure\": the published file shows neither a key nor a home note.", "",
            "| Clips | Number | " + " | ".join(tags) + " | Apple |", "|---|---:|" + "---:|" * (len(tags) + 1)]
    for nm, sel in (("All three sets", has), ("GiantSteps Key", has & isgs), ("Where the published file is not sure, all three sets", has & unsure), ("Where the published file is not sure, GiantSteps Key", has & unsure & isgs)):
        out.append(f"| {nm} | {int(sel.sum()):,} | " + " | ".join(f1(pct((top[t] % 12 == y % 12)[sel].sum(), sel.sum())) for t in tags) + f" | {f1(pct((ap % 12 == y % 12)[sel].sum(), sel.sum()))} |")
    out.append("")
    # the runs
    if os.path.exists(RUNS_SHEET):
        rows = list(csv.DictReader(open(RUNS_SHEET), delimiter="\t")); g = lambda r, k, f=1.0, d=1: "" if r[k] == "" else f"{f * float(r[k]):.{d}f}"
        out += ["### The runs", "", "Each file is the run's numbers folded and rounded to 16-bit floats, as the shipped file is made; none is in the repository.", "",
                "| Run | Design | Remade by | Stopped at pass | Validation exact | The same, read as shipped | Lean | Temperature | Numbers | Bytes | A real window shift moves the key with it, percent | Training time, hours | SHA-256 of the file |",
                "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for r in rows:
            cmd = "the published file" if r["run"] == "S" else f"`kt_x17.py train {r['design']} {r['seed']} --threads {r['threads']}`"
            out.append(f"| {r['run']} | {r['design']} | {cmd} | {r['stopped_at_pass']} | {g(r, 'validation_exact', 100)} | {g(r, 'validation_exact_as_shipped', 100)} | {g(r, 'lean', 1, 4)} | {g(r, 'temperature', 1, 4)} | {int(r['numbers']):,} | {int(r['bytes']):,} | "
                       f"{g(r, 'window_shift_moves_key', 100)} | {g(r, 'seconds', 1 / 3600, 1)} | `{r['sha256']}` |")
        e = [r for r in rows if r["ring_turn_miss"] != ""]
        if e: out += ["", "The exact test on the trained shared runs (ten validation recordings laid on the ring and turned 1 to 11 semitones, the 16-bit numbers in 32-bit arithmetic): largest miss in any score "
                      + "; ".join(f"{r['run']} {float(r['ring_turn_miss']):.1e} where the twelve places differ by at least {float(r['ring_turn_spread']):.2f}" for r in e) + "."]
        out.append("")
    # the verdict
    c = versus(CANDIDATE); ahead = c["diff"] > 0 and c["lo"] > 0
    beyond = bool(Rs and Es) and min(pooled[t][0] for t in Es) > max(pooled[t][0] for t in Rs)
    out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|",
            f"| Ahead of Apple: E0's pooled difference above zero and its interval excluding zero | {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {'yes' if ahead else 'no'} |",
            f"| Beyond one training's luck: each of E0 to E2 above each of R0 to R2 on the pooled difference | E {', '.join(X5.signed(pooled[t][0]) for t in Es)}; R {', '.join(X5.signed(pooled[t][0]) for t in Rs)} | {'yes' if beyond else 'no'} |", "",
            f"**Ahead of Apple: {'yes' if ahead else 'no'}. Beyond one training's luck: {'yes' if beyond else 'no'}.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X17: one set of weights for all twelve keys\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "selftest": main_selftest()
    elif a[1] == "feats": main_feats(n)
    elif a[1] == "train": main_train(a[2], a[3], int(a[a.index("--threads") + 1]) if "--threads" in a else 1)
    elif a[1] == "read": main_read(n)
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
