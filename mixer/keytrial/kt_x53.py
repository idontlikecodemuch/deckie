#!/usr/bin/env python3
"""Key trial X53: the readers we have, scored on the experts' sheets as the experts wrote them, beside the measure
we had. Evaluation only; nothing trained. Plan written before any score of this trial (X52, a count, had scored
the control alone on the sheets it could reach).

WHY. X50 and X52: the first GiantSteps sheet names the one right key on 59.5 percent of the clips its checkers
revised, one revised clip in four has no single key, and the annotators of both club sets wrote down what they
heard in a richer form than one of 24 keys. X37 to X49 were scored on plain one-key labels only. The owner keeps
both measures for now: the one we had, and the experts' own.

THE CLIPS OF THE EXPERT MEASURE (1,985). GiantSteps Key's 499 clips revised in the GiantSteps+ sheet (the 100
carried over unrevised and the 5 absent are left out), and all 1,486 clips of MTG's Beatport sheet, the 216 that
the test set of X5 to X51 set aside included (two keys, no major or minor, no key, or no key from Apple); their
spectrograms are made here as the others were. Both sets have been scored many times: a gain here is a lead.

HOW AN ANSWER IS SCORED ON IT. A key is right if it is any key the annotators listed for the clip; where they
wrote a home note with no major or minor ("A other"), any key on that home note is right; where they wrote no key
("X", unknown), any key shown is wrong and the right answer is to show none. Modal names count by their third.

THE TWO MEASURES, each reader against the control (EC, X34's four round-1 students) at as many keys as EC shows
by the shipped rule (0.5 and above), the reader's surest; percent right of the keys shown; 95 percent interval of
a paired bootstrap over clips (10,000 draws):
    A  the measure we had: MTG's 1,270 and GiantSteps Key's 604 clips by their first labels.
    B  the experts' measure: the 1,985 clips, scored as above.

THE READERS (all in the cache; the extra MTG clips are read here by the same models):
    EC, E2 (X34 round 2), EP (X43, notes first), EQ (X44, three stages), EK (X46, the stack), each four together
    with its own lean and temperature.
    EC with the club lean, two forms. The lean is the one a library that is 78.3 percent minor calls for (X25's
    club share, counted on FMAK's club genres on Dec 5 and never on these clips), in place of the shipped 55.2:
        L1  on every clip: what Deckie would do if told the library is club music.
        L2  only on the clips X25's rule (Deckie's own style tagger) sorted as club; the rest, and the 216 extra
            MTG clips, which were never sorted, keep the shipped lean: what could ship today.
      EC's temperature is kept.
    MODE OPEN, on EC and on L2: where no key reaches 0.5 but one home note does (its major and minor together),
    the answer is that home note with the mode left open. It adds answers and changes none. A mode-open answer is
    right if the home note is the home note of any listed key. Reported: how many answers it adds, how many of
    them are right, and which kinds of label they fall on.

ALSO REPORTED, deciding nothing: each reader by its own shipped rule (share shown, percent right); every clip
with a key or a home note (right by any listed key, the home note, mixable as in X52); MTG by the annotators'
confidence; the no-key clips left silent; Apple on the clips EC shows, where Apple's key is on hand.

WHAT FOLLOWS. No single verdict: each difference is HELPS (interval above zero), HARMS (below) or NOT SHOWN, on A
and on B apart. A reader or lean that helps on B and does not harm on A is what goes to a confirmation on clips
nobody has scored; one that helps on one and harms on the other is a question for the owner about which measure
is the goal.

  python kt_x53.py feats [--jobs 4]   -> the extra MTG clips' spectrograms in $DECKIE_KT_CACHE/feat
  python kt_x53.py read [--jobs 4]    -> $DECKIE_KT_CACHE/x53_read.npz
  python kt_x53.py tables             -> x53_expert_measure_results.md
"""
import os, sys, csv, json
import numpy as np
import kt, kt_x34 as X, kt_x52 as X52

CACHE = X.CACHE; DATA = os.environ.get("DECKIE_KT_DATA", ""); CLUB_SHARE = 198 / 253
READERS = {"EC": ("x34_read.npz", "r1_"), "E2": ("x34_read.npz", "r2_"), "EP": ("x43_read.npz", "P"), "EQ": ("x44_read.npz", "Q"), "EK": ("x46_read.npz", "K")}

def model_path(q, seed):
    import kt_x43 as X43, kt_x44 as X44, kt_x46 as X46
    return {"EC": lambda: X.pt(1, seed), "E2": lambda: X.pt(2, seed), "EP": lambda: X43.pt(seed), "EQ": lambda: X44.pt(seed), "EK": lambda: X46.pt(seed)}[q]()

def sheets():
    """the two sheets: id -> (alternatives, kind, confidence, revised)."""
    gp = {str(r["id"]).strip(): (X52.parse(r["global-key"]), str(r.get("confidence", "")).strip(), str(r.get("+", "")).strip() == "+") for r in kt.read_xlsx(os.path.join(DATA, "gsplus", "GiantSteps+.xlsx"))}
    bp = {str(r["id"]).strip(): (X52.parse(r["main_key"]), str(r.get("confidence", "")).strip(), True) for r in kt.read_xlsx(os.path.join(DATA, "mtg", "Beatport-EDM-Key-Dataset.xlsx"))}
    return gp, bp

def extra_ids():
    """MTG's sheet rows that are not among the 1,270 test clips, in the sheet's order."""
    have = set(map(str, X.outside("mtg")[0])); return [i for i in sheets()[1] if i not in have]

def _feat(i):
    import glob, key_parity as KP, kt_extract as KE
    out = os.path.join(CACHE, "feat", i + ".npz")
    if os.path.exists(out): return i, None
    f = glob.glob(os.path.join(DATA, "mtg", "audio", "audio", glob.escape(i) + " *"))
    if len(f) != 1: return i, f"{len(f)} files"
    try: np.savez_compressed(out, L=KE.logspec(KP.load44(f[0])[0]).astype(np.float16)); return i, None
    except Exception as ex: return i, str(ex)[:80]

def main_feats(jobs):
    from multiprocessing import Pool
    with Pool(jobs) as p:
        bad = [(i, e) for i, e in p.imap_unordered(_feat, extra_ids(), chunksize=4) if e]
    print(len(extra_ids()), "extra clips;", len(bad), "failed", bad[:5])

def _read(job):
    import torch, kt_cnn as C, kt_x4 as X4
    q, seed = job; torch.set_num_threads(1)
    m = C.Net(); m.load_state_dict(torch.load(model_path(q, seed) + ".pt")); m.eval(); flat = X4.folded(m)
    return q, seed, np.array([X.lsm(X4.shipped_scores(C.crop(np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"].astype(np.float32)), flat)) for i in extra_ids()])

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(jobs) as p:
        for q, seed, out in p.imap_unordered(_read, [(q, s) for q in READERS for s in X.ORDER]): res[f"{q}{seed}"] = out; print(q, seed, "read", flush=True)
    np.savez_compressed(os.path.join(CACHE, "x53_read.npz"), **res)

def main_tables():
    import kt_x4 as X4, kt_x43 as X43, kt_x44 as X44, kt_x45 as X45, kt_x46 as X46
    gp, bp = sheets(); ex = extra_ids(); RX = np.load(os.path.join(CACHE, "x53_read.npz")); sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh)
    lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm))); tmj = lambda f: json.load(open(f + ".json"))["train_minor"]
    leans = {"EC": X.lean_of(1), "E2": X.lean_of(2), "EP": lean(tmj(X43.pt(X.ORDER[0]))), "EQ": lean(tmj(X44.pt(X.ORDER[0]))), "EK": lean(tmj(X46.pt(X.ORDER[0])))}
    ig, yg, ag = X.outside("gs"); im, ym, am = X.outside("mtg"); ig, im = list(map(str, ig)), list(map(str, im))
    def scores(q, part):
        f, pre = READERS[q]; R = np.load(os.path.join(CACHE, f))
        a = X.lsm(np.mean([(RX[f"{q}{s}"] if part == "mtgx" else R[f"{pre}{s}/{part}"]) for s in X.ORDER], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(scores(q, "va"), yv, wts) for q in READERS}
    # the clips: (set, id, first label or -1, alternatives, confidence, Apple or -1, sorted club, in A, in B)
    sort = {r["id"]: r["kind"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x25_clips.tsv")), delimiter="\t")}
    meta = []
    for j, i in enumerate(ig): al, cf, rev = gp.get(i, ([], "", False)); meta.append(("gs", i, int(yg[j]), al, cf, int(ag[j]), sort.get(i) == "club", True, i in gp and rev))
    for j, i in enumerate(im): al, cf, _ = bp[i]; meta.append(("mtg", i, int(ym[j]), al, cf, int(am[j]), sort.get(i) == "club", True, True))
    for i in ex: al, cf, _ = bp[i]; meta.append(("mtgx", i, -1, al, cf, -1, False, False, True))
    n = len(meta); y1 = np.array([m[2] for m in meta]); inA = np.array([m[7] for m in meta]); inB = np.array([m[8] for m in meta]); club = np.array([m[6] for m in meta]); apple = np.array([m[5] for m in meta])
    alts = [m[3] for m in meta]; kinds = np.array([X52.kind(al) for al in alts]); conf = np.array([m[4] for m in meta]); isg = np.array([m[0] == "gs" for m in meta]); nokey = kinds == "no key"
    P = {q: np.concatenate([scores(q, "gs"), scores(q, "mtg"), scores(q, "mtgx")]) for q in READERS}
    extra = np.zeros(24); extra[12:] = float(np.log(CLUB_SHARE / (1 - CLUB_SHARE)) - np.log(sh / (1 - sh)))
    P["L1"] = P["EC"] + extra; P["L2"] = P["EC"] + np.where(club[:, None], extra[None, :], 0.0); T["L1"] = T["L2"] = T["EC"]
    names = {"EC": "EC (the control)", "E2": "E2 (round 2)", "EP": "EP (X43, notes first)", "EQ": "EQ (X44, three stages)", "EK": "EK (X46, the stack)",
             "L1": "EC, club lean on every clip", "L2": "EC, club lean on clips sorted club"}
    prob = {q: np.exp(X.lsm(P[q] / T[q])) for q in P}; ans = {q: prob[q].argmax(1) for q in P}; top = {q: prob[q].max(1) for q in P}
    okB = {q: np.array([X52.right(int(a), al) for a, al in zip(ans[q], alts)]) for q in P}; okA = {q: ans[q] == y1 for q in P}
    pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lines = []; say = lines.append
    def surest(q, mask, k): idx = np.where(mask)[0]; s = np.zeros(n, bool); s[idx[np.argsort(-top[q][idx], kind="stable")[:k]]] = True; return s
    def versus(q, mask, ok):
        c = (top["EC"] >= 0.5) & mask; s = surest(q, mask, int(c.sum())); d = X45.boot_ratio((ok[q] & s)[mask].astype(float), s[mask].astype(float), (ok["EC"] & c)[mask].astype(float), c[mask].astype(float))
        v = "HELPS" if d[1] > 0 else "HARMS" if d[2] < 0 else "not shown"; return f"{100 * ok[q][s].mean():.1f} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} | {v}"
    say("# Key trial X53: results (written by kt_x53.py tables)\n")
    say(f"Measure A: {inA.sum()} clips, first labels. Measure B: {inB.sum()} clips ({(inB & isg).sum()} revised GiantSteps Key, {(inB & ~isg).sum()} MTG), the experts' sheets as written. "
        f"The club lean adds {extra[12]:.3f} to every minor score. Clips sorted club: {(club & inA).sum()} of {inA.sum()}.\n")
    say("## The two measures: of the keys shown, percent right, each reader at as many keys as EC shows\n")
    say("| reader | A: right | minus EC | interval | | B: right | minus EC | interval | |\n|---|---:|---:|---|---|---:|---:|---|---|")
    cA, cB = (top["EC"] >= 0.5) & inA, (top["EC"] >= 0.5) & inB
    say(f"| {names['EC']} | {pc(okA['EC'][cA])} of {cA.sum()} shown ({pc(cA[inA])} percent) | | | | {pc(okB['EC'][cB])} of {cB.sum()} shown ({pc(cB[inB])} percent) | | | |")
    for q in ("E2", "EP", "EQ", "EK", "L1", "L2"): say(f"| {names[q]} | {versus(q, inA, okA)} | {versus(q, inB, okB)} |")
    say("\n## Each reader by its own shipped rule (0.5 and above)\n")
    say("| reader | A: shown | of them right | B: shown | of them right | B, no-key clips left silent | B, MTG confident: shown | right | B, GiantSteps revised: shown | right |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    c2 = inB & ~isg & (conf == "2"); gr = inB & isg
    for q in names:
        s = top[q] >= 0.5; f = lambda m, ok: f"{pc(s[m])} | {pc(ok[q][s & m])}"
        say(f"| {names[q]} | {f(inA, okA)} | {f(inB, okB)} | {pc(~s[inB & nokey])} of {(inB & nokey).sum()} | {f(c2, okB)} | {f(gr, okB)} |")
    say("\n## Every clip of measure B that has a key or a home note\n")
    say("| reader | n | right by any listed key | home note | mixable | says minor |\n|---|---:|---:|---:|---:|---:|")
    kb = inB & ~nokey
    for q in names:
        home = np.array([any(int(a) % 12 == p for p, _ in al) for a, al in zip(ans[q], alts)]); mix = np.array([X52.mixable(int(a), al) for a, al in zip(ans[q], alts)])
        say(f"| {names[q]} | {kb.sum()} | {pc(okB[q][kb])} | {pc(home[kb])} | {pc(mix[kb])} | {pc(ans[q][kb] >= 12)} |")
    hasap = apple >= 0; okap = np.array([X52.right(int(a), al) for a, al in zip(apple, alts)])
    say(f"\nApple, where its key is on hand ({(kb & hasap).sum()} of these clips): right by any listed key {pc(okap[kb & hasap])}; EC on the same clips {pc(okB['EC'][kb & hasap])}, L1 {pc(okB['L1'][kb & hasap])}, L2 {pc(okB['L2'][kb & hasap])}. "
        f"On the clips EC shows a key ({(cB & hasap).sum()}): Apple {pc(okap[cB & hasap])}, EC {pc(okB['EC'][cB & hasap])}.\n")
    say("## MTG by the annotators' confidence, measure B's scoring\n")
    say("| confidence | n | EC shows | right | L1 shows | right | L2 shows | right |\n|---|---:|---:|---:|---:|---:|---:|---:|")
    for c in ("2", "1", "0"):
        m = inB & ~isg & (conf == c); say(f"| {c} | {m.sum()} | " + " | ".join(f"{pc((top[q] >= 0.5)[m])} | {pc(okB[q][(top[q] >= 0.5) & m])}" for q in ("EC", "L1", "L2")) + " |")
    say("\n## Mode open: a home note with no major or minor, where no key reaches 0.5 but a home note does\n")
    say("| reader | keys shown | right | mode-open answers added | their home note right | any answer given | on one-key clips | on both-thirds clips | on no-major-or-minor clips | on two-home-note clips | on no-key clips |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    homes = [set(p for p, _ in al) for al in alts]
    for q in ("EC", "L2"):
        ph = prob[q][:, :12] + prob[q][:, 12:]; hn = ph.argmax(1); s = top[q] >= 0.5; mo = ~s & (ph.max(1) >= 0.5); hr = np.array([int(h) in hs for h, hs in zip(hn, homes)])
        k = lambda name: f"{(mo & inB & (kinds == name)).sum()} of {(inB & (kinds == name)).sum()}"
        one = inB & np.isin(kinds, ["one key, major", "one key, minor"])
        say(f"| {names[q]} | {(s & inB).sum()} | {pc(okB[q][s & inB])} | {(mo & inB).sum()} | {pc(hr[mo & inB])} | {pc((s | mo)[inB])} | {(mo & one).sum()} of {one.sum()} | {k('two keys, one home note (both thirds)')} | "
            f"{k('a home note, no major or minor')} | {k('two keys, two home notes')} | {k('no key')} |")
    open(os.path.join(kt.HERE, "x53_expert_measure_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["feats"]: main_feats(n("--jobs", 4))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
