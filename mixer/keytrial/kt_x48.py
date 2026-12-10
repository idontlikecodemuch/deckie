#!/usr/bin/env python3
"""Key trial X48: choose between the key models' two likeliest keys, by evidence they do not have. Evaluation only.
No audio, spectrograms or trained numbers are committed. Plan written and committed before the chord reader was
trained and before any reader but the note models was scored as a picker.

WHY. On the 1,874 club tracks (MTG 1,270, GiantSteps Key 604; original labels) EC, X34's four round-1 students
together, has the key right on 63.1 percent of clips and among its two likeliest on 81.8 (among three: 87.8). A
perfect choice between the two would pass 80 on every clip. Where the right key is one of the two (1,532 clips)
EC's own choice is right on 77.2 percent: that is the bar. The pairs: the same home note in major and in minor
(771), home notes a fifth apart (421), relative keys (220), others (120). Two second models of the key model's own
kind were flat (X13 judging the mode, X28 choosing among three). A picker has to hear something else.

SEEN BEFORE THIS PLAN (looks of Dec 10, on the club tracks). X42's four note models as the picker: 72.8 against
77.2. On the major-or-minor pairs they choose minor on 63 percent where 79 percent are labelled minor and EC chooses
76: right on 71.5 of the minor-labelled and 69.3 of the major-labelled, EC on 84.4 and 55.2. They hear the mode as
well as EC and lack its lean; "always minor" would be right on 78.9, EC is on 78.2. So every reader is scored
below with the same freedom to lean.

THE CHORD READER (the candidate). The note models say how much of each note a recording holds, and lose which
notes sound together. Each of X42's 18,000 arranged four-second moments was built on one chord: a root, and a
major third, a minor third or no third (suspended chords, bare fifths). A model of the key model's shape is
taught that chord: 24 answers, root and major or minor, laid out as the keys are; a chord with no third counts
half for each. X41's trainer otherwise (6,000 steps of 64 moments, the 90 held-out instruments for the check;
never a key). A recording's chords: the answers of its four-second pieces averaged, 24 numbers, the share of
time on each chord. Two readings of a key from them: CT, the time on the key's own chord (nothing fitted); CH,
X42's 50 learned numbers fitted on the 941 training recordings.

THE READERS SCORED AS PICKERS, each choosing between EC's two likeliest keys by its own scores for the two: EC
itself (the bar); the published file S; EM (X37) and EP (X43), with ED (X39) and EB (X47) when their readings
exist; N (X42's four note models); CT and CH.

STAGE 1, nothing fitted, on the club tracks' 1,532 clips: each picker's percent right, all pairs and by kind,
against EC's (paired bootstrap, 10,000 draws); how often it is right where it differs from EC; and on the
major-or-minor pairs the minor-labelled and major-labelled apart. A description; it decides nothing.

STAGE 2, the decider, fitted where EC has not learned: the 188 validation recordings and the producer's 265
tracks of X38 (453; the validation recordings chose each control model's best pass, the tracks have touched
nothing), those with the right key among EC's two. A logistic regression, L2 0.1, on: EC's log-odds between the
two; the reader's log-odds between the two (each reading its own number, scaled to spread 1 on the fitting
recordings); and a lean, +1 or -1 on major-or-minor pairs for the minor one coming first, 0 on other pairs. The
CONTROL decider has EC's log-odds and the lean only, so that fitting a lean on these recordings is not counted as
the reader's evidence. On a clip the decider's choice replaces EC's between its two keys.
THE MEASURE, fixed here: the exact key on every clip of the 1,874 club tracks (the primary goal: above 80), the
chord decider (CT and CH together) minus the control decider, paired bootstrap, 95 percent: HELPS if the interval
is above zero, HARMS if below, NOT SHOWN otherwise. The same for every other reader's decider and for all
readers in one, deciding nothing; each against EC as it stands; and the surest 70 percent of clips, the percent
right (the product goal: 80), the surety being EC's probability of its two keys together times the decider's
probability of the one chosen. Beside the club tracks: GiantSteps+ (checked labels), F's electronic songs, GTZAN,
the rest of F.

WHAT TO EXPECT. The chord reader near the note models as a raw picker (70 to 75 against 77.2). In the decider,
a gain under 1 point on every clip; a clear HELPS would be a surprise. The control decider itself may gain or
lose a little against EC from the lean alone.
WHAT FOLLOWS. HELPS: the chord reader is taught on richer material (changing chords, the made songs' known
chords) and the decider is tried with X47's reader. NOT SHOWN: chords read this way add nothing to the choice
between two keys; the two likeliest keys are told apart by something none of these readers hears.

  python kt_x48.py pool                    -> $DECKIE_KT_CACHE/x48_chords.npz (the chords of X42's arranged moments)
  python kt_x48.py train [--threads 1]     -> $DECKIE_KT_CACHE/x48_chord.pt, .json
  python kt_x48.py read [--jobs 2]         -> $DECKIE_KT_CACHE/x41_readchord.npz (kt_x41's reading, chords in place of notes)
  python kt_x48.py tables                  -> x48_pick_results.md"""
import os, sys, json, time
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; KINDS = ("parallel", "fifth", "relative", "other"); NOTE_TAGS = ("k2", "k2s1", "k2s2", "k2s3")
def softmax(x): x = x - x.max(-1, keepdims=True); e = np.exp(x); return e / e.sum(-1, keepdims=True)

# ------------------------------------------------------------------------------------------------ the chord reader
def main_pool():
    """the chord of each arranged moment, by drawing again what kt_x42._one drew first (the tuning, the root, the chord)."""
    import kt_x41 as N, kt_x42 as K
    P = np.load(os.path.join(CACHE, "x41_poolk2.npz")); Y = P["Y"]; seeds = [1000 + i for i in range(N.N_TRAIN)] + [900000 + i for i in range(N.N_HELD)]; assert len(seeds) == len(Y)
    T = np.zeros((len(Y), 24), np.float32); agree = 0; third = {"maj": 0, "min": 0, "none": 0}
    for i, sd in enumerate(seeds):
        rng = np.random.default_rng(sd); rng.uniform(-30, 30); root = int(rng.integers(12)); tones = K.CHORDS[int(rng.choice(len(K.CHORDS), p=[c[1] for c in K.CHORDS]))][0]
        q = "maj" if 4 in tones else "min" if 3 in tones else "none"; third[q] += 1; agree += all(Y[i][(root + t) % 12] == 1 for t in tones)
        if q == "maj": T[i, root] = 1
        elif q == "min": T[i, 12 + root] = 1
        else: T[i, root] = T[i, 12 + root] = 0.5
    np.savez_compressed(os.path.join(CACHE, "x48_chords.npz"), T=T)
    print(f"{len(T)} moments; every note of the chord among the moment's notes on {100 * agree / len(T):.1f} percent; thirds {third}")

def main_train(threads):
    import torch, kt_cnn as C, kt_x41 as N
    torch.set_num_threads(threads); torch.manual_seed(48); rng = np.random.default_rng(48)
    P = np.load(os.path.join(CACHE, "x41_poolk2.npz")); L, held = P["L"], P["held"]; T = np.load(os.path.join(CACHE, "x48_chords.npz"))["T"]; tr = np.where(~held)[0]; va = np.where(held)[0]
    model = C.Net(); opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=N.STEPS)
    Xv = torch.from_numpy(np.stack([C.crop(L[i].astype(np.float32)) for i in va])[:, None]); clear = T[va].max(1) == 1; best = (-1, None, 0, 0); t0 = time.time()
    def score():
        model.eval()
        with torch.no_grad(): p = np.concatenate([model(Xv[a:a + 256]).numpy() for a in range(0, len(va), 256)]).argmax(1)
        model.train(); return float((p == T[va].argmax(1))[clear].mean()), float((p % 12 == T[va].argmax(1) % 12).mean())
    for step in range(1, N.STEPS + 1):
        idx = tr[rng.integers(0, len(tr), N.BATCH)]; xb = np.zeros((N.BATCH, 1, N.WIN, C.NB_MODEL), np.float32); yb = np.zeros((N.BATCH, 24), np.float32)
        for j, i in enumerate(idx):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); xb[j, 0] = C.crop(L[i].astype(np.float32), s); yb[j] = np.concatenate([np.roll(T[i][:12], s), np.roll(T[i][12:], s)])
        loss = -(torch.from_numpy(yb) * torch.nn.functional.log_softmax(model(torch.from_numpy(xb)), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if step % 500 == 0:
            a, r = score(); print(f"step {step} loss {loss.item():.3f} held-out instruments: chord right {100 * a:.1f} (where there is a third), root right {100 * r:.1f} {time.time() - t0:.0f}s", flush=True)
            if a > best[0]: best = (a, {k: v.clone() for k, v in model.state_dict().items()}, step, r)
    torch.save(best[1], os.path.join(CACHE, "x48_chord.pt")); json.dump({"held_chord": best[0], "held_root": best[3], "step": best[2], "seconds": time.time() - t0}, open(os.path.join(CACHE, "x48_chord.json"), "w"))

_M = {}
def chords(L):
    """the share of time on each of the 24 chords: the chord reader's answers, four seconds at a time, averaged."""
    import torch, kt_cnn as C, kt_x41 as N
    if not _M: torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(os.path.join(CACHE, "x48_chord.pt"))); m.eval(); _M["m"] = m
    A = C.crop(L.astype(np.float32)); n = max(1, A.shape[0] // N.WIN); A = np.resize(A, (N.WIN, A.shape[1]))[None] if A.shape[0] < N.WIN else A[:n * N.WIN].reshape(n, N.WIN, -1)
    with torch.no_grad(): p = torch.cat([torch.softmax(_M["m"](torch.from_numpy(A[a:a + 64, None].copy())), dim=1) for a in range(0, len(A), 64)])
    return p.mean(0).numpy()

def main_read(jobs):
    import kt_x41 as N
    N.profile = chords; N.main_read(jobs, "chord")                                      # kt_x41's reading of every set, with chords for notes

# ------------------------------------------------------------------------------------------------ the pickers
def load():
    """per set (va, tracks, the test sets, F): every reader's 24 scores per clip, labels; EC's temperature; F's electronic songs."""
    import kt_x4 as X4, kt_x10 as X10, kt_x35 as X35, kt_x37 as X37, kt_x38 as X38, kt_x39 as X39, kt_x41 as N, kt_x43 as X43, kt_x47 as X47
    z = lambda f: np.load(os.path.join(CACHE, f)) if os.path.exists(os.path.join(CACHE, f)) else None
    R34, R35, R37, R38, R39, R43, R47 = (z(f"x{n}_read.npz") for n in (34, 35, 37, 38, 39, 43, 47)); sets = [s for s, _ in X.SETS]; sh = X.share(); ks = ["va", "tracks"] + sets + ["F"]
    lean_of = lambda path: (lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm))))(json.load(open(path))["train_minor"])
    def leaned(a, l): a = a.copy(); a[:, 12:] += l; return a
    four = lambda f: X.lsm(np.mean([f(s) for s in X.ORDER], axis=0)); lc = X.lean_of(1); ls = X10.published()[1]; rd = {}
    rd["EC"] = lambda k: leaned(four(lambda s: R38[f"C{s}/tracks"] if k == "tracks" else R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]), lc)
    rd["S"] = lambda k: leaned(R38["SS/tracks"] if k == "tracks" else R35["S"] if k == "F" else R34[f"S/{k}"], ls)
    lm = X37.lean_m(); rd["EM"] = lambda k: leaned(four(lambda s: R38[f"M{s}/tracks"] if k == "tracks" else R37[f"M{s}/{k}"]), lm)
    lp = lean_of(X43.pt(X.ORDER[0]) + ".json"); rd["EP"] = lambda k: leaned(four(lambda s: R43[f"P{s}/{k}"]), lp)
    if R39 is not None: ld = lean_of(X39.pt(X.ORDER[0]) + ".json"); rd["ED"] = lambda k: leaned(four(lambda s: R39[f"D{s}/{k}"]), ld)
    if R47 is not None and "B400/tracks" in R47.files: lb = lean_of(X47.pt(X.ORDER[0]) + ".json"); rd["EB"] = lambda k: leaned(four(lambda s: R47[f"B{s}/{k}"]), lb)
    Z = [z(f"x41_read{t}.npz") for t in NOTE_TAGS]; heads = [N.learn_head(q["tr"], q["tr_y"]) for q in Z]; rd["N"] = lambda k: X.lsm(np.mean([N.head(q[k], W, b) for q, (W, b) in zip(Z, heads)], axis=0))
    Rc = z("x41_readchord.npz")
    if Rc is not None: W, b = N.learn_head(Rc["tr"], Rc["tr_y"]); rd["CT"] = lambda k: np.log(Rc[k] + 1e-6); rd["CH"] = lambda k: N.head(Rc[k], W, b)
    va, yv = X.validation(); F = X35.have(); Y = {"va": yv, "tracks": np.array([r["key"] for r in X38.tracks()]), "F": np.array([s["y"] for s in F]), **{s: X.outside(s)[1] for s in sets}}
    D = {k: {**{r: f(k) for r, f in rd.items()}, "y": np.asarray(Y[k])} for k in ks}
    return D, X4.temperature(D["va"]["EC"], yv, X4.lean_weights(yv, sh)), np.array([s["style"] == "Electronic" for s in F])

def pairs(d, T):
    """EC's two likeliest keys per clip, their kind, EC's probability of the two together."""
    import kt_x39 as X39
    p = softmax(d["EC"] / T); o = np.argsort(-p, axis=1); a, b = o[:, 0], o[:, 1]; i = np.arange(len(a)); return a, b, X39.kind(b, a), p[i, a] + p[i, b]

def feats(d, a, b, kind, readers, scale=None, lean=True):
    """per clip: EC's log-odds a against b, each reader's (scaled), the lean (+1 minor first, -1 major first, on parallel pairs)."""
    i = np.arange(len(a)); cols = [d[r][i, a] - d[r][i, b] for r in ["EC"] + list(readers)]; sc = scale or [float(c.std() + 1e-9) for c in cols]
    return np.stack([c / s for c, s in zip(cols, sc)] + ([np.where(kind == "parallel", np.where(a >= 12, 1.0, -1.0), 0.0)] if lean else []), axis=1), sc

def fit(Xf, t, l2=0.1, constant=True):
    import torch
    torch.manual_seed(48); x = torch.from_numpy(Xf.astype(np.float32)); y = torch.from_numpy(t.astype(np.float32)); w = torch.zeros(x.shape[1], requires_grad=True); c = torch.zeros(1, requires_grad=True)
    opt = torch.optim.LBFGS([w, c] if constant else [w], max_iter=300)
    def closure(): opt.zero_grad(); l = torch.nn.functional.binary_cross_entropy_with_logits(x @ w + c, y) + l2 * (w ** 2).sum() / len(y); l.backward(); return l
    opt.step(closure); return w.detach().numpy(), float(c)

def main_tables():
    D, T, el = load(); readers = [r for r in D["mtg"] if r not in ("EC", "y")]; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"; lines = []; say = lines.append
    cat = lambda parts, f: np.concatenate([f(D[s]) if m is None else f(D[s])[m] for s, m in parts]); club = [("mtg", None), ("gs", None)]
    P = {k: pairs(D[k], T) for k in D}; get = lambda k, j: (lambda d: P[k][j])
    def col(parts, j): return np.concatenate([P[s][j] if m is None else P[s][j][m] for s, m in parts])
    a, b, kind, y = col(club, 0), col(club, 1), col(club, 2), cat(club, lambda d: d["y"]); in2 = (a == y) | (b == y); i = np.arange(len(y))
    say("# Key trial X48: results (written by kt_x48.py tables)\n")
    if os.path.exists(os.path.join(CACHE, "x48_chord.json")): j = json.load(open(os.path.join(CACHE, "x48_chord.json"))); say(f"The chord reader on moments of held-out instruments: the chord right on {100 * j['held_chord']:.1f} percent (where there is a third), the root on {100 * j['held_root']:.1f} (step {j['step']}).\n")
    say(f"Club tracks, {len(y)} clips: EC's key right on {pc(a == y)} percent, among its two likeliest on {pc(in2)}. Readers scored: {', '.join(readers)}.\n")
    say("## Stage 1: each reader choosing between EC's two keys, nothing fitted (club tracks, the clips with the right key among the two)\n")
    say("| pairs | n | EC right | " + " | ".join(f"{r} right | minus EC | interval | right where it differs (n)" for r in readers) + " |\n|---|---:|---:|" + "---:|---:|---|---:|" * len(readers))
    pick = {r: (lambda s: np.where(s[i, a] >= s[i, b], a, b))(cat(club, lambda d, r=r: d[r])) for r in readers}
    for nm, m in [("all", in2)] + [(k, in2 & (kind == k)) for k in KINDS]:
        row = f"| {nm} | {int(m.sum())} | {pc((a == y)[m])} |"
        for r in readers:
            d, lo, hi = X.boot((pick[r] == y)[m], (a == y)[m]); dif = m & (pick[r] != a); row += f" {pc((pick[r] == y)[m])} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} | {pc((pick[r] == y)[dif])} ({int(dif.sum())}) |"
        say(row)
    m = in2 & (kind == "parallel"); say("\nMajor-or-minor pairs, the minor-labelled and the major-labelled apart (percent right; percent of the pairs where minor is chosen):\n\n| reader | minor-labelled | major-labelled | the two averaged | chooses minor |\n|---|---:|---:|---:|---:|")
    for r, t in [("EC", a)] + [(r, pick[r]) for r in readers]:
        mi, ma = (t == y)[m & (y >= 12)], (t == y)[m & (y < 12)]; say(f"| {r} | {pc(mi)} | {pc(ma)} | {(100 * mi.mean() + 100 * ma.mean()) / 2:.1f} | {pc(t[m] >= 12)} |")
    say(f"\nLabelled minor among these pairs: {pc(y[m] >= 12)} percent.\n")
    # ---- stage 2
    fitset = [("va", None), ("tracks", None)]; fa, fb, fk, fy = col(fitset, 0), col(fitset, 1), col(fitset, 2), cat(fitset, lambda d: d["y"]); fin = (fa == fy) | (fb == fy)
    dfit = {r: cat(fitset, lambda d, r=r: d[r]) for r in ["EC"] + readers}; groups = {"control (EC and the lean)": []}
    if "CT" in readers: groups["chords (CT, CH): the candidate"] = ["CT", "CH"]
    groups.update({r: [r] for r in readers if r not in ("CT", "CH")}); groups["all readers"] = readers
    G = {"club tracks, MTG and GiantSteps Key (the measure)": club, "GiantSteps+ (checked labels)": [("gsplus", None)], "F electronic": [("F", el)], "GTZAN": [("gtzan", None)], "the rest of F": [("F", ~el)]}
    say(f"## Stage 2: the decider, fitted on the {int(fin.sum())} of {len(fy)} validation recordings and producer's tracks with the right key among EC's two\n")
    out = {}; wsay = []
    for gname, rs in groups.items():
        Xf, sc = feats(dfit, fa, fb, fk, rs); w, c = fit(Xf[fin], (fa == fy)[fin]); wsay.append(f"{gname}: " + ", ".join(f"{n} {v:+.2f}" for n, v in zip(["EC"] + rs + ["lean"], w)) + f", constant {c:+.2f}")
        for g, parts in G.items():
            ga, gb, gk, gy, g2 = col(parts, 0), col(parts, 1), col(parts, 2), cat(parts, lambda d: d["y"]), col(parts, 3); dd = {r: cat(parts, lambda d, r=r: d[r]) for r in ["EC"] + rs}
            pr = 1 / (1 + np.exp(-(feats(dd, ga, gb, gk, rs, sc)[0] @ w + c))); t = np.where(pr >= 0.5, ga, gb); sure = g2 * np.maximum(pr, 1 - pr); top = np.argsort(-sure, kind="stable")[:int(0.7 * len(gy))]
            out[gname, g] = (t == gy, float((t == gy)[top].mean()), ga == gy, float((ga == gy)[np.argsort(-softmax(dd["EC"] / T).max(1), kind="stable")[:int(0.7 * len(gy))]].mean()))
    say("The weights: " + "; ".join(wsay) + ".\n"); verdict = None
    for g in G:
        say(f"### {g}\n\n| decider | every clip, exact key | minus the control decider | interval | minus EC as it stands | interval | surest 70 percent right |\n|---|---:|---:|---|---:|---|---:|")
        ctl = out["control (EC and the lean)", g]; say(f"| EC as it stands | {pc(ctl[2])} | | | | | {100 * ctl[3]:.1f} |")
        for gname in groups:
            o = out[gname, g]; d1 = X.boot(o[0], ctl[0]); d2 = X.boot(o[0], o[2])
            if gname.startswith("chords") and verdict is None and g.startswith("club"): verdict = ("HELPS" if d1[1] > 0 else "HARMS" if d1[2] < 0 else "NOT SHOWN", *d1)
            say(f"| {gname} | {pc(o[0])} | " + ("" if gname.startswith("control") else f"{d1[0]:+.1f}") + " | " + ("" if gname.startswith("control") else f"{d1[1]:+.1f} to {d1[2]:+.1f}") + f" | {d2[0]:+.1f} | {d2[1]:+.1f} to {d2[2]:+.1f} | {100 * o[1]:.1f} |")
        say("")
    # ---- added after the first scores (Dec 10) and before the chord reader was read: the decider without a lean or a constant
    say("## The decider with no lean and no constant (added after the first scores, before the chord reader was read)\n")
    say("The lean fitted on the validation recordings and the producer's tracks, which are half major, is wrong for club tracks, which are four fifths minor: the "
        "control decider above loses to EC as it stands there. Here the decider has EC's log-odds and the reader's and nothing else, so with no reader it is EC as it stands.\n")
    for g, parts in G.items():
        ga, gb, gk, gy, g2 = col(parts, 0), col(parts, 1), col(parts, 2), cat(parts, lambda d: d["y"]), col(parts, 3); ec_ok = ga == gy
        say(f"### {g}\n\n| decider | weights | every clip, exact key | minus EC as it stands | interval | surest 70 percent right |\n|---|---|---:|---:|---|---:|")
        say(f"| EC as it stands | | {pc(ec_ok)} | | | {100 * out['control (EC and the lean)', g][3]:.1f} |")
        for gname, rs in groups.items():
            if not rs: continue
            Xf, sc = feats(dfit, fa, fb, fk, rs, lean=False); w, c = fit(Xf[fin], (fa == fy)[fin], constant=False); dd = {r: cat(parts, lambda d, r=r: d[r]) for r in ["EC"] + rs}
            pr = 1 / (1 + np.exp(-(feats(dd, ga, gb, gk, rs, sc, lean=False)[0] @ w))); t = np.where(pr >= 0.5, ga, gb); top = np.argsort(-(g2 * np.maximum(pr, 1 - pr)), kind="stable")[:int(0.7 * len(gy))]; d = X.boot(t == gy, ec_ok)
            say(f"| {gname} | " + ", ".join(f"{n} {v:+.2f}" for n, v in zip(["EC"] + rs, w)) + f" | {pc(t == gy)} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} | {100 * (t == gy)[top].mean():.1f} |")
        say("")
    # ---- added Dec 10 at the owner's direction (any lean should be the style's own), before the chord reader was read
    say("## The club decider: every weight, the lean and the constant fitted on the other club set (added before the chord reader was read)\n")
    say("A lean should be the style's own. MTG and GiantSteps Key are both club tracks and share no recording (36 artist names are in both): the decider that reads "
        "GiantSteps Key is fitted on MTG and the one that reads MTG on GiantSteps Key, on the clips with the right key among EC's two. The control has EC's log-odds, the lean and the constant.\n")
    def club_decider(rs):
        ok, sure, ws = [], [], []
        for test, other in (("mtg", "gs"), ("gs", "mtg")):
            oa, ob, ok_, oy = P[other][0], P[other][1], P[other][2], D[other]["y"]; oin = (oa == oy) | (ob == oy); Xf, sc = feats(D[other], oa, ob, ok_, rs); w, c = fit(Xf[oin], (oa == oy)[oin])
            ta, tb, tk, ty, t2 = P[test][0], P[test][1], P[test][2], D[test]["y"], P[test][3]; pr = 1 / (1 + np.exp(-(feats(D[test], ta, tb, tk, rs, sc)[0] @ w + c)))
            ok.append(np.where(pr >= 0.5, ta, tb) == ty); sure.append(t2 * np.maximum(pr, 1 - pr)); ws.append(f"lean {w[-1]:+.2f}, constant {c:+.2f}")
        ok, sure = np.concatenate(ok), np.concatenate(sure); return ok, float(ok[np.argsort(-sure, kind="stable")[:int(0.7 * len(ok))]].mean()), ws
    ec_ok = a == y; cok, c70, cws = club_decider([])
    say(f"| decider | every clip, exact key | minus the club control | interval | minus EC as it stands | interval | surest 70 percent right | fitted on GiantSteps Key; on MTG |\n|---|---:|---:|---|---:|---|---:|---|")
    say(f"| EC as it stands | {pc(ec_ok)} | | | | | {100 * out['control (EC and the lean)', 'club tracks, MTG and GiantSteps Key (the measure)'][3]:.1f} | |")
    for gname, rs in groups.items():
        o, o70, ws = (cok, c70, cws) if not rs else club_decider(rs); d1 = X.boot(o, cok); d2 = X.boot(o, ec_ok)
        say(f"| {gname} | {pc(o)} | " + ("" if not rs else f"{d1[0]:+.1f}") + " | " + ("" if not rs else f"{d1[1]:+.1f} to {d1[2]:+.1f}") + f" | {d2[0]:+.1f} | {d2[1]:+.1f} to {d2[2]:+.1f} | {100 * o70:.1f} | {'; '.join(ws)} |")
    say("")
    if verdict: say(f"**Verdict by the plan: {verdict[0]}** (club tracks, the exact key on every clip, the chord decider minus the control decider {verdict[1]:+.1f}, interval {verdict[2]:+.1f} to {verdict[3]:+.1f}).")
    else: say("**No verdict yet:** the chord reader has not been read.")
    open(os.path.join(kt.HERE, "x48_pick_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["pool"]: main_pool()
    elif a[1:2] == ["train"]: main_train(n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 2))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
