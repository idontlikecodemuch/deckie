#!/usr/bin/env python3
"""Key trial X50: a look at the answer sheet. No training, no new reader, no verdict: a count.

GiantSteps Key (604 clips, labels as first published) and GiantSteps+ (468 of the same recordings, labels checked
by hand; clips with no single clear key left out) are two answer sheets for one set of recordings. X37 to X49 are
scored on the first and end at 63 percent; the same reader is right on 80 percent by the second. This counts,
clip by clip, where the two sheets differ and where the control's four key models (EC) stand on each side, among
every clip and among the keys Deckie would show and its surest 70 percent. MTG has no second sheet; nothing here
speaks for it.

  python kt_x50.py    -> x50_labels_look.md      (needs x34_read.npz in $DECKIE_KT_CACHE)
"""
import os
import numpy as np
import kt, kt_x34 as X

def main():
    R = np.load(os.path.join(X.CACHE, "x34_read.npz")); p = X.lsm(np.mean([R[f"r1_{s}/gs"] for s in X.ORDER], axis=0)).copy(); p[:, 12:] += X.lean_of(1)
    ig, yg, ag = X.outside("gs"); ip, yp, _ = X.outside("gsplus"); yg, ag = np.asarray(yg), np.asarray(ag); plus = dict(zip(map(str, ip), np.asarray(yp)))
    inp = np.array([str(i) in plus for i in ig]); y2 = np.array([plus.get(str(i), -1) for i in ig]); a = p.argmax(1); n = len(a)
    same, diff, out = inp & (y2 == yg), inp & (y2 != yg), ~inp; pc = lambda m: f"{100 * np.mean(m):.1f}"; lines = []; say = lines.append
    say("# Key trial X50: a look at the answer sheet (written by kt_x50.py)\n")
    say(f"GiantSteps Key has {n} clips. The checked sheet keeps the label of {same.sum()}, changes {diff.sum()} and leaves out {out.sum()}.\n")
    d = (y2[diff] % 12 - yg[diff] % 12) % 12; sm = (y2[diff] >= 12) == (yg[diff] >= 12); par = (d == 0) & ~sm; rel = ~sm & (((yg[diff] >= 12) & (d == 3)) | ((yg[diff] < 12) & (d == 9))); fif = sm & ((d == 7) | (d == 5))
    say(f"The {diff.sum()} changed labels, the checked key against the first: parallel {par.sum()}, relative {rel.sum()}, a fifth away {fif.sum()}, anything else {(~(par | rel | fif)).sum()}.\n")
    say("| clips | n | EC right by the first sheet | EC right by the checked sheet | Apple right by the first | Apple right by the checked |\n|---|---:|---:|---:|---:|---:|")
    for name, m in (("every clip", np.ones(n, bool)), ("label kept", same), ("label changed", diff), ("left out of the checked sheet", out)):
        k = m & inp; say(f"| {name} | {m.sum()} | {pc((a == yg)[m])} | {pc((a == y2)[k]) if k.any() else ''} | {pc((ag == yg)[m])} | {pc((ag == y2)[k]) if k.any() else ''} |")
    say(f"\nA reader that named the checked key on every checked clip would be right on {pc((y2 == yg)[inp])} percent of them by the first sheet.\n")
    q = p / 0.967; top = np.exp(X.lsm(q).max(1)); S = np.zeros(n, bool); S[np.argsort(-top, kind="stable")[:int(round(0.7 * n))]] = True
    say("## The keys Deckie is surest of\n")
    say("| clips | n | right by the first sheet | wrong by the first sheet | of those: the checked sheet agrees with Deckie | the checked sheet also says wrong | left out of the checked sheet | right by the checked sheet, on the checked clips among them |\n|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, m in (("the surest 70 percent", S), ("the keys shown (0.5 and above)", top >= 0.5)):
        w = m & (a != yg); k = m & inp
        say(f"| {name} | {m.sum()} | {pc((a == yg)[m])} | {w.sum()} | {(w & inp & (a == y2)).sum()} | {(w & inp & (a != y2)).sum()} | {(w & out).sum()} | {pc((a == y2)[k])} of {k.sum()} |")
    k = S & inp; r = int((a == y2)[k].sum()); u = int((S & out).sum()); ru = int((a == yg)[S & out].sum())
    say(f"\nThe surest 70 percent, counted three ways: every left-out clip wrong {100 * r / S.sum():.1f}; every left-out clip right {100 * (r + u) / S.sum():.1f}; "
        f"left-out clips by their first label ({ru} of {u} right) {100 * (r + ru) / S.sum():.1f}.")
    open(os.path.join(kt.HERE, "x50_labels_look.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__": main()
