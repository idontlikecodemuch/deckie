#!/usr/bin/env python3
"""Key trial X57: Apple's reader as a second opinion, on the owner's own library. EVALUATION ONLY, AND PRIVATE, under
every rule of key trial X30: the songs are the owner's, for testing only, never for training or tuning; nothing with a
song in it leaves the git-ignored folder OWN on the owner's Mac; what this prints and writes are totals and
percentages. Arithmetic on X30's sheets (OWN/deckie.tsv, apple.tsv, style.json and the matches): no audio is read, so
the drive is not needed, and nothing is trained.

Plan written on Dec 14, 2026, in a session that cannot see OWN, before any of these rules was scored on these songs.

WHY. X56 was a look on the club sets: Apple answers every track and 71 percent of its keys are right; Deckie stays
silent where unsure and 79 percent of the keys it shows are right; with Apple's key used only to decide WHETHER
Deckie shows its own, 80 percent of tracks shown and 80 percent right. Those rules were written while looking at
sets scored many times, with models that do not ship. The owner's library is mostly pop, hip-hop and R&B, and X30
found Apple ahead there. This is the one set of songs no rule here has been tuned on.

KNOWN BEFOREHAND (X30, so not fresh): the shipped file's shown keys are right on 75.4 percent, Apple on the same
songs 80.5, Apple on every song 79.8. So rule R0 below is expected BEHIND Apple's keys; it is reported, not tested.

THE SONGS: X30's, unchanged: the strict matches with a full key that the shipped reader, the sorter and Apple all
read (kt_x30.table_data). Table A all of them, table B without the songs whose only label is from Hooktheory.
THE READERS: the shipped file as shipped (S); candidate B, the shipped file with the dance-only lean, as X30 made
it. Their 24 probabilities are X30's.
THE RULES for which songs get a key (the key shown is Deckie's unless said):
  R0  Deckie alone, 0.5 and above (the shipped rule)
  R1  Deckie alone, its surest 80 percent of songs
  R2  both: the songs where Deckie's key is Apple's first (surest first), then Deckie's surest, to 80 percent
  R3  both: only where the two keys are the same
  R4  both: where they are the same, or Deckie's probability is 0.8 or more
  R5  both: where they are the same first, then APPLE's key on the songs where Deckie is least sure, to 80 percent
THE MEASURES, each rule: songs shown; of them right; that minus the share of ALL of Apple's keys that are right
  (what a person would see from each), 95 percent interval of a bootstrap of the two ratios over songs (10,000
  draws, seed 20261204); Apple on the same songs and the paired difference there.
THE VERDICT, fixed here: rule R2 with the shipped file, table A, of the keys shown minus all of Apple's keys.
  AHEAD if the interval is above zero, BEHIND if below, LEVEL otherwise. Everything else is reported and decides
  nothing. With some 250 songs the interval is about five points either way: LEVEL is a likely answer and means
  not known, not equal.

  python kt_x57.py            on the owner's Mac, in the main checkout -> prints the tables, writes x57_own_library_second_opinion_results.md
  python kt_x57.py selftest   the table code on made-up numbers (no sheet is read)
"""
import os, sys, csv, json
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); RESULTS = os.path.join(HERE, "x57_own_library_second_opinion_results.md")
SEED, DRAWS, SHARE = 20261204, 10000, 0.8
RULES = (("R0", "Deckie alone, 0.5 and above (the shipped rule)"), ("R1", "Deckie alone, its surest 80 percent"),
         ("R2", "both: where the keys are the same first, then Deckie's surest, to 80 percent"), ("R3", "both: only where the keys are the same"),
         ("R4", "both: the same, or Deckie 0.8 and above"), ("R5", "both: the same first, then Apple's key where Deckie is least sure, to 80 percent"))

def rule(name, a, top, ap):
    """-> (shown, key shown). a: Deckie's key, top: its probability, ap: Apple's key."""
    n = len(a); agree = a == ap; k = int(round(SHARE * n)); first = lambda order: np.isin(np.arange(n), np.argsort(-order, kind="stable")[:k])
    if name == "R0": return top >= 0.5, a
    if name == "R1": return first(top), a
    if name == "R2": return first(top + 2.0 * agree), a
    if name == "R3": return agree, a
    if name == "R4": return agree | (top >= 0.8), a
    if name == "R5": return first(2.0 * agree + top * agree + (1.0 - top) * ~agree), np.where(agree, a, ap)

def tables(D, names):
    """D: kt_x30.table_data's arrays restricted to the full-key songs: y, apple, P {reader: (n, 24)}. Totals only."""
    y, ap = D["y"], D["apple"]; n = len(y); a_ok = ap == y; rng = np.random.default_rng(SEED); J = rng.integers(0, n, (DRAWS, n))
    sg = lambda x: "0.0" if f"{x:+.1f}" in ("+0.0", "-0.0") else f"{x:+.1f}"; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""
    def ratios(n1, d1, n2, d2):
        with np.errstate(invalid="ignore", divide="ignore"): b = n1[J].sum(1) / d1[J].sum(1) - n2[J].sum(1) / d2[J].sum(1)
        b = b[np.isfinite(b)]; return 100 * (n1.sum() / d1.sum() - n2.sum() / d2.sum()), 100 * np.percentile(b, 2.5), 100 * np.percentile(b, 97.5)
    out = [f"{n} songs. Apple gives a key on every one of them (that is how they were chosen), and {pc(a_ok)} percent of its keys are right.", "",
           "| Reader | Rule | Songs shown, percent | Of them right | Minus all of Apple's keys | Interval | Apple right on the same songs | Shown minus Apple there | Interval |", "|---|---|---:|---:|---:|---|---:|---:|---|"]
    verdict = None; one = np.ones(n)
    for r, nm in names.items():
        P = D["P"][r]; a = P.argmax(1); top = P.max(1)
        for code, text in RULES:
            s, key = rule(code, a, top, ap); ok = (key == y) & s; f = s.astype(float)
            if not s.any(): out.append(f"| {nm} | {code} {text} | 0.0 | | | | | | |"); continue
            d = ratios(ok.astype(float), f, a_ok.astype(float), one); e = ratios(ok.astype(float), f, (a_ok & s).astype(float), f)
            out.append(f"| {nm} | {code} {text} | {pc(s)} | {pc((key == y)[s])} | {sg(d[0])} | {sg(d[1])} to {sg(d[2])} | {pc(a_ok[s])} | {sg(e[0])} | {sg(e[1])} to {sg(e[2])} |")
            if code == "R2" and verdict is None: verdict = d
        out.append(f"| {nm} | (its key is Apple's on {pc(a == ap)} percent of the songs; right there {pc((a == y)[a == ap])}, Deckie right on the rest {pc((a == y)[a != ap])}, Apple right on the rest {pc(a_ok[a != ap])}) | | | | | | | |")
    return out, verdict

def selftest():
    rng = np.random.default_rng(3); n = 250; y = rng.integers(0, 24, n); ap = np.where(rng.random(n) < 0.8, y, (y + 7) % 24)
    P = rng.dirichlet(np.ones(24) * 0.3, n); hit = rng.random(n) < 0.7; P[np.arange(n), np.where(hit, y, (y + 12) % 24)] += 1.0; P /= P.sum(1, keepdims=True)
    out, v = tables({"y": y, "apple": ap, "P": {"shipped": P, "B": P}}, {"shipped": "S", "B": "B"}); print("\n".join(out)); print("verdict numbers:", v)
    s, key = rule("R3", P.argmax(1), P.max(1), ap); assert (key[s] == ap[s]).all()
    for code, _ in RULES[1:3] + RULES[5:]: assert rule(code, P.argmax(1), P.max(1), ap)[0].sum() == round(SHARE * n)
    print("selftest passed")

def main():
    import kt_x30 as X30
    own = X30.own(); deckie = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(own, "deckie.tsv")), delimiter="\t")}
    apple = {r["song"]: r["apple"] for r in csv.DictReader(open(os.path.join(own, "apple.tsv")), delimiter="\t")}; style = json.load(open(os.path.join(own, "style.json")))
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs()]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}
    names = {"shipped": "the shipped file, as shipped", "B": "candidate B (the shipped file, dance only)"}
    lines = ["# Key trial X57: results (written by kt_x57.py on the owner's Mac; totals only)", ""]; verdict = None
    for title, sel in (("A. All the strict full-key songs (the main result)", songs), ("B. Without the songs whose only label is from Hooktheory", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        D = X30.table_data(sel, deckie, apple, style); full = D["kind"] == "key"
        out, v = tables({"y": D["y"][full], "apple": D["apple"][full], "P": {r: D["P"][r][full] for r in names}}, names); lines += [f"## {title}", ""] + out + [""]
        if verdict is None: verdict = v
    word = "AHEAD" if verdict[1] > 0 else "BEHIND" if verdict[2] < 0 else "LEVEL"
    lines.append(f"**Verdict by the plan: {word}** (rule R2, the shipped file, table A: of the keys shown minus all of Apple's keys {verdict[0]:+.1f} points, interval {verdict[1]:+.1f} to {verdict[2]:+.1f}).")
    open(RESULTS, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    selftest() if sys.argv[1:2] == ["selftest"] else main()
