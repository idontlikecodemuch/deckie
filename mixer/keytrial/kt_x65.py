#!/usr/bin/env python3
"""Key trial X65: teaching the model on off-pitch audio. The same recipe with half of its training clips moved by
part of a semitone. A diagnostic. Evaluation only: the models trained here are never shipped and never published,
and no audio, spectrograms or trained numbers are committed. Plan written before any training of this trial.

WHY. X64 found that songs away from concert pitch are read badly (30 cents or more off: 41.8 percent against
about 69 at concert pitch) and that moving the grid to the song's tuning mends only part of it (46.4). The model
has never been taught on such audio: its training shifts are whole semitones of recordings that are nearly all
at concert pitch. The spectrogram has two bins to the semitone, so a clip moved by part of a bin can be made
from the clip itself, by mixing each bin with its neighbour. A check before this plan, on the 83 development
clips 20 cents or more off that have both a tuned and a plain spectrogram on disk: the tuned one mixed this way
by the clip's own offset matches the plain one closely (correlation 0.994, against 0.935 unmoved and 0.853 moved
the wrong way), so the mixing imitates real detuning.

THE TEST. X34's round-1 recipe, to the row: the same pools, batch, passes, schedule, validation, stopping rule
and model. One thing changes: each training clip, after its whole-semitone shift, is with probability SHARE
moved by an amount drawn evenly from -MAXBIN to +MAXBIN bins (40 cents either way), its label unchanged. The
draws come from their own generator, so the trainer's own choices (clips, windows, whole shifts) are the
control's. Validation and every reading are untouched. All four seeds, read together with their own lean and
temperature; the control is EC, X34's four round-1 students. (A training that restarts from its checkpoint
begins the detuning draws afresh; nothing else differs from an unbroken run.)

THE MEASURE, fixed here, X51's, X60's and X61's: exact key on the 7,370 clips of MTG (1,270), GiantSteps Key
(604), GTZAN (837) and F (4,659), by the first labels, every clip, read plain (no tuning step); the new models
minus the control, 95 percent interval of a paired bootstrap over clips (10,000 draws). HELPS if the interval is
above zero, HARMS if below, NOT SHOWN otherwise. Also reported, deciding nothing: the home note; each set apart;
of the keys shown, at as many keys as the control shows; F by the song's offset from concert pitch (X64's
estimates), plain and with X64's rule, for both readers.

WHAT FOLLOWS. HELPS: the change costs nothing on the device and joins the recipe for the next training on
allowed music. NOT SHOWN with the off-pitch songs better: it stays a candidate beside X64's rule. HARMS: the
model needs its sharp grid and X64's rule is the way.

  python kt_x65.py train <400|1|2|3> [--threads 1]   -> $DECKIE_KT_CACHE/x65_T_<seed>.pt, .json (about 3 hours each)
  python kt_x65.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x65_read.npz
  python kt_x65.py tables                            -> x65_detuned_training_results.md
  python kt_x65.py selftest                          the mixing, on made numbers
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; SEEDS = X.ORDER; SHARE = 0.5; MAXBIN = 0.8
def pt(seed): return os.path.join(CACHE, f"x65_T_{seed}")

def moved(L, a0, nb, f):
    """Columns a0..a0+nb of L as they would be had the clip sounded f bins higher (f in -1..1): each bin mixed
    with its neighbour below (f > 0) or above (f < 0); the edge column repeats where the neighbour is off the end."""
    a = abs(f); sg = 1 if f > 0 else -1; j = np.arange(a0, a0 + nb); n = np.clip(j - sg, 0, L.shape[1] - 1)
    return ((1 - a) * L[:, j] + a * L[:, n]).astype(L.dtype)

def detuned(seed):
    """kt_cnn.crop moves SHARE of the clips it crops for training by part of a bin. Readings and validation run
    without gradients and are left alone."""
    import torch, kt_cnn as C
    if not getattr(C.crop, "x65", False):
        base = C.crop; rng = np.random.default_rng(6500 + SEEDS.index(seed))
        def crop(L, shift=0):
            if not torch.is_grad_enabled() or rng.random() >= SHARE: return base(L, shift)
            return moved(L, C.BASE - 2 * shift, C.NB_MODEL, float(rng.uniform(-MAXBIN, MAXBIN)))
        crop.x65 = True; C.crop = crop
    return C

def main_train(seed, threads):
    import kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    C = detuned(seed); tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); t = C.BATCH - h
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + t * minor(teach)) / C.BATCH
    print(f"[T seed {seed}] {SHARE} of clips moved by up to {MAXBIN} bins; a batch: {h} human-labelled of {H}, {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("T", seed, threads, [tr_real, teach], [h, t], pt(seed), {"share": SHARE, "maxbin": MAXBIN, "human_per_batch": h, "teacher_per_batch": t, "train_minor": tm})

def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35, kt_x64 as K64
    torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); ld = lambda d, i: np.load(os.path.join(CACHE, d, i + ".npz"))["L"]
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()]),
           "Ft": np.array([one(np.load(os.path.join(K64.OUT, str(s["id"]) + ".npz"))["L"]) for s in X35.have()])}
    for name in ("gs", "mtg", "gtzan"): out[name] = np.array([one(ld("x7_gtzan" if name == "gtzan" else "feat", str(i))) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, len(SEEDS))) as p:
        for seed, out in p.imap_unordered(_read, list(SEEDS)):
            print("T", seed, "read", flush=True)
            for k, v in out.items(): res[f"T{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x65_read.npz"), **res)

def main_tables():
    import kt_x4 as X4, kt_x35 as X35, kt_x45 as X45, kt_x64 as K64
    R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); R = np.load(os.path.join(CACHE, "x65_read.npz")); Z = np.load(os.path.join(CACHE, "x64_read.npz"))
    sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh); F = X35.have(); lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    info = {s: json.load(open(pt(s) + ".json")) for s in SEEDS}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in SEEDS}
    leans = {"EC": X.lean_of(1), "T": lean(info[SEEDS[0]]["train_minor"])}
    def raw(q, k, s): return (R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]) if q == "EC" else R[f"T{s}/{k}"]
    def sc(q, k): a = X.lsm(np.mean([raw(q, k, s) for s in SEEDS], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(sc(q, "va"), yv, wts) for q in leans}; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"; lines = []; say = lines.append
    sets = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"), ("F", "F"))
    y = {k: np.array([s["y"] for s in F]) if k == "F" else np.asarray(X.outside(k)[1]) for k, _ in sets}
    Y = np.concatenate([y[k] for k, _ in sets]); which = np.concatenate([[k] * len(y[k]) for k, _ in sets])
    pr = {q: np.concatenate([np.exp(X.lsm(sc(q, k) / T[q])) for k, _ in sets]) for q in leans}; a = {q: pr[q].argmax(1) for q in leans}; top = {q: pr[q].max(1) for q in leans}
    say("# Key trial X65: results (written by kt_x65.py tables)\n")
    say(f"{SHARE} of the training clips moved by up to {MAXBIN} bins ({int(round(50 * MAXBIN))} cents) either way; four seeds of each, read together, plain. Validation exact and the pass each training stopped at: "
        + "; ".join(f"seed {s}: taught off pitch {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']}, the control {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']}" for s in SEEDS)
        + f". Leans on minor: the control {leans['EC']:.4f}, taught off pitch {leans['T']:.4f}.\n")
    say("| clips | measure | control | taught off pitch | taught off pitch minus control |\n|---|---|---:|---:|---|"); verdict = None
    groups = [("all four sets", np.ones(len(Y), bool))] + [(title, which == k) for k, title in sets] + [("the club sets (MTG and GiantSteps Key)", (which == "mtg") | (which == "gs"))]
    for name, m in groups:
        for mname, ok in (("exact key, every clip", {q: a[q] == Y for q in leans}), ("home note, every clip", {q: a[q] % 12 == Y % 12 for q in leans})):
            d = X.boot(ok["T"][m], ok["EC"][m]); say(f"| {name} ({int(m.sum())}) | {mname} | {pc(ok['EC'][m])} | {pc(ok['T'][m])} | {fmt(d)} |")
            if name == "all four sets" and mname.startswith("exact"): verdict = d
        ok = {q: a[q] == Y for q in leans}; c = (top["EC"] >= 0.5) & m; idx = np.where(m)[0]; s = np.zeros(len(m), bool); s[idx[np.argsort(-top["T"][idx], kind="stable")[:int(c.sum())]]] = True
        r = X45.boot_ratio((ok["T"] & s)[m].astype(float), s[m].astype(float), (ok["EC"] & c)[m].astype(float), c[m].astype(float))
        say(f"| {name} ({int(m.sum())}) | of the keys shown, as many as the control shows ({pc(c[m])} percent) | {pc(ok['EC'][c])} | {pc(ok['T'][s])} | {fmt(r)} |")
    # F by the song's offset from concert pitch, plain and with X64's rule (tuned grid where the estimate is concentrated)
    ids = [str(s["id"]) for s in F]; D = np.array([Z["D" + i] for i in ids]); d, r = np.abs(D[:, 0]) * 100, D[:, 1]; yF = y["F"]; ln = np.zeros(24)
    def key(q, tuned):
        ln[:] = 0; ln[12:] = leans[q]
        if not tuned: return sc(q, "F").argmax(1)
        return (X.lsm(np.array([Z["W" + i].mean(0) for i in ids])) + ln).argmax(1) if q == "EC" else (X.lsm(np.mean([R[f"T{s}/Ft"] for s in SEEDS], axis=0)) + ln).argmax(1)
    K = {(q, t): key(q, t) for q in leans for t in (False, True)}; rule = {q: np.where(r >= K64.CONC, K[(q, True)], K[(q, False)]) for q in leans}
    say("\n| F, offset from concert pitch, cents | songs | control, plain | taught off pitch, plain | minus control | control, X64's rule | taught off pitch, X64's rule |\n|---|---:|---:|---:|---|---:|---:|")
    for lo, hi in ((0, 51), (0, 5), (5, 10), (10, 20), (20, 30), (30, 51)):
        m = (d >= lo) & (d < hi); e, t = K[("EC", False)][m] == yF[m], K[("T", False)][m] == yF[m]
        say(f"| {'all' if (lo, hi) == (0, 51) else f'{lo} to {hi}'} | {int(m.sum())} | {pc(e)} | {pc(t)} | {fmt(X.boot(t, e))} | {pc(rule['EC'][m] == yF[m])} | {pc(rule['T'][m] == yF[m])} |")
    v = "HELPS" if verdict[1] > 0 else "HARMS" if verdict[2] < 0 else "NOT SHOWN"
    say(f"\n**Verdict by the plan: {v}** (exact key, the {len(Y)} clips, taught off pitch minus the control {fmt(verdict)}).")
    print("\n".join(lines)); open(os.path.join(kt.HERE, "x65_detuned_training_results.md"), "w").write("\n".join(lines) + "\n")

def selftest():
    import torch, kt_cnn as C
    L = np.arange(5 * C.NB_ALL if hasattr(C, "NB_ALL") else 5 * 148, dtype=np.float32).reshape(5, -1); nb = C.NB_MODEL; base = C.crop
    assert np.allclose(moved(L, 14, nb, 1e-9), base(L, 0), atol=1e-4)                      # no move: the plain crop
    assert np.allclose(moved(L, 14, nb, 1.0), L[:, 13:13 + nb]) and np.allclose(moved(L, 14, nb, -1.0), L[:, 15:15 + nb])   # a whole bin up or down
    assert np.allclose(moved(L, 14, nb, 0.5), 0.5 * (L[:, 14:14 + nb] + L[:, 13:13 + nb]))
    e = moved(L, 0, nb, 0.5); assert np.allclose(e[:, 0], L[:, 0]) and e.shape == (5, nb)   # the edge repeats
    e = moved(L, L.shape[1] - nb, nb, -0.5); assert np.allclose(e[:, -1], L[:, -1])
    Cc = detuned(SEEDS[0]); n = 0
    with torch.no_grad():
        for _ in range(50): assert np.array_equal(Cc.crop(L, 3), base(L, 3))               # readings and validation untouched
    for _ in range(400): n += not np.array_equal(Cc.crop(L, 3), base(L, 3))
    assert 150 < n < 250, n                                                                # about half the training clips moved
    assert Cc.crop(L, 7).shape == (5, nb) and Cc.crop(L, -4).shape == (5, nb)
    print("selftest passed")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    if a and a[0] == "train" and len(a) > 1 and a[1] in SEEDS: main_train(a[1], opt("--threads", 1))
    elif a and a[0] == "read": main_read(opt("--jobs", 4))
    elif a and a[0] == "tables": main_tables()
    elif a and a[0] == "selftest": selftest()
    else: print(__doc__)
