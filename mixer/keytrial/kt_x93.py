#!/usr/bin/env python3
"""Key trial X93: the key in the moment. Evaluation only; nothing that ships changes. Plan written and committed before the
Winterreise recordings were scored and before any library song was read this way.

WHY. The owner (Dec 24): the key "is important in the moment and it isn't the entire song all the time", and wants to know how
Deckie compares with Apple then. A key on every 20 seconds flickers (RUN_LATER.md), so the rule here shows a second key only when a song
clearly and lastingly changes key.

THE RULE, frozen. The key model's scores every 1.6 s and the chord reader's chords every 0.8 s are kept. For every place (29 s or more
from either end) and every step of 1 to 11 half steps, nine clues are weighed: how much better two keys that step apart explain the song
than one; and whether the part after the place repeats something from before it, moved by that step (the lifted last chorus), and
whether the part before it does so within itself. The ten numbers in SAY were fitted on 636 CC BY and CC0 songs (FMAK's usable songs, X38)
with made changes, none of them in F. A change is shown when the chance of no change falls under BAR (0.1, set on half of F), and each
part is looked at once more. The parts are then named together: one home, moved by the steps, from X79's blend of each part, by length.
With no change found the answer is X79's own.
Seen before this plan, on F: the end of the song right on 62 to 64 percent of songs moved up a half step (one key: 2.6 to 4.6), 58 to 60 up a
whole step; 0.4 points of time and 2.1 to 2.5 points at the end lost on songs left alone. McGill Billboard (CC0): the home note changes in 67 of
739 songs, 9 in 100, mostly up a half or a whole step, the last stretch 66 s in the middle case.

THE TEST ON THE OWNER'S MAC, once. The library's labels name at most 17 songs whose key changes, all Hooktheory's and none timed, too few
to judge on. So the 228 full-key songs of Runs B to F are read twice: as they are, and with the last part (36 s to half the song,
drawn by the song's id) played up a half or a whole step, like a faster record. The right key is then known at every moment, and Deckie
and Apple read the same sound.
  MAIN: the key at the end of the song, where the DJ mixes out, right; as they are and changed, weighed 91 to 9 as Billboard's songs are.
  1. Deckie with the rule minus Deckie with one key: HELPS (interval above 0) puts the rule in the build.
  2. Deckie with the rule minus Apple at its best of three: its one key for the song; its key on 30 s windows every 10 s with the rule of
     Oct 27 (stage1-results.md 1e); the same windows with a rule like Deckie's (two keys a step apart explain at least g more windows
     than one, g the least that flags no more songs left alone than Deckie does). AHEAD, BEHIND or LEVEL (interval holds 0).
  95 percent intervals by bootstrap over songs. Beside it, deciding nothing: each kind of song alone, share of the time right, by Deckie's
  confidence, labels that are not Hooktheory's, and how often each reader shows a change on the songs whose labels say the key changes and on
  the seven of October's test (stage1-results.md 1c), if their list is on the Mac.
REAL CHANGES WITH TIMED KEYS. Schubert's Winterreise, 24 songs in two recordings (Zenodo 10839767, CC BY 3.0), keys through time by three
experts: the share of time right, over songs. Art songs, not dance music: a look. Nothing is fitted on it or on the library.

  python kt_x93.py open                  F's unused half and Winterreise, Deckie only -> x93_open_results.md
  python kt_x93.py check                 on the owner's Mac: is everything there?
  python kt_x93.py read [--jobs 3]       on the owner's Mac, with the music drive: Deckie's scores; resumes
  python kt_x93.py apple                 on the owner's Mac, with the drive and the simulator: Apple's keys; resumes
  python kt_x93.py own                   on the owner's Mac -> x93_own_library_results.md, totals only; the changes shown stay in the private folder
  python kt_x93.py selftest
"""
import os, sys, csv, json, time, glob, io, zipfile, hashlib, subprocess
import numpy as np
import kt_x74 as A, kt_x77 as G, kt_x79 as X
HERE = os.path.dirname(os.path.abspath(__file__)); CELL, UNIT, LEAST, STEP, W, BAR, RATE, N = 1.6, 12.5, 18, 3, 12, .1, 44100, 228
SAY = np.array([3.078, -0.134, 6.911, -0.517, 0.782, -0.518, 1.793, 0.559, 0.619, -5.352]); CHANGED = .09; WIN, HOP = 30, 10
ZIP = "https://zenodo.org/records/10839767/files/Schubert_Winterreise_Dataset_v2-1.zip?download=1"; ZIP_SHA = "774b9b874a82af042ee76f38260acab16bf6ef275c6d67363f96ce63167b99f5"
lsm = A.lsm; pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else "-"; _K = {}

# ---- the rule ---------------------------------------------------------------------------------------------------
def shipped():
    import kt_x10 as X10, kt_x30 as X30
    if "f" not in _K:
        p = X30.config().get("model") or os.path.join(X10.CACHE, X10.MODEL_FILE); raw = open(p, "rb").read()
        if hashlib.sha256(raw).hexdigest() != X10.MODEL_SHA256: sys.exit("the model's file is not the published one")
        sw = open(os.path.join(HERE, "..", "..", "core", "Sources", "DeckieCore", "Key", "LearnedKey.swift")).read(); pin = lambda n: float(sw.split(f"{n} = ")[1].split("\n")[0])
        _K["f"] = np.frombuffer(raw, dtype="<f2").copy(), pin("pinnedMinorLean"), pin("pinnedTemperature")
    return _K["f"]
def ready():
    if "O" not in G._M: G.chords(np.zeros((64, 148), np.float32))                # loads H and O from the frozen bundle
def moments(L):
    """a spectrogram -> the key model's scores every 1.6 s and the chords every 0.8 s, read in the app's two-minute stretches"""
    import torch, torch.nn.functional as Fn, kt_x4 as X4, kt_cnn as C
    ready()
    v = torch.from_numpy(shipped()[0].astype(np.float32)); at = 2; net = []; a = 0; ks, hs = [], []; L = C.crop(np.asarray(L, np.float32))
    for o, i, kh, kw in X4.SHAPES: w = v[at:at + o * i * kh * kw].reshape(o, i, kh, kw); at += o * i * kh * kw; net.append((w, v[at:at + o])); at += o
    with torch.no_grad():
        while a < len(L):
            m = min(600, len(L) - a)
            if m < 16 and a: break
            raw = torch.from_numpy(np.ascontiguousarray(L[a:a + m]))[None, None]; x = raw * v[0] + v[1]
            for b in range(4):
                for j in (0, 1): w, c = net[2 * b + j]; x = Fn.elu(Fn.conv2d(x, w, c, padding=(w.shape[2] // 2, w.shape[3] // 2)))
                if b < 3: x = Fn.max_pool2d(x, 2)
            ks.append(Fn.conv2d(Fn.elu(Fn.conv2d(x, *net[8])), *net[9])[0, :, :, 0].numpy().T); hs.append(torch.softmax(G._M["H"](raw)[0], -1).numpy()); a += m
    return np.concatenate(ks).astype(np.float16), np.concatenate(hs).astype(np.float16)
def turn(h, s): return np.concatenate([np.roll(h[..., :12], s, -1), np.roll(h[..., 12:], s, -1)], -1)
def up(k, s): return (k % 12 + s) % 12 + 12 * (k // 12)
def clues(k, h):
    """-> the places and, for each and each step of 1 to 11, the nine clues"""
    _, lean, T = shipped(); n = min(len(k), len(h) // 2); k = k[:n].astype(float); h = h[:2 * n].reshape(n, 2, 24).mean(1).astype(float); add = np.r_[np.zeros(12), np.full(12, lean)]; cs = np.arange(LEAST, n - LEAST + 1, STEP)
    if n < 45 or not len(cs): return cs[:0], np.zeros((0, 11, 9))
    c0 = np.r_[np.zeros((1, 24)), np.cumsum(k, 0)]; say = lambda s, m: lsm((lsm(s / m) + add) / T) * (m / UNIT)
    e1, e2 = say(c0[cs], cs[:, None]), say(c0[n] - c0[cs], (n - cs)[:, None]); ev = np.stack([(e1 + turn(e2, -s)).max(1) for s in range(12)], 1); f1, f2 = ev[:, 1:] - ev[:, :1], ev[:, 1:] - say(c0[n], n).max()
    g = np.sqrt(h / h.sum(1, keepdims=True)); like = np.full((12, n, n), -1.)                          # like[s, i, j]: the 19 s from i against the 19 s from j moved up by s
    for s in range(12):
        C = np.zeros((n + 1, n + 1)); C[1:, 1:] = g @ turn(g, s).T
        for a in range(1, n + 1): C[a, 1:] += C[a - 1, :-1]
        like[s, :n - W + 1, :n - W + 1] = (C[W:, W:] - C[:n - W + 1, :n - W + 1]) / W
    run = np.maximum.accumulate(like, 2); r1, r2 = np.zeros((len(cs), 11)), np.zeros((len(cs), 11))
    for q, c in enumerate(cs):
        i, j = np.arange(c, n - W + 1), np.arange(W, c - W + 1); m = run[:, i, c - W].mean(1) if len(i) else np.zeros(12); d = run[:, j, np.maximum(j - W, 0)].mean(1) if len(j) else np.zeros(12); r1[q], r2[q] = m[1:] - m[0], d[1:] - d[0]
    s = np.arange(1, 12)[None]; one = np.ones((len(cs), 1)); t = np.log(np.minimum(n - cs, cs)[:, None] / 25.) * np.ones_like(s, float)
    return cs, np.stack([f1 / 10, f2 / 10, r1, r2, np.minimum(r1, 0), t, t * r1, np.isin(s, (5, 7)) * one, np.isin(s, (1, 2, 10, 11)) * one], -1)
def places(k, h, bar=BAR, at=0, more=True):
    """-> [(cell, step)] of the lasting changes"""
    cs, F = clues(k, h)
    if not len(cs): return []
    s = F @ SAY[:-1] + SAY[-1]; m = max(s.max(), 0)
    if np.exp(-m) / (np.exp(-m) + np.exp(s - m).sum()) >= bar: return []
    q = np.unravel_index(s.argmax(), s.shape); c = int(cs[q[0]]); out = [(at + c, int(q[1]) + 1)]
    return places(k[:c], h[:2 * c], bar, at, False) + out + places(k[c:], h[2 * c:], bar, at + c, False) if more else out
def name_part(k, h):
    """X79's blend on one stretch -> (24,) log chances"""
    import torch
    ready()
    _, lean, T = shipped(); s = lsm(k.astype(float).mean(0)) + np.r_[np.zeros(12), np.full(12, lean)]; P = torch.from_numpy(h.astype(np.float32)); cut = [P[a:a + 150] for a in range(0, max(len(P) - 37, 1), 150)]
    with torch.no_grad(): c = lsm(np.sum([torch.log_softmax(G._M["O"](w[None]), -1)[0].numpy() * len(w) for w in cut], 0) / sum(len(w) for w in cut))
    return np.log(X.blend(np.exp(lsm(s / T))[None], c[None], X.WEIGHTS)[0] + 1e-12)
def shown(k, h, bar=BAR):
    """-> [(first cell, last cell, key)] by the rule, how sure it is, the song's one key, how sure that is"""
    n = min(len(k), len(h) // 2); k, h = k[:n], h[:2 * n]; w = np.exp(lsm(name_part(k, h))); ps = places(k, h, bar); one = int(w.argmax())
    if not ps: return [(0, n, one)], w.max(), one, w.max()
    e = [0] + [c for c, _ in ps] + [n]; st = np.cumsum([0] + [s for _, s in ps]) % 12
    t = sum((b - a) * turn(name_part(k[a:b], h[2 * a:2 * b]), -s) for a, b, s in zip(e[:-1], e[1:], st)) / n; p = np.exp(lsm(t)); g = int(p.argmax())
    return [(a, b, up(g, int(s))) for a, b, s in zip(e[:-1], e[1:], st)], p.max(), one, w.max()

# ---- Apple's windows ---------------------------------------------------------------------------------------------
def cost(a, b):
    """steps round the wheel, one more for a change of letter; 0 inside the same tonal area (key_light.py)"""
    cam = lambda k: ((7 * k + 7) % 12, 0) if k < 12 else ((7 * (k + 3) + 7) % 12, 1)
    (na, la), (nb, lb) = cam(a), cam(b); d = min((na - nb) % 12, (nb - na) % 12)
    return 0 if d == 0 or (la == lb and d == 1) or a % 12 == b % 12 else d + (la != lb)
def october(wins, song):
    """[(start, key)] every 10 s, the song's key -> [(from second, key)]; a change is put at the middle of the first window that has it"""
    song = song if song is not None else next((k for _, k in wins if k is not None), None); out = [(0., song)]; run = []
    if song is None: return out
    for t, k in wins:
        c = 0 if k is None else cost(k, out[-1][1])
        if c == 0: run = []; continue
        if run and run[-1][1] != k: run = []
        run.append((t, k))
        if len(run) >= (2 if c >= 3 else 4): out.append((run[0][0] + WIN / 2, k)); run = []
    return out
def counted(wins, song):
    """the best two keys a step apart against the best one, by windows explained -> gain, [(from second, key)]"""
    w = [(t, k) for t, k in wins if k is not None]
    if len(w) < 6: return 0, [(0., song)]
    H = np.zeros((len(w) + 1, 24)); H[1:] = np.cumsum([np.eye(24)[k] for _, k in w], 0); best = (-1, 0, 0, 0)
    for c in range(2, len(w) - 1):
        for s in range(1, 12): v = H[c] + turn(H[-1] - H[c], -s); g = int(v.argmax()); best = max(best, (v[g], c, s, g))
    return best[0] - H[-1].max(), [(0., best[3]), (w[best[1]][0] + WIN / 2, up(best[3], best[2]))]

# ---- the songs --------------------------------------------------------------------------------------------------
def home(): d = os.path.normpath(os.path.join(G.own_dir(), "..", "x93")); os.makedirs(d, exist_ok=True); return d
def draw(sid, seconds):
    """where the last part starts, and its step: from the song's id alone"""
    r = np.random.default_rng(int(hashlib.sha256(f"x93{sid}".encode()).hexdigest()[:12], 16)); return seconds - r.uniform(36, max(seconds / 2, 37)), int(r.integers(1, 3))
def made(y, at, s):
    import soxr
    c = int(at * RATE); return np.concatenate([y[:c], soxr.resample(y[c:].astype(np.float32), RATE * 2 ** (s / 12), RATE).astype(np.float32)])
def wanted(): import kt_x30 as X30; return [(s[0], s[5]) for s in X30.scored_songs() if s[4] == "key"]
def changing():
    """the library's songs whose label says the key changes: {song: path}. Strict matches only; none of them is in `wanted`."""
    import kt_x30 as X30
    notes = {(e["list"], e["artist"], e["title"]): e["note"] for e in X30.load_labels() if e["kind"] == "out"}; used = {s[0] for s in X30.scored_songs()}; roots = [r for r in X30.config()["roots"] if os.path.isdir(r)]; out = {}
    for e, s, r, _ in X30.load_matches():
        if r == "strict" and s["id"] not in used and notes.get((e["list"], e["artist"], e["title"]), "") in ("the key changes", "the tonic changes", "the sections differ"):
            p = next((q for q in (os.path.join(z, s["rel"]) for z in roots) if os.path.exists(q) and os.path.getsize(q) == s["bytes"]), None); out[s["id"]] = p
    return out
def october_songs():
    """the seven songs of Oct 27's test (stage1-results.md 1c; five of them change key), if the lab's private list is here: {id: path}"""
    import kt_x30 as X30
    try:
        sys.path.insert(0, os.path.dirname(HERE)); from labdata import LAB
        pool = {r["id"]: r["path"] for r in json.load(open(os.path.join(LAB, "pool.json")))}; ids = [r[0] for r in json.load(open(os.path.join(LAB, "key_change_tests.json")))]
    except (Exception, SystemExit): return {}
    return {i: next((q for q in (os.path.join(z, pool[i]) for z in X30.config()["roots"]) if os.path.exists(q)), None) for i in ids if i in pool}
def winter_zip():
    p = next((q for q in (os.path.join(os.environ.get("DECKIE_KT_DATA", ""), "winter", "w.zip"), os.path.join(home(), "winter.zip") if os.path.isdir(os.path.dirname(G.own_dir())) else "") if q and os.path.exists(q)), None)
    if p is None: p = os.path.join(home(), "winter.zip"); subprocess.run(["curl", "-sSL", "--retry", "3", "-o", p + ".part", ZIP], check=True); os.replace(p + ".part", p)
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    if h.hexdigest() != ZIP_SHA: sys.exit("the Winterreise file is not the one this trial was written for")
    return p
def winter_names(z): return sorted(os.path.basename(n)[:-4] for n in z.namelist() if n.startswith("01_RawData/audio_wav/") and n.endswith(".wav"))
def winter_truth(z, name, cells):
    """the three experts' keys, one a cell (-1 outside)"""
    import kt_x30 as X30
    out = np.full((3, cells), -1)
    for q in range(3):
        for r in csv.DictReader(io.StringIO(z.read(f"02_Annotations/ann_audio_localkey-ann{q + 1}/{name}.csv").decode()), delimiter=";"):
            t, m = r["key"].split(":"); out[q, max(int(round(float(r["start"]) / CELL)), 0):int(round(float(r["end"]) / CELL))] = X30.PC[t] + 12 * (m == "min")
    return out
def sound(job):
    """(what, where) -> mono 44.1 kHz"""
    import kt_x30 as X30
    if job[0] == "zip":
        import soundfile as sf, soxr
        y, sr = sf.read(io.BytesIO(zipfile.ZipFile(job[1]).read(f"01_RawData/audio_wav/{job[2]}.wav")), dtype="float32", always_2d=True); y = y.mean(1); return y if sr == RATE else soxr.resample(y, sr, RATE).astype(np.float32)
    return np.asarray(X30.decode44(job[1])[0], np.float32)
def _read(job):
    import kt_extract as E, torch
    name, src, out, change = job; torch.set_num_threads(1)
    try:
        y = sound(src); o = {"seconds": len(y) / RATE}; o["k"], o["h"] = moments(E.logspec(y))
        if change:
            at, s = draw(name, len(y) / RATE); z = made(y, at, s); o.update(at=at, step=s, seconds2=len(z) / RATE); o["k2"], o["h2"] = moments(E.logspec(z))
        np.savez(out + ".part.npz", **o); os.replace(out + ".part.npz", out); return ""
    except Exception as e: return type(e).__name__
def read_all(jobs, n):
    from multiprocessing import get_context
    G.bundle(); shipped(); jobs = [j for j in jobs if not os.path.exists(j[2])]; bad = {}; t0 = time.time(); print(f"{len(jobs)} to read", flush=True)
    if jobs:
        with get_context("spawn").Pool(n) as pool:
            for q, e in enumerate(pool.imap_unordered(_read, jobs), 1):
                if e: bad[e] = bad.get(e, 0) + 1
                if q % 25 == 0: print(f"{q}/{len(jobs)} {time.time() - t0:.0f}s", flush=True)
    return bad
def lists():
    """-> the 228 songs' and the changing songs' files that are there, how many are not"""
    import kt_x30 as X30
    loc = X30.located(); full = {s: loc.get(s) for s, _ in wanted()}; other = changing(); ok = lambda d: {s: p for s, p in d.items() if p and os.path.exists(p)}
    oct_ = {"oct" + i: p for i, p in october_songs().items()}; other = {**other, **oct_}; return ok(full), ok(other), len(full) - len(ok(full)), len(other) - len(ok(other))
def main_read(jobs):
    d = home(); full, other, g1, g2 = lists(); print(f"{len(full)} full-key songs found, {g1} not; {len(other)} songs that change by their label or October's test found, {g2} not", flush=True)
    if not full: sys.exit("no song was found (is the music drive connected?); nothing read")
    zp = winter_zip(); J = [(s, ("file", p), os.path.join(d, f"song_{s}.npz"), True) for s, p in full.items()] + [(s, ("file", p), os.path.join(d, f"other_{s}.npz"), False) for s, p in other.items()] + [(w, ("zip", zp, w), os.path.join(d, f"winter_{w}.npz"), False) for w in winter_names(zipfile.ZipFile(zp))]
    bad = read_all(J, jobs); print(f"READ DONE: {sum(os.path.exists(j[2]) for j in J)} of {len(J)} held; not read: {bad or 'none'}")

# ---- Apple, in the simulator --------------------------------------------------------------------------------------
def bench(udid, items, outdir, win, hop):
    """mubench's window mode over [(name, file)]; keys only"""
    import kt_x30 as X30
    man = os.path.join(home(), "manifest.json"); json.dump([{"id": i, "path": p} for i, p in items], open(man, "w"))
    for _ in range(3):
        try: r = subprocess.run(["xcrun", "simctl", "launch", "--console", udid, "io.deckie.mubench", "-manifest", man, "-outdir", outdir, "-keywindows", str(win), "-keyhop", str(hop)], capture_output=True, text=True, timeout=1800)
        except subprocess.TimeoutExpired: subprocess.run(["xcrun", "simctl", "terminate", udid, "io.deckie.mubench"], capture_output=True); continue
        with open(os.path.join(home(), "apple.log"), "a") as fh: fh.write(r.stdout + r.stderr)
        if "DONE keywindows" in r.stdout: return
        subprocess.run(["xcrun", "simctl", "terminate", udid, "io.deckie.mubench"], capture_output=True); time.sleep(20)
    sys.exit("apple: mubench did not finish in the simulator (see apple.log in the private x93 folder)")
def tail_from(at): return max(int((at - WIN) // HOP) * HOP, 0)
def main_apple(batch=8):
    import kt_x30 as X30, soundfile as sf
    cfg = X30.config(); d = home(); wd, od = os.path.join(d, "windows"), os.path.join(d, "whole"); tmp = os.path.join(d, "audio"); [os.makedirs(p, exist_ok=True) for p in (wd, od, tmp)]; [os.remove(p) for p in glob.glob(os.path.join(tmp, "*.wav"))]
    full, other, _, _ = lists(); zp = winter_zip(); have = lambda o, n: os.path.exists(os.path.join(o, n + ".keywin.json"))
    J = [(s, ("file", p), True) for s, p in full.items()] + [("w_" + w, ("zip", zp, w), False) for w in winter_names(zipfile.ZipFile(zp))] + [("o_" + s, ("file", p), False) for s, p in other.items()]
    J = [j for j in J if not all(have(o, n) for o, n in [(wd, j[0]), (od, j[0])] + ([(wd, j[0] + "_t"), (od, j[0] + "_c")] if j[2] else []))]; print(f"apple: {len(J)} songs to read", flush=True)
    if not J: return
    udid, state = X30.sim_udid(cfg.get("simulator", "deckie-mubench")); t0 = time.time(); bad = 0
    if state != "Booted": subprocess.run(["xcrun", "simctl", "boot", udid])
    try:
        subprocess.run(["xcrun", "simctl", "bootstatus", udid, "-b"], check=True); subprocess.run(["xcrun", "simctl", "install", udid, X30.mubench_app(udid)], check=True)
        for a in range(0, len(J), batch):
            if X30.free_gb(tmp) < float(cfg.get("disk_floor_gb", 30)): sys.exit("apple: stopped, the disk is under its floor")
            wins, whole = [], []; put = lambda n, y: (sf.write(os.path.join(tmp, n + ".wav"), y, RATE, subtype="PCM_16"), os.path.join(tmp, n + ".wav"))[1]
            for name, src, change in J[a:a + batch]:
                try: y = sound(src)
                except Exception: bad += 1; continue
                p = put(name, y); wins.append((name, p)); whole.append((name, p))
                if change: at, s = draw(name, len(y) / RATE); z = made(y, at, s); wins.append((name + "_t", put(name + "_t", z[tail_from(at) * RATE:]))); whole.append((name + "_c", put(name + "_c", z)))
            try: bench(udid, wins, wd, WIN, HOP); bench(udid, whole, od, 9999, 9999)
            finally: [os.remove(p) for p in glob.glob(os.path.join(tmp, "*.wav"))]
            print(f"apple: {min(a + batch, len(J))}/{len(J)} songs, {(time.time() - t0) / 60:.0f} min", flush=True)
    finally:
        if cfg.get("shutdown_simulator", True): subprocess.run(["xcrun", "simctl", "shutdown", udid])
    print(f"APPLE DONE; {bad} songs could not be opened")
def heard(p):
    import kt_x9
    if not os.path.exists(p): return None
    out = []
    for w in json.load(open(p))["windows"]: t, m = w.get("tonic"), w.get("mode"); out.append((float(w["start"]), kt_x9.APPLE_NOTE[t] + 12 * (m == "minor") if t in kt_x9.APPLE_NOTE and m in ("major", "minor") else None))
    return out

# ---- the scores -------------------------------------------------------------------------------------------------
def along(parts, cells):
    """[(from second, key)] -> the key in every cell"""
    out = np.full(cells, parts[0][1] if parts[0][1] is not None else -1)
    for t, k in parts[1:]: out[max(int(round(t / CELL)), 0):] = k
    return out
def deckie_along(ps, n): out = np.zeros(n, int); [out.__setitem__(slice(a, b), k) for a, b, k in ps]; return out
def verdict(m, words=("HELPS", "HARMS", "NOT SHOWN")): return words[0] if m[1] > 0 else words[1] if m[2] < 0 else words[2]
def main_own():
    import kt_x30 as X30
    d = home(); lab = dict(wanted()); R = []; miss = 0
    for s, y in lab.items():
        f = os.path.join(d, f"song_{s}.npz"); w = [heard(os.path.join(d, q, s + e + ".keywin.json")) for q, e in (("windows", ""), ("windows", "_t"), ("whole", ""), ("whole", "_c"))]
        if not os.path.exists(f) or any(not v for v in w): miss += 1; continue
        z = np.load(f); at, st = float(z["at"]), int(z["step"]); t0 = tail_from(at); r = {"id": s, "y": y, "step": st}
        for v, (k, h, wins, one) in {"same": ("k", "h", w[0], w[2][0][1]), "changed": ("k2", "h2", [q for q in w[0] if q[0] < t0] + [(t + t0, q) for t, q in w[1]], w[3][0][1])}.items():
            ps, sure, k1, sure1 = shown(z[k], z[h]); n = ps[-1][1]; truth = np.full(n, y)
            if v == "changed": truth[int(round(at / CELL)):] = up(y, st)
            g, two = counted(wins, one); r[v] = dict(truth=truth, rule=deckie_along(ps, n), one=np.full(n, k1), sure=sure, a_one=along([(0, one)], n), a_oct=along(october(wins, one), n), gain=g, a_two=along(two, n), parts=len(ps))
        R.append(r)
    if not R or miss > .02 * len(lab): sys.exit(f"{miss} of {len(lab)} songs are not read yet: run read and apple again")
    alarms = np.mean([r["same"]["parts"] > 1 for r in R]); G_ = next(g for g in range(1, 99) if np.mean([r["same"]["gain"] >= g for r in R]) <= alarms)
    for r in R:
        for v in ("same", "changed"): q = r[v]; q["a_count"] = q["a_two"] if q["gain"] >= G_ else q["a_one"]
    open(os.path.join(HERE, "x93_own_library_results.md"), "w").write("\n".join(L := tables(R, miss, alarms, G_) + others(d) + winter_lines(d, True)) + "\n"); print("\n".join(L))
WAYS = (("rule", "Deckie, the key in the moment"), ("one", "Deckie, one key a song"), ("a_one", "Apple, one key a song"), ("a_oct", "Apple's windows, October's rule"), ("a_count", "Apple's windows, a rule like Deckie's"))
def tables(R, miss, alarms, g):
    import kt_x30 as X30
    end = {v: {w: np.array([r[v][w][-1] == r[v]["truth"][-1] for r in R], float) for w, _ in WAYS} for v in ("same", "changed")}; tm = {v: {w: np.array([np.mean(r[v][w] == r[v]["truth"]) for r in R]) for w, _ in WAYS} for v in ("same", "changed")}
    mix = lambda T, w: (1 - CHANGED) * T["same"][w] + CHANGED * T["changed"][w]; best = max(("a_one", "a_oct", "a_count"), key=lambda w: mix(end, w).mean()); m1, m2 = A.boot(mix(end, "rule") - mix(end, "one")), A.boot(mix(end, "rule") - mix(end, best)); nm = dict(WAYS); APP = ("AHEAD", "BEHIND", "LEVEL")
    L = ["# Key trial X93: the key in the moment, on the owner's library (written by kt_x93.py own on the owner's Mac; totals only)", "", f"Nothing is fitted here. {len(R)} songs, read as they are and with the last part up a half or a whole step; {miss} could not be read. The rule shows a change on {100 * alarms:.1f} percent of the songs left alone.", "", "## The measure: the key at the end of the song, where the DJ mixes out", "",
         "| who | songs left alone | songs that change | 91 to 9, as in Billboard's hits |", "|---|---:|---:|---:|"] + [f"| {n} | {pc(end['same'][w])} | {pc(end['changed'][w])} | {pc(mix(end, w))} |" for w, n in WAYS]
    L += ["", f"1. The key in the moment minus one key a song: {X.f(m1)}: **{verdict(m1)}**.", f"2. Minus Apple at its best ({nm[best]}): {X.f(m2)}: **{verdict(m2, APP)}**.", ""]
    for v, n in (("same", "songs left alone"), ("changed", "songs that change")):
        b = max(("a_one", "a_oct", "a_count"), key=lambda w: end[v][w].mean()); m = A.boot(end[v]["rule"] - end[v][b]); L.append(f"- On the {n}, minus Apple at its best there ({nm[b]}): {X.f(m)}: {verdict(m, APP)}.")
    L += ["", "## The share of the time the key shown is right", "", "| who | songs left alone | songs that change |", "|---|---:|---:|"] + [f"| {n} | {pc(tm['same'][w])} | {pc(tm['changed'][w])} |" for w, n in WAYS]
    st = np.array([r["step"] for r in R]); fl = lambda f: 100 * np.mean([f(r) for r in R]); L += ["", f"A change is shown on the songs that change: Deckie {fl(lambda r: r['changed']['parts'] > 1):.1f} percent, October's rule {fl(lambda r: len(set(r['changed']['a_oct'])) > 1):.1f} (songs left alone {fl(lambda r: len(set(r['same']['a_oct'])) > 1):.1f}), the rule like Deckie's {fl(lambda r: r['changed']['gain'] >= g):.1f} ({fl(lambda r: r['same']['gain'] >= g):.1f}; {g} windows or more). The end right, up a half step: Deckie {pc(end['changed']['rule'][st == 1])}, Apple at its best {pc(end['changed'][best][st == 1])}; up a whole step: {pc(end['changed']['rule'][st == 2])} and {pc(end['changed'][best][st == 2])}."]
    L += ["", "## By how sure Deckie is (both kinds of song together, the end right)", "", "| Deckie's confidence | readings | Deckie | Apple at its best |", "|---|---:|---:|---:|"]; c = np.r_[[r["same"]["sure"] for r in R], [r["changed"]["sure"] for r in R]]; e = {w: np.r_[end["same"][w], end["changed"][w]] for w in ("rule", best)}
    for lo, hi in ((.8, 1.01), (.65, .8), (.5, .65), (0, .5)): m = (c >= lo) & (c < hi); L.append(f"| {100 * lo:.0f} to {100 * min(hi, 1):.0f} | {m.sum()} | {pc(e['rule'][m])} | {pc(e[best][m])} |")
    by = {}
    for a, s, r, _ in X30.load_matches():
        if r == "strict" and a["kind"] == "key": by.setdefault(s["id"], set()).add(a["list"])
    m = np.array([bool(by.get(r["id"], set()) - {"Hooktheory"}) for r in R])
    if m.sum() >= 10: L += ["", f"The {m.sum()} songs with a label other than Hooktheory's, 91 to 9: Deckie in the moment {pc(mix(end, 'rule')[m])}, one key {pc(mix(end, 'one')[m])}, Apple at its best {pc(mix(end, best)[m])}."]
    return L
def others(d):
    """the songs known to change: totals for the results; which song shows what, for the owner's ear, stays in the private folder"""
    L = ["", "## Songs known to change key (a look; nobody has written down when)", ""]; rows = []; name = lambda k: ("C C# D D# E F F# G G# A A# B".split()[k % 12] + ("m" if k >= 12 else "")) if k is not None else "-"
    for q, what in (("other_", "songs whose label says the key changes"), ("other_oct", "songs of October's test, five of which change")):
        a, o, one = [], [], []
        for f in sorted(glob.glob(os.path.join(d, q + "*.npz"))):
            i = os.path.basename(f)[6:-4]
            if q == "other_" and i.startswith("oct"): continue
            z = np.load(f); ps = shown(z["k"], z["h"])[0]; a.append(len(ps) > 1); w, k = heard(os.path.join(d, "windows", f"o_{i}.keywin.json")), heard(os.path.join(d, "whole", f"o_{i}.keywin.json")); w = october(w, k[0][1]) if w and k else None
            if w: o.append(len(w) > 1)
            rows.append([i, " ".join(f"{int(x * CELL) // 60}:{int(x * CELL) % 60:02d} {name(v)}" for x, _, v in ps), " ".join(f"{int(t) // 60}:{int(t) % 60:02d} {name(v)}" for t, v in w or [])])
        L.append(f"- {len(a)} {what}: a change shown by Deckie on {sum(a)}, by Apple's windows with October's rule on {sum(o)} of {len(o)}.")
    for f in sorted(glob.glob(os.path.join(d, "song_*.npz"))):
        z = np.load(f); ps = shown(z["k"], z["h"])[0]
        if len(ps) > 1: rows.append([os.path.basename(f)[5:-4], " ".join(f"{int(x * CELL) // 60}:{int(x * CELL) % 60:02d} {name(v)}" for x, _, v in ps), ""])
    with open(os.path.join(d, "changes_shown.tsv"), "w", newline="") as fh: w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["song", "deckie", "apple"]); w.writerows(rows)
    return L
def winter_lines(d, apple):
    z = zipfile.ZipFile(winter_zip()); by = {}; heads = ["rule", "one"] + (["a_one", "a_oct", "raw"] if apple else []); two = 0; names = [n for n in winter_names(z) if os.path.exists(os.path.join(d, f"winter_{n}.npz"))]
    for n in names:
        q = np.load(os.path.join(d, f"winter_{n}.npz")); ps, _, one, _ = shown(q["k"], q["h"]); c = ps[-1][1]; T = winter_truth(z, n, c); K = {"rule": deckie_along(ps, c), "one": np.full(c, one)}; two += len(ps) > 1
        if apple:
            w, k = heard(os.path.join(d, "windows", f"w_{n}.keywin.json")), heard(os.path.join(d, "whole", f"w_{n}.keywin.json"))
            if not w or not k: continue
            K.update(a_one=along([(0, k[0][1])], c), a_oct=along(october(w, k[0][1]), c), raw=along([(0, w[0][1])] + [(t + WIN / 2 - HOP / 2, v if v is not None else -1) for t, v in w[1:]], c))
        ok = T >= 0; m = np.array([T[i][ok[i]] for i in range(3) if ok[i].any()], dtype=object); most = np.mean([max(np.mean(v.astype(int) == u) for u in set(v)) for v in m]); by.setdefault(n[:16], []).append([np.mean([(K[w] == T[i])[ok[i]].mean() for i in range(3)]) for w in heads] + [most])
    V = np.array([np.mean(v, 0) for _, v in sorted(by.items())]); nm = {**dict(WAYS), "raw": "Apple's windows as they are"}
    if not len(V): return ["", "Winterreise: not read."]
    L = ["", "## Schubert's Winterreise: real changes, keys through time by three experts (a look)", "", f"{len(V)} songs, {len(names)} recordings. The key of most of a song, if one knew it, is right {pc(V[:, -1])} percent of the time. Deckie shows a change in {two} recordings.", "", "| who | the time right, percent |", "|---|---:|"] + [f"| {nm[w]} | {pc(V[:, i])} |" for i, w in enumerate(heads)]
    L += ["", f"The key in the moment minus one key: {X.f(A.boot(V[:, 0] - V[:, 1]))}."] + ([f"Minus Apple at its best: {X.f(A.boot(V[:, 0] - V[:, 2:5][:, V[:, 2:5].mean(0).argmax()]))}."] if apple else []); return L

# ---- here: F's unused half, and Winterreise ----------------------------------------------------------------------
def _free(a):
    import kt_x35 as X35, kt_cnn as C
    i, y, seed = a
    try: L = np.load(X35.feat(i))["L"].astype(np.float32); z = [moments_at(L, s) for s in (0, 1, 2)]
    except Exception: return None
    n = min(len(z[0][0]), len(z[0][1]) // 2)
    if n < 60: return None
    r = np.random.default_rng(seed); c = n - int(r.integers(23, n // 2 + 1)); out = []
    for s in (0, 1, 2):
        k, h = np.r_[z[0][0][:c], z[s][0][c:n]], np.r_[z[0][1][:2 * c], z[s][1][2 * c:2 * n]]; t = np.full(n, y); t[c:] = up(y, s); ps, sure, one, _ = shown(k, h); g = deckie_along(ps, n); out += [g[-1] == t[-1], one == t[-1], np.mean(g == t), np.mean(one == t), len(ps) > 1]
    return out
def moments_at(L, s):
    import kt_cnn as C
    ready(); crop = C.crop; B = crop(L, s)
    try: C.crop = lambda x, *a: x; return moments(B)
    finally: C.crop = crop
def main_open():
    import kt_x35 as X35, kt_x63 as K63
    from multiprocessing import get_context
    v2 = K63.fmakv2(); ids = [str(s["id"]) for s in X35.have()]; pick = np.random.default_rng(93).permutation(len(ids))[1400:1900]; d = os.path.join(os.path.dirname(A.cache("x")), "x93"); os.makedirs(d, exist_ok=True); zp = winter_zip()
    with get_context("spawn").Pool(4) as p: R = np.array([r for r in p.map(_free, [(ids[i], int(v2[ids[i]]), 9300 + int(i)) for i in pick], chunksize=8) if r], float)
    bad = read_all([(w, ("zip", zp, w), os.path.join(d, f"winter_{w}.npz"), False) for w in winter_names(zipfile.ZipFile(zp))], 4); E = R.reshape(len(R), 3, 5); mix = lambda j: (1 - CHANGED) * E[:, 0, j] + CHANGED * (E[:, 1, j] + E[:, 2, j]) / 2; m = A.boot(mix(0) - mix(1))
    L = ["# Key trial X93: the key in the moment, on the open sets (written by kt_x93.py open)", "", f"## {len(R)} free songs no choice was made on (made changes in the spectrogram)", "", "| songs | the end right, in the moment | the end right, one key | the time right, in the moment | the time right, one key | a change shown |", "|---|---:|---:|---:|---:|---:|"]
    L += [f"| {n} | " + " | ".join(pc(E[:, q, j]) for j in range(5)) + " |" for q, n in enumerate(("left alone", "last part up a half step", "last part up a whole step"))]; L += ["", f"The end right, 91 to 9: {pc(mix(0))} against {pc(mix(1))}: {X.f(m)}: **{verdict(m)}**."] + winter_lines(d, False) + ([f"Not read: {bad}."] if bad else [])
    open(os.path.join(HERE, "x93_open_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def main_check():
    import kt_x30 as X30
    ok = True
    def say(name, f):
        nonlocal ok
        try: v = f(); print("ok      ", name, "" if v is None else v)
        except (Exception, SystemExit) as e: ok = False; print("MISSING ", name, f"({type(e).__name__}: {str(e)[:120]})")
    say("torch, soundfile, soxr", lambda: [__import__(m) for m in ("torch", "soundfile", "soxr")] and None); say("the two model files", lambda: (G.bundle(), shipped()) and None)
    def songs():
        a, b, x, y = lists()
        if not a: raise RuntimeError("no song found: is the music drive connected?")
        return f"{len(a)} full-key songs ({x} not found), {len(b)} that change by their label or October's test ({y} not found), {sum(k.startswith('oct') for k in b)} of them October's"
    say("the songs", songs); say("the simulator", lambda: X30.sim_udid(X30.config().get("simulator", "deckie-mubench"))[1]); say("free disk", lambda: f"{X30.free_gb(home()):.0f} GB, floor {X30.config().get('disk_floor_gb', 30)}"); print("READY" if ok else "NOT READY")
def selftest():
    assert cost(0, 7) == 0 and cost(0, 21) == 0 and cost(0, 12) == 0 and cost(0, 1) == 5 and cost(0, 2) == 2 and cost(9, 9) == 0, [cost(0, k) for k in range(24)]
    w = [(10. * t, 0 if t < 15 else 1) for t in range(20)]; assert october(w, 0) == [(0., 0), (165., 1)]; g, p = counted(w, 0); assert g == 5 and p == [(0., 0), (165., 1)]
    assert october([(0., None), (10., 4)], None) == [(0., 4)] and october([(0., None)], None) == [(0., None)] and counted([(0., None)], None)[0] == 0 and along([(0, None)], 3).tolist() == [-1] * 3
    assert october([(10. * t, 21 if t % 3 else 0) for t in range(20)], 0) == [(0., 0)]; assert up(23, 1) == 12 and (turn(np.eye(24)[23], 1)).argmax() == 12
    a, s = draw("abc", 200.); assert (a, s) == draw("abc", 200.) and 100 <= a <= 164 and s in (1, 2); assert list(along([(0, 3), (160., 5)], 150)[[99, 100]]) == [3, 5]
    r = np.random.default_rng(0); prog = [0, 5, 7, 21] * 40; h = np.full((320, 24), .01); lift = 200
    for i in range(320): c = prog[(i // 4) % len(prog)] if i < lift else prog[((i - lift) // 4) % len(prog)]; h[i, up(c, 1 if i >= lift else 0)] = .8
    k = np.full((160, 24), -3.) + r.normal(0, .3, (160, 24)); k[:100, 0] = 2; k[100:, 1] = 2; assert places(k, h)[0][1] == 1 and abs(places(k, h)[0][0] - 100) <= 6, places(k, h); assert places(k[:100], h[:200]) == []
    y = np.sin(2 * np.pi * 440 * np.arange(RATE * 4) / RATE).astype(np.float32); z = made(y, 2., 2); assert abs(len(z) / RATE - (2 + 2 / 2 ** (2 / 12))) < .01; t = z[int(2.2 * RATE):int(3.2 * RATE)]; assert abs(np.abs(np.fft.rfft(t)).argmax() * RATE / len(t) - 493.9) < 2; print("selftest passes")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; {"selftest": selftest, "open": main_open, "check": main_check, "apple": main_apple, "own": main_own, "read": lambda: main_read(int(a[a.index("--jobs") + 1]) if "--jobs" in a else 3)}[a[0]]()
