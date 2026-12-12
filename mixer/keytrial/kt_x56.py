#!/usr/bin/env python3
"""Key trial X56: a look, no verdict. What the person sees, and Apple's reader as a second opinion. Evaluation
only: arithmetic on readings already in the cache; nothing trained, nothing that ships changed.

Every comparison with Apple from X45 on was on the same clips: of the clips Deckie shows a key on, who is right
more often. That asks whose ear is better, and X55 leaves it level. It is not what a person sees. Apple gives a
key on almost every track and no sureness; Deckie stays silent where it is unsure. So this look counts two more
things on measure B's clips where Apple was run (GiantSteps Key's revised clips and MTG's 1,270; X53's scoring,
any listed key right, a no-key clip right only when nothing is shown):
  1. of the keys each reader shows by itself, percent right: Deckie's shown keys against all of Apple's;
  2. on an iPad or a Mac the app has both readers (X18). Rules that use Apple's key only to decide WHETHER to
     show Deckie's: where the two agree first, then Deckie's surest, to 80 percent of tracks; only where they
     agree; where they agree or Deckie's probability is 0.8 or more.
Readers: EC (the control) and EO (X55's), each with X53's club lean on the clips sorted club. Intervals: paired
bootstrap over clips, 10,000 draws. The rules were written and looked at together, on sets scored many times: every
figure here is a lead to confirm on tracks nobody has scored, not a confirmation.

  python kt_x56.py     -> x56_what_is_seen_look.md
"""
import os, sys, csv, json
import numpy as np
import kt, kt_x34 as X

def main():
    import kt_x4 as X4, kt_x52 as X52, kt_x53 as K, kt_x55 as T5
    C = X.CACHE; R34 = np.load(os.path.join(C, "x34_read.npz")); R55 = np.load(os.path.join(C, "x55_read.npz")); sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh)
    tm = json.load(open(T5.pt(X.ORDER[0]) + ".json"))["train_minor"]; leans = {"EC": X.lean_of(1), "EO": float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))}
    def sc(q, k): a = X.lsm(np.mean([(R55[f"O{s}/{k}"] if q == "EO" else R34[f"r1_{s}/{k}"]) for s in X.ORDER], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    gp, bp = K.sheets(); ig, yg, ag = X.outside("gs"); im, ym, am = X.outside("mtg"); ig, im = list(map(str, ig)), list(map(str, im)); ids = ig + im
    sort = {r["id"]: r["kind"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x25_clips.tsv")), delimiter="\t")}
    alts = [gp.get(i, ([], "", False))[0] for i in ig] + [bp[i][0] for i in im]; m = np.array([i in gp and gp[i][2] for i in ig] + [True] * len(im)); N = int(m.sum())
    club = np.array([sort.get(i) == "club" for i in ids]); ap = np.concatenate([ag, am]); hasap = ap >= 0; isg = np.array([True] * len(ig) + [False] * len(im))
    okB = lambda a: np.array([X52.right(int(k), al) for k, al in zip(a, alts)]); apB = okB(ap) & hasap
    extra = np.zeros(24); extra[12:] = np.log(K.CLUB_SHARE / (1 - K.CLUB_SHARE)) - np.log(sh / (1 - sh)); add = np.where(club[:, None], extra[None, :], 0.0)
    rng = np.random.default_rng(X.BOOT_SEED); J = rng.integers(0, N, (10000, N)); pc = lambda v: f"{100 * np.mean(v):.1f}"; f = lambda v: v[m].astype(float)
    def ratio(n1, d1, n2, d2): b = n1[J].sum(1) / d1[J].sum(1) - n2[J].sum(1) / d2[J].sum(1); return f"{100 * (n1.sum() / d1.sum() - n2.sum() / d2.sum()):+.1f} ({100 * np.percentile(b, 2.5):+.1f} to {100 * np.percentile(b, 97.5):+.1f})"
    lines = []; say = lines.append
    say("# Key trial X56: a look (written by kt_x56.py)\n")
    say(f"{N} clips of measure B where Apple was run ({int((m & isg).sum())} of GiantSteps Key, {int((m & ~isg).sum())} of MTG). Apple gives a key on {pc(hasap[m])} percent of them, and {pc(apB[m & hasap])} percent of its keys are right. "
        "Every reader of Deckie's carries the club lean on the clips sorted club. A look: the rules were not fixed beforehand.\n")
    say("| reader | rule for showing a key | tracks shown | of them right | minus all of Apple's keys | Apple on the same tracks | Deckie minus Apple there | GiantSteps Key | MTG |\n|---|---|---:|---:|---|---:|---|---:|---:|")
    for q in ("EC", "EO"):
        T = X4.temperature(sc(q, "va"), yv, wts); pr = np.exp(X.lsm((np.concatenate([sc(q, "gs"), sc(q, "mtg")]) + add) / T)); a = pr.argmax(1); top = pr.max(1); ok = okB(a); agree = (a == ap) & hasap
        def first(order, k): idx = np.where(m)[0]; s = np.zeros(len(m), bool); s[idx[np.argsort(-order[idx], kind="stable")[:k]]] = True; return s
        k80 = int(round(0.8 * N))
        for label, s in (("Deckie alone: 0.5 and above (the shipped rule)", (top >= 0.5) & m), ("Deckie alone: its surest 80 percent", first(top, k80)), ("both: where they agree first, then Deckie's surest, to 80 percent", first(top + 2.0 * agree, k80)),
                         ("both: only where they agree", agree & m), ("both: where they agree, or Deckie 0.8 and above", (agree | (top >= 0.8)) & m)):
            e = s & hasap; same = ratio(f(ok & e), f(e), f(apB & e), f(e))
            say(f"| {q} | {label} | {pc(s[m])} | {pc(ok[s])} | {ratio(f(ok & s), f(s), f(apB), f(hasap))} | {pc(apB[e])} | {same} | {pc(ok[s & isg])} | {pc(ok[s & ~isg])} |")
        say(f"| {q} | (agrees with Apple on {pc(agree[m])} percent of the clips) | | | | | | | |")
    open(os.path.join(kt.HERE, "x56_what_is_seen_look.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__": main()
