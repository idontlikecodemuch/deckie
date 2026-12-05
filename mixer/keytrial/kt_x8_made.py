#!/usr/bin/env python3
"""Key trial X8: short club-style pieces made by rule in a chosen key, for teaching the key model the mode.

  python kt_x8_made.py make [--pairs 1200] [--held 200] [--jobs 4]
        -> $DECKIE_KT_CACHE/x8made/<pair>_<maj|min>.npz: the model's spectrogram (kt_extract.logspec), the label and
           what was drawn. No audio is kept or written anywhere.
  python kt_x8_made.py wav <pair> <maj|min> <out.wav>    one piece as audio, to listen to (not committed)
  python kt_x8_made.py census                            what the pool holds, by every drawn choice

Every sound is synthesised here from oscillators, noise and filters (numpy and scipy); no sample, recording or
preset of anyone else's is used. The key is the one chosen, so the label is exact.

TWINS. Pieces come in pairs. A pair is drawn once from its seed: style, tempo, home note, progression, voicing,
parts, rhythm, sounds, levels, effects, arrangement. Every pitched note is written as a step of a seven-note scale
(or, for a borrowed chord, as a fixed number of semitones above the home note). The major twin reads the steps in a
major scale, the minor twin in a minor one; nothing else differs. So the twins differ only in the notes that carry
the mode: the third always; the sixth and the seventh when the two scales differ there. Which scales:

  major side   ionian (the major scale) 70 %, mixolydian (flat seventh) 30 %
  minor side   aeolian (natural minor) 50 %, dorian (raised sixth) 25 %, phrygian (flat second) 15 %, harmonic (raised
               seventh) 10 %
  A mixolydian piece and a dorian twin differ in the third alone: the hardest pair there is.

Labels: the major twin is "home note major", the minor twin "home note minor", whatever the other notes.

STYLES (tempo, beats a minute): house 118-128, techno 125-140, disco 110-124, hip-hop 80-98, drum and bass 165-178.
Drum patterns, swing, bass kinds and sounds are drawn from pools that depend on the style.

THE SPARSE TEXTURES WHERE THE MODE IS HARD, all drawn often:
  one-chord vamps (18 % of pairs); bass with no third (pedal on the home note, root and fifth, octaves, or the
  chord's root only) in most pairs; chords as power chords (root and fifth) or rootless shells; borrowed chords
  (flat six, flat three, flat seven as major triads, shared by both twins, so a major piece may sound mostly minor);
  breakdowns and intros with drums and bass only. One rule keeps the label honest: somewhere in the piece a part
  plays the home chord's third; if the draw left none, the lead is switched on and its motif given the third.

VARIETY, so that a model cannot learn the generator's habits: tuning off A440 by up to 40 cents; home notes evenly
over all twelve; bass, chord and lead registers drawn; oscillators (band-limited saw, square, pulse, triangle,
sine, detuned stacks, two-operator FM, organ drawbars, a decaying piano-like tone, pluck) with drawn filters,
envelopes and detune; a kick tuned to the home note 40 % of the time and anywhere else otherwise; toms and congas at
pitches unrelated to the key; reverb (synthesised decaying noise), echoes, saturation, side-chain pumping, tilt EQ,
a noise floor or crackle; part levels drawn over a wide range; a length of 34 to 46 seconds."""
import os, sys, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
from scipy import signal

SR = 44100
MAJOR_SIDE = (("ionian", [0, 2, 4, 5, 7, 9, 11], 0.70), ("mixolydian", [0, 2, 4, 5, 7, 9, 10], 0.30))
MINOR_SIDE = (("aeolian", [0, 2, 3, 5, 7, 8, 10], 0.50), ("dorian", [0, 2, 3, 5, 7, 9, 10], 0.25),
              ("phrygian", [0, 1, 3, 5, 7, 8, 10], 0.15), ("harmonic", [0, 2, 3, 5, 7, 8, 11], 0.10))
STYLES = {"house": (118, 128), "techno": (125, 140), "disco": (110, 124), "hiphop": (80, 98), "dnb": (165, 178)}
STYLE_P = {"house": 0.28, "techno": 0.24, "disco": 0.14, "hiphop": 0.17, "dnb": 0.17}
# a chord is ("d", step): the triad on that step of the piece's own scale; or ("b", semitones, "maj"): a borrowed major
# triad at a fixed distance from the home note, the same in both twins
D = lambda s: ("d", s)
B = lambda r: ("b", r, "maj")
PROGS = (("vamp", 0.18, [[D(0)]]),
         ("two", 0.30, [[D(0), D(3)], [D(0), D(4)], [D(0), D(5)], [D(0), B(10)], [D(0), B(8)], [D(0), D(1)], [D(0), D(6)]]),
         ("four", 0.30, [[D(0), D(4), D(5), D(3)], [D(0), D(3), D(4), D(3)], [D(0), D(5), D(3), D(4)], [D(0), D(3), D(0), D(4)],
                         [D(0), D(0), D(3), D(4)], [D(0), D(2), D(3), D(4)], [D(0), D(5), D(1), D(4)]]),
         ("borrowed", 0.22, [[D(0), B(8), B(3), B(10)], [D(0), B(10), B(8), B(10)], [D(0), D(3), B(8), B(10)], [D(0), B(8), B(10), D(0)],
                             [D(0), D(4), B(8), D(3)], [D(0), B(3), D(3), B(10)]]))
BASS_KINDS = {"house": ["root8", "offbeat", "pedal", "walk", "fifth", "octave"], "techno": ["pedal", "offbeat", "acid", "root8", "fifth"],
              "disco": ["octave", "walk", "root8", "fifth"], "hiphop": ["808", "walk", "root_long", "pedal"], "dnb": ["reese", "root_long", "walk", "pedal"]}
THIRDLESS_BASS = {"root8", "offbeat", "pedal", "fifth", "octave", "808", "root_long", "reese"}   # never the third on purpose (a chord root may be it)

# ------------------------------------------------------------------------------------------ oscillators
def blep(t, dt):
    out = np.zeros_like(t); a = t < dt; x = t[a] / dt[a] if np.ndim(dt) else t[a] / dt; out[a] = 2 * x - x * x - 1
    b = t > 1 - dt; x = (t[b] - 1) / (dt[b] if np.ndim(dt) else dt); out[b] = x * x + 2 * x + 1
    return out

def saw(freq, n, ph0):
    dt = np.broadcast_to(np.asarray(freq, np.float64) / SR, (n,)).copy(); ph = (ph0 + np.cumsum(dt)) % 1.0
    return 2 * ph - 1 - blep(ph, dt)

def square(freq, n, ph0, width=0.5):
    return saw(freq, n, ph0) - saw(freq, n, (ph0 + width) % 1.0) + (2 * width - 1)

def additive(freq, n, ph0, amps, inharm=0.0, decays=None):
    t = np.arange(n) / SR; out = np.zeros(n); f = np.broadcast_to(np.asarray(freq, np.float64), (n,))
    phase = 2 * np.pi * np.cumsum(f) / SR
    for h, a in enumerate(amps, 1):
        if a == 0: continue
        r = h * np.sqrt(1 + inharm * h * h)
        if f[0] * r > 9000: break
        part = a * np.sin(r * phase + ph0 * h * 6.28)
        if decays is not None: part = part * np.exp(-t * decays * h)
        out += part
    return out

def osc(kind, freq, n, rng_vals):
    """rng_vals: a fixed tuple of random numbers drawn for this part (the same for both twins)."""
    u = rng_vals
    if kind == "saw": return saw(freq, n, u[0])
    if kind == "square": return square(freq, n, u[0])
    if kind == "pulse": return square(freq, n, u[0], 0.15 + 0.3 * u[1])
    if kind == "triangle": return additive(freq, n, u[0], [1 / (h * h) * (1 if h % 2 else 0) * (-1) ** ((h - 1) // 2) for h in range(1, 12)])
    if kind == "sine": return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(freq, (n,))) / SR + u[0])
    if kind == "stack":
        k = 3 + int(u[2] * 4); spread = 0.004 + 0.012 * u[1]
        return sum(saw(np.asarray(freq) * (1 + spread * (j - (k - 1) / 2) / k), n, (u[0] + 0.37 * j) % 1) for j in range(k)) / np.sqrt(k)
    if kind == "fm":
        ratio = (1, 2, 3, 0.5, 1.5)[int(u[2] * 5)]; t = np.arange(n) / SR; idx = (0.5 + 4 * u[1]) * np.exp(-t * (1 + 8 * u[3]))
        f = np.broadcast_to(freq, (n,)); ph = 2 * np.pi * np.cumsum(f) / SR
        return np.sin(ph + idx * np.sin(ratio * ph))
    if kind == "organ":
        dr = [1, 0.5 + 0.5 * u[1], 0.6 * u[2], 0.5 * u[3], 0, 0.3 * u[1], 0, 0.25 * u[2]]
        return additive(freq, n, u[0], dr) / 1.8
    if kind == "piano":
        return additive(freq, n, u[0], [1 / h ** (1.0 + u[1]) for h in range(1, 16)], inharm=0.0002 + 0.0006 * u[2], decays=1.5 + 3 * u[3]) / 1.4
    if kind == "pluck":
        return additive(freq, n, u[0], [1 / h ** (0.6 + u[1]) for h in range(1, 20)], decays=3 + 10 * u[3]) / 1.6
    raise ValueError(kind)

def lowpass(x, fc, q=0.707):
    fc = float(np.clip(fc, 60, SR * 0.45)); sos = signal.butter(2, fc, "low", fs=SR, output="sos"); return signal.sosfilt(sos, x)

def highpass(x, fc):
    sos = signal.butter(2, float(np.clip(fc, 20, SR * 0.45)), "high", fs=SR, output="sos"); return signal.sosfilt(sos, x)

def bandpass(x, lo, hi):
    sos = signal.butter(2, [lo, min(hi, SR * 0.45)], "band", fs=SR, output="sos"); return signal.sosfilt(sos, x)

def adsr(n, a, d, s, r, gate):
    """n samples; attack, decay, release in seconds, sustain level; the note is held for `gate` seconds."""
    t = np.arange(n) / SR; env = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-3)))
    rel = t > gate; env[rel] = env[rel] * np.exp(-(t[rel] - gate) / max(r, 1e-3)); return env

# ------------------------------------------------------------------------------------------ a part's sound
class Voice:
    """A pitched instrument: oscillator, filter (with an envelope sweep), envelope, detune; all drawn once."""
    def __init__(self, rng, role):
        pools = {"bass": ["saw", "square", "sine", "triangle", "fm", "pulse", "stack"], "chord": ["saw", "stack", "square", "organ", "piano", "pluck", "fm", "triangle", "pulse"],
                 "lead": ["saw", "square", "pulse", "sine", "fm", "pluck", "piano", "triangle", "stack"]}
        self.kind = pools[role][int(rng.integers(len(pools[role])))]
        self.u = tuple(rng.random(4))
        self.cut = float(np.exp(rng.uniform(np.log(300), np.log(6000))))          # filter cutoff, Hz
        self.cut_env = float(rng.uniform(0, 3)) if rng.random() < 0.5 else 0.0     # extra cutoff at the start, octaves
        self.cut_dec = float(rng.uniform(0.03, 0.4))
        self.a = float(rng.choice([0.002, 0.005, 0.01, 0.03, 0.08])); self.d = float(rng.uniform(0.05, 0.6))
        self.s = float(rng.uniform(0.0, 1.0)); self.r = float(rng.uniform(0.02, 0.4))
        self.sub = role == "bass" and rng.random() < 0.4                            # a sine an octave down
        self.drive = float(rng.uniform(0, 3)) if rng.random() < 0.35 else 0.0
        self.vib = float(rng.uniform(0.0, 0.15)) if role == "lead" and rng.random() < 0.3 else 0.0

    def note(self, freq, dur, glide_from=None):
        n = int((dur + self.r * 3 + 0.01) * SR)
        f = np.full(n, freq)
        if glide_from:
            g = min(n, int(0.06 * SR)); f[:g] = glide_from * (freq / glide_from) ** (np.arange(g) / g)
        if self.vib: f = f * 2 ** (self.vib / 12 * np.sin(2 * np.pi * 5.5 * np.arange(n) / SR) * np.clip(np.arange(n) / SR - 0.15, 0, 1))
        x = osc(self.kind, f, n, self.u)
        if self.sub: x = x + 0.7 * np.sin(np.pi * np.cumsum(f) / SR)
        if self.cut_env:
            hi = lowpass(x, self.cut * 2 ** self.cut_env); lo = lowpass(x, self.cut); w = np.exp(-np.arange(n) / SR / self.cut_dec)
            x = w * hi + (1 - w) * lo
        else: x = lowpass(x, self.cut)
        if self.drive: x = np.tanh(x * (1 + self.drive)) / np.tanh(1 + self.drive)
        return x * adsr(n, self.a, self.d, self.s, self.r, dur)

def add(buf, x, at, gain=1.0):
    a = int(at * SR)
    if a >= len(buf) or a + len(x) <= 0: return
    if a < 0: x = x[-a:]; a = 0
    m = min(len(x), len(buf) - a); buf[a:a + m] += gain * x[:m]

def hz(midi, cents): return 440.0 * 2 ** ((midi - 69 + cents / 100) / 12)

# ------------------------------------------------------------------------------------------ drums (all synthesised)
def kick(rng, f_end):
    n = int(0.45 * SR); t = np.arange(n) / SR; f0 = f_end * rng.uniform(2.5, 5); tau = rng.uniform(0.015, 0.05)
    f = f_end + (f0 - f_end) * np.exp(-t / tau); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / rng.uniform(0.08, 0.35))
    click = highpass(rng.standard_normal(n), 2000) * np.exp(-t / 0.004) * rng.uniform(0, 0.5)
    return np.tanh((x + click) * rng.uniform(1, 2.5))

def snare(rng):
    n = int(0.3 * SR); t = np.arange(n) / SR; f = rng.uniform(160, 260)
    tone = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.04); nz = bandpass(rng.standard_normal(n), 800, 9000) * np.exp(-t / rng.uniform(0.04, 0.15))
    return 0.6 * tone + nz

def clap(rng):
    n = int(0.35 * SR); t = np.arange(n) / SR; env = np.zeros(n)
    for k, d in enumerate((0, 0.011, 0.022)): env += (t >= d) * np.exp(-np.maximum(t - d, 0) / (0.007 if k < 2 else rng.uniform(0.05, 0.15)))
    return bandpass(rng.standard_normal(n), 900, 4000) * env

def hat(rng, open_):
    n = int((0.35 if open_ else 0.06) * SR); t = np.arange(n) / SR
    metal = sum(square(f, n, 0.0) for f in (205.3, 304.4, 369.6, 522.7, 540.0, 800.0)) if rng.random() < 0.5 else 0
    x = highpass(rng.standard_normal(n) + 0.5 * metal, 6500) * np.exp(-t / (0.12 if open_ else 0.015)); return x

def tom(rng, f):
    n = int(0.3 * SR); t = np.arange(n) / SR; ff = f * (1 + 0.5 * np.exp(-t / 0.02))
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / rng.uniform(0.05, 0.2))

# ------------------------------------------------------------------------------------------ a pair
def draw(seed):
    """Everything about a pair, from its seed; nothing here depends on the mode."""
    rng = np.random.default_rng(seed); P = {"seed": int(seed)}
    P["style"] = str(rng.choice(list(STYLE_P), p=list(STYLE_P.values())))
    lo, hi = STYLES[P["style"]]; P["bpm"] = float(rng.uniform(lo, hi))
    P["home"] = int(rng.integers(12)); P["cents"] = float(rng.uniform(-40, 40))
    i = rng.choice(len(MAJOR_SIDE), p=[x[2] for x in MAJOR_SIDE]); P["major_scale"] = MAJOR_SIDE[i][0]
    i = rng.choice(len(MINOR_SIDE), p=[x[2] for x in MINOR_SIDE]); P["minor_scale"] = MINOR_SIDE[i][0]
    k = rng.choice(len(PROGS), p=[x[1] for x in PROGS]); fam = PROGS[k]; P["prog_kind"] = fam[0]
    P["prog"] = [list(c) for c in fam[2][int(rng.integers(len(fam[2])))]]
    P["bars_per_chord"] = int(rng.choice([1, 2], p=[0.55, 0.45])) if len(P["prog"]) > 1 else 1
    P["voicing"] = str(rng.choice(["triad", "spread", "power", "shell", "seventh"], p=[0.38, 0.17, 0.17, 0.1, 0.18]))
    P["chord_rhythm"] = str(rng.choice(["pad", "stab_off", "stab_16", "stab_one", "piano_comp"]))
    P["has_chords"] = bool(rng.random() < 0.85)
    P["bass_kind"] = str(rng.choice(BASS_KINDS[P["style"]]))
    P["has_lead"] = bool(rng.random() < 0.55); P["lead_kind"] = str(rng.choice(["motif", "arp", "hook"]))
    P["motif"] = [(int(rng.integers(0, 16)), int(rng.choice([0, 1, 2, 4, 5, 6, 7, 2, 4])), int(rng.choice([1, 2, 3, 4]))) for _ in range(int(rng.integers(3, 8)))]
    P["regs"] = {"bass": int(rng.choice([28, 31, 33, 36, 38, 40])), "chord": int(rng.choice([48, 52, 55, 57, 60, 62])), "lead": int(rng.choice([60, 64, 67, 69, 72, 76]))}
    P["seconds"] = float(rng.uniform(34, 46))
    P["arrangement"] = str(rng.choice(["full", "intro", "breakdown", "intro_breakdown", "build"], p=[0.3, 0.2, 0.2, 0.15, 0.15]))
    P["levels_db"] = {"drums": float(rng.uniform(-8, 0)), "bass": float(rng.uniform(-10, 0)), "chord": float(rng.uniform(-16, -2)), "lead": float(rng.uniform(-18, -3))}
    P["reverb"] = {"rt": float(rng.uniform(0.3, 3.0)), "send_chord": float(rng.uniform(0, 0.6)), "send_lead": float(rng.uniform(0, 0.6)), "send_drums": float(rng.uniform(0, 0.15))}
    P["echo"] = {"on": bool(rng.random() < 0.4), "beats": float(rng.choice([0.5, 0.75, 1.0])), "fb": float(rng.uniform(0.15, 0.5))}
    P["pump"] = float(rng.uniform(0.2, 0.8)) if P["style"] in ("house", "techno", "disco") and rng.random() < 0.6 else 0.0
    P["swing"] = float(rng.uniform(0, 0.12)) if P["style"] in ("house", "hiphop", "disco") and rng.random() < 0.5 else 0.0
    P["kick_tuned"] = bool(rng.random() < 0.4); P["kick_hz"] = float(rng.uniform(42, 66))
    P["toms"] = bool(rng.random() < 0.3); P["tom_hz"] = [float(rng.uniform(80, 400)) for _ in range(3)]
    P["tilt"] = float(rng.uniform(-6, 6)); P["noise_floor"] = str(rng.choice(["none", "hiss", "crackle"], p=[0.7, 0.15, 0.15]))
    P["master_drive"] = float(rng.uniform(0, 2.5))
    # the label's honesty: somewhere a part plays the home chord's third (step 2)
    thirds = []
    if P["has_chords"] and P["voicing"] != "power": thirds.append("chords")
    if P["bass_kind"] in ("walk", "acid"): thirds.append("bass")
    if P["has_lead"] and (P["lead_kind"] == "arp" or any(s % 7 == 2 for _, s, _ in P["motif"])): thirds.append("lead")
    if not thirds:
        P["has_lead"] = True; P["motif"][0] = (0, 2, 2); thirds.append("lead (switched on by the rule)")
    if P["has_lead"] and P["lead_kind"] != "arp" and not any(s % 7 == 2 for _, s, _ in P["motif"]) and "chords" not in thirds and "bass" not in thirds:
        P["motif"][0] = (0, 2, 2)
    P["third_in"] = thirds
    P["rng_state"] = int(rng.integers(2 ** 31))                          # for the sounds and the drums, drawn last
    return P

def chord_notes(P, chord, scale):
    """Semitones above the home note for one chord, by the voicing, before register."""
    if chord[0] == "d":
        s = chord[1]; st = lambda k: scale[(s + k) % 7] + 12 * ((s + k) // 7)
        root, third, fifth, sev = st(0), st(2), st(0) + 7, st(6)          # the fifth is always perfect (no diminished chords)
    else:
        root = chord[1]; third, fifth, sev = root + 4, root + 7, root + 10
    v = P["voicing"]
    if v == "triad": return [root, third, fifth]
    if v == "seventh": return [root, third, fifth, sev]
    if v == "spread": return [root, fifth, third + 12]
    if v == "power": return [root, fifth, root + 12]
    if v == "shell": return [third, sev]
    raise ValueError(v)

def render(P, mode):
    scale = dict((n, s) for n, s, _ in (MAJOR_SIDE + MINOR_SIDE))[P["major_scale" if mode == "maj" else "minor_scale"]]
    rng = np.random.default_rng(P["rng_state"])                       # the same draws for both twins, in the same order
    beat = 60 / P["bpm"]; bar = 4 * beat; n = int(P["seconds"] * SR); nbars = int(np.ceil(P["seconds"] / bar)) + 1
    home = P["home"]; c = P["cents"]; step = lambda s: scale[s % 7] + 12 * (s // 7)
    sw = lambda pos16: pos16 * beat / 4 + (P["swing"] * beat if pos16 % 4 == 2 else 0)   # swing on the off-sixteenth
    # arrangement: which bars have drums, bass, chords, lead
    on = {k: np.ones(nbars, bool) for k in ("drums", "bass", "chord", "lead")}; a = P["arrangement"]
    if a in ("intro", "intro_breakdown"): on["chord"][:4] = False; on["lead"][:6] = False
    if a in ("breakdown", "intro_breakdown"): b0 = nbars // 2; on["drums"][b0:b0 + 3] = False; on["bass"][b0:b0 + 2] = False
    if a == "build": on["drums"][:2] = False; on["lead"][: nbars // 2] = False
    voices = {r: Voice(rng, r) for r in ("bass", "chord", "lead")}
    parts = {k: np.zeros(n) for k in ("drums", "bass", "chord", "lead")}
    prog = P["prog"]; bpc = P["bars_per_chord"]
    chord_at = lambda b: prog[(b // bpc) % len(prog)]
    root_of = lambda ch: step(ch[1]) if ch[0] == "d" else ch[1]
    # ---- bass
    V = voices["bass"]; reg = P["regs"]["bass"] + ((home - P["regs"]["bass"]) % 12); kind = P["bass_kind"]; prev = None
    for b in range(nbars):
        if not on["bass"][b]: continue
        t0 = b * bar; ch = chord_at(b); r = root_of(ch) % 12
        r_ref = (MAJOR_SIDE[0][1][ch[1] % 7] if ch[0] == "d" else ch[1]) % 12        # the octave is decided the same way for both twins
        base = reg + r - (12 if reg + r_ref > P["regs"]["bass"] + 14 else 0)
        ev = []
        if kind == "pedal": ev = [(0, 16, reg)] if rng.random() < 0.5 else [(k * 4 + 2, 2, reg) for k in range(4)]
        elif kind == "root8": ev = [(k * 2, 1.6, base) for k in range(8)]
        elif kind == "offbeat": ev = [(k * 4 + 2, 1.8, base) for k in range(4)]
        elif kind == "fifth": ev = [(k * 2, 1.6, base + (7 if k % 4 == 3 else 0)) for k in range(8)]
        elif kind == "octave": ev = [(k * 2, 1.4, base + (12 if k % 2 else 0)) for k in range(8)]
        elif kind == "root_long": ev = [(0, 14, base)] + ([(14, 2, base + 12)] if rng.random() < 0.3 else [])
        elif kind == "808": ev = [(0, 6, base), (6, 4, base), (10, 6, base + (12 if rng.random() < 0.3 else 0))]
        elif kind == "reese": ev = [(0, 16, base)]
        elif kind == "walk":
            seq = [0, 0, 2, 4, 4, 5, 4, 2] if rng.random() < 0.5 else [0, 4, 7, 4, 0, 2, 4, 6]
            if ch[0] == "d": xs = [step(ch[1] + q) - step(ch[1]) for q in seq]
            else: xs = [(0, 0, 4, 7, 7, 9, 7, 4)[k] for k in range(8)]
            ev = [(k * 2, 1.6, base + x) for k, x in enumerate(xs)]
        elif kind == "acid":
            pool = [0, 0, 0, 2, 4, 6, 7, 0]
            ev = [(k, 0.9, reg + step(pool[int(rng.integers(len(pool)))]) + (12 if rng.random() < 0.2 else 0)) for k in range(16) if rng.random() < 0.75]
        for pos, length, m in ev:
            gl = hz(prev, c) if (kind in ("808", "acid") and prev is not None and rng.random() < 0.3) else None
            add(parts["bass"], V.note(hz(m, c), length * beat / 4, gl), t0 + sw(pos), float(rng.uniform(0.75, 1.0))); prev = m
    # ---- chords
    V = voices["chord"]; creg = P["regs"]["chord"]; rh = P["chord_rhythm"]
    if P["has_chords"]:
        for b in range(nbars):
            if not on["chord"][b]: continue
            t0 = b * bar; cn = chord_notes(P, chord_at(b), scale); cr = chord_notes(P, chord_at(b), MAJOR_SIDE[0][1])   # cr: the same chord in the major scale
            # registers are decided on the major-scale chord, so that a twin's mode note sits a semitone or two from its counterpart
            if P["voicing"] in ("spread", "power"): r0 = creg + ((home + cr[0] - creg) % 12) - cr[0]; notes = [r0 + x for x in cn]
            else: notes = [creg + ((home + xr - creg) % 12) + (x - xr) for x, xr in zip(cn, cr)]   # a close voicing in about [creg, creg + 12)
            if rh == "pad": hits = [(0, 16 * bpc)] if b % bpc == 0 else []
            elif rh == "stab_off": hits = [(k * 4 + 2, 1) for k in range(4)]
            elif rh == "stab_16": hits = [(k, 1) for k in range(16) if (k * 7 + b) % 5 in (0, 3)]
            elif rh == "stab_one": hits = [(0, 2)] + ([(10, 1)] if rng.random() < 0.5 else [])
            else: hits = [(0, 3), (6, 2), (10, 3)]
            for pos, length in hits:
                g = float(rng.uniform(0.7, 1.0)) / np.sqrt(len(notes))
                for m in notes: add(parts["chord"], V.note(hz(m, c), length * beat / 4), t0 + sw(pos), g)
    # ---- lead
    V = voices["lead"]; lreg = P["regs"]["lead"] + ((home - P["regs"]["lead"]) % 12)
    if P["has_lead"]:
        for b in range(nbars):
            if not on["lead"][b]: continue
            t0 = b * bar; ch = chord_at(b)
            if P["lead_kind"] == "arp":
                cn = chord_notes(P, ch, scale) if P["voicing"] not in ("power",) else chord_notes(dict(P, voicing="triad"), ch, scale)
                for k in range(16):
                    if (k + b) % 3 != 2 or rng.random() < 0.5: add(parts["lead"], V.note(hz(lreg + cn[k % len(cn)] % 12 + 12 * ((k // len(cn)) % 2), c), beat / 4 * 0.9), t0 + sw(k), 0.8)
            else:
                rep = 1 if P["lead_kind"] == "hook" else (b % 2)
                for pos, s, length in P["motif"]:
                    if P["lead_kind"] == "motif" and rep and rng.random() < 0.25: continue
                    m = lreg + (step(s) if ch[0] == "d" or s in (0, 4) else ch[1] + (0, 0, 4, 4, 7, 7, 10)[s % 7])
                    add(parts["lead"], V.note(hz(m, c), length * beat / 4 * 0.95), t0 + sw(pos), 0.8)
    # ---- drums
    st = P["style"]; kf = hz(24 + home, c) * (2 if hz(24 + home, c) < 40 else 1) if P["kick_tuned"] else P["kick_hz"]
    K, S, CL, HC, HO = kick(rng, kf), snare(rng), clap(rng), hat(rng, False), hat(rng, True); TM = [tom(rng, f) for f in P["tom_hz"]]
    for b in range(nbars):
        if not on["drums"][b]: continue
        t0 = b * bar
        if st in ("house", "techno", "disco"):
            for k in range(4): add(parts["drums"], K, t0 + k * beat, 1.0)
            for k in (1, 3): add(parts["drums"], CL if st != "disco" else S, t0 + k * beat, 0.6 if st != "techno" or rng.random() < 0.7 else 0)
            for k in range(4): add(parts["drums"], HO, t0 + (k + 0.5) * beat, 0.35)
            for k in range(16):
                if rng.random() < (0.6 if st == "techno" else 0.4): add(parts["drums"], HC, t0 + sw(k), 0.25)
        elif st == "hiphop":
            for pos in (0, 7, 10) if b % 2 == 0 else (0, 3, 10): add(parts["drums"], K, t0 + sw(pos), 1.0)
            for k in (1, 3): add(parts["drums"], S, t0 + k * beat, 0.8)
            for k in range(8): add(parts["drums"], HC, t0 + sw(2 * k), 0.3)
        else:   # drum and bass: two-step
            for pos in (0, 10) if b % 2 == 0 else (0, 6, 10): add(parts["drums"], K, t0 + pos * beat / 4, 1.0)
            for k in (1, 3): add(parts["drums"], S, t0 + k * beat, 0.9)
            for k in range(8): add(parts["drums"], HC, t0 + sw(2 * k), 0.3)
            if rng.random() < 0.5: add(parts["drums"], S, t0 + sw(7) , 0.25)
        if P["toms"] and b % 4 == 3:
            for j, k in enumerate((12, 13, 14)): add(parts["drums"], TM[j], t0 + k * beat / 4, 0.5)
    # ---- mix: levels, side-chain pump, echo, reverb, tilt, drive, noise floor
    g = {k: 10 ** (P["levels_db"][k] / 20) for k in parts}
    for k in parts: parts[k] = parts[k] / (np.sqrt(np.mean(parts[k] ** 2)) + 1e-9) * 0.1 * g[k] if parts[k].any() else parts[k]
    if P["pump"]:
        t = np.arange(n) / SR; since = (t % beat); duck = 1 - P["pump"] * np.exp(-since / (beat * 0.3))
        for k in ("bass", "chord", "lead"): parts[k] = parts[k] * duck
    if P["echo"]["on"]:
        d = int(P["echo"]["beats"] * beat * SR); x = parts["lead"] + 0.5 * parts["chord"]; e = np.zeros(n)
        for j in range(1, 7): e[j * d:] += P["echo"]["fb"] ** j * x[:n - j * d] if j * d < n else 0
        parts["lead"] = parts["lead"] + lowpass(e, 4000)
    rt = P["reverb"]["rt"]; ir_n = int(rt * SR); ir = rng.standard_normal(ir_n) * np.exp(-6.9 * np.arange(ir_n) / ir_n); ir = lowpass(ir, 5000); ir /= np.sqrt((ir ** 2).sum())
    send = P["reverb"]["send_chord"] * parts["chord"] + P["reverb"]["send_lead"] * parts["lead"] + P["reverb"]["send_drums"] * parts["drums"]
    y = sum(parts.values()) + signal.fftconvolve(send, ir)[:n] * 0.7
    if P["tilt"]:
        lo = lowpass(y, 800); y = y + (10 ** (P["tilt"] / 20) - 1) * lo
    if P["master_drive"]: y = np.tanh(y / (np.abs(y).max() + 1e-9) * (1 + P["master_drive"]))
    if P["noise_floor"] == "hiss": y = y + highpass(rng.standard_normal(n), 2000) * 0.003 * np.abs(y).max()
    elif P["noise_floor"] == "crackle":
        cr = np.zeros(n); idx = rng.integers(0, n, int(P["seconds"] * 40)); cr[idx] = rng.standard_normal(len(idx)); y = y + highpass(cr, 1000) * 0.2 * np.abs(y).max()
    return (0.9 * y / (np.abs(y).max() + 1e-9)).astype(np.float32)

def label(P, mode): return P["home"] + (12 if mode == "min" else 0)

# ------------------------------------------------------------------------------------------ the pool
HELD_BASE = 100000            # pair seeds of the held-out pieces (never trained on): HELD_BASE + i
TRAIN_BASE = 1000             # pair seeds of the training pool: TRAIN_BASE + i

def out_path(pair, mode):
    import kt
    return os.path.join(kt.CACHE, "x8made", f"{pair}_{mode}.npz")

def one(pair):
    import kt_extract as KE
    P = draw(pair); done = 0
    for mode in ("maj", "min"):
        p = out_path(pair, mode)
        if os.path.exists(p): continue
        y = render(P, mode); t = np.zeros(24, np.float32); t[label(P, mode)] = 1
        np.savez_compressed(p + ".tmp.npz", L=KE.logspec(y).astype(np.float16), target=t, meta=json.dumps(P)); os.replace(p + ".tmp.npz", p); done += 1
    return pair, done

def main_make(pairs, held, jobs):
    import kt
    os.makedirs(os.path.join(kt.CACHE, "x8made"), exist_ok=True)
    todo = [TRAIN_BASE + i for i in range(pairs)] + [HELD_BASE + i for i in range(held)]
    from multiprocessing import Pool
    with Pool(jobs) as pool:
        for k, _ in enumerate(pool.imap_unordered(one, todo, chunksize=2), 1):
            if k % 100 == 0: print(k, flush=True)

def load(held=False, n_pairs=None):
    """rows of made pieces with their spectrograms, two per pair (major twin first)."""
    import kt
    rows = []; base = HELD_BASE if held else TRAIN_BASE; i = 0
    while n_pairs is None or i < n_pairs:
        ps = [out_path(base + i, m) for m in ("maj", "min")]
        if not all(os.path.exists(p) for p in ps): break
        for m, p in zip(("maj", "min"), ps):
            z = np.load(p); rows.append({"id": f"x8m{base + i}{m}", "pair": base + i, "L": z["L"], "target": z["target"], "kind": "made", "meta": json.loads(str(z["meta"]))})
        i += 1
    return rows

def main_census():
    rows = load(); held = load(held=True); import collections
    print(f"pairs in the training pool {len(rows) // 2}, held out {len(held) // 2}")
    for k in ("style", "major_scale", "minor_scale", "prog_kind", "voicing", "chord_rhythm", "bass_kind", "lead_kind", "arrangement", "noise_floor"):
        c = collections.Counter(r["meta"][k] for r in rows[::2]); print(k, dict(c.most_common()))
    print("has_chords", collections.Counter(r["meta"]["has_chords"] for r in rows[::2]), "has_lead", collections.Counter(r["meta"]["has_lead"] for r in rows[::2]))
    print("third carried by", collections.Counter(" + ".join(r["meta"]["third_in"]) for r in rows[::2]).most_common(8))
    print("home notes", collections.Counter(r["meta"]["home"] for r in rows[::2]))

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "make":
        main_make(int(a[a.index("--pairs") + 1]) if "--pairs" in a else 1200, int(a[a.index("--held") + 1]) if "--held" in a else 200, int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif a[1] == "wav":
        import soundfile as sf
        P = draw(int(a[2])); sf.write(a[4], render(P, a[3]), SR); print(json.dumps(P, indent=0)[:1500])
    elif a[1] == "census": main_census()
