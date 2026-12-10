#!/usr/bin/env python3
"""Key trial X40: songs put together from recorded parts, in the training batch. Evaluation only. No audio,
spectrograms or trained numbers are committed. Plan written before any training of this trial.

WHY. X37's made songs were synthesised; the model learned them (home note on held-out made songs 79.5 against the
control's 69.5) and read recordings no better. The gap may be the sound. Recorded parts whose pitch or key is known
exist under open licences: single instrument notes with their pitch named, and loops with a key their annotators
agree on. X40 builds training songs from those (kt_x40_parts.py):
    NOTE SONGS  X37's made songs, family for family, replayed by recorded instruments (NSynth) over a recorded drum
                loop: the same notes and the same home, only the sound changed.          1,400
    LOOP MIXES  a key-named Freesound loop moved to a new home, repeated, over a drum loop, half the time with a
                second key-named loop moved to the same home.                             1,400
The 545 keyed loops are already among the training recordings, one clip each; what is new is the mixing.

THE GROUPS. X34's round-1 recipe throughout; the same four seeds.
    CONTROL  C0..C3  a batch of 10 human-labelled and 22 teacher-labelled (X34's students, in the cache)
    MADE     M0..M3  10 human-labelled, 6 made songs, 16 teacher-labelled (X37's, in the cache)
    PARTS    R0..R3  10 human-labelled, 6 from the 2,800 above, 16 teacher-labelled (trained here)
EC, EM and ER are each group's four read together, with the group's own lean as in X37.

THE MEASURE, fixed here: X39's. Home note right on the 1,836 dance clips (GiantSteps Key 604 and F's 1,232
electronic songs), ER minus EC, 95 percent interval of a paired bootstrap over clips (10,000 draws): HELPS if the
interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: ER minus EM on the same clips (the same dose, the sound changed); exact key and
major-or-minor; the producer's 76 electronic tracks; GiantSteps+; the clips that are not dance; the kinds of
mistake on the dance clips.

WHAT FOLLOWS. HELPS: recorded parts are worth having in number, which is the case for licensing a large pool of
key-named parts, and the two kinds are then tried apart. NOT SHOWN: open recorded parts, used this way, do not move
the key; a licensed pool would have to be argued on other grounds.

  python kt_x40_parts.py make --n 1400 --jobs 2
  python kt_x40.py train <400|1|2|3> [--threads 1]   -> $DECKIE_KT_CACHE/x40_<seed>.pt, .json
  python kt_x40.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x40_read.npz   (after kt_x38.py read)
  python kt_x40.py tables                            -> x40_recorded_parts_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE
PER_BATCH, POOL = 6, 1400
def pt(seed): return os.path.join(CACHE, f"x40_{seed}")

def main_train(seed, threads):
    """kt_x37.main_train with the pool of recorded parts in the made songs' six places."""
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37, kt_x40_parts as Q
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    parts = Q.load(POOL); assert len(parts) == 2 * POOL, len(parts)
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(parts) + t * minor(teach)) / C.BATCH
    print(f"[seed {seed}] a batch: {h} human-labelled of {H}, {m} of {len(parts)} from recorded parts ({100 * minor(parts):.1f} % minor), {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("parts", seed, threads, [tr_real, parts, teach], [h, m, t], pt(seed), {"human_per_batch": h, "parts_per_batch": m, "teacher_per_batch": t, "parts": len(parts), "train_minor": tm})

# ------------------------------------------------------------------------------------------------ reading
def _read(seed):
    """one R model as shipped, raw log-probabilities without a lean: validation, the sets, F and X38's tracks."""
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
            print("R", seed, "read", flush=True)
            for k, v in out.items(): res[f"R{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x40_read.npz"), **res)

# ------------------------------------------------------------------------------------------------ tables
def main_tables():
    import kt_x35 as X35, kt_x37 as X37, kt_x38 as X38, kt_x39 as X39
    R = np.load(os.path.join(CACHE, "x40_read.npz")); R38 = np.load(os.path.join(CACHE, "x38_read.npz"))
    P, leans = X37.readers(); sets = [s for s, _ in X.SETS]
    tm = json.load(open(pt(X.ORDER[0]) + ".json"))["train_minor"]; sh = X.share(); lr = float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    def top(a, lean): a = a.copy(); a[:, 12:] += lean; return a.argmax(1)
    ens = lambda grp, k, src: X.lsm(np.mean([src[f"{grp}{s}/{k}"] for s in X.ORDER], axis=0))
    P["ER"] = {k: top(ens("R", k, R), lr) for k in sets + ["F", "tracks"]}
    P["EC"]["tracks"] = top(ens("C", "tracks", R38), leans["C"]); P["EM"]["tracks"] = top(ens("M", "tracks", R38), leans["M"])
    Y = {s: X.outside(s)[1] for s in sets}; F = X35.have(); Y["F"] = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F])
    T = X38.tracks(); Y["tracks"] = np.array([r["key"] for r in T]); te = np.array([r["kind"] == "electronic" for r in T])
    G = {"dance, GiantSteps Key and F electronic": [("gs", None), ("F", el)], "GiantSteps Key": [("gs", None)], "F electronic": [("F", el)],
         "the producer's electronic tracks": [("tracks", te)], "GiantSteps+": [("gsplus", None)], "not dance (MTG, GTZAN, the rest of F)": [("mtg", None), ("gtzan", None), ("F", ~el)]}
    cat = lambda d, parts: np.concatenate([d[s] if m is None else d[s][m] for s, m in parts])
    F3 = [("home note", lambda t, y: t % 12 == y % 12), ("exact key", lambda t, y: t == y), ("major or minor", lambda t, y: (t >= 12) == (y >= 12))]
    pc = lambda v: f"{100 * np.mean(v):.1f}"; lines = []; say = lines.append
    info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}
    say("# Key trial X40: results (written by kt_x40.py tables)\n")
    say(f"EC the control's four together, EM X37's four (6 synthesised made songs a batch), ER this trial's four (6 from recorded parts a batch). Leans on minor: control {leans['C']:.4f}, made {leans['M']:.4f}, parts {lr:.4f}. Parts group: validation exact and pass stopped at, by seed: " + "; ".join(f"{s}: {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']}" for s in X.ORDER) + ".\n")
    say("| clips | n | measure | EC | EM | ER | ER minus EC | interval | ER minus EM | interval |\n|---|---:|---|---:|---:|---:|---:|---|---:|---|")
    verdict = None
    for g, parts in G.items():
        y = cat(Y, parts)
        for nm, f in F3:
            c, m, r = (f(cat(P[q], parts), y) for q in ("EC", "EM", "ER")); d, lo, hi = X.boot(r, c); dm, lom, him = X.boot(r, m)
            if verdict is None: verdict = ("HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", d, lo, hi)
            say(f"| {g} | {len(y)} | {nm} | {pc(c)} | {pc(m)} | {pc(r)} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} | {dm:+.1f} | {lom:+.1f} to {him:+.1f} |")
    v, d, lo, hi = verdict
    say(f"\n**Verdict by the plan: {v}** (home note on the 1,836 dance clips, ER minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).\n")
    say("## Kinds of answer on the 1,836 dance clips, percent\n\n| reader | exact | parallel | relative | fifth | other | says minor |\n|---|---:|---:|---:|---:|---:|---:|")
    parts = G["dance, GiantSteps Key and F electronic"]; y = cat(Y, parts)
    for q in ("EC", "EM", "ER"):
        t = cat(P[q], parts); k = X39.kind(t, y); say(f"| {q} | " + " | ".join(pc(k == z) for z in ("exact", "parallel", "relative", "fifth", "other")) + f" | {pc(t >= 12)} |")
    open(os.path.join(kt.HERE, "x40_recorded_parts_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.ORDER: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
