#!/usr/bin/env python3
"""Key look X68: how right Deckie's surest keys are on the owner's library, by how many songs are shown a key.
A look: no verdict, nothing decided by it. Evaluation only and private: it reads key trial X30's private sheets
(the stored readings, Apple's keys, the labels); no audio is read, nothing is trained or tuned, no cut-off is
chosen here, and only totals and percentages are written.

WHY. Deckie is right on about two songs in three when every song gets a key, and the goal is four in five. On
the public sets the control's four models, alone, are four in five right on their surest half to two thirds of
songs (fresh Free Music Archive songs, corrected labels: 84.3 percent right on the surest half, 81.0 on the
surest 60 percent, 77.8 on 70; GTZAN 84.7, 82.5, 78.8; GiantSteps Key 80.5, 78.5, 76.8). On the owner's library
only two points are known, for the shipped file: 76.4 percent right on its surest 80 percent of songs and 75.4
on the 85.5 percent the shipped rule shows. The owner asked what Deckie can do on the majority of songs.

WHAT IS COUNTED, for the shipped file as shipped, on X30's strict full-key songs, all of them and then those
with a label other than Hooktheory's: for the surest 40, 50, 60, 70, 80 and 90 percent of songs and for every
song, the share of keys right with a 95 percent interval (bootstrap over songs, 10,000 draws), Apple's share
right on the same songs, the share of the keys shown that are a fifth away, the share that mix (right, a fifth
away or the relative key), and the probability of the least sure key shown.

  python kt_x68.py            on the owner's Mac, in the main checkout -> prints the tables, writes x68_own_library_surest_look.md
  python kt_x68.py selftest   the table code on made-up numbers (no sheet is read)
"""
import os, sys, csv, json
import numpy as np
import kt_x66 as K66
HERE = os.path.dirname(os.path.abspath(__file__)); RESULTS = os.path.join(HERE, "x68_own_library_surest_look.md"); SEED, DRAWS = 20261216, 10000
SHARES = (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)

def tables(y, P, ap):
    n = len(y); a = P.argmax(1); top = P.max(1); k = K66.kind(a, y); ok = k == 0; a_ok = ap == y; order = np.argsort(-top, kind="stable"); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""
    rng = np.random.default_rng(SEED); J = rng.integers(0, n, (DRAWS, n)); out = [f"{n} songs. The shipped rule (0.5 and above) shows a key on {pc(top >= 0.5)} percent of them and {pc(ok[top >= 0.5])} percent of those are right.", "",
        "| songs shown a key | of them right | 95 percent interval | Apple right on the same songs | a fifth away | keys that mix | least sure key shown |", "|---|---:|---|---:|---:|---:|---:|"]
    for s in SHARES:
        m = int(round(s * n)); shown = np.zeros(n, bool); shown[order[:m]] = True; hit = (ok & shown).astype(float); f = shown.astype(float)
        with np.errstate(invalid="ignore", divide="ignore"): b = hit[J].sum(1) / f[J].sum(1)
        b = b[np.isfinite(b)]; lab = "every song" if s == 1.0 else f"the surest {int(round(100 * s))} percent ({m})"
        out.append(f"| {lab} | {pc(ok[shown])} | {100 * np.percentile(b, 2.5):.1f} to {100 * np.percentile(b, 97.5):.1f} | {pc(a_ok[shown])} | {pc(k[shown] == 1)} | {pc(k[shown] <= 2)} | {top[order[m - 1]]:.2f} |")
    return out + [""]

def selftest():
    rng = np.random.default_rng(7); n = 230; y = rng.integers(0, 24, n); P = rng.dirichlet(np.ones(24) * 0.2, n); sure = rng.random(n)
    hit = rng.random(n) < 0.45 + 0.5 * sure; P[np.arange(n), np.where(hit, y, (y + 7) % 12 + 12 * (y // 12))] += 3 * sure; P /= P.sum(1, keepdims=True)
    ap = np.where(rng.random(n) < 0.8, y, (y + 12) % 24); out = tables(y, P, ap); print("\n".join(out))
    rows = [r for r in out if r.startswith("| the surest") or r.startswith("| every")]; assert len(rows) == len(SHARES)
    right = [float(r.split("|")[2]) for r in rows]; assert right[0] > right[-1], right                 # the surest keys are right more often
    assert abs(right[-1] - 100 * np.mean(P.argmax(1) == y)) < 0.06
    print("selftest passed")

def main():
    import kt_x30 as X30
    own = X30.own(); deckie = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(own, "deckie.tsv")), delimiter="\t")}
    apple = {r["song"]: r["apple"] for r in csv.DictReader(open(os.path.join(own, "apple.tsv")), delimiter="\t")}; style = json.load(open(os.path.join(own, "style.json")))
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs()]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}
    lines = ["# Key look X68: Deckie's surest keys on the owner's library (written by kt_x68.py on the owner's Mac; totals only; a look, no verdict)", ""]
    for title, sel in (("A. All the strict full-key songs", songs), ("B. The songs with a label other than Hooktheory's", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        D = X30.table_data(sel, deckie, apple, style); full = D["kind"] == "key"
        lines += [f"## {title}", ""] + tables(D["y"][full], D["P"]["shipped"][full], D["apple"][full])
    open(RESULTS, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    selftest() if sys.argv[1:2] == ["selftest"] else main()
