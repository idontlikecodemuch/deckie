#!/usr/bin/env python3
"""Key look X66: what kind of mistakes Deckie makes on the owner's library, beside Apple's. A look: no verdict,
nothing decided by it. Evaluation only and private: it reads key trial X30's private sheets (the stored readings,
Apple's keys, the labels); no audio is read, nothing is trained or tuned, and only totals and percentages are
written.

WHY. On the public test sets Deckie and Apple are within a few points of each other (30-second clips of bought
music 67.8 against 69.1; the fresh Free Music Archive songs 67.3 against 70.6). On the owner's library the gap is
eleven points (68.9 against 79.8, X63's table), and nothing tried since has moved it. No count yet says what the
gap is made of. If it is mostly one kind of mix-up (the relative key, a fifth, the other mode on the same home
note) the next idea is about that kind; if it is far misses spread evenly, it is about the music itself.

WHAT IS COUNTED, for the shipped file as shipped and for Apple, on X30's strict full-key songs, all of them, then
those with a label other than Hooktheory's, then those with Hooktheory's label only:
  - each key as right, a fifth away (same mode), the relative key, the other mode on the same home note, or other;
  - the share of labels, of Deckie's keys and of Apple's keys that are minor;
  - both right, only Deckie, only Apple, neither; and, where only Apple is right, the kind of Deckie's mistake.

  python kt_x66.py            on the owner's Mac, in the main checkout -> prints the tables, writes x66_own_library_mistakes_look.md
  python kt_x66.py selftest   the table code on made-up numbers (no sheet is read)
"""
import os, sys, csv, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); RESULTS = os.path.join(HERE, "x66_own_library_mistakes_look.md")
KINDS = ("right", "a fifth away", "the relative key", "the other mode, same home note", "other")

def kind(a, y):
    """-> index into KINDS for each key a against label y (0..11 major, 12..23 minor)."""
    a, y = np.asarray(a), np.asarray(y); d = (a % 12 - y % 12) % 12; same = (a // 12) == (y // 12)
    fifth = same & np.isin(d, (5, 7)); rel = ~same & (((y < 12) & (d == 9)) | ((y >= 12) & (d == 3))); par = ~same & (d == 0)
    return np.where(a == y, 0, np.where(fifth, 1, np.where(rel, 2, np.where(par, 3, 4))))

def tables(y, a, ap):
    n = len(y); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; ka, kp = kind(a, y), kind(ap, y); out = [f"{n} songs.", ""]
    out += ["| the key given is | Deckie, percent | Apple, percent |", "|---|---:|---:|"] + [f"| {t} | {pc(ka == i)} | {pc(kp == i)} |" for i, t in enumerate(KINDS)]
    out += ["", f"Minor: {pc(y >= 12)} percent of the labels, {pc(a >= 12)} of Deckie's keys, {pc(ap >= 12)} of Apple's. Home note right: Deckie {pc(a % 12 == y % 12)}, Apple {pc(ap % 12 == y % 12)}. "
            f"Mode right: Deckie {pc(a // 12 == y // 12)}, Apple {pc(ap // 12 == y // 12)}.", ""]
    out += [f"Both right {pc((ka == 0) & (kp == 0))}, only Deckie {pc((ka == 0) & (kp != 0))}, only Apple {pc((ka != 0) & (kp == 0))}, neither {pc((ka != 0) & (kp != 0))}; "
            f"the two give the same key on {pc(a == ap)} percent and that key is right on {pc((a == y)[a == ap])}.", ""]
    m = (ka != 0) & (kp == 0); w = (ka == 0) & (kp != 0)
    out += [f"| where only one is right | songs | the other's key is: {' | '.join(KINDS[1:])} |", "|---|---:|" + "---:|" * 4,
            f"| only Apple right: Deckie's key | {int(m.sum())} | " + " | ".join(str(int((ka[m] == i).sum())) for i in range(1, 5)) + " |",
            f"| only Deckie right: Apple's key | {int(w.sum())} | " + " | ".join(str(int((kp[w] == i).sum())) for i in range(1, 5)) + " |", ""]
    for name, sel in (("labels in major", y < 12), ("labels in minor", y >= 12)):
        out.append(f"On the {int(sel.sum())} {name}: Deckie right {pc(ka[sel] == 0)}, Apple {pc(kp[sel] == 0)}; relative key Deckie {pc(ka[sel] == 2)}, Apple {pc(kp[sel] == 2)}; other mode Deckie {pc(ka[sel] == 3)}, Apple {pc(kp[sel] == 3)}.")
    return out + [""]

def selftest():
    y = np.array([0, 0, 0, 0, 0, 12, 12, 12, 12]); a = np.array([0, 7, 5, 21, 12, 12, 3, 0, 14])
    assert list(kind(a, y)) == [0, 1, 1, 2, 3, 0, 2, 3, 4], list(kind(a, y))
    rng = np.random.default_rng(5); n = 230; y = rng.integers(0, 24, n); ap = np.where(rng.random(n) < 0.8, y, (y + 7) % 12 + 12 * (y // 12)); a = np.where(rng.random(n) < 0.7, y, (y + 12) % 24)
    out = tables(y, a, ap); print("\n".join(out)); assert out[0] == "230 songs."
    print("selftest passed")

def main():
    import kt_x30 as X30
    own = X30.own(); deckie = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(own, "deckie.tsv")), delimiter="\t")}
    apple = {r["song"]: r["apple"] for r in csv.DictReader(open(os.path.join(own, "apple.tsv")), delimiter="\t")}; style = json.load(open(os.path.join(own, "style.json")))
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs()]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}
    lines = ["# Key look X66: the kinds of mistakes on the owner's library (written by kt_x66.py on the owner's Mac; totals only; a look, no verdict)", ""]
    for title, sel in (("A. All the strict full-key songs", songs), ("B. The songs with a label other than Hooktheory's", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]]),
                       ("C. The songs whose only label is from Hooktheory", [s for s in songs if lists.get(s[0]) == ["Hooktheory"]])):
        D = X30.table_data(sel, deckie, apple, style); full = D["kind"] == "key"; P = D["P"]["shipped"][full]
        lines += [f"## {title}", ""] + tables(D["y"][full], P.argmax(1), D["apple"][full])
    open(RESULTS, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    selftest() if sys.argv[1:2] == ["selftest"] else main()
