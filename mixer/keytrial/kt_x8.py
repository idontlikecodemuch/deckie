#!/usr/bin/env python3
"""Key trial X8: does music made by rule (kt_x8_made.py), added to the training of Deckie's key model, teach the
model the mode, and put the keys it shows ahead of Apple's on the same songs?

EVALUATION ONLY. Nothing that ships changes: no model file is published, no threshold or setting of the shipped
reader moves. No audio, data set or trained number is committed; the per-clip sheets hold ids, labels and
probabilities only.

  python kt_x8.py feats [--jobs 4]          the model's spectrogram of every clip of the three test sets
  python kt_x8.py train <arm> <seed> [--threads 4]
        arm: base (the shipped recipe), made20 or made40 (the shipped recipe with made pieces at 20 or 40 percent of the
        training mix); seed: 0 (the original seed) or 1, 2, 3. -> $CACHE/x8_<arm>_<seed>.pt and .npz (validation only)
  python kt_x8.py choose                    the made share, from the validation artists only -> x8_share.json
  python kt_x8.py score <arm> <seed>        the reader as shipped on the three test sets and the held-out made pieces
  python kt_x8.py check                     the original-seed retrain against the shipped reader (MTG, 60.9)
  python kt_x8.py report                    every table -> x8_made_music_results.md (between its marks) and the
                                            averaged trial reader's per-clip sheets x8_clips_<set>.tsv

=====================================================================================================================
FIXED ON DEC 4, 2026, BEFORE ANY TEST SCORE OF THIS TRIAL WAS LOOKED AT (committed before the first training ran)
=====================================================================================================================
THE RECIPE. The shipped reader is `kt_x4.py cnn mix`: the small model (kt_cnn.Net), trained on the human-labelled
  recordings (Freesound loops, FMAK songs, the Well-Tempered Clavier; artist groups with group % 5 == 0 held out as
  the validation artists) plus 2,000 Free Music Archive clips labelled by the untrained reader, 120 passes, the
  stopping pass chosen on the validation artists. train() below is that function with two changes only: the seed,
  and (trial arms) the made pieces added to the training list. Everything else is kt_x4's and kt_cnn's, unchanged.
SEEDS. Seed 0 is the original: the pseudo-labelled clips drawn and the training's random draws from
  numpy default_rng(0), torch.manual_seed(400), as kt_x4 does. Seeds 1, 2, 3: the same 2,000 clips (drawn with
  default_rng(0) as shipped), then the training's random draws from default_rng(seed) and torch.manual_seed(400 +
  seed). The data are the same for every seed; only the training's chance differs.
THE CHECK FIRST. The seed-0 retrain of the shipped recipe (arm base, seed 0), read as shipped, must land within one
  point of the shipped reader on MTG, every song given a key: 60.9, so between 59.9 and 61.9. If not, the trial
  stops and that is reported.
THE BASELINE. Arm base, seeds 1, 2, 3: the wobble between trainings.
THE TRIAL. The made pieces added at ONE share of the training mix, seeds 1, 2, 3.
THE SHARE, chosen on the validation artists only, before any test set is scored for a trial arm: arms made20 and
  made40 are trained with seed 1; the one whose reader, read as shipped, has the higher exact key on the validation
  artists' recordings is the trial's share (a tie goes to 20). Its seed-1 run is the trial's seed 1. `choose` writes
  the choice to x8_share.json; `score` refuses a trial arm until that file exists.
  The made pieces: share s means s percent of the whole training list, so (s / (100 - s)) x (the shipped recipe's
  training clips) pieces, taken as whole twin pairs in the order of the pool (pair seeds 1000, 1001, ...).
THE MADE PIECES are never used to choose or stop anything. A held-out set (pair seeds 100000 to 100199, never
  trained on) is scored only to tell whether the made pieces alone improved.
READING AS SHIPPED, for every trained model: its numbers folded and rounded to 16-bit floats (kt_x4.folded), each
  clip read whole in stretches of 600 frames (kt_x4.shipped_scores), the minor lean of kt_x4 (THE LEAN, 55.2
  percent minor, against the model's own training mix's minor share), and a temperature fitted on the validation
  artists' recordings only, read the same way and weighed to THE LEAN (kt_x4.temperature). A key is shown when its
  probability is at least 0.5.
THE AVERAGED READERS. The trial reader is the three trial seeds' 24 probabilities averaged (each after its own lean
  and temperature), a key shown when the average reaches 0.5. The baseline is averaged the same way, so that the
  effect of the made pieces is not confused with the effect of averaging. Single seeds are reported too.
THE MEASURES (MTG: the 1,270 clips with a plain label and an Apple reading, x_clips_mtg_key.tsv; GiantSteps+: the
  468 single-key clips, modal labels by their third, x_clips_gsplus_key_modal.tsv; GiantSteps Key: 604,
  x_clips_gs_key.tsv; the same clips and labels as letters X4 and X5):
  1. The mode check. On MTG, every song given its likeliest key: the mode right given the home note right. It must be
     higher with made pieces than without by more than the spread across seeds: mean over trial seeds minus mean
     over baseline seeds greater than the larger of the two ranges (largest seed minus smallest). If it is not, the
     made pieces did not teach the mode on recordings, whatever they did on the held-out made pieces.
  2. The common measure, MTG, the averaged trial reader: on the clips where it shows a key, the share it has right
     minus the share Apple has right on those same clips; the paired bootstrap interval (10,000 draws, seed 20261204,
     kt_x5.compare) and the exact sign test; the share of clips shown; wrong-mode errors (right home note, wrong mode)
     per 100 shown keys for both readers; the same split by the label's mode. AHEAD means the difference is above
     zero and its interval excludes zero.
  3. The floor: a key shown on fewer than 55 percent of the 1,270 clips fails.
  4. Without Apple: shown keys right on GiantSteps+ and GiantSteps Key must not fall below the shipped reader's,
     89.3 and 73.1.
  The made pieces put Deckie's shown keys ahead of Apple's only if 2 says ahead and 3 and 4 hold. 1 is reported
  whichever way it falls. MTG is the set already looked at in letters X4 and X5: a result here is a first reading,
  and confirmation needs clips Apple has not yet read.
=====================================================================================================================
ADDED ON DEC 4, 2026, AT 22:45 UTC, after the seed-0 check passed and BEFORE the share was chosen or any trial arm
scored. Base seeds 0 and 1 had been scored; of their test figures only the check's (MTG, every song given a key) had
been looked at. The addition changes no setting, reader, threshold or rule above; it adds a measure only.
=====================================================================================================================
  5. THE MAIN MEASURE, pooled (asked for when Apple's keys for GiantSteps Key and GTZAN arrived on main, be0d0d9):
     on every clip of MTG (1,270), GiantSteps Key (604) and GTZAN (837, x9_gtzan.tsv) that has an Apple key
     (x5 sheet, x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv) and where the averaged trial reader shows a key, the
     share it has right minus the share Apple has right on those clips; kt_x5.compare (the same draws and sign test);
     the same split by the label's mode; each set alone; the averaged baseline the same way. It is the main measure
     for the trial reader: AHEAD as in 2. Measures 1 to 4 and MTG alone are reported as fixed above. GTZAN's audio is
     x9_fetch.sh's ($DECKIE_KT_X9, default $DECKIE_KT_DATA/x9), read exactly as the other sets.
=====================================================================================================================
"""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

ARMS = {"base": 0, "made20": 20, "made40": 40}
SEEDS = (0, 1, 2, 3)
SHIPPED_MTG_EXACT, CHECK_TOL = 60.9, 1.0
FLOOR = 55.0
SHIPPED_SHOWN_RIGHT = {"gsplus": 89.3, "gs": 73.1}
THRESHOLD = 0.5
SHARE_FILE = os.path.join(kt.HERE, "x8_share.json")
RESULTS = os.path.join(kt.HERE, "x8_made_music_results.md")
BEGIN, END = "<!-- tables: written by kt_x8.py report; begin -->", "<!-- tables: end -->"
SETS = (("mtg", "MTG, 1,270", "x_clips_mtg_key.tsv"), ("gsplus", "GiantSteps+, 468", "x_clips_gsplus_key_modal.tsv"), ("gs", "GiantSteps Key, 604", "x_clips_gs_key.tsv"),
        ("gtzan", "GTZAN, 837", "x9_gtzan.tsv"))
APPLE_SHEETS = {"gs": "x9_giantsteps_apple.tsv", "gtzan": "x9_gtzan_apple.tsv"}   # measure 5 (added); MTG's is in its own sheet
POOLED = ("mtg", "gs", "gtzan")
X9_DATA = os.environ.get("DECKIE_KT_X9", os.path.join(kt.DATA, "x9"))

def cache(*p): return os.path.join(kt.CACHE, *p)

def test_clips(name):
    """[(id, label key 0..23, Apple's key or None)] from the committed sheets of letters X4, X5 and X9."""
    sheet = dict((a, c) for a, _, c in SETS)[name]; out = []
    apple = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, APPLE_SHEETS[name])), delimiter="\t")} if name in APPLE_SHEETS else {}
    for r in csv.DictReader(open(os.path.join(kt.HERE, sheet)), delimiter="\t"):
        k = kt.key_of(r["key"] if "key" in r else r["label"], modal=(name == "gsplus"))
        if k is None: continue
        ap = kt.key_of(r["Apple"]) if "Apple" in r else kt.key_of(apple.get(r["id"], ""))
        if name == "mtg" and ap is None: continue
        out.append((r["id"], k, ap))
    return out

def clip_paths(name):
    if name == "gtzan":
        import kt_x9; return kt_x9.gtzan_recordings(X9_DATA)
    return {c["id"]: c["path"] for c in kt.load(name)}

# ------------------------------------------------------------------------------------------ features
def feat_one(item):
    cid, path = item
    out = cache("feat", cid + ".npz")
    if os.path.exists(out): return cid, None
    try:
        import key_parity as KP, kt_extract as KE
        y, _ = KP.load44(path); np.savez_compressed(out + ".tmp.npz", L=KE.logspec(y).astype(np.float16)); os.replace(out + ".tmp.npz", out); return cid, None
    except Exception as ex: return cid, str(ex)[:80]

def main_feats(jobs):
    """Only the model's spectrogram (kt_extract.logspec), decoded as kt_extract decodes (key_parity.load44)."""
    os.makedirs(cache("feat"), exist_ok=True); todo = {}
    for name, _, _ in SETS:
        files = clip_paths(name)
        for cid, _, _ in test_clips(name): todo[cid] = files[cid]
    from multiprocessing import Pool
    with Pool(jobs) as pool: bad = [x for x in pool.imap_unordered(feat_one, sorted(todo.items()), chunksize=4) if x[1]]
    print(f"clips {len(todo)}, not read {len(bad)} {bad[:3]}")

# ------------------------------------------------------------------------------------------ training
def made_rows(share, n_base):
    import kt_x8_made as MD
    if not share: return []
    m = int(round(share / (100 - share) * n_base)); pairs = (m + 1) // 2
    rows = MD.load(n_pairs=pairs)
    if len(rows) < 2 * pairs: sys.exit(f"the made pool holds {len(rows) // 2} pairs; {pairs} are needed")
    return rows[:m]

def train(arm, seed, threads):
    """kt_x4.main_cnn('mix') with the seed rule and the made pieces (see the top). Validation only; no test set."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads)
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    rng = np.random.default_rng(0)
    opened = X4.load_open(with_L=True)
    pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]
    if seed != 0: rng = np.random.default_rng(seed)
    made = made_rows(ARMS[arm], len(tr_real) + len(pse))
    yv = np.array([int(r["target"].argmax()) for r in va])
    def batch(rows, rng, snip=C.SNIP):
        X = np.zeros((len(rows), 1, snip, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= snip: t0 = int(rng.integers(0, n - snip + 1)); X[i, 0] = L[t0:t0 + snip]
            else: X[i, 0] = np.resize(L, (snip, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    if seed == 0: model = C.Net(); torch.manual_seed(400)   # as kt_x4: the model built from torch's starting state, then seeded
    else: torch.manual_seed(400 + seed); model = C.Net()
    tr = list(tr_real) + list(pse) + list(made)
    print(f"[{arm} {seed}] training clips {len(tr)}: human-labelled {len(tr_real)}, pseudo-labelled {len(pse)}, made {len(made)}; validation {len(va)}", flush=True)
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
            print(f"[{arm} {seed}] pass {ep} real validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), cache(f"x8_{arm}_{seed}.pt"))
    flat = X4.folded(model); digest = hashlib.sha256(flat.astype("<f2").tobytes()).hexdigest()
    info = {"arm": arm, "seed": seed, "train": len(tr), "human": len(tr_real), "pseudo": len(pse), "made": len(made), "validation": len(va), "stop_pass": best[2],
            "val_exact_as_trained": best[0], "seconds": time.time() - t0, "train_minor": float(np.mean([r["target"][12:].sum() for r in tr])), "sha256": digest,
            "made_pairs": sorted({r["pair"] for r in made}), "torch": torch.__version__, "numpy": np.__version__, "threads": threads}
    json.dump(info, open(cache(f"x8_{arm}_{seed}.json"), "w"))
    print(f"[{arm} {seed}] stopped at pass {best[2]}; folded numbers SHA-256 {digest}", flush=True)

# ------------------------------------------------------------------------------------------ reading as shipped
def reader(arm, seed):
    """The trained model as shipped: (flat numbers, lean, temperature, validation exact as shipped, info)."""
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(1)
    info = json.load(open(cache(f"x8_{arm}_{seed}.json")))
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]; tm = info["train_minor"]
    lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
    model = C.Net(); model.load_state_dict(torch.load(cache(f"x8_{arm}_{seed}.pt"))); model.eval(); flat = X4.folded(model)
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
    S = np.array([X4.shipped_scores(C.crop(r["L"].astype(np.float32)), flat) for r in va])
    lp = S - S.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); lp[:, 12:] += lean
    T = X4.temperature(lp, yv, X4.lean_weights(yv, share))
    return flat, lean, T, float((lp.argmax(1) == yv).mean()), info

def main_choose():
    """The trial's share, from the validation artists only (see the top)."""
    got = {}
    for arm in ("made20", "made40"):
        _, _, T, v, info = reader(arm, 1); got[arm] = v; print(f"{arm} seed 1: validation exact as shipped {100 * v:.1f} on {info['validation']} recordings (temperature {T:.3f})")
    arm = "made20" if got["made20"] >= got["made40"] else "made40"
    json.dump({"arm": arm, "share_percent": ARMS[arm], "validation_exact_as_shipped": got, "rule": "higher exact key on the validation artists, read as shipped; a tie goes to 20"},
              open(SHARE_FILE, "w"), indent=1)
    print(f"the trial's share: {ARMS[arm]} percent ({arm})")

def main_score(arm, seed):
    import kt_cnn as C, kt_x4 as X4, kt_x8_made as MD
    if arm != "base" and not os.path.exists(SHARE_FILE): sys.exit("a trial arm is scored only after `choose` has fixed the share")
    out = cache(f"x8_scored_{arm}_{seed}.npz"); old = dict(np.load(out)) if os.path.exists(out) else {}
    flat, lean, T, v, info = reader(arm, seed); res = dict(old); res.update({"lean": lean, "T": T, "val_exact_shipped": v})
    if old and (abs(float(old["T"]) - T) > 1e-9 or abs(float(old["lean"]) - lean) > 1e-12):
        sys.exit(f"[{arm} {seed}] the reader read again differs from the one scored before; nothing written")
    for name, _, _ in SETS:                       # a set already scored is kept; a set whose spectrograms are not all there yet is left for later
        if name in old: continue
        cl = test_clips(name)
        if not all(os.path.exists(cache("feat", cid + ".npz")) for cid, _, _ in cl): print(f"[{arm} {seed}] {name}: spectrograms not all made yet; left for later"); continue
        P = np.zeros((len(cl), 24))
        for i, (cid, _, _) in enumerate(cl):
            L = np.load(cache("feat", cid + ".npz"))["L"].astype(np.float32); P[i] = X4.shipped_probs(X4.shipped_scores(C.crop(L), flat), lean, T)
        res[name] = P
    if "held" not in old:
        held = MD.load(held=True); res["held"] = np.array([X4.shipped_probs(X4.shipped_scores(C.crop(r["L"].astype(np.float32)), flat), lean, T) for r in held])
    np.savez_compressed(out + ".tmp.npz", **res); os.replace(out + ".tmp.npz", out)
    print(f"[{arm} {seed}] scored ({', '.join(n for n, _, _ in SETS if n in res)}); temperature {T:.3f}, lean {lean:+.4f}")

# ------------------------------------------------------------------------------------------ measures
def pct(k, n): return 100.0 * k / n if n else float("nan")

def every_song(P, y):
    """every song given its likeliest key: exact, major, minor, home note, mode given home (all, major, minor)."""
    k = P.argmax(1); ok = k == y; home = k % 12 == y % 12; ma = y < 12
    mh = lambda s: pct((ok & home & s).sum(), (home & s).sum())
    return {"exact": pct(ok.sum(), len(y)), "major": pct(ok[ma].sum(), ma.sum()), "minor": pct(ok[~ma].sum(), (~ma).sum()), "home": pct(home.sum(), len(y)),
            "mode_home": mh(np.ones(len(y), bool)), "mode_home_major": mh(ma), "mode_home_minor": mh(~ma)}

def shown(P, y):
    k = P.argmax(1); s = P.max(1) >= THRESHOLD; return {"shown": pct(s.sum(), len(y)), "shown_right": pct((k[s] == y[s]).sum(), s.sum()), "n_shown": int(s.sum())}

def main_check():
    z = np.load(cache("x8_scored_base_0.npz")); y = np.array([c[1] for c in test_clips("mtg")]); e = every_song(z["mtg"], y)["exact"]
    ok = abs(e - SHIPPED_MTG_EXACT) <= CHECK_TOL
    print(f"seed-0 retrain of the shipped recipe, MTG, every song given a key: {e:.1f} (shipped reader {SHIPPED_MTG_EXACT}); "
          + ("within one point: the trial goes on" if ok else "NOT WITHIN ONE POINT: THE TRIAL STOPS"))
    sys.exit(0 if ok else 1)


# ------------------------------------------------------------------------------------------ the report
def loaded(arm, seed):
    p = cache(f"x8_scored_{arm}_{seed}.npz")
    return dict(np.load(p)) if os.path.exists(p) else None

def averaged(runs):
    return {k: np.mean([r[k] for r in runs], axis=0) for k in [n for n, _, _ in SETS] + ["held"]}

def f1(x): return "" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.1f}"

def main_report():
    import kt_x5 as X5, kt_x8_made as MD
    share = json.load(open(SHARE_FILE)); arm = share["arm"]
    y = {name: np.array([c[1] for c in test_clips(name)]) for name, _, _ in SETS}; apple = np.array([c[2] for c in test_clips("mtg")])
    held = MD.load(held=True); yh = np.array([int(r["target"].argmax()) for r in held])
    base = {s: loaded("base", s) for s in SEEDS}; trial = {s: loaded(arm, s) for s in (1, 2, 3)}
    if any(v is None or any(n not in v for n, _, _ in SETS) for v in list(base.values()) + list(trial.values())): sys.exit("not every run is scored on every set")
    B, T = averaged([base[s] for s in (1, 2, 3)]), averaged([trial[s] for s in (1, 2, 3)])
    readers = [("base, seed 0 (the check)", base[0]), ("base, seed 1", base[1]), ("base, seed 2", base[2]), ("base, seed 3", base[3]),
               (f"made {share['share_percent']} %, seed 1", trial[1]), (f"made {share['share_percent']} %, seed 2", trial[2]), (f"made {share['share_percent']} %, seed 3", trial[3]),
               ("base, three seeds averaged", B), (f"made {share['share_percent']} %, three seeds averaged (THE TRIAL READER)", T)]
    out = [BEGIN, ""]
    # 0. the check
    e0 = every_song(base[0]["mtg"], y["mtg"])["exact"]
    out += ["### The check before the trial", "", f"The seed-0 retrain of the shipped recipe, read as shipped, gives every MTG song a key and has {e0:.1f} percent right; the shipped reader has "
            f"{SHIPPED_MTG_EXACT}. The rule asked for {SHIPPED_MTG_EXACT - CHECK_TOL:.1f} to {SHIPPED_MTG_EXACT + CHECK_TOL:.1f}: " + ("within it." if abs(e0 - SHIPPED_MTG_EXACT) <= CHECK_TOL else "OUTSIDE IT; THE TRIAL SHOULD HAVE STOPPED."), ""]
    out += ["### The share", "", f"Chosen on the validation artists only, before any trial arm was scored: {share['share_percent']} percent "
            f"(validation exact as shipped: made 20 % {100 * share['validation_exact_as_shipped']['made20']:.1f}, made 40 % {100 * share['validation_exact_as_shipped']['made40']:.1f}).", ""]
    # 1. every reader on MTG
    out += ["### Every reader on MTG (1,270 clips)", "",
            "| reader | key shown, percent | shown keys right | every song given a key: exact | major | minor | home note | mode given home note | its major | its minor |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
            "| the shipped reader (letter X4) | 73.1 | 69.9 | 60.9 | 59.8 | 61.4 | | | | |"]
    for nm, R in readers:
        a, e = shown(R["mtg"], y["mtg"]), every_song(R["mtg"], y["mtg"])
        out.append(f"| {nm} | {f1(a['shown'])} | {f1(a['shown_right'])} | {f1(e['exact'])} | {f1(e['major'])} | {f1(e['minor'])} | {f1(e['home'])} | {f1(e['mode_home'])} | {f1(e['mode_home_major'])} | {f1(e['mode_home_minor'])} |")
    ap = (apple == y["mtg"]); out += [f"| Apple | 100.0 | {pct(ap.sum(), len(ap)):.1f} | {pct(ap.sum(), len(ap)):.1f} | | | | | | |", ""]
    # 2. the mode check
    mb = [every_song(base[s]["mtg"], y["mtg"])["mode_home"] for s in (1, 2, 3)]; mt = [every_song(trial[s]["mtg"], y["mtg"])["mode_home"] for s in (1, 2, 3)]
    gain = np.mean(mt) - np.mean(mb); spread = max(max(mb) - min(mb), max(mt) - min(mt)); ok_mode = gain > spread
    hb = [every_song(base[s]["held"], yh)["mode_home"] for s in (1, 2, 3)]; ht = [every_song(trial[s]["held"], yh)["mode_home"] for s in (1, 2, 3)]
    out += ["### The mode check (fixed: the gain must exceed the spread across seeds)", "",
            "| mode right given the home note right, every song given a key | seed 1 | seed 2 | seed 3 | mean | range |", "|---|---:|---:|---:|---:|---:|",
            f"| MTG, base | {mb[0]:.1f} | {mb[1]:.1f} | {mb[2]:.1f} | {np.mean(mb):.1f} | {max(mb) - min(mb):.1f} |",
            f"| MTG, made {share['share_percent']} % | {mt[0]:.1f} | {mt[1]:.1f} | {mt[2]:.1f} | {np.mean(mt):.1f} | {max(mt) - min(mt):.1f} |",
            f"| held-out made pieces ({len(yh)}), base | {hb[0]:.1f} | {hb[1]:.1f} | {hb[2]:.1f} | {np.mean(hb):.1f} | {max(hb) - min(hb):.1f} |",
            f"| held-out made pieces ({len(yh)}), made {share['share_percent']} % | {ht[0]:.1f} | {ht[1]:.1f} | {ht[2]:.1f} | {np.mean(ht):.1f} | {max(ht) - min(ht):.1f} |", "",
            f"On MTG the gain is {gain:+.1f} points against a spread of {spread:.1f}: the check " + ("PASSES." if ok_mode else "FAILS.")
            + (f" On the held-out made pieces the gain is {np.mean(ht) - np.mean(hb):+.1f} points." ), ""]
    # 3. the common measure
    def common(R, name):
        P = R["mtg"]; k = P.argmax(1); s = P.max(1) >= THRESHOLD; c = X5.compare((k == y["mtg"])[s], (apple == y["mtg"])[s])
        wm = lambda kk: pct(sum(kt.relation(int(a), int(b)) == "parallel" for a, b in zip(kk[s], y["mtg"][s])), s.sum())
        return c, pct(s.sum(), len(s)), wm(k), wm(apple), s, k
    out += ["### The common measure: the keys the reader shows, against Apple's on the same MTG clips", "",
            "| reader | clips shown | percent of clips | reader right | Apple right | reader minus Apple | 95 percent interval | only reader right | only Apple right | sign test, p | wrong-mode errors per 100 shown keys: reader | Apple |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    verdict = {}
    for nm, R in readers[1:]:
        c, sh, wr, wa, s, k = common(R, nm)
        out.append(f"| {nm} | {c['n']} | {sh:.1f} | {c['deckie']:.1f} | {c['apple']:.1f} | {X5.signed(c['diff'])} | {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {c['only_d']} | {c['only_a']} | {X5.p_text(c['p'])} | {wr:.1f} | {wa:.1f} |")
        if R is T: verdict = {"c": c, "shown": sh, "s": s, "k": k}
    out += ["", "The trial reader, by the label's mode:", "", X5.HEAD.format(what="Clips where the trial reader shows a key").replace("Deckie", "Trial reader")]
    s, k = verdict["s"], verdict["k"]
    for nm, m in (("Major-labelled", y["mtg"] < 12), ("Minor-labelled", y["mtg"] >= 12)):
        out.append(X5.row(nm, X5.compare((k == y["mtg"])[s & m], (apple == y["mtg"])[s & m])))
    out += [f"", f"It shows a key on {pct((s & (y['mtg'] < 12)).sum(), (y['mtg'] < 12).sum()):.1f} percent of the major-labelled clips and {pct((s & (y['mtg'] >= 12)).sum(), (y['mtg'] >= 12).sum()):.1f} percent of the minor-labelled ones.", ""]
    # 2b. the main measure, pooled over the three sets Apple has read (measure 5, added before any trial arm was scored)
    ap_all = {n: np.array([-1 if c[2] is None else c[2] for c in test_clips(n)]) for n in POOLED}
    def pooled(R):
        d, a, lab, per = [], [], [], {}
        for n in POOLED:
            P = R[n]; k = P.argmax(1); s_ = (P.max(1) >= THRESHOLD) & (ap_all[n] >= 0)
            dd, aa = (k == y[n])[s_], (ap_all[n] == y[n])[s_]; per[n] = (dd, aa, int((ap_all[n] >= 0).sum()))
            d += list(dd); a += list(aa); lab += list(y[n][s_])
        return np.array(d), np.array(a), np.array(lab), per
    n_apple = sum(int((ap_all[n] >= 0).sum()) for n in POOLED)
    out += [f"### The main measure: MTG, GiantSteps Key and GTZAN together ({n_apple:,} clips with an Apple key; added Dec 4, 2026, before any trial arm was scored)", "",
            "The shipped reader on the same clips (letter X9, `x9_more_songs.md`): 2,016 shown, 72.8 percent right against Apple's 74.3, difference -1.5 points (interval -3.3 to +0.3).", "",
            X5.HEAD.format(what="Reader, on the clips where it shows a key")]
    pool_keep = {}
    for nm, R in readers[1:]:
        d, a, lab, per = pooled(R); c = X5.compare(d, a); pool_keep[nm] = (c, d, a, lab, per)
        out.append(X5.row(f"{nm}: {pct(len(d), n_apple):.1f} percent shown", c))
    out += ["", "Each set alone, and by the label's mode (the averaged readers):", "", X5.HEAD.format(what="Reader and clips")]
    for nm in (readers[-2][0], readers[-1][0]):
        c, d, a, lab, per = pool_keep[nm]
        for n in POOLED:
            out.append(X5.row(f"{nm}, {dict((x, t) for x, t, _ in SETS)[n].split(',')[0]} ({per[n][2]:,} with an Apple key)", X5.compare(*per[n][:2])))
        out.append(X5.row(f"{nm}, major-labelled", X5.compare(d[lab < 12], a[lab < 12])))
        out.append(X5.row(f"{nm}, minor-labelled", X5.compare(d[lab >= 12], a[lab >= 12])))
    out.append("")
    # 4. without Apple
    out += ["### Without Apple: GiantSteps+ and GiantSteps Key", "", "| reader | set | key shown, percent | shown keys right | the shipped reader's shown keys right | every song given a key: exact | mode given home note |", "|---|---|---:|---:|---:|---:|---:|"]
    keep = {}
    for nm, R in readers[1:]:
        for name, title, _ in [s for s in SETS if s[0] in ("gsplus", "gs")]:
            a, e = shown(R[name], y[name]), every_song(R[name], y[name]); keep[(nm, name)] = a["shown_right"]
            out.append(f"| {nm} | {title} | {f1(a['shown'])} | {f1(a['shown_right'])} | {SHIPPED_SHOWN_RIGHT[name]} | {f1(e['exact'])} | {f1(e['mode_home'])} |")
    out.append("")
    # 5. held-out made pieces
    out += ["### The held-out made pieces (never trained on)", "", "| reader | exact | major twins | minor twins | home note | mode given home note |", "|---|---:|---:|---:|---:|---:|"]
    for nm, R in readers[1:]:
        e = every_song(R["held"], yh); out.append(f"| {nm} | {f1(e['exact'])} | {f1(e['major'])} | {f1(e['minor'])} | {f1(e['home'])} | {f1(e['mode_home'])} |")
    out.append("")
    # 6. the verdict, by the rules fixed at the top
    c = verdict["c"]; ahead = c["diff"] > 0 and c["lo"] > 0; floor = verdict["shown"] >= FLOOR; pc = pool_keep[readers[-1][0]][0]
    tname = readers[-1][0]; noapple = all(keep[(tname, n)] >= SHIPPED_SHOWN_RIGHT[n] for n in ("gsplus", "gs"))
    out += ["### The verdict, by the rules fixed before scoring", "",
            f"- The mode check: {'passes' if ok_mode else 'fails'} (MTG gain {gain:+.1f} points, spread {spread:.1f}).",
            f"- Ahead of Apple (the trial reader): {'yes' if ahead else 'no'} (difference {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])}).",
            f"- The floor (at least {FLOOR:.0f} percent shown): {'holds' if floor else 'fails'} ({verdict['shown']:.1f}).",
            f"- Without Apple (shown keys right not below 89.3 and 73.1): {'holds' if noapple else 'fails'} (GiantSteps+ {keep[(tname, 'gsplus')]:.1f}, GiantSteps Key {keep[(tname, 'gs')]:.1f}).",
            f"- Made pieces put Deckie's shown keys ahead of Apple's on MTG (measures 2 to 4, as first fixed): {'YES' if ahead and floor and noapple else 'NO'}.",
            f"- The main measure, pooled (measure 5): ahead {'yes' if pc['diff'] > 0 and pc['lo'] > 0 else 'no'} (difference {X5.signed(pc['diff'])} points, interval {X5.signed(pc['lo'])} to {X5.signed(pc['hi'])}, {pc['n']:,} shown).",
            f"- Made pieces put Deckie's shown keys ahead of Apple's by the main measure, with the floor and without-Apple rules: {'YES' if pc['diff'] > 0 and pc['lo'] > 0 and floor and noapple else 'NO'}.", ""]
    # 7. the trained files
    out += ["### The trained models (none published, none committed)", "", "| arm | seed | training clips (human, pseudo, made) | stopping pass | validation exact as trained | as shipped | temperature | SHA-256 of the folded 16-bit numbers |", "|---|---:|---|---:|---:|---:|---:|---|"]
    for a_, ss in (("base", SEEDS), ("made20", (1, 2, 3) if arm == "made20" else (1,)), ("made40", (1, 2, 3) if arm == "made40" else (1,))):
        for sd in ss:
            p = cache(f"x8_{a_}_{sd}.json")
            if not os.path.exists(p): continue
            i = json.load(open(p)); z = loaded(a_, sd)
            out.append(f"| {a_} | {sd} | {i['train']} ({i['human']}, {i['pseudo']}, {i['made']}) | {i['stop_pass']} | {100 * i['val_exact_as_trained']:.1f} | {f"{100 * float(z['val_exact_shipped']):.1f}" if z is not None else f"{100 * share['validation_exact_as_shipped'][a_]:.1f} (not chosen; no test set read)"} | {f"{float(z['T']):.3f}" if z is not None else ""} | `{i['sha256']}` |")
    out += ["", END]
    text = open(RESULTS).read()
    a, b = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a] + "\n".join(out) + text[b:]); print("\n".join(out))
    # the trial reader's per-clip sheets
    names = [kt.key_name(k) for k in range(24)]
    for name, _, _ in SETS:
        with open(os.path.join(kt.HERE, f"x8_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["id", "label"] + names)
            for (cid, lab, _), p in zip(test_clips(name), T[name]): w.writerow([cid, kt.key_name(lab)] + [f"{x:.6f}" for x in p])

if __name__ == "__main__":
    a = sys.argv; th = int(a[a.index("--threads") + 1]) if "--threads" in a else 4
    if a[1] == "feats": main_feats(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif a[1] == "train": train(a[2], int(a[3]), th)
    elif a[1] == "choose": main_choose()
    elif a[1] == "score": main_score(a[2], int(a[3]))
    elif a[1] == "check": main_check()
    elif a[1] == "report": main_report()
    else: sys.exit(__doc__)
