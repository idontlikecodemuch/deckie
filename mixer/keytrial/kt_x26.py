#!/usr/bin/env python3
"""Key trial X26: what the clips Deckie doubts have in common. A description; nothing is trained, tuned or chosen.

WRITTEN ON DEC 5, 2026, BEFORE ANY MEASUREMENT BELOW WAS MADE. Known when this was written: letter X19 (Apple's lead
on the home note sits in the clips the shipped reader is not sure of; there Deckie's home note is right on 29 to 47
percent and Apple's on 51 to 56), and that letters X12, X13 and X16 did not move the home note.

THIS MEASURES THE TEST CLIPS, ON PURPOSE AND ONLY TO DESCRIBE THEM. The clips are the 2,709 of MTG, GiantSteps Key and
  GTZAN that Apple has read. Their labels and both readers' answers are used to sort them into groups. Nothing seen
  here sets any number in any reader, and no reader is scored for selection. The measurements use fixed, plainly
  stated settings that were not adjusted after looking.

THE GROUPS. By the shipped reader's own answer on each clip (the committed sheets): it shows a key; it shows the home
  note only; it is not sure. "Doubted" means not sure. The doubted clips are also split by whether Apple has the home
  note, because the clips Apple reads and Deckie does not are the ones a better reader could win.

THE MEASUREMENTS, each for every clip.
  From the spectrogram the model itself reads (5 moments a second, 24 bands to the octave, 55 to 2,093 Hz):
    pitched share        the part of the sound that stands out as peaks above the level of its neighbouring bands
                         (a running median over one octave), as a share of all the sound. Drums and noise are broad
                         and score low; held notes score high.
    drums-only moments   the share of the clip's moments whose pitched share is in the lowest fifth of all moments of
                         all clips.
    notes in use         how many of the 12 pitch classes carry the pitched sound, counted so that equal use of n
                         notes gives n (the exponential of the entropy of the 12 shares).
    scale fits           whether the seven notes that hold the most pitched sound are the label's scale.
    above the bass       the share of the pitched sound that lies above 220 Hz.
  From the audio, at low frequencies (27.5 to 131 Hz, three-second windows, a third of a hertz apart):
    bass below 55 Hz     the share of the energy between 27.5 and 110 Hz that lies under 55 Hz, where the model's
                         input does not reach.
    bass note            the pitch class of the strongest low peak, summed over the clip. "The bass reader" answers
                         with that note as the home note; it is a yardstick, not a candidate.
  From the audio, the beat:
    beat strength        how strongly the clip's loudness changes repeat at one tempo between 60 and 200 beats a
                         minute (the peak of the autocorrelation of the onset curve, 0 to 1).
    tempo steady         whether each quarter of the clip has the whole clip's tempo within 4 percent (or its double
                         or half).
  From the shipped model, read on each quarter of the clip by itself:
    quarters agree       whether the four quarters give one home note.
    in some quarter      whether the label's home note is the likeliest in at least one quarter.
  From the shipped reader's 24 probabilities:
    the two likeliest    how the likeliest two keys are related (parallel, relative, neighbouring scales, further).
    the label's place    whether the label's key is the likeliest, second, third or lower.
  For MTG: the shop's genre of each clip (x9_mtg_genres.tsv).

HOW A DIFFERENCE IS JUDGED, FIXED NOW. For a measurement with a scale: the chance that a doubted clip scores higher
  than a clip shown a key (0.5 is no difference). The doubted clips "differ" on it when that chance is 0.60 or more,
  or 0.40 or less, on both club sets (MTG and GiantSteps Key). For a yes-or-no measurement: when the two groups'
  shares differ by 10 points or more, the same way, on both club sets. GTZAN is other music in 30-second clips and is
  shown beside them.

THE QUESTIONS, AND WHAT EACH ANSWER WOULD MEAN FOR THE TRIALS NOW RUNNING.
  1. Is there less pitched sound, or more drums-only time, in the doubted clips?
       Yes: the reader is short of notes to hear there. That favours taking the drums out of the input (X14) and
         weighing the song's moments (X15).
       No: those two answer a problem the doubted clips do not have more of.
  2. Do the notes fit a scale?
       Fewer notes in use: the music states too little of a scale; only the home note can be had, from the bass
         (X22), and the mode cannot be known, so "not sure" about the key is the right answer there.
       More notes in use, or the label's scale fits less often: notes outside the scale, noise or more than one key.
         No change of input mends that by itself; it calls for club music with labels (the labelling plan, X20) or
         learning from much more unlabelled audio (X24).
       Neither: the notes are there and fit; the trouble is which of them is home (questions 3 to 5).
  3. Is the home note in the bass?
       The bass reader is right on the doubted clips 10 points or more above Deckie: a separate view of the bass
         (X22) is strongly favoured, since even a crude one beats the model there.
       The bass reader is no better than Deckie there: the bass does not simply state the home note; X22 would have
         to learn something subtler, and is not favoured by this.
       More bass under 55 Hz in the doubted clips: part of what is missing lies below the model's input.
  4. Is the right answer in some moments and not others?
       On doubted clips where the whole clip's home note is wrong, the label's home note is the likeliest in some
         quarter for half of them or more: the answer is in the audio at some moments. That favours weighing moments
         (X15), reading them in order (X23) and the bar grid (X21), which says which moment is which.
       Under half, with the quarters agreeing: it is not a matter of which moments; those three are not favoured.
  5. How close is Deckie on the doubted clips?
       The label's key is the likeliest or second on half or more: Deckie is torn between the right key and one
         other, and a cue that breaks the tie is enough. Relatives and neighbouring scales as the usual pair point to
         cues for "which note is home" (X21, X22, X23); parallel pairs point to the mode (X25).
       The label's key is third or lower on more than half: Deckie does not hear the key at all there; that favours
         learning (X24, X20) over cues.
  6. Is the beat as strong and steady?
       As strong and steady as in shown clips: a bar grid can be found on the doubted clips, so X21 is at least
         usable there. Weaker or unsteady: the grid is missing where it is needed, and X21 is not favoured.
  7. Is it a few genres? (MTG)
       Genres with twice the overall share of doubted clips hold half of them or more: the weakness is by style;
         labelled or unlabelled music of those styles is what is missing (X20, X24).
       Spread: it is general.
  Not addressed by any measurement here: weights shared across the twelve keys (X17), and the lean that follows the
  style (X25), which is about the mode.

ADDED ON DEC 5, 2026, AFTER THE FIRST TABLES WERE SEEN, AND BEFORE THIS MEASUREMENT WAS MADE. The first tables showed
  that on the doubted clips the model's home note changes from one quarter of the clip to the next (the four quarters
  give one home note on about 3 percent of them, against 70 to 74 percent of the clips shown a key). That can mean
  two things, and the model's own readings cannot tell them apart.
  8. Does the music change, or does the model waver?
       notes steady       for each quarter of the clip, the 12 shares of the pitched sound by pitch class (as in
                          "notes in use"); the mean of the six correlations between quarters. No model is involved.
       The doubted clips' notes are less steady (by the same rule: the chance that a doubted clip scores higher than
         a shown one is 0.40 or less on both club sets): the music itself moves, so part of the doubt is honest, and
         what helps is reading the moments in order (X23) or weighing them (X15).
       As steady as in shown clips: the music holds still and the model wavers on it. Its hearing is not robust
         there; that favours learning from more audio or more labels (X24, X20) over another way of pooling moments.

  python kt_x26.py measure <folder x9_fetch.sh filled> [--jobs 4]   # needs the audio and letter X11's cache; writes x26_clips.tsv
  python kt_x26.py steady                                           # question 8: adds a column to x26_clips.tsv; needs the cache
  python kt_x26.py tables                                           # from x26_clips.tsv and the committed sheets alone"""
import os, sys, csv
import numpy as np
import kt

SHEET = os.path.join(kt.HERE, "x26_clips.tsv")
RESULTS = os.path.join(kt.HERE, "x26_doubted_clips_results.md")
BEGIN, END = "<!-- tables: written by kt_x26.py tables; begin -->", "<!-- tables: end -->"
SETS = ("MTG", "GiantSteps Key", "GTZAN"); CLUB = SETS[:2]
GROUPS = (("key", "shows a key"), ("home", "home note only"), ("none", "not sure"))
MAJOR = np.array([0, 2, 4, 5, 7, 9, 11])
home = lambda k: np.asarray(k) % 12
minor = lambda k: np.asarray(k) // 12
scale = lambda k: (home(k) + 3 * minor(k)) % 12
pct = lambda v: 100 * float(np.mean(v)) if len(v) else float("nan")
f1 = lambda x: "" if x != x else f"{x:.1f}"

# ------------------------------------------------------------------------------------------------ the clips
def sheets():
    """{set: rows} of the 2,709 clips: id, label y, Deckie's and Apple's keys, Deckie's answer, its 24 probabilities."""
    here = lambda f: list(csv.DictReader(open(os.path.join(kt.HERE, f)), delimiter="\t")); out = {}
    names = [kt.key_name(k) for k in range(24)]
    def put(name, rows, apple, probs):
        rows = [r for r in rows if kt.key_of(r["label"]) is not None and kt.key_of(apple(r)) is not None]
        P = np.array([[float(probs(r)[n]) for n in names] for r in rows]); top = np.array([kt.key_of(r["top_key"]) for r in rows])
        if (P.argmax(1) != top).sum() > 3: sys.exit(f"{name}: the probabilities and the likeliest key disagree")
        out[name] = {"ids": [r["id"] for r in rows], "y": np.array([kt.key_of(r["label"]) for r in rows]), "deckie": top,
                     "apple": np.array([kt.key_of(apple(r)) for r in rows]), "answer": np.array([r["answer"] for r in rows]), "P": P}
    mp = {r["id"]: r for r in here("x6_probs_mtg.tsv")}
    put("MTG", here("x5_same_songs.tsv"), lambda r: r["apple"], lambda r: mp[r["id"]])
    for name, sheet, ap in (("GiantSteps Key", "x9_gs_key.tsv", "x9_giantsteps_apple.tsv"), ("GTZAN", "x9_gtzan.tsv", "x9_gtzan_apple.tsv")):
        a = {r["id"]: r["apple"] for r in here(ap)}; put(name, here(sheet), lambda r: a.get(r["id"], ""), lambda r: r)
    return out

# ------------------------------------------------------------------------------------------------ the measurements
FIELDS = ("pitched", "notes", "best_scale", "above_bass", "below55", "bass_note", "bass_second", "beat", "tempo", "steady", "q1", "q2", "q3", "q4")
_flat = None

def from_spectrogram(L):
    from scipy.ndimage import median_filter
    m = np.expm1(L.astype(np.float32)); r = np.maximum(m - median_filter(m, size=(1, 25), mode="nearest"), 0); lo, hi = 14, 140   # the model's 126 bands
    tot = m[:, lo:hi].sum(1); live = tot > 0.01 * np.median(tot); s = r[live, lo:hi].sum(1) / tot[live]
    cdf = np.array([(s < t).mean() for t in np.linspace(0, 1, 101)]) if live.any() else np.ones(101)
    band = r[:, lo:hi].sum(0); ch = np.zeros(12)
    for b, v in enumerate(band):                                     # band 0 of the 148 is D; even bands are semitones, odd ones lie between two
        g = b + lo; k = (2 + g // 2) % 12
        if g % 2 == 0: ch[k] += v
        else: ch[k] += v / 2; ch[(k + 1) % 12] += v / 2
    ch = ch / max(ch.sum(), 1e-9); notes = float(np.exp(-(ch[ch > 0] * np.log(ch[ch > 0])).sum()))
    best = int(np.argmax([ch[(MAJOR + s_) % 12].sum() for s_ in range(12)]))
    return {"pitched": float(r[:, lo:hi].sum() / max(m[:, lo:hi].sum(), 1e-9)), "notes": notes, "best_scale": best,
            "above_bass": float(r[:, 62:hi].sum() / max(r[:, lo:hi].sum(), 1e-9))}, cdf, int(live.sum())

def from_audio(path, tuning):
    import soundfile as sf
    from scipy.signal import resample_poly
    from numpy.lib.stride_tricks import sliding_window_view as win
    y, sr = sf.read(path, dtype="float32", always_2d=True); y = y.mean(axis=1)
    if sr == 22050: y = resample_poly(y, 2, 1)
    elif sr != 44100:
        import librosa; y = librosa.resample(y, orig_sr=sr, target_sr=44100, res_type="soxr_hq")
    y11 = resample_poly(y, 1, 4).astype(np.float32); fps = 11025 / 128                       # the beat: onset curve at 86 a second
    mag = np.abs(np.fft.rfft(win(y11, 512)[::128] * np.hanning(512).astype(np.float32), axis=1)); flux = np.maximum(np.diff(np.log1p(100 * mag), axis=0), 0).sum(1)
    def tempo(f):
        f = f - f.mean(); n = len(f); ac = np.fft.irfft(np.abs(np.fft.rfft(f, 2 * n)) ** 2)[:n]
        if ac[0] <= 0 or n < 200: return 0.0, 0.0
        a, b = int(round(fps * 0.3)), int(round(fps * 1.0)); k = a + int(np.argmax(ac[a:b + 1])); return float(ac[k] / ac[0]), 60 * fps / k
    beat, bpm = tempo(flux); q = len(flux) // 4; parts = [tempo(flux[i * q:(i + 1) * q])[1] for i in range(4)]
    near = lambda t: bpm > 0 and t > 0 and min(abs(t / bpm - 1), abs(t / bpm - 2), abs(t / bpm - 0.5)) <= 0.04
    yb = resample_poly(y11, 1, 8).astype(np.float32); srb = 11025 / 8                        # the bass: 1,378 Hz, three-second windows
    S = np.abs(np.fft.rfft(win(yb, 4096)[::1024] * np.hanning(4096).astype(np.float32), axis=1)); f = np.arange(S.shape[1]) * srb / 4096
    e = lambda a, b: float((S[:, (f >= a) & (f < b)] ** 2).sum())
    sel = (f >= 27.5) & (f < 130.9); fs = f[sel]; B = S[:, sel]; pk = B.argmax(1); w = B[np.arange(len(B)), pk]; keep = w > 0.05 * np.median(w)
    pc = np.round(69 + 12 * np.log2(fs[pk] / 440) - tuning).astype(int) % 12; bass = np.bincount(pc[keep], weights=w[keep], minlength=12); order = np.argsort(-bass)
    return {"below55": e(27.5, 55) / max(e(27.5, 110), 1e-9), "bass_note": int(order[0]), "bass_second": int(order[1]),
            "beat": beat, "tempo": bpm, "steady": int(all(near(t) for t in parts))}

def quarters(L):
    import kt_cnn as C, kt_x4 as X4, kt_x11 as X11
    L126 = C.crop(L.astype(np.float32)); n = len(L126); out = {}
    for i in range(4):
        sc = X4.shipped_scores(L126[i * n // 4:(i + 1) * n // 4], _flat)
        if sc is None: out[f"q{i + 1}"] = -1; continue
        lp = sc - sc.max(); lp = lp - np.log(np.exp(lp).sum()); lp[12:] += X11.SHIPPED_LEAN; out[f"q{i + 1}"] = int(lp.argmax())
    return out

def one(item):
    name, cid, path, lpath, tuning = item; L = np.load(lpath)["L"]
    try:
        a, cdf, n = from_spectrogram(L); a.update(from_audio(path, tuning)); a.update(quarters(L)); return name, cid, a, cdf, n, None
    except Exception as ex: return name, cid, None, None, 0, str(ex)[:100]

def main_measure(x9, jobs):
    global _flat
    import torch, hashlib, multiprocessing as mp, kt_cnn as C, kt_x4 as X4, kt_x5 as X5, kt_x9 as X9, kt_x11 as X11
    torch.set_num_threads(1); model = C.Net(); model.load_state_dict(torch.load(X11.cache("x4_cnn_mix.pt"))); model.eval()
    half = X4.folded(model).astype("<f2"); _flat = half.astype(np.float32)
    if hashlib.sha256(half.tobytes()).hexdigest() != X5.MODEL_SHA256: sys.exit("the cached model is not the shipped file")
    S = sheets(); todo = []; gt = X9.gtzan_recordings(x9)
    for name, src in (("MTG", "mtg"), ("GiantSteps Key", "gs")):
        paths = {str(c["id"]): c["path"] for c in kt.load(src)}
        for cid in S[name]["ids"]:
            fp = os.path.join(kt.CACHE, "feat", cid + ".npz"); todo.append((name, cid, paths[cid], fp, float(np.load(fp)["tuning"])))
    for cid in S["GTZAN"]["ids"]: todo.append(("GTZAN", cid, gt[cid], X11.cache(f"x11_gtzan/{cid}.npz"), 0.0))
    with mp.get_context("fork").Pool(jobs) as pool: res = pool.map(one, todo, chunksize=8)
    bad = [(r[0], r[1], r[5]) for r in res if r[5]]
    if bad: sys.exit(f"not measured: {len(bad)} {bad[:5]}")
    cdf = sum(r[3] * r[4] for r in res) / sum(r[4] for r in res); grid = np.linspace(0, 1, 101); cut = int(np.argmax(cdf >= 0.2))   # the lowest fifth of all moments
    print(f"moments in the lowest fifth by pitched share: under {grid[cut]:.2f}", flush=True)
    with open(SHEET, "w") as f:
        f.write("set\tid\tdrums_only\t" + "\t".join(FIELDS) + "\n")
        for name, cid, a, c, n, _ in res:
            f.write(f"{name}\t{cid}\t{c[cut]:.4f}\t" + "\t".join(str(a[k]) if isinstance(a[k], int) else f"{a[k]:.4f}" for k in FIELDS) + "\n")
    print(f"{len(res)} clips measured -> {SHEET}")

def notes_steady(L):
    """Question 8: the mean correlation between the four quarters' 12 shares of pitched sound."""
    from scipy.ndimage import median_filter
    m = np.expm1(L.astype(np.float32)); r = np.maximum(m - median_filter(m, size=(1, 25), mode="nearest"), 0)[:, 14:140]; n = len(r); ch = np.zeros((4, 12))
    for i in range(4):
        band = r[i * n // 4:(i + 1) * n // 4].sum(0)
        for b, v in enumerate(band):
            g = b + 14; k = (2 + g // 2) % 12
            if g % 2 == 0: ch[i, k] += v
            else: ch[i, k] += v / 2; ch[i, (k + 1) % 12] += v / 2
    if (ch.sum(1) <= 0).any(): return float("nan")
    c = np.corrcoef(ch); return float(c[np.triu_indices(4, 1)].mean())

def main_steady():
    import kt_x11 as X11
    rows = list(csv.DictReader(open(SHEET), delimiter="\t")); cols = [c for c in rows[0] if c != "notes_steady"] + ["notes_steady"]
    for r in rows:
        fp = X11.cache(f"x11_gtzan/{r['id']}.npz") if r["set"] == "GTZAN" else os.path.join(kt.CACHE, "feat", r["id"] + ".npz"); r["notes_steady"] = f"{notes_steady(np.load(fp)['L']):.4f}"
    with open(SHEET, "w") as f:
        f.write("\t".join(cols) + "\n")
        for r in rows: f.write("\t".join(r[c] for c in cols) + "\n")
    print(f"notes steady added for {len(rows)} clips")

# ------------------------------------------------------------------------------------------------ the tables
def chance_higher(a, b):
    """The chance that a value drawn from a is higher than one from b (ties count half)."""
    from scipy.stats import rankdata
    if not len(a) or not len(b): return float("nan")
    r = rankdata(np.concatenate([a, b])); return float((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)))

def kind(a, b):
    a, b = np.asarray(a), np.asarray(b); d = (7 * (scale(a) - scale(b))) % 12; w = np.minimum(d, 12 - d)
    return np.where(a == b, 0, np.where(home(a) == home(b), 1, np.where(w == 0, 2, np.where(w == 1, 3, 4))))

def main_tables():
    S = sheets(); M = {}
    for r in csv.DictReader(open(SHEET), delimiter="\t"): M[r["set"], r["id"]] = r
    for n in SETS:
        D = S[n]
        for k in ("drums_only", "notes_steady") + FIELDS: D[k] = np.array([float(M[n, i][k]) for i in D["ids"]])
        D["dh"] = home(D["deckie"]) == home(D["y"]); D["ah"] = home(D["apple"]) == home(D["y"])
        D["scale_fits"] = D["best_scale"] == scale(D["y"]); D["bass_right"] = D["bass_note"] == home(D["y"])
        Q = np.stack([D[f"q{i}"] for i in (1, 2, 3, 4)], 1).astype(int); D["Q"] = Q
        D["q_agree"] = np.array([len(set(home(q[q >= 0]))) == 1 for q in Q]); D["q_some"] = np.array([(home(q[q >= 0]) == home(y)).any() for q, y in zip(Q, D["y"])])
    g = lambda D, a: D["answer"] == a
    out = ["### The groups", "", "| Set | Group | Clips | Deckie: home note right | Apple: home note right |", "|---|---|---:|---:|---:|"]
    for n in SETS:
        for a, label in GROUPS: s = g(S[n], a); out.append(f"| {n} | Deckie {label} | {int(s.sum())} | {pct(S[n]['dh'][s]):.1f} | {pct(S[n]['ah'][s]):.1f} |")
    verdicts = {}
    # measurements with a scale
    scaled = (("pitched", "Pitched share, percent", 100), ("drums_only", "Drums-only moments, percent of the clip", 100), ("notes", "Notes in use", 1), ("above_bass", "Pitched sound above 220 Hz, percent", 100),
              ("below55", "Bass energy under 55 Hz, percent of the bass", 100), ("beat", "Beat strength, 0 to 100", 100), ("tempo", "Tempo found, beats a minute", 1),
              ("notes_steady", "Notes steady between quarters, 0 to 100 (question 8, added later)", 100))
    out += ["", "### Measurements with a scale: the middle clip of each group", "",
            "\"Chance higher\" is the chance that a not-sure clip scores higher than a clip shown a key; 0.50 is no difference.", "",
            "| Measurement | Set | Deckie shows a key | home note only | not sure | chance higher | not sure, Apple has the home note | not sure, Apple has not | differs by the rule |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for k, label, mul in scaled:
        ch = {}
        for n in SETS:
            D = S[n]; med = lambda s: f"{mul * float(np.median(D[k][s])):.1f}" if s.any() else ""; ns = g(D, "none"); ch[n] = chance_higher(D[k][ns], D[k][g(D, "key")])
        dif = all(ch[n] >= 0.60 for n in CLUB) or all(ch[n] <= 0.40 for n in CLUB); verdicts[k] = (dif, ch)
        for n in SETS:
            D = S[n]; med = lambda s: f"{mul * float(np.median(D[k][s])):.1f}" if s.any() else ""; ns = g(D, "none")
            out.append(f"| {label} | {n} | {med(g(D, 'key'))} | {med(g(D, 'home'))} | {med(ns)} | {ch[n]:.2f} | {med(ns & D['ah'])} | {med(ns & ~D['ah'])} | {('yes' if dif else 'no') if n == 'MTG' else ''} |")
    # yes-or-no measurements
    yesno = (("scale_fits", "The seven strongest notes are the label's scale"), ("bass_right", "The bass note is the label's home note"), ("steady", "Tempo steady across the four quarters"), ("q_agree", "The four quarters give one home note"),
             ("q_some", "The label's home note is the likeliest in some quarter"))
    out += ["", "### Yes-or-no measurements: percent of each group", "", "| Measurement | Set | Deckie shows a key | home note only | not sure | not sure less shown, points | not sure, Apple has the home note | not sure, Apple has not | differs by the rule |", "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for k, label in yesno:
        df = {n: pct(S[n][k][g(S[n], "none")]) - pct(S[n][k][g(S[n], "key")]) for n in SETS}; dif = all(df[n] >= 10 for n in CLUB) or all(df[n] <= -10 for n in CLUB); verdicts[k] = (dif, df)
        for n in SETS:
            D = S[n]; ns = g(D, "none")
            out.append(f"| {label} | {n} | {pct(D[k][g(D, 'key')]):.1f} | {pct(D[k][g(D, 'home')]):.1f} | {pct(D[k][ns]):.1f} | {df[n]:+.1f} | {f1(pct(D[k][ns & D['ah']]))} | {f1(pct(D[k][ns & ~D['ah']]))} | {('yes' if dif else 'no') if n == 'MTG' else ''} |")
    # question 3: the bass reader
    out += ["", "### Question 3: the home note from three readers", "", "The bass reader answers with the strongest low note. \"Bass first or second\" counts the second strongest low note as well.", "",
            "| Set | Group | Clips | Deckie | Apple | The bass reader | Bass first or second | Bass reader right where Deckie is wrong | Bass reader, less Deckie, points |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    bass_gain = {}
    for n in SETS:
        D = S[n]; two = D["bass_right"] | (D["bass_second"] == home(D["y"]))
        for a, label in GROUPS:
            s = g(D, a); gain = pct(D["bass_right"][s]) - pct(D["dh"][s])
            if a == "none": bass_gain[n] = gain
            out.append(f"| {n} | Deckie {label} | {int(s.sum())} | {pct(D['dh'][s]):.1f} | {pct(D['ah'][s]):.1f} | {pct(D['bass_right'][s]):.1f} | {pct(two[s]):.1f} | {f1(pct(D['bass_right'][s & ~D['dh']]))} | {gain:+.1f} |")
    # question 4: quarters
    out += ["", "### Question 4: the doubted clips whose home note Deckie has wrong, read a quarter at a time", "",
            "For comparison (added after the first tables were seen): how often any one other note, neither the label's home note nor the whole clip's answer, is the likeliest in some quarter.", "",
            "| Set | Not-sure clips with the home note wrong | The label's home note is the likeliest in some quarter, percent | in two quarters or more | Any one other note, in some quarter | The four quarters give one home note |", "|---|---:|---:|---:|---:|---:|"]
    some = {}
    for n in SETS:
        D = S[n]; s = g(D, "none") & ~D["dh"]; cnt = np.array([(home(q[q >= 0]) == home(y)).sum() for q, y in zip(D["Q"], D["y"])])
        other = [np.mean([(home(q[q >= 0]) == h).any() for h in range(12) if h != home(y) and h != home(d)]) for q, y, d in zip(D["Q"][s], D["y"][s], D["deckie"][s])]
        some[n] = pct(cnt[s] >= 1); out.append(f"| {n} | {int(s.sum())} | {some[n]:.1f} | {pct(cnt[s] >= 2):.1f} | {pct(other):.1f} | {pct(D['q_agree'][s]):.1f} |")
    # question 5: how close
    out += ["", "### Question 5: how close Deckie is, from its 24 probabilities", "",
            "| Set | Group | Clips | The label's key is the likeliest | second | third | lower | likeliest or second | The likeliest two keys are: parallel | relatives | neighbouring scales | further |", "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    top2 = {}; pair = {}
    for n in SETS:
        D = S[n]; order = np.argsort(-D["P"], axis=1); rank = np.array([int(np.where(o == y)[0][0]) for o, y in zip(order, D["y"])]); kd = kind(order[:, 0], order[:, 1])
        for a, label in GROUPS:
            s = g(D, a)
            if a == "none": top2[n] = pct(rank[s] <= 1); pair[n] = [pct(kd[s] == i) for i in (1, 2, 3, 4)]
            out.append(f"| {n} | Deckie {label} | {int(s.sum())} | {pct(rank[s] == 0):.1f} | {pct(rank[s] == 1):.1f} | {pct(rank[s] == 2):.1f} | {pct(rank[s] >= 3):.1f} | {pct(rank[s] <= 1):.1f} | " + " | ".join(f"{pct(kd[s] == i):.1f}" for i in (1, 2, 3, 4)) + " |")
    # question 7: genre
    genre = {r["id"]: r["genre"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x9_mtg_genres.tsv")), delimiter="\t")}; D = S["MTG"]; gn = np.array([genre.get(i, "") for i in D["ids"]]); ns = g(D, "none"); overall = pct(ns)
    out += ["", "### Question 7: MTG by the shop's genre", "", f"Not sure on {overall:.1f} percent of all MTG clips. Genres with 25 clips or more.", "",
            "| Genre | Clips | Not sure, percent | Share of all not-sure clips | Deckie: home note right | Apple: home note right |", "|---|---:|---:|---:|---:|---:|"]
    heavy = 0
    for name in sorted(set(gn), key=lambda x: -int((gn == x).sum())):
        s = gn == name
        if pct(ns[s]) >= 2 * overall: heavy += int((ns & s).sum())
        if s.sum() >= 25: out.append(f"| {name or '(none given)'} | {int(s.sum())} | {pct(ns[s]):.1f} | {100 * (ns & s).sum() / ns.sum():.1f} | {pct(D['dh'][s]):.1f} | {pct(D['ah'][s]):.1f} |")
    # verdicts
    v = verdicts; yn = lambda b: "yes" if b else "no"; cl = lambda d: ", ".join(f"{n} {d[n]:.2f}" for n in CLUB); pl = lambda d: ", ".join(f"{n} {d[n]:+.1f}" for n in CLUB)
    out += ["", "### The answers, by the rules written beforehand", "",
            f"1. **Less pitched sound, or more drums-only time?** Pitched share differs: {yn(v['pitched'][0])} (chance higher: {cl(v['pitched'][1])}). Drums-only moments differ: {yn(v['drums_only'][0])} ({cl(v['drums_only'][1])}).",
            f"2. **Do the notes fit a scale?** Notes in use differ: {yn(v['notes'][0])} ({cl(v['notes'][1])}). The label's scale fits less or more often: {yn(v['scale_fits'][0])} (not sure less shown, points: {pl(v['scale_fits'][1])}).",
            f"3. **Is the home note in the bass?** The bass reader against Deckie on the not-sure clips, points: {', '.join(f'{n} {bass_gain[n]:+.1f}' for n in SETS)}: "
            + ("10 points or more above on both club sets: a view of the bass is strongly favoured." if all(bass_gain[n] >= 10 for n in CLUB) else "no better than Deckie on both club sets: the bass does not simply state the home note." if all(bass_gain[n] <= 0 for n in CLUB) else "between the two rules: some help, not decisive.")
            + f" Bass under 55 Hz differs: {yn(v['below55'][0])} ({cl(v['below55'][1])}). Pitched sound above the bass differs: {yn(v['above_bass'][0])} ({cl(v['above_bass'][1])}).",
            f"4. **Is the right answer in some moments?** Among not-sure clips with the home note wrong, the label's home note is the likeliest in some quarter on {', '.join(f'{n} {some[n]:.1f} percent' for n in SETS)}: "
            + ("half or more on both club sets: the answer is in the audio at some moments." if all(some[n] >= 50 for n in CLUB) else "under half on both club sets: not a matter of which moments." if all(some[n] < 50 for n in CLUB) else "half or more on one club set only.")
            + f" The quarters agree less or more often: {yn(v['q_agree'][0])} ({pl(v['q_agree'][1])}).",
            f"5. **How close is Deckie?** On not-sure clips the label's key is the likeliest or second on {', '.join(f'{n} {top2[n]:.1f} percent' for n in SETS)}: "
            + ("half or more on both club sets: a cue that breaks the tie would be enough." if all(top2[n] >= 50 for n in CLUB) else "under half on both club sets: Deckie does not hear the key there." if all(top2[n] < 50 for n in CLUB) else "half or more on one club set only.")
            + " The likeliest two keys there (parallel, relatives, neighbouring scales, further), percent: " + "; ".join(f"{n} " + ", ".join(f"{x:.0f}" for x in pair[n]) for n in SETS) + ".",
            f"6. **Is the beat as strong and steady?** Beat strength differs: {yn(v['beat'][0])} ({cl(v['beat'][1])}). Tempo steady differs: {yn(v['steady'][0])} ({pl(v['steady'][1])}).",
            f"8. **Does the music change, or does the model waver?** (added after the first tables) Notes steady differs: {yn(v['notes_steady'][0])} ({cl(v['notes_steady'][1])}): "
            + ("the doubted clips' notes are less steady: the music itself moves." if v['notes_steady'][0] and all(v['notes_steady'][1][n] <= 0.40 for n in CLUB) else "the notes are as steady as in shown clips: the music holds still and the model wavers on it." if not v['notes_steady'][0] else "the doubted clips' notes are steadier."),
            f"7. **A few genres?** Genres with twice the overall share of not-sure clips hold {100 * heavy / ns.sum():.1f} percent of them: " + ("half or more: the weakness is by style." if heavy >= ns.sum() / 2 else "under half: it is spread."), ""]
    body = "\n".join(out) + "\n"; print(body)
    s = open(RESULTS).read() if os.path.exists(RESULTS) else ""
    s = s[:s.index(BEGIN) + len(BEGIN)] + "\n\n" + body + "\n" + s[s.index(END):] if BEGIN in s and END in s else s + f"\n{BEGIN}\n\n{body}\n{END}\n"
    open(RESULTS, "w").write(s)

if __name__ == "__main__":
    a = sys.argv
    if a[1] == "measure": main_measure(a[2], int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4)
    elif a[1] == "steady": main_steady()
    elif a[1] == "tables": main_tables()
