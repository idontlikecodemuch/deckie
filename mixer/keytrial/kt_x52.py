#!/usr/bin/env python3
"""Key trial X52: the kinds of label the annotators gave, and how the key models do on each. A count: no training,
no new reader, no verdict.

The two club sets come with more than a key. The annotators of GiantSteps+ and of MTG's Beatport set could write
two acceptable keys ("A minor | A major"), a home note with no major or minor ("A other"), no key ("X"), and how
sure they were (2, 1, 0). The test sets of X5 to X51 keep only the clips with one plain major or minor label. This
counts what was set aside and how the control's four key models (EC) answer on every kind:
    GiantSteps Key's 604 clips by their GiantSteps+ row: revised ('+') or carried over unrevised ('*'), and for
    the revised ones the kind of label. "Right, any listed" takes any key the annotators listed; for "other" the
    home note alone. "Mixable" adds an answer a fifth either way of a listed key or its relative (the same or a
    neighbouring number on the DJ's wheel).
    MTG's 1,270 test clips by the annotators' confidence, and the confident ones by major and minor, with Apple.

  python kt_x52.py    -> x52_label_kinds_look.md   (needs the two data sets' own spreadsheets under $DECKIE_KT_DATA)
"""
import os, re
import numpy as np
import kt, kt_x34 as X

DATA = os.environ.get("DECKIE_KT_DATA", ""); T = 0.967
PART = re.compile(r"^([A-G][#b]?)[\^_]?\s+(major|minor|other)\b")

def parse(label):
    """a label as written -> list of (pitch class, 'major' | 'minor' | 'other'); [] for X or unknown."""
    out = []
    for part in str(label).split("|"):
        m = PART.match(part.strip())
        if m and m.group(1) in kt.PC: out.append((kt.PC[m.group(1)], m.group(2)))
    return out

def kind(alts):
    if not alts: return "no key"
    if len(alts) == 1: return {"major": "one key, major", "minor": "one key, minor", "other": "a home note, no major or minor"}[alts[0][1]]
    if any(q == "other" for _, q in alts): return "two readings, one without major or minor"
    return "two keys, one home note (both thirds)" if len({p for p, _ in alts}) == 1 else "two keys, two home notes"

def right(a, alts):
    return any((a % 12 == p) if q == "other" else (a == p + (12 if q == "minor" else 0)) for p, q in alts)

def mixable(a, alts):
    for p, q in alts:
        if q == "other":
            if (a % 12 - p) % 12 in (0, 5, 7): return True
            continue
        k = p + (12 if q == "minor" else 0); rel = ((p + 3) % 12) if q == "minor" else ((p + 9) % 12 + 12)
        for c in (k, rel):
            if a == c or (a >= 12) == (c >= 12) and (a % 12 - c % 12) % 12 in (5, 7): return True
    return False

def main():
    R = np.load(os.path.join(X.CACHE, "x34_read.npz")); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lines = []; say = lines.append
    def ec(k): p = X.lsm(np.mean([R[f"r1_{s}/{k}"] for s in X.ORDER], axis=0)).copy(); p[:, 12:] += X.lean_of(1); return p.argmax(1), np.exp(X.lsm(p / T).max(1))
    say("# Key trial X52: the kinds of label, and the key models on each (written by kt_x52.py)\n")
    # ---- GiantSteps Key by its GiantSteps+ row
    rows = {str(r["id"]).strip(): r for r in kt.read_xlsx(os.path.join(DATA, "gsplus", "GiantSteps+.xlsx"))}
    ids, yg, ag = X.outside("gs"); yg = np.asarray(yg); a, top = ec("gs"); ag = np.asarray(ag)
    G = {}
    for j, i in enumerate(ids):
        r = rows.get(str(i))
        if r is None: g = "not in the GiantSteps+ sheet"; alts = []
        else:
            alts = parse(r["global-key"]); g = "carried over unrevised (*)" if str(r.get("+", "")).strip() == "*" else kind(alts)
        G.setdefault(g, []).append((j, alts))
    order = ["one key, minor", "one key, major", "two keys, one home note (both thirds)", "two keys, two home notes", "two readings, one without major or minor",
             "a home note, no major or minor", "no key", "carried over unrevised (*)", "not in the GiantSteps+ sheet"]
    say(f"## GiantSteps Key, {len(ids)} clips, by the kind of label the checkers gave\n")
    say("| kind of label | n | first sheet's key is among the listed | EC right, first sheet | EC right, any listed | Apple right, any listed | EC mixable | Apple mixable | EC shows a key | of the keys shown, right by any listed |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    tot = {"n": 0, "r": 0, "s": 0, "sr": 0, "m": 0, "ar": 0}
    for g in order:
        if g not in G: continue
        J = np.array([j for j, _ in G[g]]); A = [al for _, al in G[g]]; has = any(A)
        fs = [right(int(yg[j]), al) for j, al in zip(J, A)]; r = np.array([right(int(a[j]), al) for j, al in zip(J, A)]); ar = [right(int(ag[j]), al) for j, al in zip(J, A)]
        mx = [mixable(int(a[j]), al) for j, al in zip(J, A)]; amx = [mixable(int(ag[j]), al) for j, al in zip(J, A)]; sh = top[J] >= 0.5
        say(f"| {g} | {len(J)} | {pc(fs) if has else ''} | {pc(a[J] == yg[J])} | {pc(r) if has else ''} | {pc(ar) if has else ''} | {pc(mx) if has else ''} | {pc(amx) if has else ''} | {pc(sh)} | {pc(r[sh]) if has and sh.any() else ''} |")
        if has and "unrevised" not in g: tot["n"] += len(J); tot["r"] += r.sum(); tot["s"] += sh.sum(); tot["sr"] += r[sh].sum(); tot["m"] += sum(mx); tot["ar"] += sum(ar)
    say(f"\nEvery revised clip with a key or a home note ({tot['n']}): EC right by any listed key {100 * tot['r'] / tot['n']:.1f}, Apple {100 * tot['ar'] / tot['n']:.1f}; EC mixable {100 * tot['m'] / tot['n']:.1f}; "
        f"EC shows {100 * tot['s'] / tot['n']:.1f} percent and {100 * tot['sr'] / max(tot['s'], 1):.1f} percent of those are right.\n")
    rev = [(j, al) for g in order[:7] if g in G for j, al in G[g]]; n = len(rev); plain = sum(len(al) == 1 and al[0][1] != "other" for _, al in rev)
    same = sum(len(al) == 1 and al[0][1] != "other" and right(int(yg[j]), al) for j, al in rev)
    say(f"Of the {n} revised clips, {plain} have one plain key; on {same} of them it is the first sheet's key. So the first sheet names the one right key on {100 * same / n:.1f} percent of the revised clips.\n")
    # ---- MTG by confidence
    bp = {str(r["id"]).strip(): r for r in kt.read_xlsx(os.path.join(DATA, "mtg", "Beatport-EDM-Key-Dataset.xlsx"))}
    ids, ym, am = X.outside("mtg"); ym, am = np.asarray(ym), np.asarray(am); a, top = ec("mtg"); conf = np.array([str(bp.get(str(i), {}).get("confidence", "")).strip() for i in ids])
    kinds = [kind(parse(r["main_key"])) for r in bp.values()]
    say(f"## MTG's Beatport set: {len(bp)} clips in the sheet, {len(ids)} in the test set\n")
    say("In the sheet: " + ", ".join(f"{k} {kinds.count(k)}" for k in order[:7] if kinds.count(k)) + f"; modal or unreadable names counted under their third. The test set keeps plain one-key labels only.\n")
    say("| annotators' confidence | n | EC exact | EC home note | Apple exact | EC shows a key | of the keys shown, right | labelled minor |\n|---|---:|---:|---:|---:|---:|---:|---:|")
    for c, name in (("2", "2, confident"), ("1", "1, ambivalent"), ("0", "0, insecure")):
        m = conf == c
        if m.any(): sh = top[m] >= 0.5; say(f"| {name} | {m.sum()} | {pc(a[m] == ym[m])} | {pc(a[m] % 12 == ym[m] % 12)} | {pc(am[m] == ym[m])} | {pc(sh)} | {pc((a[m] == ym[m])[sh])} | {pc(ym[m] >= 12)} |")
    say("\n## MTG's confident labels, major against minor\n")
    say("| label | n | EC exact | EC home note | EC major or minor | Apple exact | Apple home note | Apple major or minor | EC says minor | Apple says minor |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    c2 = conf == "2"
    for name, m in (("minor", c2 & (ym >= 12)), ("major", c2 & (ym < 12)), ("both", c2)):
        f = lambda z: f"{pc(z[m] == ym[m])} | {pc(z[m] % 12 == ym[m] % 12)} | {pc((z[m] >= 12) == (ym[m] >= 12))}"
        say(f"| {name} | {m.sum()} | {f(a)} | {f(am)} | {pc(a[m] >= 12)} | {pc(am[m] >= 12)} |")
    open(os.path.join(kt.HERE, "x52_label_kinds_look.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__": main()
