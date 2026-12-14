#!/usr/bin/env python3
"""Key trial X63: a song's opening as Deckie's own second opinion. A change to how a song is read, not to the
model: nothing is trained. Evaluation only; nothing that ships changes here.

WHAT WAS SEEN BEFORE THIS PLAN (Dec 14, 2026; a look on F, the fresh Free Music Archive songs, from the cached
spectrograms and the control's four models). Deckie reads a whole song and weighs every moment alike. Read in
20-second pieces, the first piece alone gives the song's key as often as all the rest together (65.9 percent of
exact keys by the corrected sheet against 67.4 for the whole song), and each later tenth of the song is worse than
the one before, down to 52 at the end. The opening and the rest give different keys on 36 percent of songs, and
the label is as often the one's as the other's (38 and 35 percent): two readings about equally good and wrong in
different places, which is what made Apple's reader worth having as a second opinion (X56, X57) and what none of
Deckie's differently taught models is (they agree on 95 percent). With the first piece counted nine times (its own
weight and eight more, so that it counts about as much as the rest of a median song), exact keys on all 4,659
songs go from 67.4 to 71.4 (+4.1, +3.1 to +5.0); the extra weight was chosen on X58's half A (2,161 songs) from
2, 4, 8, 16, 32, and on half B (1,813 songs) it gives +3.4 (+1.9 to +5.0), every style gaining. On the songs
Apple read, Deckie goes from 3.0 points behind Apple to level (+0.7, -0.6 to +1.9). On excerpts cut from inside
songs (GiantSteps Key, MTG) the first piece is no better than the others, so it is the song's opening that
carries this, not the reading. Both halves of F were seen in the look: F is where the rule was found, and what
this script writes about F is that look made repeatable, with no verdict.

THE RULE, fixed here. A song is cut into pieces of 20 seconds from its start (a last piece shorter than 10
seconds is dropped; a shorter last piece is replaced by the song's final 20 seconds). Each piece is read as a
whole song is. The song's 24 scores are the weighted mean of the pieces' log-probabilities, the first piece with
weight 9 and every other with weight 1, made to sum to one. A song of one piece is read as now. Nothing else
changes: the same model file, lean, temperature and 0.5 rule.

THE TEST, fixed here, on songs the rule has never touched: the owner's own library, on the owner's Mac, by the
main session, once. X30's strict full-key songs that have a stored reading by the shipped file, an Apple key and
a kind (table A of X57, 228 songs when X57 ran). Each file is decoded as X30 decodes it and its pieces are read
by the shipped reader with the published file (deckie-keyparity --learned, the file's SHA-256 checked), as X30
reads whole songs. The library is read and never written; the pieces' readings stay in OWN/x63; only totals and
percentages are printed or written; nothing leaves the Mac.
  The measure: the right key on every song, the opening-weighted reading minus the stored whole-song reading, 95
  percent interval of a paired bootstrap over songs (10,000 draws, seed 20261214).
  HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
  With some 230 songs the interval is about four points either way: a gain of the size seen on F can end NOT
  SHOWN here, and that would not undo F. A HARMS would.
Also reported, deciding nothing: the pieces weighed alike (it should give the stored reading's key on nearly
every song); the home note; the keys shown at 0.5 and the surest 80 percent, against all of Apple's keys and
against Apple on the same songs; the same without the Hooktheory-only songs; songs sorted club apart (club
tracks often open on drums alone); how often the opening and the rest agree and how often the key is right there.

WHAT FOLLOWS. HELPS: the rule is a candidate for the shipped reader (a few lines where the song's scores are
averaged), the owner's decision; and the opening-and-rest agreement is tried as the rule for which keys to show.
NOT SHOWN: F's gain stands as found on F; more labelled full songs are needed to settle it. HARMS: the rule fits
how F was labelled and not the owner's music, and is dropped.

  python kt_x63.py read [--jobs 3]    F by pieces, the control's four models and X55's four -> $CACHE/x63_read.npz
  python kt_x63.py tables             the look on F made repeatable -> x63_opening_look.md
  python kt_x63.py own                on the owner's Mac: the pieces of each scored song -> OWN/x63/pieces.tsv
  python kt_x63.py own-tables         on the owner's Mac: totals -> x63_own_library_results.md
  python kt_x63.py selftest           anywhere: the cutting, the pooling and the table code on made-up numbers
The corrected sheet (FMAKv2, Zenodo record 12759100, fmakv2.csv) is read from $DECKIE_KT_DATA/fmakv2/fmakv2.csv.
"""
import os, sys, csv, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); PIECE_S = 20; EXTRA = 8; SEED, DRAWS = 20261214, 10000
RESULTS_OWN = os.path.join(HERE, "x63_own_library_results.md")

def cuts(n, N):
    """starts of the pieces of N in a song of n (frames or samples)."""
    return list(range(0, max(n - N // 2, 1), N))

def piece(x, a, N): return x[a:a + N] if a + N <= len(x) or a == 0 else x[max(len(x) - N, 0):]

def lsm(a): a = a - a.max(-1, keepdims=True); return a - np.log(np.exp(a).sum(-1, keepdims=True))

def pool(logp, extra=EXTRA):
    """(pieces, 24) log-probabilities -> the song's (24,) log-probabilities, the first piece weighing 1 + extra."""
    w = np.ones(len(logp)); w[0] += extra; return lsm((w[:, None] * logp).sum(0) / w.sum())

def boot(a, b, seed=SEED):
    a, b = np.asarray(a, float), np.asarray(b, float); n = len(a); J = np.random.default_rng(seed).integers(0, n, (DRAWS, n)); d = a[J].mean(1) - b[J].mean(1)
    return 100 * (a.mean() - b.mean()), 100 * np.percentile(d, 2.5), 100 * np.percentile(d, 97.5)

def boot_ratio(n1, d1, n2, d2, seed=SEED):
    n = len(n1); J = np.random.default_rng(seed).integers(0, n, (DRAWS, n))
    with np.errstate(invalid="ignore", divide="ignore"): b = n1[J].sum(1) / d1[J].sum(1) - n2[J].sum(1) / d2[J].sum(1)
    b = b[np.isfinite(b)]; return 100 * (n1.sum() / d1.sum() - n2.sum() / d2.sum()), 100 * np.percentile(b, 2.5), 100 * np.percentile(b, 97.5)

fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"
pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""

# ------------------------------------------------------------------------------------------------ F, in the cloud
def _read(job):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x34 as X, kt_x35 as X35, kt_x55 as X55
    torch.set_num_threads(1); flats = {"EC": [], "EO": []}; N = PIECE_S * 5
    for q, path in (("EC", lambda s: X.pt(1, s)), ("EO", X55.pt)):
        for seed in X.ORDER: m = C.Net(); m.load_state_dict(torch.load(path(seed) + ".pt")); m.eval(); flats[q].append(X4.folded(m))
    out = {}
    for sid in job:
        L = C.crop(np.load(X35.feat(sid))["L"].astype(np.float32))
        for q in flats: out[q + sid] = np.array([np.mean([X.lsm(X4.shipped_scores(piece(L, a, N), f)) for f in flats[q]], axis=0) for a in cuts(L.shape[0], N)], np.float32)
    return out

def main_read(jobs):
    from multiprocessing import Pool
    import kt_x34 as X, kt_x35 as X35
    ids = [str(s["id"]) for s in X35.have()]; res = {}
    with Pool(jobs) as p:
        for k, out in enumerate(p.imap_unordered(_read, [ids[i::64] for i in range(64)]), 1): res.update(out); print(k, "of 64", flush=True)
    np.savez_compressed(os.path.join(X.CACHE, "x63_read.npz"), **res)

def fmakv2():
    import kt
    pcs = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
    return {str(r["track_id"]).strip(): pcs[r["key_and_mode"].split()[0]] + (12 if r["key_and_mode"].split()[1].lower() == "minor" else 0) for r in csv.DictReader(open(os.path.join(kt.DATA, "fmakv2", "fmakv2.csv")))}

def main_tables():
    import collections, kt, kt_x34 as X, kt_x55 as X55, kt_x58 as K8
    Z = np.load(os.path.join(X.CACHE, "x63_read.npz")); F, ap, inA, inB = K8.split(); ids = [str(s["id"]) for s in F]; y1 = np.array([s["y"] for s in F]); v2 = fmakv2(); y2 = np.array([v2[i] for i in ids])
    sh = X.share(); tm = json.load(open(X55.pt(X.ORDER[0]) + ".json"))["train_minor"]; leans = {"EC": X.lean_of(1), "EO": float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))}
    style = np.array([s["style"] for s in F]); has = ap >= 0; lines = []; say = lines.append
    say("# Key trial X63: the look on F (written by kt_x63.py tables; no verdict, the test is on the owner's library)\n")
    say(f"F: {len(ids)} songs read in pieces of {PIECE_S} seconds, the first piece weighing {1 + EXTRA}. Half A {int(inA.sum())} songs (where the weight was chosen), half B {int(inB.sum())}; both were seen before the plan. EC the control's four models, EO X55's four (open-licensed club music heard). The corrected sheet is FMAKv2's ({int((y1 != y2).sum())} labels differ).\n")
    for q in ("EC", "EO"):
        lean = np.zeros(24); lean[12:] = leans[q]; P = [Z[q + i] for i in ids]
        def keys(extra): S = np.array([pool(p, extra) + lean for p in P]); return S.argmax(1), np.exp(lsm(S)).max(1)
        a0, t0 = keys(0); a1, t1 = keys(EXTRA); first = np.array([(p[0] + lean).argmax() for p in P]); rest = np.array([(lsm(p[1:].mean(0)) + lean).argmax() if len(p) > 1 else (p[0] + lean).argmax() for p in P]); agree = first == rest
        say(f"## {q}\n\n| songs | sheet | every piece alike | the first piece alone | opening-weighted | opening-weighted minus alike | Apple | opening-weighted minus Apple |\n|---|---|---:|---:|---:|---|---:|---|")
        for name, m in (("all of F", np.ones(len(ids), bool)), ("half A", inA), ("half B", inB), ("in neither half (no key from Apple)", ~(inA | inB))):
            for sheet, y in (("corrected", y2), ("first", y1)):
                mm = m & has; say(f"| {name} ({int(m.sum())}) | {sheet} | {pc((a0 == y)[m])} | {pc((first == y)[m])} | {pc((a1 == y)[m])} | {fmt(boot((a1 == y)[m], (a0 == y)[m]))} | {pc((ap == y)[mm])} | {fmt(boot((a1 == y)[mm], (ap == y)[mm])) if mm.any() else ''} |")
        say("\n| style | songs | every piece alike | opening-weighted | change (corrected sheet) |\n|---|---:|---:|---:|---:|")
        for st, n in collections.Counter(style).most_common():
            m = style == st
            if n >= 50: say(f"| {st} | {n} | {pc((a0 == y2)[m])} | {pc((a1 == y2)[m])} | {100 * ((a1 == y2)[m].mean() - (a0 == y2)[m].mean()):+.1f} |")
        say(f"\nThe opening and the rest of the song give the same key on {pc(agree)} percent of songs; there the opening-weighted key is right on {pc((a1 == y2)[agree])} (corrected sheet). Where they differ the label is the opening's key on {pc((first == y2)[~agree])} percent and the rest's on {pc((rest == y2)[~agree])}; Apple's key is the opening's on {pc((first == ap)[~agree & has])} and the rest's on {pc((rest == ap)[~agree & has])}.\n")
        say("| of the keys shown (corrected sheet) | every piece alike | opening-weighted | Apple on the opening-weighted reading's songs |\n|---|---:|---:|---:|")
        for cov in (0.70, 0.75, 0.80, 0.85):
            k = int(round(cov * has.sum())); idx = np.where(has)[0]; o0 = idx[np.argsort(-t0[idx], kind="stable")[:k]]; o1 = idx[np.argsort(-t1[idx], kind="stable")[:k]]
            say(f"| the surest {int(100 * cov)} percent of the {int(has.sum())} songs Apple read | {pc((a0 == y2)[o0])} | {pc((a1 == y2)[o1])} | {pc((ap == y2)[o1])} |")
        say(f"\nAll of Apple's keys on those {int(has.sum())} songs: {pc((ap == y2)[has])} percent right (corrected sheet).\n")
    open(os.path.join(HERE, "x63_opening_look.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

# ------------------------------------------------------------------------------------------------ the owner's library, on the Mac
def own_dir():
    import kt_x30 as X30
    d = os.path.join(X30.own(), "x63"); os.makedirs(d, exist_ok=True); return d

def main_own():
    """Each scored, located song: decoded as X30 decodes it, cut into pieces, each piece read by the shipped reader."""
    import struct, subprocess, hashlib, kt_x30 as X30
    cfg = X30.config(); tool, model = os.environ.get("KT_X30_TOOL") or cfg["tool"], cfg["model"]
    if tool == "build": tool = X30.build_tool()
    if hashlib.sha256(open(model, "rb").read()).hexdigest() != X30.MODEL_SHA256: sys.exit("the model's file is not the published one")
    sheet = os.path.join(own_dir(), "pieces.tsv"); done = set(); want = {s[0] for s in X30.scored_songs()}
    if os.path.exists(sheet): done = {r["song"] for r in csv.DictReader(open(sheet), delimiter="\t")}
    else:
        with open(sheet, "w", newline="") as fh: csv.writer(fh, delimiter="\t", lineterminator="\n").writerow(["song", "piece", "pieces"] + [f"p{k}" for k in range(24)])
    todo = [(s, p) for s, p in X30.located().items() if s in want and s not in done]; N = PIECE_S * 44100
    proc = subprocess.Popen([tool, "--learned", model], stdin=subprocess.PIPE, stdout=subprocess.PIPE); bad = 0
    with open(sheet, "a", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        for n, (sid, path) in enumerate(todo, 1):
            y, how = X30.decode44(path); starts = cuts(len(y), N); rows = []
            for j, a in enumerate(starts):
                seg = np.ascontiguousarray(piece(y, a, N), dtype="<f4"); proc.stdin.write(struct.pack("<q", len(seg))); proc.stdin.write(seg.tobytes()); proc.stdin.flush()
                f = proc.stdout.readline().decode().rstrip("\n").split("\t")
                if len(f) != 26: rows = None; break
                rows.append([sid, j, len(starts)] + f[2:])
            if rows is None: bad += 1; continue
            w.writerows(rows); fh.flush()                                   # a song's pieces are written together, so a stopped run leaves whole songs
            if n % 25 == 0: print(f"pieces {n}/{len(todo)}", flush=True)
    proc.stdin.close(); print(f"pieces: {len(todo) - bad} songs read this run, {bad} not read")

def own_tables(y, ap, stored, P, club, say):
    """y, ap: (n,) keys; stored: (n, 24) the stored whole-song probabilities; P: list of (pieces, 24) probabilities; club: (n,) bool. Totals only."""
    logs = [np.log(np.asarray(p, float) + 1e-30) for p in P]; S0 = np.array([pool(l, 0) for l in logs]); S1 = np.array([pool(l, EXTRA) for l in logs])
    a_s, t_s = stored.argmax(1), stored.max(1); a0 = S0.argmax(1); a1, t1 = S1.argmax(1), np.exp(S1).max(1); n = len(y)
    first = np.array([l[0].argmax() for l in logs]); rest = np.array([lsm(l[1:].mean(0)).argmax() if len(l) > 1 else l[0].argmax() for l in logs]); agree = first == rest
    say(f"{n} songs; pieces a song, median {int(np.median([len(l) for l in logs]))}. Apple's keys are right on {pc(ap == y)} percent. The pieces weighed alike give the stored reading's key on {pc(a0 == a_s)} percent of songs.\n")
    say("| measure | stored whole-song reading | pieces alike | opening-weighted | opening-weighted minus stored | Apple |\n|---|---:|---:|---:|---|---:|")
    d = boot(a1 == y, a_s == y); say(f"| right key, every song (the measure) | {pc(a_s == y)} | {pc(a0 == y)} | {pc(a1 == y)} | {fmt(d)} | {pc(ap == y)} |")
    say(f"| home note, every song | {pc(a_s % 12 == y % 12)} | {pc(a0 % 12 == y % 12)} | {pc(a1 % 12 == y % 12)} | {fmt(boot(a1 % 12 == y % 12, a_s % 12 == y % 12))} | {pc(ap % 12 == y % 12)} |")
    for name, m in (("songs sorted club", club), ("songs not sorted club", ~club)):
        if m.sum() >= 10: say(f"| right key, {name} ({int(m.sum())}) | {pc((a_s == y)[m])} | {pc((a0 == y)[m])} | {pc((a1 == y)[m])} | {fmt(boot((a1 == y)[m], (a_s == y)[m]))} | {pc((ap == y)[m])} |")
    say("\n| keys shown | reading | songs shown, percent | of them right | minus all of Apple's keys | Apple on the same songs |\n|---|---|---:|---:|---|---:|")
    one = np.ones(n); k80 = int(round(0.8 * n))
    def top_k(t): s = np.zeros(n, bool); s[np.argsort(-t, kind="stable")[:k80]] = True; return s
    for rule, s_s, s_1 in (("0.5 and above (the shipped rule)", t_s >= 0.5, t1 >= 0.5), ("the surest 80 percent", top_k(t_s), top_k(t1)), ("the surest 80 percent, songs where opening and rest agree first", None, top_k(t1 + 2.0 * agree))):
        for nm, a, s in (("stored", a_s, s_s), ("opening-weighted", a1, s_1)):
            if s is None or not s.any(): continue
            say(f"| {rule} | {nm} | {pc(s)} | {pc((a == y)[s])} | {fmt(boot_ratio(((a == y) & s).astype(float), s.astype(float), (ap == y).astype(float), one))} | {pc((ap == y)[s])} |")
    say(f"\nThe opening and the rest give the same key on {pc(agree)} percent of songs; the opening-weighted key is right there on {pc((a1 == y)[agree])} percent and Apple's on {pc((ap == y)[agree])}.")
    return d

def main_own_tables():
    import kt_x30 as X30
    own = X30.own(); stored = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(own, "deckie.tsv")), delimiter="\t")}
    apple = {r["song"]: r["apple"] for r in csv.DictReader(open(os.path.join(own, "apple.tsv")), delimiter="\t")}; style = json.load(open(os.path.join(own, "style.json")))
    pieces = {}
    for r in csv.DictReader(open(os.path.join(own_dir(), "pieces.tsv")), delimiter="\t"): pieces.setdefault(r["song"], {})[int(r["piece"])] = [float(r[f"p{k}"]) for k in range(24)]
    pieces = {s: [v[j] for j in sorted(v)] for s, v in pieces.items()}
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs() if s[0] in pieces]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}
    lines = ["# Key trial X63: results on the owner's library (written by kt_x63.py own-tables on the owner's Mac; totals only)", ""]; verdict = None
    for title, sel in (("A. All the strict full-key songs (the measure)", songs), ("B. Without the songs whose only label is from Hooktheory", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        rows = [(i, k, l) for i, k, l in sel if i in stored and X30.key_of_name(apple.get(i)) is not None and i in style]          # table_data's own filter, to keep the songs' ids in its order
        D = X30.table_data(sel, stored, apple, style); full = D["kind"] == "key"; assert len(rows) == len(D["y"])
        P = [pieces[i] for (i, _, _), f in zip(rows, full) if f]; lines += [f"## {title}", ""]
        if not full.any(): lines += ["no songs", ""]; continue
        v = own_tables(D["y"][full], D["apple"][full], D["P"]["shipped"][full], P, (D["style"] == "club")[full], lines.append); lines.append("")
        if verdict is None: verdict = v
    word = "HELPS" if verdict[1] > 0 else "HARMS" if verdict[2] < 0 else "NOT SHOWN"
    lines.append(f"**Verdict by the plan: {word}** (table A, right key on every song, the opening-weighted reading minus the stored whole-song reading {fmt(verdict)}).")
    open(RESULTS_OWN, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

def selftest():
    assert cuts(1000, 100) == list(range(0, 1000, 100)) and cuts(1040, 100) == list(range(0, 1000, 100)) and cuts(1060, 100) == list(range(0, 1100, 100)) and cuts(30, 100) == [0]
    x = np.arange(1060); assert len(piece(x, 1000, 100)) == 100 and piece(x, 1000, 100)[-1] == 1059 and len(piece(np.arange(30), 0, 100)) == 30
    lp = lsm(np.random.default_rng(0).normal(size=(5, 24))); assert np.allclose(pool(lp, 0), lsm(lp.mean(0))) and np.allclose(np.exp(pool(lp)).sum(), 1)
    one = lsm(np.eye(24)[3][None] * 5.0); many = lsm(np.tile(np.eye(24)[7] * 1.0, (8, 1))); both = np.vstack([one, many]); assert pool(both, 0).argmax() == 7 and pool(both, EXTRA).argmax() == 3
    rng = np.random.default_rng(1); n = 120; y = rng.integers(0, 24, n); ap = np.where(rng.random(n) < 0.7, y, (y + 7) % 24)
    def probs(k, sure): p = np.full(24, (1 - sure) / 23); p[k] = sure; return p
    P = []; stored = []
    for i in range(n):
        body = y[i] if rng.random() < 0.6 else (y[i] + 5) % 24; opening = y[i] if rng.random() < 0.7 else (y[i] + 1) % 24
        P.append([probs(opening, 0.8)] + [probs(body, 0.6)] * 9); stored.append(probs(body, 0.6))
    out = []; d = own_tables(y, ap, np.array(stored), P, rng.random(n) < 0.3, out.append); print("\n".join(out)); assert d[0] > 0 and len(out) > 8
    print("selftest passed")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    if a[:1] == ["read"]: main_read(opt("--jobs", 3))
    elif a[:1] == ["tables"]: main_tables()
    elif a[:1] == ["own"]: main_own()
    elif a[:1] == ["own-tables"]: main_own_tables()
    elif a[:1] == ["selftest"]: selftest()
    else: print(__doc__)
