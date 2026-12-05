#!/usr/bin/env python3
"""Key trial X29: two candidates written down before any fresh song exists (Dec 5, 2026), and the look back that
led to them.

  python kt_x29.py lookback     the table of x29_candidates.md, from sheets already in this folder (no audio, no model)

WHAT IS FIXED HERE, AND MAY NOT CHANGE BEFORE THE FRESH SONGS ARE SCORED

  The lean rule ("dance only"). A song is sorted club, other or unclear exactly as key trial X25 sorts it
  (kt_x25.py: the club score at least twice the other score and at least 0.02). A club song is read assuming 78.3
  percent of such music is minor (X25's count on human-labelled open recordings outside every test set). Every other
  song, other or unclear, is read with the shipped lean, 55.2 percent, exactly as today. The lean is applied as the
  shipped reader applies it: (logit(share) - logit(0.552)) / temperature is added to the minor keys' log-probabilities
  and the 24 are renormalised (kt_x19.py's relean). The threshold stays 0.5 and the three answers stay as shipped.

  Candidate A: the teacher recipe of key trial X10 (kt_x10.py, recipe "student"), read with the lean rule above.
    Because one training differs from the next by about a point, A is scored as three trainings, seeds 0, 1 and 2,
    made when the fresh songs are scored; the verdict is on the mean of the three and each is reported.
  Candidate B: the shipped file (deckie-key-2b4fe8fa.f16), read with the lean rule above. No new training.

  The fresh songs: songs no key trial has scored a reader on. They are scored once.

  The measures, on the fresh songs Apple has read:
    1. Among the keys the candidate shows: its share right minus Apple's on the same songs, with the paired interval
       and sign test of kt_x5.py. AHEAD means the difference is above zero and its interval excludes zero.
    2. Every song given a key: the key right, beside Apple's and the shipped reader's.
    3. Against the shipped reader on the same songs: BETTER means the key right on every song is higher with a paired
       interval that excludes zero, and the songs not sorted club are not worse by more than half a point.
    4. Reported beside them: the home note right, the mode right given the home note for major- and minor-labelled
       songs, the share of songs shown a key, and the share of songs sorted club.

THE LOOK BACK below is not a test. It was computed after X25's results were seen, on the three sets every trial has
used. It is here so the reason for the candidates is on record and can be remade."""
import csv, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NOTES = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8,
         "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
SHIPPED_SHARE, CLUB_SHARE = 0.552, 0.783
SEED, DRAWS = 20261204, 10000
SETS = (("MTG", "x10_clips_mtg.tsv"), ("GiantSteps Key", "x10_clips_gs.tsv"), ("GTZAN", "x10_clips_gtzan.tsv"))
APPLE = {"MTG": "x5_same_songs.tsv", "GiantSteps Key": "x9_giantsteps_apple.tsv", "GTZAN": "x9_gtzan_apple.tsv"}
# reader in the X10 sheets, its temperature (x10_core_model_results.md, "The trainings")
READERS = (("S", 1.3522, "the shipped file"), ("C0", 1.0694, "the teacher recipe, one training (X10's C0)"))


def key(text):
    parts = (text or "").strip().split()
    if len(parts) == 2 and parts[0] in NOTES and parts[1].lower() in ("major", "minor"):
        return NOTES[parts[0]], parts[1].lower()
    return None


def rows(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def logit(p):
    return math.log(p / (1 - p))


def load():
    kind = {(r["set"], r["id"]): r["kind"] for r in rows("x25_clips.tsv")}
    out = []
    for name, sheet in SETS:
        apple = {r["id"]: r["apple"] for r in rows(APPLE[name])}
        for r in rows(sheet):
            label, ap = key(r["label"]), key(apple.get(r["id"]))
            if label and ap:
                out.append((name, r, label, ap, kind.get((name, r["id"]), "unclear")))
    return out


def read(data, who, temperature, dance_only):
    cols = [c for c in data[0][1] if c.startswith(who + " ") and key(c.split(" ", 1)[1])]
    out = []
    for name, r, label, ap, kind in data:
        share = CLUB_SHARE if (dance_only and kind == "club") else SHIPPED_SHARE
        shift = (logit(share) - logit(SHIPPED_SHARE)) / temperature
        p = {c: float(r[c]) * (math.exp(shift) if c.endswith("minor") else 1.0) for c in cols}
        total = sum(p.values())
        top = max(p, key=p.get)
        out.append((name, key(top.split(" ", 1)[1]), p[top] / total, label, ap, kind))
    return out


def interval(diffs):
    rnd = random.Random(SEED)
    n = len(diffs)
    means = sorted(100.0 * sum(diffs[rnd.randrange(n)] for _ in range(n)) / n for _ in range(DRAWS))
    return means[int(0.025 * DRAWS)], means[int(0.975 * DRAWS) - 1]


def pct(a, b):
    return 100.0 * a / b


def lookback():
    data = load()
    n = len(data)
    print(f"Clips: {n} (MTG, GiantSteps Key and GTZAN with a plain label and an Apple key). "
          f"Sorted club: {pct(sum(d[4] == 'club' for d in data), n):.1f} percent. "
          f"Apple, every clip given a key: {pct(sum(d[3] == d[2] for d in data), n):.1f}.\n")
    print("| Reader | Lean | Key right, every clip | MTG | GiantSteps Key | GTZAN | Change from the same reader without "
          "the rule, points (interval) | Home note right | Keys shown | Deckie right | Apple right, same clips | "
          "Deckie minus Apple, points (interval) | major-labelled | minor-labelled |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for who, temperature, label in READERS:
        plain = read(data, who, temperature, False)
        for dance_only, lean in ((False, "as shipped"), (True, "dance only")):
            got = read(data, who, temperature, dance_only)
            right = [g[1] == g[3] for g in got]
            per = [pct(sum(r for r, g in zip(right, got) if g[0] == s), sum(g[0] == s for g in got))
                   for s in ("MTG", "GiantSteps Key", "GTZAN")]
            if dance_only:
                d = [int(a) - int(b[1] == b[3]) for a, b in zip(right, plain)]
                lo, hi = interval(d)
                change = f"{pct(sum(d), n):+.1f} ({lo:+.1f} to {hi:+.1f})"
            else:
                change = ""
            shown = [g for g in got if g[2] >= 0.5]
            dr, ar = sum(g[1] == g[3] for g in shown), sum(g[4] == g[3] for g in shown)
            lo, hi = interval([int(g[1] == g[3]) - int(g[4] == g[3]) for g in shown])
            def gap(mode):
                sub = [g for g in shown if g[3][1] == mode]
                return pct(sum(g[1] == g[3] for g in sub) - sum(g[4] == g[3] for g in sub), len(sub))
            print(f"| {label} | {lean} | {pct(sum(right), n):.1f} | {per[0]:.1f} | {per[1]:.1f} | {per[2]:.1f} | {change} | "
                  f"{pct(sum(g[1][0] == g[3][0] for g in got), n):.1f} | {len(shown):,} | {pct(dr, len(shown)):.1f} | "
                  f"{pct(ar, len(shown)):.1f} | {pct(dr - ar, len(shown)):+.1f} ({lo:+.1f} to {hi:+.1f}) | "
                  f"{gap('major'):+.1f} | {gap('minor'):+.1f} |")


if __name__ == "__main__":
    if sys.argv[1:] == ["lookback"]:
        lookback()
    else:
        print(__doc__)
