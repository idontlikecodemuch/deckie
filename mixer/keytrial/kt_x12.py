#!/usr/bin/env python3
"""Key trial X12: overtones in view. The key model's first layer is shown, beside each pitch, the loudness at the
pitches where that pitch's overtones lie and at the pitches it could itself be an overtone of. EVALUATION ONLY:
nothing that ships changes, no model file is published, and no audio, data set or trained number is written into the
repository.

  python kt_x12.py selftest                      the stack on a made tone: its overtones land where the stack looks
  python kt_x12.py train <B|H> <seed> [--threads 1]   one training -> $CACHE/x12_<arm><seed>.pt and .json
  python kt_x12.py read [--jobs 4]               S and every training on the validation recordings and the outside sets,
                                                 as shipped -> $CACHE/x12_read.npz
  python kt_x12.py tables                        every table -> x12_overtones_results.md, between its "tables" marks, and the
                                                 sheet x12_clips.tsv (each clip's label, Apple's key, and each reader's key and
                                                 probability; added after the tables were first read, no figure depends on it)

Before it: the data of letters X2 to X4 (kt_fetch.py), their features (kt_extract.py, kt_ship.py feats, kt_x4.py
feats), GTZAN (x9_fetch.sh <folder> gtzan; kt_x7.py gtzan <folder>), and the published file deckie-key-2b4fe8fa.f16
in $CACHE (its SHA-256 is checked).

THE IDEA, AND EVERYTHING BELOW, WAS FIXED ON DEC 5, 2026, BEFORE ANY MODEL OF THIS TRIAL WAS TRAINED AND BEFORE ANY
TEST SCORE OF IT EXISTED. What had been seen: the published tables of letters X4 to X9 and X7 (the shipped reader's
and the shipped recipe's scores on the test sets). Nothing below is fitted or tuned to a test clip.

The idea. A played note sounds its overtones too: twice its pitch (an octave up), three times (an octave and a
  fifth), four times (two octaves), five times (two octaves and a major third). So a bass line on A puts energy on E
  and on C sharp that nobody played, and the two commonest wrong keys are exactly those: the key a fifth away, and the
  right home note with the wrong mode (letter R found this for the untrained readers and took overtones out by hand;
  62 percent of the learned reader's wrong shown keys are about the mode, view x5). The learned model has never been
  given the means to do the same. Its layers look at small neighbourhoods of the spectrogram: one pitch and the pitch
  an octave above it (24 bands away) do not meet inside one unit's view until the fourth block, the fifth overtone
  (56 bands away) barely there, and by then three poolings have left one position every four semitones. What sees the
  whole pitch axis is the last layer but one, which is a single linear reading. So the model can count how loud each
  pitch is, but it cannot work out, at the resolution where it matters, whether a pitch is a played note or the
  overtone of a lower one.
  The change (harmonic stacking; Bittner and others, "Deep Salience Representations for F0 Estimation in Polyphonic
  Music", ISMIR 2017, where it lets a small model tell notes from overtones; written here from the paper's idea, not
  its code): the model's input stays the same 126-band spectrogram, and the first layer reads nine copies of it side
  by side, each moved along the pitch axis so that, at a band of frequency f, the nine show the loudness at f, 2f,
  3f, 4f, 5f, f/2, f/3, f/4 and f/5. With 24 bands to the octave those are moves of 0, 24, 38, 48, 56 bands up and
  the same down (24 log2(h), rounded; the rounding is at most 0.27 of a band). Where a copy would reach beyond the
  126 bands it reads silence. Nothing else is added: no new audio, no new label, no teacher.

The one candidate, H. The shipped recipe (kt_x4.py cnn mix, as kt_x7.py train runs it by seed) with that one change:
  the first convolution has nine input maps instead of one (2,400 more numbers: 237,998 against 235,598; about a
  third more arithmetic, all in the first layer). Same data (the same human-labelled recordings, validation artists
  and 2,000 pseudo-labelled clips), same settings, passes, stopping rule, pitch-shift augmentation, lean, temperature
  rule and 0.5 threshold. The front end is unchanged, so a shipped reader would need a new file and one small step
  before the first layer. The same single normalisation (one scale, one shift) is applied to all nine copies.
The baseline, B. The shipped recipe, unchanged, trained here.
Trainings. One training wobbles by about a point (letter X7: five seeds, standard deviation 0.9 on the pooled measure),
  so one training of each cannot tell the two apart. Four of each, seeds 1 to 4: torch.manual_seed(seed) before the
  model is made, numpy's default_rng(seed) for the order, snippets and shifts, as kt_x7.py does; every layer but H's
  first starts from the same numbers in both arms. All eight are trained on this machine the same way (one thread
  each, the convolutions' memory laid out channels-last for speed; that changes rounding, not the recipe). Four is
  what the machine's time allows (about two and a half hours a training); it was fixed before any was run, and
  nothing is scored until all eight exist. A training that crashes is run again with its seed.
Reading. As shipped (kt_x4.py export's way): batch normalisation folded in, every number rounded to 16 bits, each
  clip read once and whole in stretches of 600 frames, THE LEAN of letter X4, each model's own temperature fitted on
  the 188 validation recordings only, a key shown at probability 0.5.

The check before any figure. The published file S read here must give the shipped figures on the 1,270 MTG clips
  within 0.2 (every song given a key 60.9, shown keys right 69.9, a key shown 73.1) and letter X9's pooled figures
  (72.8 against Apple's 74.3 on 2,016 shown clips). If not, nothing else is to be read.

The measures, all on the pool of letters X9 and X7: every clip of MTG (1,270), GiantSteps Key (its original labels)
  and GTZAN with a plain label and an Apple reading. Each is computed for every training and averaged over an arm's
  four.
  M1  every clip given a key: percent exact.
  M2  shown keys right at the shipped coverage: on each set, the reader's most confident N clips, N being the number S
      shows a key on in that set; percent of those right, pooled. (Coverage is held equal so that precision can be
      compared between readers.)
  M3  as shipped, threshold 0.5: the share of clips shown a key, and letter X5's paired measure against Apple on the
      clips the reader shows (kt_x5.compare), with wrong-mode keys per 100 shown.
  The difference H minus B in M1 and in M2 comes with a 95 percent interval that counts both kinds of chance, the
  clips and the trainings: 10,000 draws (seed 20261205), each drawing the clips of each set again with replacement
  and four of each arm's four trainings again with replacement.
The verdict, on M2 (the product's measure: how often a shown key is right).
  Better: H minus B in M2 is above zero and its interval excludes zero, and H minus B in M1 is not below zero.
  Worse: H minus B in M2 is below zero and its interval excludes zero.
  Not told apart: anything else. With four trainings an arm, a true gain under about a point and a half is likely
  to land here; that is the trial's limit, stated before it is run.
Against Apple (reported, not the verdict). Each arm's mean of M3's difference, each training's own, and for the one
  file that would be carried forward, HV, letter X7's verdict words (ahead: the difference above zero and its
  interval clear of zero; not behind and safer: not below -1.3 and fewer wrong-mode keys per 100 shown than Apple).
  HV is fixed now: of H's four trainings, the one with the highest validation exact at its stopping pass (a tie goes
  to the lower seed). It is chosen on the validation recordings alone.
What the idea predicts, written down so it can be wrong. If overtones are the cause, H's wrong keys should thin out
  where overtones mislead: fewer keys a fifth away and fewer with the right home note and the wrong mode, per 100
  clips given a key, and little change in relative keys. The table of wrong keys by kind is read against this.
Also reported, not part of the verdict: each set alone; GiantSteps+ (the 468 single-key clips); the label's mode
  halves; and each arm's four trainings averaged into one reader as letter X7 averages five (BE4, HE4)."""
import os, sys, csv, json, time, hashlib
import numpy as np
import kt

HARMONICS = (1, 2, 3, 4, 5, 1 / 2, 1 / 3, 1 / 4, 1 / 5)
OFFSETS = tuple(int(round(24 * np.log2(h))) for h in HARMONICS)        # 0, 24, 38, 48, 56, -24, -38, -48, -56 bands
ARMS = {"B": (0,), "H": OFFSETS}
SEEDS = (1, 2, 3, 4)
THRESHOLD = 0.5
NOT_BEHIND = -1.3
DRAWS, BOOT_SEED = 10000, 20261205
SHIPPED = "deckie-key-2b4fe8fa.f16"
SHIPPED_SHA256 = "2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d"
X4_MTG = (60.9, 69.9, 73.1); X9_POOLED = (72.8, 74.3, 2016); TOL = 0.2
READ = os.path.join(kt.CACHE, "x12_read.npz")
RESULTS = os.path.join(kt.HERE, "x12_overtones_results.md")
SHEET = os.path.join(kt.HERE, "x12_clips.tsv")
BEGIN, END = "<!-- tables: written by kt_x12.py tables; begin -->", "<!-- tables: end -->"
POOL = ("mtg", "gs", "gtzan")
SET_NAMES = {"mtg": "MTG", "gs": "GiantSteps Key", "gtzan": "GTZAN", "gsplus": "GiantSteps+"}

# ------------------------------------------------------------------------------------------------ the model
def stack(x, offsets):
    """torch (N, 1, T, bands) -> (N, len(offsets), T, bands): copy j shows, at band b, the input's band b + offsets[j],
    and silence (zero) where that is outside the input."""
    import torch
    if len(offsets) == 1: return x
    nb = x.shape[-1]; out = x.new_zeros(x.shape[0], len(offsets), x.shape[2], nb)
    for j, d in enumerate(offsets):
        if d >= 0: out[:, j, :, :nb - d] = x[:, 0, :, d:]
        else: out[:, j, :, -d:] = x[:, 0, :, :nb + d]
    return out

def make(arm):
    """B: kt_cnn.Net, unchanged. H: the same, its first convolution reading the nine copies; the one input
    normalisation is applied to every copy alike. Every other layer is made first, so it starts as B's does."""
    import torch.nn as nn, torch.nn.functional as Fn, kt_cnn as C
    if arm == "B": return C.Net()
    class NetH(C.Net):
        def __init__(self):
            super().__init__()
            self.b1[0] = nn.Conv2d(len(OFFSETS), C.WIDTH, 5, padding=2, bias=False)
        def forward(self, x):
            x = stack(x, OFFSETS); s = x.shape
            x = self.norm(x.reshape(s[0] * s[1], 1, s[2], s[3])).reshape(s)
            x = self.drop(Fn.max_pool2d(self.b1(x), 2))
            x = self.drop(Fn.max_pool2d(self.b2(x), 2))
            x = self.drop(Fn.max_pool2d(self.b3(x), 2))
            x = self.drop(self.b4(x))
            x = Fn.elu(self.pbn(self.proj(x)))
            return self.out(x).mean(dim=(2, 3))
    return NetH()

def main_selftest():
    """A sawtooth on A (110 Hz) through the trial's own spectrogram: at the band of its fundamental, the copies for
    2f to 5f must each show a peak (the overtone is where the stack looks), and at the band of its fifth overtone the
    copy for f/5 must show the fundamental."""
    import torch, kt_cnn as C, kt_extract as KE
    sr = 44100; t = np.arange(sr * 4) / sr; y = sum(np.sin(2 * np.pi * 110 * h * t) / h for h in range(1, 9)).astype(np.float32) * 0.2
    L = C.crop(KE.logspec(y))[8]; f0 = int(np.argmax(L[:40])); ok = True
    S = stack(torch.from_numpy(L.astype(np.float32))[None, None, None], OFFSETS)[0, :, 0].numpy()
    peaks = [b for b in range(1, 125) if L[b] > L[b - 1] and L[b] >= L[b + 1] and L[b] > 0.3 * L.max()]
    print(f"fundamental at band {f0} ({55 * 2 ** (f0 / 24):.1f} Hz); peaks at bands {peaks}")
    for h, d, j in zip(HARMONICS, OFFSETS, range(9)):
        if h > 1:
            near = min(peaks, key=lambda b: abs(b - (f0 + d))); hit = abs(near - (f0 + d)) <= 1; ok &= hit
            print(f"  overtone {h}: the stack looks at band {f0 + d}; the nearest peak is at band {near}; copy {j} at the fundamental's band reads {S[j, f0]:.2f} {'ok' if hit else 'MISSES'}")
    j5 = OFFSETS.index(-56); b5 = f0 + 56; print(f"  at the fifth overtone's band {b5}, the copy for f/5 reads {S[j5, b5]:.2f} (the fundamental's {L[f0]:.2f})"); ok &= abs(S[j5, b5] - L[f0]) < 1e-6
    for arm in ARMS:
        m = make(arm); n = sum(p.numel() for p in m.parameters() if p.requires_grad) ; o = m(torch.zeros(2, 1, 150, 126)); print(f"  arm {arm}: {n} trained numbers, output {tuple(o.shape)}")
    sys.exit(0 if ok else 1)

# ------------------------------------------------------------------------------------------------ training
def main_train(arm, seed, threads):
    """kt_x7.main_train (the shipped recipe by seed) with the model of the arm; no test clip is read."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads)
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    rng0 = np.random.default_rng(0)                                   # the shipped model's draw of the 2,000 clips
    opened = X4.load_open(with_L=True)
    pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng0.permutation(len(pse))[:X4.PSEUDO_CAP]]
    yv = np.array([int(r["target"].argmax()) for r in va])
    torch.manual_seed(seed); model = make(arm).to(memory_format=torch.channels_last); rng = np.random.default_rng(seed)
    def batch(rows, rng, snip=C.SNIP):                                # kt_x4.main_cnn's batch, unchanged
        X = np.zeros((len(rows), 1, snip, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= snip: t0 = int(rng.integers(0, n - snip + 1)); X[i, 0] = L[t0:t0 + snip]
            else: X[i, 0] = np.resize(L, (snip, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    tr = list(tr_real) + list(pse)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD)
    steps = C.EPOCHS * ((len(tr) + C.BATCH - 1) // C.BATCH); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time()
    for ep in range(1, C.EPOCHS + 1):
        model.train(); order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = batch([tr[i] for i in order[b:b + C.BATCH]], rng)
            loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = float((C.predict(model, va).argmax(1) == yv).mean())
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {k: v.clone() for k, v in model.state_dict().items()}, ep)
            print(f"[{arm}{seed}] pass {ep} real validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), os.path.join(kt.CACHE, f"x12_{arm}{seed}.pt"))
    ids = hashlib.sha256("\n".join(sorted(r["id"] for r in tr)).encode()).hexdigest()
    json.dump({"arm": arm, "seed": seed, "train": len(tr), "validation": len(va), "stop_pass": best[2], "validation_exact": best[0], "seconds": time.time() - t0,
               "train_minor": float(np.mean([r["target"][12:].sum() for r in tr])), "train_ids_sha256": ids, "torch": torch.__version__, "threads": threads},
              open(os.path.join(kt.CACHE, f"x12_{arm}{seed}.json"), "w"))

# ------------------------------------------------------------------------------------------------ reading as shipped
def shipped_scores(L126, flat, offsets):
    """kt_x4.shipped_scores (what LearnedKey.swift computes from the folded 16-bit numbers), with the stack before the
    first layer when the model has one."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    v = torch.from_numpy(flat.astype(np.float32)); at = 2; layers = []
    for o, i, kh, kw in [(12, len(offsets), 5, 5)] + X4.SHAPES[1:]:
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; layers.append((w, b))
    assert at == len(v)
    def stretch(x):
        x = stack(torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None, None], offsets) * v[0] + v[1]
        for blk in range(4):
            for j in (0, 1):
                w, b = layers[2 * blk + j]; x = Fn.elu(Fn.conv2d(x, w, b, padding=(w.shape[2] // 2, w.shape[3] // 2)))
            if blk < 3: x = Fn.max_pool2d(x, 2)
        x = Fn.elu(Fn.conv2d(x, *layers[8])); return Fn.conv2d(x, *layers[9]).mean(dim=(2, 3))[0].numpy().astype(np.float64)
    n = L126.shape[0]
    if n < 8: return None
    tot = np.zeros(24); wsum = 0; a = 0
    with torch.no_grad():
        while a < n:
            m = min(X4.STRETCH, n - a)
            if m < X4.SHORTEST and a > 0: break
            tot += stretch(L126[a:a + m]) * m; wsum += m; a += m
    return tot / wsum

def logsoftmax(x): x = x - x.max(-1, keepdims=True); return x - np.log(np.exp(x).sum(-1, keepdims=True))
def softmax(x): x = x - x.max(-1, keepdims=True); e = np.exp(x); return e / e.sum(-1, keepdims=True)

_W = {}
def _init(flats): _W["flats"] = flats
def _read_clip(L):
    import torch, kt_cnn as C
    torch.set_num_threads(1); L126 = C.crop(L.astype(np.float32))
    return np.array([logsoftmax(shipped_scores(L126, flat, offs)) for _, flat, offs in _W["flats"]])

def load_models():
    """[(name, folded 16-bit numbers, offsets)], each trained model's lean, and THE LEAN's share."""
    import torch, kt_x4 as X4, kt_x7 as X7
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    raw = open(os.path.join(kt.CACHE, SHIPPED), "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHIPPED_SHA256: sys.exit("the shipped file is not the published one")
    out = [("S", np.frombuffer(raw, dtype="<f2").copy(), ARMS["B"])]; leans = [X7.pinned("pinnedMinorLean")]; info = {}
    for arm in ARMS:
        for s in SEEDS:
            j = json.load(open(os.path.join(kt.CACHE, f"x12_{arm}{s}.json"))); tm = j["train_minor"]; info[f"{arm}{s}"] = j
            m = make(arm); m.load_state_dict(torch.load(os.path.join(kt.CACHE, f"x12_{arm}{s}.pt"))); m.eval()
            out.append((f"{arm}{s}", X4.folded(m), ARMS[arm])); leans.append(float(np.log(share / (1 - share)) - np.log(tm / (1 - tm))))
    return out, leans, share, info

def main_read(jobs):
    import kt_cnn as C, kt_ship as KS, kt_x7 as X7
    from multiprocessing import Pool
    models, leans, share, info = load_models()
    sha = {n: hashlib.sha256(f.astype("<f2").tobytes()).hexdigest() for n, f, _ in models}
    for n, f, _ in models: print(n, len(f), "numbers, SHA-256", sha[n], flush=True)
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]
    groups = {"va": ([r["id"] for r in va], np.array([int(r["target"].argmax()) for r in va]), [r["L"] for r in va])}
    T = X7.test_sets()
    for key, name in X7.SETS:
        ids, y = T[key]
        if f"{len(ids):,}" not in name: sys.exit(f"{name}: {len(ids)} clips")
        cl = {c["id"]: c for c in C.get(key)}; clips = [cl[i] for i in ids]; C.load_L(clips); groups[key] = (ids, y, [c["L"] for c in clips])
    groups["gtzan"] = X7.gtzan_set()
    res = {"names": np.array([m[0] for m in models]), "leans": np.array(leans), "share": np.array(share), "info": json.dumps(info), "sha": json.dumps(sha), "nflat": json.dumps({n: len(f) for n, f, _ in models})}
    t0 = time.time()
    with Pool(jobs, initializer=_init, initargs=(models,)) as pool:
        for g, (ids, y, Ls) in groups.items():
            res[g + "_ids"] = np.array(ids); res[g + "_y"] = np.array(y); res[g + "_lp"] = np.array(pool.map(_read_clip, Ls, chunksize=4))
            print(g, len(ids), f"{time.time() - t0:.0f}s", flush=True)
    np.savez_compressed(READ, **res)

# ------------------------------------------------------------------------------------------------ the tables
def readers(R):
    """name -> {set: (N, 24) probabilities} and the temperatures (fitted on the validation recordings only; S's is the
    pinned one). BE4 and HE4 average an arm's four as kt_x7.py averages five."""
    import kt_x4 as X4, kt_x7 as X7
    names = list(R["names"]); leans = R["leans"]; share = float(R["share"]); groups = ["va", "mtg", "gsplus", "gs", "gtzan"]
    yv = R["va_y"]; w = X4.lean_weights(yv, share); P = {}; temps = {}
    def lean(lp, k): lp = lp.copy(); lp[..., 12:] += leans[k]; return lp
    for k, n in enumerate(names):
        temps[n] = X7.pinned("pinnedTemperature") if n == "S" else X4.temperature(lean(R["va_lp"][:, k], k), yv, w)
        P[n] = {g: softmax(lean(R[g + "_lp"][:, k], k) / temps[n]) for g in groups}
    for arm in ARMS:
        mem = [names.index(f"{arm}{s}") for s in SEEDS]; tag = f"{arm}E{len(SEEDS)}"
        avg = lambda g: np.log(np.mean([softmax(lean(R[g + "_lp"][:, k], k)) for k in mem], axis=0))
        temps[tag] = X4.temperature(avg("va"), yv, w); P[tag] = {g: softmax(avg(g) / temps[tag]) for g in groups}
    return P, temps

def f1(x): return f"{x:.1f}"
def sg(x): return f"{x:+.1f}"

def main_tables():
    import kt_x5 as X5, kt_x7 as X7
    R = np.load(READ, allow_pickle=False); P, temps = readers(R); info = json.loads(str(R["info"])); out = []
    apple_mtg = X7.apple_mtg(list(R["mtg_ids"]), R["mtg_y"]); AP = {g: X7.apple_of(R, g, apple_mtg) for g in POOL}
    Y = {g: R[g + "_y"] for g in ("mtg", "gs", "gtzan", "gsplus")}
    keep = {g: AP[g][1] for g in POOL}                                  # the clips Apple has read
    s_shown = {g: (P["S"][g].max(1) >= THRESHOLD) & keep[g] for g in POOL}; N = {g: int(s_shown[g].sum()) for g in POOL}
    def per_clip(name):
        """for every pool clip: exact (every clip given a key); among the reader's N most confident of its set; shown at
        0.5; Apple right; the set; the reader's key; the label."""
        ex, top_n, sh, ap, st, key, lab = [], [], [], [], [], [], []
        for g in POOL:
            p = P[name][g][keep[g]]; y = Y[g][keep[g]]; k = p.argmax(1); conf = p.max(1)
            sel = np.zeros(len(y), bool); sel[np.argsort(-conf, kind="stable")[:N[g]]] = True
            ex += list(k == y); top_n += list(sel); sh += list(conf >= THRESHOLD); ap += list(AP[g][0][keep[g]] == y); st += [g] * len(y); key += list(k); lab += list(y)
        return {k2: np.array(v) for k2, v in zip(("ex", "top", "shown", "apple", "set", "key", "lab"), (ex, top_n, sh, ap, st, key, lab))}
    C = {n: per_clip(n) for n in P}
    def m1(c, m=None): m = np.ones(len(c["ex"]), bool) if m is None else m; return 100 * c["ex"][m].mean()
    def m2(c, m=None): m = c["top"] if m is None else c["top"] & m; return 100 * c["ex"][m].mean()
    def m3(c, m=None):
        """letter X5's paired measure on the clips the reader shows at 0.5 (within the clips m), and its wrong modes."""
        m = c["shown"] if m is None else c["shown"] & m; r = X5.compare(c["ex"][m], c["apple"][m])
        r["wm"] = 100 * np.mean([kt.relation(int(a), int(b)) == "parallel" for a, b in zip(c["key"][m], c["lab"][m])]); return r
    arm_names = {a: [f"{a}{s}" for s in SEEDS] for a in ARMS}
    mean = lambda f, a, *x: float(np.mean([f(C[n], *x) for n in arm_names[a]]))
    # ---- the check
    c = C["S"]; mm = c["set"] == "mtg"; got = (m1(c, mm), 100 * c["ex"][mm & c["shown"]].mean(), 100 * c["shown"][mm].mean())
    r = X5.compare(c["ex"][c["shown"]], c["apple"][c["shown"]]); ok = all(abs(a - b) <= TOL for a, b in zip(got, X4_MTG)) and abs(r["deckie"] - X9_POOLED[0]) <= TOL and abs(r["apple"] - X9_POOLED[1]) <= TOL and r["n"] == X9_POOLED[2]
    out += ["### The check before the figures", "",
            f"The published file S read here, MTG ({int(mm.sum()):,} clips): every song given a key {got[0]:.2f} (shipped {X4_MTG[0]}), shown keys right {got[1]:.2f} ({X4_MTG[1]}), a key shown {got[2]:.2f} ({X4_MTG[2]}). "
            f"Pooled: {r['deckie']:.1f} percent right against Apple's {r['apple']:.1f} on {r['n']:,} shown clips (letter X9: {X9_POOLED[0]} against {X9_POOLED[1]} on {X9_POOLED[2]:,}). "
            + ("The check passes." if ok else "THE CHECK FAILS: NOTHING BELOW IS TO BE READ."), ""]
    out += [f"Clips in the pool (Apple has read them): " + ", ".join(f"{SET_NAMES[g]} {int(keep[g].sum()):,}" for g in POOL) + f"; in all {len(c['ex']):,}. "
            f"S shows a key on " + ", ".join(f"{N[g]:,} ({SET_NAMES[g]})" for g in POOL) + f": {sum(N.values()):,} in all, the coverage M2 is read at.", ""]
    # ---- the trainings
    out += ["### The trainings (validation recordings only; no test clip)", "",
            "| Training | Numbers | Stopped at pass | Validation exact, percent (188 recordings) | Temperature | Training time, hours |", "|---|---:|---:|---:|---:|---:|"]
    nflat = json.loads(str(R["nflat"]))
    for a in ARMS:
        for n in arm_names[a]:
            j = info[n]; out.append(f"| {n} | {nflat[n]:,} | {j['stop_pass']} | {100 * j['validation_exact']:.1f} | {temps[n]:.3f} | {j['seconds'] / 3600:.1f} |")
    hv = max(arm_names["H"], key=lambda n: (info[n]["validation_exact"], -info[n]["seed"]))
    out += ["", f"Validation exact, mean of four: B {100 * np.mean([info[n]['validation_exact'] for n in arm_names['B']]):.1f}, H {100 * np.mean([info[n]['validation_exact'] for n in arm_names['H']]):.1f}. "
            f"HV, the H training with the highest validation exact (a tie to the lower seed): {hv}.", ""]
    # ---- the main table
    head = ["| Reader | M1: every clip given a key, exact | M2: shown keys right at the shipped coverage | M3: key shown, percent of clips | Clips shown | Deckie right | Apple right on the same clips | Deckie minus Apple, points | 95 percent interval | Wrong mode per 100 shown: Deckie | Apple |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    def apple_wm(c, m):
        ak = np.concatenate([AP[g][0][keep[g]] for g in POOL]); return 100 * np.mean([kt.relation(int(a), int(b)) == "parallel" if a >= 0 else False for a, b in zip(ak[m], c["lab"][m])])
    def line(label, n):
        c = C[n]; r = m3(c)
        return f"| {label} | {f1(m1(c))} | {f1(m2(c))} | {f1(100 * c['shown'].mean())} | {r['n']:,} | {f1(r['deckie'])} | {f1(r['apple'])} | {sg(r['diff'])} | {sg(r['lo'])} to {sg(r['hi'])} | {f1(r['wm'])} | {f1(apple_wm(c, c['shown']))} |"
    def mean_line(a):
        rs = [m3(C[n]) for n in arm_names[a]]
        return (f"| **{a}, mean of four** | **{f1(mean(m1, a))}** | **{f1(mean(m2, a))}** | {f1(np.mean([100 * C[n]['shown'].mean() for n in arm_names[a]]))} | {np.mean([r['n'] for r in rs]):,.0f} | {f1(np.mean([r['deckie'] for r in rs]))} | "
                f"{f1(np.mean([r['apple'] for r in rs]))} | {sg(np.mean([r['diff'] for r in rs]))} | | {f1(np.mean([r['wm'] for r in rs]))} | {f1(np.mean([apple_wm(C[n], C[n]['shown']) for n in arm_names[a]]))} |")
    out += ["### The main table: the pool (MTG, GiantSteps Key and GTZAN together)", ""] + head + [line("S, the shipped file", "S")]
    for a, what in (("B", "the shipped recipe"), ("H", "overtones in view")):
        out += [line(f"{n}, {what}, seed {n[1:]}", n) for n in arm_names[a]] + [mean_line(a)]
    out += [line(f"BE{len(SEEDS)}, B's four averaged into one reader", f"BE{len(SEEDS)}"), line(f"HE{len(SEEDS)}, H's four averaged into one reader", f"HE{len(SEEDS)}"), ""]
    # ---- the difference and the verdict
    rng = np.random.default_rng(BOOT_SEED); sets = C["S"]["set"]; idx = {g: np.where(sets == g)[0] for g in POOL}
    EX = {a: np.array([C[n]["ex"] for n in arm_names[a]], float) for a in ARMS}; TP = {a: np.array([C[n]["top"] for n in arm_names[a]], float) for a in ARMS}
    def d12(ci, sb, sh):
        d1 = EX["H"][sh][:, ci].mean() - EX["B"][sb][:, ci].mean()
        q = lambda a, s: np.mean([(EX[a][k, ci] * TP[a][k, ci]).sum() / TP[a][k, ci].sum() for k in s])
        return 100 * d1, 100 * (q("H", sh) - q("B", sb))
    allc = np.arange(len(sets)); k4 = np.arange(len(SEEDS)); D1, D2 = d12(allc, k4, k4); draws = []
    for _ in range(DRAWS):
        ci = np.concatenate([rng.choice(idx[g], len(idx[g])) for g in POOL]); draws.append(d12(ci, rng.integers(0, len(SEEDS), len(SEEDS)), rng.integers(0, len(SEEDS), len(SEEDS))))
    draws = np.array(draws); lo1, hi1 = np.percentile(draws[:, 0], [2.5, 97.5]); lo2, hi2 = np.percentile(draws[:, 1], [2.5, 97.5])
    verdict = "BETTER" if D2 > 0 and lo2 > 0 and D1 >= 0 else "WORSE" if D2 < 0 and hi2 < 0 else "NOT TOLD APART"
    b3 = [m3(C[n])["diff"] for n in arm_names["B"]]; h3 = [m3(C[n])["diff"] for n in arm_names["H"]]
    out += ["### H minus B, and the verdict", "",
            "| Measure | B, mean of four | H, mean of four | H minus B, points | 95 percent interval (clips and trainings) | Each B training | Each H training |", "|---|---:|---:|---:|---:|---|---|",
            f"| M1: every clip given a key, exact | {f1(mean(m1, 'B'))} | {f1(mean(m1, 'H'))} | {sg(D1)} | {sg(lo1)} to {sg(hi1)} | {', '.join(f1(m1(C[n])) for n in arm_names['B'])} | {', '.join(f1(m1(C[n])) for n in arm_names['H'])} |",
            f"| M2: shown keys right at the shipped coverage | {f1(mean(m2, 'B'))} | {f1(mean(m2, 'H'))} | {sg(D2)} | {sg(lo2)} to {sg(hi2)} | {', '.join(f1(m2(C[n])) for n in arm_names['B'])} | {', '.join(f1(m2(C[n])) for n in arm_names['H'])} |",
            f"| M3: Deckie minus Apple on the keys shown at 0.5 | {sg(np.mean(b3))} | {sg(np.mean(h3))} | {sg(np.mean(h3) - np.mean(b3))} | | {', '.join(sg(x) for x in b3)} | {', '.join(sg(x) for x in h3)} |", "",
            f"**Verdict by the rule fixed before the run: {verdict}.** (Better: H minus B in M2 above zero with its interval clear of zero, and M1 not below zero. Worse: M2 below zero with its interval clear of zero.)", ""]
    r = m3(C[hv]); awm = apple_wm(C[hv], C[hv]["shown"])
    words = "ahead" if r["diff"] > 0 and r["lo"] > 0 else "not behind and safer" if r["diff"] >= NOT_BEHIND and r["wm"] < awm else "neither"
    out += [f"Against Apple, the one file that would be carried forward ({hv}, chosen on the validation recordings): {f1(r['deckie'])} percent right against Apple's {f1(r['apple'])} on the {r['n']:,} clips it shows, "
            f"{sg(r['diff'])} points ({sg(r['lo'])} to {sg(r['hi'])}; only Deckie right {r['only_d']}, only Apple right {r['only_a']}, sign test p = {X5.p_text(r['p'])}); wrong mode per 100 shown {f1(r['wm'])} against Apple's {f1(awm)}: **{words}**.", ""]
    # ---- each set, the halves, GiantSteps+
    out += ["### Each set alone, and the label's mode (means of four trainings)", "",
            "| Clips | Number | M1: B | H | H minus B | M2: B | H | H minus B | Deckie minus Apple at 0.5: B | H |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    lab = C["S"]["lab"]
    for label, m in [(SET_NAMES[g], sets == g) for g in POOL] + [("major-labelled, the pool", lab < 12), ("minor-labelled, the pool", lab >= 12)]:
        a3 = {a: np.mean([m3(C[n], m)["diff"] for n in arm_names[a]]) for a in ARMS}
        out.append(f"| {label} | {int(m.sum()):,} | {f1(mean(m1, 'B', m))} | {f1(mean(m1, 'H', m))} | {sg(mean(m1, 'H', m) - mean(m1, 'B', m))} | {f1(mean(m2, 'B', m))} | {f1(mean(m2, 'H', m))} | {sg(mean(m2, 'H', m) - mean(m2, 'B', m))} | {sg(a3['B'])} | {sg(a3['H'])} |")
    yp = Y["gsplus"]; gp = lambda n: 100 * (P[n]["gsplus"].argmax(1) == yp).mean()
    def gp_shown(n): p = P[n]["gsplus"]; s = p.max(1) >= THRESHOLD; return 100 * s.mean(), 100 * (p.argmax(1)[s] == yp[s]).mean()
    out += ["", f"GiantSteps+ ({len(yp)} single-key clips, not in the pool: the same recordings as GiantSteps Key with revised labels). Every clip given a key, exact: S {f1(gp('S'))}, B {f1(np.mean([gp(n) for n in arm_names['B']]))}, H {f1(np.mean([gp(n) for n in arm_names['H']]))}. "
            f"A key shown at 0.5 and those right: S {' and '.join(f1(x) for x in gp_shown('S'))}, B {' and '.join(f1(np.mean([gp_shown(n)[i] for n in arm_names['B']])) for i in (0, 1))}, H {' and '.join(f1(np.mean([gp_shown(n)[i] for n in arm_names['H']])) for i in (0, 1))}.", ""]
    # ---- the wrong keys by kind
    kinds = ("exact", "fifth", "parallel", "relative", "other")
    def kind_share(n): c = C[n]; cnt = [kt.relation(int(a), int(b)) for a, b in zip(c["key"], c["lab"])]; return [100 * cnt.count(k) / len(cnt) for k in kinds]
    kb = np.mean([kind_share(n) for n in arm_names["B"]], axis=0); kh = np.mean([kind_share(n) for n in arm_names["H"]], axis=0); ks = kind_share("S")
    out += ["### What the idea predicted: wrong keys by kind (every clip of the pool given a key; per 100 clips; means of four)", "",
            "| Reader | Right | A fifth away | Right home note, wrong mode | Relative key | Other |", "|---|---:|---:|---:|---:|---:|",
            "| S, the shipped file | " + " | ".join(f1(x) for x in ks) + " |", "| B, mean of four | " + " | ".join(f1(x) for x in kb) + " |", "| H, mean of four | " + " | ".join(f1(x) for x in kh) + " |",
            "| H minus B | " + " | ".join(sg(x) for x in kh - kb) + " |", "",
            "The prediction: fewer keys a fifth away and fewer wrong modes on the right home note under H, and little change in relative keys.", ""]
    # ---- the per-clip sheet (added after the tables were first read, Dec 5, 2026; no figure depends on it)
    order = ["S"] + arm_names["B"] + arm_names["H"]
    with open(SHEET, "w") as f:
        f.write("\t".join(["id", "set", "label", "apple"] + [f"{n}_{x}" for n in order for x in ("key", "probability")]) + "\n")
        for g in POOL + ("gsplus",):
            ak = AP[g][0] if g in AP else np.full(len(Y[g]), -1)
            for i, cid in enumerate(R[g + "_ids"]):
                cells = [str(cid), g, kt.key_name(int(Y[g][i])), kt.key_name(int(ak[i])) if ak[i] is not None and int(ak[i]) >= 0 else ""]
                for n in order: pr = P[n][g][i]; cells += [kt.key_name(int(pr.argmax())), f"{pr.max():.4f}"]
                f.write("\t".join(cells) + "\n")
    text = open(RESULTS).read(); a, b = text.index(BEGIN) + len(BEGIN), text.index(END)
    open(RESULTS, "w").write(text[:a] + "\n\n" + "\n".join(out) + "\n" + text[b:]); print("\n".join(out))
    if not ok: sys.exit(1)

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda name, d: int(a[a.index(name) + 1]) if name in a else d
    if a[:1] == ["selftest"]: main_selftest()
    elif a[:1] == ["train"] and a[1] in ARMS: main_train(a[1], int(a[2]), opt("--threads", 1))
    elif a[:1] == ["read"]: main_read(opt("--jobs", 4))
    elif a[:1] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
