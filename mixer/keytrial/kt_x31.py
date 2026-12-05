#!/usr/bin/env python3
"""Key trial X31: the published way of learning a song's key from music nobody has labelled, built as published.

  python kt_x31.py selftest                 the model moves its answer by exactly a semitone when the recording moves
                                            by one (and the loss is zero for a perfect answer); exits 1 if not
  python kt_x31.py pool [--jobs 4]          every open song of key trial X20's pool fetched once, its spectrogram kept
                                            and its audio deleted; the unlabelled pool with its exclusions
                                            -> $CACHE/x31_pool/<id>.npy, $CACHE/x31_pool.json
  python kt_x31.py pretrain <0|1|2> [--threads 1]   the no-label stage (resumes where it stopped) -> $CACHE/x31_pre_<n>.pt
  python kt_x31.py check <0|1|2>            the check fixed below, before any label is used; then the calibration
                                            -> $CACHE/x31_check_<n>.json
  python kt_x31.py train <R|UL> <0|1|2> [--threads 1]   the shipped recipe on the shipped model (R) or on the
                                            pretrained model (UL) (resumes) -> $CACHE/x31_<R|UL>_<n>.pt
  python kt_x31.py read [--jobs 4]          every reader on the three test sets, read as below -> x31_clips_<set>.tsv
  python kt_x31.py cost                     the model's size and reading time beside the shipped model's
  python kt_x31.py tables                   every table, from the sheets -> x31_as_published_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels, Apple's keys and readers' probabilities.

FIXED ON DEC 5, 2026, BEFORE ANY NO-LABEL TRAINING OR LABELLED TRAINING RAN AND BEFORE ANY TEST SCORE WAS LOOKED AT;
committed then. Nothing below is fitted, tuned or chosen on the test clips (MTG, GiantSteps Key, GTZAN). The only
things run before this was written: the data fetches, the speed of one training step (to set the step counts), and
the self-test.

THE PUBLISHED METHOD, read from the papers (and, for details the papers leave open, from S-KEY's code, which is MIT;
  its weights are non-commercial and were deleted unread; STONE's repository has no licence and was not read):
  STONE (Kong, Lostanlen, Meseguer-Brocal, Wong, Lagrange, Hennequin, ISMIR 2024, arXiv 2407.07408) and S-KEY (Kong,
  Meseguer-Brocal, Lostanlen, Lagrange, Hennequin, ICASSP 2025, arXiv 2501.12907).
  * The model ("ChromaNet"): a convolutional network over a log-frequency spectrogram with no pooling across pitch
    after the semitone, two output maps (major, minor) over the pitch axis, the mean over time, the pitch axis summed
    across octaves into 12 places, a batch normalisation with no learned numbers on each of the two maps, and a
    softmax over the 24 numbers. Its answer Y is a 12 x 2 table: Y[q, 0] the major key of scale q, Y[q, 1] the minor
    key of the same scale (three semitones below). lambda[q] = Y[q, 0] + Y[q, 1] is the scale; mu[m] = sum over q of
    Y[q, m] is the mode, which does not move with the pitch.
  * The scale part (STONE's loss, S-KEY eq. 1-2): two places A and B of one song, 15 s each, are in the same key; the
    same place read c + k semitones lower is in the key k semitones away. With z = the discrete Fourier coefficient of
    lambda at frequency 7 (the circle of fifths), D(y1, y2, k) = 1/2 |exp(-2 pi i 7 k / 12) - z1 conj(z2)|^2, and
    L_scale = D(A_c, B_c, 0) + D(A_c, A_c+k, k) + D(B_c, A_c+k, k). Its value with every answer undecided is 1.5.
  * The home part (S-KEY eq. 3-6): q_max = the likeliest scale of A and B together; u = the energy of each of the
    12 pitch classes in A and B at crop c (the input summed over octaves, averaged over time); the pseudo-label is
    major if u[q_max] > u[q_max - 3] (the major key's home note against the relative minor's), else minor;
    L_home = BCE(label, mu(A_c)) + BCE(label, mu(B_c)) + BCE(label, mu(A_c+k)).
  * The balance (S-KEY eq. 7): L_avg = (the batch's mean major share over A and B - 1/2)^2. (Eq. 7 as printed sums
    A and B, which cannot reach 1/2 balanced; the mean is used, as in S-KEY's code.)
  * L = L_scale + 1.5 L_home + 15 L_avg (S-KEY's weights; batch means), AdamW, learning rate 1e-3, a linear warm-up
    then a cosine fall (both papers). Pitch moves by cropping the spectrogram: c uniform over the crops, k uniform over
    -12..12 with c + k a crop (both papers).
  * Calibration (STONE 4.2, S-KEY III-B): the answer's places are only known up to a turn, and the two maps can sit a
    fifth apart, so each map is turned by one made recording: a C major scale with C major chords sets the major
    map, an A minor one the minor map.

WHAT IS BUILT HERE (kt_x31.ChromaNet; the numbers are in the code below):
  * Input: kt_extract's log-frequency spectrogram (24 bands to the octave, 5 frames a second, 148 bands from 36.7 Hz),
    a window of WIDTH_BINS = 120 bands (five octaves) at crop c of 0..14 semitones (bands 2c to 2c + 119). Read at
    C_DEP = 7: 55 Hz to 1.76 kHz. Crop c + 1 is the recording one semitone lower.
  * Seven convolution layers with batch normalisation and ELU, circular along the pitch axis (period five octaves),
    zero-padded in time; the pitch axis pooled once, from quarter tones to semitones; time pooled three times; one
    layer spans an octave, one links octaves (dilation 12); then a 1 x 1 layer to the two maps, the mean over time,
    the octave sum, the batch normalisation of each map with no learned numbers, and the 24 numbers. About 61,000
    numbers, about the shipped model's arithmetic. Not STONE's ConvNeXt layers (the papers give no layer sizes; this
    is sized for a phone and this machine's processors).
  * BY CONSTRUCTION, turning the five-octave window by two bands (one semitone) turns every layer's output by the same
    amount, and so turns the 12 scales by exactly one place: every operation is a convolution that wraps along pitch,
    a per-channel normalisation, a pointwise function, a pooling aligned to semitones, or a sum over octaves. `selftest`
    checks this on random numbers and on a trained model (largest difference under 1e-4). A real transposition (a crop
    one semitone over) differs from that turn only at the window's two edges; the check below measures how much.

THE UNLABELLED AUDIO (CC BY, CC0 or public domain only; each recording's source and licence is recorded in
  $CACHE/x31_pool.json; no label of any kind is read):
  * the Free Music Archive's open 30-second clips (letter X4's 8,352; fma/usable.json; kt_fetch.py fma);
  * every song of key trial X20's pool ($DATA/x20/x20_pool.tsv as `kt_x20.py lists` writes it; it reproduces the
    committed x20_test.tsv and x20_train.tsv exactly; 10,952 entries: the Free Music Archive's open whole tracks in
    club styles and the Internet Archive's netlabel releases, up to three songs a release), fetched once each by
    kt_x20's own rules (a song of 1.5 to 12 minutes); whatever is fetched is the pool, and the count is reported.
  Left out: every song of X20's sealed test batch and of its artists (as the pool already does); every song with a
  human key (FMAK); every recording by an artist of a human-labelled validation recording; a 30-second clip whose whole
  song is in the pool (the song is kept); recordings shorter than two places (30 s). One recording in HOLD (by a hash
  of its id) is held out for the check only. What the papers used: 60,000 songs (S-KEY 60k; STONE) and 1 million.

THE NO-LABEL STAGE (seed n of 0, 1, 2; torch and numpy seeded 3100 + n): PRE_STEPS = 8,000 steps of PRE_BATCH = 32
  recordings (256,000 draws of three views, about a twelfth of the papers' 60,000-song run; set by this machine's
  four processors: one step takes about 2 s on one, so a run takes about five hours) drawn
  in turn from a fresh shuffle of the training part of the pool each pass; each gives A and B (two places of SEG = 75
  frames, 15 s, that do not overlap) at crop c, and A again at crop c + k; dropout 0.1; AdamW (learning rate 1e-3,
  weight decay 0.01, PyTorch's default), WARM steps of linear warm-up, then a cosine fall to zero. State saved every
  CKPT steps; a run resumes where it stopped.

THE CHECK THAT THE NO-LABEL STAGE LEARNED ANYTHING, before any label is used, on the training side only: on the
  held-out unlabelled recordings, four fixed draws each (seed 31): two places at two crops; the share where the two
  likeliest scales agree once each is turned back by its crop. For the trained model and for the same network with
  its starting numbers (the floor). IT COUNTS AS HAVING LEARNED if at least 50 percent and at least 30 points above
  the floor. Read beside it, choosing nothing: the same place at two crops (how near exact a real transposition is),
  the mode (the larger of mu) the same at two places, the share of major answers. Whether or not it learned, the full
  cycle below is run and reported.

THE THREE READERS, fixed now:
  U   the no-label model alone (U0, U1, U2 from the three no-label trainings). Its 24 outputs are put in order by the
      calibration and nothing else: the two made recordings above (kt_three.synth, this repository's whole-number
      synthesiser; C major: eight slots of C2 under a C major chord with the scale C5 to C6 on top, then C F G C;
      A minor: the same on A with the natural minor scale, then Am Dm E Am; two seconds a slot). The calibration's
      turn of each map is the likeliest place of that map on that recording at C_DEP. These two recordings are the
      only labels U uses. U is read with its own probabilities: no lean, no temperature.
  UL  THE ONE CANDIDATE: the same model, its outputs in that order, then trained by the shipped recipe exactly as
      kt_x16.py's `shipped` runs it (the about 941 human-labelled training recordings of the split group % 5 != 0 and
      the 2,000 Free Music Archive clips labelled by the untrained reader, drawn as kt_x4 draws them; 120 passes;
      Adam, one-cycle learning rate to 1e-3, weight decay 1e-4; batches of 32 snippets of 30 s; a random shift of
      -4..+7 semitones, crop 7 - shift, the label turned with it; the pass kept by the validation recordings, from
      pass 40), starting from U_n's numbers: UL0 from U0 with seed 400, UL1 from U1 with seed 1, UL2 from U2 with seed 2.
      The candidate is UL0; nothing is chosen among UL0, UL1, UL2.
  R   the unchanged shipped recipe on the shipped model, trained here: R0 (seed 400), R1 (1), R2 (2).
  S   the published file deckie-key-2b4fe8fa.f16, for reference (and to say which clips the shipped reader is not
      sure of).
  UL, R and S are read as shipped: the lean toward minor (x4_lean.json against the training mix), the temperature fitted
  on the validation recordings, a key shown at 0.5; numbers rounded to 16 bits; a long recording read in stretches of
  600 frames. UL and U read the window at C_DEP.

THE MEASURES. Test sets: MTG (1,270 clips with a plain label and an Apple key), GiantSteps Key (604), GTZAN (837).
  Apple's keys: x5_same_songs.tsv (kt_x5.the_clips), x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv.
  * FIRST. Every clip given a key (the likeliest key), over the clips with an Apple key: the home note right, pooled
    and on each set, and pooled on the clips the published file is not sure of (no key and no home note at 0.5); the
    scale right; the wrong answers by kind as kt_x19.kind counts them, per 100 clips. Apple, S, every run, the spread.
  * MAIN (kt_x9.py compare's measure). Pooled over the three sets, on the clips with an Apple key where the reader
    shows a key at 0.5: its share right minus Apple's on the same clips; kt_x5.compare (paired bootstrap, 95 percent
    interval, 10,000 draws, seed 20261204; exact sign test); split by the label's mode. For UL0 and U0 per set and
    split; every run pooled.
  * On each set: the key right on every clip, the mode right when the home note is right, the share shown a key.
  * Set beside the published figures: the weighted score the papers report (mir_eval.key.weighted_score: 1 right,
    0.5 a fifth above, 0.3 relative, 0.2 parallel), on GiantSteps Key's 604 clips, every clip given a key, for U and
    UL (each seed) and the others. It gives part credit for near misses and is not the measure used elsewhere here.
  * The cost: numbers, bytes at 16 bits, arithmetic for a five-minute song, and the time to read one in Python on one
    thread, beside the shipped model's.
WHAT COUNTS, fixed here.
  Ahead of Apple: UL0's pooled difference is above zero and its interval excludes zero (and the same read for U0).
  Against the shipped recipe, on the home note right over every clip with an Apple key, pooled: a gain if the lowest of
  UL0..UL2 is above the highest of R0..R2, a loss if the highest is below the lowest, otherwise flat. The same rule
  is reported for the main difference with Apple, and for U against R."""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
X20 = os.path.join(DATA, "x20")
WIDTH_BINS, C_DEP, C_MAX, OCT = 120, 7, 14, 5          # five octaves of 24 bands; crops 0..14 semitones
SEG, HOLD, CKPT = 75, 20, 100
PRE_BATCH, PRE_STEPS, WARM = 32, 8000, 400
PRE_LR, PRE_WD, W_HOME, W_AVG, OMEGA, DROP = 1e-3, 0.01, 1.5, 15.0, 7, 0.1
CHANNELS = (12, 12, 24, 24, 32, 32, 48)
SEEDS = {0: (400, 0), 1: (1, 1), 2: (2, 2)}             # run n -> torch seed, numpy seed of the labelled training (kt_x16's)
RUNS = [("R0", "R", 0), ("R1", "R", 1), ("R2", "R", 2), ("U0", "U", 0), ("U1", "U", 1), ("U2", "U", 2), ("UL0", "UL", 0), ("UL1", "UL", 1), ("UL2", "UL", 2)]
CAND = "UL0"
FULL = ("S", "U0", CAND)                               # the readers whose 24 probabilities go into the sheets
SETS = (("mtg", "MTG, 1,270"), ("gs", "GiantSteps Key, 604"), ("gtzan", "GTZAN, 837"))
RESULTS = os.path.join(kt.HERE, "x31_as_published_results.md")
BEGIN, END = "<!-- tables: written by kt_x31.py tables; begin -->", "<!-- tables: end -->"
cpath = lambda *p: os.path.join(CACHE, *p)

def atomic_save(obj, path):
    import torch
    torch.save(obj, path + ".tmp"); os.replace(path + ".tmp", path)

def held(rid): return int(hashlib.sha1(rid.encode()).hexdigest(), 16) % HOLD == 0

def crop(L, c):
    """the model's window at crop c (0..C_MAX): bands 2c .. 2c + 119 of the 148; crop c + 1 is one semitone lower."""
    return L[:, 2 * c: 2 * c + WIDTH_BINS]

# ------------------------------------------------------------------------------------------------ the model
def _torch():
    import torch, torch.nn as nn, torch.nn.functional as Fn
    return torch, nn, Fn

def make_net():
    torch, nn, Fn = _torch()

    class Conv(nn.Module):
        """a convolution that wraps along pitch (the last axis) and is zero-padded in time, then BN and ELU."""
        def __init__(self, i, o, kt_, kf, df=1):
            super().__init__(); self.pt, self.pf = kt_ // 2, df * (kf // 2)
            self.conv = nn.Conv2d(i, o, (kt_, kf), dilation=(1, df), bias=False); self.bn = nn.BatchNorm2d(o)
        def forward(self, x):
            x = Fn.pad(x, (self.pf, self.pf, 0, 0), mode="circular") if self.pf else x
            x = Fn.pad(x, (0, 0, self.pt, self.pt)) if self.pt else x
            return Fn.elu(self.bn(self.conv(x)))

    class ChromaNet(nn.Module):
        def __init__(self, ch=CHANNELS, drop=DROP):
            super().__init__(); a, b, c, d, e, f, g = ch
            self.norm = nn.BatchNorm2d(1)
            self.l1, self.l2 = Conv(1, a, 3, 5), Conv(a, b, 3, 3)                 # quarter tones (120 places)
            self.l3, self.l4 = Conv(b, c, 3, 3), Conv(c, d, 3, 3)                 # semitones (60 places)
            self.l5, self.l6 = Conv(d, e, 1, 13), Conv(e, f, 3, 3, df=12)         # an octave; across octaves
            self.l7 = Conv(f, g, 3, 7)
            self.out = nn.Conv2d(g, 2, 1)
            self.mode_bn = nn.BatchNorm1d(2, affine=False)                       # each map normalised, nothing learned
            self.drop = nn.Dropout2d(drop)
        def maps(self, x):
            """(N, 1, T, 120) -> (N, 2, 12): the two maps, mean over time, summed over octaves, normalised."""
            x = self.norm(x)
            x = self.drop(Fn.max_pool2d(self.l2(self.l1(x)), (2, 2)))
            x = self.drop(Fn.max_pool2d(self.l4(self.l3(x)), (2, 1)))
            x = self.drop(Fn.max_pool2d(self.l6(self.l5(x)), (2, 1)) if x.shape[2] >= 2 else self.l6(self.l5(x)))
            x = self.out(self.l7(x)).mean(dim=2)                                # (N, 2, 60)
            x = x.reshape(x.shape[0], 2, OCT, 12).sum(dim=2)                    # the octave sum
            return self.mode_bn(x)
        def logits(self, x):
            """(N, 24) in the model's own order: 0..11 the major map's places, 12..23 the minor map's."""
            return self.maps(x).reshape(x.shape[0], 24)
        def forward(self, x): return self.logits(x)
    return ChromaNet

def ChromaNet(*a, **k): return make_net()(*a, **k)

# ------------------------------------------------------------------------------------------------ the loss
def parts(logits):
    """(N, 24) -> probabilities Y (N, 12, 2), scale lambda (N, 12), major share mu0 (N,)."""
    torch, _, Fn = _torch()
    Y = Fn.softmax(logits, dim=1).reshape(-1, 2, 12).transpose(1, 2)
    return Y, Y.sum(2), Y[:, :, 0].sum(1)

def zcoef(lam):
    torch, _, _ = _torch()
    ang = torch.arange(12, dtype=lam.dtype) * (-2 * np.pi * OMEGA / 12)
    return torch.complex((lam * torch.cos(ang)).sum(1), (lam * torch.sin(ang)).sum(1))

def D(z1, z2, k):
    """S-KEY eq. 1: 1/2 |exp(-2 pi i omega k / 12) - z1 conj(z2)|^2; z2's view is k semitones lower."""
    torch, _, _ = _torch()
    a = -2 * np.pi * OMEGA * k.to(torch.float32) / 12; w = z1 * torch.conj(z2)
    return 0.5 * ((torch.cos(a) - w.real) ** 2 + (torch.sin(a) - w.imag) ** 2)

def pcp(X):
    """(N, 1, T, 120) log1p bands -> (N, 12) the energy of each pitch class in the window's own order (place q is the
    q-th semitone above the window's lowest band, the order of the model's 12 places)."""
    torch, _, _ = _torch()
    E = X[:, 0, :, 0::2].mean(1)                                              # semitone-centre bands, mean over time
    return E.reshape(E.shape[0], OCT, 12).sum(1)

def skey_loss(lA, lB, lA2, k, uA, uB):
    """S-KEY eq. 2, 5, 6, 7, 8 (batch means). -> loss, and its parts for the log."""
    torch, _, Fn = _torch()
    _, sA, mA = parts(lA); _, sB, mB = parts(lB); _, sA2, mA2 = parts(lA2)
    zA, zB, zA2 = zcoef(sA), zcoef(sB), zcoef(sA2)
    l_scale = (D(zA, zB, torch.zeros_like(k)) + D(zA, zA2, k) + D(zB, zA2, k)).mean()
    with torch.no_grad():
        q = (sA + sB).argmax(1); u = (uA + uB) / 2
        major = (u.gather(1, q[:, None])[:, 0] > u.gather(1, ((q - 3) % 12)[:, None])[:, 0]).float()
    bce = lambda m: Fn.binary_cross_entropy(m.clamp(1e-6, 1 - 1e-6), major)
    l_home = bce(mA) + bce(mB) + bce(mA2)
    l_avg = (torch.cat([mA, mB]).mean() - 0.5) ** 2
    return l_scale + W_HOME * l_home + W_AVG * l_avg, {"scale": float(l_scale), "home": float(l_home), "avg": float(l_avg),
            "major": float(torch.cat([mA, mB]).mean()), "label_major": float(major.mean()), "sharp": float(sA.max(1)[0].mean())}

# ------------------------------------------------------------------------------------------------ self-test
def main_selftest():
    torch, _, _ = _torch()
    torch.manual_seed(0); ok = True
    nets = [("random numbers", ChromaNet())]
    for n in (0, 1, 2):
        if os.path.exists(cpath(f"x31_pre_{n}.pt")):
            m = ChromaNet(); m.load_state_dict(torch.load(cpath(f"x31_pre_{n}.pt"))); nets.append((f"no-label model {n}", m))
    for name, net in nets:
        net.eval()
        for b in (0.0, 1.0):                                                # also with the batch normalisations moved
            if b and name == "random numbers":
                for mod in net.modules():
                    if isinstance(mod, (torch.nn.BatchNorm2d, torch.nn.BatchNorm1d)):
                        mod.running_mean.uniform_(-0.5, 0.5); mod.running_var.uniform_(0.5, 2.0)
            x = torch.randn(3, 1, 75, WIDTH_BINS)
            with torch.no_grad():
                base = net.logits(x).reshape(3, 2, 12)
                worst = 0.0
                for s in range(1, 12):
                    turned = net.logits(torch.roll(x, shifts=2 * s, dims=3)).reshape(3, 2, 12)
                    worst = max(worst, float((turned - torch.roll(base, shifts=s, dims=2)).abs().max()))
            good = worst < 1e-4; ok = ok and good
            print(f"{name}{', batch normalisations moved' if b else ''}: the input turned by s semitones gives the answer turned by s places, largest difference {worst:.2e} ({'exact' if good else 'NOT EXACT'})")
    # the loss is zero for decided answers that agree as they should, and 1.5 for undecided ones
    k = torch.tensor([3, -5]); big = 40.0
    lA = torch.full((2, 24), -big); lA[0, 4] = big; lA[1, 12 + 7] = big
    lA2 = torch.full((2, 24), -big); lA2[0, (4 - 3) % 12] = big; lA2[1, 12 + (7 + 5) % 12] = big
    _, sA, _ = parts(lA); _, sA2, _ = parts(lA2)
    z1, z2 = zcoef(sA), zcoef(sA2); d = float(D(z1, z2, k).max()); d0 = float(D(z1, z1, torch.zeros_like(k)).max())
    flat = torch.zeros(2, 24); _, sF, _ = parts(flat); dz = float(D(zcoef(sF), zcoef(sF), k).mean())
    good = d < 1e-6 and d0 < 1e-6 and abs(3 * dz - 1.5) < 1e-6; ok = ok and good
    print(f"scale loss for answers k apart: {d:.1e}; same answer: {d0:.1e}; three undecided terms: {3 * dz:.3f} ({'right' if good else 'WRONG'})")
    sys.exit(0 if ok else 1)

# ------------------------------------------------------------------------------------------------ the unlabelled pool
def _pool_one(job):
    """fetch one song of X20's pool by kt_x20's rules, keep its spectrogram, delete its audio."""
    rid, row = job
    import kt_x20 as X, key_parity as KP, kt_extract as KE
    out = cpath("x31_pool", rid + ".npy")
    if os.path.exists(out): return rid, None
    if os.path.exists(out + ".fail"): return rid, open(out + ".fail").read()
    mp3 = os.path.join(X20, "audio", rid + ".mp3")
    try:
        meta, why = X.fetch_one(X20, row, _FZ)
        if not meta: open(out + ".fail", "w").write(why or "?"); return rid, why
        y, _ = KP.load44(mp3); L = KE.logspec(y).astype(np.float16)
        np.save(out + ".tmp.npy", L); os.replace(out + ".tmp.npy", out)
        json.dump({"page": meta.get("page"), "licence": meta.get("licence")}, open(out + ".json", "w"))
        return rid, None
    except Exception as ex:
        open(out + ".fail", "w").write(str(ex)[:80]); return rid, str(ex)[:80]
    finally:
        if os.path.exists(mp3): os.remove(mp3)

_FZ = []
def _init_pool():
    global _FZ
    from kt_remote_zip import RemoteZip
    import kt_x20 as X
    _FZ = [RemoteZip(X.FMA_FULL)]

def validation_artists():
    """lower-cased artists of the human-labelled validation recordings (group % 5 == 0) that are Free Music Archive
    tracks (FMAK); the Freesound loops and the Clavier are in no pool."""
    import kt_ship as KS
    fma = json.load(open(os.path.join(DATA, "fma", "usable.json")))
    return {fma[r["id"][4:]]["artist"].strip().lower() for r in KS.load_real() if r["source"] == "fmak" and r["group"] % 5 == 0 and r["id"][4:] in fma}

def main_pool(n):
    from multiprocessing import Pool
    import kt_x20 as X, kt_ship as KS
    os.makedirs(cpath("x31_pool"), exist_ok=True); os.makedirs(os.path.join(X20, "audio"), exist_ok=True)
    rows = list(csv.DictReader(open(os.path.join(X20, "x20_pool.tsv")), delimiter="\t"))
    print(f"X20's pool: {len(rows)} entries", flush=True)
    bad = collections.Counter(); t0 = time.time()
    with Pool(n, initializer=_init_pool) as pool:
        for k, (rid, err) in enumerate(pool.imap_unordered(_pool_one, [(r["id"], r) for r in rows], chunksize=4), 1):
            if err: bad[err.split(":")[0][:40]] += 1
            if k % 200 == 0: print(f"  {k}/{len(rows)} {time.time() - t0:.0f}s not fetched {sum(bad.values())}", flush=True)
    # the pool, with its exclusions
    val = validation_artists(); fmak = {r["id"][4:] for r in KS.load_real() if r["source"] == "fmak"}
    fmak |= {str(int(x["track_id"])) for x in csv.DictReader(open(os.path.join(X20, "catalogue", "fma_keys_metadata.csv")))}
    names = X.fma_names(X20); ia_art = {}
    for it in json.load(open(os.path.join(X20, "catalogue", "ia_netlabels.json"))):
        cr = it.get("creator", ""); cr = cr[0] if isinstance(cr, list) else (cr or ""); ia_art[X.ia_hash(it["identifier"])] = cr.strip().lower()
    left = collections.Counter(); out = []; whole = set()
    for r in rows:
        p = cpath("x31_pool", r["id"] + ".npy")
        if not os.path.exists(p): left["not fetched"] += 1; continue
        if r["source"] == "fma":
            tid = r["id"][4:]
            if tid in fmak: left["song with a human key (FMAK)"] += 1; continue
            if names.get(tid, ("", "", ""))[1].strip().lower() in val: left["by an artist of a validation recording"] += 1; continue
            whole.add(tid)
        elif ia_art.get(r["id"].split(".")[0], "") in val: left["by an artist of a validation recording"] += 1; continue
        nf = int(np.load(p, mmap_mode="r").shape[0])
        if nf < 2 * SEG: left["shorter than two places"] += 1; continue
        out.append({"id": "x20:" + r["id"], "body": "song", "path": p, "frames": nf, "licence": r["licence"], "style": r["style"], "source": r["source"]})
    fma = json.load(open(os.path.join(DATA, "fma", "usable.json")))
    for tid, v in fma.items():
        p = cpath("open", tid + ".npz")
        if not os.path.exists(p): left["30 s clip not fetched or not read"] += 1; continue
        if tid in fmak: left["30 s clip with a human key (FMAK)"] += 1; continue
        if v["artist"].strip().lower() in val: left["by an artist of a validation recording"] += 1; continue
        if tid in whole: left["30 s clip whose whole song is in the pool"] += 1; continue
        q = cpath("x31_clips", tid + ".npy")
        if not os.path.exists(q):
            os.makedirs(cpath("x31_clips"), exist_ok=True); np.save(q, np.load(p)["L"])
        nf = int(np.load(q, mmap_mode="r").shape[0])
        if nf < 2 * SEG: left["shorter than two places"] += 1; continue
        out.append({"id": "fma:" + tid, "body": "clip", "path": q, "frames": nf, "licence": v["licence"], "style": "Electronic" if "Electronic" in v["tops"] else "other", "source": "fma"})
    for r in out: r["held"] = held(r["id"])
    json.dump({"rows": out, "left": dict(left), "not_fetched": dict(bad)}, open(cpath("x31_pool.json"), "w"))
    report_pool()

def pool_summary():
    d = json.load(open(cpath("x31_pool.json"))); rows = d["rows"]; out = []
    for b in ("song", "clip"):
        for h in (False, True):
            s = [r for r in rows if r["body"] == b and r["held"] == h]
            out.append({"body": b, "held": h, "n": len(s), "hours": sum(r["frames"] for r in s) / 5 / 3600, "licences": dict(collections.Counter(r["licence"] for r in s)),
                        "sources": dict(collections.Counter(r["source"] for r in s)), "styles": dict(collections.Counter(r["style"] for r in s).most_common(8))})
    return out, d["left"], d.get("not_fetched", {})

def report_pool():
    s, left, bad = pool_summary()
    for x in s: print(f"{'whole songs' if x['body'] == 'song' else '30 s clips'} {'held out' if x['held'] else 'no-label training'}: {x['n']} recordings, {x['hours']:.1f} hours; licences {x['licences']}; sources {x['sources']}; styles {x['styles']}")
    print("left out:", left); print("not fetched, by reason:", bad)

def load_pool(held_out=False):
    return [r for r in json.load(open(cpath("x31_pool.json")))["rows"] if r["held"] == held_out]

# ------------------------------------------------------------------------------------------------ the no-label stage
def draw_views(L, rng, c=None):
    """A and B (two 15 s places that do not overlap) at crop c, and A at crop c + k. -> three (SEG, 120), c, k."""
    nf = L.shape[0]
    while True:
        ta, tb = int(rng.integers(0, nf - SEG + 1)), int(rng.integers(0, nf - SEG + 1))
        if abs(ta - tb) >= SEG: break
    if c is None: c = int(rng.integers(0, C_MAX + 1))
    ks = [k for k in range(-12, 13) if 0 <= c + k <= C_MAX]; k = int(ks[int(rng.integers(0, len(ks)))])
    A = crop(L, c)[ta:ta + SEG]; B = crop(L, c)[tb:tb + SEG]; A2 = crop(L, c + k)[ta:ta + SEG]
    return A, B, A2, c, k

def main_pretrain(n, threads):
    torch, _, _ = _torch()
    torch.set_num_threads(threads); torch.manual_seed(3100 + n); rng = np.random.default_rng(3100 + n)
    rows = load_pool(False)
    model = ChromaNet(); opt = torch.optim.AdamW(model.parameters(), lr=PRE_LR, weight_decay=PRE_WD)
    lam = lambda s: (s + 1) / WARM if s < WARM else 0.5 * (1 + np.cos(np.pi * (s - WARM) / (PRE_STEPS - WARM)))
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lam)
    step, log, t_used, order, at = 0, [], 0.0, rng.permutation(len(rows)), 0
    ck = cpath(f"x31_pre_{n}.ckpt")
    if os.path.exists(ck):
        st = torch.load(ck, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        step, log, t_used, order, at = st["step"], st["log"], st["seconds"], st["order"], st["at"]; rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"])
        print(f"[pre {n}] resumed at step {step}", flush=True)
    if step == 0:
        torch.manual_seed(3100 + n); start = ChromaNet(); atomic_save(start.state_dict(), cpath(f"x31_start_{n}.pt"))   # the floor of the check
        model.load_state_dict(start.state_dict())
    t0 = time.time() - t_used; model.train(); acc = collections.defaultdict(float); na = 0
    while step < PRE_STEPS:
        pick = []
        while len(pick) < PRE_BATCH:
            if at >= len(order): order, at = rng.permutation(len(rows)), 0
            pick.append(rows[int(order[at])]); at += 1
        XA, XB, XA2, ks = [], [], [], []
        for r in pick:
            A, B, A2, c, k = draw_views(np.load(r["path"], mmap_mode="r"), rng); XA.append(A); XB.append(B); XA2.append(A2); ks.append(k)
        X = torch.from_numpy(np.stack(XA + XB + XA2).astype(np.float32))[:, None]; nb = len(pick)
        lg = model.logits(X); lA, lB, lA2 = lg[:nb], lg[nb:2 * nb], lg[2 * nb:]
        u = pcp(X); loss, info = skey_loss(lA, lB, lA2, torch.tensor(ks), u[:nb], u[nb:2 * nb])
        opt.zero_grad(); loss.backward(); opt.step(); sched.step(); step += 1
        for key, v in info.items(): acc[key] += v
        acc["loss"] += float(loss); na += 1
        if step % 50 == 0:
            e = {key: v / na for key, v in acc.items()}; e.update(step=step, seconds=time.time() - t0); log.append(e)
            print(f"[pre {n}] step {step} loss {e['loss']:.4f} scale {e['scale']:.4f} home {e['home']:.4f} balance {e['avg']:.4f} major share {e['major']:.2f} "
                  f"labels major {e['label_major']:.2f} top scale prob {e['sharp']:.2f} {e['seconds']:.0f}s", flush=True)
            acc.clear(); na = 0
        if step % CKPT == 0 or step == PRE_STEPS:
            atomic_save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "step": step, "log": log, "seconds": time.time() - t0,
                         "order": order, "at": at, "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state()}, ck)
    model.eval(); atomic_save(model.state_dict(), cpath(f"x31_pre_{n}.pt"))
    json.dump({"steps": step, "seconds": time.time() - t0, "recordings": len(rows), "songs": sum(r["body"] == "song" for r in rows), "clips": sum(r["body"] == "clip" for r in rows),
               "hours": sum(r["frames"] for r in rows) / 5 / 3600, "log": log, "torch": torch.__version__, "numpy": np.__version__,
               "pool_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in rows)).encode()).hexdigest()}, open(cpath(f"x31_pre_{n}.json"), "w"))
    print(f"[pre {n}] done", flush=True)

# ------------------------------------------------------------------------------------------------ the check and the calibration
CAL_SLOTS = 8
def calibration_clips():
    """(C major, A minor) made by kt_three.synth: eight slots of the bass under the tonic chord with the scale on top,
    then I IV V I (C major) or i iv V i (A minor); two seconds a slot."""
    import kt_three as T3
    def clip(seed, bass, chord, scale, cadence):
        slots = [[bass] + chord + [s] for s in scale] + cadence
        return T3.synth(seed, [[(T3.inc_of(m), 3 if j == 0 else 2) for j, m in enumerate(ch)] for ch in slots], 2 * len(slots))
    cmaj = clip(31, 36, [60, 64, 67], [72, 74, 76, 77, 79, 81, 83, 84], [[36, 60, 64, 67], [41, 60, 65, 69], [43, 59, 62, 67], [36, 60, 64, 67]])
    amin = clip(32, 33, [57, 60, 64], [69, 71, 72, 74, 76, 77, 79, 81], [[33, 57, 60, 64], [38, 57, 62, 65], [40, 56, 59, 64], [33, 57, 60, 64]])
    return cmaj, amin

@__import__("functools").lru_cache(None)
def calibration_spectrograms():
    import kt_extract as KE
    return tuple(KE.logspec(y.astype(np.float32) if y.dtype != np.float32 else y).astype(np.float32) for y in calibration_clips())

def model_maps(model, L148, c=C_DEP, stretch=600):
    """(2, 12) the two maps of a whole recording at crop c, read in stretches of `stretch` frames weighted by length."""
    torch, _, _ = _torch()
    x = crop(np.asarray(L148, dtype=np.float32), c); n = x.shape[0]; tot = np.zeros((2, 12)); w = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(stretch, n - a)
            if m < 16 and a > 0: break
            if m < 8: x = np.resize(x, (8, WIDTH_BINS)); m = 8
            tot += model.maps(torch.from_numpy(np.ascontiguousarray(x[a:a + m]))[None, None])[0].numpy() * m; w += m; a += m
    return tot / w

def calibrate(model):
    """-> (turn of the major map, turn of the minor map): model place q of the major map is the major key on pitch
    class (q - t0) % 12 (C = 0); of the minor map, the minor key on (q - t1 + 9) % 12."""
    model.eval(); Lc, La = calibration_spectrograms()
    return int(model_maps(model, Lc)[0].argmax()), int(model_maps(model, La)[1].argmax())

def order24(turns, c=C_DEP):
    """index array: keys24 = model24[order24]; key index 0..23 = home pitch class + 12 if minor, read at crop c."""
    t0, t1 = turns; d = c - C_DEP; idx = np.zeros(24, int)
    for q in range(12):
        idx[(q - t0 + d) % 12] = q                                           # at crop C_DEP + d, place q is d semitones higher
        idx[12 + (q - t1 + 9 + d) % 12] = 12 + q
    return idx

def main_check(n):
    torch, _, Fn = _torch()
    import kt_ship as KS, kt_three as T3
    torch.set_num_threads(1)
    pre = ChromaNet(); pre.load_state_dict(torch.load(cpath(f"x31_pre_{n}.pt"))); pre.eval()
    rnd = ChromaNet(); rnd.load_state_dict(torch.load(cpath(f"x31_start_{n}.pt"))); rnd.eval()
    hold = load_pool(True); rng = np.random.default_rng(31); draws = []
    for r in hold:
        for _ in range(4):
            nf = r["frames"]
            while True:
                ta, tb = int(rng.integers(0, nf - SEG + 1)), int(rng.integers(0, nf - SEG + 1))
                if abs(ta - tb) >= SEG: break
            draws.append((r["path"], ta, tb, int(rng.integers(0, C_MAX + 1)), int(rng.integers(0, C_MAX + 1)), int(rng.integers(0, C_MAX + 1))))
    out = {"held_recordings": len(hold), "draws": len(draws)}
    for name, model in (("trained", pre), ("starting numbers", rnd)):
        places = pitches = modes = 0; major = 0.0; cache = {}
        with torch.no_grad():
            for path, ta, tb, ca, cb, ca2 in draws:
                L = cache.get(path)
                if L is None: cache.clear(); L = cache[path] = np.asarray(np.load(path, mmap_mode="r"), dtype=np.float32)
                V = np.stack([crop(L, ca)[ta:ta + SEG], crop(L, cb)[tb:tb + SEG], crop(L, ca2)[ta:ta + SEG]])
                _, lam, mu = parts(model.logits(torch.from_numpy(V)[:, None])); sc = lam.argmax(1).numpy(); mu = mu.numpy()
                places += int((sc[0] + ca) % 12 == (sc[1] + cb) % 12); pitches += int((sc[0] + ca) % 12 == (sc[2] + ca2) % 12)
                modes += int((mu[0] > 0.5) == (mu[1] > 0.5)); major += float(mu[:2].mean())
        N = len(draws); out[name] = {"two_places_agree": places / N, "two_crops_agree": pitches / N, "mode_two_places_agree": modes / N, "major_share": major / N}
    a, b = out["trained"]["two_places_agree"], out["starting numbers"]["two_places_agree"]
    out["learned"] = bool(a >= 0.5 and a - b >= 0.3)
    print(json.dumps(out, indent=1), flush=True)
    # the calibration, from the two made recordings only
    turns = calibrate(pre); out["turns"] = list(turns)
    Lc, La = calibration_spectrograms(); mc, ma = model_maps(pre, Lc), model_maps(pre, La)
    out["calibration_maps"] = {"c_major": mc.round(4).tolist(), "a_minor": ma.round(4).tolist()}
    # reading only, after the check and the calibration: the human-labelled validation recordings
    va = [x for x in KS.with_L(KS.load_real()) if x["group"] % 5 == 0]; y = np.array([int(x["target"].argmax()) for x in va])
    o = order24(turns)
    P = np.array([softmax(model_maps(pre, x["L"]).reshape(24)[o]) for x in va]); k = P.argmax(1)
    scl = lambda z: np.where(np.asarray(z) < 12, np.asarray(z), (np.asarray(z) - 12 + 3) % 12)
    out["validation"] = {"recordings": len(va), "scale": float((scl(k) == scl(y)).mean()), "home": float((k % 12 == y % 12).mean()), "key": float((k == y).mean()),
                         "turn_votes_major": dict(collections.Counter(int(v) for v in ((np.array([model_maps(pre, x["L"])[0].argmax() for x in va]) - y) % 12)[y < 12]).most_common(3)),
                         }
    u = np.array([np.argmax(T3.scores24(x["pb"])) for x in va])
    out["untrained_reader"] = {"scale": float((scl(u) == scl(y)).mean()), "home": float((u % 12 == y % 12).mean()), "key": float((u == y).mean())}
    json.dump(out, open(cpath(f"x31_check_{n}.json"), "w"), indent=1); print(json.dumps({k_: out[k_] for k_ in ("turns", "validation", "untrained_reader")}, indent=1))

def softmax(v):
    v = np.asarray(v, dtype=np.float64); e = np.exp(v - v.max(-1, keepdims=True)); return e / e.sum(-1, keepdims=True)

# ------------------------------------------------------------------------------------------------ the shipped recipe (R, UL)
def main_train(recipe, n, threads):
    torch, _, Fn = _torch()
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[n]; tag = f"x31_{recipe}_{n}"
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    rng = np.random.default_rng(0)
    pse = [r for r in X4.load_open() if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]   # kt_x4's draw, always seed 0
    for r in pse: r["L"] = np.load(r["path"])["L"]
    if recipe == "R":
        if ts == 400: model = C.Net(); torch.manual_seed(400)                # exactly kt_x4.main_cnn's order
        else: torch.manual_seed(ts); model = C.Net(); rng = np.random.default_rng(ns)
        view = lambda L, s: C.crop(L, s); o = torch.arange(24)
    else:
        torch.manual_seed(ts); model = ChromaNet(); rng = np.random.default_rng(ns) if ts != 400 else rng
        model.load_state_dict(torch.load(cpath(f"x31_pre_{n}.pt"))); turns = json.load(open(cpath(f"x31_check_{n}.json")))["turns"]
        view = lambda L, s: crop(L, C_DEP - s); o = torch.from_numpy(order24(turns))
    form = lambda raw: Fn.log_softmax(raw[:, o], dim=1)                     # in key order
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    per_pass = (len(tr) + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    def make(rows):
        X = None; Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = view(r["L"], s); nf = L.shape[0]
            if X is None: X = np.zeros((len(rows), 1, C.SNIP, L.shape[1]), np.float32)
            if nf >= C.SNIP: t0 = int(rng.integers(0, nf - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, L.shape[1]))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    @torch.no_grad()
    def validate():
        model.eval(); hit = 0
        for r, y in zip(va, yv): hit += int(form(model(torch.from_numpy(view(r["L"], 0).astype(np.float32))[None, None]))[0].argmax()) == y
        model.train(); return hit / len(va)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); ep0 = 0; t_used = 0.0; ck = cpath(tag + ".ckpt")
    if os.path.exists(ck):
        st = torch.load(ck, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        best, ep0, t_used = st["best"], st["epoch"], st["seconds"]; rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"])
        print(f"[{recipe} {n}] resumed after pass {ep0}", flush=True)
    print(f"[{recipe} {n}] human-labelled {H}, pseudo-labelled {len(pse)}, validation {len(va)}; training mix {100 * tm:.1f} % minor; {steps} steps", flush=True)
    t0 = time.time() - t_used; model.train()
    for ep in range(ep0 + 1, C.EPOCHS + 1):
        order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = make([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * form(model(X))).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = validate()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            print(f"[{recipe} {n}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
        atomic_save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "best": best, "epoch": ep, "seconds": time.time() - t0,
                     "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state()}, ck)
    model.load_state_dict(best[1]); model.eval()
    atomic_save(model.state_dict(), cpath(tag + ".pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "numpy": np.__version__,
               "pretrained_from": f"x31_pre_{n}.pt" if recipe == "UL" else None,
               "pseudo_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in pse)).encode()).hexdigest(),
               "human_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr_real)).encode()).hexdigest()}, open(cpath(tag + ".json"), "w"))

# ------------------------------------------------------------------------------------------------ reading
def outside(name):
    import kt_x16; return kt_x16.outside(name)

def f16(model):
    """the model with every number rounded to a 16-bit float, as a shipped file would hold it."""
    import copy
    m = copy.deepcopy(model)
    for v in m.state_dict().values():
        if v.dtype.is_floating_point: v.copy_(v.half().float())
    return m.eval()

def file_sha(model):
    """SHA-256 of the model's numbers as 16-bit floats in state-dict order (the trained file's fingerprint)."""
    raw = b"".join(v.detach().half().numpy().astype("<f2").tobytes() for k, v in model.state_dict().items() if v.dtype.is_floating_point)
    return hashlib.sha256(raw).hexdigest(), len(raw) // 2

def _read_model(job):
    tag, recipe, n = job
    torch, _, _ = _torch()
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
    if tag == "S":
        flat, lean, T = X10.published(); info = {"lean": lean, "temperature": T}
        score = lambda L: X10.logp(X4.shipped_scores(C.crop(L), flat))
    elif recipe == "R":
        info = json.load(open(cpath(f"x31_R_{n}.json"))); m = C.Net(); m.load_state_dict(torch.load(cpath(f"x31_R_{n}.pt"))); m.eval(); flat = X4.folded(m)
        score = lambda L: X10.logp(X4.shipped_scores(C.crop(L), flat)); info["sha256"], info["numbers"] = hashlib.sha256(flat.astype("<f2").tobytes()).hexdigest(), int(len(flat))
    else:
        m = ChromaNet(); m.load_state_dict(torch.load(cpath(f"x31_pre_{n}.pt" if recipe == "U" else f"x31_UL_{n}.pt"))); m = f16(m)
        o = order24(json.load(open(cpath(f"x31_check_{n}.json")))["turns"])
        info = {} if recipe == "U" else json.load(open(cpath(f"x31_UL_{n}.json")))
        info["sha256"], info["numbers"] = file_sha(m)
        score = lambda L: X10.logp(model_maps(m, L).reshape(24)[o])
    if recipe != "U" and tag != "S":
        tm = info["train_minor"]; lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        lp = np.array([score(r["L"].astype(np.float32)) for r in va]); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share))
        info.update(lean=lean, temperature=T, validation_exact_as_read=float((lp.argmax(1) == yv).mean()))
    elif recipe == "U":
        lean, T = 0.0, 1.0; lp = np.array([score(r["L"].astype(np.float32)) for r in va]); info.update(lean=0.0, temperature=1.0, validation_exact_as_read=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS:
        ids = outside(name)[0]
        out[name] = np.array([X4.shipped_probs(score(np.load(cpath("feat", i + ".npz"))["L"].astype(np.float32)), lean, T) for i in ids])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    have = lambda r, k: os.path.exists(cpath(f"x31_pre_{k}.pt") if r == "U" else cpath(f"x31_{r}_{k}.pt"))
    jobs = [("S", "S", None)] + [(t, r, k) for t, r, k in RUNS if have(r, k)]; got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(cpath("x31_models.json"), "w"), indent=1)
    full = [t for t in FULL if t in got]; others = [t for t, _, _ in RUNS if t in got and t not in full]
    for name, _ in SETS:
        ids, labels, y, apple = outside(name)
        head = ["id", "label", "apple"] + [f"{t} {kt.key_name(k)}" for t in full for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x31_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for t in full for x in got[t][0][name][i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x31_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ cost
def macs(model, T):
    """multiply-adds of the convolution layers for T frames (hooks on every Conv2d)."""
    torch, nn, _ = _torch(); tot = [0]
    def hook(mod, inp, out): tot[0] += out.numel() // out.shape[0] * (mod.in_channels // mod.groups) * mod.kernel_size[0] * mod.kernel_size[1]
    hs = [m.register_forward_hook(hook) for m in model.modules() if isinstance(m, nn.Conv2d)]
    with torch.no_grad(): model(torch.zeros(1, 1, T, WIDTH_BINS if hasattr(model, "maps") else 126))
    for h in hs: h.remove()
    return tot[0]

def main_cost():
    torch, _, _ = _torch()
    import kt_cnn as C
    torch.set_num_threads(1); out = {}
    for name, m, w in (("shipped model", C.Net().eval(), 126), ("this model", ChromaNet().eval(), WIDTH_BINS)):
        n = sum(p.numel() for p in m.parameters()) + sum(b.numel() for k, b in m.state_dict().items() if "running" in k)
        x = torch.randn(1, 1, 600, w)
        with torch.no_grad():
            m(x); t0 = time.time()
            for _ in range(5):
                for a in range(0, 1500, 600): m(torch.randn(1, 1, min(600, 1500 - a), w))
        out[name] = {"numbers": int(n), "bytes_16bit": int(2 * n), "macs_five_minutes": int(sum(macs(m, min(600, 1500 - a)) for a in range(0, 1500, 600))), "python_seconds_five_minutes": (time.time() - t0) / 5}
        print(name, out[name], flush=True)
    json.dump(out, open(cpath("x31_cost.json"), "w"), indent=1)

# ------------------------------------------------------------------------------------------------ the tables
def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x31_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x31_clips_{name}.tsv: the clips or labels are not the fixed ones")
    D = {"y": y, "apple": apple, "has": apple >= 0, "P": {}, "top": {}, "conf": {}}
    for t in FULL:
        if f"{t} C major" in rows[0]:
            P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"][t] = P; D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
    for t, _, _ in RUNS:
        if t not in D["top"] and f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    Ps = D["P"]["S"]; D["unsure"] = (Ps.max(1) < 0.5) & ((Ps[:, :12] + Ps[:, 12:]).max(1) < 0.5)
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x is None or x != x else f"{x:.1f}"

def measures(y, top, conf=None):
    n = len(y); shown = np.ones(n, bool) if conf is None else conf >= 0.5; ok = top == y; ma = y < 12; home = top % 12 == y % 12; m = {}
    m["shown"] = pct(shown.sum(), n); m["right"] = pct(ok[shown].sum(), shown.sum()); m["exact"] = pct(ok.sum(), n); m["home"] = pct(home.sum(), n)
    m["mode_maj"] = pct((ok & ma).sum(), (home & ma).sum()); m["mode_min"] = pct((ok & ~ma).sum(), (home & ~ma).sum()); m["mode_mean"] = (m["mode_maj"] + m["mode_min"]) / 2
    return m

def mirex(top, y):
    import mir_eval
    nm = lambda k: f"{kt.NOTE[k % 12]} {'minor' if k >= 12 else 'major'}"
    return 100.0 * float(np.mean([mir_eval.key.weighted_score(nm(int(r)), nm(int(t))) for t, r in zip(top, y)]))   # (reference, estimate)

def main_tables():
    import kt_x5 as X5, kt_x19 as X19
    out = []; models = json.load(open(cpath("x31_models.json"))) if os.path.exists(cpath("x31_models.json")) else {}
    Ds = {name: sheet(name) for name, _ in SETS}; tags = ["S"] + [t for t, _, _ in RUNS if all(t in D["top"] for D in Ds.values())]
    G = {g: [t for t in tags if t.rstrip("012") == g] for g in ("R", "U", "UL")}
    names = {"S": "Published file (S)", CAND: f"Candidate ({CAND})", "U0": "No labels (U0)"}
    def gather(top_of, only=None, unsure=False):
        k, y = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sel = D["has"] & (D["unsure"] if unsure else True); k += list(top_of(D)[sel]); y += list(D["y"][sel])
        return np.array(k), np.array(y)
    readers = [("Apple", lambda D: D["apple"])] + [(t, (lambda D, t=t: D["top"][t])) for t in tags]
    order_ = ["Apple"] + tags
    def spread_cols(vals):
        s = ""
        for g in ("R", "U", "UL"):
            v = [vals[t] for t in G[g]]; s += f" {f1(max(v) - min(v))} |" if len(v) > 1 else " |"
        mr, mu = [vals[t] for t in G["R"]], [vals[t] for t in G["UL"]]
        return s + (f" {np.mean(mu) - np.mean(mr):+.1f} |" if mr and mu else " |")
    hdr = "| Measure | " + " | ".join(order_) + " | R spread | U spread | UL spread | UL mean minus R mean |\n|---|" + "---:|" * (len(order_) + 4)

    # 1. first
    out += ["### 1. First: the home note, every clip given a key", "",
            "Over the clips with an Apple key; every reader's likeliest key. S not sure: the published file shows neither a key nor a home note at 0.5. Wrong answers by kind (kt_x19.kind), per 100 clips.", "", hdr]
    HN = {}; nclips = {}
    rowsdef = [("Home note right, pooled", None, False, "home"), ("Home note right, MTG", "mtg", False, "home"), ("Home note right, GiantSteps Key", "gs", False, "home"),
               ("Home note right, GTZAN", "gtzan", False, "home"), ("Home note right, pooled, S not sure", None, True, "home"),
               ("Scale right, pooled", None, False, "scale"), ("Scale right, pooled, S not sure", None, True, "scale")]
    rowsdef += [(f"Wrong: {X19.KINDS[j]}, per 100, pooled", None, False, j) for j in (1, 2, 3, 4)]
    for label, only, uns, what in rowsdef:
        vals = {}
        for nm, f in readers:
            k, y = gather(f, only, uns); nclips[(only, uns)] = len(y)
            vals[nm] = pct((k % 12 == y % 12).sum(), len(y)) if what == "home" else pct((X19.scale(k) == X19.scale(y)).sum(), len(y)) if what == "scale" else pct((X19.kind(k, y) == what).sum(), len(y))
        if label == "Home note right, pooled": HN = vals
        out.append(f"| {label} ({nclips[(only, uns)]:,} clips) | " + " | ".join(f1(vals[t]) for t in order_) + " |" + spread_cols(vals))
    out.append("")

    # 2. main
    def pooled(t, sel=None, only=None):
        d, a = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sh = D["has"] & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True)
            d += list((D["top"][t] == D["y"])[sh]); a += list((D["apple"] == D["y"])[sh])
        return X5.compare(d, a)
    out += ["### 2. Main measure: against Apple, on the clips where the reader shows a key at 0.5", "", X5.HEAD.format(what="Reader, set")]
    for t in (CAND, "U0", "S"):
        if t not in tags: continue
        for name, title in SETS: out.append(X5.row(f"{names[t]}, {title.split(',')[0]}", pooled(t, only=name)))
        out.append(X5.row(f"**{names[t]}, pooled**", pooled(t)))
        out.append(X5.row(f"{names[t]}, pooled, major-labelled", pooled(t, lambda y: y < 12)))
        out.append(X5.row(f"{names[t]}, pooled, minor-labelled", pooled(t, lambda y: y >= 12)))
    out += ["", "Every run, pooled (R: the shipped recipe trained here; U: the no-label model alone; UL: the no-label model, then the shipped recipe; 0, 1, 2 the runs):", "", X5.HEAD.format(what="Run")]
    P = {t: pooled(t) for t in tags}
    for t in tags: out.append(X5.row(t, P[t]))
    out.append("")

    # 3. each set
    PER = (("shown", "A key shown at 0.5, percent of clips"), ("right", "Shown keys right"), ("exact", "Every clip given a key: key right"), ("home", "Every clip: home note right"),
           ("mode_maj", "Mode right when the home note is right: major-labelled"), ("mode_min", "The same, minor-labelled"), ("mode_mean", "The same, mean of the two"))
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; ms = {t: measures(y, D["top"][t], D["conf"][t]) for t in tags}; ha = D["has"]; ap = measures(y[ha], D["apple"][ha])
        out += [f"### 3. {title}", "", f"Apple gives every clip a key; its column is over the {int(ha.sum()):,} clips it read; the others over every clip of the set.", "", hdr]
        for key, nm in PER:
            vals = {t: ms[t][key] for t in tags}; vals["Apple"] = ap[key] if key not in ("shown", "right") else (100.0 if key == "shown" else ap["exact"])
            out.append(f"| {nm} | " + " | ".join(f1(vals[t]) for t in order_) + " |" + spread_cols(vals))
        out.append("")

    # 4. the published figure
    D = Ds["gs"]; y = D["y"]; ha = D["has"]
    out += ["### 4. Beside the published figures: the weighted score on GiantSteps Key", "",
            f"mir_eval.key.weighted_score over the set's {len(y)} clips, every clip given a key (Apple: its {int(ha.sum())} clips). It gives part credit for near misses (0.5 a fifth above, 0.3 the relative, 0.2 the parallel); it is not the measure used elsewhere on this page. S-KEY reports 71.7 (60,000 songs, no labels) and 72.1 (1 million songs); the supervised reader it compares with, 71.0.", "",
            "| Reader | Weighted score |", "|---|---:|", f"| Apple | {mirex(D['apple'][ha], y[ha]):.1f} |"]
    for t in tags: out.append(f"| {t} | {mirex(D['top'][t], y):.1f} |")
    out.append("")

    # 5. the no-label stage, its check, the calibration
    out += ["### 5. The no-label stage and the check fixed before any label was used", "",
            "| Run | Recordings | Hours | Steps | Hours of computing | (a) two places agree: trained | starting numbers | the same place at two crops | mode the same at two places | major share | Learned, by the rule | Calibration turns (major, minor) | Validation, read only: scale right | home note right | key right |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|"]
    unt = None
    for n in (0, 1, 2):
        pj, cj = cpath(f"x31_pre_{n}.json"), cpath(f"x31_check_{n}.json")
        if not (os.path.exists(pj) and os.path.exists(cj)): continue
        p, c = json.load(open(pj)), json.load(open(cj)); a, b = c["trained"], c["starting numbers"]; unt = c["untrained_reader"]; v = c["validation"]
        out.append(f"| U{n} | {p['recordings']:,} | {p['hours']:,.0f} | {p['steps']:,} | {p['seconds'] / 3600:.1f} | {100 * a['two_places_agree']:.1f} | {100 * b['two_places_agree']:.1f} | "
                   f"{100 * a['two_crops_agree']:.1f} | {100 * a['mode_two_places_agree']:.1f} | {100 * a['major_share']:.1f} | {'yes' if c['learned'] else 'no'} | {c['turns'][0]}, {c['turns'][1]} | "
                   f"{100 * v['scale']:.1f} | {100 * v['home']:.1f} | {100 * v['key']:.1f} |")
    if unt: out += ["", f"The untrained three-answer reader on the same validation recordings: scale right {100 * unt['scale']:.1f}, home note {100 * unt['home']:.1f}, key {100 * unt['key']:.1f}."]
    out.append("")

    # 6. files and cost
    if models:
        out += ["### 6. The trained files (none committed)", "", "SHA-256 of each model's numbers as 16-bit floats (R: kt_x4.folded's order, the shipped file's; U, UL: the state dict's order).", "",
                "| Run | Command that remakes it | Stopped at pass | Validation exact (training) | Validation exact as read | Lean | Temperature | Numbers | SHA-256 |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
        import kt_x10 as X10
        if "S" in models: out.append(f"| S | the published file | | | | {models['S']['lean']:.4f} | {models['S']['temperature']:.4f} | 235,598 | `{X10.MODEL_SHA256}` (the file) |")
        for t, r, k in RUNS:
            if t not in models: continue
            v = models[t]; cmd = {"R": f"`train R {k}`", "U": f"`pretrain {k}`, `check {k}`", "UL": f"`pretrain {k}`, `check {k}`, `train UL {k}`"}[r]
            out.append(f"| {t} | {cmd} (seed {3100 + k if r == 'U' else SEEDS[k][0]}{'; then ' + str(SEEDS[k][0]) if r == 'UL' else ''}) | {v.get('stopped_at_pass', '')} | {f1(100 * v['validation_exact']) if 'validation_exact' in v else ''} | "
                       f"{100 * v['validation_exact_as_read']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['numbers']:,} | `{v['sha256']}` |")
        out.append("")
    if os.path.exists(cpath("x31_cost.json")):
        c = json.load(open(cpath("x31_cost.json")))
        out += ["| Model | Numbers | Bytes at 16 bits | Multiply-adds, five-minute song | Python, one thread, five-minute song (s) |", "|---|---:|---:|---:|---:|"]
        for k, v in c.items(): out.append(f"| {k} | {v['numbers']:,} | {v['bytes_16bit']:,} | {v['macs_five_minutes'] / 1e6:,.0f} million | {v['python_seconds_five_minutes']:.2f} |")
        out.append("")

    # the verdict
    if CAND in P and len(G["R"]) == 3 and len(G["UL"]) == 3:
        c = P[CAND]; ahead = c["diff"] > 0 and c["lo"] > 0; rng_ = lambda v: f"{X5.signed(min(v))} to {X5.signed(max(v))}"
        def rule(g, vals):
            a, b = [vals[t] for t in G[g]], [vals[t] for t in G["R"]]
            return "gain" if min(a) > max(b) else "loss" if max(a) < min(b) else "flat"
        hv = {t: HN[t] for t in tags}; dv = {t: P[t]["diff"] for t in tags}
        u0 = P.get("U0"); ahead_u = u0 is not None and u0["diff"] > 0 and u0["lo"] > 0
        out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Result |", "|---|---|---|",
                f"| Ahead of Apple: {CAND}'s pooled difference above zero, interval excluding zero | {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {'yes' if ahead else 'no'} |",
                f"| The same for U0 | {X5.signed(u0['diff'])} points, interval {X5.signed(u0['lo'])} to {X5.signed(u0['hi'])} | {'yes' if ahead_u else 'no'} |" if u0 else "| The same for U0 | | |",
                f"| Home note right, pooled: UL against R | UL {min(hv[t] for t in G['UL']):.1f} to {max(hv[t] for t in G['UL']):.1f}; R {min(hv[t] for t in G['R']):.1f} to {max(hv[t] for t in G['R']):.1f}; Apple {HN['Apple']:.1f} | {rule('UL', hv)} |",
                f"| The main difference with Apple: UL against R | UL {rng_([dv[t] for t in G['UL']])}; R {rng_([dv[t] for t in G['R']])} | {rule('UL', dv)} |"]
        if len(G["U"]) == 3:
            out += [f"| Home note right, pooled: U against R | U {min(hv[t] for t in G['U']):.1f} to {max(hv[t] for t in G['U']):.1f} | {rule('U', hv)} |",
                    f"| The main difference with Apple: U against R | U {rng_([dv[t] for t in G['U']])} | {rule('U', dv)} |"]
        out += ["", f"**Ahead of Apple: {'yes' if ahead else 'no'}. The home note against the shipped recipe: {rule('UL', hv)}.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X31: learning the key without labels, as published\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4; th = int(a[a.index("--threads") + 1]) if "--threads" in a else 1
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "selftest": main_selftest()
    elif a[1] == "pool": main_pool(n)
    elif a[1] == "pretrain": main_pretrain(int(a[2]), th)
    elif a[1] == "check": main_check(int(a[2]))
    elif a[1] == "train": main_train(a[2], int(a[3]), th)
    elif a[1] == "read": main_read(n)
    elif a[1] == "cost": main_cost()
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
