#!/usr/bin/env python3
"""Key trial X6, part two: Apple's key reader on the GiantSteps clips, and Deckie's learned reader against it there.

  python kt_x6b.py recheck_manifest <out.json>   (needs $DECKIE_KT_DATA) the 150 MTG clips of the drift check, for tools/mubench
  python kt_x6b.py recheck <mubench outdir>      their <id>.mu.json files -> x6_apple_mtg_recheck.tsv (id, recorded, now)
  python kt_x6b.py tables
        every table, from files already in this folder (no audio, no model): x6_apple_gs.tsv (kt_x6.py apple),
        x6_apple_mtg_recheck.tsv, x6_probs_gs.tsv, x6_probs_gsplus.tsv and the clip tables
        -> the part of x6_apple_gs_results.md between its two "tables" marks; and, when letter X9's Apple sheets are
        present (x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv), GTZAN by genre and X9's pooled set by the label's mode,
        between its two "x9" marks (x9_lines)

EVALUATION ONLY. Nothing that ships is changed, nothing is fitted or tuned.

FIXED BEFORE ANY SCORE WAS LOOKED AT (Dec 4, 2026); not to be altered after a score is seen.

THE DRIFT CHECK. Apple's MTG keys were recorded on Oct 29 and 30, 2026, on another system. 150 MTG clip ids are drawn
from the 1,270 with an Apple reading in x_clips_mtg_key.tsv, with random.Random(20261204).sample over the ids in file
order; Apple reads them again on this system, its key being the longest key range as before. Reported: how many keys
are the same as the recorded ones; of those that differ, how many were right before and how many are right now.

THE COMPARISON. Two sets: GiantSteps Key (x_clips_gs_key.tsv, 604 clips, original labels) and GiantSteps+
(x_clips_gsplus_key_modal.tsv, the 468 single-key clips, revised labels, a mode name read by its third as in letter X4
and kt_x6.py), each on its clips with a plain major or minor label (after that reading) and an Apple key. On each:
  R0, the reader as shipped, with kt_x5.compare unchanged (paired bootstrap, 10,000 draws, seed 20261204; exact sign
  test): on the clips where Deckie shows a key, Deckie's share right minus Apple's on those same clips; the same on
  the major-labelled and the minor-labelled clips; wrong-mode errors (the right home note with the wrong mode) per 100
  shown keys for both; and every clip given a key (Deckie's likeliest key against Apple's).
  Then one row a rule for R0 to L+R1, kt_x6.py's rules unchanged, on the probabilities in x6_probs_gs.tsv and
  x6_probs_gsplus.tsv.
  Verdict words are X6's: AHEAD, the difference is above zero and its 95 percent interval excludes zero; NOT BEHIND
  AND SAFER, the difference not below -1.3 points and Deckie's wrong-mode errors per 100 shown keys fewer than
  Apple's; otherwise neither. X6's floor (a key shown on at least 55 percent of the clips) is applied to each set's own
  clips with an Apple key.
  Before the comparison, R0 on each whole set must reproduce letter X4's shown keys right (73.1 and 89.3) within 0.2
  (kt_x6.checks), or nothing is to be read.
Right means home note and mode both match the label. GiantSteps Key and GiantSteps+ are the same recordings with two
sets of labels, so they are not two independent confirmations; GiantSteps Key is listed first because its labels
were fixed in advance of this trial and X9 pools it."""
import os, sys, csv, random
import numpy as np
import kt
import kt_x5 as X5
import kt_x6 as X6

SEED = 20261204
RECHECK_N = 150
RECHECK = os.path.join(kt.HERE, "x6_apple_mtg_recheck.tsv")
RESULTS = os.path.join(kt.HERE, "x6_apple_gs_results.md")
BEGIN, END = "<!-- tables: written by kt_x6b.py tables; begin -->", "<!-- tables: end -->"
SETNAMES = {"gs": "GiantSteps Key (original labels)", "gsplus": "GiantSteps+ (revised labels, 468 single-key clips)"}

# ------------------------------------------------------------------------------------------------ the drift check
def recheck_ids():
    rows = [r for r in csv.DictReader(open(os.path.join(kt.HERE, "x_clips_mtg_key.tsv")), delimiter="\t") if kt.key_of(r["Apple"]) is not None]
    if len(rows) != 1270: sys.exit(f"{len(rows)} MTG clips with an Apple reading, not 1,270")
    ids = [r["id"] for r in rows]
    return random.Random(SEED).sample(ids, RECHECK_N), {r["id"]: r for r in rows}

def main_recheck_manifest(out):
    import json
    ids, _ = recheck_ids(); files = kt.audio_files(os.path.join(kt.DATA, "mtg", "audio"))
    missing = [i for i in ids if i not in files]
    if missing: sys.exit(f"{len(missing)} clips have no audio: {missing[:5]}")
    json.dump([{"id": i, "path": os.path.abspath(files[i])} for i in ids], open(out, "w"), indent=0)
    print(f"{len(ids)} clips -> {out}")

def apple_keys(outdir):
    """<id>.mu.json -> Apple's key name (longest key range), '' when none; kt_x6.main_apple's reading."""
    import json, glob
    import bench_mu as BM
    out = {}
    for f in glob.glob(os.path.join(outdir, "*.mu.json")):
        cid = os.path.basename(f).split(".")[0]; rngs = ((json.load(open(f)).get("key") or {}).get("ranges")) or []; key = ""
        if rngs:
            best = max(rngs, key=lambda x: BM.secs(x["range"]["duration"]) if isinstance(x["range"]["duration"], dict) else float(x["range"]["duration"]))
            cam = BM.camelot(best["value"]); key = kt.key_name(kt.CAM.index(cam)) if cam in kt.CAM else ""
        out[cid] = key
    return out

def main_recheck(outdir):
    ids, rows = recheck_ids(); now = apple_keys(outdir)
    missing = [i for i in ids if i not in now]
    if missing: sys.exit(f"{len(missing)} of the 150 have no reading in {outdir}: {missing[:5]}")
    with open(RECHECK, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["id", "recorded", "now"])
        w.writerows([(i, rows[i]["Apple"], now[i]) for i in ids])
    print("\n".join(recheck_lines()))

def recheck_lines():
    rows = list(csv.DictReader(open(RECHECK), delimiter="\t")); lab = {r["id"]: r["key"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x_clips_mtg_key.tsv")), delimiter="\t")}
    same = [r for r in rows if kt.key_of(r["recorded"]) == kt.key_of(r["now"]) and r["now"]]
    diff = [r for r in rows if r not in same]
    rb = sum(kt.key_of(r["recorded"]) == kt.key_of(lab[r["id"]]) for r in diff); rn = sum(kt.key_of(r["now"]) == kt.key_of(lab[r["id"]]) for r in diff)
    none = sum(1 for r in rows if not r["now"])
    plain = [r for r in rows if kt.key_of(lab[r["id"]]) is not None]
    allb = sum(kt.key_of(r["recorded"]) == kt.key_of(lab[r["id"]]) for r in plain); alln = sum(kt.key_of(r["now"]) == kt.key_of(lab[r["id"]]) for r in plain)
    return ["| Drift check, 150 MTG clips | Clips |", "|---|---:|",
            f"| the key now the same as the one recorded | {len(same)} |", f"| a different key now (or none) | {len(diff)} |",
            f"| of those, no key now | {none} |",
            f"| of the different ones, right before (recorded key) | {rb} |", f"| of the different ones, right now | {rn} |",
            f"| all 150: right before / right now | {allb} / {alln} |"]

# ------------------------------------------------------------------------------------------------ the comparison
def apple_gs():
    return {r["id"]: r["Apple"] for r in csv.DictReader(open(X6.APPLE_GS), delimiter="\t")}

def with_apple(s):
    """kt_x6.load(s), kept to the clips with an Apple key, with Apple's keys filled in."""
    D = X6.load(s); A = apple_gs(); keep = np.array([kt.key_of(A.get(i, "")) is not None for i in D["id"]])
    E = {k: ([v for v, k_ in zip(D[k], keep) if k_] if isinstance(D[k], list) else D[k][keep]) for k in D}
    E["apple"] = np.array([kt.key_of(A[i]) for i in E["id"]]); E["n_all"] = len(D["id"]); E["no_apple"] = [i for i, k in zip(D["id"], keep) if not k]
    return E

def verdict(c, de, ae, cover):
    v = "ahead" if (c["diff"] > 0 and c["lo"] > 0) else "not behind and safer" if (c["diff"] >= X6.NOT_BEHIND and de < ae) else "neither"
    return v + ("" if cover >= X6.FLOOR else "; fails the floor")

def r0_lines(s, E):
    y, apple, n = E["y"], E["apple"], len(E["y"]); keys, _ = X6.shown(E, "R0"); sh = keys >= 0; m = int(sh.sum())
    c = X5.compare(keys[sh] == y[sh], apple[sh] == y[sh]); ma, mi = sh & (y < 12), sh & (y >= 12)
    de, ae = X6.pct(X6.mode_errors(keys[sh], y[sh]), m), X6.pct(X6.mode_errors(apple[sh], y[sh]), m)
    top = E["p"].argmax(axis=1); every = X5.compare(top == y, apple == y)
    out = [f"#### {SETNAMES[s]}", "",
           f"Clips with a plain label: {E['n_all']}; with an Apple key: {n} (major-labelled {int((y < 12).sum())}, minor-labelled {int((y >= 12).sum())})"
           + (f"; Apple gave no key on {len(E['no_apple'])} ({', '.join(E['no_apple'])})" if E["no_apple"] else "") + f". Deckie shows a key on {m} ({X6.pct(m, n):.1f} percent).", "",
           X5.HEAD.format(what="R0, as shipped"), X5.row("Clips where Deckie shows a key", c),
           X5.row("the same, major-labelled", X5.compare(keys[ma] == y[ma], apple[ma] == y[ma])),
           X5.row("the same, minor-labelled", X5.compare(keys[mi] == y[mi], apple[mi] == y[mi])),
           X5.row("Every clip given a key (Deckie's likeliest key)", every),
           X5.row("the same, major-labelled", X5.compare(top[y < 12] == y[y < 12], apple[y < 12] == y[y < 12])),
           X5.row("the same, minor-labelled", X5.compare(top[y >= 12] == y[y >= 12], apple[y >= 12] == y[y >= 12])), "",
           f"Wrong mode (the right home note with the wrong mode) per 100 shown keys: Deckie {de:.1f}, Apple {ae:.1f} on the same {m} clips. "
           f"Deckie shows a key on {X6.pct(ma.sum(), (y < 12).sum()):.1f} percent of the major-labelled clips and {X6.pct(mi.sum(), (y >= 12).sum()):.1f} percent of the minor-labelled ones. "
           f"R0's verdict in X6's words: {verdict(c, de, ae, X6.pct(m, n))}.", ""]
    return out, c

def rule_lines(s, E):
    y, apple, n = E["y"], E["apple"], len(E["y"])
    out = [f"#### {SETNAMES[s]}: one row a rule", "",
           f"{n} clips with an Apple key. Deckie and Apple are scored on the same clips: those where the rule shows a key.", "",
           "| Rule | Shown, percent | Clips | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | Sign test, p | Wrong mode per 100: Deckie | Apple | Verdict |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    res = {}
    for rule in X6.RULES:
        keys, _ = X6.shown(E, rule); sh = keys >= 0; m = int(sh.sum()); c = X5.compare(keys[sh] == y[sh], apple[sh] == y[sh])
        de, ae = X6.pct(X6.mode_errors(keys[sh], y[sh]), m), X6.pct(X6.mode_errors(apple[sh], y[sh]), m); v = verdict(c, de, ae, X6.pct(m, n)); res[rule] = (c, v)
        out.append(f"| {X6.NAMES[rule]} | {X6.pct(m, n):.1f} | {c['n']} | {c['deckie']:.1f} | {c['apple']:.1f} | {X5.signed(c['diff'])} | "
                   f"{X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {X5.p_text(c['p'])} | {de:.1f} | {ae:.1f} | {v} |")
    return out + [""], res

def plain_only_line():
    """GiantSteps+ on its 230 clips whose label is plain without any reading (x_clips_gsplus_key.tsv): R0, secondary."""
    E = with_apple("gsplus"); ids = {r["id"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x_clips_gsplus_key.tsv")), delimiter="\t") if kt.key_of(r["key"]) is not None}
    keep = np.array([i in ids for i in E["id"]]); y, apple = E["y"][keep], E["apple"][keep]
    F = {"y": y, "p": E["p"][keep], "three": [t for t, k in zip(E["three"], keep) if k], "modes": [t for t, k in zip(E["modes"], keep) if k]}
    keys, _ = X6.shown(F, "R0"); sh = keys >= 0
    return X5.row(f"GiantSteps+, only the {int(keep.sum())} clips labelled with a plain key and read by Apple, R0, shown keys", X5.compare(keys[sh] == y[sh], apple[sh] == y[sh]))

def tables():
    out = []
    ok_all = True; chk = ["| Set | Figure | Letter X4 | R0 in this run | Difference |", "|---|---|---:|---:|---:|"]
    for s in ("gs", "gsplus"):
        ok, l, agree = X6.checks(X6.load(s), s); ok_all &= ok; chk += l
    chk += ["", f"Every figure is within {X6.TOLERANCE} of the letter's and every answer matches the Swift reader's own." if ok_all else
            f"A FIGURE DIFFERS BY MORE THAN {X6.TOLERANCE}: THE COMPARISON IS NOT TO BE READ."]
    out += ["### The check before the comparison", ""] + chk + [""]
    if os.path.exists(RECHECK): out += ["### The drift check", ""] + recheck_lines() + [""]
    out += ["### R0, the reader as shipped, against Apple", "", f"Intervals: paired bootstrap, {X5.DRAWS:,} draws, seed {X5.SEED}; exact two-sided sign test.", ""]
    E = {s: with_apple(s) for s in ("gs", "gsplus")}; res = {}
    for s in ("gs", "gsplus"): out += r0_lines(s, E[s])[0]
    out += ["Secondary:", "", X5.HEAD.format(what="Subset"), plain_only_line(), ""]
    out += ["### One row a rule", "", "kt_x6.py's seven rules, unchanged, on the same clips. Verdicts as fixed in kt_x6.py: ahead (difference above zero, "
            f"interval above zero); not behind and safer (difference not below {X6.NOT_BEHIND} and fewer wrong-mode errors per 100 shown keys than Apple); "
            f"fails the floor (a key shown on fewer than {X6.FLOOR:.0f} percent of this set's clips).", ""]
    for s in ("gs", "gsplus"):
        l, res[s] = rule_lines(s, E[s]); out += l
    return out, ok_all, res

X9_BEGIN, X9_END = "<!-- x9: written by kt_x6b.py tables; begin -->", "<!-- x9: end -->"

def x9_lines():
    """Letter X9's paired measure (kt_x5.compare, unchanged) on GTZAN by genre and its five party genres together, and the
    pooled set of kt_x9.py compare (MTG, GiantSteps Key, GTZAN) split by the label's mode. Requested Dec 4, 2026, after
    the GiantSteps scores and before the GTZAN and pooled scores were looked at; secondary to kt_x9.py compare's rows."""
    import kt_x9 as X9
    if not os.path.exists(X9.apple_path("gtzan")) or not os.path.exists(X9.apple_path("giantsteps")): return []
    def shown_pairs(sheet, apple):
        out = []
        for r in csv.DictReader(open(sheet), delimiter="\t"):
            y = kt.key_of(r["label"]); a = kt.key_of(apple.get(r["id"], "")) if apple is not None else kt.key_of(r["apple"])
            if y is None or a is None or r["answer"] != "key": continue
            out.append((r["id"], y, kt.key_of(r["top_key"]) == y, a == y))
        return out
    ap = lambda s: {r["id"]: r["apple"] for r in csv.DictReader(open(X9.apple_path(s)), delimiter="\t")}
    mtg = shown_pairs(X9.X5_SHEET, None); gs = shown_pairs(X9.sheet_path("gs_key"), ap("giantsteps")); gt = shown_pairs(X9.sheet_path("gtzan"), ap("gtzan"))
    cmp_ = lambda rows: X5.compare([r[2] for r in rows], [r[3] for r in rows])
    out = ["### GTZAN by genre, and every set together by the label's mode (letter X9's sets)", "",
           "kt_x5.compare unchanged, on the recordings where Deckie shows a key. The pooled set is kt_x9.py compare's: MTG (letter X5), "
           "GiantSteps Key with its original labels, and GTZAN.", "", X5.HEAD.format(what="Recordings where Deckie shows a key")]
    for g in sorted({r[0].split(".")[0] for r in gt}):
        out.append(X5.row(f"GTZAN, {g}", cmp_([r for r in gt if r[0].split(".")[0] == g])))
    out.append(X5.row("GTZAN, the five party genres together (" + ", ".join(X9.DJ_GENRES) + ")", cmp_([r for r in gt if r[0].split(".")[0] in X9.DJ_GENRES])))
    out.append(X5.row("GTZAN, every genre", cmp_(gt)))
    pool = mtg + gs + gt
    out.append(X5.row("All sets together", cmp_(pool)))
    out.append(X5.row("All sets together, major-labelled", cmp_([r for r in pool if r[1] < 12])))
    out.append(X5.row("All sets together, minor-labelled", cmp_([r for r in pool if r[1] >= 12])))
    return out + [""]

def main_tables():
    body, ok, _ = tables(); body = "\n".join([BEGIN, ""] + body + ["", END])
    x9 = x9_lines()
    if x9:
        text = open(RESULTS).read()
        if X9_BEGIN not in text: text = text.rstrip("\n") + "\n\n" + X9_BEGIN + "\n" + X9_END + "\n"
        a, b = text.index(X9_BEGIN), text.index(X9_END) + len(X9_END)
        open(RESULTS, "w").write(text[:a] + "\n".join([X9_BEGIN, ""] + x9 + [X9_END]) + text[b:]); print("\n".join(x9))
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Apple on the GiantSteps clips (key trial X6, part two)\n\n" + BEGIN + "\n" + END + "\n"
    if BEGIN not in text or END not in text: sys.exit(f"{os.path.basename(RESULTS)} has lost its two tables marks")
    a, b = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a] + body + text[b:]); print(body)
    if not ok: sys.exit(1)

if __name__ == "__main__":
    a = sys.argv
    if len(a) == 3 and a[1] == "recheck_manifest": main_recheck_manifest(a[2])
    elif len(a) == 3 and a[1] == "recheck": main_recheck(a[2])
    elif len(a) == 2 and a[1] == "tables": main_tables()
    else: sys.exit(__doc__)
