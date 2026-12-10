#!/usr/bin/env python3
"""Key trial X46: everything that helped, stacked on the key model as it is.

EVALUATION ONLY. No audio, data set or trained number is written into the repository and no model file is published.
Data and features as for key trials X34, X38, X42 and X43 (README.md).

EVERYTHING BELOW WAS FIXED ON DEC 10, 2026, BEFORE ANY MODEL OF THIS TRIAL WAS TRAINED OR SCORED.

THE QUESTION. The second of the four ideas of Dec 10 (X44 the three stages, X45 the agreement rule, X47 the reader
that does not hear the bass), proposed by an agent that read every result with a loose brief: do not change the
model; put together the things that each moved a score, and see whether they add up. Each was tried alone against
the control (X34's four round-1 students read together, EC). Here they are tried at once.

THE STACK (EK). The control's recipe, batch and number of steps, with four changes:
  1. the teacher is round 2's (X34: the four round-1 students together, at twelve shifts, label the open recordings),
  2. each model starts from a note model, not from random numbers (X43; the same four note models),
  3. the producer's tracks with stated keys are among the human-labelled recordings (X38; the batch's
     human-labelled places stay the control's),
  4. four trainings (seeds 400, 1, 2, 3) are read together, each once, as shipped.
THE STACK WITH THE NOTE MODELS (EKN). EK's scores plus w times the four arranged note models' (X42's N, as in X45),
w from 0, 0.25, 0.5, 1, 1.5, 2, 3 by exact key on the 188 validation recordings, the smallest w among the best.
The lean of EK is the control's rule: the logit of the shipped share of minor less the logit of the training mix.
Temperatures from the validation recordings, as shipped.

THE MEASURE, fixed here: the owner's, as in X45, X47 and X44. On club tracks (MTG's 1,270 clips and GiantSteps
Key's 604, original labels), EC shows its keys by the shipped rule (top probability at least 0.5); EKN shows the
same number, its surest. Of the keys shown, the percent right: EKN minus EC, 95 percent interval of a paired
bootstrap over clips (10,000 draws). HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: EK without the note models; X34's round-2 four (E2), which is change 1 alone, so
that the other changes can be told from it; every clip (exact key, home note); the surest 70 percent (the product
goal: 80 on club tracks); Apple on the same shown clips; MTG and GiantSteps Key apart, GiantSteps+, F's
electronic songs, GTZAN, the rest of F; the kinds of answer. The producer's tracks are in the training here and
are not scored.

SEEN BEFOREHAND, on club tracks, each against EC. Round 2's four (E2, from X34's cache, computed today): the
exact key on every clip +0.7 (-0.2 to +1.7); on the measure (keys shown) -0.3 (-1.3 to +0.6); its surest 70
percent 73.8 against 74.3. The tables were run once on stand-in readings to see that the code runs. Notes first (X43): keys
shown +0.3 (-0.7 to +1.3); every clip +0.8 as a picker (X48). The producer's tracks (X38): nothing on club
tracks; its gain was GTZAN's. The note models beside EC (X42): under half a point. X45: the note models are wrong
where EC is on four in five of EC's mistakes.
WHAT TO EXPECT. About +1 on every clip and less than that on the keys shown; the interval will probably include
zero. The pieces are not independent: each is the same model hearing the same evidence, and three of the four
were inside their own noise alone. I would be surprised by +2 or more on the keys shown.
WHAT FOLLOWS. HELPS: this is the recipe to carry forward, and the cost (four files; a fifth with the note models)
is the question for the product goal. NOT SHOWN: the small gains do not add; the recipe as it stands is near what
this model and this data can give, and what is left is the lean by style (X48), a reader that hears something
else (X47), or a different way of teaching (X44).

  python kt_x46.py train <400|1|2|3> [--threads 1]   -> $DECKIE_KT_CACHE/x46_<seed>.pt, .json
  python kt_x46.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x46_read.npz
  python kt_x46.py tables                            -> x46_stack_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; POWERS = (0, 0.25, 0.5, 1, 1.5, 2, 3); SHOW = 0.5

def pt(seed): return os.path.join(CACHE, f"x46_{seed}")

def main_train(seed, threads):
    """kt_x34.main_train with round 2's teacher, the producer's tracks among the human-labelled recordings (X38) and
    the model started from a note model (X43); the batch and the steps are the control's (kt_x37.train's loop)."""
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37, kt_x38 as X38, kt_x43 as X43
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H0 = len(tr_real); h = int(round(C.BATCH * H0 / (H0 + X4.PSEUDO_CAP)))
    teach, why = X.teacher_rows(2)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    tr_real = tr_real + X38.tracks(); H = len(tr_real); minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows]))
    tm = (h * minor(tr_real) + (C.BATCH - h) * minor(teach)) / C.BATCH; init = os.path.join(CACHE, X43.NOTE[seed])
    print(f"[seed {seed}] started from {X43.NOTE[seed]}; human-labelled {H} ({H0} and the producer's {H - H0}; {h} a batch), round-2 teacher-labelled {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("stack", seed, threads, [tr_real, teach], [h, C.BATCH - h], pt(seed),
              {"human_per_batch": h, "human_labelled": H, "producer_tracks": H - H0, "teacher_round": 2, "teacher_labelled": len(teach), "started_from": X43.NOTE[seed], "train_minor": tm}, init=init)

def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35
    torch.set_num_threads(1)
    m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat))
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name, _ in X.SETS:
        out[name] = np.array([one(np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, len(X.ORDER))) as pool:
        for seed, out in pool.imap_unordered(_read, list(X.ORDER)):
            print("K", seed, "read", flush=True)
            for k, v in out.items(): res[f"K{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x46_read.npz"), **res)

def main_tables():
    import csv, kt_x4 as X4, kt_x35 as X35, kt_x39 as X39, kt_x41 as N, kt_x44 as X44, kt_x45 as X45
    R = np.load(os.path.join(CACHE, "x46_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    sets = [s for s, _ in X.SETS]; sh = X.share(); lc, l2 = X.lean_of(1), X.lean_of(2); info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in X.ORDER}
    tm = info[X.ORDER[0]]["train_minor"]; lk = float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    def leaned(a, l): a = a.copy(); a[:, 12:] += l; return a
    ec = lambda k: leaned(X.lsm(np.mean([(R37[f"C{s}/{k}"] if k == "F" else R34[f"r1_{s}/{k}"]) for s in X.ORDER], axis=0)), lc)
    ek = lambda k: leaned(X.lsm(np.mean([R[f"K{s}/{k}"] for s in X.ORDER], axis=0)), lk)
    e2 = lambda k: leaned(X.lsm(np.mean([R34[f"r2_{s}/{k}"] for s in X.ORDER], axis=0)), l2)       # not read on F
    Z = [np.load(os.path.join(CACHE, f"x41_read{t}.npz")) for t in X45.NOTE_TAGS]; heads = [N.learn_head(z["tr"], z["tr_y"]) for z in Z]
    nn = lambda k: X.lsm(np.mean([N.head(z[k], W, b) for z, (W, b) in zip(Z, heads)], axis=0))
    va, yv = X.validation(); wts = X4.lean_weights(yv, sh); acc = {w: float(((ek("va") + w * nn("va")).argmax(1) == yv).mean()) for w in POWERS}; w = max(POWERS, key=lambda q: (acc[q], -q))
    T = {"c": X4.temperature(ec("va"), yv, wts), "k": X4.temperature(ek("va"), yv, wts), "j": X4.temperature(ek("va") + w * nn("va"), yv, wts), "2": X4.temperature(e2("va"), yv, wts)}
    F = X35.have(); el = np.array([s["style"] == "Electronic" for s in F]); ap = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x36_clips_fmak.tsv")), delimiter="\t")}
    def key(s): k = kt.key_of(s or ""); return -1 if k is None else k
    D = {}
    for k in sets + ["F"]:
        y, apple = (X.outside(k)[1:3] if k != "F" else (np.array([s["y"] for s in F]), np.array([key(ap.get(str(s["id"]))) for s in F])))
        D[k] = {"c": ec(k), "k": ek(k), "j": ek(k) + w * nn(k), "y": np.asarray(y), "apple": np.asarray(apple)}
        if k != "F": D[k]["2"] = e2(k)
    G = {"club tracks, MTG and GiantSteps Key (the measure)": [("mtg", None), ("gs", None)], "MTG": [("mtg", None)], "GiantSteps Key": [("gs", None)], "GiantSteps+ (checked labels)": [("gsplus", None)],
         "F electronic": [("F", el)], "GTZAN": [("gtzan", None)], "the rest of F": [("F", ~el)]}
    cat = lambda f, parts: np.concatenate([D[s][f] if m is None else D[s][f][m] for s, m in parts]); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"; lines = []; say = lines.append
    names = {"c": "EC", "2": "E2 (round 2 alone)", "k": "EK (the stack)", "j": "EKN (the stack with the note models)"}
    say("# Key trial X46: results (written by kt_x46.py tables)\n")
    say(f"EC the control's four together; E2 X34's round-2 four; EK this trial's four; EKN is EK with the note models. Leans on minor: EC {lc:.4f}, E2 {l2:.4f}, EK {lk:.4f}.\n")
    say("| seed | control: validation exact, stopped at pass | the stack: validation exact, stopped at pass |\n|---|---|---|")
    for s in X.ORDER: say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']} |")
    say(f"\nThe note models' power w, by exact key on the 188 validation recordings: " + ", ".join(f"{q}: {100 * acc[q]:.1f}" for q in POWERS) + f". Chosen: **{w}**. Temperatures: " + ", ".join(f"{names[q].split(' (')[0]} {T[q]:.3f}" for q in "c2kj") + ".\n")
    verdict = None
    for q in ("j", "k", "2"):
        say(f"## {names[q]} against EC\n")
        say("| clips | n | EC shows | EC right on them | as many keys, right | minus EC | interval | Apple on EC's shown | Apple on its shown | every clip, exact: EC | it | minus EC | interval | every clip, home: EC | it | minus EC | interval |\n|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|")
        for g, parts in G.items():
            if q == "2" and any(s == "F" for s, _ in parts): continue
            c, j, y, a = cat("c", parts), cat(q, parts), cat("y", parts), cat("apple", parts); pcn, pj = X45.softmax(c / T["c"]), X45.softmax(j / T[q])
            tc, tj = c.argmax(1), j.argmax(1); base = pcn.max(1) >= SHOW; shown = np.zeros(len(y), bool); shown[np.argsort(-pj.max(1), kind="stable")[:int(base.sum())]] = True
            d, lo, hi = X45.boot_ratio((tj == y) & shown, shown, (tc == y) & base, base)
            if verdict is None: verdict = ("HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", d, lo, hi)
            has = a >= 0; e = X.boot(tj == y, tc == y); hm = X.boot(tj % 12 == y % 12, tc % 12 == y % 12)
            say(f"| {g} | {len(y)} | {pc(base)} | {pc((tc == y)[base])} | {pc((tj == y)[shown])} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} | {pc((a == y)[base & has])} | {pc((a == y)[shown & has])} | "
                f"{pc(tc == y)} | {pc(tj == y)} | {e[0]:+.1f} | {e[1]:+.1f} to {e[2]:+.1f} | {pc(tc % 12 == y % 12)} | {pc(tj % 12 == y % 12)} | {hm[0]:+.1f} | {hm[1]:+.1f} to {hm[2]:+.1f} |")
        say("")
    v, d, lo, hi = verdict
    say(f"**Verdict by the plan: {v}** (club tracks, of the keys shown the percent right, EKN minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).\n")
    say("## The surest 70 percent of clips, percent right (the product goal: 80 on club tracks)\n")
    G2 = {g: p for g, p in G.items() if not any(s == "F" for s, _ in p)}
    X44.surest(say, D, ["c", "2", "k", "j"], names, T, G2, cat, pc); say("")
    X44.surest(say, D, ["c", "k", "j"], names, T, {g: p for g, p in G.items() if g not in G2}, cat, pc); say("")
    parts = G["club tracks, MTG and GiantSteps Key (the measure)"]; y = cat("y", parts)
    say("## Kinds of answer on the club tracks, percent\n\n| reader | exact | parallel | relative | fifth | other | says minor |\n|---|---:|---:|---:|---:|---:|---:|")
    for f in "c2kj":
        t = cat(f, parts).argmax(1); k = X39.kind(t, y); say(f"| {names[f]} | " + " | ".join(pc(k == z) for z in ("exact", "parallel", "relative", "fifth", "other")) + f" | {pc(t >= 12)} |")
    open(os.path.join(kt.HERE, "x46_stack_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.ORDER: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
