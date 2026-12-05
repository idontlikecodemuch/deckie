#!/usr/bin/env python3
"""Key trial X16: the key model answers the Camelot number first, then A or B.

  python kt_x16.py feats [--jobs 4]       spectrograms of the three test sets (MTG, GiantSteps Key, GTZAN)
  python kt_x16.py train <recipe> <seed> [--threads 1]    recipe "number" (below) or "shipped" (kt_x4.py cnn mix);
                                          seed 400, 1 or 2 -> $CACHE/x16_<recipe>_<seed>.pt and .json
  python kt_x16.py read [--jobs 4]        the published file and every trained model, read as shipped on the
                                          validation recordings and the three test sets -> x16_clips_<set>.tsv
  python kt_x16.py tables                 every table, from the sheets alone -> x16_number_first_results.md

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels, Apple's keys and the readers' 24 probabilities.

FIXED BEFORE ANY TEST SCORE WAS LOOKED AT (Dec 5, 2026), and committed before any model was trained. Nothing below is
fitted, tuned or chosen on the test clips (MTG, GiantSteps Key, GTZAN). Every setting is the shipped recipe's or
follows from a stated principle; the stopping pass and the temperature come from the shipped recipe's validation
recordings, as in letter X4.

THE CHANGE. The shipped model gives one score to each of the 24 keys and the 24 compete at once. Here the model
answers two questions in order.
  1. The number: which of the twelve key signatures. A signature is the set of seven notes a major key and its
     relative minor share, the number on the Camelot wheel (8 is C major, 8B, and A minor, 8A). Twelve scores,
     turned into twelve probabilities that sum to one.
  2. The letter, given the number: A (the minor of the pair) or B (the major). One score for each number; the score
     under a number says how likely B is against A if that number is the right one.
  A key's probability is its number's probability times its letter's probability given that number. That makes 24
  probabilities that sum to one, and from there on the reader is the shipped one, unchanged: the lean toward minor,
  one temperature, a key shown at 0.5, else the home note at 0.5, else not sure.
  In the model's 24 outputs: output s (0 to 11) is the number score of the signature whose major key's home note
  is s (C = 0); output 12 + s is the letter score under that signature, above zero for B. The signature of a minor
  key with home note t is (t + 3) mod 12.

HOW THE TWO DECISIONS SHARE THE MODEL: two outputs of one model, and the principle. Both decisions are read from
the same notes, and the human-labelled set is small (about 940 training recordings). So every layer that finds
notes and weighs them is shared: each decision's labels then train the same note-finding layers, and neither has to
learn them alone from half the teaching. The decisions part only where they must, at the last layer, which gives
twelve number scores and twelve letter scores where the shipped model gives 24 key scores. Two separate models
would double the work on a phone and split the small labelled set's teaching in two; a separate judge is also what
key trial X13 tests, so it is not repeated here. A consequence, wanted: the model is kt_cnn.Net with nothing added
or removed, 235,598 numbers, 471,196 bytes as 16-bit numbers, the same arithmetic up to its 24 outputs. Only the
step that turns the 24 outputs into 24 probabilities differs (about ten lines in LearnedKey.swift). So the trial
changes one thing, what the model answers, and size and speed are the shipped model's.

WHAT IS AND IS NOT DIFFERENT IN THE TEACHING. The loss is the shipped one, cross-entropy against the label, on the 24
built probabilities. Written out it is the number's cross-entropy plus the letter's, the letter's counted only under
the true number (that is what "given the number" means in training), the two with equal weight; no weight is
chosen. What differs from the shipped model is the form: the scores averaged over a song are number scores and
letter scores, a number's probability does not depend on how sure its letter is, and a letter score is taught
only by songs of its own number. The data, the snippets, the pitch shifts, the batches, the optimiser, the
learning-rate schedule, the steps, the validation every 4 passes and the stopping rule (best validation exact from
pass 40 on, the key being the likeliest of the 24 built probabilities) are kt_x4.py cnn mix's: the 941 or so
human-labelled training recordings of the validation split group % 5 != 0 and the 2,000 clips labelled by the
untrained reader, drawn with default_rng(0). Lean: THE LEAN (x4_lean.json) against the training mix's share of
minor, added to the twelve minor keys' log-probabilities. Temperature: fitted as kt_x4.main_export fits it, on the
validation recordings read as shipped. Each model is exported as kt_x4.folded does (16-bit numbers) and read once,
in stretches of 600 frames, as shipped.

WHAT THE READER SHOULD SHOW WHEN IT IS SURE OF THE NUMBER AND NOT OF A OR B. The number alone ("8": the song is 8A
or 8B). Both keys of a number have the same seven notes, so for choosing the next song the number is nearly the whole
answer. The shipped three answers have no such answer: such a song gets "not sure", or the home note if one home
note reaches 0.5. In every measure below the three answers are the shipped ones, unchanged. The fourth answer is
only counted, never used in a score: "the number alone" is a song with no key at 0.5 whose number (the sum of its
two keys' final probabilities) reaches 0.5; how many there are and how often that number is right is reported for
the candidate and for the published file, whose 24 probabilities give a number the same way.

THE RUNS. Three trainings of each recipe, in this environment, one thread each:
  number recipe  N0 (torch.manual_seed(400) and numpy default_rng(0), exactly as kt_x4.py cnn mix sets them), N1, N2
  shipped recipe R0 (kt_x4.py cnn mix unchanged), R1, R2
  Seeds 1 and 2: torch.manual_seed and the training default_rng both 1, then 2; the 2,000 clips always drawn with
  default_rng(0) (kt_x10.py's scheme). N_i and R_i start from the same random numbers and see the same batches; they
  differ only in the form above. S is the published file deckie-key-2b4fe8fa.f16 (SHA-256 checked).

THE CANDIDATE, named here before any training: N0. It is the one model scored against Apple and against S.
Nothing is chosen among N0, N1, N2.

THE MEASURES. Test sets: MTG (the 1,270 clips with a plain label and an Apple key), GiantSteps Key (the 604 with a
plain label), GTZAN (the 837 with a key). Apple's keys: x5_same_songs.tsv (through kt_x5.the_clips),
x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv. A shown key is the likeliest key with probability at least 0.5.
  * MAIN (kt_x9.py compare's measure): pooled over the three sets, on the clips with an Apple key where the reader
    shows a key, the reader's share right minus Apple's on those same clips; kt_x5.compare's paired bootstrap (95
    percent interval, 10,000 draws, seed 20261204) and exact sign test; split by the label's mode; per set. For N0
    and S, and the pooled row for every run.
  * THE ONE THIS DESIGN IS ABOUT: the Camelot number right (the reader's key is the label's key or its relative).
    (a) each reader against Apple on the clips where that reader shows a key, same paired test;
    (b) N0, S and Apple on the same clips (those with an Apple key where N0 and S both show a key): each one's number
        right, exact key right, and the harmful error (the right home note with the wrong mode, three steps round
        the wheel) per 100 clips; N0 against Apple, S against Apple and N0 against S by the same paired test.
    The harmful error per 100 shown clips is also given for each reader on its own shown clips beside Apple's on
    those clips, and for every run.
  * ON EACH TEST SET, for S, N0 and Apple, and for every run with the spread: the share of clips shown a key; shown
    keys right; every clip given a key (exact, major-labelled, minor-labelled, number right); the mode right when the
    home note is right (major-labelled, minor-labelled, and the mean of the two).
  * THE CHECK OF THE SET-UP: S read here, pooled, against x6_apple_gs_results.md (2,016 clips shown, 72.8 against
    74.3); and R0 against S on MTG (a key shown, shown keys right, every clip exact), as kt_x10.py checks it.

WHAT COUNTS, fixed here.
  Ahead of Apple: N0's pooled difference is above zero and its interval excludes zero.
  A gain from the design, beyond one training's luck: on the pooled difference with Apple, the lowest of N0, N1, N2
    is above the highest of R0, R1, R2. The same comparison is reported for the number right on shown clips (lowest
    N above highest R) and for the harmful error per 100 shown clips (highest N below lowest R).
  A loss from the design: the reverse (the highest N below the lowest R on the pooled difference).
  Otherwise: flat, and reported as flat.

ADDED ON DEC 5, 2026, AFTER THE SIX TRAININGS HAD FINISHED AND BEFORE ANY OF THEM WAS READ ON A TEST CLIP, at the
request of the session that keeps the trials together (not part of the plan above; nothing is chosen from it and no
rule above changes). Key trial X19 found that over every clip Apple's lead is the home note. So, for every run and
for Apple, on every clip given a key, over the clips with an Apple key (pooled, and GiantSteps Key alone): the home
note right and the scale right (the Camelot number); and both again on the clips where the published file is not
sure (no key at 0.5 and no home note at 0.5). The home note right is also added to each test set's table."""
import os, sys, json, csv, time, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2)}     # name -> torch seed, numpy seed for training
RUNS = [("R0", "shipped", "400"), ("R1", "shipped", "1"), ("R2", "shipped", "2"), ("N0", "number", "400"), ("N1", "number", "1"), ("N2", "number", "2")]
CAND = "N0"
SETS = (("mtg", "MTG, 1,270"), ("gs", "GiantSteps Key, 604"), ("gtzan", "GTZAN, 837"))
RESULTS = os.path.join(kt.HERE, "x16_number_first_results.md")
BEGIN, END = "<!-- tables: written by kt_x16.py tables; begin -->", "<!-- tables: end -->"

# ------------------------------------------------------------------------------------------------ the two answers
def built24(raw):
    """(..., 24) model outputs (12 number scores, 12 letter scores) -> (..., 24) log-probabilities of the 24 keys."""
    n = raw[..., :12] - raw[..., :12].max(-1, keepdims=True); n = n - np.log(np.exp(n).sum(-1, keepdims=True))
    m = raw[..., 12:]; b, a = -np.logaddexp(0, -m), -np.logaddexp(0, m)          # log P(B | number), log P(A | number)
    return np.concatenate([n + b, np.roll(n + a, -3, axis=-1)], axis=-1)        # minor home t sits under signature t + 3

def built24_t(raw):
    import torch, torch.nn.functional as Fn
    n = Fn.log_softmax(raw[:, :12], dim=1); m = raw[:, 12:]
    return torch.cat([n + Fn.logsigmoid(m), torch.roll(n + Fn.logsigmoid(-m), shifts=-3, dims=1)], dim=1)

def number_of(k):
    """key 0..23 -> its signature 0..11 (the home note of the pair's major key)."""
    k = np.asarray(k); return np.where(k < 12, k, (k - 12 + 3) % 12)

# ------------------------------------------------------------------------------------------------ features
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
    print(f"test clips {len(todo)}, not read {len(bad)} {bad[:3]}")

# ------------------------------------------------------------------------------------------------ training
def main_train(recipe, seed, threads):
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]
    form = built24_t if recipe == "number" else (lambda raw: Fn.log_softmax(raw, dim=1))
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    rng = np.random.default_rng(0)
    pse = [r for r in X4.load_open() if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]   # kt_x4's draw, always seed 0
    for r in pse: r["L"] = np.load(r["path"])["L"]
    if seed == "400": model = C.Net(); torch.manual_seed(400)                # exactly kt_x4.main_cnn's order
    else: torch.manual_seed(ts); model = C.Net(); rng = np.random.default_rng(ns)
    tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
    per_pass = (len(tr) + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    print(f"[{recipe} {seed}] human-labelled {H}, pseudo-labelled {len(pse)}, validation {len(va)}; training mix {100 * tm:.1f} % minor; {steps} steps", flush=True)
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    @torch.no_grad()
    def validate():
        model.eval(); hit = 0
        for r, y in zip(va, yv):
            hit += int(form(model(torch.from_numpy(C.crop(r["L"]).astype(np.float32))[None, None]))[0].argmax()) == y
        model.train(); return hit / len(va)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time(); model.train()
    for ep in range(1, C.EPOCHS + 1):
        order = rng.permutation(len(tr))
        for b in range(0, len(tr), C.BATCH):
            X, Y = make([tr[i] for i in order[b:b + C.BATCH]])
            loss = -(Y * form(model(X))).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if ep % C.VAL_EVERY == 0 or ep == C.EPOCHS:
            acc = validate()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, ep)
            print(f"[{recipe} {seed}] pass {ep} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), os.path.join(CACHE, f"x16_{recipe}_{seed}.pt"))
    json.dump({"human_labelled": H, "pseudo_labelled": len(pse), "validation": len(va), "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps, "threads": threads, "torch": torch.__version__, "numpy": np.__version__,
               "pseudo_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in pse)).encode()).hexdigest(),
               "human_ids_sha256": hashlib.sha256("\n".join(sorted(r["id"] for r in tr_real)).encode()).hexdigest()},
              open(os.path.join(CACHE, f"x16_{recipe}_{seed}.json"), "w"))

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
    """one model, read as shipped (kt_x4.main_export's way) on the validation recordings (its temperature) and the
    three test sets -> its final 24 probabilities per clip."""
    tag, recipe, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    logp = (lambda s: built24(s)) if recipe == "number" else X10.logp
    if tag == "S": flat, lean, T = X10.published(); info = {"lean": lean, "temperature": T}
    else:
        info = json.load(open(os.path.join(CACHE, f"x16_{recipe}_{seed}.json"))); tm = info["train_minor"]
        lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        model = C.Net(); model.load_state_dict(torch.load(os.path.join(CACHE, f"x16_{recipe}_{seed}.pt"))); model.eval(); flat = X4.folded(model)
        va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
        lp = np.array([logp(X4.shipped_scores(C.crop(r["L"].astype(np.float32)), flat)) for r in va]); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
        info.update(lean=lean, temperature=T, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()),
                    validation_number_as_shipped=float((number_of(lp.argmax(1)) == number_of(yv)).mean()))
    out = {}
    for name, _ in SETS:
        ids = outside(name)[0]
        out[name] = np.array([X4.shipped_probs(logp(X4.shipped_scores(C.crop(np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"].astype(np.float32)), flat)), lean, T) for i in ids])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    jobs = [("S", "shipped", None)] + [(t, r, s) for t, r, s in RUNS if os.path.exists(os.path.join(CACHE, f"x16_{r}_{s}.pt"))]; got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(os.path.join(CACHE, "x16_models.json"), "w"), indent=1)
    for name, _ in SETS:
        ids, labels, y, apple = outside(name); others = [t for t, _, _ in RUNS if t != CAND and t in got]
        head = ["id", "label", "apple"] + [f"S {kt.key_name(k)}" for k in range(24)] + [f"{CAND} {kt.key_name(k)}" for k in range(24)]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x16_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i], kt.key_name(int(apple[i])) if apple[i] >= 0 else ""] + [f"{x:.6f}" for x in got["S"][0][name][i]] + [f"{x:.6f}" for x in got[CAND][0][name][i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x16_clips_{name}.tsv ({len(ids)} clips)")

# ------------------------------------------------------------------------------------------------ the tables
def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x16_clips_{name}.tsv")), delimiter="\t")); ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x16_clips_{name}.tsv: the clips or labels are not the fixed ones")
    D = {"y": y, "apple": apple, "has": apple >= 0, "P": {}, "top": {}, "conf": {}, "ids": ids}
    for t in ("S", CAND):
        P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"][t] = P; D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
    for t, _, _ in RUNS:
        if t != CAND and f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")
def f1(x): return "" if x is None or x != x else f"{x:.1f}"
def harmful(k, y): return (k % 12 == y % 12) & (k != y)
def num_ok(k, y): return number_of(k) == number_of(y)

def measures(y, top, conf=None):
    """one reader on one set. conf None: a reader that gives every clip a key (Apple)."""
    n = len(y); shown = np.ones(n, bool) if conf is None else conf >= 0.5; ok = top == y; ma = y < 12; home = top % 12 == y % 12; m = {}
    m["shown"] = pct(shown.sum(), n); m["right"] = pct(ok[shown].sum(), shown.sum()); m["num_shown"] = pct(num_ok(top, y)[shown].sum(), shown.sum())
    m["harm_shown"] = pct(harmful(top, y)[shown].sum(), shown.sum())
    m["exact"] = pct(ok.sum(), n); m["major"] = pct(ok[ma].sum(), ma.sum()); m["minor"] = pct(ok[~ma].sum(), (~ma).sum()); m["number"] = pct(num_ok(top, y).sum(), n); m["home"] = pct(home.sum(), n)
    m["mode_maj"] = pct((ok & ma).sum(), (home & ma).sum()); m["mode_min"] = pct((ok & ~ma).sum(), (home & ~ma).sum()); m["mode_mean"] = (m["mode_maj"] + m["mode_min"]) / 2
    return m

PER_SET = (("shown", "A key shown, percent of clips"), ("right", "Shown keys right"), ("exact", "Every clip given a key: exact"), ("major", "The same, major-labelled"), ("minor", "The same, minor-labelled"),
           ("number", "The same: the number right"), ("home", "The same: the home note right (added, see the top)"), ("mode_maj", "Mode right when the home note is right: major-labelled"), ("mode_min", "The same, minor-labelled"), ("mode_mean", "The same, mean of the two"))

def main_tables():
    import kt_x5 as X5
    out = []; models = json.load(open(os.path.join(CACHE, "x16_models.json"))) if os.path.exists(os.path.join(CACHE, "x16_models.json")) else {}
    Ds = {name: sheet(name) for name, _ in SETS}; tags = ["S"] + [t for t, _, _ in RUNS if all(t in D["top"] for D in Ds.values())]
    names = {"S": "Published file (S)", CAND: f"Candidate ({CAND})"}
    PAIR = "| {what} | Clips | The first, percent | The second, percent | First minus second, points | 95 percent interval | Only the first | Only the second | Sign test, p |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|"
    def pooled(t, ok_of, sel=None, only=None):
        """the reader's and Apple's right-or-wrong on the clips with an Apple key where reader t shows a key."""
        d, a = [], []
        for name, _ in SETS:
            if only and name != only: continue
            D = Ds[name]; sh = D["has"] & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True)
            d += list(ok_of(D["top"][t], D["y"])[sh]); a += list(ok_of(D["apple"], D["y"])[sh])
        return X5.compare(d, a)
    exact = lambda k, y: k == y

    # the check of the set-up
    c = pooled("S", exact); M = Ds["mtg"]; s = measures(M["y"], M["top"]["S"], M["conf"]["S"])
    out += ["### The check of the set-up", "", f"The published file read here, pooled: {c['n']:,} clips shown, right on {c['deckie']:.1f} percent against Apple's {c['apple']:.1f} (x6_apple_gs_results.md: 2,016 clips, 72.8 against 74.3).", ""]
    if "R0" in tags:
        r0 = measures(M["y"], M["top"]["R0"], M["conf"]["R0"]); ok = True
        out += ["| On MTG | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |", "|---|---:|---:|---:|"]
        for key, nm in (("shown", "a key shown, percent of clips"), ("right", "shown keys right"), ("exact", "every clip given a key: exact")):
            d = r0[key] - s[key]; ok = ok and abs(d) <= 1.0; out.append(f"| {nm} | {f1(s[key])} | {f1(r0[key])} | {d:+.1f} |")
        out += ["", "R0 is within 1.0 point of the published file on each of the three: the set-up is the shipped one." if ok else
                "R0 is more than 1.0 point from the published file on a checked measure: the retraining here is not the shipped file's exactly (see the spread of R0 to R2).", ""]

    # the main measure
    out += ["### Main measure: against Apple, on the clips where the reader shows a key", "", X5.HEAD.format(what="Reader, set")]
    for t in ("S", CAND):
        for name, title in SETS: out.append(X5.row(f"{names[t]}, {title.split(',')[0]}", pooled(t, exact, only=name)))
        out.append(X5.row(f"**{names[t]}, pooled**", pooled(t, exact)))
        out.append(X5.row(f"{names[t]}, pooled, major-labelled", pooled(t, exact, lambda y: y < 12)))
        out.append(X5.row(f"{names[t]}, pooled, minor-labelled", pooled(t, exact, lambda y: y >= 12)))
    out += ["", "Every run, pooled (R: the shipped recipe retrained here; N: the number-first recipe; 0, 1, 2 the seeds):", "", X5.HEAD.format(what="Run")]
    P = {t: pooled(t, exact) for t in tags}; Pn = {t: pooled(t, num_ok) for t in tags}; Ph = {t: pooled(t, harmful) for t in tags}
    for t in tags: out.append(X5.row(t, P[t]))
    out.append("")

    # the number
    out += ["### The Camelot number right (the key or its relative), against Apple, on the clips where the reader shows a key", "", X5.HEAD.format(what="Reader, set")]
    for t in ("S", CAND):
        for name, title in SETS: out.append(X5.row(f"{names[t]}, {title.split(',')[0]}", pooled(t, num_ok, only=name)))
        out.append(X5.row(f"**{names[t]}, pooled**", pooled(t, num_ok)))
    out += ["", "The harmful error (the right home note with the wrong mode) per 100 shown clips, each reader beside Apple on the same clips, pooled:", "",
            "| Run | Clips | The number right | Apple's number right | Harmful errors per 100, the reader | Harmful errors per 100, Apple |", "|---|---:|---:|---:|---:|---:|"]
    for t in tags: out.append(f"| {t} | {Pn[t]['n']:,} | {Pn[t]['deckie']:.1f} | {Pn[t]['apple']:.1f} | {Ph[t]['deckie']:.1f} | {Ph[t]['apple']:.1f} |")
    out.append("")
    # N0, S and Apple on the same clips
    y, a, n0, sp = [], [], [], []
    for name, _ in SETS:
        D = Ds[name]; sh = D["has"] & (D["conf"]["S"] >= 0.5) & (D["conf"][CAND] >= 0.5); y += list(D["y"][sh]); a += list(D["apple"][sh]); n0 += list(D["top"][CAND][sh]); sp += list(D["top"]["S"][sh])
    y, a, n0, sp = map(np.array, (y, a, n0, sp)); three = ((f"Candidate ({CAND})", n0), ("Published file (S)", sp), ("Apple", a))
    out += [f"### {CAND}, the published file and Apple on the same clips ({len(y):,}: an Apple key, and both {CAND} and S show a key)", "",
            "| Reader | Exact key right | The number right | Harmful errors per 100 clips |", "|---|---:|---:|---:|"]
    for nm, k in three: out.append(f"| {nm} | {f1(pct((k == y).sum(), len(y)))} | {f1(pct(num_ok(k, y).sum(), len(y)))} | {f1(pct(harmful(k, y).sum(), len(y)))} |")
    for what, okf in (("The number right", num_ok), ("Exact key right", exact), ("A harmful error made (lower is better)", harmful)):
        out += ["", PAIR.format(what=what)]
        for (na, ka), (nb, kb) in ((three[0], three[2]), (three[1], three[2]), (three[0], three[1])):
            out.append(X5.row(f"{na} against {nb}", X5.compare(okf(ka, y), okf(kb, y))))
    out.append("")

    # each test set
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; ms = {t: measures(y, D["top"][t], D["conf"][t]) for t in tags}
        ha = D["has"]; ap = measures(y[ha], D["apple"][ha])
        R = [t for t in tags if t[0] == "R"]; N = [t for t in tags if t[0] == "N"]
        out += [f"### {title}", "", f"Apple gives every clip a key; its column is over the {int(ha.sum()):,} clips it read. Spread: highest minus lowest of the three trainings.", "",
                "| Measure | Apple | S | " + " | ".join(R) + " | R spread | " + " | ".join(N) + " | N spread | N mean minus R mean |", "|---|" + "---:|" * (5 + len(R) + len(N))]
        for key, nm in PER_SET:
            r = [ms[t][key] for t in R]; nn = [ms[t][key] for t in N]
            out.append(f"| {nm} | {f1(ap[key])} | {f1(ms['S'][key])} | " + " | ".join(f1(x) for x in r) + f" | {f1(max(r) - min(r)) if len(r) > 1 else ''} | " + " | ".join(f1(x) for x in nn) +
                       f" | {f1(max(nn) - min(nn)) if len(nn) > 1 else ''} | {np.mean(nn) - np.mean(r):+.1f} |" if r and nn else f"| {nm} | {f1(ap[key])} | {f1(ms['S'][key])} |")
        out.append("")

    # ADDED (see the top): key trial X19's measure, every clip given a key, over the clips with an Apple key
    out += ["### Added before any trained model was read: the home note and the scale, every clip given a key", "",
            "Asked for on Dec 5, 2026, after the trainings and before any of them was read on a test clip (key trial X19 found Apple's lead over every clip is the home note). Over the clips with an Apple key. Not sure: the published file shows neither a key nor a home note.", "",
            "| Reader | Pooled: clips | Home note right | Scale right (the number) | GiantSteps Key: home note right | Scale right | Pooled, S not sure: clips | Home note right | Scale right | GiantSteps Key, S not sure: clips | Home note right | Scale right |", "|---|" + "---:|" * 11]
    def x19(top_of):
        cells = []
        for only in (None, "gs"):
            for unsure in (False, True):
                k, y = [], []
                for name, _ in SETS:
                    if only and name != only: continue
                    D = Ds[name]; Ps = D["P"]["S"]; ns = (Ps.max(1) < 0.5) & ((Ps[:, :12] + Ps[:, 12:]).max(1) < 0.5); sel = D["has"] & (ns if unsure else True)
                    k += list(top_of(D)[sel]); y += list(D["y"][sel])
                k, y = np.array(k), np.array(y); cells.append((len(y), pct((k % 12 == y % 12).sum(), len(y)), pct(num_ok(k, y).sum(), len(y))))
        (n1, h1, s1), (n2, h2, s2), (n3, h3, s3), (n4, h4, s4) = cells
        return f"{n1:,} | {f1(h1)} | {f1(s1)} | {f1(h3)} | {f1(s3)} | {n2:,} | {f1(h2)} | {f1(s2)} | {n4:,} | {f1(h4)} | {f1(s4)}"
    out.append("| Apple | " + x19(lambda D: D["apple"]) + " |")
    for t in tags: out.append(f"| {t} | " + x19(lambda D, t=t: D["top"][t]) + " |")
    out.append("")

    # the number alone
    out += ["### The number alone: no key at 0.5, and the number (the sum of its two keys) at 0.5 or more", "",
            "Counted only; no score above uses it. Under the shipped three answers these clips get the home note or not sure.", "",
            "| Reader, set | Clips | A key shown | The number alone | Those numbers right, percent | A key or the number alone | Number right over both, percent |", "|---|---:|---:|---:|---:|---:|---:|"]
    for t in ("S", CAND):
        tot = np.zeros(5)
        for name, title in SETS:
            D = Ds[name]; Pm = D["P"][t]; y = D["y"]; sig = Pm[:, :12] + np.roll(Pm[:, 12:], -9, axis=1); ns = sig.argmax(1); key = D["conf"][t] >= 0.5; alone = ~key & (sig.max(1) >= 0.5)
            ok = ns == number_of(y); v = np.array([len(y), key.sum(), alone.sum(), ok[alone].sum(), ok[key | alone].sum()]); tot += v
            out.append(f"| {names[t]}, {title.split(',')[0]} | {v[0]:,} | {v[1]:,} | {v[2]:,} | {f1(pct(v[3], v[2]))} | {v[1] + v[2]:,} | {f1(pct(v[4], v[1] + v[2]))} |")
        v = tot.astype(int); out.append(f"| **{names[t]}, all three** | {v[0]:,} | {v[1]:,} | {v[2]:,} | {f1(pct(v[3], v[2]))} | {v[1] + v[2]:,} | {f1(pct(v[4], v[1] + v[2]))} |")
    out.append("")

    # the trained files
    if models:
        out += ["### The trained files (none committed)", "", "Each is remade by `python kt_x16.py train <recipe> <seed> --threads 1` and read by `python kt_x16.py read`.", "",
                "| Run | Recipe and seed | Stopped at pass | Validation exact | Validation exact as shipped | Validation number right as shipped | Lean | Temperature | Bytes | SHA-256 of the file (16-bit numbers, kt_x4.folded's order) |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        import kt_x10 as X10
        if "S" in models: out.append(f"| S | the published file | | | | | {models['S']['lean']:.4f} | {models['S']['temperature']:.4f} | 471,196 | `{X10.MODEL_SHA256}` |")
        for t, r, sd in RUNS:
            if t in models:
                v = models[t]; out.append(f"| {t} | `train {r} {sd}` | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} | {100 * v['validation_exact_as_shipped']:.1f} | {100 * v['validation_number_as_shipped']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['bytes']:,} | `{v['sha256']}` |")
        out.append("")

    # the verdict, by the rules fixed at the top
    R = [t for t in tags if t[0] == "R"]; N = [t for t in tags if t[0] == "N"]; c = P[CAND]; ahead = c["diff"] > 0 and c["lo"] > 0
    out += ["### The verdict, by the rules fixed before scoring", "", "| Rule | Figures | Met |", "|---|---|---|",
            f"| Ahead of Apple: {CAND}'s pooled difference above zero, interval excluding zero | {X5.signed(c['diff'])} points, interval {X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {'yes' if ahead else 'no'} |"]
    if len(R) == 3 and len(N) == 3:
        rng_ = lambda v: f"{X5.signed(min(v))} to {X5.signed(max(v))}"
        dN, dR = [P[t]["diff"] for t in N], [P[t]["diff"] for t in R]; gain = min(dN) > max(dR); loss = max(dN) < min(dR)
        nN, nR = [Pn[t]["deckie"] for t in N], [Pn[t]["deckie"] for t in R]; hN, hR = [Ph[t]["deckie"] for t in N], [Ph[t]["deckie"] for t in R]
        out += [f"| A gain from the design beyond one training's luck: lowest N above highest R, pooled difference with Apple | N {rng_(dN)}; R {rng_(dR)} | {'yes' if gain else 'no'} |",
                f"| A loss from the design: highest N below lowest R | the same figures | {'yes' if loss else 'no'} |",
                f"| The number right on shown clips: lowest N above highest R | N {min(nN):.1f} to {max(nN):.1f}; R {min(nR):.1f} to {max(nR):.1f} | {'yes' if min(nN) > max(nR) else 'no'} |",
                f"| Harmful errors per 100 shown clips: highest N below lowest R | N {min(hN):.1f} to {max(hN):.1f}; R {min(hR):.1f} to {max(hR):.1f} | {'yes' if max(hN) < min(hR) else 'no'} |", "",
                f"**Ahead of Apple: {'yes' if ahead else 'no'}. The design against the shipped one: {'a gain' if gain else 'a loss' if loss else 'flat'}.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X16: the Camelot number first, then A or B\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if len(a) < 2: sys.exit(__doc__)
    if a[1] == "feats": main_feats(n)
    elif a[1] == "train": main_train(a[2], a[3], int(a[a.index("--threads") + 1]) if "--threads" in a else 1)
    elif a[1] == "read": main_read(n)
    elif a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
