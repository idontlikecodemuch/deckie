#!/usr/bin/env python3
"""Key trial X10: the learned key model taught again by the shipped model itself, on all the open audio we may use.

  python kt_x10.py fetch [--jobs 4]       label tables and training audio under $DECKIE_KT_DATA (fsl, fmak, wtc, fma),
                                          the loops without a human key (fslu) and the published model file
  python kt_x10.py feats [--jobs 4]       spectrograms of the loops without a human key and of the three outside sets
  python kt_x10.py teacher [--jobs 4]     the published model reads every open recording at twelve pitch shifts
                                          -> $CACHE/x10_teacher.npz
  python kt_x10.py train <recipe> <seed> [--threads 4]    recipe "shipped" (kt_x4.py cnn mix) or "student" (below)
                                          -> $CACHE/x10_<recipe>_<seed>.pt and .npz
  python kt_x10.py read                   every model read as shipped on the validation recordings and the three
                                          outside sets -> x10_clips_mtg.tsv, x10_clips_gsplus.tsv, x10_clips_gs.tsv
  python kt_x10.py tables                 every table, from the sheets alone -> x10_core_model_results.md
  python kt_x10.py export student 400     the candidate's file as LearnedKey.swift loads it (not committed)

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels and the readers' 24 probabilities.

FIXED BEFORE ANY TEST SCORE WAS LOOKED AT (Dec 4, 2026). Nothing below is fitted, tuned or chosen on the three
outside sets (MTG, GiantSteps+, GiantSteps Key). Settings come from the shipped recipe or from a stated principle;
the stopping pass and the temperature come from the shipped recipe's validation recordings, as in letter X4.

WHY THIS. Letter X4 found every version of the model lands at about 61.5 exact on MTG whatever its labels: human
only, the untrained reader's labels only, or both. Two limits stand out. The labels beyond the 1,129 human ones come
from the untrained reader, which is right on about 65 percent of the keys it shows on MTG, weakest on the mode; and
only 2,000 of the open recordings were used, for CPU time. A better labeller now exists, the shipped model, and it is
better still read at twelve pitch shifts (about a point, letter X4). Teaching a fresh model on a better labeller's
soft answers over far more audio ("self-training", Xie et al., CVPR 2020, "noisy student") is the standard way to
turn a better reader that is too slow to ship into one that is not. The student keeps the shipped model's exact
shape, so LearnedKey.swift runs it unchanged, at the same size (471,196 bytes) and speed. Ideas tested elsewhere
are not repeated: rules that withhold a key (X6), averaging trainings at reading time (X7), music made by rule (X8),
more test songs (X9). Checked first and dropped: keys written by the loops' own makers in Freesound names and tags
(only 124 new loops, 75 percent agreement with the annotators where both exist).

THE TEACHER. The published file deckie-key-2b4fe8fa.f16 (SHA-256 checked), read as kt_x4.shipped_scores reads it,
at each pitch shift of kt_cnn.TTA (-4 to +7 semitones, twelve readings), the answers turned back to the clip's own
pitch and their log-probabilities averaged (kt_cnn.predict's way), then the pinned lean added and the pinned
temperature applied: its own calibrated probabilities.

THE OPEN RECORDINGS IT LABELS. Every recording we may train on that has no human key:
  * the Free Music Archive's thirty-second clips of the 8,352 tracks under CC BY, CC0 or public domain (as letter X4:
    licence titles of the Attribution family with no NonCommercial, ShareAlike or NoDerivatives term, "CC0 1.0
    Universal", "Public Domain", "Public Domain Mark 1.0"; "Public Domain / Sound Recording Common Law Protection" left
    out);
  * the Freesound Loop Dataset's loops under CC0 1.0 or CC BY 3.0 that are not among the human-labelled loops, read as
    letter X3 reads a loop (repeated to at least 24 s; shorter than 0.75 s left out).
  Left out: any FMAK song (they are human-labelled), any recording by a validation uploader or artist (the shipped
  recipe's validation recordings, group % 5 == 0, stay unseen), and any recording whose teacher answer is not a key
  (its top probability under 0.5, the shipped rule for showing a key). A used recording's target is the teacher's 24
  probabilities, not one key.

THE STUDENT ("student" recipe). kt_cnn.Net, unchanged, from new random numbers. The shipped recipe's human-labelled
  training recordings (unchanged, one-hot targets) and the teacher-labelled open recordings (soft targets). Every
  batch of 32 holds h human-labelled recordings, h = round(32 * H / (H + 2000)) with H the human-labelled training
  count, so the human labels keep the share and the exposure they have in the shipped recipe; the rest of the batch
  is teacher-labelled. Total steps: the shipped recipe's (120 passes of ceil((H + 2000) / 32) steps), so the cost of
  training is the same; one "pass" below means that many steps. The same snippets, pitch shifts, optimiser, learning
  rate schedule, loss (cross-entropy against the target), validation every 4 passes on the shipped recipe's
  validation recordings and stopping rule (the best validation exact from pass 40 on). Lean: THE LEAN (x4_lean.json)
  against the student's training mix as its batches hold it (h/32 times the human share of minor plus the rest times
  the teacher targets' mean minor mass). Temperature: fitted as kt_x4.main_export fits it, on the validation
  recordings read as shipped. Exported as kt_x4.folded does (16-bit numbers), read once, as shipped.

THE CANDIDATE, named here: the student recipe with seed 400 (torch.manual_seed(400), numpy default_rng(0) for the
  order, snippets and shifts), as the shipped recipe's seeds. It is the one model scored against the shipped one.

HOW MUCH ONE TRAINING RUN VARIES. Both recipes trained three times, every run read as shipped:
  shipped recipe R0 (seeds as shipped: kt_x4.py cnn mix unchanged), R1, R2 (torch.manual_seed and the training
  default_rng both 1, then 2; the 2,000 pseudo-labelled clips drawn with default_rng(0) as kt_x4 draws them);
  student recipe C0 (the candidate), C1, C2 (seeds 1, then 2).
  The spread of R0 to R2 and of C0 to C2 is reported on every measure. Nothing is chosen among them.

THE CHECK BEFORE THE COMPARISON. R0 read as shipped must land within 1.0 point of the published file on MTG on each
  of: every song given a key, exact; shown keys right; a key shown, percent of songs. If not, the set-up is not the
  shipped one, and the candidate is compared with R0 to R2 as well as with the file, and the report says so.

THE MEASURES, on the three outside sets (MTG: the 1,270 clips with a plain label and an Apple reading; GiantSteps+:
  the 468 single-key clips, modal names by their third; GiantSteps Key: the 604 with a plain label), for the published
  file S and the candidate C0, both at the shipped threshold 0.5:
  * a key shown, percent of songs; shown keys right; home note only and those right; not sure; wrong keys shown per
    100 songs;
  * every song given a key: exact, major-labelled, minor-labelled; the mode right when the home note is right;
  * shown keys right at S's share of songs shown (C0's most confident songs);
  * C0 against S on every song given a key: the clips only one has right and the exact sign test.
  Against Apple (MTG only), kt_x5.py's paired comparison unchanged: on the clips where C0 shows a key at 0.5, C0's
  share right minus Apple's on those same clips, the paired bootstrap's 95 percent interval (10,000 draws, seed
  20261204) and the exact sign test; the same for S, beside it.

WHAT COUNTS AS BETTER, fixed here.
  Better: letter X4's replacement rule against S: at S's share of songs shown on each set, C0's most confident songs
    are right more often than S's shown keys on MTG and on at least one of the other two sets, and not more than a
    point worse on the third; and C0 shows no more wrong keys per 100 songs than S on MTG (a missing key is better
    than a wrong one).
  Beyond wobble: on MTG, C0's gain at S's share shown is larger than the largest gap on that measure between any two
    of R0, R1, R2.
  Ahead of Apple: kt_x5's rule, the difference above zero and its interval excluding zero.
  MTG is the set looked at in letters X4 and X5 and by other trials since; a gain here needs clips not yet read to be
  confirmed."""
import os, sys, json, re, io, csv, ast, time, zipfile, hashlib, collections, warnings
warnings.filterwarnings("ignore")
import numpy as np
import kt

DATA, CACHE = kt.DATA, kt.CACHE
MODEL_FILE = "deckie-key-2b4fe8fa.f16"
MODEL_SHA256 = "2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d"
FMA_LARGE = "https://os.unil.cloud.switch.ch/fma/fma_large.zip"
FMA_META = "https://os.unil.cloud.switch.ch/fma/fma_metadata.zip"
ZEN = "https://zenodo.org/api/records/{}/files/{}/content"
FSL10K = ZEN.format(3967852, "FSL10K.zip")
FMAK_ZIPS = ["000-019", "020-039", "040-049", "050-059", "060-069", "070-079", "080-089", "090-099", "100-109", "110-124"]
WTC = "bach-well-tempered-clavier-book-1"
SEEDS = {"400": (400, 0), "1": (1, 1), "2": (2, 2)}     # name -> torch seed, numpy seed for training

# ------------------------------------------------------------------------------------------------ fetch
def open_licence(title):
    """letter X4's rule on the Free Music Archive's licence title -> 'CC BY', 'CC0', 'PD' or None."""
    t = title.strip()
    if t == "CC0 1.0 Universal": return "CC0"
    if t in ("Public Domain", "Public Domain Mark 1.0"): return "PD"
    if "Attribution" in t and not re.search(r"(?i)non.?commercial|share|deriv", t): return "CC BY"
    return None

def fma_tracks():
    """track id -> licence title, licence, artist, genre_top, top-level genres; from tracks.csv and genres.csv."""
    z = zipfile.ZipFile(os.path.join(DATA, "fmameta", "fma_metadata.zip"))
    g = {r["genre_id"]: r for r in csv.DictReader(io.TextIOWrapper(z.open("fma_metadata/genres.csv"), encoding="utf-8"))}
    top = {k: g[v["top_level"]]["title"] for k, v in g.items()}
    r = csv.reader(io.TextIOWrapper(z.open("fma_metadata/tracks.csv"), encoding="utf-8"))
    h0, h1, _ = next(r), next(r), next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}
    out = {}
    for row in r:
        t = row[ix["track.license"]]
        out[str(int(row[0]))] = {"title": t, "licence": open_licence(t), "artist": row[ix["artist.name"]], "genre": row[ix["track.genre_top"]],
                                 "tops": sorted({top[str(x)] for x in ast.literal_eval(row[ix["track.genres_all"]] or "[]")})}
    return out

def _pull(job):
    """one member of a remote zip -> a file (skipped when present)."""
    url, member, dst = job
    if os.path.exists(dst): return None
    from kt_remote_zip import RemoteZip
    global _zips
    try: _zips
    except NameError: _zips = {}
    try:
        if url not in _zips: _zips[url] = RemoteZip(url)
        data = _zips[url].read(member); open(dst + ".part", "wb").write(data); os.replace(dst + ".part", dst); return None
    except Exception as ex:
        return f"{member}: {str(ex)[:60]}"

def pull_all(jobs, n):
    from multiprocessing.pool import ThreadPool
    bad = []
    with ThreadPool(n) as pool:
        for k, err in enumerate(pool.imap_unordered(_pull, jobs), 1):
            if err: bad.append(err)
            if k % 500 == 0: print(f"  {k}/{len(jobs)}", flush=True)
    return bad

def main_fetch(n):
    import urllib.request
    def get(url, dst):
        if not os.path.exists(dst): urllib.request.urlretrieve(url, dst)
    for d in ("fmameta", "fma/audio", "fmak/audio", "fsl/audio", "wtc/audio"): os.makedirs(os.path.join(DATA, d), exist_ok=True)
    get(FMA_META, os.path.join(DATA, "fmameta", "fma_metadata.zip"))
    get(ZEN.format(10719860, "fma_keys_metadata.csv"), os.path.join(DATA, "fmak", "fma_keys_metadata.csv"))
    get(ZEN.format(3967852, "annotations.zip"), os.path.join(DATA, "fsl", "annotations.zip"))
    tr = fma_tracks()
    # the Free Music Archive's open clips (letter X4)
    use = {t: {"licence": v["licence"], "artist": v["artist"], "tops": v["tops"]} for t, v in tr.items() if v["licence"]}
    json.dump(use, open(os.path.join(DATA, "fma", "usable.json"), "w"))
    print(f"Free Music Archive open tracks {len(use)} {dict(collections.Counter(v['licence'] for v in use.values()))}; electronic {sum('Electronic' in v['tops'] for v in use.values())}")
    # FMAK: the songs with an expert key whose own licence is open (letter X3)
    fmak = {}
    for r in csv.DictReader(open(os.path.join(DATA, "fmak", "fma_keys_metadata.csv"))):
        t = str(int(r["track_id"])); v = tr.get(t)
        if v and v["licence"]: fmak[t] = {"label": r["key_and_mode"], "licence": v["licence"], "artist": v["artist"], "genre": v["genre"]}
    json.dump(fmak, open(os.path.join(DATA, "fmak", "usable.json"), "w")); print(f"FMAK songs with an open licence {len(fmak)}")
    zips = {}
    for t in fmak:
        f = int(t) // 1000; name = next(z for z in FMAK_ZIPS if int(z[:3]) <= f <= int(z[4:])); zips.setdefault(name, []).append(t)
    jobs = [(ZEN.format(10719860, z + ".zip"), f"{int(t) // 1000:03d}/{int(t):06d}.mp3", os.path.join(DATA, "fmak", "audio", t + ".mp3")) for z, ts in zips.items() for t in ts]
    print("FMAK audio, not fetched:", pull_all(jobs, n))
    # Freesound Loop Dataset: metadata, then every loop under CC0 1.0 or CC BY 3.0 (the human-labelled ones and the rest)
    from kt_remote_zip import RemoteZip
    rz = RemoteZip(FSL10K); meta = os.path.join(DATA, "fsl", "metadata.json")
    if not os.path.exists(meta): open(meta, "wb").write(rz.read("metadata.json"))
    m = json.load(open(meta)); wav = {n.split("/")[-1].split("_")[0]: n for n in rz.members if n.startswith("audio/wav/") and n.endswith(".wav")}
    ok = [s for s, v in m.items() if ("/licenses/by/" in v.get("license", "") or "publicdomain/zero" in v.get("license", "")) and s in wav]
    print(f"Freesound loops under CC0 or CC BY {len(ok)}, not fetched:", pull_all([(FSL10K, wav[s], os.path.join(DATA, "fsl", "audio", s + ".wav")) for s in ok], n))
    # the Open Well-Tempered Clavier, Book 1 (archive.org): 48 recordings, the key from each title
    d = json.load(urllib.request.urlopen(f"https://archive.org/metadata/{WTC}"))
    fs = sorted((f for f in d["files"] if f["name"].endswith(".mp3")), key=lambda f: f["name"]); tracks = []
    for i, f in enumerate(fs):
        g = re.match(r"((Prelude|Fugue) No\. \d+) in ([A-G])(-sharp|-flat)? (major|minor)", f["title"])
        tracks.append([f["name"], f["title"], list(g.groups()) if g else None])
        get(f"https://archive.org/download/{WTC}/" + urllib.request.quote(f["name"]), os.path.join(DATA, "wtc", "audio", f"{i:02d}.mp3"))
    json.dump(tracks, open(os.path.join(DATA, "wtc", "tracks.json"), "w"))
    print(f"Clavier recordings {len(tracks)}, keys read from titles {sum(t[2] is not None for t in tracks)}; item licence {d['metadata'].get('licenseurl')}")
    # the open clips themselves, last (the largest pull: about 8 GB of 30-second clips out of a 100 GB zip)
    jobs = [(FMA_LARGE, f"fma_large/{int(t) // 1000:03d}/{int(t):06d}.mp3", os.path.join(DATA, "fma", "audio", t + ".mp3")) for t in use]
    print("Free Music Archive clips, not fetched:", len(pull_all(jobs, n)))
    # the published model (the teacher and the reader compared against), checked
    p = os.path.join(CACHE, MODEL_FILE)
    if not os.path.exists(p): os.system(f"bash {os.path.join(kt.HERE, '..', '..', 'core', 'Tools', 'fetch-key-model.sh')} --into {CACHE}")
    print("published model", "checked" if hashlib.sha256(open(p, "rb").read()).hexdigest() == MODEL_SHA256 else "DOES NOT MATCH")

# ------------------------------------------------------------------------------------------------ features
def fslu_usable():
    """the Freesound loops under CC0 1.0 or CC BY 3.0 that have no agreed human key: freesound id -> uploader."""
    import kt_ship as KS
    m = json.load(open(os.path.join(KS.FSL, "metadata.json"))); human = KS.fsl_usable()
    return {s: v["username"] for s, v in m.items() if s not in human and ("/licenses/by/" in v.get("license", "") or "publicdomain/zero" in v.get("license", ""))
            and os.path.exists(os.path.join(KS.FSL, "audio", s + ".wav"))}

def _fslu_one(sid):
    """a loop read as kt_ship.feat_one reads one (repeated to at least 24 s), spectrogram only."""
    import soundfile as sf, librosa, kt_extract as KE
    out = os.path.join(CACHE, "fslu", sid + ".npz")
    if os.path.exists(out): return sid, None
    try:
        y, sr = sf.read(os.path.join(DATA, "fsl", "audio", sid + ".wav"), dtype="float32", always_2d=True); y = y.mean(axis=1)
        if sr != 44100: y = librosa.resample(y, orig_sr=sr, target_sr=44100, res_type="soxr_hq")
        dur = len(y) / 44100
        if dur < 0.75: return sid, "shorter than 0.75 s"
        y = np.tile(y, int(np.ceil(24 * 44100 / len(y))))[:max(len(y), 24 * 44100)]
        np.savez_compressed(out, L=KE.logspec(y).astype(np.float16), dur=np.float32(dur)); return sid, None
    except Exception as ex:
        return sid, str(ex)[:60]

def _test_one(item):
    """an outside clip, decoded as kt_x4's parity run and kt_x5 decode it; spectrogram only -> $CACHE/feat/<id>.npz."""
    cid, path = item
    import key_parity as KP, kt_extract as KE
    out = os.path.join(CACHE, "feat", cid + ".npz")
    if os.path.exists(out): return cid, None
    try:
        y, _ = KP.load44(path); np.savez_compressed(out + ".tmp.npz", L=KE.logspec(y).astype(np.float16), dur=np.float32(len(y) / 44100)); os.replace(out + ".tmp.npz", out)
        return cid, None
    except Exception as ex:
        return cid, str(ex)[:60]

def main_feats(n):
    from multiprocessing import Pool
    for d in ("fslu", "feat"): os.makedirs(os.path.join(CACHE, d), exist_ok=True)
    todo = sorted(fslu_usable()); bad = []
    with Pool(n) as pool:
        for k, (sid, err) in enumerate(pool.imap_unordered(_fslu_one, todo, chunksize=8), 1):
            if err: bad.append((sid, err))
            if k % 1000 == 0: print(f"  loops {k}/{len(todo)}", flush=True)
    print(f"loops without a human key {len(todo)}, not read {len(bad)} ({dict(collections.Counter(e for _, e in bad).most_common(3))})")
    todo = {}
    for s in ("mtg", "gsplus", "gs"):
        for c in kt.load(s): todo.setdefault(c["id"], c["path"])
    if os.path.isdir(os.path.join(DATA, "gtzan")):
        import kt_x9; todo.update(kt_x9.gtzan_recordings(DATA))
    bad = []
    with Pool(n) as pool:
        for cid, err in pool.imap_unordered(_test_one, sorted(todo.items()), chunksize=4):
            if err: bad.append((cid, err))
    print(f"outside clips {len(todo)}, not read {len(bad)} {bad[:3]}")

# ------------------------------------------------------------------------------------------------ the teacher
def published():
    """the published file's numbers (float16, kt_x4.folded's order) and its pinned lean and temperature."""
    p = os.path.join(CACHE, MODEL_FILE); raw = open(p, "rb").read()
    if hashlib.sha256(raw).hexdigest() != MODEL_SHA256: sys.exit("the model's file is not the published one")
    sw = open(os.path.join(kt.HERE, "..", "..", "core", "Sources", "DeckieCore", "Key", "LearnedKey.swift")).read()
    pin = lambda name: float(sw.split(f"{name} = ")[1].split("\n")[0])
    return np.frombuffer(raw, dtype="<f2").copy(), pin("pinnedMinorLean"), pin("pinnedTemperature")

def logp(scores):
    lp = scores - scores.max(); return lp - np.log(np.exp(lp).sum())

def read12(L148, flat):
    """(24,) log-probabilities: the clip read at each shift of kt_cnn.TTA as shipped, turned back and averaged."""
    import kt_cnn as C, kt_x4 as X4
    acc = np.zeros(24)
    for s in C.TTA:
        lp = logp(X4.shipped_scores(C.crop(L148.astype(np.float32), s), flat)); acc += np.concatenate([np.roll(lp[:12], -s), np.roll(lp[12:], -s)])
    return acc / len(C.TTA)

_FLAT = None
def _teach_one(item):
    global _FLAT
    import torch; torch.set_num_threads(1)
    if _FLAT is None: _FLAT = published()[0]
    rid, path = item; L = np.load(path)["L"]
    import kt_cnn as C, kt_x4 as X4
    if L.shape[0] < 8: return rid, None, None                               # too short for the reader: it gives no answer
    return rid, read12(L, _FLAT), logp(X4.shipped_scores(C.crop(L.astype(np.float32)), _FLAT))

def open_pool():
    """the open recordings the teacher reads: id -> (feature path, kind, group name). FMAK songs are not in it."""
    import kt_ship as KS
    fmak = json.load(open(os.path.join(DATA, "fmak", "usable.json"))); use = json.load(open(os.path.join(DATA, "fma", "usable.json"))); out = {}
    for t, v in use.items():
        p = os.path.join(CACHE, "open", t + ".npz")
        if os.path.exists(p) and t not in fmak: out["open" + t] = (p, "fma", "fmak:" + v["artist"])
    for s, up in fslu_usable().items():
        p = os.path.join(CACHE, "fslu", s + ".npz")
        if os.path.exists(p): out["fslu" + s] = (p, "fsl", up)
    return out

def main_teacher(n):
    from multiprocessing import Pool
    flat, lean, T = published(); pool_ = open_pool(); items = sorted((k, v[0]) for k, v in pool_.items()); res = {}; short = []
    t0 = time.time()
    with Pool(n) as pool:
        for k, (rid, lp12, lp1) in enumerate(pool.imap_unordered(_teach_one, items, chunksize=16), 1):
            if lp12 is None: short.append(rid); continue
            res[rid] = (lp12, lp1)
            if k % 2000 == 0: print(f"  {k}/{len(items)} {time.time() - t0:.0f}s", flush=True)
    ids = sorted(res); lp12 = np.array([res[i][0] for i in ids]); lp1 = np.array([res[i][1] for i in ids])
    np.savez_compressed(os.path.join(CACHE, "x10_teacher.npz"), ids=np.array(ids), lp12=lp12, lp1=lp1, lean=lean, T=T)
    # how good a teacher, on the validation recordings only (human keys; never the outside sets)
    import kt_ship as KS, kt_cnn as C, kt_x4 as X4
    va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
    for name, f in (("read once, as shipped", lambda L: logp(X4.shipped_scores(C.crop(L.astype(np.float32)), flat))), ("read at twelve shifts", lambda L: read12(L, flat))):
        P = np.array([X4.shipped_probs(f(r["L"]), lean, T) for r in va]); k = P.argmax(1); sh = P.max(1) >= 0.5
        print(f"teacher {name}, on the {len(va)} validation recordings: exact {100 * (k == yv).mean():.1f}; a key shown on {100 * sh.mean():.1f} percent, right on {100 * (k[sh] == yv[sh]).mean():.1f}")
    print(f"teacher read {len(ids)} open recordings in {time.time() - t0:.0f}s; too short to read (under 8 frames): {len(short)}")

def teacher_labels():
    """the teacher-labelled recordings the student may use (see the top): rows with id, path, soft target, group name."""
    import kt_ship as KS, kt_x4 as X4
    z = np.load(os.path.join(CACHE, "x10_teacher.npz")); pool_ = open_pool()
    real = KS.load_real(); ups = sorted({v["uploader"] for v in {**KS.fsl_usable(), **KS.fmak_usable(), **KS.wtc_usable()}.values()})
    held = {ups[r["group"]] for r in real if r["group"] % 5 == 0}           # validation uploaders and artists ("fmak:<artist>" for songs)
    fslm = json.load(open(os.path.join(KS.FSL, "metadata.json")))
    rows = []; why = collections.Counter()
    for rid, lp in zip(z["ids"], z["lp12"]):
        path, kind, grp = pool_[rid]
        if grp in held: why["validation uploader or artist"] += 1; continue
        p = X4.shipped_probs(lp, float(z["lean"]), float(z["T"]))
        if p.max() < 0.5: why["the teacher shows no key"] += 1; continue
        rows.append({"id": str(rid), "path": path, "target": p.astype(np.float32), "kind": kind}); why["used"] += 1
    return rows, why

# ------------------------------------------------------------------------------------------------ training
def main_train(recipe, seed, threads):
    import torch, torch.nn.functional as Fn, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(threads); ts, ns = SEEDS[seed]
    real = KS.with_L(KS.load_real()); va = [r for r in real if r["group"] % 5 == 0]; tr_real = [r for r in real if r["group"] % 5 != 0]
    yv = np.array([int(r["target"].argmax()) for r in va]); H = len(tr_real)
    rng = np.random.default_rng(0)
    opened = X4.load_open(with_L=True)
    pse = [r for r in opened if r["key"] >= 0]; pse = [pse[i] for i in rng.permutation(len(pse))[:X4.PSEUDO_CAP]]  # kt_x4's draw, always seed 0
    del opened
    per_pass = (H + X4.PSEUDO_CAP + C.BATCH - 1) // C.BATCH; steps = C.EPOCHS * per_pass
    if seed == "400": model = C.Net(); torch.manual_seed(400)                # exactly kt_x4.main_cnn's order
    else: torch.manual_seed(ts); model = C.Net(); rng = np.random.default_rng(ns)
    if recipe == "student":
        if seed == "400": rng = np.random.default_rng(0)
        teach, why = teacher_labels()
        for r in teach: r["L"] = np.load(r["path"])["L"]
        h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP)))
        tm = h / C.BATCH * float(np.mean([r["target"][12:].sum() for r in tr_real])) + (1 - h / C.BATCH) * float(np.mean([r["target"][12:].sum() for r in teach]))
        print(f"[student {seed}] human-labelled {H} ({h} a batch), teacher-labelled {len(teach)} {dict(why)}, by kind {dict(collections.Counter(r['kind'] for r in teach))}; training mix {100 * tm:.1f} % minor; {steps} steps", flush=True)
        def batches():
            ih, it = rng.permutation(H), rng.permutation(len(teach)); ah = at = 0
            for _ in range(steps):
                if ah + h > H: ih, ah = rng.permutation(H), 0
                if at + C.BATCH - h > len(teach): it, at = rng.permutation(len(teach)), 0
                yield [tr_real[i] for i in ih[ah:ah + h]] + [teach[i] for i in it[at:at + C.BATCH - h]]; ah += h; at += C.BATCH - h
    else:
        tr = list(tr_real) + list(pse); tm = float(np.mean([r["target"][12:].sum() for r in tr]))
        print(f"[shipped {seed}] human-labelled {H}, pseudo-labelled {len(pse)}; training mix {100 * tm:.1f} % minor; {steps} steps", flush=True)
        def batches():
            for ep in range(C.EPOCHS):
                order = rng.permutation(len(tr))
                for b in range(0, len(tr), C.BATCH): yield [tr[i] for i in order[b:b + C.BATCH]]
    def make(rows):
        X = np.zeros((len(rows), 1, C.SNIP, C.NB_MODEL), np.float32); Y = np.zeros((len(rows), 24), np.float32)
        for i, r in enumerate(rows):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); L = C.crop(r["L"], s); n = L.shape[0]
            if n >= C.SNIP: t0 = int(rng.integers(0, n - C.SNIP + 1)); X[i, 0] = L[t0:t0 + C.SNIP]
            else: X[i, 0] = np.resize(L, (C.SNIP, C.NB_MODEL))
            Y[i] = np.concatenate([np.roll(r["target"][:12], s), np.roll(r["target"][12:], s)])
        return torch.from_numpy(X), torch.from_numpy(Y)
    opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=steps)
    best = (-1, None, 0); t0 = time.time(); model.train()
    for k, rows in enumerate(batches(), 1):
        X, Y = make(rows); loss = -(Y * Fn.log_softmax(model(X), dim=1)).sum(1).mean(); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        ep = k / per_pass
        if k % per_pass == 0 and (int(ep) % C.VAL_EVERY == 0 or k == steps):
            acc = float((C.predict(model, va).argmax(1) == yv).mean()); model.train()
            if acc >= best[0] and ep >= C.EPOCHS // 3: best = (acc, {q: v.clone() for q, v in model.state_dict().items()}, int(ep))
            print(f"[{recipe} {seed}] pass {int(ep)} validation {100 * acc:.1f} (best {100 * best[0]:.1f} at {best[2]}) {time.time() - t0:.0f}s", flush=True)
    model.load_state_dict(best[1]); model.eval()
    torch.save(model.state_dict(), os.path.join(CACHE, f"x10_{recipe}_{seed}.pt"))
    extra = {"teacher_labelled": len(teach), "teacher_left_out": {k: v for k, v in why.items() if k != "used"}, "teacher_by_kind": dict(collections.Counter(r["kind"] for r in teach)), "human_per_batch": h} if recipe == "student" else {"pseudo_labelled": len(pse)}
    json.dump({**extra, "human_labelled": H, "train_minor": tm, "stopped_at_pass": best[2], "validation_exact": best[0], "seconds": time.time() - t0, "steps": steps}, open(os.path.join(CACHE, f"x10_{recipe}_{seed}.json"), "w"))


# ------------------------------------------------------------------------------------------------ reading as shipped
RUNS = [("R0", "shipped", "400"), ("R1", "shipped", "1"), ("R2", "shipped", "2"), ("C0", "student", "400"), ("C1", "student", "1"), ("C2", "student", "2")]
SETS = (("mtg", "MTG, 1,270"), ("gsplus", "GiantSteps+, 468"), ("gs", "GiantSteps Key, 604"))

# ADDED ON DEC 4, 2026, AFTER THE CANDIDATE WAS SCORED (not part of the plan above, and nothing is chosen from it):
# Apple's keys on the GiantSteps Key clips and on GTZAN reached main (key trial X9 and X6, part two), and the pooled
# comparison was asked for as the main measure against Apple. GTZAN (the 837 clips with a key label, fetched by
# x9_fetch.sh, linked under $DECKIE_KT_DATA/gtzan) is read as a fourth set, every run the same way; the pooled measure
# is kt_x9.py compare's: every clip of MTG, GiantSteps Key and GTZAN with a plain label and an Apple key where the
# reader shows a key at 0.5, Deckie's share right minus Apple's, kt_x5's paired interval and sign test, and the same
# split by the label's mode. GiantSteps+ is the same recordings as GiantSteps Key and is not pooled.
ADDED = (("gtzan", "GTZAN, 837"),)

def outside(name):
    """(ids, labels as written, keys 0..23, Apple's keys or None) of one outside set, in its sheet's order."""
    if name == "mtg":
        import kt_x5; c = kt_x5.the_clips(); return [x[0] for x in c], [x[1] for x in c], np.array([kt.key_of(x[1]) for x in c]), np.array([kt.key_of(x[2]) for x in c])
    if name == "gtzan":
        rows = list(csv.DictReader(open(os.path.join(kt.HERE, "x9_gtzan.tsv")), delimiter="\t")); ap = apple_of("gtzan")
        return [r["id"] for r in rows], [r["label"] for r in rows], np.array([kt.key_of(r["label"]) for r in rows]), np.array([kt.key_of(ap.get(r["id"], "")) if kt.key_of(ap.get(r["id"], "")) is not None else -1 for r in rows])
    f = {"gsplus": "x_clips_gsplus_key_modal.tsv", "gs": "x_clips_gs_key.tsv"}[name]
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t"))
    return [r["id"] for r in rows], [r["key"] for r in rows], np.array([kt.key_of(r["key"], modal=(name == "gsplus")) for r in rows]), None

def apple_of(source):
    """id -> Apple's key as written, from key trial X9's sheets (x9_gtzan_apple.tsv, x9_giantsteps_apple.tsv)."""
    return {r["id"]: r["apple"] for r in csv.DictReader(open(os.path.join(kt.HERE, f"x9_{source}_apple.tsv")), delimiter="\t")}

def read_set(flat, lean, T, Ls):
    import kt_cnn as C, kt_x4 as X4
    return np.array([X4.shipped_probs(X4.shipped_scores(C.crop(L.astype(np.float32)), flat), lean, T) for L in Ls])

def _read_model(job):
    """one model, read as shipped (kt_x4.main_export's way) on the validation recordings (its temperature) and the
    three outside sets."""
    tag, recipe, seed = job
    import torch, kt_cnn as C, kt_ship as KS, kt_x4 as X4
    torch.set_num_threads(1)
    share = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]
    if tag == "S": flat, lean, T = published(); info = {"lean": lean, "temperature": T}
    else:
        info = json.load(open(os.path.join(CACHE, f"x10_{recipe}_{seed}.json"))); tm = info["train_minor"]
        lean = float(np.log(share / (1 - share)) - np.log(tm / (1 - tm)))
        model = C.Net(); model.load_state_dict(torch.load(os.path.join(CACHE, f"x10_{recipe}_{seed}.pt"))); model.eval(); flat = X4.folded(model)
        va = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 == 0]; yv = np.array([int(r["target"].argmax()) for r in va])
        S = np.array([X4.shipped_scores(C.crop(r["L"].astype(np.float32)), flat) for r in va]); lp = S - S.max(1, keepdims=True); lp = lp - np.log(np.exp(lp).sum(1, keepdims=True)); lp[:, 12:] += lean
        T = X4.temperature(lp, yv, X4.lean_weights(yv, share)); raw = flat.astype("<f2").tobytes()
        info.update(lean=lean, temperature=T, sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw), numbers=int(len(flat)), validation_exact_as_shipped=float((lp.argmax(1) == yv).mean()))
    out = {}
    for name, _ in SETS + ADDED:
        ids = outside(name)[0]; out[name] = read_set(flat, lean, T, [np.load(os.path.join(CACHE, "feat", i + ".npz"))["L"] for i in ids])
    return tag, out, info

def main_read(n):
    from multiprocessing import Pool
    jobs = [("S", None, None)] + [(t, r, s) for t, r, s in RUNS if os.path.exists(os.path.join(CACHE, f"x10_{r}_{s}.pt"))]
    got = {}
    with Pool(min(n, len(jobs))) as pool:
        for tag, out, info in pool.imap_unordered(_read_model, jobs): got[tag] = (out, info); print(tag, "read", flush=True)
    json.dump({t: got[t][1] for t in got}, open(os.path.join(CACHE, "x10_models.json"), "w"), indent=1)
    for name, _ in SETS + ADDED:
        ids, labels, y, apple = outside(name); P, Q = got["S"][0][name], got["C0"][0][name]
        head = ["id", "label"] + (["apple"] if apple is not None else []) + [f"S {kt.key_name(k)}" for k in range(24)] + [f"C0 {kt.key_name(k)}" for k in range(24)]
        others = [t for t, _, _ in RUNS if t != "C0" and t in got]
        for t in others: head += [f"{t} top key", f"{t} probability"]
        with open(os.path.join(kt.HERE, f"x10_clips_{name}.tsv"), "w", newline="") as fh:
            w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(head)
            for i, cid in enumerate(ids):
                row = [cid, labels[i]] + (([kt.key_name(int(apple[i]))] if apple[i] >= 0 else [""]) if apple is not None else []) + [f"{x:.6f}" for x in P[i]] + [f"{x:.6f}" for x in Q[i]]
                for t in others: R = got[t][0][name][i]; row += [kt.key_name(int(R.argmax())), f"{R.max():.6f}"]
                w.writerow(row)
        print(f"wrote x10_clips_{name}.tsv ({len(ids)} clips)")


# ------------------------------------------------------------------------------------------------ the tables
RESULTS = os.path.join(kt.HERE, "x10_core_model_results.md")
BEGIN, END = "<!-- tables: written by kt_x10.py tables; begin -->", "<!-- tables: end -->"
X4_SHIPPED = (("a key shown, percent of songs", 73.1), ("shown keys right", 69.9), ("every song given a key: exact", 60.9), ("the same, major-labelled", 59.8), ("the same, minor-labelled", 61.4))

def sheet(name):
    rows = list(csv.DictReader(open(os.path.join(kt.HERE, f"x10_clips_{name}.tsv")), delimiter="\t"))
    ids, labels, y, apple = outside(name)
    if [r["id"] for r in rows] != ids or [r["label"] for r in rows] != labels: sys.exit(f"x10_clips_{name}.tsv: the clips or labels are not the fixed ones")
    D = {"y": y, "apple": apple, "P": {}, "top": {}, "conf": {}, "ids": ids}
    for t in ("S", "C0"):
        P = np.array([[float(r[f"{t} {kt.key_name(k)}"]) for k in range(24)] for r in rows]); D["P"][t] = P; D["top"][t] = P.argmax(1); D["conf"][t] = P.max(1)
    for t, _, _ in RUNS:
        if t != "C0" and f"{t} top key" in rows[0]: D["top"][t] = np.array([kt.key_of(r[f"{t} top key"]) for r in rows]); D["conf"][t] = np.array([float(r[f"{t} probability"]) for r in rows])
    return D

def pct(k, n): return 100.0 * k / n if n else float("nan")

def measures(y, top, conf, P=None, cov=None):
    shown = conf >= 0.5; ok = top == y; ma = y < 12; homeok = top % 12 == y % 12; m = {}
    m["shown"] = pct(shown.sum(), len(y)); m["right"] = pct(ok[shown].sum(), shown.sum()); m["wrong100"] = pct((shown & ~ok).sum(), len(y))
    m["exact"] = pct(ok.sum(), len(y)); m["major"] = pct(ok[ma].sum(), ma.sum()); m["minor"] = pct(ok[~ma].sum(), (~ma).sum()); m["mode_home"] = pct(ok.sum(), homeok.sum())
    if cov is not None:
        s = np.argsort(-conf, kind="stable")[:max(1, int(round(len(y) * cov)))]; m["at_cov"] = pct(ok[s].sum(), len(s))
    if P is not None:
        ph = P[:, :12] + P[:, 12:]; home = (~shown) & (ph.max(1) >= 0.5); h = ph.argmax(1)
        m["home_only"] = pct(home.sum(), len(y)); m["home_right"] = pct((h[home] == y[home] % 12).sum(), home.sum()); m["none"] = pct((~shown & ~home).sum(), len(y))
    return m

def main_tables():
    import kt_x5
    out = []; f1 = lambda x: "" if x is None or np.isnan(x) else f"{x:.1f}"
    models = json.load(open(os.path.join(CACHE, "x10_models.json"))) if os.path.exists(os.path.join(CACHE, "x10_models.json")) else {}
    Ds = {name: sheet(name) for name, _ in SETS}; M = Ds["mtg"]
    # the check before the comparison
    s = measures(M["y"], M["top"]["S"], M["conf"]["S"])
    out += ["### The check before the comparison", "", "The published file read here (the Python reference of LearnedKey.swift) against letter X4's figures, and the shipped recipe retrained here (R0) against the published file, on the 1,270 MTG clips.", "",
            "| On MTG | Letter X4 | Published file read here | R0, retrained here | R0 minus the file |", "|---|---:|---:|---:|---:|"]
    r0 = measures(M["y"], M["top"]["R0"], M["conf"]["R0"]) if "R0" in M["top"] else None; ok = True
    for (nm, want), key in zip(X4_SHIPPED, ("shown", "right", "exact", "major", "minor")):
        d = r0[key] - s[key] if r0 else float("nan")
        if key in ("shown", "right", "exact"): ok = ok and abs(d) <= 1.0
        out.append(f"| {nm} | {want:.1f} | {f1(s[key])} | {f1(r0[key]) if r0 else ''} | {'' if np.isnan(d) else f'{d:+.1f}'} |")
    out += ["", ("R0 is within 1.0 point of the published file on each of the three checked measures: the set-up is the shipped one." if ok else
                 "R0 IS MORE THAN 1.0 POINT FROM THE PUBLISHED FILE ON A CHECKED MEASURE: the set-up differs from the shipped one; the candidate is compared with R0 to R2 as well."), ""]
    # the main tables
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; S = measures(y, D["top"]["S"], D["conf"]["S"], D["P"]["S"]); cov = S["shown"] / 100
        out += [f"### {title}: the candidate against the published file", "",
                "| Reader | Key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Home note only, percent | Those home notes right | Not sure | Every song given a key: exact | Major-labelled | Minor-labelled | Mode right when the home note is right | Right at the file's share shown |",
                "|---|" + "---:|" * 11]
        for t, nm in (("S", "Published file (S)"), ("C0", "Candidate (C0)")):
            m = measures(y, D["top"][t], D["conf"][t], D["P"][t], cov)
            out.append(f"| {nm} | " + " | ".join(f1(m[k]) for k in ("shown", "right", "wrong100", "home_only", "home_right", "none", "exact", "major", "minor", "mode_home", "at_cov")) + " |")
        if D["apple"] is not None:
            a = D["apple"]; ok_a = a == y
            out.append(f"| Apple (every song given a key) | 100.0 | {f1(pct(ok_a.sum(), len(y)))} | {f1(pct((~ok_a).sum(), len(y)))} | | | | {f1(pct(ok_a.sum(), len(y)))} | {f1(pct(ok_a[y < 12].sum(), (y < 12).sum()))} | {f1(pct(ok_a[y >= 12].sum(), (y >= 12).sum()))} | {f1(pct(ok_a.sum(), (a % 12 == y % 12).sum()))} | |")
        g, l, pv = kt.paired(D["top"]["S"] == y, D["top"]["C0"] == y)
        out += ["", f"Every song given a key, C0 against S: {g} clips only C0 has right, {l} only S; sign test p = {kt_x5.p_text(pv)}."]
        for t in ("R0", "R1", "R2"):
            if t in D["top"]: g, l, pv = kt.paired(D["top"][t] == y, D["top"]["C0"] == y); out.append(f"C0 against {t} (the shipped recipe retrained here): {g} clips only C0 has right, {l} only {t}; sign test p = {kt_x5.p_text(pv)}.")
        out.append("")
    # against Apple on the same songs
    y, a = M["y"], M["apple"]; out += ["### Against Apple on the same songs (MTG; kt_x5.py's paired comparison)", "", kt_x5.HEAD.format(what="Clips where the reader shows a key at 0.5")]
    for t, nm in (("S", "Published file (S)"), ("C0", "Candidate (C0)")):
        sh = M["conf"][t] >= 0.5; out.append(kt_x5.row(nm, kt_x5.compare((M["top"][t] == y)[sh], (a == y)[sh])))
    out += ["", "| Wrong-mode keys (right home note, other mode) per 100 shown keys, on the same clips | Deckie | Apple |", "|---|---:|---:|"]
    for t, nm in (("S", "Published file (S)"), ("C0", "Candidate (C0)")):
        sh = M["conf"][t] >= 0.5; par = lambda k: sum(kt.relation(int(p), int(q)) == "parallel" for p, q in zip(k[sh], y[sh]))
        out.append(f"| {nm}, {int(sh.sum())} clips | {f1(pct(par(M['top'][t]), sh.sum()))} | {f1(pct(par(a), sh.sum()))} |")
    out += ["", kt_x5.HEAD.format(what="By the label's mode, clips where the reader shows a key")]
    for t, nm in (("S", "S"), ("C0", "C0")):
        sh = M["conf"][t] >= 0.5
        for lab, sel in (("major-labelled", y < 12), ("minor-labelled", y >= 12)):
            out.append(kt_x5.row(f"{nm}, {lab}", kt_x5.compare((M["top"][t] == y)[sh & sel], (a == y)[sh & sel])).replace(f"| {nm}, {lab} |", f"| {nm}, {lab} |", 1))
    out.append("")
    # how much one training run varies
    out += ["### How much one training run varies", "", "Each run read as shipped. R: the shipped recipe (kt_x4.py cnn mix); C: the student recipe. Seeds: 0 is the shipped seeds (C0 is the candidate), then 1 and 2. \"At S's share\": shown keys right at the published file's share of songs shown.", "",
            "| Set | Measure | S | R0 | R1 | R2 | R spread (max minus min) | C0 | C1 | C2 | C spread | C mean minus R mean |", "|---|---|" + "---:|" * 10]
    spread = {}
    for name, title in SETS:
        D = Ds[name]; y = D["y"]; cov = measures(y, D["top"]["S"], D["conf"]["S"])["shown"] / 100
        ms = {t: measures(y, D["top"][t], D["conf"][t], None, cov) for t in ["S"] + [t for t, _, _ in RUNS] if t in D["top"]}
        for key, nm in (("shown", "key shown, percent"), ("right", "shown keys right"), ("at_cov", "right at S's share"), ("exact", "every song: exact"), ("major", "major-labelled"), ("minor", "minor-labelled"), ("wrong100", "wrong keys shown per 100 songs")):
            R = [ms[t][key] for t in ("R0", "R1", "R2") if t in ms]; C = [ms[t][key] for t in ("C0", "C1", "C2") if t in ms]
            spread[(name, key)] = (max(R) - min(R)) if len(R) > 1 else float("nan")
            cells = [f1(ms[t][key]) if t in ms else "" for t in ("S", "R0", "R1", "R2")] + [f1(spread[(name, key)])] + [f1(ms[t][key]) if t in ms else "" for t in ("C0", "C1", "C2")] + [f1(max(C) - min(C)) if len(C) > 1 else "", f"{np.mean(C) - np.mean(R):+.1f}" if R and C else ""]
            out.append(f"| {title} | {nm} | " + " | ".join(cells) + " |")
    out.append("")
    if models:
        out += ["| Model | Stopped at pass | Validation exact (unfolded) | Validation exact as shipped | Lean | Temperature | Bytes | SHA-256 of the file |", "|---|---:|---:|---:|---:|---:|---:|---|"]
        for t in ["S"] + [t for t, _, _ in RUNS]:
            if t not in models: continue
            v = models[t]
            if t == "S": out.append(f"| S (published) | | | | {v['lean']:.4f} | {v['temperature']:.4f} | 471,196 | `{MODEL_SHA256}` |"); continue
            out.append(f"| {t} | {v['stopped_at_pass']} | {100 * v['validation_exact']:.1f} | {100 * v['validation_exact_as_shipped']:.1f} | {v['lean']:.4f} | {v['temperature']:.4f} | {v['bytes']:,} | `{v['sha256']}` |")
        out.append("")
    # ADDED AFTER SCORING: GTZAN and the pooled comparison with Apple (see ADDED above)
    if os.path.exists(os.path.join(kt.HERE, "x10_clips_gtzan.tsv")):
        Z = sheet("gtzan"); y = Z["y"]; S = measures(y, Z["top"]["S"], Z["conf"]["S"], Z["P"]["S"]); cov = S["shown"] / 100
        out += ["### Added after the candidate was scored: GTZAN (837 clips, other styles of music)", "",
                "This set and the pooled measure below were added on Dec 4, 2026, after the candidate had been scored on the three sets above (at a peer session's request, when Apple's readings of GiantSteps Key and GTZAN reached `main`). The candidate was not changed and nothing was chosen from them.", "",
                "| Reader | Key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Home note only, percent | Those home notes right | Not sure | Every song given a key: exact | Major-labelled | Minor-labelled | Mode right when the home note is right | Right at the file's share shown |",
                "|---|" + "---:|" * 11]
        for t, nm in (("S", "Published file (S)"), ("C0", "Candidate (C0)")):
            m = measures(y, Z["top"][t], Z["conf"][t], Z["P"][t], cov)
            out.append(f"| {nm} | " + " | ".join(f1(m[k]) for k in ("shown", "right", "wrong100", "home_only", "home_right", "none", "exact", "major", "minor", "mode_home", "at_cov")) + " |")
        g, l, pv = kt.paired(Z["top"]["S"] == y, Z["top"]["C0"] == y); out += ["", f"Every song given a key, C0 against S: {g} clips only C0 has right, {l} only S; sign test p = {kt_x5.p_text(pv)}.", ""]
        # the pooled comparison with Apple
        gsa = apple_of("giantsteps"); G = Ds["gs"]; ga = np.array([kt.key_of(gsa.get(i, "")) if kt.key_of(gsa.get(i, "")) is not None else -1 for i in G["ids"]])
        parts = [("MTG", M, M["apple"], np.ones(len(M["y"]), bool)), ("GiantSteps Key", G, ga, ga >= 0), ("GTZAN", Z, Z["apple"], Z["apple"] >= 0)]
        out += ["### Added after the candidate was scored: against Apple, pooled over MTG, GiantSteps Key and GTZAN", "",
                "kt_x9.py compare's measure: every clip with a plain label and an Apple key where the reader shows a key at 0.5. " +
                "; ".join(f"{nm}: {int(ok.sum()):,} clips with an Apple key" for nm, D, a, ok in parts) + ".", "", kt_x5.HEAD.format(what="Clips where the reader shows a key")]
        def pooled(t, sel=None):
            d, a_ = [], []
            for nm, D, ap, ok in parts:
                sh = ok & (D["conf"][t] >= 0.5) & (sel(D["y"]) if sel else True); d += list((D["top"][t] == D["y"])[sh]); a_ += list((ap == D["y"])[sh])
            return kt_x5.compare(d, a_)
        for t, nm in (("S", "Published file (S)"), ("C0", "Candidate (C0)")):
            for pn, D, ap, ok in parts:
                sh = ok & (D["conf"][t] >= 0.5); out.append(kt_x5.row(f"{nm}, {pn}", kt_x5.compare((D["top"][t] == D["y"])[sh], (ap == D["y"])[sh])))
            out.append(kt_x5.row(f"**{nm}, pooled**", pooled(t)))
            out.append(kt_x5.row(f"{nm}, pooled, major-labelled", pooled(t, lambda y: y < 12)))
            out.append(kt_x5.row(f"{nm}, pooled, minor-labelled", pooled(t, lambda y: y >= 12)))
        out += ["", "Every training run, pooled (each run read as shipped):", "", kt_x5.HEAD.format(what="Run")]
        for t in ["S"] + [t for t, _, _ in RUNS]:
            if all(t in D["top"] for _, D, _, _ in parts): out.append(kt_x5.row(t, pooled(t)))
        out.append("")

    # the verdict, by the rules fixed at the top
    at = {}
    for name, _ in SETS:
        D = Ds[name]; y = D["y"]; S = measures(y, D["top"]["S"], D["conf"]["S"]); C = measures(y, D["top"]["C0"], D["conf"]["C0"], None, S["shown"] / 100); at[name] = (C["at_cov"] - S["right"], C["wrong100"] - S["wrong100"])
    others = [at["gsplus"][0], at["gs"][0]]
    better = at["mtg"][0] > 0 and max(others) > 0 and min(others) >= -1.0 and at["mtg"][1] <= 0
    beyond = better and at["mtg"][0] > spread.get(("mtg", "at_cov"), float("inf"))
    sh = M["conf"]["C0"] >= 0.5; c = kt_x5.compare((M["top"]["C0"] == M["y"])[sh], (M["apple"] == M["y"])[sh]); ahead = c["diff"] > 0 and c["lo"] > 0
    out += ["### The verdict, by the rules fixed before scoring", "",
            "| Rule | Figures | Met |", "|---|---|---|",
            f"| Better: at S's share shown, C0's most confident keys right more often than S's shown keys on MTG | {at['mtg'][0]:+.1f} points | {'yes' if at['mtg'][0] > 0 else 'no'} |",
            f"| ... and on at least one other set, not more than a point worse on the third | GiantSteps+ {at['gsplus'][0]:+.1f}, GiantSteps Key {at['gs'][0]:+.1f} | {'yes' if max(others) > 0 and min(others) >= -1.0 else 'no'} |",
            f"| ... and no more wrong keys shown per 100 songs on MTG | {at['mtg'][1]:+.1f} per 100 songs | {'yes' if at['mtg'][1] <= 0 else 'no'} |",
            f"| Beyond wobble: the MTG gain above the largest gap between R0, R1, R2 on that measure | gain {at['mtg'][0]:+.1f}, largest gap {f1(spread.get(('mtg', 'at_cov')))} | {'yes' if beyond else 'no'} |",
            f"| Ahead of Apple on the same songs | {c['diff']:+.1f} points, interval {kt_x5.signed(c['lo'])} to {kt_x5.signed(c['hi'])} | {'yes' if ahead else 'no'} |", "",
            f"**Better: {'yes' if better else 'no'}. Beyond wobble: {'yes' if beyond else 'no'}. Ahead of Apple: {'yes' if ahead else 'no'}.**"]
    body = "\n".join([BEGIN, ""] + out + ["", END])
    text = open(RESULTS).read() if os.path.exists(RESULTS) else "# Key trial X10\n\n" + BEGIN + "\n" + END + "\n"
    a_, b_ = text.index(BEGIN), text.index(END) + len(END)
    open(RESULTS, "w").write(text[:a_] + body + text[b_:]); print(body)


def main_export(recipe, seed):
    """the trained model as LearnedKey.swift loads it -> $CACHE/deckie-key-<first 8 of its SHA-256>.f16 (never in the
    repository), with the values LearnedKey.Model would pin: name, bytes, SHA-256, minor lean, temperature."""
    v = json.load(open(os.path.join(CACHE, "x10_models.json")))[{("student", "400"): "C0", ("student", "1"): "C1", ("student", "2"): "C2", ("shipped", "400"): "R0", ("shipped", "1"): "R1", ("shipped", "2"): "R2"}[(recipe, seed)]]
    import torch, kt_cnn as C, kt_x4 as X4
    model = C.Net(); model.load_state_dict(torch.load(os.path.join(CACHE, f"x10_{recipe}_{seed}.pt"))); model.eval()
    raw = X4.folded(model).astype("<f2").tobytes(); d = hashlib.sha256(raw).hexdigest()
    if d != v["sha256"]: sys.exit("the file differs from the one read")
    out = os.path.join(CACHE, f"deckie-key-{d[:8]}.f16"); open(out, "wb").write(raw)
    print(f"wrote {out}: name deckie-key-{d[:8]}, bytes {len(raw)}, SHA-256 {d}, minor lean {v['lean']!r}, temperature {v['temperature']!r}")


def main_parity(model_file, tool, every=10):
    """python kt_x10.py parity <a .f16 file> <path of deckie-keyparity>: the plain-Swift reader (LearnedKey, unchanged)
    on every tenth clip of the three outside sets, with the given file, against this file's reference on the same
    samples. The tool applies the pinned lean and temperature to any file of the pinned size, so the reference uses
    them too: what is checked is that Swift computes this model's numbers as Python does, and how long it takes."""
    import torch, subprocess, struct, kt_cnn as C, kt_extract as KE, kt_x4 as X4, key_parity as KP
    torch.set_num_threads(1)
    flat = np.frombuffer(open(model_file, "rb").read(), dtype="<f2").copy(); _, lean, T = published()
    p = subprocess.Popen([tool, "--learned", model_file], stdin=subprocess.PIPE, stdout=subprocess.PIPE); n = same = 0; worst = 0.0; secs = 0.0
    for name in ("mtg", "gsplus", "gs"):
        for c in kt.load(name)[::every]:
            y, _ = KP.load44(c["path"]); L = KE.logspec(y)[:, KE.BASE:KE.BASE + KE.NB_MODEL].astype(np.float32)
            pr = X4.shipped_probs(X4.shipped_scores(L, flat), lean, T); kind, k, h = X4.three(pr[None]); t0 = time.time()
            p.stdin.write(struct.pack("<q", len(y))); p.stdin.write(y.astype("<f4").tobytes()); p.stdin.flush()
            got = p.stdout.readline().decode().rstrip("\n").split("\t"); secs += time.time() - t0
            q = np.array([float(x) for x in got[2:]]); worst = max(worst, float(np.abs(q - pr).max())); n += 1
            same += int(got[0] == ("key", "home", "none")[int(kind[0])] and int(got[1]) == int(k[0]))
    p.stdin.write(struct.pack("<q", -1)); p.stdin.close(); p.wait()
    print(f"file {os.path.basename(model_file)} SHA-256 {hashlib.sha256(flat.astype('<f2').tobytes()).hexdigest()}: recordings {n}; the Swift reader's answer and likeliest key equal the Python reference's on {same}; largest difference in any probability {worst:.5f}; Swift time {secs / n:.2f} s a two-minute recording (pipe included)")


def main_record():
    """python kt_x10.py record: every recording the student recipe learns from, with its page and licence ->
    $CACHE/x10-student-credits.tsv (never in the repository: titles and pages name people). Counts and its SHA-256 go
    in the results."""
    import kt_ship as KS, kt_x4 as X4
    real = KS.load_real(); tr = [r for r in real if r["group"] % 5 != 0]; va = [r for r in real if r["group"] % 5 == 0]
    fsl = json.load(open(os.path.join(KS.FSL, "metadata.json"))); z = zipfile.ZipFile(os.path.join(DATA, "fmameta", "fma_metadata.zip"))
    r = csv.reader(io.TextIOWrapper(z.open("fma_metadata/raw_tracks.csv"), encoding="utf-8")); h = next(r); ix = {k: i for i, k in enumerate(h)}
    fma = {row[0]: (row[ix["track_title"]].strip(), row[ix["track_url"]] or row[ix["album_url"]] or row[ix["artist_url"]], row[ix["license_title"]], row[ix["license_url"]]) for row in r}
    rows = []
    def loop(sid, how):
        m = fsl[sid]; lic = m.get("license", ""); rows.append(("Freesound Loop Dataset", sid, m.get("name", "").strip(), f"https://freesound.org/s/{sid}/", "CC0 1.0" if "zero" in lic else "CC BY 3.0", lic, how))
    for x in tr + va:
        how = ("human key label" if x in tr else "validation only (stopping pass and temperature)")
        if x["source"] == "fsl": loop(x["id"], how + " (the set's annotators)")
        elif x["source"] == "fmak": t = fma[x["id"][4:]]; rows.append(("Free Music Archive (FMAK key label)", x["id"][4:], t[0], t[1], t[2], t[3], how + " (FMAK, CC BY 4.0)"))
        else: rows.append(("Open Well-Tempered Clavier, Book 1", x["id"][3:], "", "https://archive.org/details/" + WTC, "public domain (item's licence: Public Domain Mark 1.0)", "http://creativecommons.org/publicdomain/mark/1.0/", how + " (key from the title)"))
    teach, _ = teacher_labels()
    for q in teach:
        if q["kind"] == "fsl": loop(q["id"][4:], "key probabilities from the published model (teacher)")
        else: t = fma[q["id"][4:]]; rows.append(("Free Music Archive", q["id"][4:], t[0], t[1], t[2], t[3], "key probabilities from the published model (teacher)"))
    clean = lambda v: " ".join(str(v).split())
    body = "source\tid\ttitle\tpage\tlicence\tlicence_page\tused_as\n" + "".join("\t".join(clean(v) for v in x) + "\n" for x in rows)
    open(os.path.join(CACHE, "x10-student-credits.tsv"), "w", encoding="utf-8").write(body)
    c = collections.Counter((x[0], x[6].split(" (")[0]) for x in rows); lic = collections.Counter((x[0].split(" (")[0], x[4]) for x in rows)
    print(f"{len(rows)} recordings; SHA-256 {hashlib.sha256(body.encode()).hexdigest()}")
    for k, v in sorted(c.items()): print(f"| {k[0]} | {k[1]} | {v:,} |")
    for k, v in sorted(lic.items()): print(f"  licence | {k[0]} | {k[1]} | {v:,}")

if __name__ == "__main__":
    a = sys.argv; n = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    if a[1] == "fetch": main_fetch(n)
    elif a[1] == "feats": main_feats(n)
    elif a[1] == "teacher": main_teacher(n)
    elif a[1] == "read": main_read(n)
    elif a[1] == "tables": main_tables()
    elif a[1] == "export": main_export(a[2], a[3])
    elif a[1] == "parity": main_parity(a[2], a[3])
    elif a[1] == "record": main_record()
    elif a[1] == "train": main_train(a[2], a[3], int(a[a.index("--threads") + 1]) if "--threads" in a else 4)
    else: sys.exit(__doc__)
