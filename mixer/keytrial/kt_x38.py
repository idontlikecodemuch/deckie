#!/usr/bin/env python3
"""Key trial X38: one producer's openly licensed tracks, with the keys the producer states, to test on and to
train on. Evaluation only. No audio, spectrograms or trained numbers are committed. Plan written before training.

THE TRACKS. 265 tracks by JMHBM (Beat Mekanik) on the Free Music Archive, released 2023 to 2026, each page
carrying the producer's own "Key / BPM / Genre" block and its licence: 262 CC BY 4.0 and 3 CC0 1.0, so they may
train a shipped model, with attribution. Left out: 4 tracks the page marks as AI generated and 1 without a key.
x38_tracks.tsv lists every track: its page, the stated key, the licence and the stated genre. By the stated genre
76 are electronic or dance, 67 hip-hop or R&B and 122 other (rock, pop, country, film). Each was fetched once,
turned into the model's spectrogram ($DECKIE_KT_CACHE/x38) and deleted. They are newer than every FMA collection
the trials use, so no reader has heard them.

SEEN BEFORE THIS PLAN (a look, said here so nothing is hidden): the published reader S finds the stated key on
71.3 percent of the 265 (home note 78.9), and X34's four round-1 students read together (EC) on 72.1 (78.9); on
the 76 electronic tracks 64.5 and 67.1. No reader trained on these tracks has been scored on anything.

PART 1, THE TRACKS AS A TEST. S, EC and key trial X37's EM on all 265, exact key and home note, by kind, with
Wilson intervals. None of these readers trained on them.

PART 2, THE TRACKS AS TRAINING. Does a reader that learns from them read OTHER music better?
  CONTROL  C0..C3: X34's round-1 students (the control of X37), as they stand in the cache.
  PRODUCER P0..P3: the same recipe, seeds, batch (10 human-labelled, 22 teacher-labelled), step count, validation
           recordings and stopping rule, with the 265 tracks added to the 941 human-labelled training recordings
           (1,206: the producer's are 22 percent of them), each at its stated key at full weight.
  EC and EP: each group's four models read together. Leans by X34's rule; the reading is the shipped one.
THE MEASURE (fixed here, X37's): the home note right, every clip given its likeliest key, pooled over MTG's 1,270,
GiantSteps Key's 604 and GTZAN's 837 clips: EP minus EC by a paired bootstrap over clips (10,000 draws, kt_x34's
seed). THE VERDICT: HELPS if the 95 percent interval lies above zero; HARMS if below; else NOT SHOWN. Beside it,
not deciding: exact key pooled and by set, GiantSteps+, and the fresh set F, all and electronic.

WHAT TO EXPECT, said before the scores. Key trial X33's learning curve gives about a point for ten times the human
labels; these tracks add 28 percent to them, from one producer. A gain large enough for this measure to see would
be a surprise; a loss would mean the reader leaned towards one producer's sound. The tracks cannot be both trained
on and tested on by the same reader, so EP is not scored on them.

  python kt_x38.py train <400|1|2|3> [--threads 1]
  python kt_x38.py read [--jobs 4]           -> $DECKIE_KT_CACHE/x38_read.npz   (after kt_x37.py read)
  python kt_x38.py tables                    -> x38_producer_results.md"""
import os, sys, csv, re, json, time
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE
PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def pt(seed): return os.path.join(CACHE, f"x38_{seed}")
def feat(i): return os.path.join(CACHE, "x38", i + ".npz")

def key_of(s):
    m = re.match(r"([A-G]) ?(Sharp|Flat)? ?(Major|Minor)$", s); pc = (PC[m[1]] + {"Sharp": 1, "Flat": -1, None: 0}[m[2]]) % 12
    return pc + (12 if m[3] == "Minor" else 0)

def tracks():
    """the sheet's tracks with their spectrograms: id, key 0..23, kind, L (frames, 148)."""
    out = []
    for r in csv.DictReader(open(os.path.join(kt.HERE, "x38_tracks.tsv")), delimiter="\t"):
        k = key_of(r["key"]); t = np.zeros(24, np.float32); t[k] = 1
        out.append({"id": r["id"], "key": k, "kind": r["kind"], "target": t, "L": np.load(feat(r["id"]))["L"]})
    assert len(out) == 265, len(out); return out

def main_train(seed, threads):
    """kt_x34.main_train(1, seed), with the producer's tracks among the human-labelled training recordings; the batch
    (its human-labelled places) and the number of steps stay the control's."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = X.SEEDS[seed]
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H0 = len(tr_real)
    per_pass = (H0 + X4.PSEUDO_CAP + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass; h = int(round(C.BATCH * H0 / (H0 + X4.PSEUDO_CAP)))
    if seed == "400": model = C.Net(); torch.manual_seed(400); rng = np.random.default_rng(0)
    else: torch.manual_seed(ts); model = C.Net(); rng = np.random.default_rng(ns)
    teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    tr_real = tr_real + tracks(); H = len(tr_real)
    tm = h / C.BATCH * float(np.mean([r["target"][12:].sum() for r in tr_real])) + (1 - h / C.BATCH) * float(np.mean([r["target"][12:].sum() for r in teach]))
    print(f"[seed {seed}] human-labelled {H} ({H0} and the producer's {H - H0}; {h} a batch), teacher-labelled {len(teach)}; training mix {100 * tm:.1f} % minor; {steps} steps", flush=True)
    def batches():
        ih, it = rng.permutation(H), rng.permutation(len(teach)); ah = at = 0
        for _ in range(steps):
            if ah + h > H: ih, ah = rng.permutation(H), 0
            if at + C.BATCH - h > len(teach): it, at = rng.permutation(len(teach)), 0
            yield [tr_real[i] for i in ih[ah:ah + h]] + [teach[i] for i in it[at:at + C.BATCH - h]]; ah += h; at += C.BATCH - h
    def make(rows):
        Xb = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); Xb[i, 0] = L[t0:t0 + C.SNIP]
            else: Xb[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(Xb), torch.from_numpy(Y)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time(); model.train()
    for k, rows in enumerate(batches(), 1):
        Xb, Y = make(rows); loss = -(Y * Fn.log_softmax(model(Xb), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        ep = k / per_pass
        if k % per_pass == 0 and (int(ep) % C.VAL_EVERY == 0 or k == steps):
            acc = float((C.predict(model, va).argmax(1) == yv).mean()); model.train()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, int(ep))
            print(f"[seed {seed}] pass {int(ep)} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
    model.load_state_dict(best[1]); model.eval(); torch.save(model.state_dict(), pt(seed) + ".pt")
    json.dump({"human_per_batch": h, "human_labelled": H, "producer_tracks": H - H0, "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0],
               "seconds": time.time() - t0, "steps": steps}, open(pt(seed) + ".json", "w"))

# ------------------------------------------------------------------------------------------------ reading
def _read(job):
    """raw log-probabilities as shipped, no lean. P models: validation, the sets and F. S, C and X37's M models: the tracks."""
    grp, seed = job
    import torch, kt_cnn as C, kt_x4 as X4, kt_x10 as X10, kt_x35 as X35, kt_x37 as X37
    torch.set_num_threads(1)
    def folded(path): m = C.Net(); m.load_state_dict(torch.load(path)); m.eval(); return X4.folded(m)
    flat = X10.published()[0] if grp == "S" else folded({"C": X.pt(1, seed), "M": X37.pt(seed), "P": pt(seed)}[grp] + ".pt")
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat))
    if grp != "P": return grp, seed, {"tracks": np.array([one(r["L"]) for r in tracks()])}
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name, _ in X.SETS:
        out[name] = np.array([one(np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return grp, seed, out

def main_read(jobs):
    from multiprocessing import Pool
    todo = [("P", s) for s in X.ORDER] + [(g, s) for g in "CM" for s in X.ORDER] + [("S", "S")]; res = {}
    with Pool(min(jobs, len(todo))) as pool:
        for grp, seed, out in pool.imap_unordered(_read, todo):
            print(grp, seed, "read", flush=True)
            for k, v in out.items(): res[f"{grp}{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x38_read.npz"), **res)

# ------------------------------------------------------------------------------------------------ tables
def main_tables():
    import kt_x10 as X10, kt_x35 as X35, kt_x37 as X37
    R = np.load(os.path.join(CACHE, "x38_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    T = tracks(); yt = np.array([r["key"] for r in T]); kind = np.array([r["kind"] for r in T]); lines = []; say = lines.append
    lean_s = X10.published()[1]; lc = X.lean_of(1); lm = X37.lean_m(); sh = X.share(); info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}
    tm = info["400"]["train_minor"]; lp = float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    def top(a, lean): a = a.copy(); a[:, 12:] += lean; return a.argmax(1)
    together = lambda f: X.lsm(np.mean([f(s) for s in X.ORDER], axis=0)); pc = lambda v: f"{100 * np.mean(v):.1f}"; home = lambda t, y: t % 12 == y % 12
    say("# Key trial X38: results (written by kt_x38.py tables)\n")
    say(f"## Part 1: the producer's {len(T)} tracks as a test (stated keys; no reader here trained on them)\n")
    say("| reader | tracks | n | exact key | its 95 % interval | home note |\n|---|---|---:|---:|---|---:|")
    rd = {"S (published)": top(R["SS/tracks"], lean_s), "EC (X34's round-1 students)": top(together(lambda s: R[f"C{s}/tracks"]), lc), "EM (X37's made-song students)": top(together(lambda s: R[f"M{s}/tracks"]), lm)}
    for name, t in rd.items():
        for g in ("all", "electronic", "hip-hop", "other"):
            s = np.ones(len(yt), bool) if g == "all" else kind == g; lo, hi = X.wilson(int((t[s] == yt[s]).sum()), int(s.sum()))
            say(f"| {name} | {g} | {int(s.sum())} | {pc(t[s] == yt[s])} | {lo:.1f} to {hi:.1f} | {pc(home(t[s], yt[s]))} |")
    say(f"\nLabelled minor: {pc(yt >= 12)} percent of the tracks.\n")
    say("## Part 2: the tracks as training (EP: the control's recipe with the tracks among its human-labelled recordings)\n")
    say(f"Leans on minor: control {lc:.4f}, producer {lp:.4f}; training mix {100 * tm:.1f} percent minor; human-labelled {info['400']['human_labelled']} ({info['400']['producer_tracks']} the producer's).\n")
    ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in X.ORDER}
    say("| seed | control: validation exact, stopped at pass | producer: validation exact, stopped at pass |\n|---|---|---|")
    for s in X.ORDER: say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']} |")
    sets = [s for s, _ in X.SETS]; Y = {s: X.outside(s)[1] for s in sets}; F = X35.have(); Y["F"] = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F])
    c = {k: top(together(lambda s: R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]), lc) for k in sets + ["F"]}
    p = {k: top(together(lambda s: R[f"P{s}/{k}"]), lp) for k in sets + ["F"]}
    cat = lambda d: np.concatenate([d[s] for s in X.POOL]); Yp = cat(Y)
    say("\n| measure | clips | EC | EP | difference | 95 % interval |\n|---|---:|---:|---:|---:|---|")
    def diff(name, a, b):
        d, lo, hi = X.boot(a, b); say(f"| {name} | {len(a)} | {pc(b)} | {pc(a)} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} |"); return d, lo, hi
    d, lo, hi = diff("**home note, pooled (the measure)**", home(cat(p), Yp), home(cat(c), Yp)); diff("exact key, pooled", cat(p) == Yp, cat(c) == Yp)
    for s, nm in X.SETS[:3]: diff(f"home note, {nm}", home(p[s], Y[s]), home(c[s], Y[s]))
    diff("exact key, GiantSteps+", p["gsplus"] == Y["gsplus"], c["gsplus"] == Y["gsplus"])
    diff("home note, F", home(p["F"], Y["F"]), home(c["F"], Y["F"])); diff("exact key, F", p["F"] == Y["F"], c["F"] == Y["F"]); diff("home note, F electronic", home(p["F"], Y["F"])[el], home(c["F"], Y["F"])[el])
    say(f"\n**Verdict by the plan: {'HELPS' if lo > 0 else 'HARMS' if hi < 0 else 'NOT SHOWN'}** (home note pooled, EP minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).")
    open(os.path.join(kt.HERE, "x38_producer_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.SEEDS: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
