#!/usr/bin/env python3
"""Key trial X62: what are experts' labels on club music worth? X54's club clips, this time with their labels. A
diagnostic. Evaluation only: the models trained here are never shipped and never published, and no audio,
spectrograms or trained numbers are committed. Plan written before any training of this trial.

WHY. X59 put people's labels on two thousand fresh songs and gained nothing over the model's own answers. But
those labels are poor: where two readers built apart agree, the label is their key on only 74 percent of songs,
so X59 tested a teacher little better than the model, on a test sheet as poor. It did not test a good teacher.
The club sets have experts' sheets, and the published key models that do best on GiantSteps Key are the ones
trained on MTG's labelled club clips. Nothing here has ever learned from an expert's label on a club track: the
model's 941 labelled clips are loops, archive songs and Bach. X54 let the model hear MTG's clips with its own
answers as labels (+1.2 points on GiantSteps Key, not shown). X62 is X54 with the experts' labels in their place.
MTG's recordings are Beatport's and no shipped model may learn from them: this asks only what such labels are
worth, so that the cost of getting them on open-licensed club music (people labelling X55's tracks, X20's way)
can be weighed against a number.

THE TEST. MTG's 1,486 clips; those whose sheet lists at least one major or minor key form the pool, the target
the listed key (equal shares where the experts list two). X54's recipe otherwise, to the row: six of each
batch's 32 rows from the pool (10 human-labelled, 6 club clips, 16 teacher-labelled), four seeds read together
(ML), each group with its own lean. Compared with X54's four (EU: the same clips where the control showed a key,
labelled by the control) and the control's four (EC). GiantSteps Key is the test: no model here has heard it,
and it shares no recording with MTG. MTG is spent by this arm and is no test for it.

THE MEASURE, fixed here, X54's: GiantSteps Key's revised clips that have a key or a home note (496), X53's
scoring (any listed key is right), every clip; ML minus EU, 95 percent interval of a paired bootstrap over clips
(10,000 draws). This is what the experts' labels add beyond hearing the clips.
  LABELS ARE THE ROAD   the difference is +3.0 points or more and its interval is above zero.
  LABELS HELP A LITTLE  the interval is above zero and the difference is under +3.0.
  NOT SHOWN             the interval holds zero.   HARMS if it is below zero.
Also reported, deciding nothing: ML minus EC; the same by the first labels (604 clips); of the keys shown, at as
many keys as EC shows; the home note; every reader with X53's club lean on every clip; Apple on the same clips;
and as a guard, exact keys on GTZAN and F against EC.

WHAT FOLLOWS. THE ROAD: expert labels on club tracks are what the model lacks, some 1,400 of them are worth the
difference measured, and the next step is the owner's: whether people label open-licensed club tracks (X55 found
3,242 a shipped model may hear). A LITTLE or NOT SHOWN: not even the labels the published models learn from move
this model; with the music, every teacher, the size and the restraint ruled out, what is left is what the model
is shown.

  python kt_x62.py train <400|1|2|3> [--threads 1]  -> $DECKIE_KT_CACHE/x62_<seed>.pt, .json
  python kt_x62.py read [--jobs 4]                   -> $DECKIE_KT_CACHE/x62_read.npz
  python kt_x62.py tables                            -> x62_club_labels_results.md
"""
import os, sys, json
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; PER_BATCH = 6; ROAD = 3.0
def pt(seed): return os.path.join(CACHE, f"x62_{seed}")

def club_pool():
    """MTG's clips whose sheet lists a major or minor key, the target the listed key (equal shares for two)."""
    import kt_x53 as X53
    bp = X53.sheets()[1]; ids = list(map(str, X.outside("mtg")[0])) + X53.extra_ids(); rows = []
    for i in ids:
        ks = sorted({p + (12 if q == "minor" else 0) for p, q in bp[i][0] if q in ("major", "minor")})
        if ks: t = np.zeros(24, np.float32); t[ks] = 1.0 / len(ks); rows.append({"id": i, "L": np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"], "target": t})
    return rows, len(ids)

def main_train(seed, threads):
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    club, total = club_pool(); h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(club) + t * minor(teach)) / C.BATCH
    print(f"[ML seed {seed}] a batch: {h} human-labelled of {H}, {m} of {len(club)} club clips with an expert's key (of {total}; {100 * minor(club):.1f} % minor), {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("ML", seed, threads, [tr_real, club, teach], [h, m, t], pt(seed), {"human_per_batch": h, "club_per_batch": m, "club": len(club), "club_of": total, "train_minor": tm})

def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35
    torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); ld = lambda d, i: np.load(os.path.join(CACHE, d, i + ".npz"))["L"]
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()])}
    for name in ("gs", "mtg", "gtzan"): out[name] = np.array([one(ld("x7_gtzan" if name == "gtzan" else "feat", str(i))) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 4)) as p:
        for seed, out in p.imap_unordered(_read, list(X.ORDER)):
            print("ML", seed, "read", flush=True)
            for k, v in out.items(): res[f"M{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x62_read.npz"), **res)

def main_tables(dry=False):
    """dry: this code run before any training, with X55's four readers in ML's place; writes nothing."""
    import kt_x4 as X4, kt_x35 as X35, kt_x45 as X45, kt_x52 as X52, kt_x53 as X53, kt_x54 as X54, kt_x55 as X55
    R54 = np.load(os.path.join(CACHE, "x54_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    R = np.load(os.path.join(CACHE, "x55_read.npz" if dry else "x62_read.npz")); pre = "O" if dry else "M"; mine = X55.pt if dry else pt
    sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh); lean = lambda tm: float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))
    info = {s: json.load(open(mine(s) + ".json")) for s in X.ORDER}; i54 = json.load(open(X54.pt(X.ORDER[0]) + ".json"))
    leans = {"EC": X.lean_of(1), "EU": lean(i54["train_minor"]), "ML": lean(info[X.ORDER[0]]["train_minor"])}; Q = ("EC", "EU", "ML")
    def raw(q, k, s): return R[f"{pre}{s}/{k}"] if q == "ML" else R54[f"U{s}/{k}"] if q == "EU" else R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]
    def sc(q, k): a = X.lsm(np.mean([raw(q, k, s) for s in X.ORDER], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(sc(q, "va"), yv, wts) for q in Q}; extra = np.zeros(24); extra[12:] = float(np.log(X53.CLUB_SHARE / (1 - X53.CLUB_SHARE)) - np.log(sh / (1 - sh)))
    gp, bp = X53.sheets(); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; fmt = lambda d: f"{d[0]:+.1f} ({d[1]:+.1f} to {d[2]:+.1f})"; lines = []; say = lines.append
    say("# Key trial X62: results (written by kt_x62.py tables)\n")
    i0 = info[X.ORDER[0]]; say(f"EC the control's four together; EU X54's four (MTG's clips where the control showed a key, {i54['club']} of {i54['club_of']}, labelled by the control); ML this trial's four ({i0.get('club', '')} of MTG's {i0.get('club_of', '')} clips, labelled by the experts' sheet). "
                               f"Leans on minor: " + ", ".join(f"{q} {leans[q]:.4f}" for q in Q) + ". ML, validation exact and the pass it stopped at: " + "; ".join(f"seed {s} {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']}" for s in X.ORDER) + ".\n")
    ids, y1, ap = X.outside("gs"); ids = list(map(str, ids)); y1, ap = np.asarray(y1), np.asarray(ap)
    alts = [gp.get(i, ([], "", False))[0] for i in ids]; rev = np.array([i in gp and gp[i][2] and bool(gp[i][0]) for i in ids]); okB = lambda a: np.array([X52.right(int(k), al) for k, al in zip(a, alts)])
    say("## GiantSteps Key (never heard by any of the three)\n")
    say("| clips and scoring | n | reader | EC | EU (own answers) | ML (experts' labels) | Apple | ML minus EU | ML minus EC |\n|---|---:|---|---:|---:|---:|---:|---|---|"); verdict = None
    for lname, add in (("as read", 0), ("with the club lean on every clip", extra)):
        a = {q: (sc(q, "gs") + add).argmax(1) for q in Q}; top = {q: np.exp(X.lsm((sc(q, "gs") + add) / T[q])).max(1) for q in Q}
        for mname, mask, ok, oka in (("the experts' sheet, clips with a key or home note", rev, {q: okB(a[q]) for q in Q}, okB(ap)), ("first labels", np.ones(len(ids), bool), {q: a[q] == y1 for q in Q}, ap == y1)):
            d = [X.boot(ok["ML"][mask], ok[q][mask]) for q in ("EU", "EC")]
            say(f"| {mname}: every clip | {mask.sum()} | {lname} | " + " | ".join(pc(ok[q][mask]) for q in Q) + f" | {pc(oka[mask & (ap >= 0)])} | {fmt(d[0])} | {fmt(d[1])} |")
            if isinstance(add, int) and mname.startswith("the experts"): verdict = d[0]
            c = (top["EC"] >= 0.5) & mask; idx = np.where(mask)[0]; shown = {"EC": c}
            for q in Q[1:]: s = np.zeros(len(ids), bool); s[idx[np.argsort(-top[q][idx], kind="stable")[:int(c.sum())]]] = True; shown[q] = s
            r = [X45.boot_ratio((ok["ML"] & shown["ML"])[mask].astype(float), shown["ML"][mask].astype(float), (ok[q] & shown[q])[mask].astype(float), shown[q][mask].astype(float)) for q in ("EU", "EC")]
            say(f"| {mname}: of the keys shown, as many as EC shows ({pc(c[mask])} percent) | {int(c.sum())} | {lname} | " + " | ".join(pc(ok[q][shown[q]]) for q in Q) + f" | {pc(oka[shown['ML'] & (ap >= 0)])} on ML's | {fmt(r[0])} | {fmt(r[1])} |")
        hm = {q: a[q] % 12 == y1 % 12 for q in Q}
        say(f"| first labels: home note | {len(ids)} | {lname} | " + " | ".join(pc(hm[q]) for q in Q) + f" | {pc((ap % 12 == y1 % 12)[ap >= 0])} | {fmt(X.boot(hm['ML'], hm['EU']))} | {fmt(X.boot(hm['ML'], hm['EC']))} |")
    say("\n## A guard: exact keys by the first labels on sets of other music, as read\n")
    say("| set | n | EC | ML | ML minus EC |\n|---|---:|---:|---:|---|")
    for k, title in (("gtzan", "GTZAN"), ("F", "F")):
        y = np.array([s["y"] for s in X35.have()]) if k == "F" else np.asarray(X.outside(k)[1]); g = {q: sc(q, k).argmax(1) == y for q in ("EC", "ML")}
        say(f"| {title} | {len(y)} | {pc(g['EC'])} | {pc(g['ML'])} | {fmt(X.boot(g['ML'], g['EC']))} |")
    y = np.asarray(X.outside("mtg")[1]); say(f"\nMTG's 1,270 test clips, first labels, for the record (ML was taught them: not a test): EC {pc(sc('EC', 'mtg').argmax(1) == y)}, EU {pc(sc('EU', 'mtg').argmax(1) == y)}, ML {pc(sc('ML', 'mtg').argmax(1) == y)}.")
    v = "HARMS" if verdict[2] < 0 else "NOT SHOWN" if verdict[1] <= 0 else "LABELS ARE THE ROAD" if verdict[0] >= ROAD else "LABELS HELP A LITTLE"
    say(f"\n**Verdict by the plan: {v}** (GiantSteps Key's revised clips, any listed key, every clip, ML minus EU {fmt(verdict)}).")
    print("\n".join(lines))
    if not dry: open(os.path.join(kt.HERE, "x62_club_labels_results.md"), "w").write("\n".join(lines) + "\n")

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    if a and a[0] == "train" and len(a) > 1 and a[1] in X.ORDER: main_train(a[1], opt("--threads", 1))
    elif a and a[0] == "read": main_read(opt("--jobs", 4))
    elif a and a[0] == "tables": main_tables()
    elif a and a[0] == "dry": main_tables(dry=True)
    else: print(__doc__)
