#!/usr/bin/env python3
"""Key trial X58: can Deckie learn from Apple's reader at build time, and so need no Apple where it runs? A
diagnostic. Evaluation only: the models trained here are never shipped and never published, and no audio,
spectrograms or trained numbers are committed. Plan written before any training of this trial.

WHY. Some versions of Deckie run where there is no Apple reader, so a second opinion from Apple (X56, X57) cannot
be the answer there, and Deckie's own rule-based reader is too weak to be one (right on 54 percent of the club
clips; taking the clips where it agrees first makes the shown keys 2.1 points worse). What is left is a better
ear. X54 and X55 let the model label new music itself: about one point, because its own labels tell it nothing it
does not already believe. Apple's reader is a different ear, and where the two differ on the fresh songs and on
the owner's library Apple is right more often. A model can learn from a second ear when it is built and carry
what it learned everywhere.

THE TEST, on songs already on disk, no Mac. F is the fresh set of X35: Free Music Archive songs with a person's
label that no reader learned from; X36 had Apple read 3,974 of them (x36_clips_fmak.tsv). On every song there
Apple is 3.9 points ahead of the published file. The artists of those songs are split in two by a seeded shuffle
(SPLIT_SEED), so no artist is on both sides. Half A is heard in training with NO person's label read:
  arm AP  the target is Apple's key (one key, as a person's label is given);
  arm SF  the same songs, the target is the control's own 24 probabilities (EC, shipped lean and temperature):
          the model teaching itself, as in X54 and X55.
X34's round-1 recipe otherwise, six of each batch's 32 rows from half A (10 human-labelled, 6 of half A, 16
teacher-labelled), as X54. Seeds 400 and 1 for each arm, read together two by two, each pair with its own lean;
the control is EC's same two seeds. Half B is the test: its songs, by their people's labels.

THE MEASURE, fixed here: half B, exact key, every song, AP minus the control, 95 percent interval of a paired
bootstrap over songs (10,000 draws). HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: SF minus the control and AP minus SF (what Apple's labels add beyond hearing the
songs); the home note; of the keys shown at as many keys as the control shows; Apple itself on half B (the
ceiling a pupil of Apple's can be expected to reach); how often each reader's key is Apple's; and, as transfer
and as a guard, exact keys on MTG, GiantSteps Key (first labels) and GTZAN, which no arm heard.

WHAT FOLLOWS. HELPS: learning from Apple's keys on music a shipped model may hear (open-licensed tracks read by
Apple on a Mac, as X36 read these) is the road to a better ear without Apple at run time. Whether keys given by
Apple's reader may be used to train a model that ships is a question of Apple's terms for the owner and his
attorney, not one this trial answers. NOT SHOWN: a second ear's labels on two thousand songs do not move the
model, and the limit is elsewhere.

  python kt_x58.py train <AP|SF> <400|1> [--threads 1]  -> $DECKIE_KT_CACHE/x58_<arm>_<seed>.pt, .json
  python kt_x58.py read [--jobs 4]                       -> $DECKIE_KT_CACHE/x58_read.npz
  python kt_x58.py tables                                -> x58_apple_teacher_results.md
"""
import os, sys, csv, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; PER_BATCH = 6; SPLIT_SEED = 20261214; ARMS = ("AP", "SF"); SEEDS2 = ("400", "1")
def pt(arm, seed): return os.path.join(CACHE, f"x58_{arm}_{seed}")

def apple_index(name):
    import kt_x52 as X52
    p = X52.parse(name) if name and name.strip() else []
    return -1 if len(p) != 1 or p[0][1] not in ("major", "minor") else p[0][0] + (12 if p[0][1] == "minor" else 0)

def split():
    """F as kt_x35.have() lists it -> (songs, Apple's key or -1, in half A, in half B). Only songs Apple gave a key are in a half."""
    import kt_x35 as X35
    F = X35.have(); rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(kt.HERE, "x36_clips_fmak.tsv")), delimiter="\t")}
    ap = np.array([apple_index(rows[str(s["id"])]["apple"]) if str(s["id"]) in rows else -1 for s in F])
    artists = sorted({s["artist"] for s, a in zip(F, ap) if a >= 0}); order = np.random.default_rng(SPLIT_SEED).permutation(len(artists))
    inA = {artists[i] for i in order[: len(artists) // 2]}; a = np.array([k >= 0 and s["artist"] in inA for s, k in zip(F, ap)]); b = np.array([k >= 0 and s["artist"] not in inA for s, k in zip(F, ap)])
    return F, ap, a, b

def ec_probs_F():
    import kt_x4 as X4
    R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); sh = X.share(); va, yv = X.validation()
    def lean(a): b = X.lsm(a).copy(); b[:, 12:] += X.lean_of(1); return b
    T = X4.temperature(lean(np.mean([R34[f"r1_{s}/va"] for s in X.ORDER], axis=0)), yv, X4.lean_weights(yv, sh))
    return np.exp(X.lsm(lean(np.mean([R37[f"C{s}/F"] for s in X.ORDER], axis=0)) / T)).astype(np.float32)

def pool(arm):
    import kt_x35 as X35
    F, ap, a, b = split(); P = ec_probs_F() if arm == "SF" else None; rows = []
    for j in np.where(a)[0]:
        t = P[j] if arm == "SF" else np.eye(24, dtype=np.float32)[ap[j]]
        rows.append({"id": str(F[j]["id"]), "L": np.load(X35.feat(F[j]["id"]))["L"], "target": t})
    return rows

def main_train(arm, seed, threads):
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    half = pool(arm); h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(half) + t * minor(teach)) / C.BATCH
    print(f"[{arm} seed {seed}] a batch: {h} human-labelled of {H}, {m} of {len(half)} songs of half A ({100 * minor(half):.1f} % minor by this arm's target), {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train(arm, seed, threads, [tr_real, half, teach], [h, m, t], pt(arm, seed), {"human_per_batch": h, "half_per_batch": m, "half": len(half), "train_minor": tm})

def _read(job):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35
    arm, seed = job; torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(pt(arm, seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); ld = lambda d, i: np.load(os.path.join(CACHE, d, i + ".npz"))["L"]
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name in ("gs", "mtg", "gtzan"): out[name] = np.array([one(ld("x7_gtzan" if name == "gtzan" else "feat", str(i))) for i in X.outside(name)[0]])
    return arm, seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 4)) as p:
        for arm, seed, out in p.imap_unordered(_read, [(a, s) for a in ARMS for s in SEEDS2]):
            print(arm, seed, "read", flush=True)
            for k, v in out.items(): res[f"{arm}{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x58_read.npz"), **res)

def main_tables():
    import kt_x4 as X4, kt_x45 as X45
    R = np.load(os.path.join(CACHE, "x58_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh); F, ap, inA, inB = split(); yF = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F])
    info = {(a, s): json.load(open(pt(a, s) + ".json")) for a in ARMS for s in SEEDS2}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in SEEDS2}
    lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm))); leans = {"EC": X.lean_of(1), **{a: lean(info[(a, SEEDS2[0])]["train_minor"]) for a in ARMS}}
    def raw(q, k, s): return R[f"{q}{s}/{k}"] if q in ARMS else R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]
    def sc(q, k): a = X.lsm(np.mean([raw(q, k, s) for s in SEEDS2], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(sc(q, "va"), yv, wts) for q in leans}; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lines = []; say = lines.append
    names = {"EC": "the control (EC's seeds 400 and 1)", "AP": "AP (half A with Apple's keys)", "SF": "SF (half A with the control's own answers)"}
    say("# Key trial X58: results (written by kt_x58.py tables)\n")
    say(f"F songs Apple gave a key: {int((ap >= 0).sum())}; half A (heard, no person's label read) {int(inA.sum())}, half B (the test) {int(inB.sum())}, no artist in both. "
        f"On half A Apple's key is the person's label on {pc((ap == yF)[inA])} percent and the control's on {pc((sc('EC', 'F').argmax(1) == yF)[inA])} (counted after training, for the record). "
        f"Leans on minor: " + ", ".join(f"{q} {leans[q]:.4f}" for q in leans) + ".\n")
    say("| seed | control: validation exact, stopped at pass | AP | SF |\n|---|---|---|---|")
    for s in SEEDS2: say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | " + " | ".join(f"{100 * info[(a, s)]['validation_exact']:.1f}, {info[(a, s)]['stopped_at_pass']}" for a in ARMS) + " |")
    pr = {q: np.exp(X.lsm(sc(q, "F") / T[q])) for q in leans}; a = {q: pr[q].argmax(1) for q in leans}; top = {q: pr[q].max(1) for q in leans}; verdict = None
    say("\n## Half B of F, by the people's labels\n")
    say("| songs | measure | control | AP | SF | Apple | AP minus control | SF minus control | AP minus SF |\n|---|---|---:|---:|---:|---:|---|---|---|")
    fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"
    for sname, m in (("all of half B", inB), ("electronic", inB & el), ("the rest", inB & ~el)):
        for mname, ok, oka in (("exact key, every song", {q: a[q] == yF for q in leans}, ap == yF), ("home note, every song", {q: a[q] % 12 == yF % 12 for q in leans}, ap % 12 == yF % 12)):
            d1, d2, d3 = X.boot(ok["AP"][m], ok["EC"][m]), X.boot(ok["SF"][m], ok["EC"][m]), X.boot(ok["AP"][m], ok["SF"][m])
            say(f"| {sname} ({int(m.sum())}) | {mname} | {pc(ok['EC'][m])} | {pc(ok['AP'][m])} | {pc(ok['SF'][m])} | {pc(oka[m])} | {fmt(d1)} | {fmt(d2)} | {fmt(d3)} |")
            if sname == "all of half B" and mname.startswith("exact") : verdict = d1
        ok = {q: a[q] == yF for q in leans}; c = (top["EC"] >= 0.5) & m; idx = np.where(m)[0]; cells = []; shown = {}
        for q in ARMS:
            s = np.zeros(len(m), bool); s[idx[np.argsort(-top[q][idx], kind="stable")[:int(c.sum())]]] = True; shown[q] = s
            r = X45.boot_ratio((ok[q] & s)[m].astype(float), s[m].astype(float), (ok["EC"] & c)[m].astype(float), c[m].astype(float)); cells.append(fmt(r))
        say(f"| {sname} ({int(m.sum())}) | of the keys shown, as many as the control shows ({pc(c[m])} percent) | {pc(ok['EC'][c])} | {pc(ok['AP'][shown['AP']])} | {pc(ok['SF'][shown['SF']])} | {pc((ap == yF)[c])} on the control's | {cells[0]} | {cells[1]} | |")
    say(f"| all of half B | the reader's key is Apple's | {pc((a['EC'] == ap)[inB])} | {pc((a['AP'] == ap)[inB])} | {pc((a['SF'] == ap)[inB])} | | | | |")
    say("\n## Sets no arm heard: exact keys by the first labels, each reader as read\n")
    say("| set | n | control | AP | SF | AP minus control | SF minus control |\n|---|---:|---:|---:|---:|---|---|")
    for k, title in (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN")):
        y = np.asarray(X.outside(k)[1]); g = {q: sc(q, k).argmax(1) == y for q in leans}
        say(f"| {title} | {len(y)} | {pc(g['EC'])} | {pc(g['AP'])} | {pc(g['SF'])} | {fmt(X.boot(g['AP'], g['EC']))} | {fmt(X.boot(g['SF'], g['EC']))} |")
    v = "HELPS" if verdict[1] > 0 else "HARMS" if verdict[2] < 0 else "NOT SHOWN"
    say(f"\n**Verdict by the plan: {v}** (half B, exact key, every song, AP minus the control {verdict[0]:+.1f}, interval {verdict[1]:+.1f} to {verdict[2]:+.1f}).")
    open(os.path.join(kt.HERE, "x58_apple_teacher_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in ARMS and a[3:4] and a[3] in SEEDS2: main_train(a[2], a[3], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
