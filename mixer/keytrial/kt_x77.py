#!/usr/bin/env python3
"""Key trial X77: the song's opening and its chords beside the shipped reading, frozen, on songs that did not choose
them. Evaluation only; nothing that ships changes here. Plan written and committed before the score below is read on
either test set.

WHY. After X76's verdict a look on F (4,659 whole songs) had the shipped file at 66.1 percent, with the first 20
seconds and X76's chord reader beside it 71.6, but F fitted those weights itself. F's openings are unusually telling
(X63's opening rule gained 4.1 there and lost 1.8 on the owner's library). Only other whole songs can say.

THE READING, fixed here. The key with the highest sum of: the shipped file's log-probability, the first 20 seconds' by
the same file, the chord order reader's (X76's H and O), and one term for minor, with weights fitted once on all of F
(`fit`), kept with the chord reader's numbers in one file, x77_bundle.npz. That file holds trained numbers, so it is
not committed; its SHA-256 is pinned here (BUNDLE) and the owner keeps the copy. OPEN+CHORDS is the measure. Two parts
of it, each with weights of its own fitted the same way, are reported beside it: CHORDS alone and OPENING alone.

THE TESTS, fixed here, each once.
  1. X38's 265 tracks (one producer, keys stated on each page, a source apart from F; no reader here has heard them).
  2. The owner's library, X30's strict full-key songs, on the owner's Mac, totals only. The shipped and the opening
     readings come from the private sheets X30 and X63 left; only the chords need the audio, so the music drive.
On each: the right key on every song, the reading minus the shipped file, 95 percent interval by bootstrap over songs
(10,000 draws): HELPS above 0, HARMS below 0, else NOT SHOWN. Beside it: the keys shown (as many as X70's cut-off of
0.71 shows, each reading by its own sureness), keys a fifth away, X75's score as a chooser of the same number of keys,
and on the library Apple. About 265 and 228 songs give intervals of some four or five points either way, so NOT SHOWN
is the likely word for a gain of two or three. One is not enough: the combination goes further only if test 2 says HELPS, or both
tests lean the same way with neither below -1.

CHANGED after test 1 and before any library song was read with this: test 1 gave CHORDS +2.3 (-0.0 to +4.9), OPENING
-0.8 and the two together +1.1, so the opening is F's own habit, as X63 warned. Test 2's measure is therefore CHORDS;
OPEN+CHORDS and OPENING stay in its table. The way on: CHORDS goes further if test 2 says HELPS, or if it is above
+1 there with the two tests pooled saying HELPS.

  python kt_x77.py fit                 weights on F, the bundle -> cache/x77_bundle.npz, its SHA-256
  python kt_x77.py producer            test 1 -> x77_producer_results.md
  python kt_x77.py check               on the owner's Mac: what `own` still needs, reading no music
  python kt_x77.py own [--limit N]     on the owner's Mac: chords of each song -> OWN/x77/chords.tsv (resumes)
  python kt_x77.py own-tables          on the owner's Mac -> x77_own_library_results.md (totals only)
  python kt_x77.py selftest
The bundle is looked for at $KT_X77_BUNDLE, then OWN/x77/x77_bundle.npz, then the cache.
"""
import os, sys, csv, json, hashlib, time
import numpy as np
import kt_x74 as A, kt_x75 as D, kt_x76 as Q
HERE = A.HERE; lsm = A.lsm; BUNDLE = "d4cc60dda1c2558c71356695f9f94d324f135df30cbca263db44dc0940aee236"; ARMS = {"OPEN+CHORDS": (1, 1), "CHORDS": (0, 1), "OPENING": (1, 0)}; MINOR = (np.arange(24) >= 12).astype(float); CUT = 0.71

def design(whole, first, chords, arm):
    """(n, 24, f): the shipped file's probabilities, the opening's, the chord reader's log-probabilities, minor."""
    o, c = ARMS[arm]; X = [np.log(whole + 1e-9)] + [np.log(first + 1e-6)] * o + [chords] * c + [np.broadcast_to(MINOR, whole.shape)]; return np.stack(X, 2)
def own_dir():
    import kt_x30 as X30
    d = os.path.join(X30.own(), "x77"); os.makedirs(d, exist_ok=True); return d
def bundle():
    ps = [os.environ.get("KT_X77_BUNDLE")]
    try: ps.append(os.path.join(own_dir(), "x77_bundle.npz"))
    except Exception: pass
    try: ps.append(A.cache("x77_bundle.npz"))
    except Exception: pass
    for p in ps:
        if p and os.path.exists(p):
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            if BUNDLE and h != BUNDLE: sys.exit(f"{p}: not the frozen file ({h[:12]})")
            return dict(np.load(p, allow_pickle=False))
    sys.exit("x77_bundle.npz is not there: put it in OWN/x77 or name it in KT_X77_BUNDLE")
_M = {}
def chords(L148):
    """X76's H and O on one song's spectrogram -> (24,) log-probabilities: kt_x76._one, from the bundle."""
    import torch, kt_cnn as C
    if not _M:
        B = bundle(); torch.set_num_threads(1)
        for k, m in (("H", Q.Hnet(False)), ("O", Q.Onet())): m.load_state_dict({q[2:]: torch.from_numpy(np.array(v)) for q, v in B.items() if q.startswith(k + "/")}); m.eval(); _M[k] = m
    L = C.crop(np.asarray(L148, np.float32))
    with torch.no_grad():
        P = torch.cat([torch.softmax(_M["H"](torch.from_numpy(L[a:a + 600].copy())[None, None])[0], -1) for a in range(0, len(L), 600) if len(L[a:a + 600]) >= 16 or a == 0])
        cut = [P[a:a + 150] for a in range(0, max(len(P) - 37, 1), 150)]; return lsm(np.sum([torch.log_softmax(_M["O"](w[None]), -1)[0].numpy() * len(w) for w in cut], 0) / sum(len(w) for w in cut))
def main_fit():
    import torch, kt_x35 as X35, kt_x63 as K63
    F = X35.have(); v2 = K63.fmakv2(); y = np.array([v2[str(s["id"])] for s in F]); Z = np.load(A.cache("x75_first.npz")); R = np.load(A.cache("x76_F.npz"))["R"][:, 0]; out = {}
    for arm in ARMS: out["w/" + arm] = A.fit(design(Z["whole"], Z["first"], R, arm), y); print(arm, np.round(out["w/" + arm], 4))
    for k in "HO": out.update({f"{k}/{q}": v.numpy() for q, v in torch.load(A.cache(f"x76_{k}.pt")).items()})
    np.savez(A.cache("x77_bundle.npz"), **out); print("sha256", hashlib.sha256(open(A.cache("x77_bundle.npz"), "rb").read()).hexdigest())

def table(y, whole, first, ch, W, ap=None, measure="OPEN+CHORDS"):
    """-> lines, {arm: (difference, low, high)}."""
    import kt_x70 as K70
    n = len(y); a0 = whole.argmax(1); own = a0 == y; t0 = whole.max(1); k = int((t0 >= CUT).sum()); pc = lambda v: f"{100 * np.mean(v):.1f}"; f = lambda m: f"{m[0]:+.1f} ({m[1]:+.1f} to {m[2]:+.1f})"; res = {}
    L = [f"{n} songs; {k} of them ({100 * k / n:.1f} percent) are shown a key by X70's cut-off, and each row shows as many." + (f" Apple's keys are right on {pc(ap == y)} percent." if ap is not None else ""), "", "| reading | right on every song | minus the shipped file | word | a fifth away | of the keys shown, right | minus the shipped file's keys shown |" + (" minus Apple, every song |" if ap is not None else ""), "|---|---:|---|---|---:|---:|---|" + ("---|" if ap is not None else "")]
    m0 = D.surest(t0, k); L.append(f"| the shipped file | {pc(own)} | | | {pc(K70.fifth(a0, y))} | {pc(own[m0])} | |" + (f" {f(A.boot(own.astype(float) - (ap == y)))} |" if ap is not None else ""))
    def shown(ok, s): rng = np.random.default_rng(A.SEED); g = lambda J: ok[J][D.surest(s[J], k)].mean() - own[J][D.surest(t0[J], k)].mean(); d = [g(rng.integers(0, n, n)) for _ in range(4000)]; return ok[D.surest(s, k)].mean(), (100 * g(np.arange(n)), 100 * np.percentile(d, 2.5), 100 * np.percentile(d, 97.5))
    for arm in ARMS:
        z = lsm(design(whole, first, ch, arm) @ W["w/" + arm]); a = z.argmax(1); ok = a == y; res[arm] = r = A.boot(ok.astype(float) - own); word = "HELPS" if r[1] > 0 else "HARMS" if r[2] < 0 else "NOT SHOWN"; s, d = shown(ok, z.max(1))
        L.append(f"| {arm}{' (the measure)' if arm == measure else ''} | {pc(ok)} | {f(r)} | {word} | {pc(K70.fifth(a, y))} | {100 * s:.1f} | {f(d)} |" + (f" {f(A.boot(ok.astype(float) - (ap == y)))} |" if ap is not None else ""))
    s, d = shown(own, D.facts(whole, first) @ np.array(D.WEIGHTS)); L += [f"| the shipped file's keys, chosen by X75's score | {pc(own)} | | | {pc(K70.fifth(a0, y))} | {100 * s:.1f} | {f(d)} |" + (" |" if ap is not None else ""), ""]; return L, res
def _track(i):
    import kt_x38 as X38
    s = D._first(X38.feat(i)); return s[1], s[0], chords(np.load(X38.feat(i))["L"])
def main_producer():
    from multiprocessing import Pool
    import kt_x38 as X38
    T = X38.tracks(); y = np.array([t["key"] for t in T])
    with Pool(4) as pool: R = pool.map(_track, [t["id"] for t in T], chunksize=4)
    L, r = table(y, *(np.array([q[j] for q in R]) for j in range(3)), bundle()); L = ["# Key trial X77, test 1: the producer's 265 tracks (written by kt_x77.py producer)", "", "Weights frozen on F; nothing fitted here.", ""] + L
    open(os.path.join(HERE, "x77_producer_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

def own_songs():
    import kt_x30 as X30, kt_x63 as K63
    own = X30.own(); rd = lambda p: csv.DictReader(open(p), delimiter="\t"); vec = lambda r: [float(r[f"p{k}"]) for k in range(24)]
    return X30, {r["song"]: vec(r) for r in rd(os.path.join(own, "deckie.tsv"))}, {r["song"]: r["apple"] for r in rd(os.path.join(own, "apple.tsv"))}, json.load(open(os.path.join(own, "style.json"))), {r["song"]: vec(r) for r in rd(os.path.join(K63.own_dir(), "pieces.tsv")) if int(r["piece"]) == 0}
def main_check():
    ok = True
    def say(name, f):
        nonlocal ok
        try: v = f(); print("ok      ", name, "" if v is None else v)
        except (Exception, SystemExit) as e: ok = False; print("MISSING ", name, f"({type(e).__name__}: {str(e)[:120]})")
    say("torch, soundfile, soxr", lambda: [__import__(m) for m in ("torch", "soundfile", "soxr")] and None); say("the frozen file", lambda: len(bundle()))
    say("X30's and X63's private sheets", lambda: f"{len(own_songs()[1])} songs read, {len(own_songs()[4])} openings")
    def drive():
        import kt_x30 as X30
        ps = X30.located(); n = sum(os.path.exists(p) for p in ps.values())
        if not ps or n < len(ps): raise RuntimeError(f"{n} of {len(ps)} songs reachable; connect the music drive")
        return f"{n} songs reachable"
    say("the music", drive); print("ready: python kt_x77.py own" if ok else "not ready"); return ok
def main_own(limit):
    import kt_x30 as X30, kt_extract as E
    p = os.path.join(own_dir(), "chords.tsv"); bundle(); done = {r["song"] for r in csv.DictReader(open(p), delimiter="\t")} if os.path.exists(p) else set(); want = {s[0] for s in X30.scored_songs()}; todo = [(s, q) for s, q in X30.located().items() if s in want and s not in done][:limit]; bad = 0; t0 = time.time(); new = not os.path.exists(p)
    with open(p, "a", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        if new: w.writerow(["song"] + [f"p{k}" for k in range(24)])
        for n, (s, q) in enumerate(todo, 1):
            try: v = chords(E.logspec(np.asarray(X30.decode44(q)[0], np.float32)))
            except Exception as e: bad += 1; print("not read:", type(e).__name__, flush=True); continue
            w.writerow([s] + [f"{x:.5f}" for x in v]); fh.flush()
            if n % 25 == 0: print(f"{n}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    print(f"{len(todo) - bad} songs read this run, {bad} not read")
def main_own_tables():
    X30, deckie, apple, style, first = own_songs(); ch = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in csv.DictReader(open(os.path.join(own_dir(), "chords.tsv")), delimiter="\t")}; W = bundle(); word = None
    every = [(s[0], s[4], s[5]) for s in X30.scored_songs()]; songs = [s for s in every if s[0] in first and s[0] in ch]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}; L = ["# Key trial X77, test 2: the owner's library (written by kt_x77.py own-tables on the owner's Mac; totals only)", "", f"Weights frozen on F; nothing fitted here. {len(every) - len(songs)} of {len(every)} songs have no opening or chord reading and are left out.", ""]
    for title, sel in (("A. All the strict full-key songs (the measure)", songs), ("B. The songs with a label other than Hooktheory's", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        kept = [i for i, _, _ in sel if i in deckie and X30.key_of_name(apple.get(i)) is not None and i in style]; T = X30.table_data(sel, deckie, apple, style); full = T["kind"] == "key"; assert len(kept) == len(T["y"]); ids = [i for i, m in zip(kept, full) if m]
        t, r = table(T["y"][full], T["P"]["shipped"][full], np.array([first[i] for i in ids]), np.array([ch[i] for i in ids]), W, T["apple"][full], "CHORDS"); L += [f"## {title}", ""] + t; word = word or r["CHORDS"]
    L.append(f"**Verdict by the plan: {'HELPS' if word[1] > 0 else 'HARMS' if word[2] < 0 else 'NOT SHOWN'}** (table A, CHORDS).")
    open(os.path.join(HERE, "x77_own_library_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    rng = np.random.default_rng(3); n = 260; y = rng.integers(0, 24, n)
    def reader(q): P = rng.dirichlet(np.ones(24) * 0.3, n); hit = rng.random(n) < q; P[np.arange(n), np.where(hit, y, (y + 7) % 12 + 12 * (y // 12))] += 3 * rng.random(n); return P / P.sum(1, keepdims=True)
    w, f, c = reader(0.66), reader(0.62), np.log(reader(0.6)); W = {"w/OPEN+CHORDS": np.array([0.5, 0.5, 0.5, 0]), "w/CHORDS": np.array([0.7, 0.5, 0]), "w/OPENING": np.array([0.7, 0.5, 0])}; L, r = table(y, w, f, c, W, y.copy()); print("\n".join(L)); assert r["OPEN+CHORDS"][0] > 0 and len({x.count("|") for x in L if x.startswith("|")}) == 1
    try: import kt; p = os.path.join(kt.CACHE, "x77_bundle.npz")
    except Exception: p = ""
    if os.path.exists(p):
        q = A.paths("F")[:3]; R = np.load(A.cache("x76_F.npz"))["R"][:3, 0]; assert np.allclose(np.array([chords(np.load(x)["L"]) for x in q]), R, atol=1e-4); print("the frozen file gives X76's answers")
    print("selftest passes")
if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]
    {"fit": main_fit, "producer": main_producer, "check": main_check, "own": lambda: main_own(int(a[a.index("--limit") + 1]) if "--limit" in a else None), "own-tables": main_own_tables, "selftest": selftest}[a[0]]()
