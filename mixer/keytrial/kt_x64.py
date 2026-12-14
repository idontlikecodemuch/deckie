#!/usr/bin/env python3
"""Key trial X64: songs that are not at concert pitch. A change to what the model is shown when a song is read;
nothing is trained. Evaluation only; nothing that ships changes here.

WHY. The model's spectrogram sits on a fixed grid, 24 bins to the octave from A = 440 Hz, and its pitch shifts in
training are whole semitones. No trial has dealt with tuning (X19 asked only whether the club sets' errors follow
it, and they do not). A look from the cached spectrograms (Dec 14, 2026): on the 18 percent of the 7,370 clips
with the most energy between the semitones the control is right on 54.8 percent against about 66 on the rest, and
on F's such songs 47.0, with 13 percent of them a semitone off. Published work on other music classifiers finds
accuracy periodic in the tuning and cured by handling it.

THE RULE, developed on GiantSteps Key, MTG and GTZAN (their audio is on disk) and fixed here before any tuned
reading of F is scored. A clip's tuning is estimated from its own spectra: the peaks between 200 Hz and 2,000 Hz
of each 0.37-second frame that reach a tenth of the frame's largest, their frequency refined by a parabola
through three bins, each peak's distance from the A = 440 grid in semitones taken as an angle, and the
magnitude-weighted mean angle gives the offset (-50 to +50 cents) and its length the concentration (0 to 1). On
made tones the estimate is within half a cent. The clip's spectrogram is then made on the grid moved by that
offset. On the three development sets, read by the control's models unchanged: tuned on every clip 63.9 percent
of exact keys against 64.6 (-0.6, -1.4 to +0.2; the estimate is poor on club music and a wrong shift does harm);
tuned only where the concentration is 0.2 or more, 64.9 (+0.3, 0.0 to +0.7); on clips 30 cents or more off,
45.6 to 51.2. THE RULE: read the tuned spectrogram where the concentration is at least 0.2, the plain one
otherwise.

THE TEST, fixed here: F, every song fetched again as X35 fetched it (no label read), the control's four models
(EC) unchanged. The measure: exact key by the first labels, every song, the rule minus the plain reading, 95
percent interval of a paired bootstrap over songs (10,000 draws). HELPS if the interval is above zero, HARMS if
below, NOT SHOWN otherwise. If the fetch stops early the songs read are reported as a sample, with their count
(the archive order is by track number, not random, and that is said).
Also reported, deciding nothing: the corrected sheet (FMAKv2); tuned on every song; by the size of the offset;
the home note; and X63's opening-weighted reading on the tuned and the plain spectrogram, to see whether the two
changes add up.

WHAT FOLLOWS. HELPS: the model is retrained with every training clip on its own tuned grid, which is where most
of the gain should be if the reading alone helps; the estimate and the moved grid are a few lines in the shipped
reader. NOT SHOWN: tuning is not worth a change to what ships.

  python kt_x64.py dev [--jobs 4]     the three development sets: tuned spectrograms -> $CACHE/feat_tuned
  python kt_x64.py fetch [--jobs 4]   F again, tuned spectrograms -> $CACHE/feat_tuned_F (each song deleted after)
  python kt_x64.py read [--jobs 3]    EC's four models on F's tuned spectrograms, whole and in pieces -> $CACHE/x64_read.npz
  python kt_x64.py tables             -> x64_tuning_results.md
"""
import os, sys, re, time, zlib, glob, csv, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np
import kt, kt_extract as KE, kt_x35 as X35

SR, NL, HL = KE.SR, KE.NL, KE.HL; DEV = os.path.join(kt.CACHE, "feat_tuned"); OUT = os.path.join(kt.CACHE, "feat_tuned_F"); CONC = 0.2; _Z = {}

def spectra(y):
    pad = NL // 2; y = np.concatenate([np.zeros(pad, np.float32), y, np.zeros(pad, np.float32)]); n = 1 + (len(y) - NL) // HL
    win = np.hanning(NL + 1)[:-1].astype(np.float32); fr = np.lib.stride_tricks.sliding_window_view(y, NL)[::HL][:n] * win
    return np.abs(np.fft.rfft(fr, axis=1)).astype(np.float32)
def tuning(X, lo=200.0, hi=2000.0, rel=0.1):
    """-> (offset in semitones, -0.5..0.5, of the clip's pitch from the A=440 grid; how concentrated the peaks are, 0..1)."""
    k0, k1 = int(lo * NL / SR), int(hi * NL / SR); A = X[:, k0 - 1:k1 + 1]; b = A[:, 1:-1]; a = A[:, :-2]; c = A[:, 2:]
    pk = (b > a) & (b >= c) & (b >= rel * b.max(1, keepdims=True)) & (b > 0); t, j = np.nonzero(pk)
    if len(t) == 0: return 0.0, 0.0
    la, lb, lc = np.log(a[t, j] + 1e-9), np.log(b[t, j] + 1e-9), np.log(c[t, j] + 1e-9); den = la - 2 * lb + lc
    dl = np.where(np.abs(den) > 1e-9, 0.5 * (la - lc) / den, 0.0).clip(-0.5, 0.5); f = (k0 + j + dl) * SR / NL
    ph = 2 * np.pi * (12 * np.log2(f / 440.0)); w = b[t, j]; z = (w * np.exp(1j * ph)).sum() / w.sum()
    return float(np.angle(z) / (2 * np.pi)), float(np.abs(z))
def bank(d):
    fc = KE.F0 * 2 ** (d / 12) * 2 ** (np.arange(-1, KE.NB_ALL + 1) / KE.BPO); k = np.arange(NL // 2 + 1) * SR / NL; W = np.zeros((KE.NB_ALL, len(k)))
    for j in range(KE.NB_ALL):
        lo, c, hi = fc[j], fc[j + 1], fc[j + 2]; w = np.clip(np.minimum((k - lo) / (c - lo), (hi - k) / (hi - c)), 0, None)
        kc = c * NL / SR; i0 = int(np.floor(kc)); fr = kc - i0
        if w.sum() < 0.5: w = np.zeros(len(k)); w[i0] = 1 - fr; w[i0 + 1] = fr
        W[j] = w / w.sum()
    return W.astype(np.float32)

def _one(job):
    part, member, tid = job; dst = os.path.join(OUT, tid + ".npz")
    if os.path.exists(dst): return tid, None
    import kt_fetch as KF, key_parity as KP, kt_extract as KE
    tmp = os.path.join(OUT, f"{tid}.{os.getpid()}.mp3")
    try:
        if part not in _Z: _Z[part] = KF.Z(KF.ZEN.format(10719860, part + ".zip"))
        z = _Z[part]; b = None
        for k in range(4):
            try:
                b = z.read(member)
                if zlib.crc32(b) == z.crc[member]: break
                b = None
            except Exception: time.sleep(3 * (k + 1))
        if b is None: return tid, "not fetched"
        open(tmp, "wb").write(b); y, _ = KP.load44(tmp); X = spectra(y); d, r = tuning(X)
        L0 = np.log1p(X @ KE.filterbank().T).astype(np.float16); old = np.load(X35.feat(tid))["L"]; same = old.shape == L0.shape and bool(np.abs(old.astype(np.float32) - L0.astype(np.float32)).max() < 0.02)
        np.savez_compressed(dst + ".tmp.npz", L=np.log1p(X @ bank(d).T).astype(np.float16), d=np.float32(d), r=np.float32(r), same=same); os.replace(dst + ".tmp.npz", dst)
        return tid, None
    except Exception as ex: return tid, str(ex)[:60]
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def _dev(item):
    import key_parity as KP
    cid, path = item; dst = os.path.join(DEV, cid + ".npz")
    if os.path.exists(dst): return cid, "cached"
    try:
        y, _ = KP.load44(path); X = spectra(y); d, r = tuning(X)
        np.savez_compressed(dst + ".tmp.npz", L=np.log1p(X @ bank(d).T).astype(np.float16), L0=np.log1p(X @ KE.filterbank().T).astype(np.float16), d=np.float32(d), r=np.float32(r)); os.replace(dst + ".tmp.npz", dst); return cid, "ok"
    except Exception as e: return cid, "error " + repr(e)[:100]

def main_dev(jobs):
    from multiprocessing import Pool
    import kt_x34 as X34
    os.makedirs(DEV, exist_ok=True); todo = {}; P = {c["id"]: c["path"] for s in ("gs", "mtg") for c in kt.load(s)}
    for s in ("gs", "mtg"):
        for i in map(str, X34.outside(s)[0]): todo[i] = P[i]
    g = {os.path.basename(p).rsplit(".", 1)[0]: p for p in glob.glob(os.path.join(kt.DATA, "gtzan", "**", "*.*"), recursive=True) if p.lower().endswith((".wav", ".au", ".mp3"))}
    for i in map(str, X34.outside("gtzan")[0]): todo[i] = g[i]
    with Pool(jobs) as pool: st = collections.Counter(s.split()[0] for _, s in pool.imap_unordered(_dev, sorted(todo.items()), chunksize=2))
    print("development clips", len(todo), dict(st))

def main_fetch(jobs):
    from multiprocessing import Pool
    import socket, kt_fetch as KF
    socket.setdefaulttimeout(120); os.makedirs(OUT, exist_ok=True); want = {str(s["id"]) for s in X35.have()}; todo = []
    for part in KF.FMAK_PARTS:
        z = KF.Z(KF.ZEN.format(10719860, part + ".zip"))
        for n in z.members:
            m = re.match(r".*/0*(\d+)\.mp3$", n)
            if m and m.group(1) in want: todo.append((part, n, m.group(1)))
    print(f"F: {len(want)} songs, in the archives {len(todo)}", flush=True); bad = []; t0 = time.time()
    with Pool(jobs) as pool:
        for k, (tid, err) in enumerate(pool.imap_unordered(_one, todo), 1):
            if err: bad.append((tid, err))
            if k % 250 == 0: print(f"  {k}/{len(todo)} {time.time() - t0:.0f}s, not read {len(bad)}", flush=True)
    print(f"done: read {len(todo) - len(bad)}, not read {len(bad)} {dict(collections.Counter(e for _, e in bad).most_common(4))}", flush=True)

def _read(job):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x34 as X, kt_x63 as K63
    torch.set_num_threads(1); flats = []; N = K63.PIECE_S * 5; out = {}
    for seed in X.ORDER: m = C.Net(); m.load_state_dict(torch.load(X.pt(1, seed) + ".pt")); m.eval(); flats.append(X4.folded(m))
    for sid in job:
        z = np.load(os.path.join(OUT, sid + ".npz")); L = C.crop(z["L"].astype(np.float32))
        out["W" + sid] = np.array([X.lsm(X4.shipped_scores(L, f)) for f in flats], np.float32)                                       # the whole song, each model
        out["P" + sid] = np.array([np.mean([X.lsm(X4.shipped_scores(K63.piece(L, a, N), f)) for f in flats], axis=0) for a in K63.cuts(L.shape[0], N)], np.float32)
        out["D" + sid] = np.array([float(z["d"]), float(z["r"]), float(bool(z["same"]))], np.float32)
    return out

def main_read(jobs):
    from multiprocessing import Pool
    ids = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith(".npz") and ".tmp" not in f); res = {}
    with Pool(jobs) as p:
        for k, out in enumerate(p.imap_unordered(_read, [ids[i::64] for i in range(64)]), 1): res.update(out); print(k, "of 64", flush=True)
    np.savez_compressed(os.path.join(kt.CACHE, "x64_read.npz"), **res)

def main_tables():
    import kt_x34 as X, kt_x63 as K63
    Z = np.load(os.path.join(kt.CACHE, "x64_read.npz")); Z63 = np.load(os.path.join(kt.CACHE, "x63_read.npz")); R37 = np.load(os.path.join(kt.CACHE, "x37_read.npz")); F = X35.have(); v2 = K63.fmakv2()
    keep = np.array(["W" + str(s["id"]) in Z.files for s in F]); ids = [str(s["id"]) for s, k in zip(F, keep) if k]; y1 = np.array([s["y"] for s in F])[keep]; y2 = np.array([v2[i] for i in ids]); lean = np.zeros(24); lean[12:] = X.lean_of(1)
    plain = (X.lsm(np.mean([R37[f"C{s}/F"] for s in X.ORDER], axis=0)) + lean)[keep].argmax(1); tuned = np.array([(X.lsm(Z["W" + i].mean(0)) + lean).argmax() for i in ids]); D = np.array([Z["D" + i] for i in ids]); d, r, same = D[:, 0], D[:, 1], D[:, 2] > 0
    rule = np.where(r >= CONC, tuned, plain); fmt = K63.fmt; pc = K63.pc; lines = []; say = lines.append
    say("# Key trial X64: results (written by kt_x64.py tables)\n")
    say(f"F songs read on the tuned grid: {len(ids)} of {len(F)}" + ("" if len(ids) == len(F) else " (a sample: the fetch stopped early, in the archive's order by track number)") + f". The plain spectrogram made again from the fetched audio matches the cached one on {pc(same)} percent of songs. "
        f"Offsets: {pc(np.abs(d) >= 0.2)} percent of songs are 20 cents or more from concert pitch, {pc(np.abs(d) >= 0.3)} percent 30 or more; the concentration is {CONC} or more on {pc(r >= CONC)} percent.\n")
    say("| songs | sheet | plain | tuned where the estimate is concentrated (the rule) | the rule minus plain | tuned on every song | minus plain |\n|---|---|---:|---:|---|---:|---|"); verdict = None
    for sheet, y in (("first", y1), ("corrected", y2)):
        v = K63.boot(rule == y, plain == y); say(f"| all ({len(ids)}) | {sheet} | {pc(plain == y)} | {pc(rule == y)} | {fmt(v)} | {pc(tuned == y)} | {fmt(K63.boot(tuned == y, plain == y))} |")
        if sheet == "first": verdict = v
    say(f"| all ({len(ids)}) | first, home note | {pc(plain % 12 == y1 % 12)} | {pc(rule % 12 == y1 % 12)} | {fmt(K63.boot(rule % 12 == y1 % 12, plain % 12 == y1 % 12))} | {pc(tuned % 12 == y1 % 12)} | |")
    say("\n| offset from concert pitch, cents | songs | plain | the rule | tuned on every song | a semitone off: plain, tuned |\n|---|---:|---:|---:|---:|---|"); semi = lambda a, m: pc(np.isin((a[m] % 12 - y2[m] % 12) % 12, (1, 11)))
    for lo, hi in ((0, 5), (5, 10), (10, 20), (20, 30), (30, 51)):
        m = (np.abs(d) * 100 >= lo) & (np.abs(d) * 100 < hi)
        if m.any(): say(f"| {lo} to {hi} | {int(m.sum())} | {pc((plain == y2)[m])} | {pc((rule == y2)[m])} | {pc((tuned == y2)[m])} | {semi(plain, m)}, {semi(tuned, m)} |")
    op = np.array([(K63.pool(Z63["EC" + i]) + lean).argmax() for i in ids]); ot = np.array([(K63.pool(Z["P" + i]) + lean).argmax() for i in ids]); orule = np.where(r >= CONC, ot, op)
    say(f"\nWith X63's opening-weighted reading (corrected sheet): on the plain spectrogram {pc(op == y2)}, by the rule {pc(orule == y2)}, {fmt(K63.boot(orule == y2, op == y2))}; opening-weighted and tuned by the rule against the plain whole-song reading {fmt(K63.boot(orule == y2, plain == y2))}.")
    w = "HELPS" if verdict[1] > 0 else "HARMS" if verdict[2] < 0 else "NOT SHOWN"
    say(f"\n**Verdict by the plan: {w}** (F, exact key by the first labels, every song read, the rule minus the plain reading {fmt(verdict)}).")
    open(os.path.join(kt.HERE, "x64_tuning_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k, dflt: int(a[a.index(k) + 1]) if k in a else dflt
    if a[:1] == ["dev"]: main_dev(opt("--jobs", 4))
    elif a[:1] == ["fetch"]: main_fetch(opt("--jobs", 4))
    elif a[:1] == ["read"]: main_read(opt("--jobs", 3))
    elif a[:1] == ["tables"]: main_tables()
    else: print(__doc__)
