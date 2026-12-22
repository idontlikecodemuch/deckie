#!/usr/bin/env python3
"""Key trial X83: better ears for the chords. Evaluation only; nothing that ships changes here. Plan written and committed
before any training and before any voice of this trial was fetched.

WHY. The chord reader (X76, X79) is the one second reader that helps. It names the chord on 95.5 percent of held-out
made songs, and finds the key from clean written chords 75 to 81 times in a hundred, but from real recordings (F) only 61.4.
It learned to hear on 1,000 made songs with no singing in them. And the gap to Apple lies where Deckie is unsure: on F's 3,974
songs with an Apple key, 90 percent of the gap is on the 1,041 songs where the blend gives its key less than 0.5.
X82 said the remixes cannot teach (other versions share the key 17 percent of the time), but the voices in them still can: laid over a
made song, whose chord is known on every beat.

WHAT IS BUILT. X76's H and O again, same layers, same start (X34's round-1 model), same held-out tenth of the songs.
  M  more music: H taught on all 3,000 songs of AAM (CC BY 4.0) instead of the first 1,000, 6,000 steps instead of 2,000.
  V  voices: as M, and on half of the windows a real solo voice is laid over the music, from 6 dB under it to 6 dB over
     it, moved by whole semitones so that its key (the shipped file's reading) is the song's key at that moment, or its relative
     where one is major and the other minor. The chord to name stays the made song's.
  The voices: ccMixter's voice-only uploads under CC BY, 60 seconds or more, at most five a maker (the first by upload id),
  none that a mix of X80 names as its source.
  For each, O is taught again by X76's recipe on what its own H says on the held-out songs (for V, half of them under
  a voice).

THE CHOICE, on the 2,711 development clips (GTZAN, GiantSteps Key, MTG): of X76's reader, M and V, the one whose O alone names
the most keys. If that is X76's, the trial ends there: NO BETTER EARS.

THE TEST, once, for the chosen reader. Its blend is made as X79's was: two weights fitted on X38's 265 CC BY and CC0 tracks,
the minor lean set without labels on the open songs of X79. On F's 4,659 songs, one key on every song: this blend minus
X79's, 95 percent interval by bootstrap: HELPS, HARMS or NOT SHOWN. Beside it, deciding nothing: against Apple at every
share of songs shown (3,974 songs), and on the songs where X79's blend is under 0.5.
F has been read many times; a HELPS here goes to the owner's library before it is believed.

  python kt_x83.py voices                     the voices -> spectrograms and keys, no audio kept
  python kt_x83.py chords M|V [--threads 2]   H
  python kt_x83.py order M|V                  O
  python kt_x83.py read M|V dev|F|x38|fmak [--jobs 4]
  python kt_x83.py choose                     the choice, from the development clips alone
  python kt_x83.py tables                     -> x83_better_ears_results.md
  python kt_x83.py selftest
"""
import os, sys, csv, json, time, zipfile, collections
import numpy as np
import kt_x69 as K69, kt_x72 as M, kt_x74 as A, kt_x76 as Q, kt_x77 as G, kt_x79 as X, kt_x80 as T
HERE = os.path.dirname(os.path.abspath(__file__)); PARTS = ("0001-1000", "1001-2000", "2001-3000"); STEPS, SHARE, DB, EACH = 6000, .5, 6., 5; VO = os.path.join(T.DATA, "ccm", "x83", ""); lsm = Q.lsm
def use(arm): Q.cache = lambda n: A.cache(n.replace("x76_", f"x83_{arm}_"))       # X76's own code, this arm's files

# ---- the voices -------------------------------------------------------------------------------------------------
def picked():
    """[(upload id, maker, url)]"""
    import kt_x82 as Y
    L = {}; used = {v["id"] for r in Y.versions().values() for v in r["voices"]}; n = collections.Counter(); out = []
    for l in open(os.path.join(T.DATA, "ccm", "acap.jsonl")): x = json.loads(l); L[int(x["upload_id"])] = x
    for i in sorted(L):
        x = L[i]; u = next((f["download_url"] for f in x.get("files") or [] if str(f.get("file_name", "")).lower().endswith(".mp3")), None)
        if not u or i in used or T.seconds(x) < 60 or "/licenses/by/" not in x["license_url"]: continue
        n[x["user_name"]] += 1
        if n[x["user_name"]] <= EACH: out.append((i, x["user_name"], u))
    return out
def _voice(i):
    import soundfile as sf, soxr, torch, kt_extract as E, kt_x10 as X10, kt_cnn as C
    p = f"{VO}{i}.mp3"
    try:
        torch.set_num_threads(1); y, sr = sf.read(p, dtype="float32", always_2d=True); y = y.mean(1)[:sr * 240]; L = E.logspec(y if sr == 44100 else soxr.resample(y, sr, 44100).astype(np.float32)); s, lean, t = X10.published(); q = A.lsm(A.net(C.crop(L.astype(np.float32))[None], s)[0])[0].copy(); q[12:] += lean
        np.savez_compressed(f"{VO}{i}.tmp.npz", L=L.astype(np.float16), key=int(q.argmax())); os.replace(f"{VO}{i}.tmp.npz", f"{VO}{i}.npz")
    except Exception as e: print(i, type(e).__name__, str(e)[:60], flush=True)
    finally: os.remove(p)                                                               # this run's own download
def main_voices():
    from multiprocessing import Pool
    os.makedirs(VO, exist_ok=True); W = picked(); jobs = []; print(len(W), "voices by", len({w for _, w, _ in W}), "makers", flush=True)
    with Pool(2) as pool:
        for n, (i, _, u) in enumerate(W, 1):
            if os.path.exists(f"{VO}{i}.npz"): continue
            b = T.get(u.replace(" ", "%20"), 2); time.sleep(.7)
            if not b or len(b) < 200000: print("not fetched", i, flush=True); continue
            open(f"{VO}{i}.mp3", "wb").write(b); jobs.append(pool.apply_async(_voice, (i,))); print(n, flush=True) if n % 50 == 0 else None
            while sum(not j.ready() for j in jobs) > 8: time.sleep(.5)
        [j.get() for j in jobs]
    print("VOICES DONE", sum(f.endswith(".npz") for f in os.listdir(VO)), flush=True)
def voices(): return [(int(z["key"]), z["L"]) for z in (np.load(VO + f) for f in sorted(os.listdir(VO)) if f.endswith(".npz")) if len(z["L"]) >= Q.SNIP]
def meet(key, kv):
    """a voice in key kv as a singer in `key`'s own mode would be named: its relative where the modes differ"""
    return kv if key // 12 == kv // 12 else (kv + 9) % 12 + 12 if kv < 12 else (kv - 12 + 3) % 12
def sung(w, key, V, rng):
    """w: a window (T, bins) of music in `key` (0..23, or None) -> the same with a voice over it"""
    import kt_cnn as C
    if key is None: return w
    kv, L = V[int(rng.integers(len(V)))]; s = K69.partner_shift(key, meet(key, kv), C.SHIFT_LO, C.SHIFT_HI)
    if s is None: return w
    a = int(rng.integers(0, len(L) - len(w) + 1)); v = np.expm1(C.crop(L[a:a + len(w)].astype(np.float32), s).astype(np.float64)); m = np.expm1(w.astype(np.float64)); g = 10 ** (rng.uniform(-DB, DB) / 20) * m.mean() / max(v.mean(), 1e-6)
    return np.log1p(m + min(g, 50.) * v).astype(np.float32)

# ---- H and O ----------------------------------------------------------------------------------------------------
def made():
    """[(id, spectrogram, chord every 0.8 s, key every 0.8 s, -1 where none)]: all three parts"""
    out = []
    for part in PARTS:
        M.ANN = f"{part}-annotations-v1.1.0.zip"; seg = M.annotations()
        for i, (t, c) in sorted(Q.beats().items()):
            L = np.load(M.feat(i))["L"]; n = len(L) // Q.STEP * Q.STEP; mid = (np.arange(n // Q.STEP) + .5) * Q.STEP / Q.FPS; j = np.searchsorted(t, mid, side="right") - 1; sg = seg[i]; e = np.searchsorted([s for s, _ in sg], mid, side="right") - 1; ks = np.array([-1 if k is None else k for _, k in sg])
            out.append((int(i), L[:n], np.where(j >= 0, c[np.maximum(j, 0)], -1), np.where(e >= 0, ks[np.maximum(e, 0)], -1)))
    return out
def main_chords(arm, threads):
    import torch, torch.nn.functional as Fn, kt_cnn as C
    use(arm); torch.set_num_threads(threads); torch.manual_seed(83); rng = np.random.default_rng(83); D = made(); V = voices() if arm == "V" else []; tr = [d for d in D if d[0] % Q.HOLD and len(d[1]) >= Q.SNIP]; va = [d for d in D if d[0] % Q.HOLD == 0]; m = Q.Hnet(); opt = torch.optim.Adam(m.parameters(), lr=5e-4, weight_decay=1e-4); sch = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=5e-4, total_steps=STEPS); t0 = time.time(); W = Q.SNIP // Q.STEP * Q.STEP; print(arm, len(tr), "songs to learn from,", len(va), "held out,", len(V), "voices", flush=True)
    turn = lambda k, s: None if k < 0 else int((k % 12 + s) % 12 + 12 * (k // 12))
    def held(sing, rows):
        r = np.random.default_rng(1); m.eval(); ok, ps, ys = [], [], []
        with torch.no_grad():
            for n, (_, L, c, ks) in enumerate(rows):
                x = C.crop(L).astype(np.float32)
                if sing and (sing == 1 or n % 2): x = np.concatenate([sung(x[a:a + W], turn(ks[a // Q.STEP], 0), V, r) for a in range(0, len(x), W)])
                p = m(torch.from_numpy(x)[None, None])[0].numpy()[:len(c)]; g = c >= 0; ok.append((p.argmax(1) == c)[g]); ps.append(lsm(p)[g]); ys.append(c[g])
        m.train(); return np.concatenate(ok).mean(), np.concatenate(ps), np.concatenate(ys)
    for k in range(1, STEPS + 1):
        x = np.zeros((Q.B, 1, W, C.NB_MODEL), np.float32); y = np.zeros((Q.B, W // Q.STEP), np.int64)
        for b in range(Q.B):
            _, L, c, ks = tr[int(rng.integers(len(tr)))]; a = int(rng.integers(0, (len(L) - W) // Q.STEP + 1)); s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); w = C.crop(L[a * Q.STEP:a * Q.STEP + W], s); q = c[a:a + W // Q.STEP]; y[b] = np.where(q < 0, -100, (q % 12 + s) % 12 + 12 * (q // 12))
            x[b, 0] = sung(w, turn(ks[a + W // Q.STEP // 2], s), V, rng) if V and rng.random() < SHARE else w
        loss = Fn.cross_entropy(m(torch.from_numpy(x)).reshape(-1, 24), torch.from_numpy(y).reshape(-1)); opt.zero_grad(); loss.backward(); opt.step(); sch.step()
        if k % 500 == 0: print(f"{arm} step {k} loss {loss.item():.3f} held-out chord right {100 * held(0, va[::6])[0]:.1f}{f', under a voice {100 * held(1, va[::6])[0]:.1f}' if V else ''} {time.time() - t0:.0f}s", flush=True)
    a, p, y = held(2 if V else 0, va); torch.save(m.state_dict(), Q.cache("x76_H.pt")); np.savez(Q.cache("x76_heard.npz"), p=p, y=y, right=a); json.dump({"plain": held(0, va)[0], "sung": held(1, va)[0] if V else None, "voices": len(V), "songs": len(tr)}, open(Q.cache("x76_H.json"), "w"))
def _x38(i):
    import kt_x38 as X38
    return Q._one(X38.feat(i))
def _audio(p):
    import soundfile as sf, soxr, kt_extract as E
    try: y, sr = sf.read(p, dtype="float32", always_2d=True); y = y.mean(1); L = E.logspec(y if sr == 44100 else soxr.resample(y, sr, 44100).astype(np.float32)); f = os.path.join(A.cache(""), f"x83_{os.getpid()}.npz"); np.savez(f, L=L); r = Q._one(f); os.remove(f); return r
    except Exception as e: print(type(e).__name__, str(e)[:60], flush=True)
def main_read(arm, which, jobs):
    from multiprocessing import Pool
    use(arm)
    if which in ("dev", "F"): return Q.main_read(which, jobs)
    import kt, kt_x38 as X38
    if which == "x38": f, todo = _x38, [t["id"] for t in X38.tracks()]
    else: d = os.path.join(kt.DATA, "fmak", "audio"); f, todo = _audio, [os.path.join(d, x) for x in sorted(os.listdir(d))]          # the order of kt_x79.main_lean
    with Pool(jobs) as pool: R = pool.map(f, todo, chunksize=2)
    R = [r for r in R if r is not None]; np.savez(Q.cache(f"x76_{which}.npz"), R=lsm(np.array(R))); print(which, "read", len(R), "of", len(todo))

# ---- the choice and the test ------------------------------------------------------------------------------------
def reading(arm, which): return np.load(A.cache(f"x76_{which}.npz" if arm == "X76" else f"x83_{arm}_{which}.npz"))["R"][:, 0]
def main_choose():
    y = A.dev_y(); s = {a: 100 * np.mean(reading(a, "dev").argmax(1) == y) for a in ("X76", "M", "V")}; best = max(s, key=s.get); print({k: round(v, 1) for k, v in s.items()}, "->", best); json.dump({"dev": s, "best": best}, open(A.cache("x83_choice.json"), "w")); return best
def blend_for(arm):
    """X79's own steps on this reader: two weights on X38, then the lean without labels"""
    import kt_x38 as X38
    Z, O = np.load(A.cache("x79_x38.npz")), np.load(A.cache("x79_fmak.npz")); y = np.array([t["key"] for t in X38.tracks()]); c = reading(arm, "x38"); f = reading(arm, "fmak"); assert len(f) == len(O["whole"]); w = A.fit(G.design(Z["whole"], Z["whole"], c, "CHORDS"), y); a, b = np.r_[O["whole"], Z["whole"]], np.r_[f, c]
    want = (a.argmax(1) >= 12).mean(); grid = np.arange(-1, 1.5, .01); share = np.array([(X.blend(a, b, (w[0], w[1], g)).argmax(1) >= 12).mean() for g in grid]); hit = grid[np.abs(share - want) == np.abs(share - want).min()]; return round(float(w[0]), 3), round(float(w[1]), 3), round(float(hit.mean()), 2)
def main_tables():
    import kt, kt_x35 as X35, kt_x63 as K63, kt_x82 as Y
    C = json.load(open(A.cache("x83_choice.json"))); arm = C["best"]; pc = lambda v: f"{100 * np.mean(v):.1f}"; J = {a: json.load(open(A.cache(f"x83_{a}_H.json"))) for a in "MV"}; L = ["# Key trial X83: better ears for the chords (written by kt_x83.py tables)", "", "| reader | made songs to learn from | voices | names the chord, held-out made songs | the same under a voice | O alone, development clips |", "|---|---:|---:|---:|---:|---:|", f"| X76's | 900 | 0 | 95.5 | | {C['dev']['X76']:.1f} |"]
    for a in "MV": L.append(f"| {a} | {J[a]['songs']} | {J[a]['voices']} | {100 * J[a]['plain']:.1f} | {'' if J[a]['sung'] is None else format(100 * J[a]['sung'], '.1f')} | {C['dev'][a]:.1f} |")
    L += ["", f"The choice, from the development clips alone: **{arm}**.", ""]
    if arm == "X76": L.append("**NO BETTER EARS.** The trial ends here by its plan.")
    else:
        F = [str(s["id"]) for s in X35.have()]; v2 = K63.fmakv2(); y = np.array([v2[i] for i in F]); w = np.load(A.cache("x75_first.npz"))["whole"]; W = blend_for(arm); old = X.blend(w, reading("X76", "F"), X.WEIGHTS); c = reading(arm, "F"); new = X.blend(w, c, W); a, b = old.argmax(1) == y, new.argmax(1) == y; r = A.boot(b.astype(float) - a); u = old.max(1) < .5; q = A.boot(b[u].astype(float) - a[u])
        L += [f"Its blend, by X79's steps: {W}.", "", f"## F, {len(y)} songs, one key on every song", "", f"The shipped file {pc(w.argmax(1) == y)}; X79's blend {pc(a)}; this blend {pc(b)}: {X.f(r)}: **{X.word(r)}**. The chords alone: {pc(reading('X76', 'F').argmax(1) == y)} before, {pc(c.argmax(1) == y)} now. On the {u.sum()} songs where X79's blend is under 0.5: {pc(a[u])} and {pc(b[u])}, {X.f(q)}.", "", "## Against Apple (a look)", ""]
        ap = {z["id"]: kt.key_of(z["apple"]) for z in csv.DictReader(open(os.path.join(HERE, "x36_clips_fmak.tsv")), delimiter="\t")}; I = np.array([k for k, i in enumerate(F) if ap.get(i) is not None]); L += Y.levels(y[I], w[I], new[I], np.array([ap[F[k]] for k in I]))
    open(os.path.join(HERE, "x83_better_ears_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    assert meet(0, 21) == 0 and meet(21, 0) == 21 and meet(7, 5) == 5 and meet(12, 14) == 14
    rng = np.random.default_rng(0); import kt_cnn as C
    L = np.zeros((400, 148), np.float32); L[:, 60] = 2.; w = np.zeros((148, C.NB_MODEL), np.float32) + .1; o = sung(w, 0, [(0, L)], rng); assert o.shape == w.shape and (o >= w - 1e-5).all() and o.max() > .3 and sung(w, None, [(0, L)], rng) is w
    at = [int(sung(w, k, [(0, L)], rng).mean(0).argmax()) for k in (0, 2)]; assert at[1] - at[0] in (4, 4 - 24), at             # two semitones up is four bands up
    use("M"); assert Q.cache("x76_H.pt").endswith("x83_M_H.pt"); Q.cache = A.cache
    if os.path.isdir(M.FEAT) and os.path.exists(os.path.join(M.DATA, "aam", M.ANN)):
        global PARTS
        keep, PARTS = PARTS, PARTS[:1]; D = made(); PARTS = keep; i, l, c, k = D[0]; assert len(l) // Q.STEP == len(c) == len(k) and np.mean([np.mean(k >= 0) for _, _, _, k in D]) > .9; E = Q.made(); assert np.array_equal(E[0][2], c); print(len(D), "made songs, chords and keys lined up")
    print("selftest passes")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; opt = lambda k, d: int(a[a.index(k) + 1]) if k in a else d
    {"selftest": selftest, "voices": main_voices, "chords": lambda: main_chords(a[1], opt("--threads", 2)), "order": lambda: (use(a[1]), Q.main_order(opt("--threads", 2))), "read": lambda: main_read(a[1], a[2], opt("--jobs", 4)), "choose": main_choose, "tables": main_tables}[a[0]]()
