#!/usr/bin/env python3
"""Research X6: show a key only when the mode is clear, and a stronger lean toward minor. No retraining.

  python kt_x6.py run <path of deckie-keyparity> <path of deckie-key-2b4fe8fa.f16> [--jobs 4]
        needs $DECKIE_KT_DATA (README.md in this folder). The Swift reader that ships (LearnedKey, the published file)
        on every clip of the three outside sets, read once, and the untrained row A on the same decoded samples
        -> x6_probs_mtg.tsv, x6_probs_gsplus.tsv, x6_probs_gs.tsv
  python kt_x6.py tables
        every table, from those three sheets and files already in this folder (no audio, no model)
        -> the part of x6_mode_clear_results.md between its two "tables" marks
  python kt_x6.py manifest <out.json>      (needs $DECKIE_KT_DATA) the GiantSteps clip list for tools/mubench on a Mac
  python kt_x6.py apple <mubench outdir>   Apple's <id>.mu.json files -> x6_apple_gs.tsv (id, Apple, ranges)

EVALUATION ONLY. Nothing that ships is changed, nothing is fitted or tuned, and no audio or trained number is written:
the sheets hold clip ids, labels, the reader's 24 probabilities and the untrained row A's mode per home note.

FIXED BEFORE ANY SCORE WAS LOOKED AT (Dec 4, 2026); not to be altered after a score is seen.

THE RULES. In every rule a key is a candidate only when it is the likeliest of the 24 keys and its probability is at
least 0.5, as shipped (LearnedKey.keyThreshold). When a rule withholds the candidate, the home note is shown instead if
the two keys on the candidate's home note together reach 0.5 (as shipped; a candidate always meets this, since its
own probability is already 0.5). "The other mode on the same home note" of a key is its parallel key (A minor and
A major).
  R0    the reader as shipped: every candidate is shown.
  R1    clear by its own probabilities: the candidate is shown only if its probability is at least twice that of the
        other mode on the same home note. ("Twice": the plain reading of "clearly more likely"; not tuned.)
  R2a   the untrained reader does not contradict: the candidate is withheld when the untrained three-answer reader
        (three_answer_expected.tsv, its Python reference, D33) answers with a key that is the other mode on the same
        home note. Any other answer of that reader (the same key, another key, the home note only, not sure) lets it be
        shown. GiantSteps+ clips are the GiantSteps Key recordings (kt.load), so a GiantSteps+ clip takes the row of
        set "gsplus" when there is one and the row of set "gs" otherwise.
  R2b   an untrained mode rule agrees: the candidate is shown only if the untrained mode rule "profile match, row A" of
        kt_mode.py, applied on the candidate's home note t, gives the candidate's mode: minor when row A's score for
        the minor key on t is above its score for the major key on t, major when below (a tie, which does not
        happen with these real-valued scores, would count as not agreeing). Row A is kt_bench.py's reader A
        (letter R's 3f with the third and fifth harmonics' shares taken off each frame), unchanged; its scores are
        computed here from the same decoded samples the learned reader reads. No trained row of mode_results.tsv
        is used, and the rule has no setting of its own.
  R3    R1 and R2b together: shown only if both would show it.
  L     the shipped rule with the lean set to 65 percent minor, the published share of minor keys in dance music
        (a Beatport top 100 of 2023) that letter X3 used (docs/research/x3-key-training-data.md, section 5.2). The
        shipped lean is logit(SHIPPED_SHARE) - logit(training mix), added to the minor keys' log-probabilities
        before the temperature (LearnedKey.probabilities; kt_x4.py export). Setting the share to 0.65 adds
        DELTA = logit(0.65) - logit(SHIPPED_SHARE) to that lean, which on the reader's printed probabilities is
        exactly p'(k) proportional to p(k) * exp(DELTA / TEMPERATURE) for the 12 minor keys, then renormalised.
        The temperature stays the pinned one. Candidates and home notes are then taken from p'.
  L+R1  L, then R1 on p'.

THE MEASURE, the same for every rule. On the MTG clips with a plain label and an Apple reading (x_clips_mtg_key.tsv;
1,270), with kt_x5.compare (paired bootstrap, 10,000 draws, seed 20261204, 2.5th and 97.5th percentiles; exact
two-sided sign test), on the clips where the rule shows a key: the share Deckie has right minus the share Apple has
right on those same clips. Right means home note and mode both match the label. Also, for each rule: the share of the
1,270 shown a key; wrong-mode errors (the right home note with the wrong mode) per 100 shown keys, for Deckie and for
Apple on the same clips; and the measure on the major-labelled and the minor-labelled clips separately.
  AHEAD                    the difference is above zero and its 95 percent interval excludes zero (lower end above 0).
  NOT BEHIND AND SAFER     the difference is not below -1.3 points and Deckie's wrong-mode errors per 100 shown keys
                           are fewer than Apple's on the same clips.
  THE FLOOR                a rule that shows a key on fewer than 55 percent of the 1,270 clips fails, whatever its score.
  WITHOUT APPLE            on GiantSteps+ (the 468 single-key clips, modal labels counted by their third:
                           x_clips_gsplus_key_modal.tsv) and GiantSteps Key (604: x_clips_gs_key.tsv) the rule's
                           shown keys must be right at least as often as the shipped reader's (R0 in this run,
                           unrounded); the share shown is reported. R0 must reproduce letter X4's 89.3 and 73.1
                           (and on MTG X5's 73.1 shown, 69.9 right) within 0.2, or nothing is to be read.
MTG is the set these ideas came from (letters X4 and X5); seven rules are seven looks at it; confirmation needs clips
Apple has not yet read."""
import os, sys, csv, re, struct, hashlib, subprocess
from collections import Counter
import numpy as np
import kt
import kt_x5 as X5

THRESHOLD = 0.5                                   # LearnedKey.keyThreshold and homeThreshold, as shipped
CLEAR = 2.0                                       # R1: at least twice the other mode on the same home note
SHIPPED_SHARE = 0.5515643105446119                # x4_lean.json, THE LEAN as shipped
LEAN_SHARE = 0.65                                 # letter X3, section 5.2
TEMPERATURE = 1.3522496441040666                  # LearnedKey.Model.pinnedTemperature
MINOR_LEAN = 0.10967048463898905                  # LearnedKey.Model.pinnedMinorLean (checked at run time)
DELTA = float(np.log(LEAN_SHARE / (1 - LEAN_SHARE)) - np.log(SHIPPED_SHARE / (1 - SHIPPED_SHARE)))
FLOOR = 55.0
NOT_BEHIND = -1.3
CHECKS = {"mtg": (("a key shown, percent", 73.1), ("shown keys right", 69.9)),
          "gsplus": (("shown keys right", 89.3),), "gs": (("shown keys right", 73.1),)}
TOLERANCE = 0.2
RULES = ("R0", "R1", "R2a", "R2b", "R3", "L", "L+R1")
NAMES = {"R0": "R0, as shipped", "R1": "R1, clear by its own probabilities (twice the other mode)",
         "R2a": "R2a, the untrained reader does not contradict", "R2b": "R2b, row A's mode agrees",
         "R3": "R3, R1 and R2b", "L": "L, lean to 65 percent minor", "L+R1": "L+R1"}

SETS = {"mtg": "x_clips_mtg_key.tsv", "gsplus": "x_clips_gsplus_key_modal.tsv", "gs": "x_clips_gs_key.tsv"}
SHEET = {s: os.path.join(kt.HERE, f"x6_probs_{s}.tsv") for s in SETS}
RESULTS = os.path.join(kt.HERE, "x6_mode_clear_results.md")
BEGIN, END = "<!-- tables: written by kt_x6.py tables; begin -->", "<!-- tables: end -->"
KEYS = [kt.key_name(k) for k in range(24)]
COLUMNS = ["id", "label", "answer"] + KEYS + ["rowA_modes"]
SWIFT = os.path.join(kt.MIXER, "..", "core", "Sources", "DeckieCore", "Key", "LearnedKey.swift")

# ------------------------------------------------------------------------------------------------ the run
_tool = None
def _start(tool, model):
    global _tool
    _tool = subprocess.Popen([tool, "--learned", model], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

def _read(item):
    """One clip, decoded once as kt_x5.py does; the samples go to the Swift reader and to row A."""
    cid, path = item
    import soundfile as sf
    import key_parity as KP, key_overtones as KO, kt_bench as KB
    y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
    if sr != 44100:
        import soxr
        y = soxr.resample(y, sr, 44100, quality="HQ").astype(np.float32)
    _tool.stdin.write(struct.pack("<q", len(y))); _tool.stdin.write(y.astype("<f4").tobytes()); _tool.stdin.flush()
    got = _tool.stdout.readline().decode().rstrip("\n").split("\t")
    F, M, E, rms, Emax = KP.spectral_peaks(y)
    H = KP.hpcp(F, M, Emax[1 / 3].astype(np.float32), n_harm=4, whiten=True, frame_norm=False).astype(np.float32)
    A = KB.scores24(KB.pcp_A(H))
    return cid, got, A

def row_a_modes(A):
    """'m' where row A's minor key on that home note scores above its major key, 'M' where below, '=' on a tie."""
    return "".join("m" if A[12 + t] > A[t] else "M" if A[12 + t] < A[t] else "=" for t in range(12))

def main_run(tool, model, jobs):
    digest = hashlib.sha256(open(model, "rb").read()).hexdigest()
    if digest != X5.MODEL_SHA256: sys.exit(f"the model's file is not the published one: SHA-256 {digest}")
    swift = open(SWIFT).read()
    for name, want in (("pinnedMinorLean", MINOR_LEAN), ("pinnedTemperature", TEMPERATURE)):
        m = re.search(rf"{name} = ([0-9.]+)", swift)
        if not m or float(m.group(1)) != want: sys.exit(f"LearnedKey.swift's {name} is not {want}")
    clips = {s: kt.load(s) for s in SETS}
    paths = sorted({c["path"] for cs in clips.values() for c in cs})
    print("clips with audio: " + ", ".join(f"{s} {len(cs)}" for s, cs in clips.items()) + f"; distinct files {len(paths)}", flush=True)
    from multiprocessing import Pool
    got = {}
    with Pool(jobs, initializer=_start, initargs=(tool, model)) as pool:
        for n, (path, fields, A) in enumerate(pool.imap_unordered(_read, [(p, p) for p in paths], chunksize=4), 1):
            got[path] = (fields, A)
            if n % 200 == 0: print(n, flush=True)
    for s, cs in clips.items():
        rows = []; odd = []
        for c in cs:
            f, A = got[c["path"]]
            if len(f) != 26 or f[0] not in ("key", "home", "none"): sys.exit(f"{s} {c['id']}: the reader's line is not an answer: {f[:3]}")
            p = np.array([float(x) for x in f[2:]])
            kind, _, _ = decide(p)
            if kind != f[0] or int(f[1]) != int(p.argmax()): odd.append(c["id"])
            rows.append([c["id"], c["label"].strip(), f[0]] + f[2:] + [row_a_modes(A)])
        rows.sort(key=lambda r: int(r[0]))
        with open(SHEET[s], "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(COLUMNS); w.writerows(rows)
        print(f"{s}: wrote {os.path.basename(SHEET[s])}, {len(rows)} clips; answers {dict(Counter(r[2] for r in rows))}; "
              f"clips whose printed probabilities give another answer than the reader's own: {odd}")
    print(f"model SHA-256 {digest}")

# ------------------------------------------------------------------------------------------------ the rules
def decide(p):
    """As shipped (LearnedKey.decide): key, home note only, or not sure; the likeliest key; the likeliest home note."""
    best = int(p.argmax()); ph = p[:12] + p[12:]; home = int(ph.argmax())
    if p[best] >= THRESHOLD: return "key", best, best % 12
    if ph[home] >= THRESHOLD: return "home", best, home
    return "none", best, home

def parallel(k): return (k + 12) % 24

def leaned(p):
    q = p.copy(); q[12:] *= np.exp(DELTA / TEMPERATURE); return q / q.sum()

def apply(rule, p, three, modes):
    """-> (answer, the key shown or None). three: the three-answer reader's key (0..23) when it answered a key, else None.
    modes: row A's 12 letters."""
    q = leaned(p) if rule.startswith("L") else p
    kind, best, home = decide(q)
    if kind != "key": return kind, None
    show = True
    if rule in ("R1", "R3", "L+R1"): show &= q[best] >= CLEAR * q[parallel(best)]
    if rule == "R2a": show &= three != parallel(best)
    if rule in ("R2b", "R3"): show &= modes[best % 12] == ("m" if best >= 12 else "M")
    if show: return "key", best
    t = best % 12
    return ("home" if q[t] + q[t + 12] >= THRESHOLD else "none"), None

# ------------------------------------------------------------------------------------------------ the tables
def three_answer():
    out = {}
    for r in csv.DictReader(open(os.path.join(kt.HERE, "three_answer_expected.tsv")), delimiter="\t"):
        out[(r["set"], r["id"])] = kt.key_of(r["key"]) if r["answer"] == "key" else None
    return out

def load(s):
    """The fixed clips of one set, in the clip table's order, joined to the sheet: label, Apple's key (MTG), p, row A,
    the three-answer reader's key."""
    rows = {r["id"]: r for r in csv.DictReader(open(SHEET[s]), delimiter="\t")}
    T = three_answer(); D = {"id": [], "y": [], "apple": [], "p": [], "modes": [], "three": [], "answer": []}
    for r in csv.DictReader(open(os.path.join(kt.HERE, SETS[s])), delimiter="\t"):
        y = kt.key_of(r["key"])
        if y is None: continue
        apple = kt.key_of(r["Apple"]) if s == "mtg" else None
        if s == "mtg" and apple is None: continue
        if r["id"] not in rows: sys.exit(f"{s} {r['id']}: not in {os.path.basename(SHEET[s])}")
        x = rows[r["id"]]
        tkey = ("gsplus", r["id"]) if s == "gsplus" and ("gsplus", r["id"]) in T else ("gs" if s == "gsplus" else s, r["id"])
        if tkey not in T: sys.exit(f"{s} {r['id']}: not in three_answer_expected.tsv")
        D["id"].append(r["id"]); D["y"].append(y); D["apple"].append(-1 if apple is None else apple)
        D["p"].append([float(x[k]) for k in KEYS]); D["modes"].append(x["rowA_modes"]); D["three"].append(T[tkey]); D["answer"].append(x["answer"])
    for k in ("y", "apple", "p"): D[k] = np.array(D[k])
    return D

def shown(D, rule):
    keys = np.full(len(D["y"]), -1); kinds = []
    for i in range(len(D["y"])):
        kind, k = apply(rule, D["p"][i], D["three"][i], D["modes"][i]); kinds.append(kind)
        if k is not None: keys[i] = k
    return keys, np.array(kinds)

def pct(k, n): return 100.0 * k / n if n else float("nan")

def checks(D, s):
    keys, kinds = shown(D, "R0"); s_ = keys >= 0
    agree = sum(a == b for a, b in zip(kinds, D["answer"]))
    got = {"a key shown, percent": pct(s_.sum(), len(s_)), "shown keys right": pct((keys[s_] == D["y"][s_]).sum(), s_.sum())}
    lines = []; ok = agree == len(kinds)
    for name, want in CHECKS[s]:
        lines.append(f"| {s} | {name} | {want:.1f} | {got[name]:.1f} | {got[name] - want:+.2f} |"); ok = ok and abs(got[name] - want) <= TOLERANCE
    return ok, lines, agree

def mode_errors(pred, y): return sum(kt.relation(int(a), int(b)) == "parallel" for a, b in zip(pred, y))

def tables():
    D = {s: load(s) for s in SETS}; M = D["mtg"]; y, apple = M["y"], M["apple"]; n = len(y); out = []
    ok_all = True; lines = ["| Set | Figure | Letter X4 / X5 | R0 in this run | Difference |", "|---|---|---:|---:|---:|"]
    for s in SETS:
        ok, l, agree = checks(D[s], s); ok_all &= ok; lines += l
        lines.append(f"| {s} | R0's answer the Swift reader's own, clips | {len(D[s]['y'])} | {agree} | {agree - len(D[s]['y'])} |")
    lines += ["", f"Every figure is within {TOLERANCE} of the letter's and every answer matches." if ok_all else
              f"A FIGURE DIFFERS BY MORE THAN {TOLERANCE}, OR AN ANSWER DIFFERS: THE COMPARISON IS NOT TO BE READ."]
    out += [f"MTG clips: {n:,} (major-labelled {int((y < 12).sum())}, minor-labelled {int((y >= 12).sum())}). GiantSteps+: {len(D['gsplus']['y'])}. "
            f"GiantSteps Key: {len(D['gs']['y'])}. Intervals: paired bootstrap, {X5.DRAWS:,} draws, seed {X5.SEED}. "
            f"L's shift: {DELTA:+.4f} added to the lean ({100 * SHIPPED_SHARE:.1f} to {100 * LEAN_SHARE:.0f} percent minor), "
            f"{DELTA / TEMPERATURE:+.4f} after the temperature.", "", "### The check before the comparison", ""] + lines + [""]

    res = {}
    base = {}
    for s in ("gsplus", "gs"):
        k0, _ = shown(D[s], "R0"); s0 = k0 >= 0; base[s] = pct((k0[s0] == D[s]["y"][s0]).sum(), s0.sum())
    for rule in RULES:
        keys, _ = shown(M, rule); s_ = keys >= 0; m = int(s_.sum())
        c = X5.compare(keys[s_] == y[s_], apple[s_] == y[s_])
        de, ae = pct(mode_errors(keys[s_], y[s_]), m), pct(mode_errors(apple[s_], y[s_]), m)
        ma, mi = s_ & (y < 12), s_ & (y >= 12)
        cma = X5.compare(keys[ma] == y[ma], apple[ma] == y[ma]); cmi = X5.compare(keys[mi] == y[mi], apple[mi] == y[mi])
        gsx = {}
        for s in ("gsplus", "gs"):
            k, _ = shown(D[s], rule); ss = k >= 0; gsx[s] = (pct(ss.sum(), len(ss)), pct((k[ss] == D[s]["y"][ss]).sum(), ss.sum()))
        cover = pct(m, n)
        ahead = c["diff"] > 0 and c["lo"] > 0; safer = c["diff"] >= NOT_BEHIND and de < ae
        floor_ok = cover >= FLOOR; gs_ok = all(gsx[s][1] >= base[s] for s in gsx)
        verdict = ("ahead" if ahead else "not behind and safer" if safer else "neither")
        fails = [w for w, ok in (("the floor", floor_ok), ("the GiantSteps check", gs_ok)) if not ok]
        res[rule] = dict(c=c, de=de, ae=ae, cma=cma, cmi=cmi, gsx=gsx, cover=cover, m=m, verdict=verdict, fails=fails,
                         shown_ma=pct(ma.sum(), (y < 12).sum()), shown_mi=pct(mi.sum(), (y >= 12).sum()))

    out += ["### One row a rule", "",
            "MTG, 1,270 clips with an Apple reading. Deckie and Apple are scored on the same clips: those where the rule shows a key. "
            "Wrong mode: the right home note with the wrong mode, per 100 shown keys. GiantSteps columns: the share shown, then the shown keys right "
            f"(R0's: {base['gsplus']:.1f} and {base['gs']:.1f}).", "",
            "| Rule | Shown, percent of 1,270 | Clips | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | Sign test, p | Wrong mode per 100: Deckie | Apple | GiantSteps+ shown / right | GiantSteps Key shown / right | Verdict |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for rule in RULES:
        r = res[rule]; c = r["c"]
        v = r["verdict"] + ("" if not r["fails"] else "; fails " + " and ".join(r["fails"]))
        out.append(f"| {NAMES[rule]} | {r['cover']:.1f} | {c['n']} | {c['deckie']:.1f} | {c['apple']:.1f} | {X5.signed(c['diff'])} | "
                   f"{X5.signed(c['lo'])} to {X5.signed(c['hi'])} | {X5.p_text(c['p'])} | {r['de']:.1f} | {r['ae']:.1f} | "
                   f"{r['gsx']['gsplus'][0]:.1f} / {r['gsx']['gsplus'][1]:.1f} | {r['gsx']['gs'][0]:.1f} / {r['gsx']['gs'][1]:.1f} | {v} |")
    out += ["", "Verdicts as fixed in kt_x6.py: ahead (difference above zero, interval above zero); not behind and safer (difference not "
            f"below {NOT_BEHIND}, and Deckie's wrong-mode errors per 100 shown keys fewer than Apple's); fails the floor (a key shown on fewer than "
            f"{FLOOR:.0f} percent of the 1,270); fails the GiantSteps check (shown keys right less often than R0's on GiantSteps+ or GiantSteps Key).", ""]

    out += ["### The same, by the label's mode", "", X5.HEAD.format(what="Rule, clips where it shows a key").replace("| Clips |", "| Clips | Shown, percent of the label's clips |")
            .replace("|---|---:|", "|---|---:|---:|")]
    for rule in RULES:
        r = res[rule]
        for nm, c, sh in (("major-labelled", r["cma"], r["shown_ma"]), ("minor-labelled", r["cmi"], r["shown_mi"])):
            x = X5.row(f"{rule}, {nm}", c).split(" | "); out.append(" | ".join(x[:2] + [f"{sh:.1f}"] + x[2:]))
    out += ["", "### Each rule against R0, in clips", "",
            "| Rule | Shown keys | R0's shown keys it withholds | of those, Deckie right | Deckie wrong mode | Apple right | Keys it shows that R0 does not |",
            "|---|---:|---:|---:|---:|---:|---:|"]
    k0, _ = shown(M, "R0")
    for rule in RULES[1:]:
        k, _ = shown(M, rule); gone = (k0 >= 0) & (k < 0); new = (k >= 0) & (k0 < 0)
        out.append(f"| {rule} | {int((k >= 0).sum())} | {int(gone.sum())} | {int((k0[gone] == y[gone]).sum())} | {mode_errors(k0[gone], y[gone])} | "
                   f"{int((apple[gone] == y[gone]).sum())} | {int(new.sum())} |")
    return out, ok_all, res

def main_tables():
    body, ok, _ = tables(); body = "\n".join([BEGIN, ""] + body + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Show a key only when the mode is clear (key trial X6)\n\n" + BEGIN + "\n" + END + "\n"
    if BEGIN not in text or END not in text: sys.exit(f"{os.path.basename(RESULTS)} has lost its two tables marks")
    a, b = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a] + body + text[b:]); print(body)
    if not ok: sys.exit(1)

# ------------------------------------------------------------------------------------------------ Apple on GiantSteps (on a Mac)
APPLE_GS = os.path.join(kt.HERE, "x6_apple_gs.tsv")

def main_manifest(out):
    """The clip list for tools/mubench (-manifest): every GiantSteps Key clip and any GiantSteps+ clip with audio of its
    own, by the paths kt.load gives under $DECKIE_KT_DATA. One reading serves both sets (the same recordings)."""
    import json
    jobs = {}
    for s in ("gs", "gsplus"):
        for c in kt.load(s): jobs.setdefault(c["id"], c["path"])
    json.dump([{"id": i, "path": os.path.abspath(p)} for i, p in sorted(jobs.items(), key=lambda x: int(x[0]))], open(out, "w"), indent=0)
    print(f"{len(jobs)} clips -> {out}")

def main_apple(outdir):
    """tools/mubench's <id>.mu.json files -> x6_apple_gs.tsv (id, Apple, ranges): Apple's key is its longest key range,
    as for the MTG clips (mixer/key_outside_apple.py); empty when it gave none."""
    import json, glob
    import bench_mu as BM
    rows = []
    for f in sorted(glob.glob(os.path.join(outdir, "*.mu.json")), key=lambda f: int(os.path.basename(f).split(".")[0])):
        cid = os.path.basename(f).split(".")[0]; rngs = ((json.load(open(f)).get("key") or {}).get("ranges")) or []
        key = ""
        if rngs:
            best = max(rngs, key=lambda x: BM.secs(x["range"]["duration"]) if isinstance(x["range"]["duration"], dict) else float(x["range"]["duration"]))
            cam = BM.camelot(best["value"]); key = kt.key_name(kt.CAM.index(cam)) if cam in kt.CAM else ""
        rows.append((cid, key, len(rngs)))
    with open(APPLE_GS, "w") as fh:
        fh.write("id\tApple\tranges\n"); fh.writelines(f"{a}\t{b}\t{c}\n" for a, b, c in rows)
    print(f"{len(rows)} clips, {sum(1 for r in rows if r[1])} with a key -> {os.path.basename(APPLE_GS)}")

if __name__ == "__main__":
    a = sys.argv
    if len(a) >= 4 and a[1] == "run": main_run(a[2], a[3], int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif len(a) == 2 and a[1] == "tables": main_tables()
    elif len(a) == 3 and a[1] == "manifest": main_manifest(a[2])
    elif len(a) == 3 and a[1] == "apple": main_apple(a[2])
    else: sys.exit(__doc__)
