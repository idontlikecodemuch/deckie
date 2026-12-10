#!/usr/bin/env python3
"""Key trial X40's training pool: songs put together from recorded parts whose pitch or key is known. No audio or
spectrogram is committed; everything is made again from the two open collections below and a seed.

Two kinds, the same number of each:

NOTE SONGS. X37's made songs, family for family (kt_x37_made: the same notes, chords, sections, tempo, mix and
home), with every synthesised player replaced by a recorded instrument and the synthesised drums by a recorded
drum loop. The instruments are NSynth's (Google, CC BY 4.0; its validation and test parts, 53 instruments, each
note recorded on its own with its pitch named): a bass for the bass, keyboards, organs, guitars, strings or
mallets for the chords, any melodic instrument for the tune. The drums are a drums-only loop of the Freesound Loop
Dataset (CC0 or CC BY, no key, its tempo stated), sped up or slowed to the song's tempo, in the sections where
the made song has drums. The key is the made song's.

LOOP MIXES. A Freesound loop whose annotators agree on a key (the 545 that are among the human-labelled training
recordings; none of the validation loops), moved up or down by up to three semitones by playing it faster or
slower, repeated for 30 to 75 seconds; under four in five a drum loop brought to its tempo, dropping out for a
stretch in half of those; over half, where one fits, a second keyed loop of the same major or minor moved to the
same home, its tempo within 4 percent and stretched the rest of the way. The key is the first loop's, moved.

  python kt_x40_parts.py make [--n 1400] [--jobs 2]   -> $DECKIE_KT_CACHE/x40parts/{note_<family>_<a|b>,loop_<i>}.npz
  python kt_x40_parts.py census
  python kt_x40_parts.py wav note <family> <a|b> <out.wav> | wav loop <i> <out.wav>     (to listen)
"""
import os, sys, json, zipfile, collections
import numpy as np
import kt, kt_x8_made as S, kt_x37_made as G

SR = S.SR; NS = os.path.join(kt.DATA, "nsynth")
ROLES = {"bass": ("bass",), "chord": ("keyboard", "organ", "guitar", "string", "mallet"), "lead": ("keyboard", "guitar", "brass", "reed", "flute", "mallet", "string", "organ", "vocal")}
def out_dir(): return os.path.join(os.environ.get("DECKIE_KT_CACHE", ""), "x40parts")

# ------------------------------------------------------------------------------------------------ the parts
_B = {}
def bank():
    """instrument -> {"family": .., "notes": {pitch: path}} at the loudest velocity recorded for each pitch."""
    if "bank" not in _B:
        out = {}
        for part in ("nsynth-valid", "nsynth-test"):
            for name, v in json.load(open(os.path.join(NS, part, "examples.json"))).items():
                d = out.setdefault(v["instrument_str"], {"family": v["instrument_family_str"], "notes": {}}); old = d["notes"].get(v["pitch"])
                if old is None or v["velocity"] > old[0]: d["notes"][v["pitch"]] = (v["velocity"], os.path.join(NS, part, "audio", name + ".wav"))
        _B["bank"] = {k: out[k] for k in sorted(out)}
    return _B["bank"]

def loops():
    """the Freesound loops: drums (path, bpm) and keyed (id, path, key, bpm or None, what plays), training groups only."""
    if "loops" not in _B:
        import kt_ship as KS
        z = zipfile.ZipFile(os.path.join(KS.FSL, "annotations.zip")); meta = json.load(open(os.path.join(KS.FSL, "metadata.json"))); ann = collections.defaultdict(list)
        for n in z.namelist():
            if n.endswith(".json"): ann[n.split("sound-")[1][:-5]].append(json.loads(z.read(n)))
        def bpm(L):
            try: b = {float(a["bpm"]) for a in L if a.get("defined_tempo")}
            except (ValueError, TypeError): return None
            return b.pop() if len(b) == 1 and 50 <= next(iter(b)) <= 220 else None
        drums = []
        for sid, L in sorted(ann.items(), key=lambda x: int(x[0])):
            L = [a for a in L if not a.get("discard")]; lic = meta.get(sid, {}).get("license", ""); p = os.path.join(KS.FSL, "audio", sid + ".wav")
            if L and ("/licenses/by/" in lic or "publicdomain/zero" in lic) and os.path.exists(p) and bpm(L) and all(
                    a["instrumentation"]["percussion"] and not any(a["instrumentation"][k] for k in ("bass", "chords", "melody", "vocal")) and a["key"] == "none" for a in L): drums.append((p, bpm(L)))
        keyed = []
        for r in KS.load_real():
            p = os.path.join(KS.FSL, "audio", r["id"] + ".wav")
            if r["source"] == "fsl" and r["group"] % 5 != 0 and os.path.exists(p):
                L = [a for a in ann[r["id"]] if not a.get("discard")]
                keyed.append({"id": r["id"], "path": p, "key": int(r["target"].argmax()), "bpm": bpm(L), "plays": tuple(sorted(k for k in ("bass", "chords", "melody", "vocal") if any(a["instrumentation"][k] for a in L)))})
        _B["loops"] = (drums, keyed)
    return _B["loops"]

def read(path):
    import soundfile as sf
    y, sr = sf.read(path, dtype="float32", always_2d=True); return y.mean(axis=1), sr

def fit_tempo(have, want):
    """how much faster to play a loop of tempo `have` so that it sits on `want`, counting half and double time."""
    r = want / have
    while r > 1.42: r /= 2
    while r < 0.705: r *= 2
    return r

# ------------------------------------------------------------------------------------------------ note songs
class Sampler:
    """one recorded instrument standing in for kt_x8_made.Voice: note(freq, dur) -> samples."""
    def __init__(self, rng, role):
        B = bank(); names = [k for k, v in B.items() if v["family"] in ROLES[role]]; self.notes = B[names[int(rng.integers(len(names)))]]["notes"]
        self.a, self.s, self.r = 0.004, 1.0, float(rng.uniform(0.04, 0.25)); self.cache = {}
    def note(self, freq, dur, glide_from=None):
        import soxr
        midi = 69 + 12 * np.log2(freq / 440.0); p = min(self.notes, key=lambda q: abs(q - midi))
        if p not in self.cache: self.cache[p] = read(self.notes[p][1])
        x, sr = self.cache[p]; x = soxr.resample(x, sr * freq / S.hz(p, 0), SR); n = int((dur + self.r) * SR); x = np.pad(x[:n], (0, max(0, n - len(x))))
        a = max(1, int(self.a * SR)); x[:a] *= np.linspace(0, 1, a); r = n - int(dur * SR); x[n - r:] *= np.linspace(1, 0, r)
        return x / (np.abs(x).max() + 1e-9)

def note_song(family, which):
    P = G.draw(family); rs = np.random.default_rng(P["sound_seed"] + 40); drums_l, _ = loops(); dp, dbpm = drums_l[int(rs.integers(len(drums_l)))]
    def voices(P): return [Sampler(rs, r) for r in ("bass", "chord", "lead", "lead", "lead")]
    def drums_from(drums, P, n_sec, bar):
        import soxr
        d, sr = read(dp); d = soxr.resample(d, sr * fit_tempo(dbpm, P["bpm"]), SR); out = np.zeros_like(drums)
        if len(d) < SR // 4 or not np.abs(d).max(): return drums
        for si in range(n_sec):
            a, z = int(si * 8 * bar * SR), min(len(drums), int((si + 1) * 8 * bar * SR)); lvl = np.sqrt((drums[a:z] ** 2).mean())
            if lvl > 1e-6: seg = np.resize(d, z - a); out[a:z] = seg * lvl / (np.sqrt((seg ** 2).mean()) + 1e-9)
        return out
    return G.render(P, which, voices=voices, drums_from=drums_from), G.label(P, which), {"kind": "note", "family": family, "drums": os.path.basename(dp)}

# ------------------------------------------------------------------------------------------------ loop mixes
def loop_mix(i):
    import soxr, librosa
    rng = np.random.default_rng(4000 + i); drums_l, keyed = loops(); A = keyed[int(rng.integers(len(keyed)))]; s = int(rng.integers(-3, 4)); ratio = 2 ** (s / 12)
    home, minor = (A["key"] + s) % 12, A["key"] // 12; x, sr = read(A["path"]); x = soxr.resample(x, sr * ratio, SR); n = int(rng.uniform(30, 75) * SR)
    def lvl(v): return np.sqrt((v ** 2).mean()) + 1e-9
    y = np.resize(x, n) / lvl(x); meta = {"kind": "loop", "loop": A["id"], "shift": s, "second": None, "drums": None}; bpm = A["bpm"] * ratio if A["bpm"] else None
    if bpm and rng.random() < 0.55:
        fits = []
        for Bk in keyed:
            if Bk["id"] == A["id"] or Bk["key"] // 12 != minor or not Bk["bpm"] or Bk["plays"] == A["plays"]: continue
            sb = (home - Bk["key"] + 6) % 12 - 6; rb = fit_tempo(Bk["bpm"] * 2 ** (sb / 12), bpm)
            if abs(sb) <= 4 and abs(np.log(rb)) < np.log(1.04): fits.append((Bk, sb, rb))
        if fits:
            Bk, sb, rb = fits[int(rng.integers(len(fits)))]; b, sr = read(Bk["path"]); b = soxr.resample(b, sr * 2 ** (sb / 12), SR)
            if abs(rb - 1) > 0.002: b = librosa.effects.time_stretch(b, rate=rb)
            y = y + np.resize(b, n) / lvl(b) * rng.uniform(0.5, 1.2); meta["second"] = Bk["id"]
    if bpm and rng.random() < 0.8:
        dp, dbpm = drums_l[int(rng.integers(len(drums_l)))]; d, sr = read(dp); d = soxr.resample(d, sr * fit_tempo(dbpm, bpm), SR)
        if len(d) > SR // 4 and np.abs(d).max():
            d = np.resize(d, n) / lvl(d) * lvl(y) * rng.uniform(0.5, 1.5)
            if rng.random() < 0.5:
                bar = int(4 * 60 / bpm * SR); a = int(rng.integers(0, max(1, n // bar - 8))) * bar; d[a:a + 8 * bar] = 0
            y = y + d; meta["drums"] = os.path.basename(dp)
    y = y / (np.percentile(np.abs(y), 99.5) + 1e-9); drive = rng.uniform(0.6, 1.5); y = np.tanh(y * drive) / np.tanh(drive)
    return (0.9 * y / np.abs(y).max()).astype(np.float32), home + 12 * minor, meta

# ------------------------------------------------------------------------------------------------ the pool
def jobs_of(n): return [("note", G.TRAIN_BASE + f, ab) for f in range(n // 2) for ab in "ab"] + [("loop", i, "") for i in range(n)]
def path_of(job): return os.path.join(out_dir(), (f"note_{job[1]}_{job[2]}" if job[0] == "note" else f"loop_{job[1]}") + ".npz")

def one(job):
    import kt_extract as KE
    p = path_of(job)
    if not os.path.exists(p):
        y, key, meta = note_song(job[1], "ab".index(job[2])) if job[0] == "note" else loop_mix(job[1])
        np.savez_compressed(p + ".tmp.npz", L=KE.logspec(y).astype(np.float16), key=np.int16(key), meta=json.dumps(meta)); os.replace(p + ".tmp.npz", p)
    return job

def main_make(n, jobs):
    from multiprocessing import Pool
    import time
    os.makedirs(out_dir(), exist_ok=True); todo = jobs_of(n); t0 = time.time()
    with Pool(jobs) as pool:
        for k, _ in enumerate(pool.imap_unordered(one, todo, chunksize=4), 1):
            if k % 200 == 0: print(k, len(todo), f"{time.time() - t0:.0f}s", flush=True)

def load(n=1400):
    """rows as the trainer wants them: id, L, key, target."""
    out = []
    for job in jobs_of(n):
        d = np.load(path_of(job)); k = int(d["key"]); t = np.zeros(24, np.float32); t[k] = 1
        out.append({"id": os.path.basename(path_of(job))[:-4], "L": d["L"], "key": k, "target": t, "meta": json.loads(str(d["meta"]))})
    return out

def main_census():
    rows = load(); c = collections.Counter()
    for r in rows:
        m = r["meta"]; c[m["kind"]] += 1; c[m["kind"] + (" minor" if r["key"] >= 12 else " major")] += 1
        if m["kind"] == "loop": c["loop with a second loop"] += m["second"] is not None; c["loop with drums"] += m["drums"] is not None
    drums_l, keyed = loops(); print(f"{len(rows)} in the pool; mean length {np.mean([r['L'].shape[0] for r in rows]) / 5:.0f} s; drum loops {len(drums_l)}, keyed loops {len(keyed)} ({sum(1 for k in keyed if k['bpm'])} with a tempo), instruments {len(bank())}")
    print(dict(sorted(c.items()))); print("homes", sorted(collections.Counter(r["key"] % 12 for r in rows).items()))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["make"]: main_make(n("--n", 1400), n("--jobs", 2))
    elif a[1:2] == ["census"]: main_census()
    elif a[1:3] == ["wav", "note"]:
        import soundfile as sf
        sf.write(a[5], note_song(int(a[3]), "ab".index(a[4]))[0], SR)
    elif a[1:3] == ["wav", "loop"]:
        import soundfile as sf
        sf.write(a[4], loop_mix(int(a[3]))[0], SR)
    else: sys.exit(__doc__)
