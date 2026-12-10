#!/usr/bin/env python3
"""Key trial X42: the note model with a DJ's kit, three ways of teaching it. Evaluation only. No audio,
spectrograms or trained numbers are committed. Plan written before any model of this trial was trained.

WHY. X41 teaches a model on single recorded notes and reads a song's key from the notes it hears. Its kit is 53
instruments, a small orchestra, and its examples are random notes. The owner's three points, taken here: a larger
kit of the kind a dance record is made from; single notes alone as the control; and notes laid out as they are in
a track, since random notes almost never give the octaves, fifths and chords that real music is made of and that
hide inside each other's overtones.

THE KIT. NSynth's training part (Google, CC BY 4.0): every instrument it calls synthetic or electronic (basses,
synth leads, keyboards, organs, guitars, mallets, and the rest), and its acoustic keyboards and voices; the notes
at velocities 75 and 127 with pitch 33 to 96. By the census (`python kt_x42.py census`): 598 instruments, 63,828
notes: 183 basses, 138 keyboards, 124 organs, 58 guitars, 48 voices, 19 mallets, 13 synth leads and 15 others.
90 of the instruments are held out to check each note model. Drums: the 807 open
drums-only Freesound loops of X41.

THREE NOTE MODELS, each X41's in every other respect (the key model's shape, twelve yes-or-no outputs, 6,000 steps
of 64 four-second examples, 16,000 examples and 2,000 from held-out instruments; never a key). One thing is added
for all three: besides which of the twelve notes are sounding, the model says which note is the lowest one
sounding (twelve more yes-or-no outputs). How much of each note a song holds says little about which of them is
home; where the bass sits says more:
  K1  SINGLE    one note, alone, from its start. The control.
  K   STACKS    one to four notes of any instruments and pitches at once, each at its own loudness and start;
                under half of them a drum loop. X41's way.
  K2  ARRANGED  a moment of a track: a bass instrument on the root of a chord (on its fifth 15 times in 100), low;
                a chord instrument on a major or minor triad, a seventh chord, a suspended chord or a bare fifth,
                in the middle, the root sometimes doubled; 6 times in 10 a lead instrument on one or two notes
                above, from the chord or the scale around it; under 6 in 10 a drum loop. The root is any of the
                twelve notes with the same chance. Nothing is labelled but the notes present.

FROM NOTES TO A KEY, AND THE MEASURE: X41's, for each of the three, with two profiles of a recording in place of
one (how much of each note; how often each note is the lowest), so H is 50 numbers learned on the 941
training recordings (a weight per note for each profile, for major and for minor, the same at every home); EC and H multiplied with the power w chosen on the 188 validation recordings; home note right
on the 1,836 dance clips, EC with the note model against EC alone, paired bootstrap, 10,000 draws: HELPS, HARMS or
NOT SHOWN. Three verdicts are read together: one HELPS among three is a lead to confirm on songs nothing has
read, not a result; the order of the three (does ARRANGED beat STACKS beat SINGLE, alone and joined) is the
finding either way.

ADDED AFTER THE FIRST RESULTS (ARRANGED helps, +0.7, +0.1 to +1.3; SINGLE not shown): ARRANGED trained three more
times on the same examples from other random starts (--seed 1, 2, 3), each read by the same measure. If the gain
is the note model's and not one training's luck, it shows again.

  python kt_x42.py kit                     <- the archive on standard input; keeps the kit's notes (see the code)
  python kt_x42.py census
  python kt_x42.py pool <1|k|2> [--jobs 2] -> $DECKIE_KT_CACHE/x41_poolk<..>.npz
  python kt_x42.py train <1|k|2>           -> $DECKIE_KT_CACHE/x41_nk<..>.pt, .json     (kt_x41's trainer)
  python kt_x42.py read <1|k|2> [--jobs 2] -> $DECKIE_KT_CACHE/x41_readk<..>.npz
  python kt_x42.py tables                  -> x42_kit_<single|stacks|arranged>_results.md, x42_kit_results.md
"""
import os, sys, re, json, collections
import numpy as np
import kt, kt_x34 as X, kt_x41 as N

CACHE = X.CACHE; SR = N.SR; KIT = os.path.join(N.NS, "nsynth-train")
PAT = re.compile(r"^(([a-z_]+)_(acoustic|electronic|synthetic)_(\d{3}))-(\d{3})-(\d{3})\.wav$")
def wanted(fam, src, pitch, vel): return (src in ("electronic", "synthetic") or fam in ("keyboard", "vocal")) and vel in (75, 127) and 24 <= pitch <= 96
NAMES = {"1": "single", "k": "stacks", "2": "arranged"}
ROLE = {"bass": ("bass",), "chord": ("keyboard", "organ", "guitar", "string", "mallet", "synth_lead", "vocal"), "lead": ("synth_lead", "keyboard", "vocal", "guitar", "mallet", "brass", "reed", "flute", "organ")}
CHORDS = [((0, 4, 7), 0.22, "maj"), ((0, 3, 7), 0.30, "min"), ((0, 4, 7, 11), 0.08, "maj"), ((0, 3, 7, 10), 0.15, "min"), ((0, 4, 7, 10), 0.07, "maj"), ((0, 5, 7), 0.06, "maj"), ((0, 7), 0.12, "min")]
SCALE = {"maj": (0, 2, 4, 5, 7, 9, 11), "min": (0, 2, 3, 5, 7, 8, 10)}

def main_kit():
    """NSynth's training archive as a stream on standard input; only the kit's notes are written."""
    import tarfile
    os.makedirs(os.path.join(KIT, "audio"), exist_ok=True); kept = 0
    with tarfile.open(fileobj=sys.stdin.buffer, mode="r|gz") as t:
        for m in t:
            g = PAT.match(os.path.basename(m.name)) if m.isfile() and m.name.startswith("nsynth-train/audio/") else None
            if g and wanted(g.group(2), g.group(3), int(g.group(5)), int(g.group(6))):
                open(os.path.join(KIT, "audio", os.path.basename(m.name)), "wb").write(t.extractfile(m).read()); kept += 1
    print("kept", kept)

_K = {}
def kit(lo=N.LO):
    """instrument -> {"family", "held", "notes": {pitch: [paths]}}, pitches lo..N.HI."""
    if lo not in _K:
        K = _K[lo] = {}
        for f in sorted(os.listdir(os.path.join(KIT, "audio"))):
            g = PAT.match(f)
            if g and wanted(g.group(2), g.group(3), int(g.group(5)), int(g.group(6))) and lo <= int(g.group(5)) <= N.HI:
                d = K.setdefault(g.group(1), {"family": g.group(2), "source": g.group(3), "held": N.held_out(g.group(1)), "notes": collections.defaultdict(list)})
                d["notes"][int(g.group(5))].append(os.path.join(KIT, "audio", f))
    return _K[lo]

def main_census():
    K = kit(); c = collections.Counter((v["family"], v["source"]) for v in K.values())
    print(f"{len(K)} instruments, {sum(1 for v in K.values() if v['held'])} held out, {sum(len(p) for v in K.values() for p in v['notes'].values())} notes; drum loops {len(N.drum_loops())}")
    print(dict(sorted(c.items())))

_G = {}
def _one(job):
    """one four-second example of the kind asked for: (20 frames, 148 bins) and the twelve yes-or-no answers."""
    import soundfile as sf, soxr, kt_extract as KE
    seed, held, mode = job
    if not _G: _G["drums"] = N.drum_loops()
    rng = np.random.default_rng(seed); K = [v for v in kit().values() if v["held"] == held]; n = 4 * SR; y = np.zeros(n); lab = np.zeros(24, np.float32); tune = 2 ** (rng.uniform(-30, 30) / 1200); low = []
    def play(ins, pitch, at, db):
        paths = ins["notes"][pitch]; x, sr = sf.read(paths[int(rng.integers(len(paths)))], dtype="float32"); x = soxr.resample(x, sr * tune, SR)
        a = int(at * SR); m = min(len(x), n - a); y[a:a + m] += x[:m] / (np.abs(x).max() + 1e-9) * 10 ** (-db / 20); lab[pitch % 12] = 1; low.append(pitch)
    def some(ins): p = sorted(ins["notes"]); return p[int(rng.integers(len(p)))]
    def of(role): c = [v for v in K if v["family"] in ROLE[role]]; return c[int(rng.integers(len(c)))]
    def near(ins, pc, lo, hi):
        c = [p for p in ins["notes"] if p % 12 == pc and lo <= p <= hi]; return c[int(rng.integers(len(c)))] if c else None
    drums = 0.0
    if mode == "1": ins = K[int(rng.integers(len(K)))]; play(ins, some(ins), 0, 0)
    elif mode == "k":
        for _ in range(int(rng.integers(1, 5))): ins = K[int(rng.integers(len(K)))]; play(ins, some(ins), rng.uniform(0, 1.0), rng.uniform(0, 12))
        drums = 0.5
    else:
        root = int(rng.integers(12)); tones, _, kind = CHORDS[int(rng.choice(len(CHORDS), p=[c[1] for c in CHORDS]))]
        b = of("bass"); p = near(b, (root + (7 if rng.random() < 0.15 else 0)) % 12, 33, 47)
        if p is not None: play(b, p, rng.uniform(0, 0.2), rng.uniform(0, 6))
        c = of("chord")
        for t in tones + ((0,) if rng.random() < 0.3 else ()):
            p = near(c, (root + t) % 12, 48, 72)
            if p is not None: play(c, p, rng.uniform(0, 0.05), rng.uniform(3, 9))
        if rng.random() < 0.6:
            l = of("lead")
            for _ in range(int(rng.integers(1, 3))):
                t = tones[int(rng.integers(len(tones)))] if rng.random() < 0.6 else SCALE[kind][int(rng.integers(7))]; p = near(l, (root + t) % 12, 60, 86)
                if p is not None: play(l, p, rng.uniform(0, 2.0), rng.uniform(0, 9))
        drums = 0.6
    if rng.random() < drums and np.abs(y).max() > 0:
        d, sr = sf.read(_G["drums"][int(rng.integers(len(_G["drums"])))], dtype="float32", always_2d=True); d = soxr.resample(d.mean(axis=1), sr, SR)
        if len(d) > SR // 2 and np.abs(d).max() > 0:
            d = np.resize(np.roll(d, -int(rng.integers(len(d)))), n); y += d * (np.sqrt((y ** 2).mean()) / (np.sqrt((d ** 2).mean()) + 1e-9)) * rng.uniform(0.3, 1.5)
    if low: lab[12 + min(low) % 12] = 1                                                  # which note is the lowest sounding
    y = (0.9 * y / (np.abs(y).max() + 1e-9)).astype(np.float32)
    return KE.logspec(y)[:N.WIN].astype(np.float16), lab

def main_pool(mode, jobs):
    from multiprocessing import Pool
    todo = [(1000 + i, False, mode) for i in range(N.N_TRAIN)] + [(900000 + i, True, mode) for i in range(N.N_HELD)]
    with Pool(jobs) as pool: res = pool.map(_one, todo, chunksize=64)
    L = np.stack([r[0] for r in res]); Y = np.stack([r[1] for r in res])
    np.savez_compressed(os.path.join(CACHE, f"x41_poolk{mode}.npz"), L=L, Y=Y, held=np.array([j[1] for j in todo]))
    print(f"{NAMES[mode]}: {len(L)} examples; notes per example {Y[:, :12].sum(1).mean():.2f}; share of each note {np.round(Y[:, :12].mean(0), 2).tolist()}")

def tag_of(mode, seed): return "k" + mode + ("" if seed == 41 else f"s{seed}")

def main_tables():
    lines = ["# Key trial X42: the three note models side by side (written by kt_x42.py tables)\n",
             "| note model | held-out instruments: F1 | every note right | power w chosen | EC with it minus EC, home note, 1,836 dance clips | interval | EC's wrong homes put right | right homes put wrong | verdict |", "|---|---:|---:|---:|---:|---|---:|---:|---|"]
    for mode, sd in [("1", 41), ("k", 41), ("2", 41), ("2", 1), ("2", 2), ("2", 3)]:
        tag = "k" + mode + ("" if sd == 41 else f"s{sd}"); name = NAMES[mode] + ("" if sd == 41 else f", trained again (seed {sd})")
        if not os.path.exists(os.path.join(CACHE, f"x41_read{tag}.npz")): continue
        N.main_tables(tag, title=f"# Key trial X42, {name}: results (written by kt_x42.py tables)\n", out=f"x42_kit_{NAMES[mode]}{'' if sd == 41 else f'_seed{sd}'}_results.md")
        v, d, lo, hi, fixed, broken, wrong, w, info = N.RESULT[tag]
        lines.append(f"| {name} | {100 * info['held_f1']:.1f} | {100 * info['held_all_right']:.1f} | {w} | {d:+.1f} | {lo:+.1f} to {hi:+.1f} | {fixed} of {wrong} | {broken} | {v} |")
    open(os.path.join(kt.HERE, "x42_kit_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["kit"]: main_kit()
    elif a[1:2] == ["census"]: main_census()
    elif a[1:2] == ["pool"] and a[2:3] and a[2] in NAMES: main_pool(a[2], n("--jobs", 2))
    elif a[1:2] == ["train"] and a[2:3] and a[2] in NAMES: N.main_train(n("--threads", 1), tag_of(a[2], n("--seed", 41)), n("--seed", 41), "k" + a[2])
    elif a[1:2] == ["read"] and a[2:3] and a[2] in NAMES: N.main_read(n("--jobs", 2), tag_of(a[2], n("--seed", 41)))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
