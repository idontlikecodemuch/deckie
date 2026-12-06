#!/usr/bin/env python3
"""Key trial X32: the control key trial X31 lacked. X31's small model (ChromaNet, 61,550 numbers) trained by the
shipped recipe from random numbers, with no no-label stage before it.

  python kt_x32.py train <R|C|UL> <0|1|2> [--threads 1]   the shipped recipe on the shipped model (R), on ChromaNet
                                            from random numbers (C), or on X31's no-label model (UL, only if R0 does
                                            not match; needs kt_x31.py pool, pretrain and check run here first);
                                            resumes -> $CACHE/x32_<R|C|UL>_<n>.pt
  python kt_x32.py read [--jobs 4]          every run trained here, and the published file, on the three test sets
                                            -> x32_clips_<set>.tsv
  python kt_x32.py match                    R0 trained here against X31's R0: its hash and its per-clip answers
                                            -> $CACHE/x32_match.json
  python kt_x32.py tables                   every table, from the sheets -> x32_control_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels, Apple's keys and readers' probabilities.

FIXED ON DEC 6, 2026, BEFORE ANY TRAINING OF THIS TRIAL RAN; committed then, and nothing below is changed after a
test score is seen. Nothing is fitted, tuned or chosen on the test clips (MTG, GiantSteps Key, GTZAN): they are read
for scoring only. Run before this was written: the data fetches and the feature extraction (no model).

WHY. In X31 the no-label model trained afterwards by the shipped recipe (UL0 to UL2) beat the shipped recipe on the
  shipped model (R0 to R2) on the main difference with Apple and on the exact key, but the no-label stage itself
  learned almost nothing (it failed X31's check in all three runs). So the gain may come from the model alone. No run
  trained this model by the shipped recipe from random numbers. X32 does.

THE RUNS, fixed now:
  C   ChromaNet (kt_x31.ChromaNet, unchanged: 61,550 numbers, dropout 0.1) from random numbers, trained by the shipped
      recipe exactly as kt_x31.py's `train UL` applies it, the one difference being that no no-label numbers are
      loaded: the about 941 human-labelled training recordings (split group % 5 != 0) and the 2,000 Free Music Archive
      clips labelled by the untrained reader, drawn as kt_x4 draws them (always seed 0); 120 passes; Adam, one-cycle
      learning rate to 1e-3, weight decay 1e-4; batches of 32 snippets of 30 s; a random shift of -4..+7 semitones,
      the window at crop C_DEP - shift, the label turned with it; the pass kept by the validation recordings, from pass
      40. The same three seeds as UL and R (kt_x31.SEEDS): C0 torch seed 400 (numpy: the generator left by kt_x4's
      draw, as UL0), C1 seed 1 (numpy 1), C2 seed 2 (numpy 2). torch.manual_seed is called just before the model is
      made, as in UL.
      The output order: UL's came from the calibration of the no-label model; a model from random numbers has none,
      so C uses the window's own pitch: place q of either map is the key whose home note is q semitones above the
      window's lowest band at C_DEP (55 Hz, A), i.e. kt_x31.order24 with turns (3, 0). The model is turned exactly with
      its input (X31's selftest), so any fixed order is the same model up to a relabelling it learns.
  R   the unchanged shipped recipe on the shipped model (kt_x31.py `train R`, its code unchanged here): R0 seed 400,
      R1 seed 1, R2 seed 2.
  UL  X31's candidate recipe (kt_x31.py `train UL`, unchanged).
  S   the published file deckie-key-2b4fe8fa.f16, for reference.
  C, R, UL and S are read as kt_x31.py reads them: the lean toward minor (x4_lean.json against the training mix), the
  temperature fitted on the validation recordings, a key shown at 0.5; numbers rounded to 16 bits; a long recording
  read in stretches of 600 frames; C and UL read the window at C_DEP.

ONE PLACE. R0 is trained here first, on this machine (torch 2.15.0, numpy 2.5.5, one thread, as X31). It MATCHES
  X31's R0 if both hold: the SHA-256 of its numbers as 16-bit floats in kt_x4.folded's order is X31's
  (675bcb3578d1c0d845bd5b3afbc93bcd64c66f8aa5f0251d309a60546fab28b0), and its top key and top probability (six
  decimals) are those of x31_clips_*.tsv on every one of the 2,711 test clips. If it matches, R1, R2 and UL0 to UL2
  are taken from X31's sheets. If not, R1, R2 and UL0 to UL2 are trained here too (kt_x31.py pool, pretrain 0|1|2 and
  check 0|1|2 here, then `kt_x32.py train R|UL`), so every run compared was made in one place, and the page says so.
  The C runs may train alongside R0 (one thread each); nothing about them depends on the match.

THE CANDIDATE: C0. Nothing is chosen among C0, C1, C2.

THE MEASURES, X31's own, home note first. Test sets: MTG (1,270 clips), GiantSteps Key (604), GTZAN (837); Apple's
  keys as X31 reads them (2,709 clips have one).
  * FIRST. Every clip given a key (the likeliest), over the clips with an Apple key: the home note right, pooled and on
    each set, and pooled on the clips the published file is not sure of; the scale right; the wrong answers by kind
    (kt_x19.kind), per 100 clips; the exact key right, pooled. Apple, S, every run, the spreads.
  * MAIN (kt_x9.py compare's measure). Pooled over the three sets, on the clips with an Apple key where the reader
    shows a key at 0.5: its share right minus Apple's on the same clips; kt_x5.compare (paired bootstrap, 95 percent
    interval, 10,000 draws, seed 20261204; exact sign test); split by the label's mode. For C0 per set and split;
    every run pooled.
  * BESIDE IT, AT EQUAL NUMBERS OF SHOWN CLIPS (X31's UL runs showed fewer keys): each reader's 1,900 surest clips,
    pooled over the three sets among the clips with an Apple key (its top probability, highest first; ties in sheet
    order, MTG then GiantSteps Key then GTZAN); its share right minus Apple's on the same clips, kt_x5.compare. Every
    run. Read beside the main row; the rule below does not use it.
  * On each set: the key right on every clip, the mode right when the home note is right, the share shown a key.
  * The weighted score the papers report (mir_eval.key.weighted_score) on GiantSteps Key, every clip given a key.

THE RULE, fixed here. Two measures: (a) the exact key right over every clip with an Apple key, pooled (every clip
  given its likeliest key); (b) the main difference with Apple, pooled.
  * THE GAIN IS THE MODEL'S if on both (a) and (b) all three C runs are above all three R runs (the lowest C above the
    highest R).
  * IT IS THE NO-LABEL START'S if the C runs fall back into the R range on both (a) and (b): no C run above the
    highest R run.
  * Otherwise MIXED.
  Also reported, choosing nothing: C against UL by the same comparisons; whether C0 is ahead of Apple (pooled
  difference above zero and its interval excluding zero; X31's rule)."""
import os, sys, json, csv, hashlib, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt
import kt_x31 as X31

DATA, CACHE = kt.DATA, kt.CACHE
C_DEP, SEEDS, ChromaNet, crop, order24, model_maps = X31.C_DEP, X31.SEEDS, X31.ChromaNet, X31.crop, X31.order24, X31.model_maps
C_TURNS = (3, 0)                                        # the window's own pitch: place q is q semitones above A
R0_SHA = "675bcb3578d1c0d845bd5b3afbc93bcd64c66f8aa5f0251d309a60546fab28b0"
EQUAL_N = 1900
CAND = "C0"
GROUPS = ("R", "UL", "C")
RUNS = [(f"{g}{n}", g, n) for g in GROUPS for n in (0, 1, 2)]
FULL = ("S", CAND)                                      # the readers whose 24 probabilities go into the sheets
SETS = X31.SETS
RESULTS = os.path.join(kt.HERE, "x32_control_results.md")
BEGIN, END = "<!-- tables: written by kt_x32.py tables; begin -->", "<!-- tables: end -->"
cpath = lambda *p: os.path.join(CACHE, *p)

# ------------------------------------------------------------------------------------------------ training
def main_train(recipe, n, threads):
    """kt_x31.main_train, copied with its R and UL branches unchanged, and C: the UL branch without the no-label
    numbers and with the fixed order C_TURNS."""
    import time, torch, torch.nn.functional as Fn
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[n]; tag = f"x32_{recipe}_{n}"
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
        if recipe == "UL":
            model.load_state_dict(torch.load(cpath(f"x31_pre_{n}.pt"))); turns = json.load(open(cpath(f"x31_check_{n}.json")))["turns"]
        else:
            turns = C_TURNS                                                  # C: random numbers, the window's own order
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
        X31.atomic_save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "best": best, "epoch": ep, "seconds": time.time() - t0,
                         "rng": rng.bit_generator.state, "torch_rng": torch.get_rng_state()}, ck)
    model.load_state_dict(best[1]); model.eval()
    X31.atomic_save(model.state_dict(), cpath(tag + ".pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "numpy": np.__version__,
               "start": {"R": "random numbers (kt_cnn.Net)", "C": "random numbers (ChromaNet)", "UL": f"x31_pre_{n}.pt"}[recipe],
               "pseudo_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in pse)).encode()).hexdigest(),
               "human_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr_real)).encode()).hexdigest()}, open(cpath(tag + ".json"), "w"))

# ------------------------------------------------------------------------------------------------ reading
def _read_model(job):
    """kt_x31._read_model's way, for the runs trained here."""
    tag, recipe, n = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
    if tag == "S":
        flat, lean, T = X10.published(); info = {"lean": lean, "temperature": T}
        score = lambda L: X10.logp(X4.shipped_scores(C.crop(L), flat))
    elif recipe == "R":
        info = json.load(open(cpath(f"x32_R_{n}.json"))); m = C.Net(); m.load_state_dict(torch.load(cpath(f"x32_R_{n}.pt"))); m.eval(); flat = X4.folded(m)
        score = lambda L: X10.logp(X4.shipped_scores(C.crop(L), flat)); info["sha256"], info["numbers"] = hashlib.sha256(flat.astype("<f2").tobytes()).hexdigest(), int(len(flat))
    else:
        m = ChromaNet(); m.load_state_dict(torch.load(cpath(f"x32_{recipe}_{n}.pt"))); m = X31.f16(m)
        o = order24(C_TURNS if recipe == "C" else json.load(open(cpath(f"x31_check_{n}.json")))["turns"])
        info = json.load(open(cpath(f"x32_{recipe}_{n}.json"))); info["sha256"], info["numbers"] = X31.file_sha(m)
        score = lambda L: X10.logp(model_maps(m, L).reshape(24)[o])
    if tag != "S":
        tm = info["train_minor"]; lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        lp = np.array([score(r["L"].astype(np.float32)) for r in va]); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share))
        info.update(lean=lean, temperature=T, validation_exact_as_read=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS:
        ids = X31.outside(name)[0]
        out[name] = np.array([X4.shipped_probs(score(np.load(cpath("feat", i + ".npz"))["L"].astype(np.float32)), lean, T) for i in ids])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    jobs = [("S", "S", None)] + [(t, r, k) for t, r, k in RUNS if os.path.exists(cpath(f"x32_{r}_{k}.pt"))]; got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(cpath("x32_models.json"), "w"), indent=1)
    full = [t for t in FULL if t in got]; others = [t for t, _, _ in RUNS if t in got and t not in full]
    for name, _ in SETS:
        ids, labels, y, apple = X31.outside(name)
        head = ["id", "label", "apple"] + [f"{t} {kt.key_name(k)}" for t in full for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x32_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for t in full for x in got[t][0][name][i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x32_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ the match with X31's R0
def rows_of(prefix, name):
    return list(csv.DictReader(open(os.path.join(kt.HERE, f"{prefix}_clips_{name}.tsv")), delimiter="\t"))

def main_match():
    models = json.load(open(cpath("x32_models.json"))); sha = models["R0"]["sha256"]
    clips = same = 0; first = []
    for name, _ in SETS:
        for a, b in zip(rows_of("x32", name), rows_of("x31", name)):
            if a["id"] != b["id"]: sys.exit(f"{name}: the sheets' clips differ")
            clips += 1; ok = a["R0 top key"] == b["R0 top key"] and a["R0 probability"] == b["R0 probability"]; same += ok
            if not ok and len(first) < 5: first.append((name, a["id"], a["R0 top key"], a["R0 probability"], b["R0 top key"], b["R0 probability"]))
    out = {"sha256_here": sha, "sha256_x31": R0_SHA, "sha_matches": sha == R0_SHA, "clips": clips, "clips_same": same, "matches": sha == R0_SHA and same == clips, "first_differences": first,
           "validation_here": models["R0"].get("validation_exact"), "stopped_at_pass_here": models["R0"].get("stopped_at_pass")}
    json.dump(out, open(cpath("x32_match.json"), "w"), indent=1); print(json.dumps(out, indent=1))

# ------------------------------------------------------------------------------------------------ the tables
def sheet(name, from31):
    """the readers' answers on one set: this trial's sheet, and X31's for R1, R2, UL0..UL2 when R0 matched."""
    ids, labels, y, apple = X31.outside(name)
    D = {"y": y, "apple": apple, "has": apple >= 0, "top": {}, "conf": {}}
    for prefix, tags in (("x32", None), ("x31", from31)):
        rows = rows_of(prefix, name)
        if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"{prefix}_clips_{name}.tsv: the clips or labels are not the fixed ones")
        for t in (("S",) + tuple(t for t, _, _ in RUNS)):
            if (tags is not None and t not in tags) or (tags is None and t in D["top"]): continue
            if f"{t} C major" in rows[0]:
                P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
                if t == "S": D["unsure"] = (P.max(1) < 0.5) & ((P[:, :12] + P[:, 12:]).max(1) < 0.5)
            elif f"{t} top key" in rows[0]:
                D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    return D

def main_tables():
    import kt_x5 as X5, kt_x19 as X19
    match = json.load(open(cpath("x32_match.json"))) if os.path.exists(cpath("x32_match.json")) else {"matches": False}
    from31 = ("R1", "R2", "UL0", "UL1", "UL2") if match["matches"] else ()
    Ds = {name: sheet(name, from31) for name, _ in SETS}
    tags = ["S"] + [t for t, _, _ in RUNS if all(t in D["top"] for D in Ds.values())]
    G = {g: [t for t in tags if t.rstrip("012") == g] for g in GROUPS}
    order_ = ["Apple"] + tags; f1, pct = X31.f1, X31.pct
    def gather(top_of, only=None, unsure=False):
        k, y = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sel = D["has"] & (D["unsure"] if unsure else True); k += list(top_of(D)[sel]); y += list(D["y"][sel])
        return np.array(k), np.array(y)
    readers = [("Apple", lambda D: D["apple"])] + [(t, (lambda D, t=t: D["top"][t])) for t in tags]
    def rng_of(vals, g): v = [vals[t] for t in G[g]]; return f"{min(v):.1f} to {max(v):.1f}" if v else ""
    def spread_cols(vals):
        s = ""
        for g in GROUPS:
            v = [vals[t] for t in G[g]]; s += f" {f1(max(v) - min(v))} |" if len(v) > 1 else " |"
        mr, mc = [vals[t] for t in G["R"]], [vals[t] for t in G["C"]]
        return s + (f" {np.mean(mc) - np.mean(mr):+.1f} |" if mr and mc else " |")
    hdr = "| Measure | " + " | ".join(order_) + " | R spread | UL spread | C spread | C mean minus R mean |\n|---|" + "---:|" * (len(order_) + 4)
    out = []
    # 1. first
    out += ["### 1. First: the home note, every clip given a key", "",
            "Over the clips with an Apple key; every reader's likeliest key. S not sure: the published file shows neither a key nor a home note at 0.5. Wrong answers by kind (kt_x19.kind), per 100 clips.", "", hdr]
    rowsdef = [("Home note right, pooled", None, False, "home"), ("Home note right, MTG", "mtg", False, "home"), ("Home note right, GiantSteps Key", "gs", False, "home"),
               ("Home note right, GTZAN", "gtzan", False, "home"), ("Home note right, pooled, S not sure", None, True, "home"),
               ("Scale right, pooled", None, False, "scale"), ("Scale right, pooled, S not sure", None, True, "scale"), ("Key right, pooled (measure a)", None, False, "exact")]
    rowsdef += [(f"Wrong: {X19.KINDS[j]}, per 100, pooled", None, False, j) for j in (1, 2, 3, 4)]
    V = {}
    for label, only, uns, what in rowsdef:
        vals = {}
        for nm, f in readers:
            k, y = gather(f, only, uns); nc = len(y)
            vals[nm] = (pct((k % 12 == y % 12).sum(), nc) if what == "home" else pct((X19.scale(k) == X19.scale(y)).sum(), nc) if what == "scale"
                        else pct((k == y).sum(), nc) if what == "exact" else pct((X19.kind(k, y) == what).sum(), nc))
        V[label] = vals
        out.append(f"| {label} ({nc:,} clips) | " + " | ".join(f1(vals[t]) for t in order_) + " |" + spread_cols(vals))
    out.append("")
    # 2. main
    def pooled(t, sel=None, only=None):
        d, a = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sh = D["has"] & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True)
            d += list((D["top"][t] == D["y"])[sh]); a += list((D["apple"] == D["y"])[sh])
        return X5.compare(d, a)
    names = {"S": "Published file (S)", CAND: f"Candidate ({CAND})", "UL0": "X31's candidate (UL0)"}
    out += ["### 2. Main measure (b): against Apple, on the clips where the reader shows a key at 0.5", "", X5.HEAD.format(what="Reader, set")]
    for t in (CAND, "UL0", "S"):
        if t not in tags: continue
        sets_ = SETS if t == CAND else ()
        for name, title in sets_: out.append(X5.row(f"{names[t]}, {title.split(',')[0]}", pooled(t, only=name)))
        out.append(X5.row(f"**{names[t]}, pooled**", pooled(t)))
        out.append(X5.row(f"{names[t]}, pooled, major-labelled", pooled(t, lambda y: y < 12)))
        out.append(X5.row(f"{names[t]}, pooled, minor-labelled", pooled(t, lambda y: y >= 12)))
    out += ["", "Every run, pooled (R: the shipped recipe on the shipped model; UL: X31's no-label model, then the shipped recipe; C: this model from random numbers, then the shipped recipe; 0, 1, 2 the seeds):", "", X5.HEAD.format(what="Run")]
    P = {t: pooled(t) for t in tags}
    for t in tags: out.append(X5.row(t, P[t]))
    # 2b. equal numbers of shown clips
    def surest(t):
        d, a, c = [], [], []
        for name, _ in SETS:
            D = Ds[name]; h = D["has"]; d += list((D["top"][t] == D["y"])[h]); a += list((D["apple"] == D["y"])[h]); c += list(D["conf"][t][h])
        s = np.argsort(-np.array(c), kind="stable")[:EQUAL_N]; return X5.compare(np.array(d)[s], np.array(a)[s])
    out += ["", f"At equal numbers of shown clips: each reader's {EQUAL_N:,} surest clips among the {int(sum(D['has'].sum() for D in Ds.values())):,} with an Apple key, pooled (read beside the main measure; the rule does not use it):", "", X5.HEAD.format(what="Run")]
    E = {t: surest(t) for t in tags}
    for t in tags: out.append(X5.row(t, E[t]))
    out.append("")
    # 3. each set
    PER = (("shown", "A key shown at 0.5, percent of clips"), ("right", "Shown keys right"), ("exact", "Every clip given a key: key right"), ("home", "Every clip: home note right"),
           ("mode_maj", "Mode right when the home note is right: major-labelled"), ("mode_min", "The same, minor-labelled"), ("mode_mean", "The same, mean of the two"))
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; ms = {t: X31.measures(y, D["top"][t], D["conf"][t]) for t in tags}; ha = D["has"]; ap = X31.measures(y[ha], D["apple"][ha])
        out += [f"### 3. {title}", "", f"Apple gives every clip a key; its column is over the {int(ha.sum()):,} clips it read; the others over every clip of the set.", "", hdr]
        for key, nm in PER:
            vals = {t: ms[t][key] for t in tags}; vals["Apple"] = ap[key] if key not in ("shown", "right") else (100.0 if key == "shown" else ap["exact"])
            out.append(f"| {nm} | " + " | ".join(f1(vals[t]) for t in order_) + " |" + spread_cols(vals))
        out.append("")
    # 4. the published figure
    D = Ds["gs"]; y = D["y"]; ha = D["has"]
    out += ["### 4. Beside the published figures: the weighted score on GiantSteps Key", "",
            f"mir_eval.key.weighted_score over the set's {len(y)} clips, every clip given a key (Apple: its {int(ha.sum())} clips); part credit for near misses, not the measure used elsewhere on this page.", "",
            "| Reader | Weighted score |", "|---|---:|", f"| Apple | {X31.mirex(D['apple'][ha], y[ha]):.1f} |"]
    for t in tags: out.append(f"| {t} | {X31.mirex(D['top'][t], y):.1f} |")
    out.append("")
    # 5. files
    if os.path.exists(cpath("x32_models.json")):
        models = json.load(open(cpath("x32_models.json")))
        out += ["### 5. The trained files (none committed)", "", "SHA-256 of each model's numbers as 16-bit floats (R: kt_x4.folded's order, the shipped file's; C, UL: the state dict's order). Runs not listed are X31's (its page, section 6).", "",
                "| Run | Command that remakes it | Stopped at pass | Validation exact (training) | Validation exact as read | Lean | Temperature | Numbers | Hours of training | SHA-256 |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        for t, r, k in RUNS:
            if t not in models: continue
            v = models[t]
            out.append(f"| {t} | `kt_x32.py train {r} {k}` (seed {SEEDS[k][0]}) | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} | {100 * v['validation_exact_as_read']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['numbers']:,} | {v['seconds'] / 3600:.1f} | `{v['sha256']}` |")
        out.append("")
    # the verdict
    if len(G["R"]) == 3 and len(G["C"]) == 3:
        rs = lambda v: f"{X5.signed(min(v))} to {X5.signed(max(v))}"
        A = {t: V["Key right, pooled (measure a)"][t] for t in tags}; B = {t: P[t]["diff"] for t in tags}
        def place(vals, g="C"):
            c, r = [vals[t] for t in G[g]], [vals[t] for t in G["R"]]
            return "above every R run" if min(c) > max(r) else "in the R range or below" if max(c) <= max(r) else "partly above"
        pa, pb = place(A), place(B)
        verdict = ("the model's" if pa == pb == "above every R run" else "the no-label start's" if pa == pb == "in the R range or below" else "mixed")
        c = P[CAND]; ahead = c["diff"] > 0 and c["lo"] > 0
        out += ["### The verdict, by the rule fixed before training", "", "| Measure | C | R | UL | Apple | C against R | UL against R (X31's finding) |", "|---|---|---|---|---|---|---|",
                f"| (a) Key right, every clip with an Apple key, pooled (percent) | {rng_of(A, 'C')} | {rng_of(A, 'R')} | {rng_of(A, 'UL')} | {A['Apple']:.1f} | {pa} | {place(A, 'UL') if G['UL'] else ''} |",
                f"| (b) Main difference with Apple, pooled (points) | {rs([B[t] for t in G['C']])} | {rs([B[t] for t in G['R']])} | {rs([B[t] for t in G['UL']]) if G['UL'] else ''} | | {pb} | {place(B, 'UL') if G['UL'] else ''} |",
                f"| Read beside: home note right, pooled (percent) | {rng_of(V['Home note right, pooled'], 'C')} | {rng_of(V['Home note right, pooled'], 'R')} | {rng_of(V['Home note right, pooled'], 'UL')} | {V['Home note right, pooled']['Apple']:.1f} | | |",
                f"| Read beside: {EQUAL_N:,} surest clips, difference with Apple (points) | {rs([E[t]['diff'] for t in G['C']])} | {rs([E[t]['diff'] for t in G['R']])} | {rs([E[t]['diff'] for t in G['UL']]) if G['UL'] else ''} | | | |",
                "", f"C0 ahead of Apple (X31's rule): {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])}: {'yes' if ahead else 'no'}.", "",
                f"**The gain is {verdict}.**" if verdict != "mixed" else "**Mixed: neither the model alone nor the no-label start by the rule.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X32: the control for X31\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4; th = int(a[a.index("--threads") + 1]) if "--threads" in a else 1
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "train" and a[2] in GROUPS: main_train(a[2], int(a[3]), th)
    elif a[1] == "read": main_read(n)
    elif a[1] == "match": main_match()
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
