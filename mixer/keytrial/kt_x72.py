#!/usr/bin/env python3
"""Key trial X72: made songs that follow pop's rules, with every part played by a sampled instrument, in every
training batch. Evaluation only; nothing that ships changes here. Plan written before any of it is heard.

WHY. Deckie's worst gap to Apple is on chart pop, where it names a key a fifth from the right one, and no openly
licensed pop recordings with keys exist for it to learn from. A web search (Dec 16) found AAM, the Artificial
Audio Multitracks set (Ostermann and others; Zenodo record 5794629; CC BY 4.0): 3,000 made songs of two to
three minutes, written by a program from the rules of Western popular music (sections, chord loops, melody,
bass, drums), played by sampled instruments, with the key of every section written down by the program. Made
songs were tried before (X37, X39, X40: dance pairs built to differ only in home; the model learned them and
read real music no better). These differ in kind: whole arrangements in pop's harmony, 24 keys equally often.

THE CANDIDATE, fixed here. Arm P of kt_x69.py's trainer: the control's recipe with 6 of a batch's 22
teacher-labelled clips replaced by 6 spans of the first 1,000 AAM mixes (10 human-labelled, 16 teacher-labelled,
6 made). A span is a run of sections in one key, at least 20 seconds long; its label is that key. Everything
else is the control's: model, passes, shifts, the reader. Four seeds.

THE MEASURE, fixed here. Exact key on the 7,370 clips (X60's measure), the four models against the control's
four, 95 percent interval by X34's paired bootstrap: HELPS, HARMS or NOT SHOWN. Beside it: each set, the keys
a fifth away, the keys shown, and the two-seed row. The owner's library cannot be read here; if P HELPS, that
needs a training on the owner's Mac and is the owner's decision.

  python kt_x72.py feats --jobs 1     the 1,000 mixes fetched one by one and turned into spectrograms (no audio kept)
  python kt_x72.py look               spans, seconds and keys
  python kt_x69.py train P <400|1|2|3> --threads 1 ; python kt_x69.py read P ; python kt_x69.py tables
  python kt_x72.py selftest
"""
import os, sys, re, time, zlib, zipfile
import numpy as np
import kt
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get("DECKIE_KT_DATA", ""); CACHE = os.environ.get("DECKIE_KT_CACHE", "")
REC, PART, ANN = 5794629, "0001-1000-audio-mixes.zip", "0001-1000-annotations-v1.1.0.zip"; FEAT = os.path.join(CACHE, "feat_aam"); MADE = 6; SHORTEST = 20.0; FPS = 5.0
PCS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}
def key_of(name):
    m = re.fullmatch(r"([A-G][#b]?)(maj|min)", name.strip())
    return None if not m else PCS[m.group(1)] + (12 if m.group(2) == "min" else 0)
def segments(text):
    """One song's segments file -> [(start seconds, key 0..23 or None)], in order."""
    out = []; data = False
    for line in text.splitlines():
        if line.strip().upper() == "@DATA": data = True; continue
        if not data or not line.strip(): continue
        p = [x.strip().strip("'") for x in line.split(",")]; out.append((float(p[0]), key_of(p[3])))
    return out
def spans(segs, dur):
    """Runs of segments in one key -> [(start, end, key)], those at least SHORTEST seconds long."""
    out = []; ends = [s for s, _ in segs[1:]] + [dur]
    for (a, k), b in zip(segs, ends):
        if out and out[-1][2] == k and abs(out[-1][1] - a) < 1e-6: out[-1] = (out[-1][0], b, k)
        else: out.append((a, b, k))
    return [(a, b, k) for a, b, k in out if k is not None and b - a >= SHORTEST]
def feat(i): return os.path.join(FEAT, i + ".npz")
def annotations():
    z = zipfile.ZipFile(os.path.join(DATA, "aam", ANN)); return {m[:4]: segments(z.read(m).decode("utf8", "replace")) for m in z.namelist() if m.endswith("_segments.arff")}
_Z = {}
def _one(i):
    if os.path.exists(feat(i)): return i, None
    sys.path.insert(0, os.path.dirname(HERE)); import kt_fetch as KF, key_parity as KP, kt_extract as KE
    tmp = os.path.join(FEAT, f"{i}.{os.getpid()}.flac"); member = f"{i}_mix.flac"
    try:
        if "z" not in _Z: _Z["z"] = KF.Z(KF.ZEN.format(REC, PART))
        z = _Z["z"]; b = None
        for k in range(4):
            try:
                b = z.read(member)
                if zlib.crc32(b) == z.crc[member]: break
                b = None
            except Exception: time.sleep(3 * (k + 1))
        if b is None: return i, "not fetched"
        open(tmp, "wb").write(b); y, _ = KP.load44(tmp)
        np.savez_compressed(feat(i) + ".tmp.npz", L=KE.logspec(y).astype(np.float16), dur=np.float32(len(y) / 44100)); os.replace(feat(i) + ".tmp.npz", feat(i)); return i, None
    except Exception as e: return i, f"{type(e).__name__}: {e}"[:120]
    finally:
        if os.path.exists(tmp): os.remove(tmp)
def main_feats(jobs):
    from multiprocessing import Pool
    os.makedirs(FEAT, exist_ok=True); ids = sorted(annotations()); todo = [i for i in ids if not os.path.exists(feat(i))]; print(f"{len(ids)} songs, {len(todo)} to fetch", flush=True); bad = 0
    with Pool(jobs) as p:
        for n, (i, err) in enumerate(p.imap_unordered(_one, todo), 1):
            if err: bad += 1; print(i, err, flush=True)
            if n % 50 == 0: print(f"{n} of {len(todo)} ({bad} failed)", flush=True)
    print(f"done; {sum(os.path.exists(feat(i)) for i in ids)} of {len(ids)} have spectrograms", flush=True)
def rows():
    """The made pool: one row per single-key span, {"L": that span's spectrogram, "target": one-hot key, "id"}."""
    out = []
    for i, segs in sorted(annotations().items()):
        if not os.path.exists(feat(i)): continue
        z = np.load(feat(i)); L = z["L"]; dur = float(z["dur"])
        for a, b, k in spans(segs, dur):
            t = np.zeros(24, np.float32); t[k] = 1; out.append({"L": L[int(round(a * FPS)):int(round(b * FPS))], "target": t, "id": i})
    return out
def main_look():
    r = rows(); k = np.array([int(x["target"].argmax()) for x in r]); sec = np.array([x["L"].shape[0] / FPS for x in r])
    print(f"{len(set(x['id'] for x in r))} songs, {len(r)} spans, {sec.sum() / 3600:.1f} hours; span seconds: median {np.median(sec):.0f}, shortest {sec.min():.0f}, longest {sec.max():.0f}; minor {100 * np.mean(k >= 12):.1f} percent; spans per key: least {np.bincount(k, minlength=24).min()}, most {np.bincount(k, minlength=24).max()}")
def selftest():
    assert key_of("Fmaj") == 5 and key_of("A#min") == 22 and key_of("Bbmaj") == 10 and key_of("N") is None and kt.key_name(key_of("Amin")) == "A minor"
    s = segments("@RELATION x\n@DATA\n0.0,'A',92,'Fmaj','[a,b]','[c]'\n15.0,'A',92,'Fmaj','[a]','[c]'\n30.0,'B',92,'Cmaj','[a]','[c]'\n40.0,'A',92,'Fmaj','[a]','[c]'\n")
    assert s == [(0.0, 5), (15.0, 5), (30.0, 0), (40.0, 5)] and spans(s, 70.0) == [(0.0, 30.0, 5), (40.0, 70.0, 5)], spans(s, 70.0)
    print("selftest passed")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["feats"]: main_feats(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 1)
    elif a[:1] == ["look"]: main_look()
    elif a[:1] == ["selftest"]: selftest()
    else: print(__doc__)
