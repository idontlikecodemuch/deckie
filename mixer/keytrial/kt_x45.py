#!/usr/bin/env python3
"""Key trial X45: show a key only when two differently taught readers agree. Evaluation only; nothing is trained
(every reader's answers are in the cache from X34, X37 and X42). Plan written and committed before any score of it.

WHY. The owner's measure: when Deckie shows a key it should be right more often, and more often than Apple, above
all on club tracks. The shipped rule shows a key when the key model's top probability is at least 0.5. Every key
model here is taught on the same songs and labels, and X33 found such readers share most of their mistakes. X42's
arranged note model has never heard a song or a key, and reads a dance clip's home note on 67 percent. If its
mistakes are different ones, then "both name the same home note" is a better sign that a key is right than the key
model's own confidence; if they are the same ones, it is not.

THE READERS. EC: X34's four round-1 students read together, their lean, one temperature fitted on the 188
validation recordings (X34's way), a key shown at 0.5. N: X42's four arranged note models (the first and its three
repeats), each with its own 50 learned numbers (fitted on the 941 training recordings, as in X42), read together.
THE RULES, on any group of clips:
  BASE   EC's key is shown where its top probability is at least 0.5 (the shipped rule).
  GATE   EC's key is shown where BASE shows it and N's likeliest key has the same home note.
  MATCH  EC alone, shown on as many clips as GATE shows: the clips with EC's highest top probabilities. The fair
         control, since any rule that shows fewer keys can be right more often.
THE MEASURE, fixed here. Club tracks: MTG's 1,270 and GiantSteps Key's 604 clips (1,874, original labels; X39 to
X43's "dance" left MTG out, which was a mistake of grouping). Of the keys shown, the percent right (the exact
key): GATE minus MATCH, 95 percent interval of a bootstrap over clips (10,000 draws, kt_x34's seed). HELPS if the
interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: BASE, GATE and MATCH against Apple on the clips each shows (Apple's own key on
the same clips); the same for a stricter gate (N names the same key, not only the home note); GiantSteps+ (checked
labels), F's electronic songs, GTZAN and the rest of F; and the tabulation behind the idea: of EC's wrong home
notes, how many N also has wrong, how many with the very same wrong note, and on how many clips at least one of
the two has the home note right.

SEEN BEFOREHAND. X42: N multiplied into EC moves the home note on GiantSteps Key and F's electronic songs by +0.2
to +0.7; it puts 17 to 33 of EC's 579 wrong homes right and 10 to 26 right ones wrong. Nothing about agreement,
confidence or the keys shown has been computed for N. X34: E2 shows 77.6 percent of the pooled clips, 73.3
percent of them right. X36: on fresh songs S is 1.9 points behind Apple on the keys S shows.
WHAT TO EXPECT. GATE will be right more often than BASE, because it shows fewer keys. Against MATCH I expect a
small gain, under 2 points, and I would not be surprised by none.
WHAT FOLLOWS. HELPS: agreement with a note model is a candidate for the rule that decides when Deckie shows a
key; it costs a second model's reading. NOT SHOWN: the note model's doubts are the key models' own; a second
reader has to differ more (the reader that does not hear the bass is the next one to try).

  python kt_x45.py tables      -> x45_agreement_results.md"""
import os, sys, csv
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; NOTE_TAGS = ("k2", "k2s1", "k2s2", "k2s3"); SHOW = 0.5

def softmax(x): x = x - x.max(-1, keepdims=True); e = np.exp(x); return e / e.sum(-1, keepdims=True)

def load():
    """per set: EC's shown-rule probabilities (n, 24), N's log-probabilities, labels, Apple's keys (-1 where none)."""
    import kt_x4 as X4, kt_x35 as X35, kt_x41 as N
    R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); lean = X.lean_of(1); sets = [s for s, _ in X.SETS]
    raw = lambda k: X.lsm(np.mean([(R37[f"C{s}/{k}"] if k == "F" else R34[f"r1_{s}/{k}"]) for s in X.ORDER], axis=0))
    def leaned(k): a = raw(k).copy(); a[:, 12:] += lean; return a
    va, yv = X.validation(); T = X4.temperature(leaned("va"), yv, X4.lean_weights(yv, X.share()))
    Z = [np.load(os.path.join(CACHE, f"x41_read{t}.npz")) for t in NOTE_TAGS]; heads = [N.learn_head(z["tr"], z["tr_y"]) for z in Z]
    F = X35.have(); ap = {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x36_clips_fmak.tsv")), delimiter="\t")}
    def key(s): k = kt.key_of(s or ""); return -1 if k is None else k
    D = {}
    for k in sets + ["F"]:
        y, apple = (X.outside(k)[1:3] if k != "F" else (np.array([s["y"] for s in F]), np.array([key(ap.get(str(s["id"]))) for s in F])))
        D[k] = {"p": softmax(leaned(k) / T), "n": X.lsm(np.mean([N.head(z[k], W, b) for z, (W, b) in zip(Z, heads)], axis=0)), "y": np.asarray(y), "apple": np.asarray(apple)}
    return D, T, lean, np.array([s["style"] == "Electronic" for s in F])

def boot_ratio(num_a, den_a, num_b, den_b, draws=10000):
    """percent right among shown, rule a minus rule b, with a 95 percent interval over resampled clips."""
    rng = np.random.default_rng(X.BOOT_SEED); n = len(den_a); d = []
    f = lambda nu, de: 100 * nu.sum() / max(de.sum(), 1)
    for _ in range(draws):
        i = rng.integers(0, n, n); d.append(f(num_a[i], den_a[i]) - f(num_b[i], den_b[i]))
    return f(num_a, den_a) - f(num_b, den_b), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))

def main_tables():
    D, T, lean, el = load(); lines = []; say = lines.append; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"
    G = {"club tracks, MTG and GiantSteps Key (the measure)": [("mtg", None), ("gs", None)], "MTG": [("mtg", None)], "GiantSteps Key": [("gs", None)], "GiantSteps+ (checked labels)": [("gsplus", None)],
         "F electronic": [("F", el)], "GTZAN": [("gtzan", None)], "the rest of F": [("F", ~el)]}
    cat = lambda f, parts: np.concatenate([D[s][f] if m is None else D[s][f][m] for s, m in parts])
    say("# Key trial X45: results (written by kt_x45.py tables)\n")
    say(f"EC: X34's four round-1 students together, lean {lean:.4f}, temperature {T:.3f}. N: X42's four arranged note models together, each with its 50 learned numbers.\n")
    say("## Do the two readers make the same mistakes? (the home note, each reader's likeliest key)\n")
    say("| clips | n | EC right | N right | both right | at least one right | of EC's wrong: N also wrong | N names the very same wrong note | of EC's right: N right |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for g, parts in G.items():
        p, n, y = cat("p", parts), cat("n", parts), cat("y", parts); eh, nh, yh = p.argmax(1) % 12, n.argmax(1) % 12, y % 12; ew = eh != yh
        say(f"| {g} | {len(y)} | {pc(~ew)} | {pc(nh == yh)} | {pc(~ew & (nh == yh))} | {pc(~ew | (nh == yh))} | {pc(nh[ew] != yh[ew])} | {pc(nh[ew] == eh[ew])} | {pc(nh[~ew] == yh[~ew])} |")
    verdict = None
    for strict in (False, True):
        say(f"\n## Keys shown, percent right (exact key){': the stricter gate, N names the same key' if strict else ': the gate, N names the same home note'}\n")
        say("| clips | n | BASE shows | BASE right | GATE shows | GATE right | MATCH right | GATE minus MATCH | interval | GATE minus BASE | Apple on GATE's clips | GATE minus Apple there | interval | BASE minus Apple on BASE's clips | interval |\n|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|---|")
        for g, parts in G.items():
            p, n, y, a = cat("p", parts), cat("n", parts), cat("y", parts), cat("apple", parts); t = p.argmax(1); top = p.max(1); ok = t == y
            base = top >= SHOW; agree = (n.argmax(1) == t) if strict else (n.argmax(1) % 12 == t % 12); gate = base & agree
            match = np.zeros(len(y), bool); match[np.argsort(-top, kind="stable")[:int(gate.sum())]] = True
            d, lo, hi = boot_ratio(ok & gate, gate, ok & match, match)
            if verdict is None: verdict = ("HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", d, lo, hi)
            has = a >= 0; ga, ba = gate & has, base & has; da = boot_ratio(ok & ga, ga, (a == y) & ga, ga); db = boot_ratio(ok & ba, ba, (a == y) & ba, ba)
            say(f"| {g} | {len(y)} | {pc(base)} | {pc(ok[base])} | {pc(gate)} | {pc(ok[gate])} | {pc(ok[match])} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} | {100 * (ok[gate].mean() - ok[base].mean()):+.1f} | {pc((a == y)[ga])} | "
                f"{da[0]:+.1f} | {da[1]:+.1f} to {da[2]:+.1f} | {db[0]:+.1f} | {db[1]:+.1f} to {db[2]:+.1f} |")
    v, d, lo, hi = verdict
    say(f"\n**Verdict by the plan: {v}** (club tracks, percent of shown keys right, GATE minus MATCH {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}).")
    open(os.path.join(kt.HERE, "x45_agreement_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    if sys.argv[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
