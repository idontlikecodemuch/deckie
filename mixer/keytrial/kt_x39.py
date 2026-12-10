#!/usr/bin/env python3
"""Key trial X39: twice the made songs, judged on dance music only. Evaluation only. No audio, spectrograms or
trained numbers are committed. Plan written before any training of this trial.

WHY. X37 put six made songs in every batch and was judged on all music: not shown (home note, pooled 2,711 clips,
-0.1, -0.8 to +0.6). Looked at afterwards on dance music alone (a split the plan did not name), every figure
leaned up, and nothing moved on the rest:

    dance, 1,836 clips (GiantSteps Key 604 and F's 1,232 electronic songs), EM minus EC:
        home note +0.5 (-0.3 to +1.4), exact key +0.9 (+0.0 to +1.9), major or minor +0.6 (-0.3 to +1.5)
    not dance, 5,534 clips (MTG, GTZAN, the rest of F): home note 0.0 (-0.5 to +0.5), exact key +0.1

A split chosen after the result proves nothing. If the made songs do help on dance music, more of them should help
more. That is this trial.

THE GROUPS. X34's round-1 recipe throughout; the same four seeds; the same 1,400 made songs as X37 (kt_x37_made).
    CONTROL  C0..C3  a batch of 10 human-labelled and 22 teacher-labelled (X34's students, in the cache)
    MADE     M0..M3  10 human-labelled, 6 made, 16 teacher-labelled (X37's, in the cache)
    DOUBLE   D0..D3  10 human-labelled, 12 made, 10 teacher-labelled (trained here)
EC, EM and ED are each group's four read together, with the group's own lean as in X37.

THE MEASURE, fixed here. Home note right on the 1,836 dance clips, ED minus EC, 95 percent interval of a paired
bootstrap over clips (10,000 draws): HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
These clips were looked at for X37, so EM's figures on them are not news; ED's trainings are.
Also reported, deciding nothing: exact key and major-or-minor on the same clips; whether the three groups stand in
the order of their dose (EC, EM, ED); the 76 electronic tracks of X38's producer, which no made-song model was
chosen on; the 5,534 clips that are not dance (does the larger dose cost anything there); GiantSteps+; the kinds
of mistake (relative, fifth, parallel, other) on the dance clips.

WHAT FOLLOWS. HELPS: made songs are worth making closer to club music and in larger number, and the result is
checked on dance songs nothing has read. NOT SHOWN with ED no higher than EM: the lean in X37 was chance, and made
songs are set aside. HARMS: set aside.

  python kt_x39.py train <400|1|2|3> [--threads 1]   -> $DECKIE_KT_CACHE/x39_<seed>.pt, .json
  python kt_x39.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x39_read.npz   (after kt_x38.py read)
  python kt_x39.py tables                            -> x39_double_dose_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE
MADE_PER_BATCH = 12
def pt(seed): return os.path.join(CACHE, f"x39_{seed}")

def main_train(seed, threads):
    """kt_x37.main_train with twelve made songs a batch in place of six."""
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37, kt_x37_made as G
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    made = G.load(n=X37.FAMILIES); assert len(made) == 2 * X37.FAMILIES, len(made)
    for r in made: r["L"] = r["L"].astype(np.float16)
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = MADE_PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(made) + t * minor(teach)) / C.BATCH
    print(f"[seed {seed}] a batch: {h} human-labelled of {H}, {m} made of {len(made)}, {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("double", seed, threads, [tr_real, made, teach], [h, m, t], pt(seed), {"human_per_batch": h, "made_per_batch": m, "teacher_per_batch": t, "made_songs": len(made), "train_minor": tm})

# ------------------------------------------------------------------------------------------------ reading
def _read(seed):
    """one D model as shipped, raw log-probabilities without a lean: validation, the sets, F and X38's tracks."""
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
            print("D", seed, "read", flush=True)
            for k, v in out.items(): res[f"D{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x39_read.npz"), **res)

# ------------------------------------------------------------------------------------------------ tables
def kind(t, y):
    """each answer against its label: exact, parallel (home right, major for minor), relative, fifth, other."""
    k = np.full(len(y), "other", dtype=object); tp, yp, tm, ym = t % 12, y % 12, t >= 12, y >= 12
    k[(tp == yp) & (tm != ym)] = "parallel"
    k[(ym & ~tm & (tp == (yp + 3) % 12)) | (~ym & tm & (tp == (yp + 9) % 12))] = "relative"
    k[(tm == ym) & ((tp == (yp + 7) % 12) | (tp == (yp + 5) % 12))] = "fifth"
    k[t == y] = "exact"; return k

def main_tables():
    import kt_x35 as X35, kt_x37 as X37, kt_x38 as X38
    R = np.load(os.path.join(CACHE, "x39_read.npz")); R38 = np.load(os.path.join(CACHE, "x38_read.npz"))
    P, leans = X37.readers(); sets = [s for s, _ in X.SETS]
    tm = json.load(open(pt(X.ORDER[0]) + ".json"))["train_minor"]; sh = X.share(); ld = float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    def top(a, lean): a = a.copy(); a[:, 12:] += lean; return a.argmax(1)
    ens = lambda grp, k, src: X.lsm(np.mean([src[f"{grp}{s}/{k}"] for s in X.ORDER], axis=0))
    P["ED"] = {k: top(ens("D", k, R), ld) for k in sets + ["F", "tracks"]}
    P["EC"]["tracks"] = top(ens("C", "tracks", R38), leans["C"]); P["EM"]["tracks"] = top(ens("M", "tracks", R38), leans["M"])
    Y = {s: X.outside(s)[1] for s in sets}; F = X35.have(); Y["F"] = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F])
    T = X38.tracks(); Y["tracks"] = np.array([r["key"] for r in T]); te = np.array([r["kind"] == "electronic" for r in T])
    G = {"dance, GiantSteps Key and F electronic": [("gs", None), ("F", el)], "GiantSteps Key": [("gs", None)], "F electronic": [("F", el)],
         "the producer's electronic tracks": [("tracks", te)], "GiantSteps+": [("gsplus", None)], "not dance (MTG, GTZAN, the rest of F)": [("mtg", None), ("gtzan", None), ("F", ~el)]}
    cat = lambda d, parts: np.concatenate([d[s] if m is None else d[s][m] for s, m in parts])
    F3 = [("home note", lambda t, y: t % 12 == y % 12), ("exact key", lambda t, y: t == y), ("major or minor", lambda t, y: (t >= 12) == (y >= 12))]
    pc = lambda v: f"{100 * np.mean(v):.1f}"; lines = []; say = lines.append
    info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}
    say("# Key trial X39: results (written by kt_x39.py tables)\n")
    say(f"EC the control's four together, EM X37's four (6 made songs a batch), ED this trial's four (12 a batch). Leans on minor: control {leans['C']:.4f}, made {leans['M']:.4f}, double {ld:.4f}. Double group: validation exact and pass stopped at, by seed: " + "; ".join(f"{s}: {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']}" for s in X.ORDER) + ".\n")
    say("| clips | n | measure | EC | EM | ED | ED minus EC | interval | EM minus EC | interval |\n|---|---:|---|---:|---:|---:|---:|---|---:|---|")
    verdict = None
    for g, parts in G.items():
        y = cat(Y, parts)
        for nm, f in F3:
            c, m, d = (f(cat(P[r], parts), y) for r in ("EC", "EM", "ED")); dd, lo, hi = X.boot(d, c); dm, lom, him = X.boot(m, c)
            if verdict is None: verdict = ("HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", dd, lo, hi, np.mean(c), np.mean(m), np.mean(d))
            say(f"| {g} | {len(y)} | {nm} | {pc(c)} | {pc(m)} | {pc(d)} | {dd:+.1f} | {lo:+.1f} to {hi:+.1f} | {dm:+.1f} | {lom:+.1f} to {him:+.1f} |")
    v, dd, lo, hi, c, m, d = verdict; order = "in the order of the dose" if c < m < d else "not in the order of the dose"
    say(f"\n**Verdict by the plan: {v}** (home note on the 1,836 dance clips, ED minus EC {dd:+.1f}, interval {lo:+.1f} to {hi:+.1f}). The three groups stand {order}: EC {100 * c:.1f}, EM {100 * m:.1f}, ED {100 * d:.1f}.\n")
    say("## Kinds of answer on the 1,836 dance clips, percent\n\n| reader | exact | parallel | relative | fifth | other | says minor |\n|---|---:|---:|---:|---:|---:|---:|")
    parts = G["dance, GiantSteps Key and F electronic"]; y = cat(Y, parts)
    for r in ("EC", "EM", "ED"):
        t = cat(P[r], parts); k = kind(t, y); say(f"| {r} | " + " | ".join(pc(k == q) for q in ("exact", "parallel", "relative", "fifth", "other")) + f" | {pc(t >= 12)} |")
    say(f"\n{pc(y >= 12)} percent of these clips are labelled minor.")
    open(os.path.join(kt.HERE, "x39_double_dose_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.ORDER: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
