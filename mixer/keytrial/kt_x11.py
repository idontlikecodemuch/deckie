#!/usr/bin/env python3
"""Research X11: an attempt to improve the key model itself. The shipped reader teaches a new model of the same
shape on all the openly licensed audio held, club music included.

  python kt_x11.py teach [--jobs 4]          the shipped model read at 12 pitch shifts on every open clip
                                             -> cache x11_teacher.npz
  python kt_x11.py train student <seed>      the new recipe  -> cache x11_student_<seed>.pt, .npz
  python kt_x11.py train base <seed>         letter X4's recipe with another seed (to see how much a training
                                             varies) -> cache x11_base_<seed>.pt, .npz
  python kt_x11.py read <student|base> <seed> [--jobs 4]   read as the shipped reader reads -> cache x11_read_*.npz
  python kt_x11.py tables                    -> x11_core_model_results.md (between its marks), x11_probs_<set>.tsv

No audio, data set or trained number is written into the repository. Trained files stay in the cache and are named
in the results by SHA-256 only.

EVERYTHING BELOW WAS FIXED ON DEC 4, 2026, AND COMMITTED BEFORE ANY TRAINING OF THIS TRIAL WAS STARTED AND BEFORE ANY
TEST SCORE OF IT WAS LOOKED AT.

WHY THIS APPROACH. Letters X3 and X4 found that the model does not move when the amount or kind of teaching audio
  changes, so long as the labels on it come from the untrained reader: such labels exist only where that reader was
  sure, and teach little it does not know. What the model lacks is club music with good labels, and none exists
  under a licence that allows training a shipped model. What does exist is unlabelled club music (3,650 netlabel
  excerpts) and 8,000 other open clips, and a reader better than the untrained one: the shipped model itself. So
  the shipped model is made the teacher, and made a better teacher than it is as shipped by reading every clip at
  12 pitch shifts and averaging (which the shipped reader does not do, for speed). The new model, the student, has
  the same shape and learns from the human labels plus the teacher's full 24 probabilities on every open clip the
  teacher would show a key for. It can gain in three ways: it hears four times as much audio, a third of it club
  music; it learns the teacher's doubt between the two modes, not a forced answer; and it learns in one reading
  what the teacher needs twelve for. It can also gain nothing: a student rarely knows more than its teacher.
  Because the shape is unchanged, the student's file would drop into the plain-Swift reader as it is: same size
  (471,196 bytes), same speed.

THE TEACHER. `x4_cnn_mix.pt`, the training whose numbers, folded and rounded to 16 bits, are the shipped file (the
  SHA-256 is checked). Each open clip is read whole at the trial's 12 shifts, -4 to +7 semitones (as kt_cnn.predict
  does with kt_cnn.TTA: the mean of the log-probabilities, each turned back to the clip's own pitch); then the shipped
  lean and the shipped temperature are applied (LearnedKey.Model.pinnedMinorLean, pinnedTemperature).

THE OPEN CLIPS. Every clip with a cached spectrogram from the two bodies of open audio of letter X4: the Free Music
  Archive clips (30 seconds; CC BY, CC0 or public domain) and the netlabel club excerpts from the Internet Archive
  (excerpts of 30 to 60 seconds; CC BY, CC0 or public domain). Left out: the 371 Free Music Archive songs that carry a human key
  label (they are in the human-labelled set already, some among the validation artists), and every other clip by
  an artist of a human-labelled validation song. No clip of the three test sets is in either body.

THE STUDENT'S RECIPE. Training recordings: the human-labelled recordings of the training artists (four fifths of
  the artists, as in X4), each with its label; and every open clip above whose likeliest key the teacher gives a
  probability of at least 0.5, each with the teacher's 24 probabilities as its target. Everything else is X4's:
  the model (kt_cnn.Net), Adam, the learning rate and its one-cycle schedule, weight decay, batches of 32, snippets
  of 30 seconds, a random pitch shift per snippet with the target turned to match, cross-entropy against the
  target. Passes over the data: as many as make the number of steps twice that of the shipped training (which took
  120 passes over its recordings), rounded up; twice, because there is four times the audio. Validated every second
  pass on the human-labelled validation artists; the pass kept is the best there among the last two thirds, as in
  X4. Seed n sets the starting numbers, the batches and dropout.

THE CANDIDATE, NAMED NOW: the student trained with seed 1. Students 2 and 3 and the two extra trainings of X4's
  recipe ("base", seeds 1 and 2) exist only to show how much one training differs from another. Nothing about the
  candidate is chosen on a test clip: its pass by the validation artists, its temperature by the validation
  recordings (kt_x4.temperature, weighed to THE LEAN), its lean as shipped (THE LEAN of x4_lean.json against its own
  training mix, where an open clip counts by the probability its target gives the minor keys). Threshold 0.5.

HOW EVERY TRAINING IS READ FOR SCORING: as the shipped reader reads (kt_x4.shipped_scores on the folded numbers
  rounded to 16 bits, no pitch shifts, stretches of 600 frames), leaned, then its temperature. Three answers as
  shipped: a key at 0.5 or more; else the home note when its two keys reach 0.5 together; else not sure.

THE MEASURES.
  Against the shipped reader, on MTG (1,270), GiantSteps+ (468) and GiantSteps Key (604): letter X4's replacement
    rule. Among a reader's most confident clips, as many as the shipped reader shows keys on, the share right; the
    candidate would replace the shipped reader if that share is higher on MTG and on at least one other set and not
    lower by more than a point on the third.
  Against Apple, on the MTG clips (kt_x5.the_clips): on the clips where the reader shows a key, its share right minus
    Apple's on those same clips, with kt_x5.compare (paired bootstrap, 10,000 draws, seed 20261204; exact sign test).
    Ahead: the difference is above zero and its interval excludes zero. Not behind and safer: the difference is not
    below -1.3 and its wrong-mode errors per 100 shown keys are fewer than Apple's on the same clips.
  Also reported: every song given a key (exact, major-labelled, minor-labelled); the mode right when the home note is
    right; the share of songs shown a key; the stated confidence of shown keys beside the share right.
  Gain or wobble. The candidate's gain counts as more than one training's variation only if, on shown keys right at
    the shipped reader's coverage, all three students are above all three trainings of X4's recipe (the shipped file
    and base 1 and 2) on MTG and on at least one of the other two sets.
  MTG has been looked at in letters X4 and X5. A result on it here is not a confirmation.

ADDED ON DEC 4, 2026, BEFORE ANY TRAINING OF THIS LETTER WAS SCORED ON A TEST CLIP (the first student was still
training; nothing above is changed). THE MAIN MEASURE IS NOW THE POOLED ONE. Apple has since read the GiantSteps
  clips and GTZAN (letter X9: x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv). On every clip of MTG, GiantSteps Key (its
  original labels) and GTZAN that has a plain label and an Apple key and where the reader shows a key: the reader's
  share right minus Apple's, kt_x5.compare unchanged, for all such clips and split by the label's mode. Ahead of
  Apple: the pooled difference is above zero and its interval excludes zero. MTG alone is still reported.
  GTZAN (837 thirty-second clips with a key label, x9_gtzan.tsv; fetched by x9_fetch.sh) is read here the same way
  as the other sets: `gtzan` below makes each clip's spectrogram and reads it with the shipped numbers and with
  every training. It is a test set: nothing is trained, chosen or tuned on it. The lean and the rule for the
  temperature stay as fixed above whatever the split by mode shows.
  One training of the shipped recipe moves shown keys right by about 1.5 points (letter X7), so the pooled measure
  is given for all three students and for the two trainings of X4's recipe, not for the candidate alone.

  python kt_x11.py gtzan <folder x9_fetch.sh filled> [--jobs 4]   # after the trainings, before `tables`"""
import os, sys, json, time, hashlib, collections, csv
import numpy as np
import kt, kt_ship as KS, kt_x4 as X4, kt_x5 as X5

SHIPPED_LEAN, SHIPPED_T = 0.10967048463898905, 1.3522496441040666     # LearnedKey.Model's pinned values
STUDENT_SEEDS, BASE_SEEDS, CANDIDATE = (1, 2, 3), (1, 2), 1
TEACH_AT = 0.5
STEPS_FACTOR = 2
SETS = (("MTG, 1,270", "mtg"), ("GiantSteps+, 468", "gsplus"), ("GiantSteps Key, 604", "gs"))
IA = os.path.join(kt.DATA, "ia")
RESULTS = os.path.join(kt.HERE, "x11_core_model_results.md")
BEGIN, END = "<!-- tables: written by kt_x11.py tables; begin -->", "<!-- tables: end -->"
cache = lambda name: os.path.join(kt.CACHE, name)

def open_clips(with_L=True):
    """The open clips fixed above: id, body, artist, licence, spectrogram."""
    real = KS.load_real(); fma = json.load(open(os.path.join(X4.FMA, "usable.json"))); ia = json.load(open(os.path.join(IA, "usable.json")))
    labelled = {r["id"][4:] for r in real if r["source"] == "fmak"}
    held = {fma[r["id"][4:]]["artist"] for r in real if r["source"] == "fmak" and r["group"] % 5 == 0 and r["id"][4:] in fma}
    rows = []; left = collections.Counter()
    for body, use, sub in (("fma", fma, "open"), ("ia", ia, "open_ia")):
        for tid, v in use.items():
            p = cache(os.path.join(sub, tid + ".npz"))
            if not os.path.exists(p): continue
            if body == "fma" and tid in labelled: left["has a human label"] += 1; continue
            if v["artist"] in held: left["by an artist of a validation song"] += 1; continue
            r = {"id": body + ":" + tid, "body": body, "artist": v["artist"], "licence": v["licence"]}
            if with_L: r["L"] = np.load(p)["L"]
            rows.append(r)
    return rows, dict(left)

# ------------------------------------------------------------------------------------------------ the teacher
_model = None
def _teach(L):
    import torch, kt_cnn as C
    torch.set_num_threads(1)
    if L.shape[0] < 8: return np.full(24, -np.log(24.0))     # too short to read: no key, so not taught (the shipped reader's rule)
    with torch.no_grad():                                    # kt_cnn.predict's sum over C.TTA, the 12 shifts in one batch
        x = torch.from_numpy(np.stack([C.crop(L, s).astype(np.float32) for s in C.TTA]))[:, None]
        lp = torch.log_softmax(_model(x), dim=1).numpy()
    return np.mean([np.concatenate([np.roll(q[:12], -s), np.roll(q[12:], -s)]) for q, s in zip(lp, C.TTA)], axis=0)

def main_teach(jobs):
    global _model
    import torch, multiprocessing as mp, kt_cnn as C
    torch.set_num_threads(1)
    _model = C.Net(); _model.load_state_dict(torch.load(cache("x4_cnn_mix.pt"))); _model.eval()
    sha = hashlib.sha256(X4.folded(_model).astype("<f2").tobytes()).hexdigest()
    if sha != X5.MODEL_SHA256: sys.exit("x4_cnn_mix.pt is not the training the shipped file was made from")
    rows, left = open_clips(); print(f"open clips {len(rows)} ({dict(collections.Counter(r['body'] for r in rows))}); left out {left}", flush=True)
    with mp.get_context("fork").Pool(jobs) as pool: lp = np.array(pool.map(_teach, [r["L"] for r in rows], chunksize=16))
    lp[:, 12:] += SHIPPED_LEAN; P = X4.softmax(lp / SHIPPED_T)
    np.savez_compressed(cache("x11_teacher.npz"), ids=np.array([r["id"] for r in rows]), P=P.astype(np.float32), left=json.dumps(left))
    for body in ("fma", "ia"):
        s = np.array([r["body"] == body for r in rows]); k = P[s].max(1) >= TEACH_AT
        print(f"{body}: {int(s.sum())} clips; the teacher shows a key on {int(k.sum())} ({100 * k.mean():.1f} %), of them minor {100 * (P[s][k].argmax(1) >= 12).mean():.1f} %", flush=True)

# ------------------------------------------------------------------------------------------------ training
def main_train(kind, seed, threads):
    import torch, torch.nn.functional as Fn, kt_cnn as C
    torch.set_num_threads(threads)
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va])
    base_n = len(tr_real) + X4.PSEUDO_CAP; base_steps = C.EPOCHS * ((base_n + C.BATCH - 1) // C.BATCH)
    if kind == "base":
        rng0 = np.random.default_rng(0); opened = X4.load_open(with_L=True)
        pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng0.permutation(len(pse))[:X4.PSEUDO_CAP]]   # the shipped training's own 2,000
        tr = list(tr_real) + pse; epochs = C.EPOCHS; every = C.VAL_EVERY
    else:
        rows, _ = open_clips(); T = np.load(cache("x11_teacher.npz"))
        if [r["id"] for r in rows] != list(T["ids"]): sys.exit("the teacher's clips are not the open clips, in order")
        for r, p in zip(rows, T["P"]): r["target"] = p.astype(np.float32)
        tr = list(tr_real) + [r for r in rows if r["target"].max() >= TEACH_AT]
        per = (len(tr) + C.BATCH - 1) // C.BATCH; epochs = -(-STEPS_FACTOR * base_steps // per); every = 2
    print(f"[{kind} {seed}] {len(tr)} training recordings ({len(tr_real)} human-labelled), {epochs} passes, {epochs * ((len(tr) + C.BATCH - 1) // C.BATCH)} steps (the shipped training: {base_steps})", flush=True)
    torch.manual_seed(seed); model = C.Net(); rng = np.random.default_rng(seed)
    def batch(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=epochs * ((len(tr) + C.BATCH - 1) // C.BATCH))
    best = (-1, None, 0); t0 = time.time()
    for ep in range(1, epochs + 1):
        model.train(); order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = batch([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % every == 0 or ep == epochs:
            acc = float((C.predict(model, va).argmax(1) == yv).mean())
            if acc >= best[0] and ep >= epochs // 3: best = (acc, {k: v.clone() for k, v in model.state_dict().items()}, ep)
            print(f"[{kind} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
    model.load_state_dict(best[1]); torch.save(model.state_dict(), cache(f"x11_{kind}_{seed}.pt"))
    np.savez_compressed(cache(f"x11_{kind}_{seed}.npz"), info=np.array([len(tr), len(va), best[2], best[0], time.time() - t0, epochs]),
                        train_minor=np.array(float(np.mean([r["target"][12:].sum() for r in tr]))))

# ------------------------------------------------------------------------------------------------ reading as shipped
_flat = None
def _read(L):
    import kt_cnn as C
    sc = X4.shipped_scores(C.crop(L.astype(np.float32)), _flat); lp = sc - sc.max(); return lp - np.log(np.exp(lp).sum())

def main_read(kind, seed, jobs):
    global _flat
    import torch, multiprocessing as mp, kt_cnn as C
    torch.set_num_threads(1)
    model = C.Net(); model.load_state_dict(torch.load(cache(f"x11_{kind}_{seed}.pt"))); model.eval()
    half = X4.folded(model).astype("<f2"); _flat = half.astype(np.float32); z = np.load(cache(f"x11_{kind}_{seed}.npz"))
    res = {"sha256": np.array(hashlib.sha256(half.tobytes()).hexdigest()), "train_minor": z["train_minor"], "info": z["info"]}
    va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; res["va_y"] = np.array([int(r["target"].argmax()) for r in va])
    with mp.get_context("fork").Pool(jobs) as pool:
        res["va"] = np.array(pool.map(_read, [r["L"] for r in va], chunksize=4))
        for D, (_, key) in zip(KS.test_sets(), SETS):
            cl = {c["id"]: c for c in C.get(key)}; clips = [cl[i] for i in D["ids"]]; C.load_L(clips)
            res[key] = np.array(pool.map(_read, [c["L"] for c in clips], chunksize=4))
    np.savez_compressed(cache(f"x11_read_{kind}_{seed}.npz"), **res)
    print(f"{kind} {seed}: read; SHA-256 of its numbers as 16-bit floats {res['sha256']}", flush=True)

# ------------------------------------------------------------------------------------------------ GTZAN (added Dec 4, 2026)
def gtzan_clips():
    """GTZAN's clips with a plain key label and an Apple key, from letter X9's sheets: ids, labels, Apple's keys."""
    import kt_x9 as X9
    apple = {r["id"]: kt.key_of(r["apple"]) for r in csv.DictReader(open(X9.apple_path("gtzan")), delimiter="\t")}
    rows = [r for r in csv.DictReader(open(X9.sheet_path("gtzan")), delimiter="\t") if kt.key_of(r["label"]) is not None and apple.get(r["id"]) is not None]
    return rows, np.array([kt.key_of(r["label"]) for r in rows]), np.array([apple[r["id"]] for r in rows])

def _gt_feat(item):
    cid, path = item; out = os.path.join(kt.CACHE, "x11_gtzan", cid + ".npz")
    if os.path.exists(out): return None
    import soundfile as sf, librosa, kt_extract as KE
    try:
        y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
        if sr != 44100: y = librosa.resample(y, orig_sr=sr, target_sr=44100, res_type="soxr_hq")
        np.savez_compressed(out, L=KE.logspec(y).astype(np.float16)); return None
    except Exception as ex: return cid, str(ex)[:80]

def main_gtzan(data, jobs):
    global _flat
    import torch, multiprocessing as mp, kt_cnn as C, kt_x9 as X9
    torch.set_num_threads(1); os.makedirs(cache("x11_gtzan"), exist_ok=True)
    rows, y, _ = gtzan_clips(); rec = X9.gtzan_recordings(data)
    with mp.get_context("fork").Pool(jobs) as pool: bad = [b for b in pool.map(_gt_feat, [(r["id"], rec[r["id"]]) for r in rows], chunksize=8) if b]
    if bad: sys.exit(f"GTZAN clips not read: {bad[:5]}")
    Ls = [np.load(cache(f"x11_gtzan/{r['id']}.npz"))["L"] for r in rows]
    todo = [("shipped", "x4_cnn_mix.pt")] + [(f"{k}_{s}", f"x11_{k}_{s}.pt") for k, ss in (("student", STUDENT_SEEDS), ("base", BASE_SEEDS)) for s in ss]
    for name, pt in todo:
        if not os.path.exists(cache(pt)) or os.path.exists(cache(f"x11_gtzan_{name}.npy")): continue
        model = C.Net(); model.load_state_dict(torch.load(cache(pt))); model.eval(); _flat = X4.folded(model).astype("<f2").astype(np.float32)
        with mp.get_context("fork").Pool(jobs) as pool: np.save(cache(f"x11_gtzan_{name}.npy"), np.array(pool.map(_read, Ls, chunksize=8)))
        print(f"GTZAN read with {name}", flush=True)

def shipped_gtzan():
    """The shipped numbers on GTZAN read here, and how many of its answers differ from letter X9's sheet (the Swift core)."""
    rows, _, _ = gtzan_clips(); lp = np.load(cache("x11_gtzan_shipped.npy")).copy(); lp[:, 12:] += SHIPPED_LEAN; P = X4.softmax(lp / SHIPPED_T)
    kind, k, _ = answers(P)
    differ = sum((r["answer"] == "key") != (kind[i] == 0) or (kind[i] == 0 and kt.key_of(r["top_key"]) != k[i]) for i, r in enumerate(rows))
    return P, differ

# ------------------------------------------------------------------------------------------------ the tables
def answers(P):
    k = P.argmax(1); home = P[:, :12] + P[:, 12:]; h = home.argmax(1)
    return np.where(P.max(1) >= 0.5, 0, np.where(home.max(1) >= 0.5, 1, 2)), k, h

def reader(kind, seed, share):
    R = np.load(cache(f"x11_read_{kind}_{seed}.npz")); tm = float(R["train_minor"]); lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
    def lp(key): a = R[key].copy(); a[:, 12:] += lean; return a
    T = X4.temperature(lp("va"), R["va_y"], X4.lean_weights(R["va_y"], share))
    by = {key: X4.softmax(lp(key) / T) for _, key in SETS}
    g = np.load(cache(f"x11_gtzan_{kind}_{seed}.npy")).copy(); g[:, 12:] += lean; by["gtzan"] = X4.softmax(g / T)
    return by, {"T": T, "lean": lean, "tm": tm, "sha": str(R["sha256"]), "info": R["info"]}

def main_tables():
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    sets = KS.test_sets(); M = sets[0]; clips = X5.the_clips()
    if [c[0] for c in clips] != list(M["ids"]): sys.exit("the MTG clips are not kt_x5's clips, in order")
    y = M["key"]; apple = np.array([kt.key_of(c[2]) for c in clips]); a_ok = apple == y
    R = {"the shipped reader": ({key: np.load(cache(f"x4_shipped_{key}.npy")) for _, key in SETS}, None)}
    R["the shipped reader"][0]["gtzan"], gt_differ = shipped_gtzan()
    for s in STUDENT_SEEDS: R[f"student {s}" + (" (THE CANDIDATE)" if s == CANDIDATE else " (for the wobble only)")] = reader("student", s, share)
    for s in BASE_SEEDS: R[f"X4's recipe trained again, seed {s} (for the wobble only)"] = reader("base", s, share)
    # the pooled measure, added Dec 4, 2026: MTG, GiantSteps Key and GTZAN, clips with an Apple key where the reader shows a key
    import kt_x9 as X9
    G = sets[2]; ga = {r["id"]: kt.key_of(r["apple"]) for r in csv.DictReader(open(X9.apple_path("giantsteps")), delimiter="\t")}
    g_apple = np.array([ga.get(str(i)) if ga.get(str(i)) is not None else -1 for i in G["ids"]]); _, t_y, t_apple = gtzan_clips()
    parts = (("MTG", "mtg", y, apple), ("GiantSteps Key", "gs", G["key"], g_apple), ("GTZAN", "gtzan", t_y, t_apple))
    out = ["### The main measure: against Apple on MTG, GiantSteps Key and GTZAN together", "",
           "On the clips with an Apple key where the reader shows a key; kt_x5.compare unchanged. This measure was added on Dec 4, 2026, before any training of this letter was scored on a test clip.", "",
           X5.HEAD.format(what="Reader, and the clips")]
    pooled = {}
    for name, (by, _) in R.items():
        d, a_, yy, part = [], [], [], []
        for label, key, ty, ta in parts:
            kind, k, _ = answers(by[key]); s = (kind == 0) & (ta >= 0); d += list((k == ty)[s]); a_ += list((ta == ty)[s]); yy += list(ty[s]); part += [label] * int(s.sum())
        d, a_, yy, part = np.array(d), np.array(a_), np.array(yy), np.array(part); pooled[name] = X5.compare(d, a_)
        out.append(X5.row(f"**{name}: all three sets**", pooled[name]))
        out.append(X5.row(f"{name}: major-labelled", X5.compare(d[yy < 12], a_[yy < 12]))); out.append(X5.row(f"{name}: minor-labelled", X5.compare(d[yy >= 12], a_[yy >= 12])))
        for label, _, _, _ in parts: out.append(X5.row(f"{name}: {label} alone", X5.compare(d[part == label], a_[part == label])))
    names_ = list(R); c = pooled[names_[CANDIDATE]]; ds = [pooled[n]["diff"] for n in names_]
    out += ["", f"- **Verdict.** The candidate is {'ahead of Apple' if c['diff'] > 0 and c['lo'] > 0 else 'not ahead of Apple'} on the pooled measure ({X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])}). "
            f"The pooled difference across the three students: {', '.join(X5.signed(pooled[n]['diff']) for n in names_ if n.startswith('student'))}; across the three trainings of X4's recipe (the shipped file first): "
            f"{', '.join(X5.signed(pooled[n]['diff']) for n in names_ if not n.startswith('student'))}.",
            f"- The shipped numbers read here (Python, spectrogram from soundfile and a 44.1 kHz resample) and by the Swift core (x9_gtzan.tsv) give a different answer on {gt_differ} of {len(t_y)} GTZAN clips.", ""]
    head_pool = out
    wm = lambda pred, sel: 100 * float(np.mean([kt.relation(int(a), int(b)) == "parallel" for a, b in zip(pred[sel], y[sel])]))
    out = head_pool + ["### Against Apple, on MTG: the keys each reader shows, against Apple's keys on the same clips", "",
           "| reader | clips shown a key, percent | clips | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | only Deckie right | only Apple right | sign test, p | wrong mode per 100 shown: Deckie | Apple | stated confidence of shown keys | verdict |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name, (by, _) in R.items():
        P = by["mtg"]; kind, k, h = answers(P); s = kind == 0; c = X5.compare((k == y)[s], a_ok[s]); wd, wa = wm(k, s), wm(apple, s)
        v = "ahead" if c["diff"] > 0 and c["lo"] > 0 else "not behind and safer" if c["diff"] >= -1.3 and wd < wa else "neither"
        out.append(f"| {name} | {100 * s.mean():.1f} | {c['n']} | {c['deckie']:.1f} | {c['apple']:.1f} | {X5.signed(c['diff'])} | {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {c['only_d']} | {c['only_a']} | {X5.p_text(c['p'])} | "
                   f"{wd:.1f} | {wa:.1f} | {100 * float(P.max(1)[s].mean()):.1f} | {v} |")
    out += ["", "### On the three sets", "",
            "| reader | set | key shown, percent | shown keys right | home note only, percent | not sure, percent | every song given a key: exact | major | minor | home note right | mode right when the home note is right: major-labelled | minor-labelled | shown keys right at the shipped reader's coverage |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    tops = {}
    for name, (by, _) in R.items():
        for D, (label, key) in zip(sets, SETS):
            P = by[key]; kind, k, h = answers(P); v = KS.row_of(k, D["key"]); a = X4.answer_row(kind, k, h, D["key"])
            cov = float((answers(R["the shipped reader"][0][key])[0] == 0).mean()); tp = X4.top_precision(P.max(1), k, D["key"], cov); tops[name, key] = tp
            out.append(f"| {name} | {label} | {a[0]:.1f} | {a[1]:.1f} | {a[3]:.1f} | {a[5]:.1f} | {v[0]:.1f} | {v[1]:.1f} | {v[2]:.1f} | {v[5]:.1f} | {v[6]:.1f} | {v[7]:.1f} | {tp:.1f} |")
    names = list(R); cand = names[CANDIDATE]; d = [tops[cand, key] - tops["the shipped reader", key] for _, key in SETS]
    rule = d[0] > 0 and max(d[1:]) > 0 and min(d[1:]) >= -1
    studs = [n for n in names if n.startswith("student")]; bases = [n for n in names if not n.startswith("student")]
    clear = {key: min(tops[n, key] for n in studs) > max(tops[n, key] for n in bases) for _, key in SETS}
    real = clear["mtg"] and (clear["gsplus"] or clear["gs"])
    spread = lambda group, key: max(tops[n, key] for n in group) - min(tops[n, key] for n in group)
    out += ["", "### The verdicts fixed in advance", "",
            f"- **The replacement rule.** The candidate against the shipped reader, shown keys right at the shipped reader's coverage: {d[0]:+.1f} on MTG, {d[1]:+.1f} on GiantSteps+, {d[2]:+.1f} on GiantSteps Key: "
            + ("it would replace the shipped reader by the rule." if rule else "it would not replace the shipped reader by the rule."),
            "- **Gain or wobble.** On the same figure, lowest to highest among the three students / among the three trainings of X4's recipe: "
            + "; ".join(f"{label.split(',')[0]} {spread(studs, key):.1f} / {spread(bases, key):.1f} points" for label, key in SETS) + ". All three students above all three of X4's recipe: "
            + ", ".join(f"{label.split(',')[0]} {'yes' if clear[key] else 'no'}" for label, key in SETS) + ". "
            + ("The gain is more than one training's variation." if real else "A difference between the candidate and the shipped reader is not more than one training's variation."), ""]
    T = np.load(cache("x11_teacher.npz")); tb = np.array([i.split(":")[0] for i in T["ids"]]); tk = T["P"].max(1) >= TEACH_AT
    out += ["### The trainings", "", f"THE LEAN {100 * share:.1f} percent minor. Open clips the teacher read: {len(tb)} (Free Music Archive {int((tb == 'fma').sum())}, netlabel club excerpts {int((tb == 'ia').sum())}; left out: {json.loads(str(T['left']))}). "
            f"The teacher shows a key on {int(tk.sum())} of them (Free Music Archive {int((tk & (tb == 'fma')).sum())}, club {int((tk & (tb == 'ia')).sum())}); those are the student's open recordings.", "",
            "| training | command | training recordings | passes | pass kept | exact on the validation artists at that pass | minutes | training mix, percent minor | temperature | SHA-256 of its numbers as 16-bit floats (471,196 bytes) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name, (by, n) in R.items():
        if n is None: continue
        kind = "student" if name.startswith("student") else "base"; seed = int(name.split("seed ")[1].split()[0]) if kind == "base" else int(name.split()[1]); i = n["info"]
        out.append(f"| {name} | `python kt_x11.py train {kind} {seed} --threads 4` | {int(i[0])} | {int(i[5])} | {int(i[2])} | {100 * i[3]:.1f} | {i[4] / 60:.0f} | {100 * n['tm']:.1f} | {n['T']:.3f} | `{n['sha']}` |")
    out.append("")
    P = R[cand][0]
    with open(os.path.join(kt.HERE, "x11_probs_gtzan.tsv"), "w") as f:
        f.write("id\tlabel\t" + "\t".join(f"p_{i}" for i in range(24)) + "\n")
        for r, yi, p in zip(gtzan_clips()[0], t_y, P["gtzan"]): f.write(f"{r['id']}\t{kt.key_name(int(yi))}\t" + "\t".join(f"{v:.5f}" for v in p) + "\n")
    for D, (_, key) in zip(sets, SETS):
        with open(os.path.join(kt.HERE, f"x11_probs_{key}.tsv"), "w") as f:
            f.write("id\tlabel\t" + "\t".join(f"p_{i}" for i in range(24)) + "\n")
            for i, cid in enumerate(D["ids"]): f.write(f"{cid}\t{kt.key_name(int(D['key'][i]))}\t" + "\t".join(f"{v:.5f}" for v in P[key][i]) + "\n")
    body = "\n".join(out) + "\n"; print(body)
    if os.path.exists(RESULTS):
        s = open(RESULTS).read()
        if BEGIN in s and END in s: body = s[:s.index(BEGIN) + len(BEGIN)] + "\n\n" + body + "\n" + s[s.index(END):]
    open(RESULTS, "w").write(body)

if __name__ == "__main__":
    a = sys.argv; opt = lambda flag, d: int(a[a.index(flag) + 1]) if flag in a else d
    if a[1] == "teach": main_teach(opt("--jobs", 4))
    elif a[1] == "train": main_train(a[2], int(a[3]), opt("--threads", 4))
    elif a[1] == "read": main_read(a[2], int(a[3]), opt("--jobs", 4))
    elif a[1] == "gtzan": main_gtzan(a[2], opt("--jobs", 4))
    elif a[1] == "tables": main_tables()
