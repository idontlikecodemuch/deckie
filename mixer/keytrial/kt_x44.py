#!/usr/bin/env python3
"""Key trial X44: notes, then arrangements, then music, with the note practice kept to the end. Evaluation only.
No audio, spectrograms or trained numbers are committed. Plan written before any training of this trial.

WHY. X42: a model that has heard only notes laid out as in a track reads a dance clip's home note on 67 percent,
the key models on 68.5, and the order alone is arranged above stacks above single notes. X43: a key model started
from that note model is not shown to read the home note better (+0.5, -0.3 to +1.4), with leads on released club
tracks (exact key +2.3 on GiantSteps Key and +2.6 on GiantSteps+, the same recordings; +0.1 on MTG's). X43 learns
notes, then spends 11,040 steps on keys with no note in sight; whatever it knew of notes it is free to lose. The
owner's order, taken here: every note recording there is, then arrangements, then music; and each stage's
practice goes on in the next. This is the first of the four ideas of Dec 10 (X45 the agreement rule, X46 the
stack of what helped, X47 the reader without the bass), each tested apart.

THE MODEL. The key model's shape with a second last layer beside the first: 24 yes-or-no answers (which of the
twelve notes sound; which is the lowest sounding), read from the same 48 numbers the 24 keys are read from. The
second layer is a training aid: the reader that is scored is the key model alone, the size of the shipped one.

THREE STAGES, one model through all three, each of the four seeds (X34's) its own run.
  1 NOTES         3,000 steps of 64 four-second examples, drawn alike from the six pools of single notes and
                  random stacks: X41's (53 instruments), X42's (598) and, made for this trial by X42's
                  generator (`orch`), the 355 acoustic instruments X42's kit left out (NSynth's training part:
                  strings, mallets, brass, reeds, flutes, guitars, organs, a bass; the owner asked for at least
                  half of them). 1,006 instruments in all. The note answers only. Where a pool does not say
                  which note is lowest (X41's stacks) that half of the answer is not counted.
  2 ARRANGEMENTS  2,760 steps (30 passes) of 32 thirty-second examples: 16 of X42's arranged moments (bass,
                  chord, lead, drums; the four seconds repeated to fill thirty; the note answers), 8 of X37's
                  1,400 made songs and 8 of X40's 2,800 songs from recorded parts (the key, known by how each
                  was built, on the key answers).
  3 MUSIC         X34's round-1 recipe (11,040 steps, the validation recordings, the choice of the best pass
                  from pass 40 on), a batch being 10 human-labelled recordings, 16 teacher-labelled and 6 note
                  examples (4 arranged moments, 2 single notes or stacks; the note answers). The six places are
                  the ones X37 and X40 gave to made songs.
Each stage has the recipe's optimiser and one-cycle schedule over its own steps. Stages 1 and 2 keep their last
state; nothing is chosen in them. The loss of a batch: the key rows' cross-entropy and the note rows' yes-or-no
losses (summed over the answers that count), added and divided by the rows.

THE GROUPS.  EC  X34's four round-1 students read together (random start; the control of X37 to X43).
             EP  X43's four (started from an arranged note model; no note practice after).
             EQ  this trial's four, each group with its own lean.
THE MEASURE, fixed here: the owner's, as in X45 and X47. Club tracks: MTG's 1,270 and GiantSteps Key's 604 clips
(1,874, original labels). EC shows a key by the shipped rule (top probability at least 0.5, one temperature
fitted on the 188 validation recordings); EQ, with its own temperature, shows the same number of keys, its
surest. Of the keys shown, the percent right (the exact key), EQ minus EC, 95 percent interval of a bootstrap
over clips (10,000 draws, kt_x34's seed): HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: EP by the same rule and EQ minus EP (what the stages and the practice add to a
notes-first start); Apple's key on the clips each reader shows; every clip, the exact key and the home note; MTG
and GiantSteps Key apart, GiantSteps+ (checked labels), F's electronic songs, GTZAN and the rest of F; the kinds
of mistake on club tracks; each reader's surest 70 percent of clips, the percent right (the owner's product goal,
set on Dec 10 before any training of this trial: 80 on club tracks, in the form that ships); and, at the end of each
stage, the note answers on 512 arranged moments of held-out instruments (F1), which says whether the practice
kept what stage 1 and 2 taught, and the key answers on the 188 validation recordings at the end of stage 2, a
model that has not yet heard a real recording with a key.

WHAT TO EXPECT, said before the scores. X43 moved the home note on GiantSteps Key and F's electronic songs by half
a point and MTG's by nothing, X37's made songs in the batches moved nothing, and the practice is untested. X45: on
club tracks EC shows 76.8 percent of clips, 72.2 percent of them right. I expect EQ minus EC between 0 and +1.5
with an interval that includes zero, and the note answers still above 90 at the end. A clear HELPS would be a surprise. Three things change at
once against X43 (stage 1, keyed made material in stage 2, the practice); this trial says whether the whole
order is worth taking apart, not which part does the work.

WHAT FOLLOWS. HELPS: the stages are taken apart one at a time, and the tilt of the training towards dance music
is tried on this recipe. NOT SHOWN, and no better than EP: the order adds nothing to a notes-first start that this
measure can see; the tilt is tried on X43's recipe.

  python kt_x44.py orch [--jobs 2]                   -> $DECKIE_KT_CACHE/x41_poolo1.npz, x41_poolok.npz (after nsynth_rest; see the code)
  python kt_x44.py train <400|1|2|3> [--threads 1]   -> $DECKIE_KT_CACHE/x44_<seed>.pt, .json (goes on from a checkpoint)
  python kt_x44.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x44_read.npz   (after kt_x43.py read)
  python kt_x44.py tables                            -> x44_three_stages_results.md
"""
import os, sys, json, time
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE
S1_STEPS, S1_BATCH, WIN = 3000, 64, 20
S2_PASSES, S2 = 30, (16, 8, 8)                    # arranged moments, made songs, songs from recorded parts
NOTE_ROWS, ARR_ROWS = 6, 4                        # stage 3: note examples in a batch, and how many of them arranged
SINGLE_AND_STACKS, ARRANGED = ("1", "", "k1", "kk", "o1", "ok"), ("k2",)
SMOKE = bool(os.environ.get("X44_SMOKE"))
def pt(seed): return os.path.join(CACHE, f"x44{'smoke' if SMOKE else ''}_{seed}")

def net():
    import torch, torch.nn.functional as Fn, kt_cnn as C
    class Net2(C.Net):
        """kt_cnn.Net and a second last layer for the note answers; forward() is the key model's."""
        def __init__(self): super().__init__(); self.out2 = torch.nn.Conv2d(48, 24, 1)
        def both(self, x):
            x = self.norm(x)
            x = self.drop(Fn.max_pool2d(self.b1(x), 2)); x = self.drop(Fn.max_pool2d(self.b2(x), 2)); x = self.drop(Fn.max_pool2d(self.b3(x), 2))
            x = Fn.elu(self.pbn(self.proj(self.drop(self.b4(x)))))
            return self.out(x).mean(dim=(2, 3)), self.out2(x).mean(dim=(2, 3))
    return Net2()

def main_orch(jobs):
    """single notes and stacks of the acoustic instruments X42's kit left out, by X42's generator with its kit swapped.
    The notes are fetched as X42's were: NSynth's training archive read as a stream, keeping source "acoustic" of every
    family but keyboard and vocal, velocities 75 and 127, pitches 24 to 96, into the same folder."""
    from multiprocessing import Pool
    import kt_x42 as K, kt_x41 as N
    K.wanted = lambda fam, src, pitch, vel: src == "acoustic" and fam not in ("keyboard", "vocal") and vel in (75, 127) and 24 <= pitch <= 96
    K._K.clear(); kit = K.kit(); fam = {}
    for v in kit.values(): fam[v["family"]] = fam.get(v["family"], 0) + 1
    print(f"{len(kit)} instruments, {sum(v['held'] for v in kit.values())} held out, {sum(len(q) for v in kit.values() for q in v['notes'].values())} notes; by family {sorted(fam.items())}", flush=True)
    for mode in ("1", "k"):
        todo = [(2000000 + i, False, mode) for i in range(N.N_TRAIN)] + [(2900000 + i, True, mode) for i in range(N.N_HELD)]
        with Pool(jobs) as pool: res = pool.map(K._one, todo, chunksize=64)
        L = np.stack([r[0] for r in res]); Y = np.stack([r[1] for r in res])
        np.savez_compressed(os.path.join(CACHE, f"x41_poolo{mode}.npz"), L=L, Y=Y, held=np.array([j[1] for j in todo]))
        print(f"{K.NAMES[mode]}: {len(L)} examples; notes per example {Y[:, :12].sum(1).mean():.2f}", flush=True)

def note_pool(tags):
    """X41's and X42's examples: L (n, 20, 148), the 24 answers, which of them count, and the held-out instruments' rows."""
    Ls, Ys, Ms, Hs = [], [], [], []
    for t in tags:
        z = np.load(os.path.join(CACHE, f"x41_pool{t}.npz")); L, Y, held = z["L"], z["Y"].astype(np.float32), z["held"]; M = np.ones((len(Y), 24), np.float32)
        if Y.shape[1] == 12:                                                            # X41's pools say the notes only
            one = Y.sum(1) == 1; Y = np.concatenate([Y, np.where(one[:, None], Y, 0)], 1); M[~one, 12:] = 0    # a single note is the lowest
        Ls.append(L); Ys.append(Y); Ms.append(M); Hs.append(held)
    return np.concatenate(Ls), np.concatenate(Ys), np.concatenate(Ms), np.concatenate(Hs)

def note_rows(rng, pool, idx, T):
    import kt_cnn as C
    L, Y, M, _ = pool; xb = np.zeros((len(idx), 1, T, C.NB_MODEL), np.float32); yb = np.zeros((len(idx), 24), np.float32)
    for j, i in enumerate(idx):
        s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); l = C.crop(L[i].astype(np.float32), s)
        xb[j, 0] = l if T == WIN else np.resize(l, (T, C.NB_MODEL)); yb[j] = np.concatenate([np.roll(Y[i][:12], s), np.roll(Y[i][12:], s)])
    return xb, yb, M[idx]

def key_rows(rng, rows):
    """kt_x37.train's make()."""
    import kt_cnn as C
    xb = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); yb = np.zeros((len(rows), 24), np.float32)
    for i, r in enumerate(rows):
        s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
        if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); xb[i, 0] = L[t0:t0 + C.SNIP]
        else: xb[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
        yb[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
    return xb, yb

def note_f1(model, pool, n=512):
    """the note answers on arranged moments of held-out instruments, read as stages 2 and 3 hear them (thirty seconds)."""
    import torch, kt_cnn as C
    L, Y, M, held = pool; idx = np.where(held)[0][:n]; model.eval(); tp = fp = fn = 0
    with torch.no_grad():
        for a in range(0, len(idx), 32):
            i = idx[a:a + 32]; x = np.stack([np.resize(C.crop(L[j].astype(np.float32)), (C.SNIP, C.NB_MODEL)) for j in i])[:, None]
            p = model.both(torch.from_numpy(x))[1][:, :12].numpy() > 0; y = Y[i][:, :12] > 0; tp += (p & y).sum(); fp += (p & ~y).sum(); fn += (~p & y).sum()
    model.train(); return float(2 * tp / (2 * tp + fp + fn + 1e-9))

def fit(name, seed, model, steps, draw, state, path, per_pass, rng, validate=None):
    """the key recipe's optimiser and schedule over `steps`; draw() -> key rows (x, y) or None, note rows (x, y, mask)
    or None. The whole state is saved every four passes to <path>.ckpt and a restarted run goes on from it."""
    import torch, torch.nn.functional as Fn, kt_cnn as C
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); k0 = 0; spent = 0.0
    if os.path.exists(path + ".ckpt"):
        z = torch.load(path + ".ckpt", weights_only=False); model.load_state_dict(z["model"]); opt.load_state_dict(z["opt"]); sched.load_state_dict(z["sched"])
        torch.set_rng_state(z["torch_rng"]); rng.bit_generator.state = z["np_rng"]; state.update(z["state"]); best, k0, spent = z["best"], z["k"], z["spent"]
        print(f"[{name} seed {seed}] going on from step {k0}", flush=True)
    t0 = time.time(); model.train()
    for k in range(k0 + 1, steps + 1):
        kr, nr = draw(); xs = [torch.from_numpy(q[0]) for q in (kr, nr) if q is not None]; nk = 0 if kr is None else len(kr[0])
        ko, no = model.both(torch.cat(xs)); loss = 0.0
        if kr is not None: loss = loss - (torch.from_numpy(kr[1]) * Fn.log_softmax(ko[:nk], dim=1)).sum()
        if nr is not None: loss = loss + (Fn.binary_cross_entropy_with_logits(no[nk:], torch.from_numpy(nr[1]), reduction="none") * torch.from_numpy(nr[2])).sum()
        loss = loss / len(ko); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if k % (C.VAL_EVERY * per_pass) == 0 or k == steps:
            ep = k / per_pass; msg = f"loss {loss.item():.3f}"
            if validate is not None:
                acc = validate(); model.train(); msg = f"validation {100 * acc:.1f} (best {100 * max(acc, best[0]):.1f})"
                if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, int(ep))
            print(f"[{name} seed {seed}] pass {ep:.0f} {msg} {spent + time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "torch_rng": torch.get_rng_state(), "np_rng": rng.bit_generator.state,
                        "state": state, "best": best, "k": k, "spent": spent + time.time() - t0}, path + ".ckpt.tmp"); os.replace(path + ".ckpt.tmp", path + ".ckpt")
    if validate is not None and best[1] is not None: model.load_state_dict(best[1])
    return best, spent + time.time() - t0

def main_train(seed, threads):
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37, kt_x37_made as G, kt_x40 as X40, kt_x40_parts as Q
    torch.set_num_threads(threads); ts, ns = X.SEEDS[seed]; torch.manual_seed(ts); model = net(); p = pt(seed)
    notes, arr = note_pool(SINGLE_AND_STACKS), note_pool(ARRANGED); ntr, atr = np.where(~notes[3])[0], np.where(~arr[3])[0]
    info = json.load(open(p + ".stages.json")) if os.path.exists(p + ".stages.json") else {}
    def stage(n): torch.manual_seed(1000 * n + ts); return np.random.default_rng([ns, n])     # a stage starts the same after a restart between stages
    def done(n, **kw):
        torch.save(model.state_dict(), f"{p}_s{n}.pt"); info.update({f"s{n}_{k}": v for k, v in kw.items()}); json.dump(info, open(p + ".stages.json", "w"))
        if os.path.exists(f"{p}_s{n}.ckpt"): os.remove(f"{p}_s{n}.ckpt")
        print(f"[stage {n} seed {seed}] done: {kw}", flush=True)
    s1, s2p, s3p = (40, 1, 2) if SMOKE else (S1_STEPS, S2_PASSES, C.EPOCHS)
    # ---- stage 1: notes
    if os.path.exists(p + "_s1.pt"): model.load_state_dict(torch.load(p + "_s1.pt"))
    else:
        rng = stage(1); fit("notes", seed, model, s1, lambda: (None, note_rows(rng, notes, ntr[rng.integers(0, len(ntr), S1_BATCH)], WIN)), {}, p + "_s1", 125, rng)
        done(1, note_f1=note_f1(model, arr))
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va]); tr_real = [r for r in real if r["group"] % 5 != 0]
    H = len(tr_real); per_pass = (H + X4.PSEUDO_CAP + C.BATCH - 1) // C.BATCH; validate = lambda: float((C.predict(model, va).argmax(1) == yv).mean())
    def taker(rng, pools, sizes, st):
        """kt_x37.train's batches: sizes[i] rows from pools[i], each pool reshuffled when it runs out; st holds the orders."""
        if "perm" not in st: st["perm"] = [rng.permutation(len(q)) for q in pools]; st["at"] = [0] * len(pools)
        def take():
            rows = []
            for i, (q, n) in enumerate(zip(pools, sizes)):
                if st["at"][i] + n > len(q): st["perm"][i], st["at"][i] = rng.permutation(len(q)), 0
                rows += [q[j] for j in st["perm"][i][st["at"][i]:st["at"][i] + n]]; st["at"][i] += n
            return rows
        return take
    # ---- stage 2: arrangements
    if os.path.exists(p + "_s2.pt"): model.load_state_dict(torch.load(p + "_s2.pt"))
    else:
        made = G.load(n=X37.FAMILIES); parts = Q.load(X40.POOL); assert len(made) == 2 * X37.FAMILIES and len(parts) == 2 * X40.POOL
        for r in made: r["L"] = r["L"].astype(np.float16)
        rng = stage(2); st = {}; take = taker(rng, [made, parts], S2[1:], st)
        fit("arrangements", seed, model, s2p * per_pass, lambda: (key_rows(rng, take()), note_rows(rng, arr, atr[rng.integers(0, len(atr), S2[0])], C.SNIP)), st, p + "_s2", per_pass, rng)
        done(2, note_f1=note_f1(model, arr), validation_exact=validate()); del made, parts
    # ---- stage 3: music
    teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); t = C.BATCH - h - NOTE_ROWS; minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows]))
    tm = (h * minor(tr_real) + t * minor(teach)) / (h + t)
    print(f"[seed {seed}] stage 3, a batch: {h} human-labelled of {H}, {t} teacher-labelled of {len(teach)}, {NOTE_ROWS} note examples ({ARR_ROWS} arranged); key rows {100 * tm:.1f} % minor", flush=True)
    rng = stage(3); st = {}; take = taker(rng, [tr_real, teach], [h, t], st)
    def draw():
        kr = key_rows(rng, take()); a = note_rows(rng, arr, atr[rng.integers(0, len(atr), ARR_ROWS)], C.SNIP); b = note_rows(rng, notes, ntr[rng.integers(0, len(ntr), NOTE_ROWS - ARR_ROWS)], C.SNIP)
        return kr, tuple(np.concatenate([u, v]) for u, v in zip(a, b))
    best, secs = fit("music", seed, model, s3p * per_pass, draw, st, p + "_s3", per_pass, rng, validate)
    done(3, note_f1=note_f1(model, arr))
    torch.save({k: v for k, v in model.state_dict().items() if not k.startswith("out2.")}, p + ".pt")           # the key model alone, kt_cnn.Net's
    json.dump({**info, "human_per_batch": h, "teacher_per_batch": t, "note_per_batch": NOTE_ROWS, "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0], "seconds": secs}, open(p + ".json", "w"))

# ------------------------------------------------------------------------------------------------ reading
def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35, kt_x38 as X38
    torch.set_num_threads(1)
    m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat))
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()]),
           "tracks": np.array([one(r["L"]) for r in X38.tracks()])}
    for name, _ in X.SETS:
        out[name] = np.array([one(np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, len(X.ORDER))) as pool:
        for seed, out in pool.imap_unordered(_read, list(X.ORDER)):
            print("Q", seed, "read", flush=True)
            for k, v in out.items(): res[f"Q{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x44_read.npz"), **res)

def shown_tables(say, R, order, names, Tm, apple_groups, cat, pc):
    """the owner's measure for readers R[name][set] (leaned scores): the control order[0] shows by the shipped rule, every
    other reader as many keys, its surest; -> the verdict of order[-1] against the control on the first group."""
    import kt_x45 as X45
    say("| clips | n | " + names[order[0]] + " shows | " + " | ".join(f"{names[q]} right" for q in order) + " | " + " | ".join(f"{names[q]} minus {names[order[0]]} | interval" for q in order[1:])
        + (f" | {names[order[-1]]} minus {names[order[1]]} | interval" if len(order) > 2 else "") + " | Apple on the clips of " + ", ".join(names[q] for q in order) + " |")
    say("|---|---:|---:|" + "---:|" * len(order) + "---:|---|" * (len(order) - 1 + (len(order) > 2)) + "---|"); verdict = None
    for g, parts in apple_groups.items():
        y, a = cat("y", parts), cat("apple", parts); S = {}
        for q in order:
            x = cat(q, parts); p = X45.softmax(x / Tm[q]); t = x.argmax(1)
            if q == order[0]: sh = p.max(1) >= 0.5; n = int(sh.sum())
            else: sh = np.zeros(len(y), bool); sh[np.argsort(-p.max(1), kind="stable")[:n]] = True
            S[q] = (t == y, sh)
        ds = [X45.boot_ratio(S[q][0] & S[q][1], S[q][1], S[order[0]][0] & S[order[0]][1], S[order[0]][1]) for q in order[1:]]
        if len(order) > 2: ds.append(X45.boot_ratio(S[order[-1]][0] & S[order[-1]][1], S[order[-1]][1], S[order[1]][0] & S[order[1]][1], S[order[1]][1]))
        if verdict is None: d, lo, hi = ds[len(order) - 2]; verdict = ("HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", d, lo, hi)
        say(f"| {g} | {len(y)} | {pc(S[order[0]][1])} | " + " | ".join(pc(S[q][0][S[q][1]]) for q in order) + " | " + " | ".join(f"{d:+.1f} | {lo:+.1f} to {hi:+.1f}" for d, lo, hi in ds)
            + " | " + ", ".join(pc((a == y)[S[q][1] & (a >= 0)]) for q in order) + " |")
    return verdict

def surest(say, D, order, names, Tm, groups, cat, pc, share=0.7):
    """the owner's product goal, reported beside the measure: of each reader's surest 70 percent of clips, the percent
    with the right key (the goal: 80 on club tracks, in the form that ships)."""
    import kt_x45 as X45
    say("| clips | n | " + " | ".join(names[q] for q in order) + " |\n|---|---:|" + "---:|" * len(order))
    for g, parts in groups.items():
        y = cat("y", parts); row = []
        for q in order:
            x = cat(q, parts); o = np.argsort(-X45.softmax(x / Tm[q]).max(1), kind="stable")[:int(share * len(y))]; row.append(pc((x.argmax(1) == y)[o]))
        say(f"| {g} | {len(y)} | " + " | ".join(row) + " |")

def main_tables():
    import csv, kt_x4 as X4, kt_x35 as X35, kt_x39 as X39, kt_x43 as X43
    R = np.load(os.path.join(CACHE, "x44_read.npz")); R43 = np.load(os.path.join(CACHE, "x43_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    sets = [s for s, _ in X.SETS]; sh = X.share(); lc = X.lean_of(1)
    info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}; i43 = {s: json.load(open(X43.pt(s) + ".json")) for s in X.ORDER}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in X.ORDER}
    lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm))); lq, lp = lean(info[X.ORDER[0]]["train_minor"]), lean(i43[X.ORDER[0]]["train_minor"])
    def leaned(a, l): a = a.copy(); a[:, 12:] += l; return a
    rd = {"c": lambda k: leaned(X.lsm(np.mean([(R37[f"C{s}/{k}"] if k == "F" else R34[f"r1_{s}/{k}"]) for s in X.ORDER], axis=0)), lc),
          "p": lambda k: leaned(X.lsm(np.mean([R43[f"P{s}/{k}"] for s in X.ORDER], axis=0)), lp), "q": lambda k: leaned(X.lsm(np.mean([R[f"Q{s}/{k}"] for s in X.ORDER], axis=0)), lq)}
    va, yv = X.validation(); wts = X4.lean_weights(yv, sh); Tm = {q: X4.temperature(f("va"), yv, wts) for q, f in rd.items()}; names = {"c": "EC", "p": "EP", "q": "EQ"}; order = ["c", "p", "q"]
    F = X35.have(); el = np.array([s["style"] == "Electronic" for s in F]); ap = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x36_clips_fmak.tsv")), delimiter="\t")}
    def key(s): k = kt.key_of(s or ""); return -1 if k is None else k
    D = {}
    for k in sets + ["F"]:
        y, apple = (X.outside(k)[1:3] if k != "F" else (np.array([s["y"] for s in F]), np.array([key(ap.get(str(s["id"]))) for s in F])))
        D[k] = {**{q: f(k) for q, f in rd.items()}, "y": np.asarray(y), "apple": np.asarray(apple)}
    G = {"club tracks, MTG and GiantSteps Key (the measure)": [("mtg", None), ("gs", None)], "MTG": [("mtg", None)], "GiantSteps Key": [("gs", None)], "GiantSteps+ (checked labels)": [("gsplus", None)],
         "F electronic": [("F", el)], "GTZAN": [("gtzan", None)], "the rest of F": [("F", ~el)]}
    cat = lambda f, parts: np.concatenate([D[s][f] if m is None else D[s][f][m] for s, m in parts]); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"; lines = []; say = lines.append
    say("# Key trial X44: results (written by kt_x44.py tables)\n")
    say(f"EC the control's four together (random start), EP X43's four (notes first), EQ this trial's four (notes, arrangements, music, the note practice kept). Leans on minor: EC {lc:.4f}, EP {lp:.4f}, EQ {lq:.4f}; temperatures {Tm['c']:.3f}, {Tm['p']:.3f}, {Tm['q']:.3f}.\n")
    say("| seed | control: validation exact, stopped at pass | EP | EQ | EQ's note answers (F1) after stage 1, 2, 3 | EQ's validation exact after stage 2 |\n|---|---|---|---|---|---:|")
    for s in X.ORDER:
        q = info[s]; say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | {100 * i43[s]['validation_exact']:.1f}, {i43[s]['stopped_at_pass']} | {100 * q['validation_exact']:.1f}, {q['stopped_at_pass']} | "
                         f"{100 * q['s1_note_f1']:.1f}, {100 * q['s2_note_f1']:.1f}, {100 * q['s3_note_f1']:.1f} | {100 * q['s2_validation_exact']:.1f} |")
    say("\n## Keys shown: EC by the shipped rule, EP and EQ as many keys, their surest; percent right (exact key)\n")
    v, d, lo, hi = shown_tables(say, D, order, names, Tm, G, cat, pc)
    say(f"\n**Verdict by the plan: {v}** (club tracks, of the keys shown the percent right, EQ minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).\n")
    say("## The surest 70 percent of clips, percent right (the product goal, set after the plan and before any training: 80 on club tracks)\n")
    surest(say, D, order, names, Tm, G, cat, pc)
    say("\n## Every clip\n\n| clips | n | measure | EC | EP | EQ | EQ minus EC | interval | EQ minus EP | interval |\n|---|---:|---|---:|---:|---:|---:|---|---:|---|")
    F3 = [("exact key", lambda t, y: t == y), ("home note", lambda t, y: t % 12 == y % 12), ("major or minor", lambda t, y: (t >= 12) == (y >= 12))]
    for g, parts in G.items():
        y = cat("y", parts)
        for nm, f in F3:
            c, p, q = (f(cat(r, parts).argmax(1), y) for r in order); a = X.boot(q, c); b = X.boot(q, p)
            say(f"| {g} | {len(y)} | {nm} | {pc(c)} | {pc(p)} | {pc(q)} | {a[0]:+.1f} | {a[1]:+.1f} to {a[2]:+.1f} | {b[0]:+.1f} | {b[1]:+.1f} to {b[2]:+.1f} |")
    parts = G["club tracks, MTG and GiantSteps Key (the measure)"]; y = cat("y", parts)
    say("\n## Kinds of answer on the club tracks, percent\n\n| reader | exact | parallel | relative | fifth | other | says minor |\n|---|---:|---:|---:|---:|---:|---:|")
    for r in order:
        t = cat(r, parts).argmax(1); k = X39.kind(t, y); say(f"| {names[r]} | " + " | ".join(pc(k == z) for z in ("exact", "parallel", "relative", "fifth", "other")) + f" | {pc(t >= 12)} |")
    open(os.path.join(kt.HERE, "x44_three_stages_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.ORDER: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["orch"]: main_orch(n("--jobs", 2))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
