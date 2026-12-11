#!/usr/bin/env python3
"""Key trial X51: is the key model short of labelled music? Evaluation only. No audio, spectrograms or trained
numbers are committed. Plan written before any training of this trial.

WHY. X37 to X49 changed what the model is taught from, how it starts and how it is read, and every recipe ends
where the control ends (club tracks: exact key 63 to 64 percent, home note 74 to 75). Two explanations fit: the
recipe is not the limit and the labelled music is, or neither is and the answer sheets are (on GiantSteps Key the
checked labels change or drop 214 of 604 clips). They ask for different work: more labelled open music, or better
answer sheets. A model that is short of labelled music gets worse when half of it is taken away.

THE GROUPS. X34's round-1 recipe, steps and batch unchanged (10 human-labelled and 22 teacher-labelled rows a
batch); only the pool a row is drawn from is cut. Seeds 400 and 1, each pair read together with its own lean.
    EC2  the control's seeds 400 and 1 (in the cache): 941 human-labelled, 6,862 teacher-labelled recordings
    HH   the human-labelled pool cut to half (a seeded random half of the rows), the teacher-labelled pool whole
    HT   the teacher-labelled pool cut to half (a seeded random half), the human-labelled pool whole
The teacher that labelled the teacher pool learned from every human label, so HH still leans on all of them at
one remove: HH understates what the human labels are worth. HT has no such caveat.

THE MEASURE, fixed here: exact key on every clip of MTG (1,270), GiantSteps Key (604), GTZAN (837) and F (4,659
fresh songs), 7,370 clips pooled; EC2 minus the cut group, 95 percent interval of a paired bootstrap over clips
(10,000 draws), for HH and for HT apart. SHORT OF THAT POOL if the interval is above zero; NOT SHOWN otherwise.
Also reported, deciding nothing: the home note; club tracks (MTG and GiantSteps Key); each set; validation.

WHAT FOLLOWS. Short of teacher-labelled music: more open recordings for the teacher to label is the next trial
(nothing but compute and open archives are needed). Short of human-labelled music: the case for finding or
licensing labelled open music. Neither shown: twice the music of the same kind is unlikely to be worth more than
half was, and the work goes to the answer sheets and to what the model is shown, not to how much.

  python kt_x51.py train <human|teacher> <400|1> [--threads 1]  -> $DECKIE_KT_CACHE/x51_<pool>_<seed>.pt, .json
  python kt_x51.py read [--jobs 4]                               -> $DECKIE_KT_CACHE/x51_read.npz
  python kt_x51.py tables                                        -> x51_half_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE
SEEDS2 = ("400", "1"); POOLS = ("human", "teacher"); HALF_SEED = 20261211

def pt(pool, seed): return os.path.join(CACHE, f"x51_{pool}_{seed}")
def half(rows, salt):
    keep = np.random.default_rng(HALF_SEED + salt).permutation(len(rows))[:len(rows) // 2]; return [rows[i] for i in sorted(keep)]

def main_train(pool, seed, threads):
    """kt_x34.main_train(1, seed) by kt_x37.train's loop, with one of the two pools cut to a seeded half."""
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP)))                                   # the control's 10, from the whole pool
    if pool == "human": tr_real = half(tr_real, 0)
    else: teach = half(teach, 1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + (C.BATCH - h) * minor(teach)) / C.BATCH
    print(f"[half {pool} seed {seed}] a batch: {h} human-labelled of {len(tr_real)}, {C.BATCH - h} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train(f"half {pool}", seed, threads, [tr_real, teach], [h, C.BATCH - h], pt(pool, seed), {"human_per_batch": h, "human": len(tr_real), "teacher": len(teach), "train_minor": tm})

def _read(job):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35
    pool, seed = job; torch.set_num_threads(1)
    m = C.Net(); m.load_state_dict(torch.load(pt(pool, seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat))
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name, _ in X.SETS:
        out[name] = np.array([one(np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return pool, seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 4)) as p:
        for pool, seed, out in p.imap_unordered(_read, [(q, s) for q in POOLS for s in SEEDS2]):
            print(pool, seed, "read", flush=True)
            for k, v in out.items(): res[f"{pool}{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x51_read.npz"), **res)

def main_tables():
    import kt_x35 as X35
    R = np.load(os.path.join(CACHE, "x51_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); sh = X.share()
    info = {(q, s): json.load(open(pt(q, s) + ".json")) for q in POOLS for s in SEEDS2}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in SEEDS2}
    def leaned(a, l): a = a.copy(); a[:, 12:] += l; return a
    lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    rd = {"c": lambda k: leaned(X.lsm(np.mean([(R37[f"C{s}/{k}"] if k == "F" else R34[f"r1_{s}/{k}"]) for s in SEEDS2], axis=0)), X.lean_of(1))}
    for q in POOLS: rd[q] = lambda k, q=q: leaned(X.lsm(np.mean([R[f"{q}{s}/{k}"] for s in SEEDS2], axis=0)), lean(info[(q, SEEDS2[0])]["train_minor"]))
    names = {"c": "EC2 (whole)", "human": "HH (half the human-labelled)", "teacher": "HT (half the teacher-labelled)"}
    F = X35.have(); el = np.array([s["style"] == "Electronic" for s in F]); D = {}
    for k in ("mtg", "gs", "gtzan", "gsplus", "F"):
        y = np.asarray(X.outside(k)[1]) if k != "F" else np.array([s["y"] for s in F]); D[k] = {**{q: f(k).argmax(1) for q, f in rd.items()}, "y": y}
    G = {"MTG, GiantSteps Key, GTZAN and F (the measure)": [("mtg", None), ("gs", None), ("gtzan", None), ("F", None)], "club tracks, MTG and GiantSteps Key": [("mtg", None), ("gs", None)],
         "MTG": [("mtg", None)], "GiantSteps Key": [("gs", None)], "GiantSteps+ (checked labels)": [("gsplus", None)], "GTZAN": [("gtzan", None)], "F electronic": [("F", el)], "the rest of F": [("F", ~el)]}
    cat = lambda f, parts: np.concatenate([D[s][f] if m is None else D[s][f][m] for s, m in parts]); pc = lambda v: f"{100 * np.mean(v):.1f}"; lines = []; say = lines.append
    say("# Key trial X51: results (written by kt_x51.py tables)\n")
    say("| group | seed | human-labelled | teacher-labelled | validation exact | stopped at pass |\n|---|---|---:|---:|---:|---:|")
    for s in SEEDS2: say(f"| control | {s} | 941 | 6862 | {100 * ci[s]['validation_exact']:.1f} | {ci[s]['stopped_at_pass']} |")
    for q in POOLS:
        for s in SEEDS2: i = info[(q, s)]; say(f"| {names[q]} | {s} | {i['human']} | {i['teacher']} | {100 * i['validation_exact']:.1f} | {i['stopped_at_pass']} |")
    say(""); verdicts = []
    for what, ok in (("exact key", lambda a, y: a == y), ("home note", lambda a, y: a % 12 == y % 12)):
        say(f"## {what.capitalize()}, every clip, percent right\n")
        say("| clips | n | EC2 | HH | EC2 minus HH | interval | HT | EC2 minus HT | interval |\n|---|---:|---:|---:|---:|---|---:|---:|---|")
        for g, parts in G.items():
            y = cat("y", parts); c = ok(cat("c", parts), y); row = f"| {g} | {len(y)} | {pc(c)} |"
            for q in POOLS:
                o = ok(cat(q, parts), y); d = X.boot(c, o); row += f" {pc(o)} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} |"
                if what == "exact key" and "the measure" in g: verdicts.append((q, d))
            say(row)
        say("")
    for q, d in verdicts:
        v = "SHORT OF THAT POOL" if d[1] > 0 else "NOT SHOWN"
        say(f"**Verdict by the plan, {names[q]}: {v}** (exact key on the 7,370 clips, EC2 minus the cut group {d[0]:+.1f}, interval {d[1]:+.1f} to {d[2]:+.1f}).\n")
    open(os.path.join(kt.HERE, "x51_half_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in POOLS and a[3:4] and a[3] in SEEDS2: main_train(a[2], a[3], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
