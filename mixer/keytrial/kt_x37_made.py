#!/usr/bin/env python3
"""Key trial X37: whole made songs for teaching the home note. The generator; the trial's rules are in kt_x37.py.

  python kt_x37_made.py make [--families 700] [--held 100] [--jobs 4]
        -> $DECKIE_KT_CACHE/x37made/<family>_<a|b>.npz: the model's spectrogram (kt_extract.logspec), the label and
           what was drawn. No audio is kept or written anywhere.
  python kt_x37_made.py wav <family> <a|b> <out.wav>     one song as audio, to listen to (not committed)
  python kt_x37_made.py census [--held]                  what the pool holds, by every drawn choice

Every sound is synthesised from oscillators, noise and filters: the instruments, drums and filters are key trial
X8's (kt_x8_made.py), used unchanged; the songs written with them are new. No sample or recording of anyone's is
used, and the key is the one chosen, so the label is exact.

WHY NOT THE EARLIER MADE MUSIC. kt_made.py (24-second loops) and kt_x8_made.py (34 to 46 seconds) were written to
teach major from minor on one home note. In every loop of both, the home chord comes first and the bass plays it,
so the home note is also the commonest bass note and the first thing heard: a model learns nothing about home from
them that counting notes does not give. The readers' open problem is the other one: right notes, wrong home.

WHAT A SONG IS HERE.
  THE NOTES. Seven notes: a major scale on a drawn note. THE HOME is one of those seven, by the mode drawn:
    aeolian (natural minor) 40 %, ionian (major) 25 %, dorian 15 %, mixolydian 10 %, phrygian 6 %, and 4 % minor
    with a major fifth chord (the raised seventh sounds in that chord only). The label is the home note with major
    or minor by the home chord's third, as the trials label modal names.
  FAMILIES. Songs come in families of two (a and b): the same seven notes, tempo, style, instruments, drums, levels,
    effects and arrangement, and two different homes among the seven. So a family's two songs use the same notes and
    sounds and differ in what the music does with them: which chord the loop starts on and rests on, where the bass
    sits, and which notes the tune comes to rest on. That difference is the whole lesson.
  THE CHORD LOOP, four or eight bars, written in the mode's own steps, from loops common in dance and pop music.
    In 30 % of songs the home chord is NOT the first chord of the loop (for example VI VII i i, or vi IV I V).
  WHAT MARKS THE HOME (the rule the labels stand on; from the writing on loop-based pop, see kt_x37.py):
    the tune's long notes and phrase endings fall on the notes of the home chord (strongly in 70 % of songs; in the
    rest the tune follows whatever chord is sounding); the home chord is never shorter than any other chord in the
    loop; and the last full section ends on the home chord in 60 % of songs.
  THE BASS plays each chord's own note in a drawn pattern (so it leaves the home note whenever the chord does), or,
    drawn apart: holds the home note under everything (20 %), or holds the home chord's fifth (8 %).
  THE CHORDS are voiced close to one another, so the lowest chord note is often not the chord's own note.
  THE ARRANGEMENT is a whole track of 40 to 64 bars in eight-bar phrases: an intro of drums and bass or of chords
    alone, a groove, a breakdown without the kick, a build with a filter opening and a noise riser, a drop with every
    part, and an outro; parts come and go at phrase starts. Styles and tempos: house 118-128, techno 126-140,
    trance 132-142, garage 128-136, drum and bass 168-176, hip-hop 82-98.
  THE MIX: side-chain pumping under a four-on-the-floor kick, reverb and echo on chords and tune, saturation, a
    drawn tilt of the whole spectrum, a soft limiter and a noise floor. Tuning off A440 by up to 40 cents; home
    notes evenly over all twelve; the kick tuned to the home note 30 % of the time and anywhere otherwise."""
import os, sys, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
from scipy import signal
import kt_x8_made as S

SR = S.SR
MAJOR = [0, 2, 4, 5, 7, 9, 11]
MODES = (("aeolian", 5, 0.40), ("ionian", 0, 0.25), ("dorian", 1, 0.15), ("mixolydian", 4, 0.10), ("phrygian", 2, 0.06), ("harmonic", 5, 0.04))
H = "V!"                                   # the major fifth chord of the 'harmonic' mode
LOOPS = {   # mode -> (loops with the home chord first, loops with it elsewhere); steps of the mode, home = 0
    "aeolian": ([[0, 5, 2, 6], [0, 6, 5, 6], [0, 3, 5, 4], [0, 5, 3, 4], [0, 2, 6, 5], [0, 0, 5, 6], [0, 4, 5, 3], [0, 6], [0, 3], [0, 5], [0]],
                [[5, 6, 0, 0], [5, 2, 6, 0], [3, 5, 0, 6], [5, 6, 0, 2], [5, 0, 6, 0]]),
    "ionian": ([[0, 4, 5, 3], [0, 5, 3, 4], [0, 3, 5, 4], [0, 3, 4, 3], [0, 2, 3, 4], [0, 5, 1, 4], [0, 3], [0, 4], [0]],
               [[5, 3, 0, 4], [3, 0, 4, 5], [3, 4, 0, 0], [1, 4, 0, 0], [3, 0, 4, 0]]),
    "dorian": ([[0, 3], [0, 3, 0, 6], [0, 6, 3, 0], [0, 2, 6, 3], [0, 1], [0]], [[6, 3, 0, 0], [3, 0, 6, 0]]),
    "mixolydian": ([[0, 6, 3, 0], [0, 6], [0, 3, 6, 3], [0, 6, 3, 3], [0]], [[6, 3, 0, 0], [3, 6, 0, 0]]),
    "phrygian": ([[0, 1], [0, 1, 0, 6], [0, 1, 2, 1], [0]], [[1, 0, 6, 0], [6, 1, 0, 0]]),
    "harmonic": ([[0, 3, 5, H], [0, 5, 3, H], [0, H], [0, 3, H, 0]], [[3, H, 0, 0], [5, H, 0, 0]]),
}
STYLES = {"house": (118, 128, 0.26), "techno": (126, 140, 0.20), "trance": (132, 142, 0.14), "garage": (128, 136, 0.10), "dnb": (168, 176, 0.14), "hiphop": (82, 98, 0.16)}
BASS = {"house": ["root8", "offbeat", "octave", "synco", "long"], "techno": ["root16", "offbeat", "acid", "synco"], "trance": ["offbeat", "root16", "octave"],
        "garage": ["synco", "long", "octave"], "dnb": ["long", "synco", "reese"], "hiphop": ["long", "808", "synco"]}

def pick(rng, items, p=None): return items[int(rng.choice(len(items), p=p))]

# ------------------------------------------------------------------------------------------ what is drawn
def draw(family):
    """everything the family's two songs share, and each song's own home, loop and tune."""
    rng = np.random.default_rng(family); P = {"family": int(family)}
    P["style"] = pick(rng, list(STYLES), [v[2] for v in STYLES.values()]); lo, hi, _ = STYLES[P["style"]]
    P["bpm"] = float(rng.uniform(lo, hi)); P["set"] = int(rng.integers(12)); P["cents"] = float(rng.uniform(-40, 40))
    names = [m[0] for m in MODES]; w = np.array([m[2] for m in MODES]); a = int(rng.choice(len(MODES), p=w))
    w2 = w.copy(); w2[[i for i, m in enumerate(MODES) if m[1] == MODES[a][1]]] = 0; b = int(rng.choice(len(MODES), p=w2 / w2.sum()))
    P["modes"] = [names[a], names[b]]
    P["bars"] = int(pick(rng, [40, 48, 56, 64])) if P["style"] != "hiphop" else int(pick(rng, [32, 40, 48]))
    P["form"] = pick(rng, ["club", "song"]); P["bass_kind"] = pick(rng, BASS[P["style"]])
    P["bass_where"] = pick(rng, ["chord", "home", "fifth"], [0.72, 0.20, 0.08]); P["chord_kind"] = pick(rng, ["pad", "stab", "pluck"])
    P["sevenths"] = bool(rng.random() < 0.3); P["arp"] = bool(rng.random() < 0.5); P["lead"] = bool(rng.random() < 0.85); P["chop"] = bool(rng.random() < 0.3)
    P["strong_tune"] = bool(rng.random() < 0.7); P["end_home"] = bool(rng.random() < 0.6); P["not_first"] = bool(rng.random() < 0.3)
    P["kick_home"] = bool(rng.random() < 0.3); P["kick_hz"] = float(rng.uniform(40, 62))
    P["reg"] = {"bass": int(rng.integers(28, 40)), "chord": int(rng.integers(50, 62)), "lead": int(rng.integers(64, 78))}
    P["lvl"] = {k: float(10 ** (rng.uniform(lo, hi) / 20)) for k, (lo, hi) in
                {"kick": (-3, 3), "hat": (-16, -6), "clap": (-10, -2), "bass": (-6, 3), "chord": (-14, -2), "arp": (-18, -8), "lead": (-12, -2), "chop": (-16, -8), "fx": (-20, -10)}.items()}
    P["swing"] = float(rng.uniform(0, 0.12)) if P["style"] in ("house", "garage", "hiphop") else 0.0
    P["pump"] = float(rng.uniform(0.2, 0.8)) if P["style"] in ("house", "techno", "trance") else 0.0
    P["rev"] = (float(rng.uniform(0.6, 2.5)), float(rng.uniform(0.08, 0.35))); P["echo"] = float(rng.uniform(0, 0.4)); P["tilt"] = float(rng.uniform(-3, 3))
    P["drive"] = float(rng.uniform(0.8, 2.2)); P["noise"] = float(10 ** (rng.uniform(-70, -45) / 20)); P["sound_seed"] = int(rng.integers(1 << 31))
    P["songs"] = []
    for mode in P["modes"]:
        r = np.random.default_rng([family, names.index(mode)]); first, later = LOOPS[mode]
        loop = list(pick(r, later if P["not_first"] else first))
        if len(loop) == 4 and r.random() < 0.25:                    # an eight-bar loop: each chord twice as long, or the home chord held
            loop = [c for c in loop for _ in (0, 1)]
        bars_each = 2 if len(loop) <= 2 else 1
        rhythm = [sorted(set(float(x) for x in r.choice(np.arange(0, 4, 0.5), size=int(r.integers(3, 6)), replace=False))) for _ in range(2)]
        steps = [int(x) for x in r.integers(-3, 4, size=16)]
        P["songs"].append({"mode": mode, "loop": loop, "bars_each": bars_each, "rhythm": rhythm, "steps": steps, "rest": [int(x) for x in r.choice([0, 0, 2, 4], size=8)],
                           "tune_seed": int(r.integers(1 << 31))})
    return P

def scale_of(P, song):
    """(home pitch class, the mode's seven notes as semitones above home, minor?)."""
    deg = {m[0]: m[1] for m in MODES}[song["mode"]]; home = (P["set"] + MAJOR[deg]) % 12
    sc = sorted((MAJOR[(deg + i) % 7] - MAJOR[deg]) % 12 for i in range(7)); return home, sc, sc[2] == 3

def label(P, which):
    home, _, minor = scale_of(P, P["songs"][which]); return home + (12 if minor else 0)

def step(sc, k): return sc[k % 7] + 12 * (k // 7)                  # semitones above home of scale step k (any integer)

def chord(sc, c, seventh):
    """a chord's notes as semitones above home (root first)."""
    if c == H: return [7, 11, 14] + ([17] if seventh else [])
    return [step(sc, c + 2 * i) for i in range(4 if seventh else 3)]

# ------------------------------------------------------------------------------------------ the arrangement
def sections(P):
    """(name, bars) in order; eight-bar phrases."""
    n = P["bars"] // 8
    if P["form"] == "club": plan = ["intro", "groove", "groove", "break", "drop", "drop", "drop", "outro"]
    else: plan = ["open", "groove", "groove", "build", "drop", "drop", "break", "outro"]
    if n <= 4: plan = [plan[0], "groove", plan[3], "drop"]
    elif n == 5: plan = [plan[0], "groove", plan[3], "drop", "outro"]
    elif n == 6: plan = [plan[0], "groove", "groove", plan[3], "drop", "outro"]
    elif n == 7: plan = [plan[0], "groove", "groove", plan[3], "drop", "drop", "outro"]
    return plan[:n]

ON = {  # section -> parts sounding
    "intro": {"kick", "hat", "bass2"}, "open": {"chord", "lead"}, "groove": {"kick", "hat", "clap", "bass", "chord"},
    "break": {"chord", "lead", "arp", "riser"}, "build": {"hat", "clap", "roll", "chord", "arp", "sweep", "riser"},
    "drop": {"kick", "hat", "clap", "bass", "chord", "arp", "lead", "chop", "crash"}, "outro": {"kick", "hat", "bass", "fade"}}

def render(P, which, voices=None, drums_from=None):
    """voices and drums_from are X40's: other players for the five parts, and other drums for the sections that have them."""
    song = P["songs"][which]; home, sc, minor = scale_of(P, song); rs = np.random.default_rng(P["sound_seed"]); rt = np.random.default_rng(song["tune_seed"])
    beat = 60.0 / P["bpm"]; bar = 4 * beat; total = P["bars"] * bar; n = int((total + 3.0) * SR)
    drums = np.zeros(n); bassb = np.zeros(n); harm = np.zeros(n); tune = np.zeros(n); fx = np.zeros(n)
    vb, vc, va, vl, vch = S.Voice(rs, "bass"), S.Voice(rs, "chord"), S.Voice(rs, "lead"), S.Voice(rs, "lead"), S.Voice(rs, "lead")
    if voices is not None: vb, vc, va, vl, vch = voices(P)
    if P["chord_kind"] == "pad": vc.a, vc.s, vc.r = 0.08, 0.9, 0.4
    k_s, c_s, s_s, h_s, o_s = S.kick(rs, S.hz((24 if home >= 4 else 36) + home, P["cents"]) if P["kick_home"] else P["kick_hz"]), S.clap(rs), S.snare(rs), S.hat(rs, False), S.hat(rs, True)
    cache = {}
    def note(v, tag, midi, dur):
        key = (tag, midi, int(dur * 200))
        if key not in cache: cache[key] = v.note(S.hz(midi, P["cents"]), dur)
        return cache[key]
    def near(base, semis): return base + ((home + semis - base) % 12)                    # the note at or above `base`
    loop, be = song["loop"], song["bars_each"]; loop_bars = len(loop) * be
    def chord_at(b): return loop[(b % loop_bars) // be]
    secs = sections(P); last_full = max(i for i, s in enumerate(secs) if s in ("drop", "groove"))
    prev = None
    for si, sec in enumerate(secs):
        on = ON[sec]
        for bb in range(8):
            b = si * 8 + bb; t0 = b * bar; c = chord_at(b)
            if P["end_home"] and si == last_full and bb == 7: c = 0                        # the last full section ends at home
            notes = chord(sc, c, P["sevenths"]); root = notes[0]
            sw = lambda x: x + (P["swing"] * 0.5 if (x * 2) % 2 == 1 else 0)               # late off-beats
            # ---- drums
            if "kick" in on:
                pat = {"dnb": [0, 2.5], "hiphop": [0, 1.75, 2.5], "garage": [0, 2.5]}.get(P["style"], [0, 1, 2, 3])
                for x in pat: S.add(drums, k_s, t0 + x * beat, P["lvl"]["kick"])
            if "clap" in on:
                for x in ([2] if P["style"] == "hiphop" else [1, 3]): S.add(drums, s_s if P["style"] in ("dnb", "hiphop") else c_s, t0 + x * beat, P["lvl"]["clap"])
            if "hat" in on:
                for x in np.arange(0, 4, 0.5 if P["style"] in ("house", "garage", "hiphop") else 0.25):
                    S.add(drums, o_s if (x % 1 == 0.5 and bb % 2 == 1 and x > 3) else h_s, t0 + sw(x) * beat, P["lvl"]["hat"] * (1.0 if x % 1 == 0.5 else 0.6))
            if "roll" in on:
                for x in np.arange(0, 4, 0.5 if bb < 4 else (0.25 if bb < 7 else 0.125)): S.add(drums, s_s, t0 + x * beat, P["lvl"]["clap"] * 0.3 * (1 + bb / 8))
            if "crash" in on and bb == 0: S.add(fx, S.highpass(rs.standard_normal(int(1.5 * SR)), 3000) * np.exp(-np.arange(int(1.5 * SR)) / SR / 0.5), t0, P["lvl"]["fx"] * 2)
            # ---- bass
            if "bass" in on or ("bass2" in on and bb >= 4):
                br = {"chord": root, "home": 0, "fifth": 7}[P["bass_where"]]; m = near(P["reg"]["bass"], br); kind = P["bass_kind"]
                if kind == "root8": ev = [(x, 0.45, m) for x in np.arange(0, 4, 0.5)]
                elif kind == "root16": ev = [(x, 0.22, m) for x in np.arange(0, 4, 0.25)]
                elif kind == "offbeat": ev = [(x + 0.5, 0.4, m) for x in range(4)]
                elif kind == "octave": ev = [(x, 0.45, m + (12 if (x * 2) % 2 else 0)) for x in np.arange(0, 4, 0.5)]
                elif kind == "synco": ev = [(x, 0.4, m + (12 if x in (1.5,) else 0)) for x in (0, 0.75, 1.5, 2.5, 3.25)]
                elif kind == "acid": ev = [(x, 0.2, m + int(pick(rs, [0, 0, 0, 12, sc[6], sc[4]]))) for x in np.arange(0, 4, 0.25)]
                elif kind == "808": ev = [(0, 1.6, m), (2.5, 1.2, m)]
                elif kind == "reese": ev = [(0, 3.9, m)]
                else: ev = [(0, 3.8, m)]
                for x, d, mm in ev: S.add(bassb, note(vb, "b", mm, d * beat), t0 + sw(x) * beat, P["lvl"]["bass"])
            # ---- chords, voiced near the last voicing
            if "chord" in on or "arp" in on:
                voic = sorted(near(P["reg"]["chord"], s_) for s_ in notes)
                if prev is not None:
                    best = min(([v + o for v in voic] for o in (-12, 0, 12)), key=lambda vv: abs(np.mean(vv) - np.mean(prev))); voic = best
                prev = voic
                if "chord" in on:
                    if P["chord_kind"] == "pad": ev = [(0, 3.9)]
                    elif P["chord_kind"] == "stab": ev = [(x, 0.3) for x in song["rhythm"][bb % 2]]
                    else: ev = [(x, 0.45) for x in np.arange(0, 4, 0.5)]
                    for x, d in ev:
                        for mm in voic: S.add(harm, note(vc, "c", mm, d * beat), t0 + sw(x) * beat, P["lvl"]["chord"] / len(voic) ** 0.5)
                if "arp" in on and P["arp"]:
                    seq = voic + [voic[0] + 12] + voic[::-1][1:]
                    for i, x in enumerate(np.arange(0, 4, 0.25)): S.add(harm, note(va, "a", seq[i % len(seq)] + 12, 0.2 * beat), t0 + x * beat, P["lvl"]["arp"])
            # ---- the tune: a two-bar figure; its long notes rest on the home chord (or, weakly, on the sounding chord)
            if ("lead" in on and P["lead"]) or ("chop" in on and P["chop"]):
                rest_of = [0, 2, 4] if P["strong_tune"] else None
                ev = []; pos = song["rest"][bb % 8]
                for i, x in enumerate(song["rhythm"][bb % 2]):
                    pos = int(np.clip(pos + song["steps"][(bb % 4) * 4 + i % 4], -3, 9)); ev.append((x, 0.4, step(sc, pos)))
                if bb % 2 == 1:                                                           # the figure's ending: a long note
                    r_ = song["rest"][bb % 8]
                    semis = step(sc, r_) if rest_of else notes[[0, 2, 1][r_ // 2 % 3] % len(notes)]
                    ev = [e for e in ev if e[0] < 2] + [(2, 1.9, semis)]
                if bb % 8 == 7: ev = [e for e in ev if e[0] < 2] + [(2, 1.9, 0 if P["strong_tune"] else notes[0])]
                for x, d, semis in ev:
                    mm = near(P["reg"]["lead"], semis)
                    if "lead" in on and P["lead"]: S.add(tune, note(vl, "l", mm, d * beat), t0 + sw(x) * beat, P["lvl"]["lead"])
                    if "chop" in on and P["chop"] and d > 1: S.add(tune, note(vch, "v", mm + 12, 0.25 * beat), t0 + (x + 1) * beat, P["lvl"]["chop"])
            if "riser" in on and bb == 4:
                m4 = int(4 * bar * SR); nz = rs.standard_normal(m4); w = np.linspace(0, 1, m4) ** 2
                S.add(fx, (S.highpass(nz, 4000) * w + S.bandpass(nz, 500, 2000) * (1 - w) * 0.3) * w, t0, P["lvl"]["fx"] * 2)
        a, z = int(si * 8 * bar * SR), int((si + 1) * 8 * bar * SR)
        if "sweep" in on:                                                                 # the filter opens over the phrase
            zi = None
            for q in range(8):
                x0, x1 = a + q * (z - a) // 8, a + (q + 1) * (z - a) // 8; sos = signal.butter(2, 300 * (8000 / 300) ** (q / 7), "low", fs=SR, output="sos")
                if zi is None: zi = signal.sosfilt_zi(sos) * harm[x0]
                harm[x0:x1], zi = signal.sosfilt(sos, harm[x0:x1], zi=zi)
        if "fade" in on:
            g = np.linspace(1, 0.25, z - a)
            for buf in (drums, bassb): buf[a:z] *= g
    if drums_from is not None: drums = drums_from(drums, P, len(secs), bar)
    # ---- the mix
    t = np.arange(n) / SR
    if P["pump"]:
        g = 1 - P["pump"] * np.exp(-((t % beat) / 0.12)); bassb *= g; harm *= g; tune *= 0.5 + 0.5 * g
    wet = harm + tune
    if P["echo"]:
        d = int(0.75 * beat * SR); e = np.zeros(n); e[d:] = tune[:-d]; e[2 * d:] += 0.5 * tune[:-2 * d]; wet = wet + P["echo"] * e
    ir_n = int(P["rev"][0] * SR); ir = np.random.default_rng(P["sound_seed"] + 1).standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR / (P["rev"][0] / 4))
    wet = wet + P["rev"][1] * signal.fftconvolve(wet, ir / np.sqrt((ir ** 2).sum()), mode="full")[:n]
    y = drums + bassb + wet + fx
    b_, a_ = signal.butter(1, 1000, "high", fs=SR); hi = signal.lfilter(b_, a_, y); y = y + (10 ** (P["tilt"] / 20) - 1) * hi
    y = y / (np.percentile(np.abs(y), 99.5) + 1e-9); y = np.tanh(y * P["drive"]) / np.tanh(P["drive"])
    y = y + P["noise"] * np.random.default_rng(P["sound_seed"] + 2).standard_normal(n)
    return (0.9 * y / np.abs(y).max()).astype(np.float32)[:int((total + 1.0) * SR)]

# ------------------------------------------------------------------------------------------ the pool
HELD_BASE, TRAIN_BASE = 500000, 5000
def out_dir(): return os.path.join(os.environ.get("DECKIE_KT_CACHE", ""), "x37made")
def out_path(family, ab): return os.path.join(out_dir(), f"{family}_{ab}.npz")

def one(family):
    import kt_extract as KE
    P = draw(family)
    for which, ab in enumerate("ab"):
        if os.path.exists(out_path(family, ab)): continue
        y = render(P, which); s = P["songs"][which]
        np.savez_compressed(out_path(family, ab) + ".tmp.npz", L=KE.logspec(y).astype(np.float16), key=np.int16(label(P, which)),
                            meta=json.dumps({k: v for k, v in P.items() if k != "songs"} | {"song": s, "first_chord_home": s["loop"][0] == 0}))
        os.replace(out_path(family, ab) + ".tmp.npz", out_path(family, ab))
    return family

def main_make(families, held, jobs):
    from multiprocessing import Pool
    import time
    os.makedirs(out_dir(), exist_ok=True); todo = [TRAIN_BASE + i for i in range(families)] + [HELD_BASE + i for i in range(held)]; t0 = time.time()
    with Pool(jobs) as pool:
        for k, _ in enumerate(pool.imap_unordered(one, todo, chunksize=2), 1):
            if k % 50 == 0: print(f"  {k}/{len(todo)} families {time.time() - t0:.0f}s", flush=True)
    print(f"made {len(todo)} families ({families} to train on, {held} held out)")

def load(held=False, n=None):
    """the pool's songs as training rows: id, L, key (0..23), target (one-hot), meta."""
    base = HELD_BASE if held else TRAIN_BASE; out = []; i = 0
    while (n is None or i < n) and os.path.exists(out_path(base + i, "a")):
        for ab in "ab":
            z = np.load(out_path(base + i, ab)); k = int(z["key"]); t = np.zeros(24, np.float32); t[k] = 1
            out.append({"id": f"{base + i}_{ab}", "L": z["L"].astype(np.float32), "key": k, "target": t, "meta": json.loads(str(z["meta"]))})
        i += 1
    return out

def main_census(held):
    import collections
    rows = load(held); c = collections.defaultdict(collections.Counter)
    for r in rows:
        m = r["meta"]
        for k in ("style", "form", "bass_kind", "bass_where", "chord_kind", "strong_tune", "end_home", "bars"): c[k][m[k]] += 1
        c["mode"][m["song"]["mode"]] += 1; c["first chord is home"][m["first_chord_home"]] += 1; c["label minor"][r["key"] >= 12] += 1; c["home"][r["key"] % 12] += 1
    print(f"{len(rows)} songs; mean length {np.mean([r['L'].shape[0] for r in rows]) / 5:.0f} s")
    for k, v in c.items(): print(f"  {k}: {dict(sorted(v.items(), key=lambda x: str(x[0])))}")

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["make"]: main_make(n("--families", 700), n("--held", 100), n("--jobs", 4))
    elif a[1:2] == ["wav"]:
        import soundfile as sf
        P = draw(int(a[2])); sf.write(a[4], render(P, "ab".index(a[3])), SR)
    elif a[1:2] == ["census"]: main_census("--held" in a)
    else: sys.exit(__doc__)
