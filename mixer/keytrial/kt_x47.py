#!/usr/bin/env python3
"""Key trial X47: a second reader that does not hear the bass. Evaluation only. No audio, spectrograms or trained
numbers are committed. Plan written and committed before any training of this trial. (X44 is the three-stage
order, X45 the agreement rule, X46 the stack of what helped; this is the fourth of the four ideas of Dec 10, the
unexpected one of an independent read of every result.)

WHY. The readers of these trials share their mistakes. X45: of the key models' wrong home notes on club tracks,
any other key model has 93 to 96 percent wrong too and names the same wrong note on 85 to 90; even X42's note
models, which never heard a song or a key, 81.6 and 67.1. The signs point at the bass. X37, held-out made songs:
the home note right on 97 to 100 percent with the bass on the home note, 44 to 50 with the bass on the fifth (18
songs). X33: on the clips only Apple reads right, the strongest low note is the home note on 15 percent, and Apple
there hears the home note "from the upper parts when the bass and drums mislead". X22 gave the model more of the
bass and nothing moved. No trial has taken the bass away. The note models listen to the bass as well (half of
what they answer is the lowest note), which would be why they err with the key models.

THE READER. X34's round-1 recipe throughout (the recordings, the teacher's labels as they stand, batches, steps,
seeds, the choice of the best pass), with one change in training and in reading alike: the 45 lowest of the 126
bands the model reads, those centred under 200 Hz, are set to silence. B0..B3, read together as EB.
A caution, said now: a bass note's overtones lie above 200 Hz, so this reader still hears a bright bass; it loses
the fundamental and the kick drum's body. If nothing changes, that is the first thing to suspect.
THE CHECK, before any joining and with nothing fitted: on the 1,874 club clips (MTG 1,270, GiantSteps Key 604), of
EC's wrong home notes, the share EB has wrong too and the share where it names the same wrong note, beside X45's
figures above; and on X37's held-out made songs, the home note right by where the bass sits. EB is a different
ear if its shares are under the note models' (81.6 and 67.1); it is one more key model if they are 93 and 85 or
more. Either way the join below is computed and the verdict read from it.
THE JOIN. X41's: EC's scores with the lean, plus w times EB's (with its lean); w from 0, 0.25, 0.5, 1, 1.5, 2, 3
by the exact key on the 188 validation recordings, the smallest on a tie; one temperature for the joined reader
fitted there (X34's way).
THE MEASURE, fixed here (the owner's, as X45's). Club tracks, the 1,874 clips, original labels. EC shows a key by
the shipped rule (top probability at least 0.5, its own temperature); the joined reader shows the same number of
keys, its surest. Of the keys shown, the percent right (the exact key), joined minus EC, 95 percent interval of
a bootstrap over clips (10,000 draws, kt_x34's seed): HELPS if the interval is above zero, HARMS if below, NOT
SHOWN otherwise. With w chosen 0 the joined reader is EC and the verdict is NOT SHOWN.
Also reported, deciding nothing: Apple's key on the clips each reader shows; every clip, the exact key and the
home note, for EC, EB alone and the joined reader; MTG and GiantSteps Key apart, GiantSteps+ (checked labels), F's
electronic songs, GTZAN, the rest of F; the kinds of mistake on club tracks; and each reader's surest 70 percent
of clips, the percent right (the owner's product goal, set on Dec 10 before any training of this trial: 80 on
club tracks, in the form that ships).

WHAT TO EXPECT. EB alone a few points under EC on every clip (it has lost information). Its mistakes somewhat
different from EC's, more than another key model's, because the input differs and not only the training. A join
worth under 1.5 points on the measure; a clear HELPS would be a surprise, and so would a share of common mistakes
under 75 percent.
WHAT FOLLOWS. HELPS: a second ear is worth its reading cost and the cut is tuned (100 Hz, 400 Hz) on validation.
NOT SHOWN with mistakes as common as another key model's: the bass fundamental is not what the readers share.

  python kt_x47.py train <400|1|2|3> [--threads 1]   -> $DECKIE_KT_CACHE/x47_<seed>.pt, .json
  python kt_x47.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x47_read.npz
  python kt_x47.py tables                            -> x47_no_bass_results.md"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; CUT = 45; POWERS = (0, 0.25, 0.5, 1, 1.5, 2, 3); SHOW = 0.5
def pt(seed): return os.path.join(CACHE, f"x47_{seed}")
def cut(L126): x = np.array(L126, dtype=np.float32); x[:, :CUT] = 0; return x          # band 45 is centred on 201.7 Hz

def main_train(seed, threads):
    """kt_x34.main_train(1, seed) by kt_x37.train's loop, every spectrogram the model is given cut (training batches
    and the validation reading both go through kt_cnn.crop, which is wrapped here for this process)."""
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    crop = C.crop; C.crop = lambda L, shift=0: cut(crop(L, shift))
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows]))
    tm = (h * minor(tr_real) + (C.BATCH - h) * minor(teach)) / C.BATCH
    print(f"[seed {seed}] bands under {CUT} silent; a batch: {h} human-labelled of {H}, {C.BATCH - h} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("no-bass", seed, threads, [tr_real, teach], [h, C.BATCH - h], pt(seed), {"human_per_batch": h, "cut": CUT, "train_minor": tm})

def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35, kt_x37 as X37
    torch.set_num_threads(1)
    m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(cut(C.crop(L.astype(np.float32))), flat))
    import kt_x38 as X38
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()]),
           "made": np.array([one(r["L"]) for r in X37.held_rows()]), "tracks": np.array([one(r["L"]) for r in X38.tracks()])}      # the tracks are for X48 only
    for name, _ in X.SETS:
        out[name] = np.array([one(np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, len(X.ORDER))) as pool:
        for seed, out in pool.imap_unordered(_read, list(X.ORDER)):
            print("B", seed, "read", flush=True)
            for k, v in out.items(): res[f"B{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x47_read.npz"), **res)

def main_tables():
    import csv, kt_x4 as X4, kt_x35 as X35, kt_x37 as X37, kt_x39 as X39, kt_x45 as X45
    R = np.load(os.path.join(CACHE, "x47_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    sets = [s for s, _ in X.SETS]; sh = X.share(); lc = X.lean_of(1); info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in X.ORDER}
    tm = info[X.ORDER[0]]["train_minor"]; lb = float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    def leaned(a, l): a = a.copy(); a[:, 12:] += l; return a
    ec = lambda k: leaned(X.lsm(np.mean([(R37[f"C{s}/{k}"] if k in ("F", "made") else R34[f"r1_{s}/{k}"]) for s in X.ORDER], axis=0)), lc)
    eb = lambda k: leaned(X.lsm(np.mean([R[f"B{s}/{k}"] for s in X.ORDER], axis=0)), lb)
    va, yv = X.validation(); wts = X4.lean_weights(yv, sh); acc = {w: float(((ec("va") + w * eb("va")).argmax(1) == yv).mean()) for w in POWERS}; w = max(POWERS, key=lambda q: (acc[q], -q))
    Tc = X4.temperature(ec("va"), yv, wts); Tj = X4.temperature(ec("va") + w * eb("va"), yv, wts)
    F = X35.have(); el = np.array([s["style"] == "Electronic" for s in F]); ap = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x36_clips_fmak.tsv")), delimiter="\t")}
    def key(s): k = kt.key_of(s or ""); return -1 if k is None else k
    D = {}
    for k in sets + ["F"]:
        y, apple = (X.outside(k)[1:3] if k != "F" else (np.array([s["y"] for s in F]), np.array([key(ap.get(str(s["id"]))) for s in F])))
        D[k] = {"c": ec(k), "b": eb(k), "j": ec(k) + w * eb(k), "y": np.asarray(y), "apple": np.asarray(apple)}
    G = {"club tracks, MTG and GiantSteps Key (the measure)": [("mtg", None), ("gs", None)], "MTG": [("mtg", None)], "GiantSteps Key": [("gs", None)], "GiantSteps+ (checked labels)": [("gsplus", None)],
         "F electronic": [("F", el)], "GTZAN": [("gtzan", None)], "the rest of F": [("F", ~el)]}
    cat = lambda f, parts: np.concatenate([D[s][f] if m is None else D[s][f][m] for s, m in parts]); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"; lines = []; say = lines.append
    say("# Key trial X47: results (written by kt_x47.py tables)\n")
    say(f"EC the control's four together; EB this trial's four (the 45 bands under 200 Hz silent) together. Leans on minor: EC {lc:.4f}, EB {lb:.4f}.\n")
    say("| seed | control: validation exact, stopped at pass | no bass: validation exact, stopped at pass |\n|---|---|---|")
    for s in X.ORDER: say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']} |")
    say("\n## The check: does EB make EC's mistakes? (the home note, each reader's likeliest key)\n")
    say("| clips | n | EC right | EB right | at least one right | of EC's wrong: EB also wrong | EB names the very same wrong note | of EC's right: EB right |\n|---|---:|---:|---:|---:|---:|---:|---:|")
    for g, parts in G.items():
        c, b, y = cat("c", parts).argmax(1) % 12, cat("b", parts).argmax(1) % 12, cat("y", parts) % 12; ew = c != y
        say(f"| {g} | {len(y)} | {pc(~ew)} | {pc(b == y)} | {pc(~ew | (b == y))} | {pc(b[ew] != y[ew])} | {pc(b[ew] == c[ew])} | {pc(b[~ew] == y[~ew])} |")
    M = X37.held_rows(); ym = np.array([r["key"] for r in M]) % 12; cm, bm = ec("made").argmax(1) % 12, eb("made").argmax(1) % 12
    say("\nX37's held-out made songs, the home note right by where the bass sits:\n\n| bass | songs | EC | EB |\n|---|---:|---:|---:|")
    for where in ("chord", "home", "fifth"):
        m = np.array([r["meta"]["bass_where"] == where for r in M]); say(f"| on the {where}{'s' if where == 'chord' else ''} | {int(m.sum())} | {pc(cm[m] == ym[m])} | {pc(bm[m] == ym[m])} |")
    say(f"\n## The join\n\nThe power w, by exact key on the 188 validation recordings: " + ", ".join(f"{q}: {100 * acc[q]:.1f}" for q in POWERS) + f". Chosen: **{w}**. Temperatures: EC {Tc:.3f}, joined {Tj:.3f}.\n")
    say("| clips | n | EC shows | EC right on them | joined, as many keys, right | joined minus EC | interval | Apple on EC's shown | Apple on the joined's shown | every clip, exact: EC | EB | joined | joined minus EC | interval | every clip, home: EC | EB | joined | joined minus EC | interval |\n|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|")
    verdict = None
    for g, parts in G.items():
        c, b, j, y, a = cat("c", parts), cat("b", parts), cat("j", parts), cat("y", parts), cat("apple", parts); pcn, pj = X45.softmax(c / Tc), X45.softmax(j / Tj)
        tc, tj, tb = c.argmax(1), j.argmax(1), b.argmax(1); base = pcn.max(1) >= SHOW; shown = np.zeros(len(y), bool); shown[np.argsort(-pj.max(1), kind="stable")[:int(base.sum())]] = True
        d, lo, hi = X45.boot_ratio((tj == y) & shown, shown, (tc == y) & base, base)
        if verdict is None: verdict = ("NOT SHOWN" if w == 0 else "HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", d, lo, hi)
        has = a >= 0; e = X.boot(tj == y, tc == y); hm = X.boot(tj % 12 == y % 12, tc % 12 == y % 12)
        say(f"| {g} | {len(y)} | {pc(base)} | {pc((tc == y)[base])} | {pc((tj == y)[shown])} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} | {pc((a == y)[base & has])} | {pc((a == y)[shown & has])} | "
            f"{pc(tc == y)} | {pc(tb == y)} | {pc(tj == y)} | {e[0]:+.1f} | {e[1]:+.1f} to {e[2]:+.1f} | {pc(tc % 12 == y % 12)} | {pc(tb % 12 == y % 12)} | {pc(tj % 12 == y % 12)} | {hm[0]:+.1f} | {hm[1]:+.1f} to {hm[2]:+.1f} |")
    v, d, lo, hi = verdict
    say(f"\n**Verdict by the plan: {v}** (club tracks, of the keys shown the percent right, joined minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).\n")
    import kt_x44 as X44
    say("## The surest 70 percent of clips, percent right (the product goal: 80 on club tracks)\n")
    X44.surest(say, D, ["c", "b", "j"], {"c": "EC", "b": "EB", "j": "joined"}, {"c": Tc, "b": X4.temperature(eb("va"), yv, wts), "j": Tj}, G, cat, pc); say("")
    parts = G["club tracks, MTG and GiantSteps Key (the measure)"]; y = cat("y", parts)
    say("## Kinds of answer on the club tracks, percent\n\n| reader | exact | parallel | relative | fifth | other | says minor |\n|---|---:|---:|---:|---:|---:|---:|")
    for nm, f in (("EC", "c"), ("EB", "b"), ("joined", "j")):
        t = cat(f, parts).argmax(1); k = X39.kind(t, y); say(f"| {nm} | " + " | ".join(pc(k == z) for z in ("exact", "parallel", "relative", "fifth", "other")) + f" | {pc(t >= 12)} |")
    open(os.path.join(kt.HERE, "x47_no_bass_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.ORDER: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
