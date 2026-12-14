#!/usr/bin/env python3
"""Key trial X59: what would a perfect teacher add? X58's half A taught with the people's own labels. A
diagnostic. Evaluation only: the models trained here are never shipped and never published, and no audio,
spectrograms or trained numbers are committed. Plan written before any training of this trial.

WHY. Three trials (X54, X55, X58) gave the key model music to hear without labels, and each gained about one
point, whoever gave the labels: the model itself, or Apple's reader (X58: Apple's keys add +0.1 over the model's
own answers). Apple's keys are only two points cleaner than the model's own. That leaves one question open before
the road of better labels is closed or taken: if the labels on that music were as good as labels get, how much
would the model gain? F's songs carry a person's label, so the question can be asked on songs already on disk.
The answer bounds every teacher there could be: Apple, a better reader, or people labelling open-licensed songs
(X20). X51 guessed half a point from halving the labelled music; this measures it by adding 2,161 labelled songs
of the kinds the test is made of, more than twice the 941 the model has.

THE TEST. X58's split of F, unchanged (kt_x58.split, SPLIT_SEED 20261214): half A 2,161 songs, half B 1,813, no
artist in both. One new arm:
  arm HL  half A is heard with the person's label as the target (one key).
X58's recipe otherwise, to the row: six of each batch's 32 rows from half A (10 human-labelled, 6 of half A, 16
teacher-labelled), seeds 400 and 1 read together with their own lean. Compared with X58's SF (the same songs with
the control's own answers), X58's AP (Apple's keys) and the control (EC's seeds 400 and 1), all as X58 read them.
Half A's labels are spent by this arm: half A is not a test set for these models, and half B is untouched.

THE MEASURE, fixed here: half B, exact key, every song, HL minus SF, 95 percent interval of a paired bootstrap
over songs (10,000 draws). This is what true labels add beyond hearing the songs.
  LABELS ARE THE ROAD   the difference is +3.0 points or more and its interval is above zero.
  LABELS HELP A LITTLE  the interval is above zero and the difference is under +3.0.
  NOT SHOWN             the interval holds zero.   HARMS if it is below zero.
Also reported, deciding nothing: HL minus the control and HL minus AP; the home note; of the keys shown, at as
many keys as the control shows; Apple on half B (66.6 percent, 4.1 points above the control); electronic and the
rest apart; exact keys on MTG, GiantSteps Key (first labels) and GTZAN, which no arm heard.

WHAT FOLLOWS. THE ROAD: labelled music of the kinds people play is what the model lacks, and the next step is to
count what it would take to get it on recordings a shipped model may learn from (people labelling open-licensed
songs, X20). A LITTLE or NOT SHOWN: no teacher, however good, moves this model by more than it gains from hearing
the songs; the limit is the model and what it is shown, and the next trial is of the model's size.

  python kt_x59.py train <400|1> [--threads 1]   -> $DECKIE_KT_CACHE/x59_HL_<seed>.pt, .json
  python kt_x59.py read [--jobs 2]               -> $DECKIE_KT_CACHE/x59_read.npz
  python kt_x59.py tables                        -> x59_true_labels_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X, kt_x58 as K8

CACHE = X.CACHE; SEEDS2 = K8.SEEDS2; ROAD = 3.0
def pt(seed): return os.path.join(CACHE, f"x59_HL_{seed}")

def pool():
    import kt_x35 as X35
    F, ap, a, b = K8.split()
    return [{"id": str(F[j]["id"]), "L": np.load(X35.feat(F[j]["id"]))["L"], "target": np.eye(24, dtype=np.float32)[int(F[j]["y"])]} for j in np.where(a)[0]]

def main_train(seed, threads):
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    half = pool(); h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = K8.PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(half) + t * minor(teach)) / C.BATCH
    print(f"[HL seed {seed}] a batch: {h} human-labelled of {H}, {m} of {len(half)} songs of half A ({100 * minor(half):.1f} % minor by the people's labels), {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("HL", seed, threads, [tr_real, half, teach], [h, m, t], pt(seed), {"human_per_batch": h, "half_per_batch": m, "half": len(half), "train_minor": tm})

def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35
    torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); ld = lambda d, i: np.load(os.path.join(CACHE, d, i + ".npz"))["L"]
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name in ("gs", "mtg", "gtzan"): out[name] = np.array([one(ld("x7_gtzan" if name == "gtzan" else "feat", str(i))) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 2)) as p:
        for seed, out in p.imap_unordered(_read, list(SEEDS2)):
            print("HL", seed, "read", flush=True)
            for k, v in out.items(): res[f"HL{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x59_read.npz"), **res)

def main_tables(stand_in=None):
    """stand_in: a dry run of this code before any training, with another reader's numbers in HL's place; writes nothing."""
    import kt_x4 as X4, kt_x45 as X45
    R8 = np.load(os.path.join(CACHE, "x58_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    R = None if stand_in else np.load(os.path.join(CACHE, "x59_read.npz"))
    sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh); F, ap, inA, inB = K8.split(); yF = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F])
    lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm))); j8 = lambda a: json.load(open(K8.pt(a, SEEDS2[0]) + ".json"))["train_minor"]
    info = {s: json.load(open((K8.pt(stand_in, s) if stand_in else pt(s)) + ".json")) for s in SEEDS2}
    leans = {"EC": X.lean_of(1), "SF": lean(j8("SF")), "AP": lean(j8("AP")), "HL": lean(info[SEEDS2[0]]["train_minor"])}
    def raw(q, k, s):
        if q == "HL": return R8[f"{stand_in}{s}/{k}"] if stand_in else R[f"HL{s}/{k}"]
        return R8[f"{q}{s}/{k}"] if q in ("SF", "AP") else R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]
    def sc(q, k): a = X.lsm(np.mean([raw(q, k, s) for s in SEEDS2], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(sc(q, "va"), yv, wts) for q in leans}; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lines = []; say = lines.append
    fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"; Q = ("EC", "SF", "AP", "HL")
    say("# Key trial X59: results (written by kt_x59.py tables)\n")
    say(f"Half A (heard) {int(inA.sum())} songs, half B (the test) {int(inB.sum())}, no artist in both. HL: validation exact and the pass it stopped at, "
        + "; ".join(f"seed {s} {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']}" for s in SEEDS2) + ". Leans on minor: " + ", ".join(f"{q} {leans[q]:.4f}" for q in Q) + ".\n")
    pr = {q: np.exp(X.lsm(sc(q, "F") / T[q])) for q in Q}; a = {q: pr[q].argmax(1) for q in Q}; top = {q: pr[q].max(1) for q in Q}; verdict = None
    say("## Half B of F, by the people's labels\n")
    say("| songs | measure | control | SF (own answers) | AP (Apple's keys) | HL (people's labels) | Apple | HL minus SF | HL minus control | HL minus AP |\n|---|---|---:|---:|---:|---:|---:|---|---|---|")
    for sname, m in (("all of half B", inB), ("electronic", inB & el), ("the rest", inB & ~el)):
        for mname, ok, oka in (("exact key, every song", {q: a[q] == yF for q in Q}, ap == yF), ("home note, every song", {q: a[q] % 12 == yF % 12 for q in Q}, ap % 12 == yF % 12)):
            d = [X.boot(ok["HL"][m], ok[q][m]) for q in ("SF", "EC", "AP")]
            say(f"| {sname} ({int(m.sum())}) | {mname} | " + " | ".join(pc(ok[q][m]) for q in Q) + f" | {pc(oka[m])} | " + " | ".join(map(fmt, d)) + " |")
            if sname == "all of half B" and mname.startswith("exact"): verdict = d[0]
        ok = {q: a[q] == yF for q in Q}; c = (top["EC"] >= 0.5) & m; idx = np.where(m)[0]; shown = {"EC": c}
        for q in Q[1:]: s = np.zeros(len(m), bool); s[idx[np.argsort(-top[q][idx], kind="stable")[:int(c.sum())]]] = True; shown[q] = s
        r = [X45.boot_ratio((ok["HL"] & shown["HL"])[m].astype(float), shown["HL"][m].astype(float), (ok[q] & shown[q])[m].astype(float), shown[q][m].astype(float)) for q in ("SF", "EC", "AP")]
        say(f"| {sname} ({int(m.sum())}) | of the keys shown, as many as the control shows ({pc(c[m])} percent) | " + " | ".join(pc(ok[q][shown[q]]) for q in Q) + f" | {pc((ap == yF)[c])} on the control's | " + " | ".join(map(fmt, r)) + " |")
    say("\n## Sets no arm heard: exact keys by the first labels, each reader as read\n")
    say("| set | n | control | SF | AP | HL | HL minus SF | HL minus control |\n|---|---:|---:|---:|---:|---:|---|---|")
    for k, title in (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN")):
        y = np.asarray(X.outside(k)[1]); g = {q: sc(q, k).argmax(1) == y for q in Q}
        say(f"| {title} | {len(y)} | " + " | ".join(pc(g[q]) for q in Q) + f" | {fmt(X.boot(g['HL'], g['SF']))} | {fmt(X.boot(g['HL'], g['EC']))} |")
    v = "HARMS" if verdict[2] < 0 else "NOT SHOWN" if verdict[1] <= 0 else "LABELS ARE THE ROAD" if verdict[0] >= ROAD else "LABELS HELP A LITTLE"
    say(f"\n**Verdict by the plan: {v}** (half B, exact key, every song, HL minus SF {fmt(verdict)}).")
    print("\n".join(lines))
    if not stand_in: open(os.path.join(kt.HERE, "x59_true_labels_results.md"), "w").write("\n".join(lines) + "\n")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    if a and a[0] == "train" and len(a) > 1 and a[1] in SEEDS2: main_train(a[1], opt("--threads", 1))
    elif a and a[0] == "read": main_read(opt("--jobs", 2))
    elif a and a[0] == "tables": main_tables()
    elif a and a[0] == "dry": main_tables(stand_in="AP")
    else: print(__doc__)
