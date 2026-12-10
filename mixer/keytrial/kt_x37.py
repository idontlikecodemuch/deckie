#!/usr/bin/env python3
"""Key trial X37: does a model that also hears whole made songs find the home note more often?
Evaluation only. No audio, data, made songs or trained numbers are committed. Plan written before any training.

THE QUESTION. The readers' open problem is the home note (key trial X33): given the home note they name major or
minor about as well as anyone, and they miss the home note on about a third of clips. Made music was tried twice
(X3: 24-second loops; X8: 34 to 46 seconds) and did not help. Both were aimed at major against minor, both scored
by a measure too coarse to see a small gain, and in both the home chord always opened the loop under a bass on the
home note, so nothing about HOME was in them that counting notes does not give. This trial makes whole songs whose
label depends on what the music does with its notes (kt_x37_made.py: families of two songs with the same seven
notes, sounds and arrangement and two different homes) and asks whether training on them moves the home note on
real music.

WHAT MAKES A NOTE THE HOME in these songs (the generator's rule, and so what its labels mean): the tune's long
notes and phrase endings rest on the home chord, the home chord is never the shortest in its loop, and most songs
end their last full section on it; the home chord is not always first (30 percent of songs) and the bass is not
always on it. From the writing on loop-based pop and rock: Temperley and de Clercq 2013 (a tonic-finder on chords
gains most from length and bar position); Richards 2017 (the first chord and the tune's emphasis); Tagg (modal
loops). A rule, not a fact: where people would hear another home, the label is wrong, and the trial pays for it.

THE TWO GROUPS, alike in everything but the made songs.
  CONTROL  C0..C3: key trial X34's four round-1 students (kt_x34.main_train(1, seed): key trial X10's student
           recipe, seeds 400, 1, 2, 3), as they stand in the cache. Each batch: 10 human-labelled clips and 22
           teacher-labelled open recordings. Their scores on the sets are known from X34; nothing here is fitted.
  MADE     M0..M3: the same recipe, seeds, passes, step count, validation and stopping rule, with each batch
           10 human-labelled, 6 made and 16 teacher-labelled. The made pool: 700 families (1,400 songs), read in
           the same 30-second snippets at the same twelve shifts, their label the chosen key at full weight.
  EC and EM: each group's four models read together (their log-probabilities averaged), as X34 read E1 and E2.
  Each reader's lean on minor follows X34's rule (from its own training mix to the libraries' share); the reading
  is the shipped one (folded 16-bit numbers, one reading in 600-frame stretches).

THE MEASURE (fixed here). The home note right, every clip given its likeliest key, pooled over MTG's 1,270,
GiantSteps Key's 604 and GTZAN's 837 clips (2,711): EM minus EC, by a paired bootstrap over clips (10,000 draws,
kt_x34's seed). THE VERDICT: HELPS if the 95 percent interval lies above zero; HARMS if below; else NOT SHOWN.
Beside it, and not deciding: exact key pooled and by set; GiantSteps+ (468 single-key clips); the fresh set F
(4,659 human-labelled songs no reader learned from, key trial X35), all and its electronic songs; the four single
models of each group; and S, EC and EM on 200 held-out made songs (100 families the MADE group never trained on),
by whether the home chord opens the loop, by mode and by where the bass sits, with how often a wrong answer names
the other song of the family's home.

HOW THE HELD-OUT MADE SONGS ARE TO BE READ (said before the scores). If EC, which never heard a made song, finds
their home about as often as it does on real music, the generator's rule agrees with what real labels teach, and
the made songs are music the model already understands. If EM learns them (far above EC) and the real sets do not
move, the lesson does not carry from made to real music. Neither is a test of Deckie.

WHAT FOLLOWS. HELPS: made songs are synthesised and so may train a shipped model; the next step is the same test
at the shipped recipe's full size. NOT SHOWN or HARMS: made songs under this rule of home are closed, and the
generator stays as a source of songs with exact keys for checks.

  python kt_x37_made.py make                 the pools (700 + 100 families)
  python kt_x37.py train <400|1|2|3> [--threads 1]
  python kt_x37.py read [--jobs 4]           -> $DECKIE_KT_CACHE/x37_read.npz
  python kt_x37.py tables                    -> x37_made_songs_results.md"""
import os, sys, json, time, collections
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; MADE_PER_BATCH = 6; FAMILIES = 700; HELD = 100
def pt(seed): return os.path.join(CACHE, f"x37_{seed}")

def train(tag, seed, threads, pools, sizes, path, info, init=None):
    """kt_x34.main_train's loop: each batch takes sizes[i] rows from pools[i], in order, each pool reshuffled when it
    runs out. Added after the plan, when the machine restarted 28 passes into the first trainings: at every
    validation the whole state (model, optimiser, schedule, both random generators, the pools' orders and places, the
    best model so far) is saved to <path>.ckpt and a restarted run goes on from it, so it takes the steps an
    unbroken run takes."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = X.SEEDS[seed]; assert sum(sizes) == C.BATCH
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
    H0 = sum(r["group"] % 5 != 0 for r in real); per_pass = (H0 + X4.PSEUDO_CAP + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    if seed == "400": model = C.Net(); torch.manual_seed(400); rng = np.random.default_rng(0)
    else: torch.manual_seed(ts); model = C.Net(); rng = np.random.default_rng(ns)
    if init is not None:                                                                # X43: every layer but the last from another model
        model.load_state_dict({k: v for k, v in torch.load(init).items() if not k.startswith("out.")}, strict=False)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    perm = [rng.permutation(len(q)) for q in pools]; at = [0] * len(pools); best = (-1, None, 0); k0 = 0; spent = 0.0
    if os.path.exists(path + ".ckpt"):
        z = torch.load(path + ".ckpt", weights_only=False); model.load_state_dict(z["model"]); opt.load_state_dict(z["opt"]); sched.load_state_dict(z["sched"])
        torch.set_rng_state(z["torch_rng"]); rng.bit_generator.state = z["np_rng"]; perm, at, best, k0, spent = z["perm"], z["at"], z["best"], z["k"], z["spent"]
        print(f"[{tag} seed {seed}] going on from pass {k0 // per_pass}", flush=True)
    def make(rows):
        Xb = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); Xb[i, 0] = L[t0:t0 + C.SNIP]
            else: Xb[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(Xb), torch.from_numpy(Y)
    t0 = time.time(); model.train()
    for k in range(k0 + 1, steps + 1):
        rows = []
        for i, (q, n) in enumerate(zip(pools, sizes)):
            if at[i] + n > len(q): perm[i], at[i] = rng.permutation(len(q)), 0
            rows += [q[j] for j in perm[i][at[i]:at[i] + n]]; at[i] += n
        Xb, Y = make(rows); loss = -(Y * Fn.log_softmax(model(Xb), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        ep = k / per_pass
        if k % per_pass == 0 and (int(ep) % C.VAL_EVERY == 0 or k == steps):
            acc = float((C.predict(model, va).argmax(1) == yv).mean()); model.train()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, int(ep))
            print(f"[{tag} seed {seed}] pass {int(ep)} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {spent + time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "torch_rng": torch.get_rng_state(), "np_rng": rng.bit_generator.state,
                        "perm": perm, "at": at, "best": best, "k": k, "spent": spent + time.time() - t0}, path + ".ckpt.tmp"); os.replace(path + ".ckpt.tmp", path + ".ckpt")
    model.load_state_dict(best[1]); model.eval(); torch.save(model.state_dict(), path + ".pt")
    json.dump({**info, "stopped_at_pass": best[2], "validation_exact": best[0], "seconds": spent + time.time() - t0, "steps": steps}, open(path + ".json", "w")); os.remove(path + ".ckpt")

def main_train(seed, threads):
    """kt_x34.main_train(1, seed), with MADE_PER_BATCH of each batch's teacher-labelled places given to made songs."""
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37_made as G
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    made = G.load(n=FAMILIES); assert len(made) == 2 * FAMILIES, len(made)
    for r in made: r["L"] = r["L"].astype(np.float16)
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = MADE_PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(made) + t * minor(teach)) / C.BATCH
    print(f"[seed {seed}] a batch: {h} human-labelled of {H}, {m} made of {len(made)} ({100 * minor(made):.1f} % minor), {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    train("made", seed, threads, [tr_real, made, teach], [h, m, t], pt(seed), {"human_per_batch": h, "made_per_batch": m, "teacher_per_batch": t, "made_songs": len(made), "train_minor": tm})

# ------------------------------------------------------------------------------------------------ reading
def held_rows():
    import kt_x37_made as G
    rows = G.load(held=True, n=HELD); assert len(rows) == 2 * HELD, len(rows); return rows

def _read(job):
    """one model, as shipped (folded 16-bit numbers, one reading), raw log-probabilities without a lean: M models on
    everything; C models and S on what X34 and X35 did not read them on (F for C; the held-out made songs for all)."""
    grp, seed = job
    import torch, kt_cnn as C, kt_x4 as X4, kt_x10 as X10, kt_x35 as X35
    torch.set_num_threads(1)
    if grp == "S": flat = X10.published()[0]
    elif grp == "C": flat = X4.folded(X.load_model(1, seed))
    else:
        m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); out = {"made": np.array([one(r["L"]) for r in held_rows()])}
    if grp != "S": out["F"] = np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])
    if grp == "M":
        out["va"] = np.array([one(r["L"]) for r in X.validation()[0]])
        for name, _ in X.SETS:
            out[name] = np.array([one(np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return grp, seed, out

def main_read(jobs):
    from multiprocessing import Pool
    import kt_x35 as X35
    todo = [("M", s) for s in X.ORDER] + [("C", s) for s in X.ORDER] + [("S", "S")]; res = {"F_ids": np.array([s["id"] for s in X35.have()])}
    with Pool(min(jobs, len(todo))) as pool:
        for grp, seed, out in pool.imap_unordered(_read, todo):
            print(grp, seed, "read", flush=True)
            for k, v in out.items(): res[f"{grp}{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x37_read.npz"), **res)

# ------------------------------------------------------------------------------------------------ tables
def lean_m():
    tm = json.load(open(pt(X.ORDER[0]) + ".json"))["train_minor"]; sh = X.share(); return float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))

def readers():
    """name -> {set: likeliest key of every clip}. Sets: mtg, gs, gtzan, gsplus, F, made."""
    import kt_x10 as X10
    R = np.load(os.path.join(CACHE, "x37_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R35 = np.load(os.path.join(CACHE, "x35_read.npz"))
    assert [str(i) for i in R["F_ids"]] == [str(i) for i in R35["ids"]]
    sets = [s for s, _ in X.SETS]; lean_s = X10.published()[1]; lc = X.lean_of(1); lm = lean_m(); out = {}
    def top(a, lean): a = a.copy(); a[:, 12:] += lean; return a.argmax(1)
    out["S"] = {**{s: top(R34[f"S/{s}"], lean_s) for s in sets}, "F": top(R35["S"], lean_s), "made": top(R["SS/made"], lean_s)}
    def group(tag, lean, raw):
        for i, s in enumerate(X.ORDER): out[f"{tag}{i}"] = {k: top(raw(s, k), lean) for k in sets + ["F", "made"]}
        out[f"E{tag}"] = {k: top(X.lsm(np.mean([raw(s, k) for s in X.ORDER], axis=0)), lean) for k in sets + ["F", "made"]}
    group("C", lc, lambda s, k: R[f"C{s}/{k}"] if k in ("F", "made") else R34[f"r1_{s}/{k}"])
    group("M", lm, lambda s, k: R[f"M{s}/{k}"])
    return out, {"S": lean_s, "C": lc, "M": lm}

def main_tables():
    import kt_x35 as X35
    P, leans = readers(); Y = {s: X.outside(s)[1] for s, _ in X.SETS}; F = X35.have(); Y["F"] = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F])
    made = held_rows(); Y["made"] = np.array([r["key"] for r in made]); lines = []; say = lines.append
    cat = lambda d: np.concatenate([d[s] for s in X.POOL]); Yp = cat(Y)
    home = lambda t, y: t % 12 == y % 12; pc = lambda v: f"{100 * np.mean(v):.1f}"
    info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in X.ORDER}
    say("# Key trial X37: results (written by kt_x37.py tables)\n")
    say("Readers: S the published file; C0 to C3 the control (X34's round-1 students) and EC those four together; M0 to M3 the same recipe with made songs in each batch and EM those four together.\n")
    say(f"Leans on minor: S {leans['S']:.4f}, control {leans['C']:.4f}, made {leans['M']:.4f}. Made group's batch: {info['400']['human_per_batch']} human-labelled, {info['400']['made_per_batch']} made, {info['400']['teacher_per_batch']} teacher-labelled; training mix {100 * info['400']['train_minor']:.1f} percent minor (control {100 * ci['400']['train_minor']:.1f}).\n")
    say("| seed | control: validation exact, stopped at pass | made: validation exact, stopped at pass |\n|---|---|---|")
    for s in X.ORDER: say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']} |")
    say(f"\n## Every clip given its likeliest key, percent right\n")
    say("| reader | home: MTG | home: GiantSteps Key | home: GTZAN | **home: pooled 2,711** | exact: pooled | exact: GiantSteps+ | home: F | exact: F | home: F electronic |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for k, d in P.items():
        say(f"| {k} | " + " | ".join(pc(home(d[s], Y[s])) for s in X.POOL) + f" | **{pc(home(cat(d), Yp))}** | {pc(cat(d) == Yp)} | {pc(d['gsplus'] == Y['gsplus'])} | {pc(home(d['F'], Y['F']))} | {pc(d['F'] == Y['F'])} | {pc(home(d['F'], Y['F'])[el])} |")
    say(f"\nF holds {len(F)} songs, {int(el.sum())} of them electronic.\n")
    say("## EM minus EC, points, with the 95 percent interval of a paired bootstrap over clips (10,000 draws)\n")
    say("| measure | clips | EC | EM | difference | interval |\n|---|---:|---:|---:|---:|---|")
    def diff(name, a, b):
        d, lo, hi = X.boot(a, b); say(f"| {name} | {len(a)} | {pc(b)} | {pc(a)} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} |"); return d, lo, hi
    c, m = P["EC"], P["EM"]
    d, lo, hi = diff("**home note, pooled (the measure)**", home(cat(m), Yp), home(cat(c), Yp))
    diff("exact key, pooled", cat(m) == Yp, cat(c) == Yp)
    for s, nm in X.SETS[:3]: diff(f"home note, {nm}", home(m[s], Y[s]), home(c[s], Y[s]))
    diff("exact key, GiantSteps+", m["gsplus"] == Y["gsplus"], c["gsplus"] == Y["gsplus"])
    diff("home note, F", home(m["F"], Y["F"]), home(c["F"], Y["F"])); diff("exact key, F", m["F"] == Y["F"], c["F"] == Y["F"])
    diff("home note, F electronic", home(m["F"], Y["F"])[el], home(c["F"], Y["F"])[el])
    verdict = "HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN"
    say(f"\n**Verdict by the plan: {verdict}** (home note pooled, EM minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).\n")
    sm = np.mean([home(cat(P[f'M{i}']), Yp).mean() for i in range(4)]); sc = np.mean([home(cat(P[f'C{i}']), Yp).mean() for i in range(4)])
    say(f"Single models, home note pooled: the four made-group models average {100 * sm:.1f}, the four controls {100 * sc:.1f} ({100 * (sm - sc):+.1f}).\n")
    say(f"## The {len(made)} held-out made songs (not a test of Deckie): home note right, percent; in brackets, how often the answer is the family's other song's home\n")
    say("| songs | n | S | EC | EM |\n|---|---:|---:|---:|---:|")
    sib = np.array([made[i ^ 1]["key"] % 12 for i in range(len(made))]); M = [r["meta"] for r in made]
    def mrow(name, sel):
        sel = np.array(sel)
        if sel.sum() == 0: return
        say(f"| {name} | {int(sel.sum())} | " + " | ".join(f"{pc(home(P[k]['made'], Y['made'])[sel])} ({pc((P[k]['made'] % 12 == sib)[sel])})" for k in ("S", "EC", "EM")) + " |")
    mrow("all", [True] * len(made))
    mrow("home chord opens the loop", [x["first_chord_home"] for x in M]); mrow("home chord does not open the loop", [not x["first_chord_home"] for x in M])
    for md in ("aeolian", "ionian", "dorian", "mixolydian", "phrygian", "harmonic"): mrow(md, [x["song"]["mode"] == md for x in M])
    for b in ("chord", "home", "fifth"): mrow(f"bass on the {b}{'s' if b == 'chord' else ''}", [x["bass_where"] == b for x in M])
    mrow("tune rests on the home chord", [x["strong_tune"] for x in M]); mrow("tune follows the chords", [not x["strong_tune"] for x in M])
    say("\nExact key on the held-out made songs: " + ", ".join(f"{k} {pc(P[k]['made'] == Y['made'])}" for k in ("S", "EC", "EM")) + ".")
    open(os.path.join(kt.HERE, "x37_made_songs_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.SEEDS: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
