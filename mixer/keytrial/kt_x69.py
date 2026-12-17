#!/usr/bin/env python3
"""Key trial X69: six changes to how the key model is taught, two of them new, screened and then stacked.
Evaluation only: the models trained here are not shipped or published by this trial, and no audio, spectrograms
or trained numbers are committed. Plan written before any training of this trial.

WHY. Deckie gives a key on every song and is right on about two in three; Apple on the same public songs is
one to three points ahead, and nothing tried since X34 has moved the model itself by more than half a point.
The owner asked for the untried ideas to be run out, at least five tests, at least two of them new, before the
key model is updated. Every arm below keeps X34's round-1 recipe (the control's: the same music, pools,
passes, schedule, validation and stopping rule) and changes one thing. All but W leave the model itself as
shipped, so their files would drop into the reader that ships.

THE ARMS.
  M  mashups (new). A DJ's own test of a key: two songs in the same key can be played together. Half of the
     training clips are mixed with a second clip of the same mode, moved by whole semitones so the two share a
     key, at 0 to 6 dB below the first; the label is the shared key. Nothing but the key is common to the two,
     so the key is what is left to learn, and 7,800 recordings become millions of different mixes.
  B  bags (new). A song is read by averaging over all of it, but taught one 30-second window at a time, each
     window forced to give the song's key though X63 found that many windows of a song do not carry it. Here
     four windows of one song are scored together, averaged as the reader averages, and the song's label is
     asked of the average: 8 songs of 4 windows in place of 32 windows.
  E  averaged weights. The model kept is the running average of its weights over the last passes (decay 0.998
     a step), not the one pass that happened to score best on 188 validation clips.
  S  softened labels. A fifth of each label's weight is spread over the keys musicians count as near: the two a
     fifth away (a quarter each), the relative key (0.3) and the other mode on the same home note (0.2).
  A  stretch, tilt and mask. Each training window is stretched in time by up to 15 percent either way, tilted
     toward bass or treble, and half the time has a band of 4 to 16 bins silenced.
  W  whitened input. Each pitch bin's mean over the window is taken off before the model sees it, so a steady
     tone colour or equaliser setting is not there to learn.

THE SCREEN, fixed here. Each arm is trained on seeds 400 and 1 and read with its own lean and temperature; the
control is the same two seeds of EC, as in X60 and X61. The measure is theirs: exact key on the 7,370 clips of
MTG (1,270), GiantSteps Key (604), GTZAN (837) and F (4,659), by the first labels, every clip; the arm minus the
control, 95 percent interval of a paired bootstrap over clips (10,000 draws). HELPS if the interval is above
zero, HARMS if below, NOT SHOWN otherwise.

THE STACK, fixed here. Every arm whose difference in the screen is +0.3 points or more, shown or not, goes into
one recipe, trained on all four seeds: the candidate. Its measure is the same, against EC's four. Beside it,
deciding nothing: the home note; each set apart; of the keys shown, at as many keys as the control shows; keys a
fifth away; and the candidate against Apple on the songs Apple read (every song, and the candidate's surest 60
percent against all of Apple's keys). If no arm reaches +0.3 there is no stack and the control stands.

X71, added Dec 16 after four arms were screened and before the last two: none of the four moved the exact key,
but three (M, E, S) gave more right keys among the keys shown. X71's stack is every arm whose screen has the
keys shown at +0.3 points or better and the exact key not harmed, in one recipe on four seeds. Its measure is
the tables' column "of the keys shown, as many as the control", against the control's four models: HELPS, HARMS
or NOT SHOWN by the interval. Said beforehand: the arms were picked on these same clips with seeds 400 and 1,
so a HELPS here is weaker evidence than X69's own measure would have been; seeds 2 and 3 are new, the songs
are not.

  python kt_x69.py train <arms> <400|1|2|3> [--threads 1]   -> $DECKIE_KT_CACHE/x69_<arms>_<seed>.pt, .json (about 3 hours)
  python kt_x69.py read <arms> [--jobs 4]                    -> $DECKIE_KT_CACHE/x69_read_<arms>.npz
  python kt_x69.py tables                                    -> x69_six_changes_results.md
  python kt_x69.py stack                                     the arms the rule puts in the stack, once all six are screened
  python kt_x69.py selftest                                  the mixing, the bags, the soft labels and the windows, on made numbers
"""
import os, sys, json, time
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; ARMS = {"M": "mashups", "B": "bags", "E": "averaged weights", "S": "softened labels", "A": "stretch, tilt and mask", "W": "whitened input"}
EXTRA = {"P": "made pop songs (X72)", "R": "the repeat plane (X73)", "L": "the loop alone (X73)"}; NAME = {**ARMS, **EXTRA}; SCREEN = ("400", "1"); MIX_SHARE, MIX_DB = 0.5, 6.0; BAG = 4; DECAY = 0.998; SOFT = 0.2; STRETCH_BY, TILT, MASK = 0.15, 0.6, (4, 16); JOIN = 0.3
def pt(arms, seed): return os.path.join(CACHE, f"x69_{arms}_{seed}")

def near():
    """(24, 24): row k is how a label on key k is spread over the keys near it."""
    R = np.zeros((24, 24))
    for k in range(24):
        m, h = k // 12, k % 12; R[k, 12 * m + (h + 7) % 12] = 0.25; R[k, 12 * m + (h + 5) % 12] = 0.25
        R[k, (12 + (h + 9) % 12) if m == 0 else (h + 3) % 12] = 0.3; R[k, 12 * (1 - m) + h] = 0.2
    return R
def rot(t, s): return np.concatenate([np.roll(t[:12], s), np.roll(t[12:], s)])
def window(L, n_out, rng, arms):
    """One training window (n_out, bins) of a cropped spectrogram, stretched, tilted and masked under arm A."""
    m = int(round(n_out * (1 + rng.uniform(-STRETCH_BY, STRETCH_BY)))) if "A" in arms else n_out; n = L.shape[0]
    if n >= m: t0 = int(rng.integers(0, n - m + 1)); w = L[t0:t0 + m].astype(np.float32)
    else: w = np.resize(L, (m, L.shape[1])).astype(np.float32)
    if "A" in arms:
        if m != n_out:
            x = np.linspace(0, m - 1, n_out); lo = np.floor(x).astype(int); hi = np.minimum(lo + 1, m - 1); fr = (x - lo)[:, None].astype(np.float32); w = (1 - fr) * w[lo] + fr * w[hi]
        w = np.maximum(w + rng.uniform(-TILT, TILT) * np.linspace(-0.5, 0.5, w.shape[1], dtype=np.float32), 0)
        if rng.random() < 0.5: a = int(rng.integers(0, w.shape[1] - MASK[1])); w[:, a:a + int(rng.integers(MASK[0], MASK[1] + 1))] = 0
    return w
def mix(w, y, w2, y2, gain):
    """Two windows in the same key played together: magnitudes add; the label is the two labels by loudness."""
    return np.log1p(np.expm1(w.astype(np.float64)) + gain * np.expm1(w2.astype(np.float64))).astype(np.float32), ((y + gain * y2) / (1 + gain)).astype(np.float32)
def partner_shift(key, key2, lo, hi):
    """The whole-semitone shift in lo..hi that moves a clip in key2 to key (same mode), or None."""
    if key // 12 != key2 // 12: return None
    s = (key % 12 - key2 % 12) % 12
    return s if s <= hi else s - 12 if s - 12 >= lo else None

def net(arms):
    import kt_cnn as C
    if arms in ("R", "L"):
        import kt_x73 as K73
        return K73.net(arms)
    if "W" not in arms: return C.Net()
    class White(C.Net):
        def forward(self, x): return super().forward(x - x.mean(dim=2, keepdim=True))
    return White()

def train(arms, seed, threads):
    """kt_x37.train's loop (itself kt_x34's), with the arms' changes; one random generator, saved with the checkpoint."""
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = X.SEEDS[seed]; path = pt(arms, seed); R = torch.from_numpy(near().astype(np.float32))
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va]); tr_real = [r for r in real if r["group"] % 5 != 0]; H = len(tr_real)
    teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    pools = [tr_real, teach]; h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); t = C.BATCH - h
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); sizes = [h, t]; made_note = ""
    if "P" in arms:                                                   # X72: MADE of the teacher-labelled clips give way to made pop spans
        import kt_x72 as K72
        made = K72.rows(); pools.append(made); sizes = [h, t - K72.MADE, K72.MADE]; made_note = f" less {K72.MADE}, {K72.MADE} made spans of {len(made)}"
    tm = sum(n_ * minor(q) for n_, q in zip(sizes, pools)) / C.BATCH
    per_pass = (H + X4.PSEUDO_CAP + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass; bags = "B" in arms; nb = C.BATCH // BAG
    print(f"[{arms} seed {seed}] arms: {', '.join(NAME[a] for a in arms)}; a batch: {h} human-labelled of {H}, {t} teacher-labelled of {len(teach)}{made_note}; training mix {100 * tm:.1f} % minor", flush=True)
    if seed == "400": model = net(arms); torch.manual_seed(400); rng = np.random.default_rng(0)
    else: torch.manual_seed(ts); model = net(arms); rng = np.random.default_rng(ns)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    perm = [rng.permutation(len(q)) for q in pools]; at = [0] * len(pools); best = (-1, None, 0); k0 = 0; spent = 0.0
    avg = {k: v.clone() for k, v in model.state_dict().items()} if "E" in arms else None; shadow = net(arms) if "E" in arms else None
    if os.path.exists(path + ".ckpt"):
        z = torch.load(path + ".ckpt", weights_only=False); model.load_state_dict(z["model"]); opt.load_state_dict(z["opt"]); sched.load_state_dict(z["sched"])
        torch.set_rng_state(z["torch_rng"]); rng.bit_generator.state = z["np_rng"]; perm, at, best, k0, spent, avg = z["perm"], z["at"], z["best"], z["k"], z["spent"], z["avg"]
        print(f"[{arms} seed {seed}] going on from pass {k0 // per_pass}", flush=True)
    def draw(sizes):
        rows = []
        for i, (q, n) in enumerate(zip(pools, sizes)):
            if at[i] + n > len(q): perm[i], at[i] = rng.permutation(len(q)), 0
            rows += [q[j] for j in perm[i][at[i]:at[i] + n]]; at[i] += n
        return rows
    def make(rows, per):
        """per windows of each row, all at the row's one shift -> (len(rows) * per, 1, SNIP, bins), (len(rows), 24)."""
        Xb = np.zeros((len(rows) * per, 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32); keys = [int(r["target"].argmax()) for r in rows]
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); y = rot(r["target"], s).astype(np.float32); ws = [window(L, C.SNIP, rng, arms) for _ in range(per)]
            if "M" in arms and rng.random() < MIX_SHARE:
                key = 12 * (keys[i] // 12) + (keys[i] % 12 + s) % 12; cand = [j for j in range(len(rows)) if j != i and keys[j] // 12 == keys[i] // 12]
                if cand:
                    j = cand[int(rng.integers(0, len(cand)))]; s2 = partner_shift(key, keys[j], C.SHIFT_LO, C.SHIFT_HI); L2 = C.crop(rows[j]["L"], s2); g = float(10 ** (-rng.uniform(0, MIX_DB) / 20)); y2 = rot(rows[j]["target"], s2).astype(np.float32)
                    mixed = [mix(w, y, window(L2, C.SNIP, rng, arms), y2, g) for w in ws]; ws = [m[0] for m in mixed]; y = mixed[0][1]
            for p, w in enumerate(ws): Xb[i * per + p, 0] = w
            Y[i] = y
        return torch.from_numpy(Xb), torch.from_numpy(Y)
    t0 = time.time(); model.train()
    for k in range(k0 + 1, steps + 1):
        if bags:
            hb = (h * nb) // C.BATCH + (1 if (k * ((h * nb) % C.BATCH)) % C.BATCH < (h * nb) % C.BATCH else 0); Xb, Y = make(draw([hb, nb - hb]), BAG)   # 2 or 3 human-labelled songs of 8, 2.5 on average
            out = model(Xb).reshape(nb, BAG, 24).mean(1)
        else: Xb, Y = make(draw(sizes), 1); out = model(Xb)
        if "S" in arms: Y = (1 - SOFT) * Y + SOFT * (Y @ R)
        loss = -(Y * Fn.log_softmax(out, dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if avg is not None:
            with torch.no_grad():
                for name, v in model.state_dict().items(): avg[name] = v.clone() if not v.dtype.is_floating_point or "running_" in name else DECAY * avg[name] + (1 - DECAY) * v
        ep = k / per_pass
        if k % per_pass == 0 and (int(ep) % C.VAL_EVERY == 0 or k == steps):
            if avg is not None: shadow.load_state_dict(avg); judged = shadow
            else: judged = model
            acc = float((C.predict(judged, va).argmax(1) == yv).mean()); model.train()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in judged.state_dict().items()}, int(ep))
            print(f"[{arms} seed {seed}] pass {int(ep)} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {spent + time.time() - t0:.0f}s", flush=True)
            torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "torch_rng": torch.get_rng_state(), "np_rng": rng.bit_generator.state,
                        "perm": perm, "at": at, "best": best, "k": k, "spent": spent + time.time() - t0, "avg": avg}, path + ".ckpt.tmp"); os.replace(path + ".ckpt.tmp", path + ".ckpt")
    model.load_state_dict(best[1]); model.eval(); torch.save(model.state_dict(), path + ".pt")
    json.dump({"arms": arms, "human_per_batch": h, "teacher_per_batch": t, "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0], "seconds": spent + time.time() - t0, "steps": steps}, open(path + ".json", "w")); os.remove(path + ".ckpt")

# ---- reading ----------------------------------------------------------------------------------------------
def _read(job):
    arms, seed = job
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35
    torch.set_num_threads(1); m = net(arms); m.load_state_dict(torch.load(pt(arms, seed) + ".pt")); m.eval(); flat = None if any(c in arms for c in "WRL") else X4.folded(m)
    def whole(L126):                                                  # X4.shipped_scores' stretches, for a model the folded reader cannot hold
        n = L126.shape[0]; tot = np.zeros(24); ws = 0; a = 0
        with torch.no_grad():
            while a < n:
                k = min(X4.STRETCH, n - a)
                if k < X4.SHORTEST and a > 0: break
                tot += m(torch.from_numpy(np.ascontiguousarray(L126[a:a + k], dtype=np.float32))[None, None])[0].numpy().astype(np.float64) * k; ws += k; a += k
        return tot / ws
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat) if flat is not None else whole(C.crop(L.astype(np.float32)))); ld = lambda d, i: np.load(os.path.join(CACHE, d, i + ".npz"))["L"]
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name in ("gs", "mtg", "gtzan"): out[name] = np.array([one(ld("x7_gtzan" if name == "gtzan" else "feat", str(i))) for i in X.outside(name)[0]])
    return seed, out
def seeds_of(arms): return [s for s in X.ORDER if os.path.exists(pt(arms, s) + ".json")]
def main_read(arms, jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 4)) as p:
        for seed, out in p.imap_unordered(_read, [(arms, s) for s in seeds_of(arms)]):
            print(arms, seed, "read", flush=True)
            for k, v in out.items(): res[f"{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, f"x69_read_{arms}.npz"), **res)

# ---- tables -----------------------------------------------------------------------------------------------
def fifth(a, y): return ((a // 12) == (y // 12)) & np.isin((a % 12 - y % 12) % 12, (5, 7))
def main_tables():
    import glob, csv, kt_x4 as X4, kt_x35 as X35, kt_x45 as X45, kt_x63 as K63
    R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh); F = X35.have()
    lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm))); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"; lines = []; say = lines.append
    sets = (("mtg", "MTG"), ("gs", "GiantSteps Key"), ("gtzan", "GTZAN"), ("F", "F")); y = {k: np.array([s["y"] for s in F]) if k == "F" else np.asarray(X.outside(k)[1]) for k, _ in sets}
    Y = np.concatenate([y[k] for k, _ in sets]); which = np.concatenate([[k] * len(y[k]) for k, _ in sets])
    def ctl(k, s): return R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]
    def reader(raw, seeds, ln):
        sc = lambda k: (lambda a: a + np.concatenate([np.zeros(12), np.full(12, ln)]))(X.lsm(np.mean([raw(k, s) for s in seeds], axis=0)))
        T = X4.temperature(sc("va"), yv, wts); P = np.concatenate([np.exp(X.lsm(sc(k) / T)) for k, _ in sets]); return P.argmax(1), P.max(1)
    files = sorted(glob.glob(os.path.join(CACHE, "x69_read_*.npz"))); done = {os.path.basename(f)[9:-4]: np.load(f) for f in files}
    say("# Key trial X69: results (written by kt_x69.py tables)\n"); say("Arms: " + "; ".join(f"{a} {t}" for a, t in NAME.items()) + ". A reader of several letters is those arms in one recipe.\n")
    say("| reader | seeds | exact key, 7,370 clips: control | reader | reader minus control (the measure) | verdict | home note | MTG | GiantSteps Key | GTZAN | F | of the keys shown, as many as the control | a fifth away: control, reader | validation, pass stopped at |\n|---|---|---:|---:|---|---|---|---|---|---|---|---|---|---|")
    cand = None; screen = {}; sure = {}; rows = []
    for arms, Rd in done.items():
        have = [s for s in X.ORDER if f"{s}/F" in Rd.files]
        if all(s in have for s in SCREEN) and len(arms) == 1: rows.append((arms, Rd, list(SCREEN)))
        if len(have) == 4: rows.append((arms, Rd, have))
    for arms, Rd, seeds in rows:
        info = {s: json.load(open(pt(arms, s) + ".json")) for s in seeds}
        a, top = reader(lambda k, s: Rd[f"{s}/{k}"], seeds, lean(info[seeds[0]]["train_minor"])); c, ctop = reader(ctl, seeds, X.lean_of(1)); ok, cok = a == Y, c == Y; d = X.boot(ok, cok)
        shown = ctop >= 0.5; s2 = np.zeros(len(Y), bool); s2[np.argsort(-top, kind="stable")[:int(shown.sum())]] = True
        r = X45.boot_ratio((ok & s2).astype(float), s2.astype(float), (cok & shown).astype(float), shown.astype(float)); v = "HELPS" if d[1] > 0 else "HARMS" if d[2] < 0 else "NOT SHOWN"
        say(f"| {arms} | {', '.join(seeds)} | {pc(cok)} | {pc(ok)} | {fmt(d)} | {v} | {fmt(X.boot(a % 12 == Y % 12, c % 12 == Y % 12))} | " + " | ".join(fmt(X.boot(ok[which == k], cok[which == k])) for k, _ in sets)
            + f" | {pc(ok[s2])} against {pc(cok[shown])}, {fmt(r)} | {pc(fifth(c, Y))}, {pc(fifth(a, Y))} | " + "; ".join(f"{100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']}" for s in seeds) + " |")
        if len(seeds) == 2 and arms in ARMS: screen[arms] = d[0]; sure[arms] = (r[0], v)
        if len(seeds) == 4: cand = (arms, a, top, c)
    json.dump(screen, open(os.path.join(CACHE, "x69_screen.json"), "w")); joined = "".join(a for a in ARMS if screen.get(a, -9) >= JOIN)
    joined2 = "".join(a for a in ARMS if a in sure and sure[a][0] >= JOIN and sure[a][1] != "HARMS"); json.dump({"arms": joined2, "screened": sorted(sure)}, open(os.path.join(CACHE, "x71_stack.json"), "w"))
    say(f"\nThe stack by the rule (every screened arm at +{JOIN} or better): {joined or 'none'}." + ("" if len(screen) == len(ARMS) else f" Screened so far: {', '.join(sorted(screen)) or 'none'}."))
    say(f"\nX71's stack by its rule (keys shown +{JOIN} or better in the screen, exact key not harmed): {joined2 or 'none'}.")
    if cand is not None and cand[0] not in (joined, joined2, "P"): cand = None
    if cand is not None:                                              # the four-seed candidate against Apple, on the songs Apple read
        arms, a, top, c = cand; v2 = K63.fmakv2(); ap = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x36_clips_fmak.tsv")), delimiter="\t")}
        def named(v):
            try: q = kt.key_of(v) if v else None
            except Exception: q = None
            return -1 if q is None else q
        apple = {"F": np.array([named(ap.get(str(s["id"]), "")) for s in F])}
        for k, _ in sets[:3]: apple[k] = np.array([-1 if q is None else q for q in X.outside(k)[2]])
        A = np.concatenate([apple[k] for k, _ in sets]); Y2 = Y.copy(); Y2[which == "F"] = np.array([v2[str(s["id"])] for s in F])
        say(f"\n## The candidate ({arms}, four seeds) against Apple, on the songs Apple read\n\n| songs | labels | control | candidate | Apple | candidate minus Apple | candidate's surest 60 percent, right | all of Apple's keys |\n|---|---|---:|---:|---:|---|---:|---:|")
        for title, m, yy in [("F", (which == "F") & (A >= 0), Y2), ("F", (which == "F") & (A >= 0), Y)] + [(t, (which == k) & (A >= 0), Y) for k, t in sets[:3]] + [("all four sets", A >= 0, Y)]:
            i = np.where(m)[0]; top60 = i[np.argsort(-top[i], kind="stable")[:int(round(0.6 * len(i)))]]
            say(f"| {title} ({len(i)}) | {'corrected' if yy is Y2 else 'first'} | {pc(c[i] == yy[i])} | {pc(a[i] == yy[i])} | {pc(A[i] == yy[i])} | {fmt(X.boot(a[i] == yy[i], A[i] == yy[i]))} | {pc(a[top60] == yy[top60])} | {pc(A[i] == yy[i])} |")
    print("\n".join(lines)); open(os.path.join(kt.HERE, "x69_six_changes_results.md"), "w").write("\n".join(lines) + "\n")

def selftest():
    import kt_cnn as C
    rng = np.random.default_rng(1); R = near(); assert np.allclose(R.sum(1), 1) and R[0, 7] == 0.25 and R[0, 5] == 0.25 and R[0, 21] == 0.3 and R[0, 12] == 0.2 and R[21, 0] == 0.3 and R[14, 2] == 0.2
    for key in range(24):
        for key2 in range(24):
            s = partner_shift(key, key2, C.SHIFT_LO, C.SHIFT_HI)
            if key // 12 != key2 // 12: assert s is None
            else: assert C.SHIFT_LO <= s <= C.SHIFT_HI and (key2 % 12 + s) % 12 == key % 12
    t = np.zeros(24, np.float32); t[14] = 1; assert rot(t, 3).argmax() == 17 and rot(t, -4).argmax() == 22
    w = np.log1p(np.full((4, 6), 3.0, np.float32)); w2 = np.log1p(np.full((4, 6), 1.0, np.float32)); m, yy = mix(w, t, w2, t, 0.5); assert np.allclose(np.expm1(m), 3.5, atol=1e-4) and np.allclose(yy, t)
    L = rng.random((400, C.NB_MODEL)).astype(np.float32)
    assert window(L, C.SNIP, rng, "").shape == (C.SNIP, C.NB_MODEL) and window(L[:40], C.SNIP, rng, "").shape == (C.SNIP, C.NB_MODEL)
    for _ in range(50): a = window(L, C.SNIP, rng, "A"); assert a.shape == (C.SNIP, C.NB_MODEL) and a.min() >= 0 and np.isfinite(a).all()
    import torch
    for arms in ("", "W"):
        mdl = net(arms); mdl.eval(); x = torch.from_numpy(L[None, None, :150]); assert mdl(x).shape == (1, 24)
    mdl = net("W"); mdl.eval(); x = torch.from_numpy(L[None, None, :150])
    assert torch.allclose(mdl(x), mdl(x + 2.5), atol=1e-4)                                  # a steady offset is not seen
    nb = C.BATCH // BAG; h = 10; hs = [(h * nb) // C.BATCH + (1 if (k * ((h * nb) % C.BATCH)) % C.BATCH < (h * nb) % C.BATCH else 0) for k in range(1, 3201)]
    assert set(hs) == {2, 3} and abs(np.mean(hs) - 2.5) < 0.01, (set(hs), np.mean(hs))
    print("selftest passed")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d; ok = lambda s: s and all(c in NAME for c in s) and len(set(s)) == len(s)
    if len(a) > 2 and a[0] == "train" and ok(a[1]) and a[2] in X.ORDER: train(a[1], a[2], opt("--threads", 1))
    elif len(a) > 1 and a[0] == "read" and ok(a[1]): main_read(a[1], opt("--jobs", 4))
    elif a and a[0] == "tables": main_tables()
    elif a and a[0] == "stack":                                       # the letters the rule puts in the stack, once every arm is screened
        sc = json.load(open(os.path.join(CACHE, "x69_screen.json"))); print("".join(q for q in ARMS if sc.get(q, -9) >= JOIN) if len(sc) == len(ARMS) else "")
    elif a and a[0] == "selftest": selftest()
    else: print(__doc__)
