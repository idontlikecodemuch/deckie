#!/usr/bin/env python3
"""Key trial X35 (Dec 6, 2026): does a library's own share of minor, estimated with no labels, make Deckie right more
often? The plan, fixed here and committed before any of these songs was read. Evaluation only: nothing that ships is
changed, no model is trained, and nothing fetched is committed.
(The plan was first committed as kt_x33.py, commit f5648e6, before any song was read; it is renumbered X35 here and
the trial it follows is named X34 as in main. Nothing else is changed. By then spectrograms were being made; no
reader had read one.)

WHERE IT COMES FROM. Key trial X34 reported, marked as designed after a look, that estimating a set's share of minor
from the reader's own answers lifted E2 from 65.2 to 66.2 pooled and from 80.6 to 82.9 on GiantSteps+, and lowered it
on GTZAN (68.1 to 67.5). All four sets had been looked at with that rule, so it was a lead. This trial confirms or
drops it on songs that no reader, rule or trial here has ever read.

THE SONGS (F). FMAK's labelled songs (Zenodo 10719860, `fma_keys_metadata.csv`, the labels as published) that
(a) are not in the Free Music Archive's shippable list (`fma/usable.json` of kt_fetch.py lists), so were never
training, validation or teacher-labelled audio, (b) are by an artist with no track in that list, so no artist is
shared with anything a reader learned from, and (c) are at most ten minutes long by the archive's table. 4,715 songs
before (c), 51 percent labelled major. Their recordings carry non-commercial, share-alike or no-derivatives licences:
they are read for this evaluation only, the audio is deleted as soon as its spectrogram is made, and only each song's
id, label, style and the readers' probabilities are committed. A song that cannot be fetched or decoded is left out
and counted.

THE READERS, unchanged from X34, each read once over the whole song as the app reads: S, the published file with its
pinned lean and temperature; E2, X34's four round-2 students together with X34's lean and temperature. Nothing about
either is fitted on F.

THE RULE, as X34's `em_prior`, no setting: within one library, every song's 24 probabilities are reweighted by
(the library's share of each mode) / (the share the reader was leaned to, x4_lean.json: 55.2 percent minor) and
renormalised; the library's share of minor is the mean, over its songs, of the reweighted probability of minor;
repeated 1,000 times from the leaned share. The song's key is the likeliest after reweighting.

THE LIBRARIES. A song's style is the top-level genre of the first genre the archive lists for it.
  B (the primary): each style with at least 100 songs is one library; the songs of the other styles are not in B.
  A: all of F as one library.
  D: B's libraries cut into smaller ones of 20, 50 and 200 songs (each style's songs shuffled once with seed 20261206
     and cut in order; a last piece shorter than half the size joins the piece before it).

WHAT COUNTS. Exact key (home note and mode) on every song, with the rule minus without, paired bootstrap over songs
(10,000 draws, seed 20261206).
  CONFIRMED if, for S on B, the 95 percent interval is wholly above zero; HARMFUL if wholly below; otherwise NOT SHOWN.
  The same for E2 is reported beside it and does not decide.
  Reported and not deciding: A; D by size; every library of B with its labelled and its estimated share of minor;
  major-labelled and minor-labelled songs apart; keys shown at 0.5 and their share right; and each reader's exact
  score on all of F with a Wilson interval, the first measure of Deckie on these styles.
EXPECTED, written beforehand: a gain of one to three points on B, most of it in the styles that are mostly major
(rock, folk), little in electronic; and exact on all of F below 80 percent with or without the rule.

  python kt_x35.py fetch --jobs 5     the songs, one at a time: fetched, turned into a spectrogram, deleted
  python kt_x35.py read --jobs 5      S and the four round-2 students on F -> $CACHE/x35_read.npz
  python kt_x35.py tables             -> x35_library_share_results.md, x35_clips_fmak.tsv"""
import os, sys, csv, io, json, re, time, zlib, zipfile, collections, hashlib, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt, kt_x34 as X

CACHE = kt.CACHE; FEAT = os.path.join(CACHE, "x35")
RESULTS = os.path.join(kt.HERE, "x35_library_share_results.md"); SHEET = os.path.join(kt.HERE, "x35_clips_fmak.tsv")
SEED = 20261206; LONGEST = 600.0; SMALLEST = 100; SIZES = (20, 50, 200)

def songs():
    """F, in the label table's order: id, key 0..23, label, artist, style, zip member's number."""
    import kt_fetch as KF
    D = KF.D; fma = json.load(open(os.path.join(D, "fma", "usable.json")))
    z = zipfile.ZipFile(os.path.join(D, "fmameta", "fma_metadata.zip"))
    g = {r["genre_id"]: r for r in csv.DictReader(io.TextIOWrapper(z.open("fma_metadata/genres.csv"), encoding="utf-8"))}
    r = csv.reader(io.TextIOWrapper(z.open("fma_metadata/tracks.csv"), encoding="utf-8"))
    h0 = next(r); h1 = next(r); next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}; T = {row[0]: row for row in r}
    art = {v["artist"] for v in fma.values()}; out = []; why = collections.Counter()
    for x in csv.DictReader(open(os.path.join(D, "fmak", "fma_keys_metadata.csv"))):
        i = x["track_id"]; row = T.get(i)
        if row is None: why["not in the archive's table"] += 1; continue
        if i in fma: why["shippable (training, validation or teacher-labelled)"] += 1; continue
        if row[ix["artist.name"]] in art: why["artist with a shippable track"] += 1; continue
        if float(row[ix["track.duration"]] or 0) > LONGEST: why["longer than ten minutes"] += 1; continue
        note, mode = x["key_and_mode"].split(); k = kt.key_of(f"{note} {mode.lower()}")
        if k is None: why["label not a plain key"] += 1; continue
        first = json.loads(row[ix["track.genres"]] or "[]"); style = g[g[str(first[0])]["top_level"]]["title"] if first and str(first[0]) in g else "none"
        out.append({"id": i, "y": k, "label": kt.key_name(k), "artist": row[ix["artist.name"]], "style": style})
    return out, why

def feat(i): return os.path.join(FEAT, i + ".npz")

# ------------------------------------------------------------------------------------------------ fetching
_Z = {}
def _one(job):
    part, member, tid = job
    if os.path.exists(feat(tid)): return tid, None
    import kt_fetch as KF, key_parity as KP, kt_extract as KE
    tmp = os.path.join(FEAT, f"{tid}.{os.getpid()}.mp3")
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
        open(tmp, "wb").write(b); y, _ = KP.load44(tmp)
        np.savez_compressed(feat(tid) + ".tmp.npz", L=KE.logspec(y).astype(np.float16), dur=np.float32(len(y) / 44100)); os.replace(feat(tid) + ".tmp.npz", feat(tid))
        return tid, None
    except Exception as ex: return tid, str(ex)[:60]
    finally:
        if os.path.exists(tmp): os.remove(tmp)

def main_fetch(jobs):
    from multiprocessing import Pool
    import kt_fetch as KF
    os.makedirs(FEAT, exist_ok=True); S, why = songs(); want = {s["id"] for s in S}; todo = []
    print(f"F: {len(S)} songs; left out {dict(why)}; styles {collections.Counter(s['style'] for s in S).most_common()}", flush=True)
    for part in KF.FMAK_PARTS:
        z = KF.Z(KF.ZEN.format(10719860, part + ".zip"))
        for n in z.members:
            m = re.match(r".*/0*(\d+)\.mp3$", n)
            if m and m.group(1) in want: todo.append((part, n, m.group(1)))
    print(f"in the archives: {len(todo)}", flush=True); bad = []; t0 = time.time()
    with Pool(jobs) as pool:
        for k, (tid, err) in enumerate(pool.imap_unordered(_one, todo), 1):
            if err: bad.append((tid, err))
            if k % 250 == 0: print(f"  {k}/{len(todo)} {time.time() - t0:.0f}s, not read {len(bad)}", flush=True)
    print(f"read {len(todo) - len(bad)}, not read {len(bad)} {dict(collections.Counter(e for _, e in bad).most_common(4))}")

# ------------------------------------------------------------------------------------------------ reading
def have():
    """the songs with a spectrogram the readers can read. Added after the plan: a song shorter than the reader's shortest
    stretch (kt_x4.SHORTEST frames; one broken file of one frame) gets no answer from the shipped reader and is left out."""
    import kt_x4 as X4
    return [s for s in songs()[0] if os.path.exists(feat(s["id"])) and np.load(feat(s["id"]))["L"].shape[0] >= X4.SHORTEST]

def _read(tag):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x10 as X10
    torch.set_num_threads(1)
    flat = X10.published()[0] if tag == "S" else X4.folded(X.load_model(2, tag))
    out = np.array([X.lsm(X4.shipped_scores(C.crop(np.load(feat(s["id"]))["L"].astype(np.float32)), flat)) for s in have()])
    return tag, out, hashlib.sha256(flat.astype("<f2").tobytes()).hexdigest()

def main_read(jobs):
    from multiprocessing import Pool
    sha = json.load(open(os.path.join(CACHE, "x34_sha.json"))); res = {"ids": np.array([s["id"] for s in have()])}
    with Pool(jobs) as pool:
        for tag, out, h in pool.imap_unordered(_read, ("S",) + X.ORDER):
            assert h == sha["S" if tag == "S" else f"r2_{tag}"], tag; res[tag] = out; print(tag, "read", out.shape, flush=True)
    np.savez_compressed(os.path.join(CACHE, "x35_read.npz"), **res)

# ------------------------------------------------------------------------------------------------ tables
def readers():
    """S and E2 on F, each with X34's lean and temperature (nothing fitted here)."""
    import kt_x4 as X4, kt_x10 as X10
    R = np.load(os.path.join(CACHE, "x35_read.npz")); R32 = np.load(os.path.join(CACHE, "x34_read.npz")); _, yv = X.validation(); w = X4.lean_weights(yv, X.share())
    _, lean_s, T_s = X10.published(); a = R["S"].copy(); a[:, 12:] += lean_s; P = {"S": X.softmax(a / T_s)}
    lean = X.lean_of(2); v = X.lsm(np.mean([R32[f"r2_{s}/va"] for s in X.ORDER], axis=0)); v[:, 12:] += lean; T = X4.temperature(v, yv, w)
    a = X.lsm(np.mean([R[s] for s in X.ORDER], axis=0)); a[:, 12:] += lean; P["E2"] = X.softmax(a / T)
    return [str(i) for i in R["ids"]], P, {"S": (lean_s, T_s), "E2": (lean, T)}

def pieces(idx, size, rng):
    idx = idx[rng.permutation(len(idx))]; cut = [idx[i:i + size] for i in range(0, len(idx), size)]
    if len(cut) > 1 and len(cut[-1]) < size / 2: cut[-2] = np.concatenate([cut[-2], cut[-1]]); cut.pop()
    return cut

def ruled(P, libs):
    """the probabilities after the rule, each library on its own; and each library's estimated share of minor."""
    Q = P.copy(); est = []
    for idx in libs: Q[idx], t = X.em_prior(P[idx], X.share()); est.append(t)
    return Q, est

def main_tables():
    ids, P, notes = readers(); S = {s["id"]: s for s in songs()[0]}; S = [S[i] for i in ids]; y = np.array([s["y"] for s in S]); n = len(y)
    style = np.array([s["style"] for s in S]); cnt = collections.Counter(style); big = [g for g, c in cnt.most_common() if c >= SMALLEST]
    libB = [np.where(style == g)[0] for g in big]; inB = np.concatenate(libB); lines = []; say = lines.append
    def pct(a): return 100 * float(np.mean(a))
    def ci(a, b): d, lo, hi = X.boot(a, b, SEED); return f"{d:+.1f} ({lo:+.1f} to {hi:+.1f})"
    say("# Key trial X35: results (written by kt_x35.py tables)\n")
    say(f"Songs read: {n} (F). Styles with at least {SMALLEST} songs (the libraries of B): {', '.join(f'{g} {cnt[g]}' for g in big)}; "
        f"in B {len(inB)} songs; other styles {n - len(inB)}. Labelled minor: {pct(y >= 12):.1f} percent of F.")
    say("Readers: " + "; ".join(f"{k} lean {v[0]:.4f}, temperature {v[1]:.4f}" for k, v in notes.items()) + ". The share each was leaned to: " + f"{100 * X.share():.1f} percent minor.\n")
    verdict = {}
    for name in ("S", "E2"):
        p = P[name]; top = p.argmax(1); ok = top == y; QB, estB = ruled(p, libB); okB = QB.argmax(1) == y; QA, estA = ruled(p, [np.arange(n)]); okA = QA.argmax(1) == y
        lo, hi = X.wilson(int(ok.sum()), n)
        say(f"## {name}\n")
        say(f"Exact on all of F, no rule: **{pct(ok):.1f}** ({lo:.1f} to {hi:.1f}); home note {pct(top % 12 == y % 12):.1f}; "
            f"major-labelled {pct(ok[y < 12]):.1f}, minor-labelled {pct(ok[y >= 12]):.1f}. A key shown (0.5) on {pct(p.max(1) >= 0.5):.1f} percent, right on {pct(ok[p.max(1) >= 0.5]):.1f}.\n")
        say("| library | songs | labelled minor, % | estimated minor, % | exact, no rule | exact, with the rule | with minus without (95 %) |\n|---|---:|---:|---:|---:|---:|---|")
        for g, idx, t in zip(big, libB, estB): say(f"| {g} | {len(idx)} | {pct(y[idx] >= 12):.1f} | {100 * t:.1f} | {pct(ok[idx]):.1f} | {pct(okB[idx]):.1f} | {ci(okB[idx], ok[idx])} |")
        d, lo, hi = X.boot(okB[inB], ok[inB], SEED); verdict[name] = "CONFIRMED" if lo > 0 else "HARMFUL" if hi < 0 else "NOT SHOWN"
        say(f"| **B, every library above (the primary)** | {len(inB)} | {pct(y[inB] >= 12):.1f} | | {pct(ok[inB]):.1f} | {pct(okB[inB]):.1f} | **{d:+.1f} ({lo:+.1f} to {hi:+.1f}): {verdict[name]}** |")
        say(f"| A, all of F as one library | {n} | {pct(y >= 12):.1f} | {100 * estA[0]:.1f} | {pct(ok):.1f} | {pct(okA):.1f} | {ci(okA, ok)} |")
        for size in SIZES:
            rng = np.random.default_rng(SEED); libs = [c for idx in libB for c in pieces(idx, size, rng)]; QD, _ = ruled(p, libs); okD = QD.argmax(1) == y
            say(f"| D, B cut into libraries of {size} ({len(libs)} libraries) | {len(inB)} | | | {pct(ok[inB]):.1f} | {pct(okD[inB]):.1f} | {ci(okD[inB], ok[inB])} |")
        mj = inB[y[inB] < 12]; mn = inB[y[inB] >= 12]; sh0 = p[inB].max(1) >= 0.5; sh1 = QB[inB].max(1) >= 0.5
        say(f"\nOn B: major-labelled {pct(ok[mj]):.1f} to {pct(okB[mj]):.1f}, minor-labelled {pct(ok[mn]):.1f} to {pct(okB[mn]):.1f}; the rule changes the key of {pct(QB[inB].argmax(1) != top[inB]):.1f} percent of songs. "
            f"A key shown (0.5): without, on {pct(sh0):.1f} percent, right on {pct(ok[inB][sh0]):.1f}; with, on {pct(sh1):.1f} percent, right on {pct(okB[inB][sh1]):.1f}.\n")
    say(f"## The verdict, by the plan\n\nS on B: **{verdict['S']}**. E2 on B (reported, not deciding): {verdict['E2']}.")
    open(RESULTS, "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
    with open(SHEET, "w") as f:
        f.write("id\tlabel\tstyle\treader\t" + "\t".join(kt.key_name(k) for k in range(24)) + "\n")
        for name in ("S", "E2"):
            for s, p in zip(S, P[name]): f.write(f"{s['id']}\t{s['label']}\t{s['style']}\t{name}\t" + "\t".join(f"{v:.4f}" for v in p) + "\n")

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["fetch"]: main_fetch(n("--jobs", 5))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 5))
    elif a[1:2] == ["tables"]: main_tables()
    elif a[1:2] == ["songs"]: S, why = songs(); print(len(S), dict(why), collections.Counter(s["style"] for s in S).most_common())
    else: sys.exit(__doc__)
