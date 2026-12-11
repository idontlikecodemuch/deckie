#!/usr/bin/env python3
"""Key trial X54: has the key model simply never heard club music? A diagnostic. Evaluation only: the models
trained here are never shipped and never published, and no audio, spectrograms or trained numbers are committed.
Plan written before any training of this trial.

WHY. Every recipe from X37 to X51 ends where the control ends, and half the labelled music is worth half a point
(X51). But what the model learns from is 710 Freesound loops, 371 archive songs and 48 preludes and fugues with a
person's label, and 5,114 archive songs and 1,748 loops with the teacher's. In the whole open archive about 500
tracks carry a club genre tag. The clips it is scored on are released club tracks. X51 took away music of the kind
it has; nothing yet has given it music of the kind it is tested on.

THE TEST. Unlabelled club music, labelled by the model itself. MTG's 1,486 Beatport clips, no label of theirs
read: the control's four key models (EC, shipped lean and temperature) label them, and the clips where EC shows a
key (0.5 and above) become a third pool with EC's probabilities as the target, as the teacher's pool is made.
X34's round-1 recipe otherwise, six of the teacher-labelled places in each batch going to that pool (the six
places X37 and X40 used): 10 human-labelled, 6 club clips, 16 teacher-labelled. Four seeds, read together (EU),
each group with its own lean.
The clips it is scored on are GiantSteps Key's, which no model here has heard in any form. MTG and GiantSteps Key
share no recording (36 artist names are in both).

THE MEASURE, fixed here: GiantSteps Key's revised clips that have a key or a home note (496), X53's scoring (any
listed key is right), every clip, EU minus EC, 95 percent interval of a paired bootstrap over clips (10,000
draws). HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: the same by the first labels (604 clips); of the keys shown at as many keys as
EC shows, on both; the home note; both readers with X53's club lean on every clip; Apple on the same clips; MTG
itself (heard without labels, so not a test).

WHAT FOLLOWS. HELPS: the model is short of club music, not of labels, and unlabelled club music is enough to
teach it. Then the question is where a shipped model may get such music (open-licensed club tracks in number, or
a decision of the owner's about what a shipped model may hear), and the reverse direction is run to confirm.
NOT SHOWN: hearing the style without labels is not what is missing either.

  python kt_x54.py train <400|1|2|3> [--threads 1]  -> $DECKIE_KT_CACHE/x54_<seed>.pt, .json
  python kt_x54.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x54_read.npz
  python kt_x54.py tables                            -> x54_club_unlabelled_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; PER_BATCH = 6
def pt(seed): return os.path.join(CACHE, f"x54_{seed}")

def club_pool():
    """MTG's clips with EC's own answer as a soft target, where EC shows a key. No label of the set is read."""
    import kt_x4 as X4, kt_x53 as X53
    R = np.load(os.path.join(CACHE, "x34_read.npz")); RX = np.load(os.path.join(CACHE, "x53_read.npz")); sh = X.share(); va, yv = X.validation()
    def ec(k, src): a = X.lsm(np.mean([src(s, k) for s in X.ORDER], axis=0)).copy(); a[:, 12:] += X.lean_of(1); return a
    T = X4.temperature(ec("va", lambda s, k: R[f"r1_{s}/{k}"]), yv, X4.lean_weights(yv, sh))
    ids = list(map(str, X.outside("mtg")[0])) + X53.extra_ids(); P = np.concatenate([ec("mtg", lambda s, k: R[f"r1_{s}/{k}"]), ec("x", lambda s, k: RX[f"EC{s}"])])
    p = np.exp(X.lsm(P / T)); rows = []
    for i, q in zip(ids, p):
        if q.max() >= 0.5: rows.append({"id": i, "L": np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"], "target": q.astype(np.float32)})
    return rows, len(ids)

def main_train(seed, threads):
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    club, total = club_pool(); h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(club) + t * minor(teach)) / C.BATCH
    print(f"[club seed {seed}] a batch: {h} human-labelled of {H}, {m} of {len(club)} club clips EC shows a key on (of {total}; {100 * minor(club):.1f} % minor), {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("club", seed, threads, [tr_real, club, teach], [h, m, t], pt(seed), {"human_per_batch": h, "club_per_batch": m, "club": len(club), "club_of": total, "train_minor": tm})

def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4
    torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); out = {"va": np.array([one(r["L"]) for r in X.validation()[0]])}
    for name in ("gs", "mtg"): out[name] = np.array([one(np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"]) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 4)) as p:
        for seed, out in p.imap_unordered(_read, list(X.ORDER)):
            print("U", seed, "read", flush=True)
            for k, v in out.items(): res[f"U{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x54_read.npz"), **res)

def main_tables():
    import kt_x4 as X4, kt_x45 as X45, kt_x52 as X52, kt_x53 as X53
    R = np.load(os.path.join(CACHE, "x54_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh)
    info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in X.ORDER}; tm = info[X.ORDER[0]]["train_minor"]
    leans = {"EC": X.lean_of(1), "EU": float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))}
    def sc(q, k): a = X.lsm(np.mean([(R34[f"r1_{s}/{k}"] if q == "EC" else R[f"U{s}/{k}"]) for s in X.ORDER], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(sc(q, "va"), yv, wts) for q in leans}; extra = np.zeros(24); extra[12:] = float(np.log(X53.CLUB_SHARE / (1 - X53.CLUB_SHARE)) - np.log(sh / (1 - sh)))
    gp, bp = X53.sheets(); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lines = []; say = lines.append
    say("# Key trial X54: results (written by kt_x54.py tables)\n")
    i0 = info[X.ORDER[0]]; say(f"EC the control's four together; EU this trial's four (six of each batch's 32 rows from {i0['club']} of MTG's {i0['club_of']} clips, labelled by EC itself). Leans on minor: EC {leans['EC']:.4f}, EU {leans['EU']:.4f}.\n")
    say("| seed | control: validation exact, stopped at pass | EU: validation exact, stopped at pass |\n|---|---|---|")
    for s in X.ORDER: say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']} |")
    verdict = None
    for setname, title in (("gs", "GiantSteps Key (never heard by either reader)"), ("mtg", "MTG (EU heard these clips without labels: not a test)")):
        ids, y1, ap = X.outside(setname); ids = list(map(str, ids)); y1, ap = np.asarray(y1), np.asarray(ap); sheet = gp if setname == "gs" else bp
        alts = [sheet.get(i, ([], "", False))[0] for i in ids]; rev = np.array([i in sheet and sheet[i][2] and bool(sheet[i][0]) for i in ids]); okB = lambda a: np.array([X52.right(int(k), al) for k, al in zip(a, alts)])
        say(f"\n## {title}\n")
        say("| clips and scoring | n | reader | EC | EU | EU minus EC | interval | Apple |\n|---|---:|---|---:|---:|---:|---|---:|")
        for lname, add in (("as read", 0), ("with the club lean on every clip", extra)):
            a = {q: (sc(q, setname) + add).argmax(1) for q in leans}; top = {q: np.exp(X.lsm((sc(q, setname) + add) / T[q])).max(1) for q in leans}
            for mname, mask, ok, oka in (("the experts' sheet, clips with a key or home note", rev, {q: okB(a[q]) for q in a}, okB(ap)), ("first labels", np.ones(len(ids), bool), {q: a[q] == y1 for q in a}, ap == y1)):
                d = X.boot(ok["EU"][mask], ok["EC"][mask]); say(f"| {mname}: every clip | {mask.sum()} | {lname} | {pc(ok['EC'][mask])} | {pc(ok['EU'][mask])} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} | {pc(oka[mask & (ap >= 0)])} |")
                if setname == "gs" and isinstance(add, int) and mname.startswith("the experts"): verdict = d
                c = (top["EC"] >= 0.5) & mask; idx = np.where(mask)[0]; s = np.zeros(len(ids), bool); s[idx[np.argsort(-top["EU"][idx], kind="stable")[:int(c.sum())]]] = True
                r = X45.boot_ratio((ok["EU"] & s)[mask].astype(float), s[mask].astype(float), (ok["EC"] & c)[mask].astype(float), c[mask].astype(float))
                say(f"| {mname}: of the keys shown, as many as EC shows ({pc(c[mask])} percent) | {int(c.sum())} | {lname} | {pc(ok['EC'][c])} | {pc(ok['EU'][s])} | {r[0]:+.1f} | {r[1]:+.1f} to {r[2]:+.1f} | {pc(oka[s & (ap >= 0)])} on EU's |")
            hm = lambda q: a[q] % 12 == y1 % 12; d = X.boot(hm("EU"), hm("EC")); say(f"| first labels: home note | {len(ids)} | {lname} | {pc(hm('EC'))} | {pc(hm('EU'))} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} | {pc((ap % 12 == y1 % 12)[ap >= 0])} |")
    v = "HELPS" if verdict[1] > 0 else "HARMS" if verdict[2] < 0 else "NOT SHOWN"
    say(f"\n**Verdict by the plan: {v}** (GiantSteps Key's revised clips, any listed key, every clip, EU minus EC {verdict[0]:+.1f}, interval {verdict[1]:+.1f} to {verdict[2]:+.1f}).")
    open(os.path.join(kt.HERE, "x54_club_unlabelled_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["train"] and a[2:3] and a[2] in X.ORDER: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
