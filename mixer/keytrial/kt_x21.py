#!/usr/bin/env python3
"""Key trial X21: tell the key model where the bars are.

  python kt_x21.py grids [--jobs 4]       Deckie's beat reader on every recording the trial reads (the training and
                                          validation recordings and the three test sets) -> $CACHE/x21grid/<id>.json
  python kt_x21.py train <recipe> <seed> [--threads 1]    recipe "bars" (below) or "shipped" (kt_x4.py cnn mix);
                                          seed 400, 1 or 2 -> $CACHE/x21_<recipe>_<seed>.pt and .json; the state is
                                          saved after every validation pass and a stopped run picks up from there
  python kt_x21.py read [--jobs 4]        the published file and every trained model, read as shipped on the
                                          validation recordings and the three test sets -> x21_clips_<set>.tsv
  python kt_x21.py tables                 every table, from the sheets alone -> x21_bars_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels, Apple's keys, whether the beat reader found a steady beat (and its
tempo), and the readers' 24 probabilities.

FIXED BEFORE ANY TEST SCORE WAS LOOKED AT (Dec 5, 2026), and committed before any model was trained. Nothing below is
fitted, tuned or chosen on the test clips (MTG, GiantSteps Key, GTZAN). Every setting is the shipped recipe's or
follows from a stated principle; the stopping pass and the temperature come from the shipped recipe's validation
recordings, as in letter X4.

WHY. Key trial X19 found that Apple's lead is the home note (73.9 percent against 77.4 over every clip given a key),
mostly "right notes, wrong home": a neighbouring scale or the relative key, and mostly in the clips the shipped reader
is not sure of. Which note is home is heard in time: it is what the bass and the chords land on at the strong beats,
and where phrases come to rest at the ends of bars. The shipped model sees the notes but not the bar: it averages its
scores over every moment of the song with no idea which moments are downbeats. Deckie's engine already finds the bars
of every song. The change gives them to the key model.

THE BEAT READER: the one that ships, run the same way on every recording, training and test alike.
  Beat This! final0 (core/.models/beat_this_final0.onnx, the pinned file, SHA-256 f1d93204...; fetched by
  core/Tools/fetch-models.sh), run in ONNX Runtime on what the Beat This! package feeds it (its LogMelSpect front end
  after soxr's resampling to 22,050 Hz, 1,500-frame chunks with 6-frame borders, earlier chunk wins, its "minimal"
  peak picking): the pipeline core/Tools/make_beat_fixtures.py checks the Swift port (BeatThis*.swift) against. The
  beats and downbeats become a grid by fit_grid in mixer/analyze.py, which GridFit.swift (BeatGrid.fit) ports: a
  constant 4/4 grid, a beat period P and a first downbeat. The audio given to the beat reader is the very signal the
  key model's spectrogram is made from (a Freesound loop repeated to 24 seconds, as kt_ship.py reads it).
  NO STEADY BEAT. The engine's own rule: a grid exists when fit_grid returns one (16 beats or more) and its confidence
  is at least 0.5 (below that the engine flags "low_grid_confidence"). Otherwise the recording has no grid, and the
  four bar planes below are zero everywhere. Zero is not a place in the bar (on a grid each pair of planes has length
  one), so the model can tell "no bars" from any bar position, and it meets the same zeros in training (the Clavier
  recordings, loops without a steady pulse) as on a test clip. The key is still read; only the bar planes are empty.

THE CHANGE: four input planes that say where each moment sits in the bar. The principle, fixed first: tell the model,
do not force it. The grid enters as extra input beside the spectrogram, and the model learns from the labels what to
make of it (what lands on the downbeat; what ends a bar); nothing about which beats matter is written in by hand, and
the rest of the model (its layers, the average over the song) is the shipped one. Of the two ways the task names, a
spectrogram laid out per beat would change the time scale every layer was built for (30-second snippets, 5 frames a
second) and make the model a different model; input planes change one layer.
  Place in the bar as an angle. A bar is a circle: the end of one bar is the start of the next, so the place is given
  as phi = ((t - first downbeat) / (4 P)) mod 1, as the cosine and sine of 2 pi phi, which have no seam at the bar
  line. A second pair, the cosine and sine of 4 pi phi, marks the half bar, so the model can tell beats 1 and 3 (the
  strong beats of 4/4) from 2 and 4. The beat itself (a quarter of a bar) is not given: at five frames a second a beat
  at 100 to 175 beats a minute lasts 1.7 to 3 frames, too few to carry a cycle (it would alias); a bar lasts 7 to 12
  frames. t is the centre of the spectrogram frame (frame i at i x 0.2 seconds, kt_extract.logspec).
  The planes are the same at every frequency of the frame, stacked with the spectrogram as channels 1 to 4 of the
  first layer's input: the 5x5 first layer reads 5 channels instead of 1. The input's normalisation (one scale and one
  shift) applies to the spectrogram only. That adds 12 x 4 x 25 = 1,200 numbers: 236,798 in all, 473,596 bytes as
  16-bit numbers. Done plainly, the first layer then does five times its work, about 16 percent more arithmetic for
  the whole model; since the planes are the same at every frequency, their share can instead be worked out once per
  frame (a 5-tap filter in time per output map, with the two edges of the frequency axis apart), which costs next to
  nothing. Pitch shifts in training move the spectrogram and leave the planes, which is right: shifting the pitch
  does not move the bars. A 30-second snippet takes the planes of the same frames.
  The start, chosen so the trial changes one thing: the bar model is built from the shipped model's starting numbers
  for its seed, with the new first-layer weights (those that read the planes) at zero. At its first step it computes
  exactly what the shipped recipe's model computes, and it sees the same batches (the planes use no random numbers),
  so B_i and R_i differ only in what the teaching makes of the planes.
  In the engine the key would be read after the beat stage instead of before it (Analyser.swift reads the key first
  today); the plain-Swift reader would take the grid's P and first downbeat and add the planes before its first layer.

WHAT IS NOT DIFFERENT. The loss (cross-entropy against the label on the 24 keys), the data (the human-labelled
training recordings of the validation split group % 5 != 0 and the 2,000 clips labelled by the untrained reader,
drawn with default_rng(0)), the snippets, the pitch shifts, the batches, the optimiser, the learning-rate schedule, the
steps, the validation every 4 passes and the stopping rule (best validation exact from pass 40 on) are kt_x4.py cnn
mix's. Lean: THE LEAN (x4_lean.json) against the training mix's share of minor. Temperature: fitted as
kt_x4.main_export fits it, on the validation recordings read as shipped. Each model is exported as kt_x4.folded does
(16-bit numbers; for the bar model the first layer's weights have 5 input channels) and read once, in stretches of
600 frames, as shipped. The threshold is the shipped one: a key shown at 0.5, else the home note at 0.5, else not sure.

THE RUNS. Three trainings of each recipe, in this environment, one thread each:
  bars recipe     B0 (seed 400: torch.manual_seed(400) and numpy default_rng(0), exactly as kt_x4.py cnn mix sets
                  them), B1, B2
  shipped recipe  R0 (kt_x4.py cnn mix unchanged), R1, R2
  Seeds 1 and 2: torch.manual_seed and the training default_rng both 1, then 2; the 2,000 clips always drawn with
  default_rng(0) (kt_x10.py's scheme, as kt_x16.py). S is the published file deckie-key-2b4fe8fa.f16 (SHA-256 checked).

THE CANDIDATE, named here before any training: B0. It is the one model scored against Apple and against S. Nothing is
chosen among B0, B1, B2.

THE MEASURES. Test sets: MTG (the 1,270 clips with a plain label and an Apple key), GiantSteps Key (the 604 with a
plain label), GTZAN (the 837 with a key). Apple's keys: x5_same_songs.tsv (through kt_x5.the_clips),
x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv. Every comparison with Apple is over the clips with an Apple key.
  * FIRST, THE PART THIS IS AIMED AT (key trial X19's measures; kt_x19.kind sorts the mistakes). Every clip given a
    key (the reader's likeliest key, shown or not), for Apple, S and every run:
      the home note right, pooled over the three sets and on each set;
      the home note right on the clips S is not sure of (no key at 0.5 and no home note at 0.5), pooled and on
        GiantSteps Key;
      the scale (the Camelot number) right, pooled;
      wrong answers by kind, per 100 clips, pooled: parallel, relative, a neighbouring scale, further away.
    And B0 against Apple and B0 against S on the home note right, pooled, by kt_x5.compare's paired test.
  * MAIN (kt_x9.py compare's measure): pooled over the three sets, on the clips where the reader shows a key, the
    reader's share right minus Apple's on those same clips; kt_x5.compare's paired bootstrap (95 percent interval,
    10,000 draws, seed 20261204) and exact sign test; split by the label's mode; per set. For B0 and S, and the
    pooled row for every run.
  * THE MODE AND THE REST, on each set and pooled, for Apple, S and every run with the spread of each recipe's three:
    the mode right when the home note is right (major-labelled, minor-labelled, the mean of the two); every clip given
    a key (exact); the share of clips shown a key; shown keys right.
  * WITH AND WITHOUT A STEADY BEAT (described, not a rule): how many clips of each set have a grid, and B0's, S's,
    the R mean's and Apple's home note right and shown keys right on the clips with a grid and on those without.
  * THE CHECK OF THE SET-UP: S read here, pooled, against x6_apple_gs_results.md (2,016 clips shown, 72.8 against
    74.3); and R0 against S on MTG (a key shown, shown keys right, every clip exact), as kt_x16.py checks it.

WHAT COUNTS, fixed here.
  Ahead of Apple: B0's pooled difference (main measure) is above zero and its interval excludes zero.
  A gain from the design, beyond one training's luck: on the pooled difference with Apple, the lowest of B0, B1, B2 is
    above the highest of R0, R1, R2. The same comparison for the part this is aimed at: the home note right over every
    clip, pooled (lowest B above highest R).
  A loss from the design: the reverse on either (the highest B below the lowest R).
  Otherwise: flat, and reported as flat."""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2)}     # name -> torch seed, numpy seed for training
RUNS = [("R0", "shipped", "400"), ("R1", "shipped", "1"), ("R2", "shipped", "2"), ("B0", "bars", "400"), ("B1", "bars", "1"), ("B2", "bars", "2")]
CAND = "B0"
SETS = (("mtg", "MTG, 1,270"), ("gs", "GiantSteps Key, 604"), ("gtzan", "GTZAN, 837"))
RESULTS = os.path.join(kt.HERE, "x21_bars_results.md")
BEGIN, END = "<!-- tables: written by kt_x21.py tables; begin -->", "<!-- tables: end -->"
BEAT_ONNX = os.path.join(kt.HERE, "..", "..", "core", ".models", "beat_this_final0.onnx")
BEAT_SHA256 = "f1d932049c9344ae3b1192673ef895c97807ba59fc1aa3d4e8d3d17c43c9b8dc"
NPL = 4                                    # bar planes: cos, sin of 2 pi phi and of 4 pi phi
FRAME_S = 8820 / 44100                     # kt_extract: hop 8,820 at 44.1 kHz, frame i centred at i x 0.2 s
GRID_MIN_CONF = 0.5                        # the engine's rule (Analyser.swift, Flags.swift: low_grid_confidence)

# ------------------------------------------------------------------------------------------------ the beat reader
_SESS = None
def beats_of(y44):
    """Beat This! final0 on a mono 44.1 kHz signal, as the package runs it (see the top), the network in ONNX Runtime.
    -> beat times, downbeat times (seconds)."""
    global _SESS
    import torch, soxr, onnxruntime as ort
    from beat_this.preprocessing import LogMelSpect
    from beat_this.inference import split_predict_aggregate
    from beat_this.model.postprocessor import Postprocessor
    if _SESS is None:
        if hashlib.sha256(open(BEAT_ONNX, "rb").read()).hexdigest() != BEAT_SHA256: sys.exit("beat_this_final0.onnx is not the pinned file")
        o = ort.SessionOptions(); o.intra_op_num_threads = 1; o.inter_op_num_threads = 1
        _SESS = (ort.InferenceSession(BEAT_ONNX, o, providers=["CPUExecutionProvider"]), LogMelSpect(), Postprocessor(type="minimal", fps=50))
    sess, spec, post = _SESS
    y22 = soxr.resample(np.asarray(y44, np.float32), in_rate=44100, out_rate=22050)
    with torch.no_grad():
        S = spec(torch.tensor(y22, dtype=torch.float32))
        def model(x):
            b, d = sess.run(None, {"spect": x.numpy().astype(np.float32)}); return {"beat": torch.from_numpy(b), "downbeat": torch.from_numpy(d)}
        pred = split_predict_aggregate(S, chunk_size=1500, border_size=6, overlap_mode="keep_first", model=model)
        b, d = post(pred["beat"], pred["downbeat"])
    return np.asarray(b, float), np.asarray(d, float)

def grid_of(y44):
    """-> the grid as the engine keeps it (fit_grid's dict, or None) and the counts behind it."""
    import analyze
    b, d = beats_of(y44); g = analyze.fit_grid(b, d, len(y44) / 44100)
    return {"beats": int(len(b)), "downbeats": int(len(d)), "duration": len(y44) / 44100,
            "grid": None if g is None else {k: (float(v) if isinstance(v, (int, float, np.floating)) else v) for k, v in g.items()}}

def has_grid(G): return G is not None and G["grid"] is not None and G["grid"]["confidence"] >= GRID_MIN_CONF

def planes(n, G):
    """(4, n) bar planes for n spectrogram frames; zeros when the recording has no grid (see the top)."""
    P = np.zeros((NPL, n), np.float32)
    if not has_grid(G): return P
    g = G["grid"]; phi = ((np.arange(n) * FRAME_S - g["first_downbeat"]) / (4 * g["period"])) % 1.0
    P[0], P[1], P[2], P[3] = np.cos(2 * np.pi * phi), np.sin(2 * np.pi * phi), np.cos(4 * np.pi * phi), np.sin(4 * np.pi * phi)
    return P

def grid_file(rid): return os.path.join(CACHE, "x21grid", rid + ".json")
def load_grid(rid):
    p = grid_file(rid)
    if not os.path.exists(p): sys.exit(f"no grid for {rid}: run python kt_x21.py grids first")
    return json.load(open(p))

def _decode(path, how):
    """the signal the key model's spectrogram of that recording was made from (44.1 kHz, mono)."""
    import key_parity as KP
    if how == "test": return KP.load44(path)[0]
    import soundfile as sf, librosa
    y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
    if sr != 44100: y = librosa.resample(y, orig_sr=sr, target_sr=44100, res_type="soxr_hq")
    if how == "loop": y = np.tile(y, int(np.ceil(24 * 44100 / len(y))))[:max(len(y), 24 * 44100)]     # kt_ship.feat_one
    return y

def _grid_one(item):
    rid, path, how = item
    out = grid_file(rid)
    if os.path.exists(out): return rid, None, 0.0
    t0 = time.time()
    try:
        G = grid_of(_decode(path, how)); json.dump(G, open(out + ".tmp", "w")); os.replace(out + ".tmp", out); return rid, None, time.time() - t0
    except Exception as ex:
        return rid, str(ex)[:80], time.time() - t0

def drawn_open():
    """kt_x4.py cnn mix's 2,000 clips labelled by the untrained reader (its draw, always default_rng(0))."""
    import kt_x4 as X4
    rng = np.random.default_rng(0); pse = [r for r in X4.load_open() if r["key"] >= 0]
    return [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]

def main_grids(n, parts=("real", "gtzan", "tests", "open")):
    """parts: which recordings (all by default); a grid already made is not made again."""
    from multiprocessing import Pool
    import kt_ship as KS, kt_x4 as X4, kt_x9
    import kt_x16 as X16
    os.makedirs(os.path.join(CACHE, "x21grid"), exist_ok=True); todo = {}
    if "tests" in parts or "gtzan" in parts:
        paths = dict(kt_x9.gtzan_recordings(DATA))
        if "tests" in parts: paths.update({c["id"]: c["path"] for s in ("mtg", "gs") for c in kt.load(s)})
        for name, _ in SETS:
            if name != "gtzan" and "tests" not in parts: continue
            for cid in X16.outside(name)[0]: todo[cid] = (paths.get(cid, ""), "test")          # the test clips the sheets hold
    if "real" in parts:
        for s in KS.fsl_usable(): todo[s] = (os.path.join(KS.FSL, "audio", s + ".wav"), "loop")
        for s, v in {**KS.fmak_usable(), **KS.wtc_usable()}.items(): todo[s] = (v["path"], "plain")
    if "open" in parts:
        for r in drawn_open(): todo[r["id"]] = (os.path.join(X4.FMA, "audio", r["id"][4:] + ".mp3"), "plain")
    items = sorted((rid, p, h) for rid, (p, h) in todo.items() if os.path.exists(p)); bad = []; t0 = time.time()
    print(f"recordings {len(todo)}, with audio {len(items)}", flush=True)
    with Pool(n) as pool:
        for k, (rid, err, sec) in enumerate(pool.imap_unordered(_grid_one, items, chunksize=4), 1):
            if err: bad.append((rid, err))
            if k % 500 == 0: print(f"  {k}/{len(items)} {time.time() - t0:.0f}s", flush=True)
    print(f"not read {len(bad)} {bad[:3]}")

# ------------------------------------------------------------------------------------------------ the model
def Net21():
    import torch, torch.nn as nn, torch.nn.functional as Fn, kt_cnn as C
    class Bars(C.Net):
        def __init__(self):
            super().__init__(); self.b1[0] = nn.Conv2d(1 + NPL, C.WIDTH, 5, padding=2, bias=False)
        def forward(self, x):                  # x: (N, 1 + 4, T, 126): the spectrogram, then the four bar planes
            x = torch.cat([self.norm(x[:, :1]), x[:, 1:]], dim=1)
            x = self.drop(Fn.max_pool2d(self.b1(x), 2)); x = self.drop(Fn.max_pool2d(self.b2(x), 2))
            x = self.drop(Fn.max_pool2d(self.b3(x), 2)); x = self.drop(self.b4(x))
            return self.out(Fn.elu(self.pbn(self.proj(x)))).mean(dim=(2, 3))
    return Bars()

def bars_from(base):
    """the bar model started from the shipped model's starting numbers, the weights that read the planes at zero;
    torch's random numbers are left as they were (see the top)."""
    import torch
    st = torch.get_rng_state(); m = Net21(); torch.set_rng_state(st)
    sd = {k: v.clone() for k, v in base.state_dict().items()}; w = sd["b1.0.weight"]
    sd["b1.0.weight"] = torch.cat([w, torch.zeros(w.shape[0], NPL, *w.shape[2:])], dim=1); m.load_state_dict(sd); return m

def shapes21():
    import kt_x4 as X4
    return [(12, 1 + NPL, 5, 5)] + X4.SHAPES[1:]

def shipped_scores21(L126, Pl, flat):
    """(24,) scores of one spectrogram (frames, 126) and its bar planes (4, frames), from the folded float16 numbers
    of the bar model: kt_x4.shipped_scores with the planes beside the spectrogram."""
    import torch, torch.nn.functional as Fn, kt_x4 as X4
    v = torch.from_numpy(flat.astype(np.float32)); at = 2; layers = []
    for o, i, kh, kw in shapes21():
        w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; b = v[at:at + o]; at += o; layers.append((w, b))
    assert at == len(v)
    def stretch(x, p):
        x = torch.from_numpy(np.ascontiguousarray(x, dtype=np.float32))[None, None] * v[0] + v[1]
        p = torch.from_numpy(np.ascontiguousarray(p, dtype=np.float32))[None, :, :, None].expand(1, NPL, x.shape[2], x.shape[3])
        x = torch.cat([x, p], dim=1)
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
            tot += stretch(L126[a:a + m], Pl[:, a:a + m]) * m; wsum += m; a += m
    return tot / wsum

def scores_of(recipe, L126, rid, flat):
    import kt_x4 as X4
    if recipe == "bars": return shipped_scores21(L126, planes(L126.shape[0], load_grid(rid)), flat)
    return X4.shipped_scores(L126, flat)

# ------------------------------------------------------------------------------------------------ training
def main_train(recipe, seed, threads):
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]; bars = recipe == "bars"
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    rng = np.random.default_rng(0)
    pse = [r for r in X4.load_open() if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]   # kt_x4's draw, always seed 0
    for r in pse: r["L"] = np.load(r["path"])["L"]
    if seed == "400": base = C.Net(); torch.manual_seed(400)                 # exactly kt_x4.main_cnn's order
    else: torch.manual_seed(ts); base = C.Net(); rng = np.random.default_rng(ns)
    model = bars_from(base) if bars else base
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    if bars:
        for r in tr + va: r["G"] = planes(r["L"].shape[0], load_grid(r["id"]))
    per_pass = (len(tr) + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    gridded = sum(has_grid(load_grid(r["id"])) for r in tr) if bars else -1
    print(f"[{recipe} {seed}] human-labelled {H}, pseudo-labelled {len(pse)}, validation {len(va)}; training mix {100 * tm:.1f} % minor; {steps} steps" +
          (f"; training recordings with a grid {gridded} of {len(tr)}" if bars else ""), flush=True)
    def inp(L, G):
        X = np.zeros((1 + NPL if bars else 1, L.shape[0], C.NB_MODEL), np.float32); X[0] = L
        if bars: X[1:] = G[:, :, None]
        return X
    def make(rows):
        X = np.zeros((len(rows), 1 + NPL if bars else 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]; ix = np.arange(t0, t0 + C.SNIP)
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL)); ix = np.arange(C.SNIP) % n      # np.resize repeats the frames
            if bars: X[i, 1:] = r["G"][:, ix][:, :, None]
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    @torch.no_grad()
    def validate():
        model.eval(); hit = 0
        for r, y in zip(va, yv):
            hit += int(model(torch.from_numpy(inp(C.crop(r["L"]).astype(np.float32), r.get("G")))[None]).argmax()) == y
        model.train(); return hit / len(va)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); spent = 0.0; first = 1
    ck = os.path.join(CACHE, f"x21_{recipe}_{seed}.state")
    if os.path.exists(ck):                                                      # pick up where a stopped run left off
        z = torch.load(ck, weights_only=False); model.load_state_dict(z["model"]); opt.load_state_dict(z["opt"]); sched.load_state_dict(z["sched"])
        best = z["best"]; spent = z["spent"]; first = z["pass"] + 1; rng.bit_generator.state = z["rng"]; torch.set_rng_state(z["torch_rng"])
        print(f"[{recipe} {seed}] picked up after pass {z['pass']}", flush=True)
    t0 = time.time() - spent; model.train()
    for ep in range(first, C.EPOCHS + 1):
        order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = make([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = validate()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            print(f"[{recipe} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "best": best, "spent": time.time() - t0, "pass": ep,
                        "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state()}, ck + ".tmp"); os.replace(ck + ".tmp", ck)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), os.path.join(CACHE, f"x21_{recipe}_{seed}.pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "numpy": np.__version__, "training_with_grid": gridded,
               "pseudo_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in pse)).encode()).hexdigest(),
               "human_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr_real)).encode()).hexdigest()},
              open(os.path.join(CACHE, f"x21_{recipe}_{seed}.json"), "w"))

# ------------------------------------------------------------------------------------------------ reading as shipped
def _read_model(job):
    """kept in the cache, keyed by the trained file's SHA-256, so a model already read is not read again."""
    tag, recipe, seed = job
    src = os.path.join(CACHE, f"x21_{recipe}_{seed}.pt") if tag != "S" else ""
    key = hashlib.sha256(open(src, "rb").read()).hexdigest() if src else "published"
    keep = os.path.join(CACHE, f"x21_read_{tag}.npz")
    if os.path.exists(keep):
        z = np.load(keep, allow_pickle=False)
        if str(z["key"]) == key: return tag, {name: z[name] for name, _ in SETS}, json.loads(str(z["info"]))
    tag, out, info = _read_model_now(job)
    np.savez(keep + ".tmp.npz", key=key, info=json.dumps(info), **out); os.replace(keep + ".tmp.npz", keep)
    return tag, out, info

def _read_model_now(job):
    tag, recipe, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10, kt_x16 as X16
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    if tag == "S": flat, lean, T = X10.published(); info = {"lean": lean, "temperature": T}; recipe = "shipped"
    else:
        info = json.load(open(os.path.join(CACHE, f"x21_{recipe}_{seed}.json"))); tm = info["train_minor"]
        lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        model = Net21() if recipe == "bars" else C.Net(); model.load_state_dict(torch.load(os.path.join(CACHE, f"x21_{recipe}_{seed}.pt"))); model.eval(); flat = X4.folded(model)
        va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
        lp = np.array([X10.logp(scores_of(recipe, C.crop(r["L"].astype(np.float32)), r["id"], flat)) for r in va]); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
        info.update(lean=lean, temperature=T, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS:
        ids = X16.outside(name)[0]
        out[name] = np.array([X4.shipped_probs(X10.logp(scores_of(recipe, C.crop(np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"].astype(np.float32)), i, flat)), lean, T) for i in ids])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    import kt_x16 as X16
    jobs = [("S", "shipped", None)] + [(t, r, s) for t, r, s in RUNS if os.path.exists(os.path.join(CACHE, f"x21_{r}_{s}.pt"))]; got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(os.path.join(CACHE, "x21_models.json"), "w"), indent=1)
    for name, _ in SETS:
        ids, labels, y, apple = X16.outside(name); others = [t for t, _, _ in RUNS if t != CAND and t in got]
        head = ["id", "label", "apple", "grid bpm"] + [f"S {kt.key_name(k)}" for k in range(24)] + [f"{CAND} {kt.key_name(k)}" for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x21_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                G = load_grid(cid)
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else "", f"{G['grid']['bpm']:.1f}" if has_grid(G) else ""]
                row += [f"{x:.6f}" for x in got["S"][0][name][i]] + [f"{x:.6f}" for x in got[CAND][0][name][i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x21_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ the tables
def sheet(name):
    import kt_x16 as X16
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x21_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = X16.outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x21_clips_{name}.tsv: the clips or labels are not the fixed ones")
    D = {"y": y, "apple": apple, "has": apple >= 0, "P": {}, "top": {}, "conf": {}, "ids": ids, "grid": np.array([r["grid bpm"] != "" for r in rows])}
    for t in ("S", CAND):
        P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"][t] = P; D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
    for t, _, _ in RUNS:
        if t != CAND and f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    Ps = D["P"]["S"]; D["unsure"] = (Ps.max(1) < 0.5) & ((Ps[:, :12] + Ps[:, 12:]).max(1) < 0.5)
    return D

def main_tables():
    import kt_x5 as X5, kt_x16 as X16, kt_x19 as X19
    pct, f1 = X16.pct, X16.f1
    out = []; models = json.load(open(os.path.join(CACHE, "x21_models.json"))) if os.path.exists(os.path.join(CACHE, "x21_models.json")) else {}
    Ds = {name: sheet(name) for name, _ in SETS}; tags = ["S"] + [t for t, _, _ in RUNS if all(t in D["top"] for D in Ds.values())]
    R = [t for t in tags if t[0] == "R"]; B = [t for t in tags if t[0] == "B"]
    names = {"S": "Published file (S)", CAND: f"Candidate ({CAND})"}
    exact = lambda k, y: k == y; homeok = lambda k, y: k % 12 == y % 12
    def pooled(t, ok_of, sel=None, only=None):
        d, a = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sh = D["has"] & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True)
            d += list(ok_of(D["top"][t], D["y"])[sh]); a += list(ok_of(D["apple"], D["y"])[sh])
        return X5.compare(d, a)
    def every(top_of, only=None, unsure=False, grid=None):
        """(keys, labels) over the clips with an Apple key, every clip given a key."""
        k, y = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sel = D["has"] & (D["unsure"] if unsure else True) & ((D["grid"] == grid) if grid is not None else True)
            k += list(top_of(D)[sel]); y += list(D["y"][sel])
        return np.array(k, int), np.array(y, int)
    readers = [("Apple", lambda D: D["apple"])] + [(t, (lambda D, t=t: D["top"][t])) for t in tags]
    spread = lambda v: f"{min(v):.1f} to {max(v):.1f}"

    # the check of the set-up
    c = pooled("S", exact); M = Ds["mtg"]; s = X16.measures(M["y"], M["top"]["S"], M["conf"]["S"])
    out += ["### The check of the set-up", "", f"The published file read here, pooled: {c['n']:,} clips shown, right on {c['deckie']:.1f} percent against Apple's {c['apple']:.1f} (x6_apple_gs_results.md: 2,016 clips, 72.8 against 74.3).", ""]
    if "R0" in tags:
        r0 = X16.measures(M["y"], M["top"]["R0"], M["conf"]["R0"]); ok = True
        out += ["| On MTG | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |", "|---|---:|---:|---:|"]
        for key, nm in (("shown", "a key shown, percent of clips"), ("right", "shown keys right"), ("exact", "every clip given a key: exact")):
            d = r0[key] - s[key]; ok = ok and abs(d) <= 1.0; out.append(f"| {nm} | {f1(s[key])} | {f1(r0[key])} | {d:+.1f} |")
        out += ["", "R0 is within 1.0 point of the published file on each of the three: the set-up is the shipped one." if ok else
                "R0 is more than 1.0 point from the published file on a checked measure: the retraining here is not the shipped file's exactly (see the spread of R0 to R2).", ""]
    # how many clips have a steady beat
    out += ["### How many recordings have a steady beat (a grid the engine keeps: fit_grid's confidence at least 0.5)", "", "| Set | Clips | With a grid | Without |", "|---|---:|---:|---:|"]
    for name, title in SETS:
        D = Ds[name]; g = D["grid"]; out.append(f"| {title.split(',')[0]} | {len(g):,} | {int(g.sum()):,} ({pct(g.sum(), len(g)):.1f} percent) | {int((~g).sum()):,} |")
    if models.get("B0", {}).get("training_with_grid", -1) >= 0:
        v = models["B0"]; out.append(f"\nTraining recordings with a grid: {v['training_with_grid']:,} of {v['human_labelled'] + v['pseudo_labelled']:,}.")
    out.append("")

    # FIRST: the part this is aimed at
    out += ["### First, the part this is aimed at: the home note, every clip given a key", "",
            "Over the clips with an Apple key (2,709 pooled). Not sure: the published file shows neither a key nor a home note. Kinds of wrong answer per 100 clips, as kt_x19.kind sorts them.", "",
            "| Reader | Home note right, pooled | MTG | GiantSteps Key | GTZAN | S not sure, pooled: clips | home note right | S not sure, GiantSteps Key: clips | home note right | Scale right, pooled | Parallel | Relative | A neighbouring scale | Further away |",
            "|---|" + "---:|" * 13]
    H = {}
    for nm, f in readers:
        k, y = every(f); H[nm] = pct(homeok(k, y).sum(), len(y)); kd = X19.kind(k, y)
        cells = [f1(H[nm])] + [f1(pct(homeok(*every(f, only=s_)).sum(), len(every(f, only=s_)[1]))) for s_, _ in SETS]
        ku, yu = every(f, unsure=True); kg, yg = every(f, only="gs", unsure=True)
        cells += [f"{len(yu):,}", f1(pct(homeok(ku, yu).sum(), len(yu))), f"{len(yg):,}", f1(pct(homeok(kg, yg).sum(), len(yg))), f1(pct(X16.num_ok(k, y).sum(), len(y)))]
        cells += [f1(pct((kd == j).sum(), len(y))) for j in (1, 2, 3, 4)]
        out.append(f"| {nm} | " + " | ".join(cells) + " |")
    if R and B: out += ["", f"Home note right, pooled: B {spread([H[t] for t in B])}; R {spread([H[t] for t in R])}; B mean minus R mean {np.mean([H[t] for t in B]) - np.mean([H[t] for t in R]):+.1f} points."]
    out += ["", "| The home note right, every clip given a key | Clips | The first, percent | The second, percent | First minus second, points | 95 percent interval | Only the first | Only the second | Sign test, p |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    if CAND in tags:
        kc, y = every(lambda D: D["top"][CAND]); ks, _ = every(lambda D: D["top"]["S"]); ka, _ = every(lambda D: D["apple"])
        for nm, a_, b_ in ((f"Candidate ({CAND}) against Apple", kc, ka), ("Published file (S) against Apple", ks, ka), (f"Candidate ({CAND}) against Published file (S)", kc, ks)):
            out.append(X5.row(nm, X5.compare(homeok(a_, y), homeok(b_, y))))
        kc, y = every(lambda D: D["top"][CAND], unsure=True); ka, _ = every(lambda D: D["apple"], unsure=True); ks, _ = every(lambda D: D["top"]["S"], unsure=True)
        out.append(X5.row(f"The same on the clips S is not sure of: {CAND} against Apple", X5.compare(homeok(kc, y), homeok(ka, y))))
        out.append(X5.row(f"The same on the clips S is not sure of: {CAND} against S", X5.compare(homeok(kc, y), homeok(ks, y))))
    out.append("")

    # the main measure
    out += ["### Main measure: against Apple, on the clips where the reader shows a key", "", X5.HEAD.format(what="Reader, set")]
    for t in ("S", CAND):
        if t not in tags: continue
        for name, title in SETS: out.append(X5.row(f"{names[t]}, {title.split(',')[0]}", pooled(t, exact, only=name)))
        out.append(X5.row(f"**{names[t]}, pooled**", pooled(t, exact)))
        out.append(X5.row(f"{names[t]}, pooled, major-labelled", pooled(t, exact, lambda y: y < 12)))
        out.append(X5.row(f"{names[t]}, pooled, minor-labelled", pooled(t, exact, lambda y: y >= 12)))
    out += ["", "Every run, pooled (R: the shipped recipe retrained here; B: the bar recipe; 0, 1, 2 the seeds):", "", X5.HEAD.format(what="Run")]
    P = {t: pooled(t, exact) for t in tags}
    for t in tags: out.append(X5.row(t, P[t]))
    out.append("")

    # the mode, the key, the share shown, pooled
    out += ["### The mode, the key and the share shown, pooled over the three sets", "", "Over the clips with an Apple key; Apple gives every clip a key.", "",
            "| Measure | Apple | " + " | ".join(tags) + (" | R spread | B spread | B mean minus R mean |" if R and B else " |"), "|---|" + "---:|" * (1 + len(tags) + (3 if R and B else 0))]
    PM = {}
    for nm, f in readers:
        k, y = every(f); conf = None if nm == "Apple" else np.concatenate([Ds[s_]["conf"][nm][Ds[s_]["has"]] for s_, _ in SETS]); PM[nm] = X16.measures(y, k, conf)
    for key, nm in (("mode_maj", "Mode right when the home note is right: major-labelled"), ("mode_min", "The same, minor-labelled"), ("mode_mean", "The same, mean of the two"),
                    ("exact", "Every clip given a key: exact"), ("shown", "A key shown, percent of clips"), ("right", "Shown keys right")):
        v = [PM[t][key] for t in tags]; line = f"| {nm} | {f1(PM['Apple'][key])} | " + " | ".join(f1(x) for x in v)
        if R and B:
            r = [PM[t][key] for t in R]; b = [PM[t][key] for t in B]; line += f" | {f1(max(r) - min(r))} | {f1(max(b) - min(b))} | {np.mean(b) - np.mean(r):+.1f}"
        out.append(line + " |")
    out.append("")

    # each test set
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; ms = {t: X16.measures(y, D["top"][t], D["conf"][t]) for t in tags}
        ha = D["has"]; ap = X16.measures(y[ha], D["apple"][ha])
        out += [f"### {title}", "", f"Apple gives every clip a key; its column is over the {int(ha.sum()):,} clips it read. Spread: highest minus lowest of the three trainings.", "",
                "| Measure | Apple | S | " + " | ".join(R) + " | R spread | " + " | ".join(B) + " | B spread | B mean minus R mean |", "|---|" + "---:|" * (5 + len(R) + len(B))]
        for key, nm in X16.PER_SET:
            nm = nm.replace(" (added, see the top)", ""); r = [ms[t][key] for t in R]; b = [ms[t][key] for t in B]
            out.append(f"| {nm} | {f1(ap[key])} | {f1(ms['S'][key])} | " + " | ".join(f1(x) for x in r) + f" | {f1(max(r) - min(r)) if len(r) > 1 else ''} | " + " | ".join(f1(x) for x in b) +
                       f" | {f1(max(b) - min(b)) if len(b) > 1 else ''} | {np.mean(b) - np.mean(r):+.1f} |" if r and b else f"| {nm} | {f1(ap[key])} | {f1(ms['S'][key])} |")
        out.append("")

    # with and without a steady beat
    out += ["### With and without a steady beat (described; no rule uses it)", "", "Over the clips with an Apple key, pooled. Shown keys right: on the clips where that reader shows a key.", "",
            "| Clips | Count | Home note right: Apple | S | R mean | " + CAND + " | Shown keys right: S | R mean | " + CAND + " |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for g, nm in ((True, "with a grid"), (False, "without a grid")):
        ka, y = every(lambda D: D["apple"], grid=g)
        if not len(y): continue
        hr = lambda t: pct(homeok(every(lambda D: D["top"][t], grid=g)[0], y).sum(), len(y))
        def shown(t):
            k, c_, yy = [], [], []
            for s_, _ in SETS:
                D = Ds[s_]; sel = D["has"] & (D["grid"] == g); k += list(D["top"][t][sel]); c_ += list(D["conf"][t][sel]); yy += list(D["y"][sel])
            k, c_, yy = np.array(k), np.array(c_), np.array(yy); sh = c_ >= 0.5; return pct((k[sh] == yy[sh]).sum(), sh.sum())
        rm = lambda f: f1(np.mean([f(t) for t in R])) if R else ""
        out.append(f"| {nm} | {len(y):,} | {f1(pct(homeok(ka, y).sum(), len(y)))} | {f1(hr('S'))} | {rm(hr)} | {f1(hr(CAND)) if CAND in tags else ''} | {f1(shown('S'))} | {rm(shown)} | {f1(shown(CAND)) if CAND in tags else ''} |")
    out.append("")

    # the trained files
    if models:
        import kt_x10 as X10
        out += ["### The trained files (none committed)", "", "Each is remade by `python kt_x21.py train <recipe> <seed> --threads 1` and read by `python kt_x21.py read`.", "",
                "| Run | Recipe and seed | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Numbers | Bytes | SHA-256 of the file (16-bit numbers, kt_x4.folded's order) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        if "S" in models: out.append(f"| S | the published file | | | | {models['S']['lean']:.4f} | {models['S']['temperature']:.4f} | 235,598 | 471,196 | `{X10.MODEL_SHA256}` |")
        for t, r, sd in RUNS:
            if t in models:
                v = models[t]; out.append(f"| {t} | `train {r} {sd}` | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} | {100 * v['validation_exact_as_shipped']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['numbers']:,} | {v['bytes']:,} | `{v['sha256']}` |")
        out.append("")

    # the verdict, by the rules fixed at the top
    if CAND in tags:
        c = P[CAND]; ahead = c["diff"] > 0 and c["lo"] > 0
        out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|",
                f"| Ahead of Apple: {CAND}'s pooled difference above zero, interval excluding zero | {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {'yes' if ahead else 'no'} |"]
        if len(R) == 3 and len(B) == 3:
            rng_ = lambda v: f"{X5.signed(min(v))} to {X5.signed(max(v))}"
            dB, dR = [P[t]["diff"] for t in B], [P[t]["diff"] for t in R]; hB, hR = [H[t] for t in B], [H[t] for t in R]
            gain = min(dB) > max(dR) or min(hB) > max(hR); loss = max(dB) < min(dR) or max(hB) < min(hR)
            out += [f"| A gain beyond one training's luck, main measure: lowest B above highest R (pooled difference with Apple) | B {rng_(dB)}; R {rng_(dR)} | {'yes' if min(dB) > max(dR) else 'no'} |",
                    f"| A loss, main measure: highest B below lowest R | the same figures | {'yes' if max(dB) < min(dR) else 'no'} |",
                    f"| A gain on the home note right, every clip, pooled: lowest B above highest R | B {spread(hB)}; R {spread(hR)} | {'yes' if min(hB) > max(hR) else 'no'} |",
                    f"| A loss on the home note: highest B below lowest R | the same figures | {'yes' if max(hB) < min(hR) else 'no'} |", "",
                    f"**Ahead of Apple: {'yes' if ahead else 'no'}. The design against the shipped one: {'mixed (a gain on one rule, a loss on the other)' if gain and loss else 'a gain' if gain else 'a loss' if loss else 'flat'}.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X21: telling the key model where the bars are\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "grids": main_grids(n, *([a[a.index("--parts") + 1].split(",")] if "--parts" in a else []))
    elif a[1] == "train": main_train(a[2], a[3], int(a[a.index("--threads") + 1]) if "--threads" in a else 1)
    elif a[1] == "read": main_read(n)
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
