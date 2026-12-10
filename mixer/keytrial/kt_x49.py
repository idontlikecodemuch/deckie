#!/usr/bin/env python3
"""Key trial X49: is the bass the home note? A look at the bass itself, a reader with only the bass, and a reader
with none of it.

EVALUATION ONLY. No audio, data set or trained number is written into the repository and no model file is published.
Data and features as for key trials X34 and X22 (README.md).

EVERYTHING BELOW WAS FIXED ON DEC 10, 2026, BEFORE THE LOOK WAS RUN AND BEFORE ANY MODEL OF THIS TRIAL WAS TRAINED.

THE QUESTION, the owner's, after X47: "Isn't bass the home key indicator?" X47 silenced the model's bands under
200 Hz and lost 1.7 points on the home note on club tracks, with the same mistakes. Two things limit what X47
says. First, the model's own view of the bass is poor (X22): its spectrogram starts at 55 Hz, above the sub-bass
of dance music, and from 55 to about 110 Hz its 0.37 s window smears neighbouring semitones; so "the bass out"
took away little that the model could use. Second, 200 Hz takes out the bass's lowest tones only; its overtones
sit above.

THREE PARTS.
  1. THE LOOK (nothing trained). X22's sharp low-register spectrogram (a 1.5 s window, 27.5 to 214 Hz, semitones
     told apart all the way down) of every club clip (MTG 1,270, GiantSteps Key 604). Each frame's 72 bands are
     folded to 36 semitones (a semitone's own band and half of each neighbour). Two readings of "the bass note":
     LOUDEST, the pitch class with the most energy over the clip; HELD, the pitch class that is the loudest
     semitone in the most frames (frames with under a tenth of the clip's mean low energy left out). Counted: how
     often the bass note is the labelled home note, its fifth, its fourth, a third, anything else; the same where
     the key models (EC) have the home note right and where they have it wrong; and whether EC's wrong home note
     is the bass note.
  2. BASS ONLY (EL). The control's recipe and network; the input is X22's low-register spectrogram alone, set in
     the model's lowest 72 bands (27.5 to 214 Hz; band for band the same pitch classes as the model's own, which
     start an octave higher), the 54 bands above silent. Every training and validation recording is read the same way.
  3. NO BASS AT ALL, AS FAR AS A CUT GOES (EH). X47 again with the cut at band 69: everything under 403 Hz silent,
     which also takes out the second overtone of every bass note under 200 Hz. A cut cannot go further without
     taking the chords too; the bass's higher overtones stay. Taking the bass out as an instrument needs the
     recording split into its parts, which this machine cannot do for 10,000 recordings.
  Two trainings of each (seeds 400 and 1), read together. Beside them the control's same two seeds (EC2).

THE MEASURES.
  The answer to the question (deciding nothing): the home note right on club tracks for the look's two readings,
  EL, EH, EC2 and EC; of EC's wrong home notes, how many each also has wrong and names the same.
  The verdict, one for EL and one for EH, the owner's measure as in X45 and X47: EC plus w times the reader (w from
  0, 0.25, 0.5, 1, 1.5, 2, 3 by exact key on the 188 validation recordings, the smallest among the best); on club
  tracks EC shows its keys by the shipped rule, the joined reader the same number, its surest; of the keys shown the
  percent right, joined minus EC, 95 percent interval of a paired bootstrap over clips (10,000 draws). HELPS if
  above zero, HARMS if below, NOT SHOWN otherwise (and NOT SHOWN if w is 0).
  Also: GiantSteps+ and GTZAN; exact key; the surest 70 percent.

WHAT TO EXPECT, written before the look. The bass note is the home note on 55 to 65 percent of club tracks by
either reading, and its fifth on about one in ten: the home note is the bass's commonest resting place, not its
only one, and many labels name a key whose home note the bass leaves. EL finds the home note on 55 to 65 percent,
well behind EC's 74.2; EH on 68 to 72. Neither joined to EC is shown to help. I would be surprised if EL were
within three points of EC, or if EL had right more than a quarter of the home notes EC has wrong.
WHAT FOLLOWS. If EL has right many home notes that EC has wrong, the bass is a second witness and a model with
both views in it (X22's branch, taught better) is worth another try. If not, the bass says what the rest of the
record says, and the home notes EC misses are not in the low end.

  python kt_x49.py feats [--jobs 3]             the low-register spectrograms -> $DECKIE_KT_CACHE/x22b
  python kt_x49.py look                         -> x49_bass_look.md
  python kt_x49.py train <bass|high> <400|1> [--threads 1]   -> $DECKIE_KT_CACHE/x49_<kind>_<seed>.pt, .json
  python kt_x49.py read [--jobs 4]              -> $DECKIE_KT_CACHE/x49_read.npz
  python kt_x49.py tables                       -> x49_bass_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; HIGH_CUT = 69; BASS_BANDS = 72; SEEDS2 = ("400", "1"); POWERS = (0, 0.25, 0.5, 1, 1.5, 2, 3); SHOW = 0.5
SETS = ("mtg", "gs", "gsplus", "gtzan"); CLUB = ("mtg", "gs")

def pt(kind, seed): return os.path.join(CACHE, f"x49_{kind}_{seed}")
def bfile(cid): return os.path.join(CACHE, "x22b", cid + ".npz")

def bass_L(cid):
    """the low-register spectrogram as a stored spectrogram of the model's shape: (frames, 148), X22's 94 stored bands
    in the lowest places, so that kt_cnn.crop(., shift) is kt_x22.crop_bass(., shift) in its first 72 bands."""
    B = np.load(bfile(cid))["B"]; E = np.zeros((B.shape[0], 148), np.float16); E[:, :B.shape[1]] = B; return E

def only_low(L126): L126 = np.array(L126, copy=True); L126[..., BASS_BANDS:] = 0; return L126
def only_high(L126): L126 = np.array(L126, copy=True); L126[..., :HIGH_CUT] = 0; return L126

# ------------------------------------------------------------------------------------------------ features
def audio_jobs():
    """every recording a bass-only model is taught, validated or scored on: (id, kind of decode, audio, its main spectrogram)."""
    import kt_x4 as X4, kt_x22 as B22, kt_ship as KS
    real, _, paths, _ = B22.training_rows(); jobs = [(r["id"], "real", paths[r["id"]], os.path.join(CACHE, "fsl", r["id"] + ".npz")) for r in real]
    for r in X.teacher_rows(1)[0]:
        jobs.append((r["id"], "open", os.path.join(X4.FMA, "audio", r["id"][4:] + ".mp3"), r["path"]) if r["kind"] == "fma" else
                    (r["id"], "real", os.path.join(KS.FSL, "audio", r["id"][4:] + ".wav"), r["path"]))
    todo = {}
    for s in ("mtg", "gs", "gsplus"):
        for c in kt.load(s): todo.setdefault(c["id"], c["path"])
    want = {i for s in SETS if s != "gtzan" for i in X.outside(s)[0]}
    jobs += [(cid, "test", p, os.path.join(CACHE, "feat", cid + ".npz")) for cid, p in sorted(todo.items()) if cid in want]
    return jobs + [(cid, "test", os.path.join(kt.DATA, "gtzan", "dataset-gtzan", "genres", cid.split(".")[0], cid + ".wav"), os.path.join(CACHE, "x7_gtzan", cid + ".npz")) for cid in X.outside("gtzan")[0]]

def main_feats(n):
    from multiprocessing import Pool
    import kt_x22 as B22, time
    os.makedirs(os.path.join(CACHE, "x22b"), exist_ok=True); jobs = [j for j in audio_jobs() if not os.path.exists(bfile(j[0]))]; bad = []; t0 = time.time()
    print(f"to read: {len(jobs)}", flush=True)
    with Pool(n) as pool:
        for k, (cid, err) in enumerate(pool.imap_unordered(B22._feat_one, jobs, chunksize=4), 1):
            if err: bad.append((cid, err))
            if k % 500 == 0: print(f"  {k}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    print(f"read {len(jobs) - len(bad)}, not read {len(bad)} {bad[:5]}", flush=True)
    for j in audio_jobs():                                 # added after the plan: a recording whose audio on disk is not the length its
        if not os.path.exists(bfile(j[0])): print("fitted", j[0], _fit(j), flush=True)      # main spectrogram was made from is cut or padded to it

def _fit(job):
    import kt_x22 as B22
    cid, kind, path, Lpath = job
    try:
        B = B22.bass_spec(B22._decode(kind, path)); n = np.load(Lpath)["L"].shape[0]; F = np.zeros((n, B.shape[1]), np.float16); F[:min(n, len(B))] = B[:n]
        np.savez_compressed(bfile(cid) + ".tmp.npz", B=F); os.replace(bfile(cid) + ".tmp.npz", bfile(cid)); return f"{len(B)} frames to {n}"
    except Exception as ex: return str(ex)[:80]

# ------------------------------------------------------------------------------------------------ the look
def bass_notes(cid):
    """(loudest pitch class, most-held pitch class) of a clip's low register; C is 0."""
    import kt_x22 as B22
    S = np.expm1(B22.crop_bass(np.load(bfile(cid))["B"]).astype(np.float64)); P = np.pad(S, ((0, 0), (1, 1)))
    sem = P[:, 1:-1:2] + 0.5 * (P[:, 0:-2:2] + P[:, 2::2])                           # (frames, 36): semitone k from A0
    pcs = (9 + np.arange(36)) % 12; loud = np.bincount(pcs, weights=sem.sum(0), minlength=12)
    e = sem.sum(1); keep = e >= 0.1 * e.mean(); held = np.bincount(pcs[sem[keep].argmax(1)], minlength=12)
    return int(loud.argmax()), int(held.argmax())

def ec_scores(k, seeds=X.ORDER):
    R34 = np.load(os.path.join(CACHE, "x34_read.npz")); a = X.lsm(np.mean([R34[f"r1_{s}/{k}"] for s in seeds], axis=0)).copy(); a[:, 12:] += X.lean_of(1); return a

def main_look():
    lines = []; say = lines.append; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"
    D = {}
    for s in CLUB:
        ids, y = X.outside(s)[:2]; b = np.array([bass_notes(i) for i in ids]); D[s] = {"y": np.asarray(y) % 12, "loud": b[:, 0], "held": b[:, 1], "ec": ec_scores(s).argmax(1) % 12}
    G = {"club tracks, MTG and GiantSteps Key": CLUB, "MTG": ("mtg",), "GiantSteps Key": ("gs",)}; cat = lambda f, parts: np.concatenate([D[s][f] for s in parts])
    KINDS = (("the home note", (0,)), ("its fifth", (7,)), ("its fourth", (5,)), ("a third (minor or major)", (3, 4)), ("the note under the home note (a tone or a semitone)", (10, 11)), ("anything else", (1, 2, 6, 8, 9)))
    say("# Key trial X49, the look: is the bass note the home note? (written by kt_x49.py look)\n")
    say("The bass note of a club clip, read two ways from X22's low-register spectrogram (27.5 to 214 Hz), against the labelled home note. EC is the key models' four together.\n")
    for g, parts in G.items():
        y, ec = cat("y", parts), cat("ec", parts); ok = ec == y
        say(f"## {g} ({len(y)} clips; EC has the home note on {pc(ok)} percent)\n")
        say("| the bass note is | loudest: all clips | where EC is right | where EC is wrong | held: all clips | where EC is right | where EC is wrong |\n|---|---:|---:|---:|---:|---:|---:|")
        for nm, iv in KINDS:
            row = []
            for f in ("loud", "held"):
                d = np.isin((cat(f, parts) - y) % 12, iv); row += [pc(d), pc(d[ok]), pc(d[~ok])]
            say(f"| {nm} | " + " | ".join(row) + " |")
        say("")
        say("| | loudest | held |\n|---|---:|---:|")
        for nm, fn in (("the two readings name the same note", None), ("the bass note as the home note: right", lambda b: b == y), ("EC or the bass note right", lambda b: ok | (b == y)),
                       ("of EC's wrong home notes: the bass note is the right one", lambda b: (b == y)[~ok]), ("of EC's wrong home notes: EC's note is the bass note", lambda b: (b == ec)[~ok]),
                       ("of EC's right home notes: the bass note is another note", lambda b: (b != y)[ok])):
            say(f"| {nm} | " + (f"{pc(cat('loud', parts) == cat('held', parts))} | " if fn is None else " | ".join(pc(fn(cat(f, parts))) for f in ("loud", "held"))) + (" |" if fn is not None else "|"))
        say("")
    open(os.path.join(kt.HERE, "x49_bass_look.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

# ------------------------------------------------------------------------------------------------ training
def main_train(kind, seed, threads):
    """kt_x34.main_train(1, seed) (kt_x37.train's loop), the model's input changed: 'high' silences the bands under
    HIGH_CUT; 'bass' gives the model the low-register spectrogram alone. Training and validation both go through
    kt_cnn.crop and kt_ship.with_L, which are wrapped here for this process."""
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    crop = C.crop
    if kind == "high": C.crop = lambda L, shift=0: only_high(crop(L, shift))
    else:
        C.crop = lambda L, shift=0: only_low(crop(L, shift)); with_L = KS.with_L
        def swapped(rows):
            rows = with_L(rows)
            for r in rows:
                if not r.get("bass"): r["L"] = bass_L(r["id"]); r["bass"] = True
            return rows
        KS.with_L = swapped
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    if kind == "bass": teach = [r for r in teach if os.path.exists(bfile(r["id"]))]
    for r in teach: r["L"] = bass_L(r["id"]) if kind == "bass" else np.load(r["path"])["L"]
    h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows]))
    tm = (h * minor(tr_real) + (C.BATCH - h) * minor(teach)) / C.BATCH
    print(f"[{kind} seed {seed}] a batch: {h} human-labelled of {H}, {C.BATCH - h} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train(kind, seed, threads, [tr_real, teach], [h, C.BATCH - h], pt(kind, seed), {"human_per_batch": h, "kind": kind, "teacher_labelled": len(teach), "train_minor": tm})

# ------------------------------------------------------------------------------------------------ reading
def _read(job):
    import torch, kt_cnn as C, kt_x4 as X4
    kind, seed = job; torch.set_num_threads(1)
    m = C.Net(); m.load_state_dict(torch.load(pt(kind, seed) + ".pt")); m.eval(); flat = X4.folded(m)
    if kind == "high": one = lambda cid, L: X.lsm(X4.shipped_scores(only_high(C.crop(L().astype(np.float32))), flat))
    else: one = lambda cid, L: X.lsm(X4.shipped_scores(only_low(C.crop(bass_L(cid).astype(np.float32))), flat))
    out = {"va": np.array([one(r["id"], lambda r=r: r["L"]) for r in X.validation()[0]])}
    for name in SETS:
        out[name] = np.array([one(i, lambda i=i: np.load(os.path.join(CACHE, "x7_gtzan" if name == "gtzan" else "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return kind, seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 4)) as pool:
        for kind, seed, out in pool.imap_unordered(_read, [(k, s) for k in ("bass", "high") for s in SEEDS2]):
            print(kind, seed, "read", flush=True)
            for k, v in out.items(): res[f"{kind}{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x49_read.npz"), **res)

# ------------------------------------------------------------------------------------------------ tables
def main_tables():
    import kt_x4 as X4, kt_x44 as X44, kt_x45 as X45
    R = np.load(os.path.join(CACHE, "x49_read.npz")); sh = X.share(); lc = X.lean_of(1); va, yv = X.validation(); wts = X4.lean_weights(yv, sh)
    info = {(k, s): json.load(open(pt(k, s) + ".json")) for k in ("bass", "high") for s in SEEDS2}
    def reader(kind):
        tm = info[(kind, SEEDS2[0])]["train_minor"]; l = float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
        def f(k): a = X.lsm(np.mean([R[f"{kind}{s}/{k}"] for s in SEEDS2], axis=0)).copy(); a[:, 12:] += l; return a
        return f
    F = {"c": ec_scores, "2": lambda k: ec_scores(k, SEEDS2), "l": reader("bass"), "h": reader("high")}; W = {}; T = {q: X4.temperature(F[q]("va"), yv, wts) for q in F}
    for q in "lh":
        acc = {w: float(((F["c"]("va") + w * F[q]("va")).argmax(1) == yv).mean()) for w in POWERS}; W[q] = (max(POWERS, key=lambda w: (acc[w], -w)), acc)
        F["j" + q] = lambda k, q=q: F["c"](k) + W[q][0] * F[q](k); T["j" + q] = X4.temperature(F["j" + q]("va"), yv, wts)
    D = {s: {**{q: F[q](s) for q in F}, "y": np.asarray(X.outside(s)[1])} for s in SETS}
    G = {"club tracks, MTG and GiantSteps Key (the measure)": [("mtg", None), ("gs", None)], "MTG": [("mtg", None)], "GiantSteps Key": [("gs", None)], "GiantSteps+ (checked labels)": [("gsplus", None)], "GTZAN": [("gtzan", None)]}
    cat = lambda f, parts: np.concatenate([D[s][f] for s, _ in parts]); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"; lines = []; say = lines.append
    names = {"c": "EC", "2": "EC2 (the control's seeds 400 and 1)", "l": "EL (bass only)", "h": "EH (nothing under 403 Hz)", "jl": "EC with EL", "jh": "EC with EH"}
    say("# Key trial X49: results (written by kt_x49.py tables)\n")
    say("| reader | seed | validation exact | stopped at pass |\n|---|---|---:|---:|")
    for (k, s), v in info.items(): say(f"| {names[k[0] if k == 'high' else 'l']} | {s} | {100 * v['validation_exact']:.1f} | {v['stopped_at_pass']} |")
    say("\n## Each reader alone\n")
    say("| clips | n | reader | home note right | exact key right | of EC's wrong home notes: also wrong | names the same wrong note | of EC's right home notes: right | EC or it right (home note) |\n|---|---:|---|---:|---:|---:|---:|---:|---:|")
    for g, parts in G.items():
        y = cat("y", parts); c = cat("c", parts).argmax(1); ew = c % 12 != y % 12
        for q in ("c", "2", "l", "h"):
            t = cat(q, parts).argmax(1); b = t % 12
            say(f"| {g} | {len(y)} | {names[q]} | {pc(b == y % 12)} | {pc(t == y)} | " + ("| | | |" if q == "c" else f"{pc(b[ew] != (y % 12)[ew])} | {pc(b[ew] == (c % 12)[ew])} | {pc(b[~ew] == (y % 12)[~ew])} | {pc(~ew | (b == y % 12))} |"))
    for q in "lh":
        w, acc = W[q]; j = "j" + q
        say(f"\n## {names[j]}\n\nThe power w, by exact key on the 188 validation recordings: " + ", ".join(f"{p}: {100 * acc[p]:.1f}" for p in POWERS) + f". Chosen: **{w}**.\n")
        say("| clips | n | EC shows | EC right on them | joined, as many keys, right | joined minus EC | interval | every clip, exact: EC | joined | minus EC | interval | every clip, home: EC | joined | minus EC | interval |\n|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|---:|---:|---|")
        verdict = None
        for g, parts in G.items():
            c, x, y = cat("c", parts), cat(j, parts), cat("y", parts); pcn, pj = X45.softmax(c / T["c"]), X45.softmax(x / T[j]); tc, tj = c.argmax(1), x.argmax(1)
            base = pcn.max(1) >= SHOW; shown = np.zeros(len(y), bool); shown[np.argsort(-pj.max(1), kind="stable")[:int(base.sum())]] = True
            d, lo, hi = X45.boot_ratio((tj == y) & shown, shown, (tc == y) & base, base); e = X.boot(tj == y, tc == y); hm = X.boot(tj % 12 == y % 12, tc % 12 == y % 12)
            if verdict is None: verdict = ("NOT SHOWN" if w == 0 else "HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", d, lo, hi)
            say(f"| {g} | {len(y)} | {pc(base)} | {pc((tc == y)[base])} | {pc((tj == y)[shown])} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} | {pc(tc == y)} | {pc(tj == y)} | {e[0]:+.1f} | {e[1]:+.1f} to {e[2]:+.1f} | "
                f"{pc(tc % 12 == y % 12)} | {pc(tj % 12 == y % 12)} | {hm[0]:+.1f} | {hm[1]:+.1f} to {hm[2]:+.1f} |")
        v, d, lo, hi = verdict
        say(f"\n**Verdict by the plan, {names[j]}: {v}** (club tracks, of the keys shown the percent right, joined minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).")
    say("\n## Added after the plan and after the look: agreement on the home note as the rule for showing a key\n")
    say("The look showed EC's home note right far more often where the loudest low note is the same note. As in X45: EC's key is shown (the shipped rule) only where the second reader names the same home note; against EC alone showing as many keys, its surest. A lead, not a verdict.\n")
    say("| clips | second reader | EC shows | of them right | the gate shows | of them right | EC alone, as many keys, right | gate minus that | interval |\n|---|---|---:|---:|---:|---:|---:|---:|---|")
    look = {s_: np.array([bass_notes(i)[0] for i in X.outside(s_)[0]]) for s_ in CLUB}
    for g, parts in list(G.items())[:3]:
        c, y = cat("c", parts), cat("y", parts); tc = c.argmax(1); conf = X45.softmax(c / T["c"]).max(1); base = conf >= SHOW
        for nm, other in (("EL (bass only)", cat("l", parts).argmax(1) % 12), ("EH (nothing under 403 Hz)", cat("h", parts).argmax(1) % 12), ("the loudest low note (the look)", np.concatenate([look[s_] for s_, _ in parts]))):
            gate = base & (other == tc % 12); match = np.zeros(len(y), bool); match[np.argsort(-conf, kind="stable")[:int(gate.sum())]] = True
            d, lo, hi = X45.boot_ratio((tc == y) & gate, gate, (tc == y) & match, match)
            say(f"| {g} | {nm} | {pc(base)} | {pc((tc == y)[base])} | {pc(gate)} | {pc((tc == y)[gate])} | {pc((tc == y)[match])} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} |")
    say("\n## The surest 70 percent of clips, percent right\n")
    X44.surest(say, D, ["c", "2", "l", "h", "jl", "jh"], names, T, G, cat, pc)
    open(os.path.join(kt.HERE, "x49_bass_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["feats"]: main_feats(n("--jobs", 3))
    elif a[1:2] == ["look"]: main_look()
    elif a[1:2] == ["train"] and a[2:3] and a[2] in ("bass", "high") and a[3:4] and a[3] in SEEDS2: main_train(a[2], a[3], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
