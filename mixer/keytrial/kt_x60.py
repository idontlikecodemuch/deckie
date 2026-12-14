#!/usr/bin/env python3
"""Key trial X60: is the key model too small? The same recipe with a model twice as wide. A diagnostic.
Evaluation only: the models trained here are never shipped and never published, and no audio, spectrograms or
trained numbers are committed. Plan written before any training of this trial.

WHY. Every trial since X34 changed what the model learns from, who labels it, how it starts or how it is read, and
all end within a point or two of the control: more music (X51, X54, X55), other teachers (X58), made music (X37 to
X40), other starts (X41 to X44), other readings (X45 to X49). One thing has never been varied: the model itself.
It has 12 feature maps in its first block, doubling to 96, some 236,000 numbers. If it is too small to hold what
the music it already hears could teach it, no music and no teacher will show a gain, which is what has been seen.

THE TEST. X34's round-1 recipe, to the row: the same human-labelled and teacher-labelled pools, batch, passes,
schedule, validation and stopping rule; only kt_cnn.Net's width is 24 in place of 12 (24 feature maps doubling to
192, some 800,000 numbers; the last two layers keep their sizes). Seeds 400 and 1, read together with their own
lean and temperature; the control is EC's same two seeds (X34's round 1), as in X51. A wider model takes about
2.3 times as long to train and to read; nothing else differs.

THE MEASURE, fixed here, X51's: exact key on the 7,370 clips of MTG (1,270), GiantSteps Key (604), GTZAN (837)
and F (4,659), by the first labels, every clip; the wide model minus the control, 95 percent interval of a paired
bootstrap over clips (10,000 draws). HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: the home note; each set apart and the club sets together; of the keys shown, at
as many keys as the control shows; validation exact and the pass each training stopped at.

WHAT FOLLOWS. HELPS: the model's size is part of the limit; the next steps are a wider model with the music of X55
(which may ship), and the cost of a larger file and a slower read on the device, which is the owner's to weigh.
NOT SHOWN or HARMS: twice the width holds nothing more; with the music, the teachers and the size ruled out, what
is left is what the model is shown (the spectrogram) and the answer sheets themselves.

  python kt_x60.py train <400|1> [--threads 1]   -> $DECKIE_KT_CACHE/x60_W_<seed>.pt, .json (about 7.5 hours each)
  python kt_x60.py read [--jobs 2]               -> $DECKIE_KT_CACHE/x60_read.npz
  python kt_x60.py tables                        -> x60_wider_model_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; SEEDS2 = ("400", "1"); WIDE = 24
def pt(seed): return os.path.join(CACHE, f"x60_W_{seed}")
def shapes(c): return [(c, 1, 5, 5), (c, c, 3, 3), (2 * c, c, 3, 3), (2 * c, 2 * c, 3, 3), (4 * c, 2 * c, 3, 3), (4 * c, 4 * c, 3, 3), (8 * c, 4 * c, 3, 3), (8 * c, 8 * c, 3, 3), (48, 8 * c, 1, 15), (24, 48, 1, 1)]

def wide():
    """kt_cnn.Net is built at WIDE wherever it is built from here on (the shared trainer builds it by name)."""
    import kt_cnn as C
    if not getattr(C.Net, "x60", False):
        base = C.Net
        class Wide(base):
            x60 = True
            def __init__(self): super().__init__(c=WIDE)
        C.Net = Wide
    return C

def main_train(seed, threads):
    import kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    C = wide(); tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); t = C.BATCH - h
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + t * minor(teach)) / C.BATCH
    print(f"[W seed {seed}] width {WIDE}; a batch: {h} human-labelled of {H}, {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("W", seed, threads, [tr_real, teach], [h, t], pt(seed), {"width": WIDE, "human_per_batch": h, "teacher_per_batch": t, "train_minor": tm})

def _read(seed):
    import torch, kt_x4 as X4, kt_x35 as X35
    C = wide(); X4.SHAPES = shapes(WIDE); torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); ld = lambda d, i: np.load(os.path.join(CACHE, d, i + ".npz"))["L"]
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name in ("gs", "mtg", "gtzan"): out[name] = np.array([one(ld("x7_gtzan" if name == "gtzan" else "feat", str(i))) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 2)) as p:
        for seed, out in p.imap_unordered(_read, list(SEEDS2)):
            print("W", seed, "read", flush=True)
            for k, v in out.items(): res[f"W{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x60_read.npz"), **res)

def main_tables(dry=False):
    """dry: this code run before any training, with the control's seeds 2 and 3 in the wide model's place; writes nothing."""
    import kt_x4 as X4, kt_x35 as X35, kt_x45 as X45
    R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); R = None if dry else np.load(os.path.join(CACHE, "x60_read.npz"))
    sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh); F = X35.have(); lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    info = {s: json.load(open((X.pt(1, s) if dry else pt(s)) + ".json")) for s in SEEDS2}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in SEEDS2}
    leans = {"EC": X.lean_of(1), "W": X.lean_of(1) if dry else lean(info[SEEDS2[0]]["train_minor"])}
    def ctl(k, s): return R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]
    def raw(q, k, s): return ctl(k, s) if q == "EC" else ctl(k, {"400": "2", "1": "3"}[s]) if dry else R[f"W{s}/{k}"]
    def sc(q, k): a = X.lsm(np.mean([raw(q, k, s) for s in SEEDS2], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(sc(q, "va"), yv, wts) for q in leans}; pc = lambda v: f"{100 * np.mean(v):.1f}"; fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"; lines = []; say = lines.append
    sets = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"), ("F", "F"))
    y = {k: np.array([s["y"] for s in F]) if k == "F" else np.asarray(X.outside(k)[1]) for k, _ in sets}
    Y = np.concatenate([y[k] for k, _ in sets]); which = np.concatenate([[k] * len(y[k]) for k, _ in sets])
    pr = {q: np.concatenate([np.exp(X.lsm(sc(q, k) / T[q])) for k, _ in sets]) for q in leans}; a = {q: pr[q].argmax(1) for q in leans}; top = {q: pr[q].max(1) for q in leans}
    say("# Key trial X60: results (written by kt_x60.py tables)\n")
    say(f"Width {WIDE} against the control's 12; seeds 400 and 1 of each, read together. Validation exact and the pass each training stopped at: "
        + "; ".join(f"seed {s}: the wide model {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']}, the control {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']}" for s in SEEDS2)
        + f". Leans on minor: the control {leans['EC']:.4f}, the wide model {leans['W']:.4f}.\n")
    say("| clips | measure | control | wide model | wide minus control |\n|---|---|---:|---:|---|"); verdict = None
    groups = [("all four sets", np.ones(len(Y), bool))] + [(title, which == k) for k, title in sets] + [("the club sets (MTG and GiantSteps Key)", (which == "mtg") | (which == "gs"))]
    for name, m in groups:
        for mname, ok in (("exact key, every clip", {q: a[q] == Y for q in leans}), ("home note, every clip", {q: a[q] % 12 == Y % 12 for q in leans})):
            d = X.boot(ok["W"][m], ok["EC"][m]); say(f"| {name} ({int(m.sum())}) | {mname} | {pc(ok['EC'][m])} | {pc(ok['W'][m])} | {fmt(d)} |")
            if name == "all four sets" and mname.startswith("exact"): verdict = d
        ok = {q: a[q] == Y for q in leans}; c = (top["EC"] >= 0.5) & m; idx = np.where(m)[0]; s = np.zeros(len(m), bool); s[idx[np.argsort(-top["W"][idx], kind="stable")[:int(c.sum())]]] = True
        r = X45.boot_ratio((ok["W"] & s)[m].astype(float), s[m].astype(float), (ok["EC"] & c)[m].astype(float), c[m].astype(float))
        say(f"| {name} ({int(m.sum())}) | of the keys shown, as many as the control shows ({pc(c[m])} percent) | {pc(ok['EC'][c])} | {pc(ok['W'][s])} | {fmt(r)} |")
    v = "HELPS" if verdict[1] > 0 else "HARMS" if verdict[2] < 0 else "NOT SHOWN"
    say(f"\n**Verdict by the plan: {v}** (exact key, the {len(Y)} clips, the wide model minus the control {fmt(verdict)}).")
    print("\n".join(lines))
    if not dry: open(os.path.join(kt.HERE, "x60_wider_model_results.md"), "w").write("\n".join(lines) + "\n")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    if a and a[0] == "train" and len(a) > 1 and a[1] in SEEDS2: main_train(a[1], opt("--threads", 1))
    elif a and a[0] == "read": main_read(opt("--jobs", 2))
    elif a and a[0] == "tables": main_tables()
    elif a and a[0] == "dry": main_tables(dry=True)
    else: print(__doc__)
