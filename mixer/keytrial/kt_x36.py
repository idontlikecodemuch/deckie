#!/usr/bin/env python3
"""Key trial X36 (Dec 6, 2026): the "dance only" lean on fresh songs, and Deckie against Apple on them.

THE PLAN, fixed here and committed before any song of F was sorted or read by Apple. Evaluation only: nothing that
ships is changed, no model is trained, no reader reads audio again, and no audio is committed.

Words used: the HOME NOTE is the note a song rests on; the MODE is major or minor; the EXACT KEY is both right; the
LEAN is the share of music a reader assumes is minor when it turns its scores into probabilities (55.2 percent as
shipped); a SHOWN KEY is one the reader is at least half sure of (probability 0.5 or more), as the app shows it.

THE QUESTION. Does key trial X29's "dance only" lean make the shipped reader right more often on fresh songs, and how
do Deckie's readers stand against Apple's key reading on those songs?

THE RULE, as fixed by X29 on Dec 5, 2026 (kt_x29.py, x29_candidates.md), before these songs were chosen. A song is
sorted club, other or unclear exactly as key trial X25 sorts it (kt_x25.py): Google's published YAMNet sound tagger
reads the whole song at 16 kHz; each of its classes is averaged over the song; the club score is the largest of six
dance classes, the other score the largest of 35 other style classes (kt_x25.CLUB, kt_x25.OTHER); CLUB when the club
score is at least twice the other score and at least 0.02, OTHER the same way round, otherwise UNCLEAR. A club song
is read with a lean of the club share; every other song (other or unclear) with the shipped 55.2, exactly as today.
The lean is applied as the shipped reader applies it: (logit(share) - logit(0.552)) / the reader's own temperature is
added to the minor keys' log-probabilities and the 24 are renormalised (kt_x25.relean). The sorter, its classes, the
ratio 2, the floor 0.02 and the 0.5 threshold are not changed here.

FIRST HONESTY PROBLEM: THE CLUB SHARE WAS COUNTED PARTLY ON THESE SONGS. X29's club share, 78.3 percent, is X25's
count over FMAK's songs whose archive genres include Techno, House, Dance, Drum & Bass, Dubstep or Jungle (253 songs,
198 minor). F (below) is 4,659 of FMAK's 5,489 songs. Counted by `kt_x36.py plan-share` on Dec 6, 2026, before any
song of F was sorted or read by Apple: of the 253 club-genre songs, 231 are in F and 22 are not; of those 22, 13 are
labelled minor (59.1 percent; not used). Only the 22 songs' labels were read for this count (for the 231 in F only
their genres were read; the 253 is X25's count and was not recounted with F's labels). 22 is fewer than X25's written minimum of 100 songs, so X25's own written fallback applies: the club share is 65.6
percent (key trial X4's club share, from the shipped reader's own answers on netlabel club excerpts; it uses no
label of any song, and no song of F is a shippable recording or shares an artist with one).
  THE DECIDING VERSION of the rule therefore leans club songs to 65.6 percent minor ("rule, outside-F share").
  The rule exactly as fixed (78.3) is scored and reported beside it, marked as counted partly on these songs' labels
  ("rule as fixed, 78.3; counted partly on F's labels"). It does not decide.

SECOND HONESTY PROBLEM: F IS NOT UNTOUCHED. Key trial X35 scored the shipped reader (S) and E2 on F with no rule and
with a different rule (a library's own share of minor), and printed per-style tables (x35_library_share_results.md).
What it showed, and what was known when this plan was written: S is right on the exact key on 63.0 percent of F (home
note 66.2), E2 on 64.0 (home note 67.3); 48.6 percent of F is labelled minor; by the archive's own first genre,
Electronic is 1,232 songs and 60.6 percent minor, Rock 44.6, Pop 37.0, Folk 34.1, Hip-Hop 68.1, International 70.2;
S is right on 64.3 percent of Electronic songs. No sort and no Apple key of any song of F existed. The dance-only
rule, its sorter and thresholds were fixed before F existed (Dec 5, 2026) and are not changed here; only the club
share is replaced, by the rule X25 wrote down beforehand for too few songs.

THE SONGS (F), as key trial X35 defines them: FMAK's human-labelled Free Music Archive songs (Zenodo 10719860, labels
as published) that were never training, validation or teacher audio, share no artist with it, are at most ten minutes
long and were read by X35: the 4,659 songs of x35_clips_fmak.tsv. They are processed in one random order (numpy's
default_rng(20261206).permutation over the sheet's order), so that if a run stops early the songs done are a random
sample of F. WALL-TIME CAP: see "THE CAP" below (set after the 20-song pilot from its timing alone). A capped run is
reported as a sample, with its count.
  Their recordings carry non-commercial, share-alike or no-derivatives licences: they are read for this evaluation
  only. Each song is fetched once from the Zenodo zips by range requests (X35's way, each file's CRC-32 checked) into
  a working folder outside the repository, sorted, read by Apple, and deleted straight after (at most two batches of
  ten songs on disk at once). Written down per song, and nothing else: its id, its sort, the two group scores and
  Apple's key (and, in the working file only, how long each step took and why a step failed).

PER SONG, FROM THE AUDIO, AND NOTHING ELSE.
  (a) The sort, exactly as X25's `style` does it: ffmpeg decodes the whole song to 16 kHz mono, the published YAMNet
      (TensorFlow, its published weights and feature code, the folder named by YAMNET_DIR) gives its class scores,
      averaged over the song.
  (b) Apple's key, as earlier trials read it on this Mac (kt_x9.py manifest / apple): tools/mubench, unchanged, runs
      Apple's Music Understanding framework in the iOS simulator over a list of files; Apple's key is the longest
      key range it reports (kt_x9.main_apple). A song with no key from Apple is counted.
  S's and E2's 24 key probabilities come from x35_clips_fmak.tsv (whole songs, read once by X35); no reader reads
  audio again. Those probabilities are stored to four decimals; the lean is applied to them as stored.

THE READERS.
  S: the shipped file, deckie-key-2b4fe8fa.f16, as shipped (lean to 55.2, temperature 1.3522; kt_x25.SHIPPED_T).
     S with the rule is X29's candidate B and is the one that decides.
  E2: key trial X34's four second-round students together (temperature 1.0341, also leaned to 55.2 percent; X35's
     results page). E2 is not one of X29's candidates; E2 with the rule is reported beside S and does not decide.
  X29's candidate A (three fresh trainings of the teacher recipe) is NOT made in this trial. It is deferred.
  Each reader is read three ways: no rule (as X35 read it), the rule with the outside-F share (65.6), the rule as
  fixed (78.3).

THE MEASURES, as X29 fixed them, on the songs of F done that have a sort and a plain key from Apple (the scored songs).
  1. Among the keys shown (0.5): the reader's share right minus Apple's on the same songs, with kt_x5.compare's
     paired bootstrap interval and exact sign test. AHEAD means above zero with an interval that excludes zero.
  2. Every song given a key (the likeliest): the exact key right, beside Apple's and the shipped reader's.
  3. Against the shipped reader with no rule, on the same songs: BETTER means exact on every song is higher, with a
     paired bootstrap 95 percent interval (10,000 draws, seed 20261206) that excludes zero, and the songs not sorted
     club are not worse by more than half a point. (They are unchanged by construction: the rule touches club songs
     only. The script checks that they are unchanged and says so.)
  4. Beside them: the home note right; the mode right given the home note, for major- and minor-labelled songs; the
     share of songs shown a key; the share sorted club.
  Also reported: the club-sorted songs alone (count, labelled share of minor, exact with and without the rule); each
  X35 style with at least 100 scored songs; how the sort lines up with the archive's own genre (the share of each
  style sorted club, other and unclear); S and E2 with no rule against Apple (the first Apple comparison on fresh
  songs); every sorted song whether or not Apple gave a key (measure 3 only, not deciding); the counts not fetched,
  not sorted and without an Apple key.

THE VERDICT, words fixed now, for S with the rule and the outside-F share (65.6), measure 3's interval:
  HOLDS if wholly above zero; HARMFUL if wholly below zero; otherwise NOT SHOWN.
  The 78.3 version and E2 are given the same words beside it, marked as not deciding.

EXPECTED, written beforehand, and why.
  - The rule changes only club-sorted songs. X25's sorter put 41.7 percent of the three club-heavy test sets' clips
    in club; F is half major and mostly not dance music (Electronic is about a quarter of it, and much of that is
    ambient, experimental or synth pop), so I expect about 5 to 15 percent of F sorted club.
  - Among club songs, S's labels are probably about 60 to 70 percent minor. The outside-F lean (65.6) is a small push
    (about 0.32 added to the minor keys' log-probabilities): I expect club songs to gain 0 to 2 points and all songs
    0.0 to 0.3 points, so measure 3's interval will most likely include zero: NOT SHOWN. The 78.3 version pushes
    about 2.5 times harder; I expect it to gain a little more on club songs, with a chance of losing on the club songs
    that are major.
  - Apple: on MTG, GiantSteps Key and GTZAN Apple was right on 67.8 percent of clips against S's 63.2, and level with
    S on the keys shown. X35 found the home note, not the mode, is where S fails on these styles, and Apple's home
    note was stronger there. I expect Apple ahead of S and E2 on every song given a key by 3 to 8 points, and S level
    with or behind Apple on the keys shown; the lean will not change that, since it changes what the reader assumes,
    not what it hears.
  - Most club-sorted songs should be Electronic by the archive's genre; I expect under a third of Electronic songs
    sorted club, since much of the archive's Electronic is not dance music.

THE CAP. To be set after the pilot from its timing alone: all of F if the projected wall time is about 12 hours or
less; otherwise 12 hours, and the result is reported as a sample of the songs done.
  Set Dec 6, 2026, after the pilot (the first 20 songs of the seeded order; only timings and the shape of each line
  were looked at, no score, and no sort or Apple key was compared with a label). Per song: fetch 7.9 s, sort 1.3 s,
  Apple 10.5 s (plus about 4 s to start the simulator app per batch of ten); fetch and sort run while Apple reads
  the batch before, so the wall time is about 11 s a song (313 s for 20, with start-up). All of F would take about
  14 to 15 hours, more than 12. THE CAP IS 12 HOURS of wall time from the start of the full run (`--hours 12`); no
  new batch starts after it. Expected: about 3,800 to 4,000 songs, reported as a random sample of F with its count.
  The 20 pilot songs are the start of the seeded order and stay in the results.

WHAT THIS SCRIPT DOES NOT VERIFY. That the iOS simulator's Music Understanding gives the same keys as a device; how
FMAK's people labelled the keys; that YAMNet's TensorFlow model in the working folder's Python matches the one X25
ran (same published weights and code, not compared clip by clip here).

  DECKIE_X36_DIR names the working folder (outside the repository); YAMNET_DIR the published YAMNet folder.
  python kt_x36.py plan-share TRACKS_CSV GENRES_CSV FMAK_KEYS_CSV     the club share outside F (the count above)
  python kt_x36.py fetch --sim UDID [--limit N] [--hours H]           per song: fetch, sort, Apple, delete -> $DECKIE_X36_DIR/results.tsv
  python kt_x36.py tables                                             -> x36_dance_fresh_results.md, x36_clips_fmak.tsv
  python kt_x36.py selftest                                           tables on made-up songs and labels (no real data)"""
import os, sys, csv, ast, json, time, shutil, subprocess, zlib, re, glob
from collections import Counter
import numpy as np
import kt, kt_x25 as X25

SEED, DRAWS = 20261206, 10000
SHIPPED = X25.SHIPPED_SHARE                      # 55.2 percent minor
OUTSIDE_CLUB = 0.656                             # the deciding club share: X25's written fallback (22 outside-F club songs < 100)
FIXED_CLUB = 198 / 253                           # 78.3: X29's club share, counted partly on F's labels
TEMP = {"S": X25.SHIPPED_T, "E2": 1.0341}       # each reader's own temperature (X35's results page)
BATCH, FREE_GB = 10, 15
WORK = os.environ.get("DECKIE_X36_DIR", "")
SHEET35 = os.path.join(kt.HERE, "x35_clips_fmak.tsv")
RESULTS = os.path.join(kt.HERE, "x36_dance_fresh_results.md"); SHEET = os.path.join(kt.HERE, "x36_clips_fmak.tsv")
FIELDS = ["n", "id", "status", "kind", "club", "other", "apple", "apple_note", "fetch_s", "sort_s", "apple_s", "song_s"]
BUNDLE = "io.deckie.mubench"

def f_ids(sheet=SHEET35):
    return [r["id"] for r in csv.DictReader(open(sheet), delimiter="\t") if r["reader"] == "S"]

def order(sheet=SHEET35):
    ids = f_ids(sheet); return [ids[i] for i in np.random.default_rng(SEED).permutation(len(ids))]

# ------------------------------------------------------------------------------------------------ the club share outside F
def main_plan_share(tracks_csv, genres_csv, keys_csv):
    """X25's `shares` rule for the club kind, on FMAK songs not in F. The labels of songs in F are not read."""
    g = {r["genre_id"]: r for r in csv.DictReader(open(genres_csv, encoding="utf-8"))}
    r = csv.reader(open(tracks_csv, encoding="utf-8"))
    h0 = next(r); h1 = next(r); next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}; gen = {}
    for row in r:
        ids = [str(x) for x in ast.literal_eval(row[ix["track.genres_all"]] or "[]") if str(x) in g]
        gen[str(int(row[0]))] = {g[x]["title"] for x in ids}
    F = set(f_ids()); assert len(F) == 4659, len(F)
    out, in_f = Counter(), 0
    for x in csv.DictReader(open(keys_csv)):
        tid = str(int(x["track_id"]))
        if tid not in gen or not gen[tid] & X25.FMA_CLUB: continue
        if tid in F: in_f += 1; continue                # every song of F has a plain label (X35); its label is not read here
        k = kt.key_of(x["key_and_mode"].replace("Major", "major").replace("Minor", "minor"))
        if k is not None: out[k >= 12] += 1
    n = out[True] + out[False]
    print(f"club-genre songs with a plain label: in F {in_f}; outside F {n}, of which minor {out[True]}"
          + (f" ({100 * out[True] / n:.1f} percent)" if n else "")
          + (f"; fewer than {X25.FEWEST}: X25's written fallback applies, club share {100 * X25.CLUB_LEAN:.1f} percent" if n < X25.FEWEST else ""))

# ------------------------------------------------------------------------------------------------ fetch, sort, Apple, delete
def free_gb(): return shutil.disk_usage("/").free / 1e9

def yamnet():
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    import tensorflow as tf
    tf.config.threading.set_intra_op_parallelism_threads(2); tf.config.threading.set_inter_op_parallelism_threads(1)
    ydir = os.environ["YAMNET_DIR"]; sys.path.insert(0, ydir)
    import params as yp, yamnet as ym
    P = yp.Params(); model = ym.yamnet_frames_model(P); model.load_weights(os.path.join(ydir, "yamnet.h5"))
    names = [r["display_name"] for r in csv.DictReader(open(os.path.join(ydir, "yamnet_class_map.csv")))]
    ci = [names.index(c) for c in X25.CLUB]; oi = [names.index(c) for c in X25.OTHER]
    def sort(path):
        """X25's `style` and `kinds`, one song: (kind, club score, other score, seconds of audio)."""
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
        w = np.frombuffer(pcm, np.float32)
        scores, _, _ = model(w); v = np.asarray(scores).mean(0).astype(np.float32)
        c, o = float(v[ci].max()), float(v[oi].max())
        k = "club" if c >= X25.RATIO * o and c >= X25.FLOOR else "other" if o >= X25.RATIO * c and o >= X25.FLOOR else "unclear"
        return k, c, o, len(w) / 16000
    return sort

def members():
    """{id: (part, member)} for F's songs in FMAK's zips (the zips' directories only), kept in the working folder."""
    import kt_fetch as KF
    path = os.path.join(WORK, "members.json")
    if os.path.exists(path): return {k: tuple(v) for k, v in json.load(open(path)).items()}
    want = set(f_ids()); out = {}
    for part in KF.FMAK_PARTS:
        z = KF.Z(KF.ZEN.format(10719860, part + ".zip"))
        for n in z.members:
            m = re.match(r".*/0*(\d+)\.mp3$", n)
            if m and m.group(1) in want: out[m.group(1)] = (part, n)
    json.dump(out, open(path, "w")); return out

_Z = {}
def fetch_one(part, member, out):
    import kt_fetch as KF
    for k in range(4):
        try:
            if part not in _Z: _Z[part] = KF.Z(KF.ZEN.format(10719860, part + ".zip"))
            z = _Z[part]; b = z.read(member)
            if zlib.crc32(b) == z.crc[member]: open(out, "wb").write(b); return True
        except Exception: _Z.pop(part, None)
        time.sleep(3 * (k + 1))
    return False

def apple_key(mu_json):
    """kt_x9.main_apple's reading of one <id>.mu.json: the longest key range, or '' if none."""
    import kt_x9 as X9
    rngs = ((json.load(open(mu_json)).get("key") or {}).get("ranges")) or []
    if not rngs: return ""
    v = max(rngs, key=lambda x: X9._secs(x["range"]["duration"]))["value"]
    if v.get("tonic") in X9.APPLE_NOTE and v.get("mode") in ("major", "minor"): return kt.key_name(X9.APPLE_NOTE[v["tonic"]] + (12 if v["mode"] == "minor" else 0))
    return ""

def done_ids(path):
    return {r["id"] for r in csv.DictReader(open(path), delimiter="\t")} if os.path.exists(path) else set()

def log(msg):
    line = time.strftime("%Y-%m-%d %H:%M:%S ") + msg; print(line, flush=True)

def main_fetch(udid, limit, hours):
    assert WORK and os.path.isabs(WORK), "DECKIE_X36_DIR must name the working folder"
    res = os.path.join(WORK, "results.tsv"); audio = os.path.join(WORK, "audio"); batches = os.path.join(WORK, "batches")
    for d in (audio, batches):
        if os.path.exists(d): shutil.rmtree(d)                 # what a stopped run left: its songs are redone
        os.makedirs(d)
    if not os.path.exists(res): open(res, "w").write("\t".join(FIELDS) + "\n")
    if os.path.exists(os.path.join(WORK, "fetch.done")): os.remove(os.path.join(WORK, "fetch.done"))
    seq = order(); pos = {i: n + 1 for n, i in enumerate(seq)}; have = done_ids(res)
    todo = [i for i in (seq[:limit] if limit else seq) if i not in have]
    mem = members(); sort = yamnet(); t_start = time.time(); stop = "all songs asked for are done"
    log(f"F {len(seq)} songs; done before {len(have)}; to do now {len(todo)}; simulator {udid}; cap {hours} hours; free {free_gb():.0f} GB")
    subprocess.run(["xcrun", "simctl", "bootstatus", udid, "-b"], capture_output=True, timeout=600)

    def prepare(batch):
        recs = []
        for tid in batch:
            r = {"n": pos[tid], "id": tid, "status": "ok", "kind": "", "club": "", "other": "", "apple": "", "apple_note": "", "fetch_s": "", "sort_s": "", "apple_s": "", "song_s": ""}
            path = os.path.join(audio, tid + ".mp3"); t0 = time.time()
            if tid not in mem or not fetch_one(*mem[tid], path):
                r["status"] = "not fetched"; recs.append(r); continue
            r["fetch_s"] = f"{time.time() - t0:.1f}"; t0 = time.time()
            try:
                k, c, o, secs = sort(path); r.update(kind=k, club=f"{c:.4f}", other=f"{o:.4f}", song_s=f"{secs:.0f}")
            except Exception as ex:
                r["status"] = "not sorted: " + str(ex)[:50].replace("\t", " ").replace("\n", " ")
            r["sort_s"] = f"{time.time() - t0:.1f}"; r["path"] = path; recs.append(r)
        return recs

    def launch(recs, k):
        bdir = os.path.join(batches, f"b{k}"); os.makedirs(os.path.join(bdir, "mu"))
        items = [{"id": r["id"], "path": r["path"]} for r in recs if r["status"] == "ok"]
        json.dump(items, open(os.path.join(bdir, "manifest.json"), "w"))
        fh = open(os.path.join(bdir, "console.log"), "w")
        cmd = ["xcrun", "simctl", "launch", "--console", "--terminate-running-process", udid, BUNDLE,
               "-manifest", os.path.join(bdir, "manifest.json"), "-outdir", os.path.join(bdir, "mu")]
        p = subprocess.Popen(cmd, stdout=fh, stderr=subprocess.STDOUT) if items else None
        return {"p": p, "fh": fh, "recs": recs, "dir": bdir, "t0": time.time(), "n": len(items)}

    def finish(job):
        p = job["p"]
        if p is not None:
            try: p.wait(timeout=max(900, 120 * job["n"]))
            except subprocess.TimeoutExpired:
                subprocess.run(["xcrun", "simctl", "terminate", udid, BUNDLE], capture_output=True); p.wait(timeout=60)
        job["fh"].close(); wall = time.time() - job["t0"]
        run = {}
        try: run = {j["id"]: j for j in json.load(open(os.path.join(job["dir"], "mu", "run.json")))["jobs"]}
        except Exception: pass
        with open(res, "a") as fh:
            for r in job["recs"]:
                if r["status"] == "ok":
                    f = os.path.join(job["dir"], "mu", r["id"] + ".mu.json"); j = run.get(r["id"], {})
                    if os.path.exists(f):
                        try:
                            r["apple"] = apple_key(f); r["apple_note"] = "" if r["apple"] else "no key range"
                        except Exception as ex: r["apple_note"] = "unreadable: " + str(ex)[:40]
                    else: r["apple_note"] = ("failed: " + str(j.get("error", ""))[:60]) if j else "no output"
                    r["apple_note"] = r["apple_note"].replace("\t", " ").replace("\n", " ")
                    if "secs" in j: r["apple_s"] = f"{j['secs']:.1f}"
                if r.get("path") and os.path.exists(r["path"]): os.remove(r["path"])      # the audio, deleted straight after
                fh.write("\t".join(str(r[c]) for c in FIELDS) + "\n")
        shutil.rmtree(job["dir"])                                                       # Apple's full output, deleted
        log(f"batch of {len(job['recs'])}: Apple {wall:.0f} s wall for {job['n']} songs; free {free_gb():.0f} GB")

    pending = None; k = 0
    for b in range(0, len(todo), BATCH):
        if hours and time.time() - t_start > hours * 3600: stop = f"the {hours}-hour cap"; break
        if free_gb() < FREE_GB: stop = f"under {FREE_GB} GB free"; break
        t0 = time.time(); recs = prepare(todo[b:b + BATCH])
        log(f"prepared songs {b + 1} to {b + len(recs)}: fetch and sort {time.time() - t0:.0f} s")
        if pending: finish(pending)
        pending = launch(recs, k); k += 1
    if pending: finish(pending)
    shutil.rmtree(audio); shutil.rmtree(batches)
    n = len(done_ids(res)); msg = f"stopped by {stop}; {n} of {len(seq)} songs of F in results.tsv; {time.time() - t_start:.0f} s this run"
    open(os.path.join(WORK, "fetch.done"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n"); log("FINISHED: " + msg)

# ------------------------------------------------------------------------------------------------ tables (phase 2)
def relean(P, share, T):
    """kt_x25.relean with the reader's own temperature: the stored probabilities (made at 55.2) at a lean of `share`."""
    d = (np.vectorize(X25.logit)(np.asarray(share, float)) - X25.logit(SHIPPED)) / T
    L = np.log(P + 1e-30); L[:, 12:] += np.reshape(d, (-1, 1)) if np.ndim(d) else d
    L -= L.max(1, keepdims=True); Q = np.exp(L); return Q / Q.sum(1, keepdims=True)

def load(results, sheet):
    """the songs done with a sort: ids, label y, style, kind, apple (-1 if none), P[reader]."""
    probs, lab, sty = {"S": {}, "E2": {}}, {}, {}
    for r in csv.DictReader(open(sheet), delimiter="\t"):
        probs[r["reader"]][r["id"]] = [float(r[kt.key_name(k)]) for k in range(24)]; lab[r["id"]] = kt.key_of(r["label"]); sty[r["id"]] = r["style"]
    rows = list(csv.DictReader(open(results), delimiter="\t"))
    counts = Counter("sorted" if r["status"] == "ok" else r["status"].split(":")[0] for r in rows)
    ok = [r for r in rows if r["status"] == "ok"]
    D = {"ids": [r["id"] for r in ok], "n_done": len(rows), "counts": counts,
         "y": np.array([lab[r["id"]] for r in ok]), "style": np.array([sty[r["id"]] for r in ok]), "kind": np.array([r["kind"] for r in ok]),
         "apple": np.array([kt.key_of(r["apple"]) if kt.key_of(r["apple"]) is not None else -1 for r in ok]),
         "P": {k: np.array([probs[k][r["id"]] for r in ok]) for k in ("S", "E2")}}
    return D

VERSIONS = (("none", "no rule"), ("outside", "rule, outside-F share 65.6 (deciding for S)"), ("fixed", "rule as fixed, 78.3 (counted partly on F's labels)"))

def main_tables(results=None, sheet=SHEET35, out_md=RESULTS, out_sheet=SHEET, n_f=None):
    import kt_x5 as X5
    results = results or os.path.join(WORK, "results.tsv"); D = load(results, sheet); n_f = n_f or len(f_ids(sheet))
    pct = lambda a: 100 * float(np.mean(a)) if len(a) else float("nan"); sg = X25.sg
    club = D["kind"] == "club"; has_a = D["apple"] >= 0; y = D["y"]
    Q, top = {}, {}
    for rd in ("S", "E2"):
        for v, _ in VERSIONS:
            share = SHIPPED if v == "none" else np.where(club, OUTSIDE_CLUB if v == "outside" else FIXED_CLUB, SHIPPED)
            Q[(rd, v)] = relean(D["P"][rd], share, TEMP[rd]); top[(rd, v)] = Q[(rd, v)].argmax(1)
    for rd in ("S", "E2"):        # the rule touches club songs only: check it
        for v in ("outside", "fixed"): assert np.array_equal(top[(rd, v)][~club], top[(rd, "none")][~club])
    m = has_a; ym = y[m]; ap = D["apple"][m]; L = []; say = L.append
    c = D["counts"]
    say("# Key trial X36: results (written by kt_x36.py tables)\n")
    capped = D["n_done"] < n_f
    say(f"Songs of F done: {D['n_done']:,} of {n_f:,}" + (" (**a random sample of F**: the run was stopped by its cap; the songs done are the first of F's seeded order)" if capped else " (all of F)")
        + f". Sorted: {c['sorted']:,}; not fetched: {c.get('not fetched', 0)}; not sorted: {c.get('not sorted', 0)}. "
        f"With a plain key from Apple (the scored songs): {int(m.sum()):,}; sorted but no key from Apple: {int((~m).sum())}. "
        f"Labelled minor among the scored songs: {pct(ym >= 12):.1f} percent. Sorted club: {pct(club[m]):.1f} percent of the scored songs "
        f"(other {pct(D['kind'][m] == 'other'):.1f}, unclear {pct(D['kind'][m] == 'unclear'):.1f}).\n")
    say(f"Readers: S temperature {TEMP['S']:.4f}, E2 temperature {TEMP['E2']:.4f}, both leaned to {100 * SHIPPED:.1f} percent minor; club songs leaned to "
        f"{100 * OUTSIDE_CLUB:.1f} (outside-F share, deciding) or {100 * FIXED_CLUB:.1f} (as fixed, counted partly on F's labels).\n")
    # measures 2, 3, 4
    say("## Every scored song given a key (measures 2, 3 and 4)\n")
    say(f"Apple: exact {pct(ap == ym):.1f} (Wilson {kt.wilson(int((ap == ym).sum()), len(ym))[0]:.1f} to {kt.wilson(int((ap == ym).sum()), len(ym))[1]:.1f}); "
        f"home note {pct(ap % 12 == ym % 12):.1f}.\n")
    say("| Reader | Version | Exact (Wilson 95 %) | Minus S with no rule, points (95 %, paired bootstrap) | Club songs: minus S no rule | Not-club songs: minus S no rule | Home note | Mode right given home note: major-labelled | minor-labelled | Shown a key (0.5), % | Verdict |")
    say("|---|---|---|---|---:|---:|---:|---:|---:|---:|---|")
    base = top[("S", "none")][m] == ym; verdict = {}
    for rd in ("S", "E2"):
        for v, vname in VERSIONS:
            p = top[(rd, v)][m]; ok = p == ym; hr = p % 12 == ym % 12; M = ym < 12; lo_w, hi_w = kt.wilson(int(ok.sum()), len(ok)); diff = ""; ver = ""
            cm = club[m]; dc = sg(pct(ok[cm]) - pct(base[cm])) if cm.any() else ""; dn = sg(pct(ok[~cm]) - pct(base[~cm])) if (~cm).any() else ""
            if not (rd == "S" and v == "none"):
                lo, hi = X25.boot_diff(ok.astype(int) - base.astype(int), seed=SEED); diff = f"{sg(pct(ok) - pct(base))} ({sg(lo)} to {sg(hi)})"
                if v != "none":
                    w = "HOLDS" if lo > 0 else "HARMFUL" if hi < 0 else "NOT SHOWN"; notbad = (pct(ok[~cm]) - pct(base[~cm])) >= -0.5 if (~cm).any() else True
                    verdict[(rd, v)] = (w, notbad); ver = w + ("" if (rd, v) == ("S", "outside") else " (not deciding)")
            say(f"| {rd} | {vname} | {pct(ok):.1f} ({lo_w:.1f} to {hi_w:.1f}) | {diff} | {dc} | {dn} | {pct(hr):.1f} | {pct(ok[hr & M]):.1f} | {pct(ok[hr & ~M]):.1f} | {pct(Q[(rd, v)][m].max(1) >= 0.5):.1f} | {ver} |")
    # every sorted song (measure 3 only, not deciding)
    base_all = top[("S", "none")] == y; lo, hi = X25.boot_diff((top[("S", "outside")] == y).astype(int) - base_all.astype(int), seed=SEED)
    say(f"\nEvery sorted song, with or without a key from Apple ({len(y):,}; not deciding): S with the outside-F share minus S with no rule "
        f"{sg(pct(top[('S', 'outside')] == y) - pct(base_all))} ({sg(lo)} to {sg(hi)}).\n")
    # measure 1
    say("## Keys shown (0.5) against Apple on the same songs (measure 1)\n")
    say("| Reader | Version | Songs shown a key | Reader right | Apple right | Reader minus Apple, points | 95 % interval | Only the reader right | Only Apple right | Sign test, p | Ahead? |")
    say("|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|")
    for rd in ("S", "E2"):
        for v, vname in VERSIONS:
            sh = Q[(rd, v)][m].max(1) >= 0.5; p = top[(rd, v)][m]; cc = X5.compare(p[sh] == ym[sh], ap[sh] == ym[sh])
            ahead = "ahead" if cc["lo"] > 0 else "behind" if cc["hi"] < 0 else "level (interval includes zero)"
            say(f"| {rd} | {vname} | {cc['n']:,} | {cc['deckie']:.1f} | {cc['apple']:.1f} | {sg(cc['diff'])} | {sg(cc['lo'])} to {sg(cc['hi'])} | {cc['only_d']} | {cc['only_a']} | {X5.p_text(cc['p'])} | {ahead} |")
    say("\nEvery scored song given a key, reader against Apple (no rule; the first Apple comparison on fresh songs):\n")
    say("| Reader | Songs | Reader exact | Apple exact | Reader minus Apple (95 %) | Sign test, p |\n|---|---:|---:|---:|---|---:|")
    for rd in ("S", "E2"):
        cc = X5.compare(top[(rd, "none")][m] == ym, ap == ym)
        say(f"| {rd} | {cc['n']:,} | {cc['deckie']:.1f} | {cc['apple']:.1f} | {sg(cc['diff'])} ({sg(cc['lo'])} to {sg(cc['hi'])}) | {X5.p_text(cc['p'])} |")
    # club songs alone
    cm = club[m]; say("\n## The club-sorted songs alone\n")
    say(f"Scored songs sorted club: {int(cm.sum())}; labelled minor {pct(ym[cm] >= 12):.1f} percent. Apple exact on them {pct(ap[cm] == ym[cm]):.1f}.\n")
    say("| Reader | No rule | Outside-F share (65.6) | As fixed (78.3) |\n|---|---:|---:|---:|")
    for rd in ("S", "E2"): say(f"| {rd} | " + " | ".join(f"{pct(top[(rd, v)][m][cm] == ym[cm]):.1f}" for v, _ in VERSIONS) + " |")
    # styles
    st = D["style"][m]; cnt = Counter(st); big = [g for g, k in cnt.most_common() if k >= 100]
    say("\n## Each X35 style with at least 100 scored songs\n")
    say("| Style | Songs | Labelled minor, % | Sorted club, % | Apple exact | S no rule | S outside-F | S as fixed | E2 no rule | E2 outside-F | E2 as fixed |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for g in big:
        i = st == g
        say(f"| {g} | {int(i.sum())} | {pct(ym[i] >= 12):.1f} | {pct(cm[i]):.1f} | {pct(ap[i] == ym[i]):.1f} | " + " | ".join(f"{pct(top[(rd, v)][m][i] == ym[i]):.1f}" for rd in ("S", "E2") for v, _ in VERSIONS) + " |")
    say("\n## How the sort lines up with the archive's own genre (every sorted song)\n")
    say("| Style (X35, the archive's first genre) | Songs | Club, % | Other, % | Unclear, % |\n|---|---:|---:|---:|---:|")
    for g, k in Counter(D["style"]).most_common():
        i = D["style"] == g; say(f"| {g} | {k} | {pct(D['kind'][i] == 'club'):.1f} | {pct(D['kind'][i] == 'other'):.1f} | {pct(D['kind'][i] == 'unclear'):.1f} |")
    w, notbad = verdict[("S", "outside")]
    say(f"\n## The verdict, by the plan\n\nS with the rule and the outside-F share (65.6), measure 3: **{w}**"
        + ("" if notbad else " (and the songs not sorted club fall by more than half a point)") + ". "
        f"Beside it, not deciding: S with the rule as fixed (78.3, counted partly on these songs' labels) {verdict[('S', 'fixed')][0]}; "
        f"E2 with the outside-F share {verdict[('E2', 'outside')][0]}; E2 as fixed {verdict[('E2', 'fixed')][0]}."
        + (f" These are on a random sample of {D['n_done']:,} of F's {n_f:,} songs." if capped else ""))
    body = "\n".join(L[1:]) + "\n"; print("\n".join(L))         # the tables go between marks; the page's own words stay
    b, e = "<!-- tables: written by kt_x36.py tables; begin -->", "<!-- tables: end -->"
    s = open(out_md).read() if os.path.exists(out_md) else L[0] + "\n"
    s = s[:s.index(b) + len(b)] + "\n\n" + body + "\n" + s[s.index(e):] if b in s and e in s else s + f"\n{b}\n\n{body}\n{e}\n"
    open(out_md, "w").write(s)
    rows = list(csv.DictReader(open(results), delimiter="\t")); lab = {r["id"]: (r["label"], r["style"]) for r in csv.DictReader(open(sheet), delimiter="\t")}
    with open(out_sheet, "w") as fh:
        fh.write("id\tlabel\tstyle\tkind\tclub_score\tother_score\tapple\n")
        for r in sorted(rows, key=lambda r: int(r["n"])):
            if r["status"] == "ok": fh.write(f"{r['id']}\t{lab[r['id']][0]}\t{lab[r['id']][1]}\t{r['kind']}\t{r['club']}\t{r['other']}\t{r['apple']}\n")

def main_selftest():
    """tables on made-up songs: random labels, probabilities, sorts and Apple keys. No real data is read."""
    import tempfile
    rng = np.random.default_rng(1); d = tempfile.mkdtemp(); n = 600
    sheet, res = os.path.join(d, "sheet.tsv"), os.path.join(d, "results.tsv")
    styles = rng.choice(["Electronic", "Rock", "Pop", "Folk", "Jazz"], n, p=[.3, .3, .2, .15, .05])
    with open(sheet, "w") as fh:
        fh.write("id\tlabel\tstyle\treader\t" + "\t".join(kt.key_name(k) for k in range(24)) + "\n")
        y = rng.integers(0, 24, n)
        for rd in ("S", "E2"):
            for i in range(n):
                p = rng.dirichlet(np.full(24, .2)); p[y[i]] += rng.random(); p /= p.sum()
                fh.write(f"{1000 + i}\t{kt.key_name(y[i])}\t{styles[i]}\t{rd}\t" + "\t".join(f"{v:.4f}" for v in p) + "\n")
    with open(res, "w") as fh:
        fh.write("\t".join(FIELDS) + "\n")
        for k, i in enumerate(rng.permutation(n)[:500]):
            st = "ok" if k % 50 else "not fetched"; kind = rng.choice(["club", "other", "unclear"], p=[.15, .6, .25]) if st == "ok" else ""
            ap = kt.key_name(int(rng.integers(0, 24))) if k % 37 else ""
            fh.write("\t".join(map(str, [k + 1, 1000 + i, st, kind, "0.1", "0.05", ap if st == "ok" else "", "", 1, 1, 1, 200])) + "\n")
    main_tables(res, sheet, os.path.join(d, "out.md"), os.path.join(d, "out.tsv"), n_f=n); print(f"selftest wrote {d}")

if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(flag, d, f=int): return f(a[a.index(flag) + 1]) if flag in a else d
    if a[:1] == ["plan-share"] and len(a) == 4: main_plan_share(*a[1:4])
    elif a[:1] == ["fetch"]: main_fetch(opt("--sim", None, str), opt("--limit", 0), opt("--hours", 0.0, float))
    elif a[:1] == ["tables"]: main_tables()
    elif a[:1] == ["selftest"]: main_selftest()
    else: sys.exit(__doc__)
