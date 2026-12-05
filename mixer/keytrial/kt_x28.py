#!/usr/bin/env python3
"""Key trial X28: propose, then pick. The shipped model proposes its three likeliest keys; a second model, shown the
recording lined up on one candidate at a time, picks among them.

  python kt_x28.py feats [--jobs 4]           spectrograms: the human-labelled recordings (kt_ship.py feats) and the
                                              three test sets (MTG, GiantSteps Key, GTZAN)
  python kt_x28.py propose [--jobs 4]         the published file reads every training, validation and test recording
                                              once, as shipped -> $CACHE/x28_propose.npz; the check against the sheets
  python kt_x28.py train K <seed> [--threads 1]   the picker, taught on the proposer's close calls; seeds 0, 1, 2
  python kt_x28.py train U <seed> [--threads 1]   the control, taught on random wrong keys; seeds 0, 1, 2
  python kt_x28.py read [--jobs 4]            every picker on the test clips' candidates -> $CACHE/x28_read.npz
  python kt_x28.py tables                     the sheets x28_clips_<set>.tsv and every table -> x28_propose_pick_results.md
  python kt_x28.py cost                       numbers, bytes and reading time of the two-step reader
  (data and the published file as key trials X9, X10 and X13 fetch them; see README.md)

EVALUATION ONLY. No audio, data set or trained number is written into the repository and no model file is published.
The sheets hold clip ids, labels, Apple's keys and the readers' answers and probabilities.

=====================================================================================================================
FIXED ON DEC 5, 2026, BEFORE ANY TEST SCORE OF THIS TRIAL WAS LOOKED AT (committed before the first training ran).
Nothing below is fitted, tuned or chosen on a test clip. Each choice is from a stated principle or from the shipped
recipe's validation recordings (the human-labelled recordings whose uploader or artist group % 5 == 0).
=====================================================================================================================
WHAT IS KNOWN (key trials X19, X26, X13). Over the 2,709 test clips with an Apple key the shipped model's likeliest
  key is right on 63.3 percent, Apple's on 67.8; the right key is among its two likeliest on 80.9, three on 87.6, four
  on 91.0. When the right key is its second, its first is the other mode on the same home note 48 percent of the
  time, a neighbouring scale 31, the relative key 16. On the clips it doubts, its answer wavers through the clip while
  the notes hold still, and its doubt is mostly between keys a fifth apart. X13: a second model taught on the same
  material as the first heard nothing the first did not. So the second model here is given something the first does
  not have, and is taught on the first one's own mistakes.

THE PROPOSER. The published file deckie-key-2b4fe8fa.f16 (SHA-256 checked), read once as shipped (kt_x4.shipped_scores
  then shipped_probs with the pinned lean and temperature). Unchanged. Its 24 probabilities are p.

THE CANDIDATES. The proposer's three likeliest keys. Why three: the brief's figures put the right key in the top two
  on 80.9 percent, three on 87.6, four on 91.0; the third adds 6.7 points of reach, the fourth 3.4, and every extra
  candidate is one more chance to spoil a right first choice. Three also covers the three near keys the proposer
  confuses (the other mode, a neighbouring scale, the relative key) beside its first. Fixed, not tuned.

THE PICKER. A second, separate model. For one candidate home note it is shown the recording's spectrogram moved so
  that home note is always the note A (kt_x13.align: shift ((9 - home) + 4) mod 12 - 4, one of the twelve window
  positions the cached 148 bands allow, no band wrapped), so it learns once what "home" sounds like. It gives two
  numbers: how well the recording fits a major key on that home note, and a minor key; the candidate's mode picks
  which is read (the mode is given to it). Two candidates on the same home note share one reading.
  What it has that the proposer does not:
    (1) Lined up on the candidate, with the mode given: the question it answers is "is this the key", not "which of
        24".
    (2) One judgement on the whole recording in place of a vote of moments. The proposer scores each moment and
        averages the 24 scores over the clip (kt_cnn.Net: the mean over time of per-moment key scores), which is the
        part X26 found wavering on doubted clips. The picker's layers up to one description per moment are the
        proposer's kind (four blocks of convolutions, the last layer reading the whole pitch axis per moment), then
        the description's mean and its spread (standard deviation) over the whole recording are taken first, and two
        small dense layers decide from those: what stays put across the recording is weighed together before any
        decision. It is taught on windows of 60 seconds (the proposer: 30) and reads the whole clip.
    (3) It is taught to separate the right key from the keys the proposer itself ranks high for that recording
        (below), where the proposer was taught to separate it from all 23.
  What it is not given, and why: no view below the proposer's 55 Hz (the cached bands' spare low ones are spent on
    lining up; below about 45 Hz the front end's 2.7 Hz bins cannot tell semitones apart, so a lower view would need
    a new front end, a second decode, a larger change); no bar grid (key trial X21's) and no separate bass view (X22's):
    other sessions test those, and adding them here would leave this trial unable to say what helped.
  Its shape (PickNet below): kt_cnn.Net's four blocks at width 8 in place of 12 (8, 16, 32, 64 maps), the same 5x5
    first layer, batch normalisation, ELU, 2x2 max pooling after the first three blocks and dropout 0.2; one layer
    reading the whole pitch axis per moment to 32 numbers; mean and standard deviation over time (64); a dense layer
    to 32 with ELU; a dense layer to 2. 106,764 numbers with batch normalisation (fewer once folded). Width 8: the
    picker reads up to three home notes a song, so at the proposer's width the reader would cost four times the
    proposer; at width 8 about half as much again each. Fixed from the cost, not tuned.

WHAT IT IS TAUGHT ON. The shipped recipe's human-labelled training recordings (kt_ship.load_real: the Freesound loops,
  FMAK songs and Clavier recordings under CC0, CC BY or a public-domain mark; group % 5 != 0), exact labels. Not the
  2,000 open clips labelled by the untrained reader (right about two times in three, weakest exactly on the near-key
  choices that are the picker's whole job), and not the open recordings labelled by the shipped model (key trial X10's
  teacher labels): those are the proposer's own answers, and a picker taught to reproduce them is the X13 danger.
  For each recording, a set of three: the right key and two wrong keys, and a softmax over the three scores with the
  right key as the target (cross-entropy).
    K, the picker: the two wrong keys the proposer ranks highest for that recording (the published file read once, as
    shipped, on the whole recording; the close calls). Fixed per recording.
    U, the control: two wrong keys drawn at random from the 23, afresh each time the recording is used. Everything
    else as K, so a difference between K and U is the close calls' doing and a gain both share is the split's.
  The proposer was itself taught on these recordings, so its close calls here are the keys it ranks next, even where
  it is sure; they are still the keys it confuses with the right one, which is what the picker is shown.
  Every batch: 16 recordings, 8 with a major label and 8 with a minor one, drawn at random (so the picker has no lean
  of its own between the modes, and the proposer's pinned lean stays the only one). One window of 60 seconds (300
  frames; shorter recordings repeated, as the shipped recipe does) at a random place, the same window for all three
  candidates. Adam, learning rate 1e-3, weight decay 1e-4, one-cycle schedule (kt_cnn's); 60 passes of
  ceil(H / 16) steps (half the shipped recipe's passes, for the 60-second windows' cost: about 1.6 hours a training
  on one thread). The training's whole state is saved after every validation pass, and a stopped training resumes.
  Validation every 4 passes on the validation recordings, read as at test time (below, picker temperature 1): the
  two-step reader's key right with every recording given a key; kept: the best pass from pass 20 on (a third, as
  shipped; a tie goes to the later pass).

HOW THE TWO ARE JOINED. For the three candidates c: p'(c) = M p(c) exp(s(c) / t) / sum over the three of p exp(s / t),
  M the proposer's probability on the three together; the other 21 keys keep p. s(c) is the picker's number for c.
  This is the proposer's probability taken as the prior and the picker's answer among the three as the evidence
  (a product, each weighed once). t, the picker's one temperature, is fitted after training on the validation
  recordings (the least mean negative log-probability of the right key under p', on a grid of 41 values from 0.25 to
  4, equal in the logarithm); recordings whose right key is not among the three do not move it. Then the shipped
  reader's three answers (kt_x4.three): a key at 0.5, else the home note at 0.5, else not sure.

SEEDS AND THE CANDIDATE, named here. Seed 0: torch.manual_seed(400), numpy default_rng(0); seeds 1, 2: both 1, both 2
  (key trials X10 and X13's seeds). Runs K0, K1, K2 and U0, U1, U2.
  THE CANDIDATE: the published file with picker K0. K1 and K2 give the spread; nothing is chosen among seeds.

THE CHECK BEFORE THE COMPARISON. The published file read here must give key trial X6's sheets (x6_probs_mtg.tsv,
  x6_probs_gs.tsv) within 0.001 on every probability, and the same likeliest key as x9_gtzan.tsv (made by the Swift
  reader) on every GTZAN clip; the largest difference is reported. If not, the report says so.

THE TEST CLIPS: key trial X19's 2,709 (MTG 1,270, GiantSteps Key 604, GTZAN 835: every clip with a plain label and an
  Apple key; kt_x19.sheets). Pooled means these three.

THE MEASURES.
  First: every clip given its likeliest key: right, pooled and each set, for the proposer alone (S) and each run;
  the right key in S's top two and three, beside it. Of the clips where the right key is S's second or third
  choice, how many the two-step reader gets right (recovered); of the clips where S's first choice is right, how many
  it gets wrong (spoiled); the exact sign test of the two counts. Then the home note of the likeliest key right on
  every clip and on the clips S is not sure of (neither a key nor a home note at 0.5); wrong answers by kind
  (kt_x19.kind: the other mode on the same home note, the relative key, a neighbouring scale, further away).
  Main: pooled over the three sets, on the clips where the reader shows a key at 0.5, its share right minus Apple's
  on those clips (kt_x5.compare: the paired interval of 10,000 draws, seed 20261204, and the exact sign test), and the
  same by the label's mode; each set alone.
  The share shown a key, and wrong keys shown per 100 songs. Each of these for every run, with the mean and range of
  K0 to K2 and of U0 to U2. Cost: the picker's numbers and bytes at 16 bits, and the reading time of a five-minute
  song (the proposer once and the picker on three home notes, one thread).

WHAT COUNTS, fixed here.
  The picker picks better than the proposer: each of K0, K1, K2 recovers more clips than it spoils (pooled), and for
    K0 the sign test of recovered against spoiled has p under 0.05.
  It was the close calls: the mean of K0 to K2 minus the mean of U0 to U2 on pooled key right (every clip given a
    key) is larger than the larger of the two ranges. If K and U do not differ so, and each of the six runs is above
    S on that measure, the gain is the split's (a second look at the candidates), not the close calls'. If neither
    family's three runs are all above S, the split did not help.
  Ahead of Apple: the candidate's pooled difference is above zero and its interval excludes zero.
  A missing key is better than a wrong one: the candidate's wrong keys shown per 100 songs set beside S's; more of
    them is reported as a cost whatever else is gained.
====================================================================================================================="""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
SEEDS = {"0": (400, 0), "1": (1, 1), "2": (2, 2)}            # name -> torch seed, numpy seed
RUNS = [f"{k}{s}" for k in "KU" for s in "012"]
REF = 9                                                      # the note a candidate's home note is moved to (A)
NCAND, NWRONG = 3, 2
WIDTH, PROJ, HID = 8, 32, 32
SNIP, PASSES, BATCH, VAL_EVERY = 300, 60, 16, 4
LR, WD, DROP = 1e-3, 1e-4, 0.2
TGRID = np.exp(np.linspace(np.log(0.25), np.log(4.0), 41))
RESULTS = os.path.join(kt.HERE, "x28_propose_pick_results.md")
BEGIN, END = "<!-- tables: written by kt_x28.py tables; begin -->", "<!-- tables: end -->"
SETS = ("MTG", "GiantSteps Key", "GTZAN")
SHEET = {"MTG": "mtg", "GiantSteps Key": "gs", "GTZAN": "gtzan"}

def align(home): return (REF - int(home) + 4) % 12 - 4

# ------------------------------------------------------------------------------------------------ the picker
def picknet():
    import torch, torch.nn as nn, torch.nn.functional as Fn, kt_cnn as C
    class PickNet(nn.Module):
        def __init__(self, c=WIDTH, drop=DROP):
            super().__init__()
            def block(i, o, k1=3):
                return nn.Sequential(nn.Conv2d(i, o, k1, padding=k1 // 2, bias=False), nn.BatchNorm2d(o), nn.ELU(),
                                     nn.Conv2d(o, o, 3, padding=1, bias=False), nn.BatchNorm2d(o), nn.ELU())
            self.norm = nn.BatchNorm2d(1)
            self.b1, self.b2, self.b3, self.b4 = block(1, c, 5), block(c, 2 * c), block(2 * c, 4 * c), block(4 * c, 8 * c)
            self.drop = nn.Dropout2d(drop)
            self.proj = nn.Conv2d(8 * c, PROJ, (1, C.NB_MODEL // 8), bias=False); self.pbn = nn.BatchNorm2d(PROJ)
            self.head = nn.Sequential(nn.Linear(2 * PROJ, HID), nn.ELU(), nn.Linear(HID, 2))
        def forward(self, x):                      # x: (N, 1, T, 126), lined up on one home note -> (N, 2): major, minor
            x = self.norm(x)
            x = self.drop(Fn.max_pool2d(self.b1(x), 2)); x = self.drop(Fn.max_pool2d(self.b2(x), 2)); x = self.drop(Fn.max_pool2d(self.b3(x), 2))
            x = self.drop(self.b4(x)); h = Fn.elu(self.pbn(self.proj(x)))[..., 0]          # (N, PROJ, T/8): one description a moment
            sd = h.std(2) if h.shape[2] > 1 else torch.zeros_like(h[..., 0])
            return self.head(torch.cat([h.mean(2), sd], 1))
    return PickNet

# ------------------------------------------------------------------------------------------------ data
def lists():
    """the shipped recipe's human-labelled training and validation recordings (kt_ship.load_real, its split)."""
    import kt_ship as KS
    real = KS.with_L(KS.load_real()); return [r for r in real if r["group"] % 5 != 0], [r for r in real if r["group"] % 5 == 0]

def key_of_row(r): return int(np.asarray(r["target"]).argmax())

def test_clips():
    """kt_x19's 2,709 clips: {set: ids, y, apple, S's sheet answer and likeliest key}."""
    import kt_x19 as X19
    return X19.sheets()

def test_L(cid): return np.load(os.path.join(CACHE, "feat", cid + ".npz"))["L"]

def main_feats(n):
    """kt_ship.py feats (the human-labelled recordings, as the shipped recipe reads them) and the test clips'
    spectrograms as kt_x10.main_feats decodes them (key_parity.load44, kt_extract.logspec)."""
    import kt_ship as KS, kt_x10 as X10, kt_x9 as X9
    from multiprocessing import Pool
    os.makedirs(os.path.join(CACHE, "feat"), exist_ok=True); KS.main_feats(n)
    todo = {}
    for c in kt.load("mtg") + kt.load("gs"): todo.setdefault(c["id"], c["path"])
    todo.update(X9.gtzan_recordings(DATA)); need = {i for s in test_clips().values() for i in s["ids"]}
    todo = {k: v for k, v in todo.items() if k in need}; bad = []
    with Pool(n) as pool:
        for cid, err in pool.imap_unordered(X10._test_one, sorted(todo.items()), chunksize=4):
            if err: bad.append((cid, err))
    print(f"test clips needed {len(need)}, with audio {len(todo)}, not read {len(bad)} {bad[:3]}")

# ------------------------------------------------------------------------------------------------ the proposer
_FLAT = None
def _propose_one(item):
    global _FLAT
    import torch, kt_cnn as C, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    if _FLAT is None: _FLAT = X10.published()
    flat, lean, T = _FLAT; rid, L = item
    s = X4.shipped_scores(C.crop(L.astype(np.float32)), flat)
    return rid, None if s is None else X4.shipped_probs(s, lean, T)

def main_propose(n):
    from multiprocessing import Pool
    tr, va = lists(); T = test_clips(); items = [("tr:" + r["id"], r["L"]) for r in tr] + [("va:" + r["id"], r["L"]) for r in va]
    items += [(f"{s}:{i}", test_L(i)) for s in SETS for i in T[s]["ids"] if os.path.exists(os.path.join(CACHE, "feat", i + ".npz"))]
    p = os.path.join(CACHE, "x28_propose.npz"); have = proposals() if os.path.exists(p) else {}   # resumable: test sets may arrive later
    with Pool(n) as pool: res = dict(pool.imap_unordered(_propose_one, [x for x in items if x[0] not in have], chunksize=8))
    miss = [k for k, v in res.items() if v is None]; res = {**have, **{k: v for k, v in res.items() if v is not None}}
    np.savez_compressed(p, ids=np.array(list(res)), P=np.array(list(res.values())))
    print(f"read {len(res)}, no answer (too short) {len(miss)} {miss[:5]}; test clips {sum(':' in k and k[:3] not in ('tr:', 'va:') for k in res)} of {sum(len(T[s]['ids']) for s in SETS)}")
    if all(f"{s}:{i}" in res for s in SETS for i in T[s]["ids"]): check()

def proposals():
    z = np.load(os.path.join(CACHE, "x28_propose.npz")); return dict(zip([str(i) for i in z["ids"]], z["P"]))

def check():
    """the check before the comparison (see the top)."""
    P = proposals(); T = test_clips(); out = {}
    for s, f in (("MTG", "x6_probs_mtg.tsv"), ("GiantSteps Key", "x6_probs_gs.tsv"), ("GTZAN", "x9_gtzan.tsv")):
        rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t")}; d = []; same = 0; n = 0
        for i in T[s]["ids"]:
            if i not in rows: continue
            q = np.array([float(rows[i][kt.key_name(k)]) for k in range(24)]); p = P[f"{s}:{i}"]; d.append(np.abs(p - q).max()); same += int(p.argmax() == q.argmax()); n += 1
        out[s] = {"clips": n, "largest_difference": float(max(d)), "within_0.001": int(sum(x <= 0.001 for x in d)), "same_likeliest_key": same}
    json.dump(out, open(os.path.join(CACHE, "x28_check.json"), "w"), indent=1); print(json.dumps(out, indent=1)); return out

def top(P, k=NCAND): return np.argsort(-P, axis=-1, kind="stable")[..., :k]

# ------------------------------------------------------------------------------------------------ joining
def join(P, cands, s, t):
    """p' (see the top): P (N, 24), cands (N, 3) key indices, s (N, 3) the picker's numbers, t its temperature."""
    P = P.copy(); i = np.arange(len(P))[:, None]; pc = P[i, cands]; M = pc.sum(1, keepdims=True)
    w = pc * np.exp((s - s.max(1, keepdims=True)) / t); P[i, cands] = M * w / w.sum(1, keepdims=True); return P

def pick_numbers(model, L, cands):
    """the picker's number for each candidate key of one recording (its whole spectrogram L, 148 bands)."""
    import torch, kt_cnn as C
    out = {}
    with torch.no_grad():
        for h in sorted({int(c) % 12 for c in cands}):
            x = torch.from_numpy(np.ascontiguousarray(C.crop(L, align(h)), dtype=np.float32))[None, None]; out[h] = model(x)[0].numpy()
    return np.array([out[int(c) % 12][int(c) // 12] for c in cands], dtype=np.float64)

def fit_t(P, cands, s, y):
    nll = [-np.log(np.maximum(join(P, cands, s, t)[np.arange(len(y)), y], 1e-12)).mean() for t in TGRID]
    return float(TGRID[int(np.argmin(nll))])

# ------------------------------------------------------------------------------------------------ training
def main_train(kind, seed, threads):
    import torch, torch.nn.functional as Fn
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]; tag = f"{kind}{seed}"
    tr, va = lists(); Pall = proposals()
    Ptr = np.array([Pall["tr:" + r["id"]] for r in tr]); Pva = np.array([Pall["va:" + r["id"]] for r in va])
    ytr = np.array([key_of_row(r) for r in tr]); yva = np.array([key_of_row(r) for r in va])
    close = np.array([[k for k in np.argsort(-p, kind="stable") if k != y][:NWRONG] for p, y in zip(Ptr, ytr)])
    cva = top(Pva); maj = np.flatnonzero(ytr < 12); mnr = np.flatnonzero(ytr >= 12)
    per_pass = (len(tr) + BATCH - 1) // BATCH; steps = PASSES * per_pass
    torch.manual_seed(ts); model = picknet()(); rng = np.random.default_rng(ns)
    opt = torch.optim.Adam(model.parameters(), lr=LR, weight_decay=WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=LR, total_steps=steps)
    state_p = os.path.join(CACHE, f"x28_{tag}_state.pt"); k0 = 0; best = (-1.0, None, 0); hist = []; secs = 0.0
    if os.path.exists(state_p):
        st = torch.load(state_p, weights_only=False); model.load_state_dict(st["model"]); opt.load_state_dict(st["opt"]); sched.load_state_dict(st["sched"])
        rng.bit_generator.state = st["rng"]; torch.set_rng_state(st["torch_rng"]); k0, best, hist, secs = st["step"], st["best"], st["hist"], st["secs"]
        print(f"[{tag}] resumed at step {k0} of {steps}", flush=True)
    import kt_cnn as C, kt_x19 as X19
    kk = X19.kind(close.ravel(), np.repeat(ytr, NWRONG))
    info = {"training_recordings": len(tr), "major": int(len(maj)), "minor": int(len(mnr)), "validation_recordings": len(va), "steps": steps,
            "close_calls_by_kind": {X19.KINDS[j]: int((kk == j).sum()) for j in range(5)}, "proposer_right_on_training": float((Ptr.argmax(1) == ytr).mean())}
    print(f"[{tag}] {info}", flush=True)
    def validate():
        model.eval(); s = np.array([pick_numbers(model, r["L"], c) for r, c in zip(va, cva)]); model.train()
        return float((join(Pva, cva, s, 1.0).argmax(1) == yva).mean())
    t0 = time.time() - secs; model.train()
    for k in range(k0 + 1, steps + 1):
        idx = np.concatenate([rng.choice(maj, BATCH // 2, replace=False), rng.choice(mnr, BATCH // 2, replace=False)])
        X, where = [], []
        for i in idx:
            y = int(ytr[i])
            wrong = close[i] if kind == "K" else rng.choice(np.array([q for q in range(24) if q != y]), NWRONG, replace=False)
            cands = [y] + [int(q) for q in wrong]; n = tr[i]["L"].shape[0]
            t_0 = int(rng.integers(0, n - SNIP + 1)) if n >= SNIP else None; row = {}
            for h in sorted({c % 12 for c in cands}):
                Lh = C.crop(tr[i]["L"], align(h)).astype(np.float32)
                row[h] = len(X); X.append(Lh[t_0:t_0 + SNIP] if t_0 is not None else np.resize(Lh, (SNIP, Lh.shape[1])))
            where.append([(row[c % 12], c // 12) for c in cands])
        out = model(torch.from_numpy(np.stack(X))[:, None])
        S = torch.stack([torch.stack([out[a, b] for a, b in w]) for w in where])          # (BATCH, 3), the right key first
        loss = Fn.cross_entropy(S, torch.zeros(len(where), dtype=torch.long)); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if k % per_pass == 0 and ((k // per_pass) % VAL_EVERY == 0 or k == steps):
            ep = k // per_pass; acc = validate()
            if acc >= best[0] and ep >= PASSES // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            hist.append((ep, acc, float(loss))); secs = time.time() - t0
            print(f"[{tag}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) loss {float(loss):.3f} {secs:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state(),
                        "step": k, "best": best, "hist": hist, "secs": secs}, state_p + ".tmp"); os.replace(state_p + ".tmp", state_p)
    model.load_state_dict(best[1]); model.eval()
    s = np.array([pick_numbers(model, r["L"], c) for r, c in zip(va, cva)]); t = fit_t(Pva, cva, s, yva)
    p = os.path.join(CACHE, f"x28_{tag}.pt"); torch.save(model.state_dict(), p)
    info.update({"stopped_at_pass": best[2], "validation_exact_t1": best[0], "temperature": t, "validation_exact_fitted_t": float((join(Pva, cva, s, t).argmax(1) == yva).mean()),
                 "validation_exact_proposer": float((Pva.argmax(1) == yva).mean()), "history": hist, "seconds": time.time() - t0,
                 "sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(), "command": f"python kt_x28.py train {kind} {seed} --threads {threads}", "seeds": {"torch": ts, "numpy": ns}})
    json.dump(info, open(os.path.join(CACHE, f"x28_{tag}.json"), "w"), indent=1); print(f"[{tag}] done: {json.dumps({k: v for k, v in info.items() if k != 'history'})}", flush=True)

# ------------------------------------------------------------------------------------------------ reading
def load_run(tag):
    import torch
    m = picknet()(); m.load_state_dict(torch.load(os.path.join(CACHE, f"x28_{tag}.pt"))); m.eval(); return m

def _read_run(tag):
    import torch
    torch.set_num_threads(1); m = load_run(tag); P = proposals(); T = test_clips(); out = {}
    for s in SETS:
        Ps = np.array([P[f"{s}:{i}"] for i in T[s]["ids"]]); c = top(Ps)
        out[s] = np.array([pick_numbers(m, test_L(i), cc) for i, cc in zip(T[s]["ids"], c)])
    return tag, out

def main_read(n):
    from multiprocessing import Pool
    with Pool(min(n, len(RUNS))) as pool: res = dict(pool.imap_unordered(_read_run, RUNS))
    np.savez_compressed(os.path.join(CACHE, "x28_read.npz"), **{f"{t}|{s}": res[t][s] for t in RUNS for s in SETS}); print("read", sorted(res))

# ------------------------------------------------------------------------------------------------ the tables
def readers():
    """{set: {"y", "apple", "S": P, run: P'}} with each run's temperature from its training's validation."""
    P = proposals(); T = test_clips(); z = np.load(os.path.join(CACHE, "x28_read.npz")); out = {}
    info = {t: json.load(open(os.path.join(CACHE, f"x28_{t}.json"))) for t in RUNS}
    for s in SETS:
        Ps = np.array([P[f"{s}:{i}"] for i in T[s]["ids"]]); c = top(Ps); d = {"ids": T[s]["ids"], "y": T[s]["y"], "apple": T[s]["apple"], "S": Ps, "cands": c}
        for t in RUNS: d[t] = join(Ps, c, z[f"{t}|{s}"], info[t]["temperature"])
        out[s] = d
    return out, info

def pooled(R, f): return np.concatenate([R[s][f] for s in SETS])

def measures(P, y, apple, S):
    import kt_x4 as X4, kt_x5 as X5, kt_x19 as X19
    kind, k, h = X4.three(P); pred = P.argmax(1); ok = pred == y; shown = kind == 0
    sk, _, _ = X4.three(S); s_unsure = sk == 2; rank = (np.argsort(-S, 1, kind="stable") == y[:, None]).argmax(1)
    rec = int(((rank == 1) | (rank == 2))[ok].sum()); spo = int(((rank == 0) & ~ok).sum())
    kk = X19.kind(pred, y)
    return {"key": 100 * ok.mean(), "home": 100 * (pred % 12 == y % 12).mean(), "home_unsure": 100 * (pred % 12 == y % 12)[s_unsure].mean(), "n_unsure": int(s_unsure.sum()),
            "rec": rec, "spo": spo, "rec_of": int(((rank == 1) | (rank == 2)).sum()), "spo_of": int((rank == 0).sum()), "p_rs": kt.sign_p(rec, spo),
            "kinds": [100 * (kk == j).mean() for j in range(5)], "shown": 100 * shown.mean(), "wrong100": 100 * (shown & ~ok).mean(),
            "cmp": X5.compare(ok[shown], (apple == y)[shown]), "cmp_maj": X5.compare(ok[shown & (y < 12)], (apple == y)[shown & (y < 12)]),
            "cmp_min": X5.compare(ok[shown & (y >= 12)], (apple == y)[shown & (y >= 12)]), "top2": 100 * (rank < 2).mean(), "top3": 100 * (rank < 3).mean()}

def main_tables():
    import kt_x5 as X5, kt_x19 as X19
    R, info = readers(); names = ["S"] + RUNS; ch = json.load(open(os.path.join(CACHE, "x28_check.json")))
    M = {}
    for s in SETS + ("Pooled",):
        g = (lambda f: R[s][f]) if s != "Pooled" else (lambda f: pooled(R, f))
        M[s] = {n: measures(g(n), g("y"), g("apple"), g("S")) for n in names}
    f1 = lambda x: f"{x:.1f}"; sg = X5.signed; L = []
    L += ["### The check before the comparison", "", "| Set | Clips | Every probability within 0.001 of the sheet | Largest difference | Same likeliest key |", "|---|---:|---:|---:|---:|"]
    for s in SETS: c = ch[s]; L.append(f"| {s} | {c['clips']:,} | {c['within_0.001']:,} | {c['largest_difference']:.4f} | {c['same_likeliest_key']:,} |")
    L += ["", "### The trainings", "", "| Run | Taught against | Stopped at pass | Validation: proposer alone, key right | Validation: two-step, key right (t = 1) | Temperature t | Validation, two-step at t | Hours | SHA-256 of the trained file |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for t in RUNS:
        i = info[t]; L.append(f"| {t} | {'the proposer’s close calls' if t[0] == 'K' else 'random wrong keys'} | {i['stopped_at_pass']} | {100 * i['validation_exact_proposer']:.1f} | {100 * i['validation_exact_t1']:.1f} | {i['temperature']:.2f} | {100 * i['validation_exact_fitted_t']:.1f} | {i['seconds'] / 3600:.1f} | `{i['sha256']}` |")
    L += ["", f"Validation recordings: {info['K0']['validation_recordings']}; training recordings: {info['K0']['training_recordings']} ({info['K0']['major']} major, {info['K0']['minor']} minor). "
          f"The close calls K is taught on, by kind: " + ", ".join(f"{k} {v}" for k, v in info["K0"]["close_calls_by_kind"].items() if k != "right") + "."]
    def spread(s, f, runs):
        v = [f(M[s][r]) for r in runs]; return f"{np.mean(v):.1f} ({min(v):.1f} to {max(v):.1f})"
    L += ["", "### First: every clip given its likeliest key", "", "Key right, percent. S is the proposer alone (the published file); K the picker taught on the close calls; U the control taught on random wrong keys.", "",
          "| Set | Right key in S's top two | Top three | S | K0 (the candidate) | K1 | K2 | K mean (range) | U0 | U1 | U2 | U mean (range) |", "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|"]
    for s in SETS + ("Pooled",):
        m = M[s]; L.append(f"| {s} | {f1(m['S']['top2'])} | {f1(m['S']['top3'])} | {f1(m['S']['key'])} | " + " | ".join(f1(m[r]['key']) for r in RUNS[:3]) + f" | {spread(s, lambda x: x['key'], RUNS[:3])} | "
                           + " | ".join(f1(m[r]['key']) for r in RUNS[3:]) + f" | {spread(s, lambda x: x['key'], RUNS[3:])} |")
    L += ["", "Pooled: of the clips where the right key is S's second or third choice, how many the two-step reader gets right (recovered); of the clips where S's first choice is right, how many it gets wrong (spoiled).", "",
          "| Run | S's second or third is right | Recovered | S's first is right | Spoiled | Net, clips | Sign test, p |", "|---|---:|---:|---:|---:|---:|---:|"]
    for r in RUNS:
        m = M["Pooled"][r]; L.append(f"| {r} | {m['rec_of']:,} | {m['rec']} | {m['spo_of']:,} | {m['spo']} | {m['rec'] - m['spo']:+d} | {X5.p_text(m['p_rs'])} |")
    L += ["", "Home note of the likeliest key right, percent, pooled: on every clip, and on the clips S is not sure of.", "", "| Reader | Every clip | Clips S is not sure of |", "|---|---:|---:|"]
    for n in names: m = M["Pooled"][n]; L.append(f"| {n} | {f1(m['home'])} | {f1(m['home_unsure'])} ({m['n_unsure']:,} clips) |")
    L += ["", "Every clip's likeliest key by kind, percent of clips, pooled (kt_x19.kind).", "", "| Reader | " + " | ".join(X19.KINDS) + " |", "|---|" + "---:|" * 5]
    for n in names: L.append(f"| {n} | " + " | ".join(f1(x) for x in M["Pooled"][n]["kinds"]) + " |")
    L += ["", "### Main: against Apple on the clips where the reader shows a key", "", X5.HEAD.format(what="Reader, set")]
    for n in names:
        for s in SETS + ("Pooled",):
            L.append(X5.row(f"{n}, {s}" if s != "Pooled" else f"**{n}, pooled**", M[s][n]["cmp"]))
    L += ["", "By the label's mode, pooled.", "", X5.HEAD.format(what="Reader, label")]
    for n in names: L += [X5.row(f"{n}, major-labelled", M["Pooled"][n]["cmp_maj"]), X5.row(f"{n}, minor-labelled", M["Pooled"][n]["cmp_min"])]
    L += ["", "### Keys shown", "", "| Reader | " + " | ".join(f"{s}: shown, percent | wrong shown per 100" for s in SETS + ("Pooled",)) + " |", "|---|" + "---:|---:|" * 4]
    for n in names: L.append(f"| {n} | " + " | ".join(f"{f1(M[s][n]['shown'])} | {f1(M[s][n]['wrong100'])}" for s in SETS + ("Pooled",)) + " |")
    L += ["", "Spread over the three trainings, pooled: mean (range).", "", "| Measure | K | U |", "|---|---|---|"]
    for lab, f in (("Every clip, key right", lambda x: x["key"]), ("Shown keys: Deckie minus Apple, points", lambda x: x["cmp"]["diff"]), ("Shown, percent", lambda x: x["shown"]),
                   ("Wrong keys shown per 100", lambda x: x["wrong100"]), ("Home note right", lambda x: x["home"]), ("Net recovered minus spoiled, clips", lambda x: x["rec"] - x["spo"])):
        L.append(f"| {lab} | {spread('Pooled', f, RUNS[:3])} | {spread('Pooled', f, RUNS[3:])} |")
    if os.path.exists(os.path.join(CACHE, "x28_cost.json")):
        c = json.load(open(os.path.join(CACHE, "x28_cost.json")))
        L += ["", "### Cost", "", "| | Numbers | Bytes at 16 bits | Seconds for a five-minute song, one thread |", "|---|---:|---:|---:|",
              f"| Proposer (the published file) | {c['proposer_numbers']:,} | {c['proposer_bytes']:,} | {c['proposer_s']:.3f} |",
              f"| Picker, three home notes | {c['picker_numbers']:,} | {c['picker_bytes']:,} | {c['picker_s']:.3f} |",
              f"| Two-step reader | {c['proposer_numbers'] + c['picker_numbers']:,} | {c['proposer_bytes'] + c['picker_bytes']:,} | {c['proposer_s'] + c['picker_s']:.3f} |"]
    write(L); sheets(R); print("\n".join(L))

def write(lines):
    txt = open(RESULTS).read() if os.path.exists(RESULTS) else f"{BEGIN}\n{END}\n"
    a, b = txt.index(BEGIN) + len(BEGIN), txt.index(END); open(RESULTS, "w").write(txt[:a] + "\n" + "\n".join(lines) + "\n" + txt[b:])

def sheets(R):
    import kt_x4 as X4
    ans = ("key", "home note", "not sure")
    for s in SETS:
        d = R[s]; cols = ["id", "label", "apple", "S_rank_of_label"] + [f"{n}_{w}" for n in ["S"] + RUNS for w in ("top_key", "answer")] + [kt.key_name(k) for k in range(24)]
        rank = (np.argsort(-d["S"], 1, kind="stable") == d["y"][:, None]).argmax(1) + 1
        with open(os.path.join(kt.HERE, f"x28_clips_{SHEET[s]}.tsv"), "w") as f:
            f.write("\t".join(cols) + "\n")
            for j, i in enumerate(d["ids"]):
                row = [i, kt.key_name(d["y"][j]), kt.key_name(d["apple"][j]), str(rank[j])]
                for n in ["S"] + RUNS: kd, k, h = X4.three(d[n][j:j + 1]); row += [kt.key_name(int(d[n][j].argmax())), ans[int(kd[0])]]
                f.write("\t".join(row + [f"{x:.6f}" for x in d["K0"][j]]) + "\n")

def main_cost():
    import torch, kt_cnn as C, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1); flat, _, _ = X10.published(); m = load_run("K0")
    nb = sum(p.numel() for p in m.parameters()); bn = sum(b.num_features for b in m.modules() if isinstance(b, torch.nn.BatchNorm2d))
    folded = nb - (bn - 1)                                       # each batch normalisation after a layer folds into it (2 numbers a map -> 1); the first stays
    L = np.random.default_rng(0).standard_normal((1500, __import__("kt_extract").NB_ALL)).astype(np.float32); best = lambda f: min((lambda t0: (f(), time.perf_counter() - t0)[1])(time.perf_counter()) for _ in range(15))
    tp = best(lambda: X4.shipped_scores(C.crop(L), flat)); tk = best(lambda: pick_numbers(m, L, [0, 13, 7]))
    c = {"proposer_numbers": int(len(flat)), "proposer_bytes": int(2 * len(flat)), "proposer_s": tp, "picker_numbers": int(folded), "picker_bytes": int(2 * folded), "picker_s": tk, "picker_numbers_unfolded": int(nb)}
    json.dump(c, open(os.path.join(CACHE, "x28_cost.json"), "w"), indent=1); print(c)

if __name__ == "__main__":
    a = sys.argv; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    if len(a) >= 2 and a[1] == "feats": main_feats(opt("--jobs", 4))
    elif len(a) >= 2 and a[1] == "propose": main_propose(opt("--jobs", 4))
    elif len(a) >= 2 and a[1] == "check": check()
    elif len(a) >= 4 and a[1] == "train" and a[2] in ("K", "U") and a[3] in SEEDS: main_train(a[2], a[3], opt("--threads", 1))
    elif len(a) >= 2 and a[1] == "read": main_read(opt("--jobs", 4))
    elif len(a) >= 2 and a[1] == "tables": main_tables()
    elif len(a) >= 2 and a[1] == "cost": main_cost()
    else: sys.exit(__doc__)
