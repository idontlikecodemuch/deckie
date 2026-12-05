#!/usr/bin/env python3
"""Key trial X25: a lean toward minor that follows the style of the music. Evaluation only; nothing here trains anything.

WRITTEN ON DEC 5, 2026, BEFORE ANY TEST SCORE OF THIS TRIAL WAS LOOKED AT. What was known when this was written:
letters X4 to X20, above all X19's experiment 3c (the shipped reader at four fixed leans over the 2,709 clips Apple
has read). Everything below (the kinds of music, the rule that puts a song in one, the share of minor music assumed
for each, where each share comes from, what happens when the kind is unclear, the readers and the measures) is fixed
here. The shares are counted from FMAK, an open collection outside the three test sets, by `python kt_x25.py shares`;
the counts it printed were written into SHARES below before YAMNet was run on any test clip and before any reader
was scored. Nothing is chosen by looking at a test clip.

WHAT DECKIE'S STYLE READING IS (read from core/, Dec 5, 2026). The engine runs Google's YAMNet audio tagger
  (DeckieInference's DeckieVocalTagger, an ONNX export of YAMNet's published weights, core/Tools/export_yamnet.py) over
  the whole song at 16 kHz in patches of 0.96 s every 0.48 s. Each patch gives two things: 521 class scores (sigmoids
  of AudioSet's classes, which include about forty named styles of music) and a 1,024-number embedding. The crate's
  `style` block is the mean of the embeddings, scaled to unit length (VocalTagging.swift, `meanEmbedding`). PairScoring
  compares two songs' style vectors (cosine) to say "same style", "related style" or "different style".
  So the stored style vector says how alike two songs sound; on its own it names no kind of music (it is an unlabelled
  point, and its length was thrown away, so YAMNet's classifier cannot be re-applied to it exactly). The class scores
  can name a kind: they are computed for every patch at analysis time already (VocalPatches.classScores) and used for
  the vocal readings, but only the vocal classes' are kept. THE SMALL ADDITION this trial needs: keep, per song, the
  mean over patches of a handful of YAMNet's style classes. No new model, no new arithmetic beyond an average.

THE KINDS OF MUSIC, AND HOW A SONG IS PUT IN ONE. Two kinds and "unclear".
  For a song, each YAMNet class's score is its mean over all the song's patches. Two group scores:
    club  = the largest of: House music, Techno, Dubstep, Drum and bass, Trance music, Electronic dance music
    other = the largest of: Pop music, Hip hop music, Rock music, Heavy metal, Punk rock, Grunge, Progressive rock,
            Rock and roll, Psychedelic rock, Rhythm and blues, Soul music, Reggae, Country, Swing music, Bluegrass, Funk,
            Folk music, Jazz, Disco, Classical music, Opera, Blues, Music of Latin America, Salsa music, Flamenco, Ska,
            Gospel music, Christian music, Afrobeat, Music of Africa, Middle Eastern music, Music of Asia, Carnatic
            music, Music of Bollywood, Traditional music
  Left out of both on purpose: Electronic music, Electronica, Dance music, Ambient music, New-age music (they span both
  kinds: synth pop is "electronic music", disco and pop are "dance music").
  The kind: CLUB when club >= RATIO x other and club >= FLOOR; OTHER when other >= RATIO x club and other >= FLOOR;
  otherwise UNCLEAR. RATIO = 2, FLOOR = 0.02. Not tuned (no clip, test or training, was looked at to set them).

THE SHARE OF MINOR MUSIC ASSUMED FOR EACH KIND, AND WHERE IT COMES FROM.
  Source: FMAK (Zenodo 10719860, fma_keys_metadata.csv: 5,489 Free Music Archive songs with a key and mode labelled by
  a person; labels CC BY 4.0), joined with the Free Music Archive's own genre tags (fma_metadata.zip, tracks.csv and
  genres.csv, the uploaders' tags). None of the three test sets is in it (they are Beatport previews and GTZAN).
    CLUB:  the share of minor among FMAK songs whose genres (track.genres_all) include one of the archive's genres that
           match YAMNet's club classes: Techno, House, Dance, Drum & Bass, Dubstep, Jungle (the archive has no Trance).
    OTHER: the share of minor among FMAK songs whose top-level genres include one of Rock, Pop, Hip-Hop, Folk,
           Soul-RnB, Blues, Jazz, Country, Classical, International, Old-Time / Historic, Easy Listening, and none of
           Electronic, Experimental, Instrumental, Spoken.
    If a kind has fewer than 100 such songs, its share is instead: club, 65.6 (letter X4's club share, the reader's
    own answers on netlabel club excerpts); other, the shipped 55.2.
  UNCLEAR: the shipped lean (55.2 percent minor, letter X4, x4_lean.json).
  WHAT `shares` PRINTED (Dec 5, 2026), written here before YAMNet was run on any test clip: of FMAK's 5,489 songs,
    club 253 songs, 198 minor: 78.3 percent (95 percent interval 73.2 to 83.3);
    other 2,955 songs, 1,248 minor: 42.2 percent (40.5 to 44.0). Both have 100 songs or more; no fallback is used.

HOW A LEAN IS APPLIED. As the shipped reader applies it (LearnedKey.swift, step 4): its fixed lean is logit(55.2 %)
  minus logit(the training mix), added to the minor keys' scores before they are divided by the temperature. A share
  s in its place adds (logit(s) - logit(55.2 %)) / temperature to the minor keys' log-probabilities of the stored
  probabilities, which are renormalised (kt_x19.py's `relean`). The stored probabilities are the committed sheets'
  (x6_probs_mtg.tsv; x9_gs_key.tsv, whose 24 columns equal x6_probs_gs.tsv's clips; x9_gtzan.tsv). No audio is read
  again for the key; the audio is read only for YAMNet's style classes.

THE CLIPS. X19's 2,709: every clip of MTG (1,270), GiantSteps Key (603) and GTZAN (836) with a plain key label and an
  Apple key (Apple's keys: x5_same_songs.tsv, x9_giantsteps_apple.tsv, x9_gtzan_apple.tsv).

THE READERS, fixed now.
  1  shipped        55.2 percent minor for every song
  2  club           65.6 for every song (letter X4's club share)
  3  style          the kind from YAMNet's classes, the kind's FMAK share; unclear -> 55.2
  4  ceiling, genre labels (a ceiling only: it uses the test sets' own labels). Each test set's own genre label
     (MTG: Beatport genre, x9_mtg_genres.tsv; GiantSteps Key: the genre file in its repository; GTZAN: the genre in
     the clip's id); the lean is that genre's own share of minor labels within its set; a genre with fewer than 20
     clips takes its set's own share.
  5  ceiling, set share (a ceiling only): each set's own share of minor labels (X19's ceiling).

THE MEASURES, fixed now, on the 2,709 clips, pooled and each set.
  a. Keys right, every clip given a key (the likeliest key), beside Apple's. For readers 2 to 5, the change from the
     shipped lean in points with a paired bootstrap 95 percent interval (10,000 draws, seed 20261205).
  b. The mode right when the home note is right, on major-labelled and minor-labelled clips and their mean; the
     share of answers that are minor beside the share of labels that are.
  c. The home note right, every clip given a key (it should not move; said if it moves by half a point or more).
  d. As shipped, at 0.5 (a key shown when its probability is at least one half): the share shown a key; on those
     clips the reader's share right minus Apple's, with the paired interval and the exact sign test (kt_x5.compare,
     as kt_x9.py compare uses it); and the same split by the label's mode.
  e. How often the rule puts a song in the right kind: MTG and GiantSteps Key are club music (Beatport), GTZAN is
     not (its disco counts as other, as the Free Music Archive files disco under Soul-RnB); and GTZAN by genre.
  VERDICT. A rule is better than the shipped lean if keys right on every clip, pooled, rises with a paired interval
    that excludes zero, and no test set's keys right falls by more than half a point.

NOT VERIFIED BY THIS SCRIPT. That the Python YAMNet (TensorFlow, the published weights and feature code) gives the
  shipped ONNX model's class scores to the export's tolerance on these files (the export checks it on synthetic
  music); that Deckie's own resampling to 16 kHz matches ffmpeg's; how FMAK's people labelled the keys.

  python kt_x25.py shares FMA_METADATA_ZIP FMA_KEYS_CSV          the two shares from FMAK (no test clip read)
  python kt_x25.py style SET AUDIO_DIR                            YAMNet's mean class scores per clip -> $DECKIE_KT_CACHE/x25_<set>.npz
         (SET: mtg, gs, gtzan; YAMNET_DIR names a folder with yamnet.h5, params.py, features.py, yamnet.py)
  python kt_x25.py score [GS_GENRE_DIR]                           the kinds -> x25_clips.tsv; every table -> x25_style_lean_results.md"""
import os, sys, csv, io, json, ast, glob, subprocess, zipfile
from collections import Counter
import numpy as np
import kt

# ------------------------------------------------------------------------------------------------ fixed before scoring
CLUB = ("House music", "Techno", "Dubstep", "Drum and bass", "Trance music", "Electronic dance music")
OTHER = ("Pop music", "Hip hop music", "Rock music", "Heavy metal", "Punk rock", "Grunge", "Progressive rock", "Rock and roll",
         "Psychedelic rock", "Rhythm and blues", "Soul music", "Reggae", "Country", "Swing music", "Bluegrass", "Funk", "Folk music",
         "Jazz", "Disco", "Classical music", "Opera", "Blues", "Music of Latin America", "Salsa music", "Flamenco", "Ska",
         "Gospel music", "Christian music", "Afrobeat", "Music of Africa", "Middle Eastern music", "Music of Asia",
         "Carnatic music", "Music of Bollywood", "Traditional music")
RATIO, FLOOR = 2.0, 0.02
FMA_CLUB = {"Techno", "House", "Dance", "Drum & Bass", "Dubstep", "Jungle"}
FMA_OTHER = {"Rock", "Pop", "Hip-Hop", "Folk", "Soul-RnB", "Blues", "Jazz", "Country", "Classical", "International", "Old-Time / Historic", "Easy Listening"}
FMA_NOT = {"Electronic", "Experimental", "Instrumental", "Spoken"}
FEWEST = 100
SHIPPED_SHARE = json.load(open(os.path.join(kt.HERE, "x4_lean.json")))["lean_minor_share"]   # 55.2 percent
CLUB_LEAN = 0.656                                                                              # letter X4's club share
SHARES = {"club": 198 / 253, "other": 1248 / 2955}   # written in from `kt_x25.py shares` before any test clip was read: 78.3 and 42.2 percent
GENRE_FEWEST = 20

SEED, DRAWS = 20261205, 10000
SHIPPED_T = 1.3522496441040666              # LearnedKey.Model's pinned temperature
SETS = ("MTG", "GiantSteps Key", "GTZAN")
CODE = {"MTG": "mtg", "GiantSteps Key": "gs", "GTZAN": "gtzan"}
RESULTS = os.path.join(kt.HERE, "x25_style_lean_results.md")
CLIPS = os.path.join(kt.HERE, "x25_clips.tsv")
logit = lambda p: float(np.log(p / (1 - p)))
pct = lambda v: 100 * float(np.mean(v)) if len(v) else float("nan")

# ------------------------------------------------------------------------------------------------ the shares, from FMAK
def main_shares(meta_zip, keys_csv):
    z = zipfile.ZipFile(meta_zip)
    g = {r["genre_id"]: r for r in csv.DictReader(io.TextIOWrapper(z.open("fma_metadata/genres.csv"), encoding="utf-8"))}
    r = csv.reader(io.TextIOWrapper(z.open("fma_metadata/tracks.csv"), encoding="utf-8"))
    h0 = next(r); h1 = next(r); next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}; gen = {}
    for row in r:
        ids = [str(x) for x in ast.literal_eval(row[ix["track.genres_all"]] or "[]") if str(x) in g]
        gen[str(int(row[0]))] = ({g[x]["title"] for x in ids}, {g[g[x]["top_level"]]["title"] for x in ids})
    count = {"club": Counter(), "other": Counter()}; seen = 0
    for x in csv.DictReader(open(keys_csv)):
        k = kt.key_of(x["key_and_mode"].replace("Major", "major").replace("Minor", "minor"))
        if k is None or str(int(x["track_id"])) not in gen: continue
        seen += 1; names, tops = gen[str(int(x["track_id"]))]
        if names & FMA_CLUB: count["club"][k >= 12] += 1
        elif tops & FMA_OTHER and not tops & FMA_NOT: count["other"][k >= 12] += 1
    print(f"FMAK songs with a plain label and genres in tracks.csv: {seen}")
    for kind, c in count.items():
        n = c[True] + c[False]; p = c[True] / n if n else float("nan"); se = (p * (1 - p) / n) ** 0.5 if n else float("nan")
        print(f"{kind}: {n} songs, {c[True]} minor, share {100 * p:.1f} percent (95 percent interval {100 * (p - 1.96 * se):.1f} to {100 * (p + 1.96 * se):.1f})"
              + ("" if n >= FEWEST else f"; fewer than {FEWEST}: the fallback is used"))

# ------------------------------------------------------------------------------------------------ the clips, from the sheets
def sheets():
    """{set: ids, y, apple, P (n, 24): the shipped reader's probabilities} for the 2,709 clips, in X19's order."""
    here = lambda f: list(csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t")); out = {}
    names = [f"{kt.NOTE[i]} major" for i in range(12)] + [f"{kt.NOTE[i]} minor" for i in range(12)]
    def put(name, rows, apple, probs):
        rows = [r for r in rows if kt.key_of(r["label"]) is not None and kt.key_of(apple(r)) is not None]
        out[name] = {"ids": [r["id"] for r in rows], "y": np.array([kt.key_of(r["label"]) for r in rows]), "apple": np.array([kt.key_of(apple(r)) for r in rows]),
                     "P": np.array([[float(probs[r["id"]][c]) for c in names] for r in rows])}
    mtgp = {r["id"]: r for r in here("x6_probs_mtg.tsv")}
    put("MTG", here("x5_same_songs.tsv"), lambda r: r["apple"], mtgp)
    for name, sheet, ap in (("GiantSteps Key", "x9_gs_key.tsv", "x9_giantsteps_apple.tsv"), ("GTZAN", "x9_gtzan.tsv", "x9_gtzan_apple.tsv")):
        a = {r["id"]: r["apple"] for r in here(ap)}; rows = here(sheet); put(name, rows, lambda r: a.get(r["id"], ""), {r["id"]: r for r in rows})
    return out

# ------------------------------------------------------------------------------------------------ YAMNet's style classes
def audio_of(code, adir, cid):
    pats = {"mtg": f"{cid} *.mp3", "gs": f"{cid}.LOFI.mp3", "gtzan": f"*/{cid}.wav"}[code]
    hits = sorted(glob.glob(os.path.join(adir, "**", pats), recursive=True))
    return hits[0] if hits else None

def main_style(code, adir):
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    ydir = os.environ["YAMNET_DIR"]; sys.path.insert(0, ydir)
    import params as yp, yamnet as ym
    P = yp.Params(); model = ym.yamnet_frames_model(P); model.load_weights(os.path.join(ydir, "yamnet.h5"))
    names = [r["display_name"] for r in csv.DictReader(open(os.path.join(ydir, "yamnet_class_map.csv")))]
    name = {v: k for k, v in CODE.items()}[code]; ids = sheets()[name]["ids"]
    out = os.path.join(kt.CACHE, f"x25_{code}.npz"); have = dict(np.load(out, allow_pickle=True)["scores"].item()) if os.path.exists(out) else {}
    for n, cid in enumerate(ids):
        if cid in have: continue
        f = audio_of(code, adir, cid)
        if f is None: print(f"  no audio for {cid}"); continue
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
        w = np.frombuffer(pcm, np.float32)
        scores, _, _ = model(w); have[cid] = np.asarray(scores).mean(0).astype(np.float32)
        if n % 100 == 0: print(f"  {code} {n}/{len(ids)}", flush=True); np.savez(out, scores=np.array(have, dtype=object), names=np.array(names))
    np.savez(out, scores=np.array(have, dtype=object), names=np.array(names)); print(f"{code}: {len(have)} of {len(ids)} clips -> {out}")

def kinds(code, ids):
    d = np.load(os.path.join(kt.CACHE, f"x25_{code}.npz"), allow_pickle=True); s = d["scores"].item(); names = list(d["names"])
    ci = [names.index(c) for c in CLUB]; oi = [names.index(c) for c in OTHER]; out = []
    for cid in ids:
        v = s[cid]; c, o = float(v[ci].max()), float(v[oi].max())
        k = "club" if c >= RATIO * o and c >= FLOOR else "other" if o >= RATIO * c and o >= FLOOR else "unclear"
        out.append((k, c, o))
    return out

# ------------------------------------------------------------------------------------------------ scoring
def relean(P, share):
    """The stored probabilities (made at the shipped lean) as the reader would give them at a lean of `share` minor;
    share is one number or one per clip."""
    d = (np.vectorize(logit)(np.asarray(share, float)) - logit(SHIPPED_SHARE)) / SHIPPED_T
    L = np.log(P + 1e-30); L[:, 12:] += np.reshape(d, (-1, 1)) if np.ndim(d) else d
    L -= L.max(1, keepdims=True); Q = np.exp(L); return Q / Q.sum(1, keepdims=True)

def answers(Q):
    """The three answers at 0.5: 'key', 'home', 'none'; and the likeliest key."""
    top = Q.argmax(1); home = Q[:, :12] + Q[:, 12:]
    return np.where(Q.max(1) >= 0.5, "key", np.where(home.max(1) >= 0.5, "home", "none")), top

def boot_diff(v, seed=SEED):
    v = np.asarray(v, float); rng = np.random.default_rng(seed); n = len(v)
    d = np.array([v[rng.integers(0, n, n)].mean() for _ in range(DRAWS)]) * 100
    return np.percentile(d, [2.5, 97.5])

def gs_genres(gdir):
    out = {}
    for f in glob.glob(os.path.join(gdir, "*.genre")):
        out[os.path.basename(f).split(".")[0]] = open(f).read().strip()
    return out

def sg(x): s = f"{x:+.1f}"; return "0.0" if s in ("+0.0", "-0.0") else s

def main_score(gs_genre_dir=None):
    import kt_x5 as X5
    assert all(v is not None for v in SHARES.values()), "SHARES must be written in from `kt_x25.py shares` first"
    S = sheets(); mtg_g = {r["id"]: r["genre"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x9_mtg_genres.tsv")), delimiter="\t")}
    gsg = gs_genres(gs_genre_dir) if gs_genre_dir else {}
    rows = []
    for n in SETS:
        D = S[n]; K = kinds(CODE[n], D["ids"]); D["kind"] = np.array([k for k, _, _ in K]); D["club"] = np.array([c for _, c, _ in K]); D["other"] = np.array([o for _, _, o in K])
        D["genre"] = np.array([mtg_g.get(i, "") if n == "MTG" else gsg.get(i, "") if n == "GiantSteps Key" else i.split(".")[0] for i in D["ids"]])
        own = float(np.mean(D["y"] >= 12)); gshare = {}
        for gname, c in Counter(D["genre"]).items():
            m = D["genre"] == gname; gshare[gname] = float(np.mean(D["y"][m] >= 12)) if c >= GENRE_FEWEST and gname else own
        gshare = {k: min(max(v, 0.005), 0.995) for k, v in gshare.items()}       # a genre all one mode would give an infinite lean
        D["lean"] = {"shipped": np.full(len(D["y"]), SHIPPED_SHARE), "club": np.full(len(D["y"]), CLUB_LEAN),
                     "style": np.array([SHARES[k] if k in SHARES else SHIPPED_SHARE for k in D["kind"]]),
                     "ceiling: genre labels": np.array([gshare[x] for x in D["genre"]]), "ceiling: set share": np.full(len(D["y"]), min(max(own, 0.005), 0.995))}
        for i, cid in enumerate(D["ids"]): rows.append((cid, n, D["kind"][i], f"{D['club'][i]:.4f}", f"{D['other'][i]:.4f}", f"{100 * D['lean']['style'][i]:.1f}"))
    with open(CLIPS, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n"); w.writerow(["id", "set", "kind", "club_score", "other_score", "lean_minor_percent"]); w.writerows(rows)
    READERS = ("shipped", "club", "style", "ceiling: genre labels", "ceiling: set share")
    NAMES = {"shipped": "shipped lean (55.2)", "club": "club lean (65.6), every song", "style": "style-following lean (this trial)",
             "ceiling: genre labels": "ceiling only: each set's genre labels", "ceiling: set share": "ceiling only: each set's own share"}
    def groups():
        for n in SETS: yield f"{n}, {len(S[n]['y']):,}", [n]
        yield f"All, {sum(len(S[n]['y']) for n in SETS):,}", list(SETS)
    cat = lambda ns, f: np.concatenate([f(S[n]) for n in ns])
    Q = {(n, r): relean(S[n]["P"], S[n]["lean"][r]) for n in SETS for r in READERS}
    top = {k: v.argmax(1) for k, v in Q.items()}; ans = {k: answers(v)[0] for k, v in Q.items()}
    out = ["### (a) to (c): every clip given a key", "",
           "| Set | Reader | Keys right | Change from the shipped lean, points (interval) | Home note right | Mode right given the home note: major-labelled | minor-labelled | mean of the two | Answers minor (labels minor) | Apple: keys right |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    verdict = {}
    for label, ns in groups():
        y = cat(ns, lambda D: D["y"]); ap = cat(ns, lambda D: D["apple"]); base = np.concatenate([top[(n, "shipped")] for n in ns]) == y
        for r in READERS:
            p = np.concatenate([top[(n, r)] for n in ns]); ok = p == y; hr = p % 12 == y % 12; M = y < 12
            mj, mn = pct(ok[hr & M]), pct(ok[hr & ~M]); ch = ""
            if r != "shipped":
                lo, hi = boot_diff(ok.astype(int) - base.astype(int)); ch = f"{sg(pct(ok) - pct(base))} ({sg(lo)} to {sg(hi)})"
                verdict[(label.split(",")[0], r)] = (pct(ok) - pct(base), lo, hi)
            out.append(f"| {label} | {NAMES[r]} | {pct(ok):.1f} | {ch} | {pct(hr):.1f} | {mj:.1f} | {mn:.1f} | {(mj + mn) / 2:.1f} | {pct(p >= 12):.1f} ({pct(y >= 12):.1f}) | {pct(ap == y):.1f} |")
    out += ["", "### (d): as shipped, at 0.5: the keys shown, against Apple on the same clips", "",
            "| Set | Reader | Clips | Shown a key, percent | Shown and right, reader | Apple on the same clips | Reader minus Apple, points | 95 percent interval | Only the reader right | Only Apple right | Sign test, p |",
            "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    split = ["", "Split by the label's mode (clips shown a key):", "", "| Set | Reader | Label | Shown clips | Reader right | Apple right | Reader minus Apple (interval) | Sign test, p |", "|---|---|---|---:|---:|---:|---:|---:|"]
    for label, ns in groups():
        y = cat(ns, lambda D: D["y"]); ap = cat(ns, lambda D: D["apple"])
        for r in READERS:
            a = np.concatenate([ans[(n, r)] for n in ns]); p = np.concatenate([top[(n, r)] for n in ns]); sh = a == "key"
            c = X5.compare(p[sh] == y[sh], ap[sh] == y[sh])
            out.append(f"| {label} | {NAMES[r]} | {len(y):,} | {pct(sh):.1f} | {c['deckie']:.1f} | {c['apple']:.1f} | {sg(c['diff'])} | {sg(c['lo'])} to {sg(c['hi'])} | {c['only_d']} | {c['only_a']} | {X5.p_text(c['p'])} |")
            for mname, m in (("major", y < 12), ("minor", y >= 12)):
                s2 = sh & m; c = X5.compare(p[s2] == y[s2], ap[s2] == y[s2])
                split.append(f"| {label} | {NAMES[r]} | {mname} | {c['n']:,} | {c['deckie']:.1f} | {c['apple']:.1f} | {sg(c['diff'])} ({sg(c['lo'])} to {sg(c['hi'])}) | {X5.p_text(c['p'])} |")
    out += split
    out += ["", "### (e): the kind the rule gives, and how often it is the right one", "",
            "MTG and GiantSteps Key are club music (Beatport previews); GTZAN is not (its disco counts as other).", "",
            "| Set | Clips | Club | Other | Unclear | Right kind, percent of all clips | Wrong kind, percent | Mean lean assumed, percent minor |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for label, ns in groups():
        k = cat(ns, lambda D: D["kind"]); want = np.concatenate([np.full(len(S[n]["y"]), "other" if n == "GTZAN" else "club") for n in ns])
        wrong = (k != "unclear") & (k != want)
        out.append(f"| {label} | {len(k):,} | {int((k == 'club').sum())} | {int((k == 'other').sum())} | {int((k == 'unclear').sum())} | {pct(k == want):.1f} | {pct(wrong):.1f} | {100 * float(np.mean(cat(ns, lambda D: D['lean']['style']))):.1f} |")
    out += ["", "GTZAN by its genre label:", "", "| Genre | Clips | Club | Other | Unclear | Labels minor, percent | Keys right, shipped lean | Keys right, style-following lean |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    G = S["GTZAN"]
    for gname in sorted(set(G["genre"])):
        m = G["genre"] == gname; k = G["kind"][m]
        out.append(f"| {gname} | {int(m.sum())} | {int((k == 'club').sum())} | {int((k == 'other').sum())} | {int((k == 'unclear').sum())} | {pct(G['y'][m] >= 12):.1f} | "
                   f"{pct(top[('GTZAN', 'shipped')][m] == G['y'][m]):.1f} | {pct(top[('GTZAN', 'style')][m] == G['y'][m]):.1f} |")
    for n in ("MTG", "GiantSteps Key"):
        D = S[n]; out += ["", f"{n} by its genre label (genres with {GENRE_FEWEST} clips or more):", "", "| Genre | Clips | Club | Other | Unclear | Labels minor, percent |", "|---|---:|---:|---:|---:|---:|"]
        for gname, c in Counter(D["genre"]).most_common():
            if c < GENRE_FEWEST: continue
            m = D["genre"] == gname; k = D["kind"][m]
            out.append(f"| {gname or '(none)'} | {c} | {int((k == 'club').sum())} | {int((k == 'other').sum())} | {int((k == 'unclear').sum())} | {pct(D['y'][m] >= 12):.1f} |")
    d, lo, hi = verdict[("All", "style")]; worst = min(verdict[(n, "style")][0] for n in SETS)
    good = lo > 0 and worst >= -0.5
    out += ["", f"- **Verdict by the rule written beforehand.** The style-following lean changes keys right over all clips by {sg(d)} points "
            f"(interval {sg(lo)} to {sg(hi)}); its worst set changes by {sg(worst)}. "
            + ("It is better than the shipped lean." if good else "It is not shown better than the shipped lean" + (" (the interval does not exclude zero)" if lo <= 0 else "") + (" (a set falls by more than half a point)" if worst < -0.5 else "") + "."),
            f"- Same rule applied to the club lean for every song: {sg(verdict[('All', 'club')][0])} (interval {sg(verdict[('All', 'club')][1])} to {sg(verdict[('All', 'club')][2])}); worst set {sg(min(verdict[(n, 'club')][0] for n in SETS))}."]
    body = "\n".join(out) + "\n"; print(body)
    b, e = "<!-- tables: written by kt_x25.py score; begin -->", "<!-- tables: end -->"
    s = open(RESULTS).read() if os.path.exists(RESULTS) else ""
    s = s[:s.index(b) + len(b)] + "\n\n" + body + "\n" + s[s.index(e):] if b in s and e in s else s + f"\n{b}\n\n{body}\n{e}\n"
    open(RESULTS, "w").write(s)

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["shares"] and len(a) == 3: main_shares(a[1], a[2])
    elif a[:1] == ["style"] and len(a) == 3: main_style(a[1], a[2])
    elif a[:1] == ["score"]: main_score(*a[1:2])
    else: print(__doc__); sys.exit(2)
