# Key trial X25: a lean toward minor that follows the style of the music

Dec 5, 2026. Evaluation only: nothing was trained, and the key model is the shipped file. The kinds of music, the rule
that sorts songs into them, the share of minor assumed for each, the readers, the measures and the bar a rule must
clear were written at the top of `kt_x25.py` and pushed (commit 0bb8d42) before YAMNet was run on any test clip and
before any reader was scored. The tables below are written by `python kt_x25.py score`; the per-clip sheet is
`x25_clips.tsv` (id, set, the kind the rule gave, YAMNet's two group scores, the lean used).

## The answer in short

- **By the bar fixed beforehand, the style-following lean is not better than the shipped lean.** Over the 2,709
  clips Apple has read it gets 64.2 percent of keys right against 63.3 (+0.9 points, interval +0.1 to +1.7), but
  GTZAN falls by 1.3 points (66.4 to 65.1), more than the half point allowed.
- **The club half works; the other half does not.** On the two club sets it gains 1.8 (MTG) and 2.0 (GiantSteps Key)
  points over the shipped lean, more than the club lean for every song does (1.1 and 1.2). On GTZAN the share it
  assumes for non-club music (42.2 percent minor, from FMAK) is far below GTZAN's own labels (56.8), so it answers
  major too often there (48.1 percent of answers minor against 56.8 of labels).
- **Apple is still ahead.** Keys right on every clip: 64.2 against Apple's 67.8. On the keys shown at 0.5: 0.9
  points behind Apple (interval -2.6 to +0.8), against 1.5 behind for the shipped lean.
- **This is habit, not hearing.** The lean changes what the reader assumes about the mode, not what it hears. The
  home note moves a little (pooled 73.9 to 74.1; MTG +0.7, GTZAN -1.0), through relative mistakes (C major and A
  minor share a scale, so leaning toward minor can move the answer's home note too).

## What Deckie's style reading is

Read from `core/` on Dec 5, 2026:

- The engine runs Google's YAMNet audio tagger (`DeckieInference/VocalTagging.swift`, an ONNX export of the published
  weights by `core/Tools/export_yamnet.py`) over the whole song at 16 kHz, in patches of 0.96 seconds every 0.48.
  Each patch gives **521 class scores** (AudioSet's classes, about forty of them named styles of music: house,
  techno, trance, drum and bass, dubstep, pop, rock, hip hop, jazz, blues, country, reggae, metal, disco and more)
  and a **1,024-number embedding**.
- The crate's `style` block is the mean of the embeddings scaled to unit length (`meanEmbedding`).
  `PairScoring.styleTerm` compares two songs' style vectors to say "same style", "related style" or "different style".
- **On its own the stored style vector cannot say what kind of music a song is.** It is an unlabelled point: it says
  how alike two songs sound, not what they are, and its length was discarded, so YAMNet's classifier cannot be
  re-applied to it exactly.
- **YAMNet's class scores can.** They are computed for every patch at analysis time already
  (`VocalPatches.classScores`) and used for the vocal readings, but only the vocal classes' are kept.
- **The small addition this rule needs:** keep, per song, the mean over its patches of 41 of YAMNet's style classes.
  No new model and no new training; an average of numbers the engine already computes. Tempo was not needed.

## What I built, and why

**Two kinds and "unclear".** For a song, each class's score is its mean over the song's patches. The club score is
the largest of six classes (house, techno, dubstep, drum and bass, trance, electronic dance music); the other score
the largest of 35 non-electronic styles (pop, hip hop, the rock family, R&B, soul, reggae, country, funk, folk,
jazz, disco, classical, blues and regional styles). "Electronic music", "electronica", "dance music", "ambient" and
"new age" are in neither group, because they span both kinds. A song is **club** when its club score is at least
twice its other score (and at least 0.02), **other** when the reverse holds, and **unclear** otherwise. Two kinds,
because each needs a share from a source outside the test sets, and more kinds means more sources and more
chances to sort wrongly. The ratio and floor were set without looking at any clip.

**The share of minor for each kind, and where it comes from.** Counted from **FMAK** (Zenodo 10719860: 5,489 Free
Music Archive songs with a key labelled by a person; labels CC BY 4.0) joined with the Free Music Archive's own genre
tags (`fma_metadata.zip`, the uploaders' tags). None of the three test sets is in it.

| Kind | Which FMAK songs | Songs | Minor | Share assumed | 95 percent interval |
|---|---|---:|---:|---:|---:|
| club | genres include Techno, House, Dance, Drum & Bass, Dubstep or Jungle | 253 | 198 | 78.3 | 73.2 to 83.3 |
| other | top-level genre Rock, Pop, Hip-Hop, Folk, Soul-RnB, Blues, Jazz, Country, Classical, International, Old-Time / Historic or Easy Listening, and not Electronic, Experimental, Instrumental or Spoken | 2,955 | 1,248 | 42.2 | 40.5 to 44.0 |
| unclear | the shipped lean (letter X4, `x4_lean.json`: the reader's own answers on openly licensed electronic music) | | | 55.2 | |

The club lean read for comparison (65.6) is letter X4's club share, from the reader's own answers on netlabel club
excerpts, not from human labels.

**How the lean is applied.** As the shipped reader applies it (`LearnedKey.swift`, step 4): a share s in place of
55.2 adds (logit(s) - logit(0.552)) / temperature to the minor keys' log-probabilities of the stored probabilities,
which are renormalised (`kt_x19.py`'s `relean`). The key model was not run again; the audio was read only for
YAMNet. The code reproduces X19's figures for the shipped lean (63.3) and reads 64.0 for the club lean against
X19's 63.9 (X19 read a Python copy of the model that differs from the Swift core on one clip).

## What can be said

1. **Following the style is worth points on club music.** On MTG and GiantSteps Key the rule sends 56 to 62 percent
   of clips to club and assumes 78 percent minor for them; keys right rise 1.8 and 2.0 points, with intervals clear
   of zero, and more than the club lean for every song gives. On GiantSteps Key it closes 2.0 of the 3.5 points that
   knowing the set's own share would give.
2. **It fails on GTZAN because the share for "other" music does not match GTZAN's labels.** The rule sorts GTZAN
   well (81 percent other, 0.5 percent club), but FMAK's non-club songs are 42 percent minor and GTZAN's are 57. The
   gap is in a few genres: GTZAN labels 97 percent of its blues and 96 percent of its metal minor, and the rule
   lowers the lean on exactly those (blues 37.8 to 35.7 keys right, metal 67.7 to 63.4). Either FMAK and GTZAN's
   labellers count differently (blues over a major chord with a flat seventh can be heard either way), or the music
   in the two collections differs. One share for all non-club music is too coarse.
3. **The ceiling from each set's genre labels is 65.9 (+2.7)**, three times what this rule gives and close to what
   Apple gets on GTZAN (70.2 against 69.1 there). So a lean that follows the style finely enough could be worth
   about as much as Apple's lead from leaning. That ceiling uses the test labels themselves; it is not reachable as
   it stands.
4. **Hearing or habit: habit.** Nothing here helps the reader hear the music better. The mode stays as well heard as
   before (mean of major- and minor-labelled songs 85.0 against 84.7) and the gain is in what is assumed. That is
   the same thing Apple appears to do. The home note, which is where X19 put most of Apple's lead, is not touched.
5. **What it would take to ship.** In the engine: keep the mean of the 41 style classes per song (a few lines beside
   `meanEmbedding`), make YAMNet run before the key reader, and let `LearnedKey`'s lean be set per song instead of
   once per model. When YAMNet's model is not present (it is fetched separately and the analyser runs without it),
   every song is "unclear" and gets today's lean, so nothing gets worse. YAMNet is a small network made for phones
   and Deckie already runs it. But **this rule should not ship as it is**: it fails its own bar on non-club music.
   A version that changes only club songs and leaves other songs at the shipped lean is the obvious next candidate;
   it was not fixed beforehand, so it is not scored here. It should be fixed in advance and tested on clips no
   letter has used (for example letter X20's sealed batch, once labelled), not chosen on these.

## What I could not verify

- **YAMNet as Deckie runs it.** The style classes were computed with Google's published TensorFlow model and feature
  code (weights and source checked against the SHA-256 values in `export_yamnet.py`), with ffmpeg resampling to
  16 kHz, not with Deckie's ONNX export and Swift front end. The export's own check says they agree to 1e-4 on
  synthetic music; that was not re-run on these files.
- **Whole songs against previews.** The engine reads whole songs; the test clips are two-minute previews (MTG,
  GiantSteps Key) and 30-second excerpts (GTZAN). The kind could differ on a whole song.
- **How FMAK's labels were made**, and how reliable the Free Music Archive's genre tags are (they are the uploaders').
  The 78.3 percent club share rests on 253 songs.
- **Why GTZAN's blues and metal are labelled almost all minor**, and whether FMAK's labellers would agree.
- **Whether Deckie runs YAMNet on the phone app** as well as on the desk; the engine code runs it where its model is
  present, which was not checked per app.
- **One rule, one ratio, one floor.** No other sorting was tried, by design.
- **MTG and GiantSteps Key have been looked at in many letters.** These results describe them; they are not a fresh
  test.

## Tables

<!-- tables: written by kt_x25.py score; begin -->

### (a) to (c): every clip given a key

| Set | Reader | Keys right | Change from the shipped lean, points (interval) | Home note right | Mode right given the home note: major-labelled | minor-labelled | mean of the two | Answers minor (labels minor) | Apple: keys right |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG, 1,270 | shipped lean (55.2) | 61.0 |  | 75.0 | 76.2 | 83.8 | 80.0 | 62.4 (69.6) | 65.2 |
| MTG, 1,270 | club lean (65.6), every song | 62.1 | +1.1 (-0.1 to +2.3) | 74.9 | 70.8 | 88.4 | 79.6 | 68.2 (69.6) | 65.2 |
| MTG, 1,270 | style-following lean (this trial) | 62.8 | +1.8 (+0.6 to +3.1) | 75.7 | 70.8 | 88.7 | 79.8 | 68.0 (69.6) | 65.2 |
| MTG, 1,270 | ceiling only: each set's genre labels | 62.8 | +1.7 (+0.3 to +3.1) | 74.9 | 69.2 | 90.4 | 79.8 | 69.9 (69.6) | 65.2 |
| MTG, 1,270 | ceiling only: each set's own share | 62.4 | +1.3 (+0.1 to +2.6) | 74.7 | 69.6 | 89.6 | 79.6 | 69.7 (69.6) | 65.2 |
| GiantSteps Key, 603 | shipped lean (55.2) | 63.7 |  | 69.7 | 68.4 | 95.0 | 81.7 | 77.4 (84.6) | 71.5 |
| GiantSteps Key, 603 | club lean (65.6), every song | 64.8 | +1.2 (+0.3 to +2.2) | 70.5 | 67.2 | 95.9 | 81.6 | 79.6 (84.6) | 71.5 |
| GiantSteps Key, 603 | style-following lean (this trial) | 65.7 | +2.0 (+0.8 to +3.3) | 70.3 | 67.3 | 97.3 | 82.3 | 81.6 (84.6) | 71.5 |
| GiantSteps Key, 603 | ceiling only: each set's genre labels | 66.7 | +3.0 (+1.5 to +4.6) | 70.6 | 65.5 | 98.7 | 82.1 | 84.9 (84.6) | 71.5 |
| GiantSteps Key, 603 | ceiling only: each set's own share | 67.2 | +3.5 (+1.8 to +5.1) | 70.6 | 65.5 | 99.5 | 82.5 | 85.6 (84.6) | 71.5 |
| GTZAN, 836 | shipped lean (55.2) | 66.4 |  | 75.5 | 91.3 | 85.2 | 88.2 | 54.4 (56.8) | 69.1 |
| GTZAN, 836 | club lean (65.6), every song | 66.1 | -0.2 (-1.3 to +0.8) | 74.5 | 89.9 | 87.8 | 88.9 | 57.9 (56.8) | 69.1 |
| GTZAN, 836 | style-following lean (this trial) | 65.1 | -1.3 (-2.6 to 0.0) | 74.5 | 93.8 | 81.7 | 87.7 | 48.1 (56.8) | 69.1 |
| GTZAN, 836 | ceiling only: each set's genre labels | 70.2 | +3.8 (+2.2 to +5.6) | 76.1 | 92.8 | 91.9 | 92.3 | 56.3 (56.8) | 69.1 |
| GTZAN, 836 | ceiling only: each set's own share | 66.4 | 0.0 (0.0 to 0.0) | 75.5 | 91.3 | 85.2 | 88.2 | 54.7 (56.8) | 69.1 |
| All, 2,709 | shipped lean (55.2) | 63.3 |  | 73.9 | 82.2 | 87.2 | 84.7 | 63.3 (69.0) | 67.8 |
| All, 2,709 | club lean (65.6), every song | 64.0 | +0.7 (0.0 to +1.4) | 73.8 | 78.9 | 90.3 | 84.6 | 67.6 (69.0) | 67.8 |
| All, 2,709 | style-following lean (this trial) | 64.2 | +0.9 (+0.1 to +1.7) | 74.1 | 80.8 | 89.3 | 85.0 | 64.9 (69.0) | 67.8 |
| All, 2,709 | ceiling only: each set's genre labels | 65.9 | +2.7 (+1.8 to +3.6) | 74.3 | 79.6 | 93.0 | 86.3 | 69.1 (69.0) | 67.8 |
| All, 2,709 | ceiling only: each set's own share | 64.7 | +1.4 (+0.7 to +2.1) | 74.0 | 79.1 | 91.2 | 85.1 | 68.6 (69.0) | 67.8 |

### (d): as shipped, at 0.5: the keys shown, against Apple on the same clips

| Set | Reader | Clips | Shown a key, percent | Shown and right, reader | Apple on the same clips | Reader minus Apple, points | 95 percent interval | Only the reader right | Only Apple right | Sign test, p |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG, 1,270 | shipped lean (55.2) | 1,270 | 73.1 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| MTG, 1,270 | club lean (65.6), every song | 1,270 | 73.2 | 71.2 | 72.2 | -1.0 | -3.7 to +1.7 | 82 | 91 | 0.543 |
| MTG, 1,270 | style-following lean (this trial) | 1,270 | 73.6 | 71.1 | 71.8 | -0.6 | -3.3 to +2.0 | 77 | 83 | 0.693 |
| MTG, 1,270 | ceiling only: each set's genre labels | 1,270 | 74.7 | 72.1 | 72.1 | 0.0 | -2.6 to +2.7 | 83 | 83 | 1.000 |
| MTG, 1,270 | ceiling only: each set's own share | 1,270 | 74.5 | 71.4 | 72.4 | -1.1 | -3.8 to +1.7 | 82 | 92 | 0.495 |
| GiantSteps Key, 603 | shipped lean (55.2) | 603 | 80.1 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| GiantSteps Key, 603 | club lean (65.6), every song | 603 | 79.9 | 73.9 | 77.0 | -3.1 | -6.0 to -0.2 | 19 | 34 | 0.053 |
| GiantSteps Key, 603 | style-following lean (this trial) | 603 | 80.6 | 74.7 | 77.2 | -2.5 | -5.3 to +0.4 | 19 | 31 | 0.119 |
| GiantSteps Key, 603 | ceiling only: each set's genre labels | 603 | 82.3 | 74.4 | 76.6 | -2.2 | -4.8 to +0.6 | 19 | 30 | 0.152 |
| GiantSteps Key, 603 | ceiling only: each set's own share | 603 | 83.1 | 74.5 | 75.8 | -1.4 | -4.0 to +1.4 | 20 | 27 | 0.382 |
| GTZAN, 836 | shipped lean (55.2) | 836 | 72.4 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| GTZAN, 836 | club lean (65.6), every song | 836 | 73.0 | 76.9 | 75.9 | +1.0 | -2.3 to +4.3 | 55 | 49 | 0.624 |
| GTZAN, 836 | style-following lean (this trial) | 836 | 72.1 | 76.0 | 76.0 | 0.0 | -3.0 to +3.2 | 46 | 46 | 1.000 |
| GTZAN, 836 | ceiling only: each set's genre labels | 836 | 77.3 | 79.4 | 75.2 | +4.2 | +0.8 to +7.4 | 75 | 48 | 0.019 |
| GTZAN, 836 | ceiling only: each set's own share | 836 | 72.0 | 76.9 | 76.2 | +0.7 | -2.7 to +4.0 | 52 | 48 | 0.764 |
| All, 2,709 | shipped lean (55.2) | 2,709 | 74.4 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| All, 2,709 | club lean (65.6), every song | 2,709 | 74.6 | 73.5 | 74.4 | -0.9 | -2.6 to +0.8 | 156 | 174 | 0.349 |
| All, 2,709 | style-following lean (this trial) | 2,709 | 74.7 | 73.4 | 74.3 | -0.9 | -2.6 to +0.8 | 142 | 160 | 0.328 |
| All, 2,709 | ceiling only: each set's genre labels | 2,709 | 77.2 | 74.9 | 74.1 | +0.8 | -1.0 to +2.5 | 177 | 161 | 0.415 |
| All, 2,709 | ceiling only: each set's own share | 2,709 | 75.6 | 73.7 | 74.4 | -0.6 | -2.3 to +1.1 | 154 | 167 | 0.503 |

Split by the label's mode (clips shown a key):

| Set | Reader | Label | Shown clips | Reader right | Apple right | Reader minus Apple (interval) | Sign test, p |
|---|---|---|---:|---:|---:|---:|---:|
| MTG, 1,270 | shipped lean (55.2) | major | 298 | 66.1 | 45.6 | +20.5 (+15.1 to +26.2) | under 0.0001 |
| MTG, 1,270 | shipped lean (55.2) | minor | 630 | 71.7 | 83.3 | -11.6 (-14.8 to -8.4) | under 0.0001 |
| MTG, 1,270 | club lean (65.6), every song | major | 285 | 60.4 | 46.3 | +14.0 (+8.4 to +19.6) | under 0.0001 |
| MTG, 1,270 | club lean (65.6), every song | minor | 645 | 76.0 | 83.6 | -7.6 (-10.5 to -4.7) | under 0.0001 |
| MTG, 1,270 | style-following lean (this trial) | major | 291 | 58.4 | 46.0 | +12.4 (+7.2 to +17.5) | under 0.0001 |
| MTG, 1,270 | style-following lean (this trial) | minor | 644 | 76.9 | 83.4 | -6.5 (-9.5 to -3.6) | under 0.0001 |
| MTG, 1,270 | ceiling only: each set's genre labels | major | 287 | 59.2 | 46.0 | +13.2 (+7.7 to +18.8) | under 0.0001 |
| MTG, 1,270 | ceiling only: each set's genre labels | minor | 662 | 77.6 | 83.4 | -5.7 (-8.8 to -2.9) | 0.0001 |
| MTG, 1,270 | ceiling only: each set's own share | major | 286 | 58.7 | 45.8 | +12.9 (+7.0 to +18.5) | under 0.0001 |
| MTG, 1,270 | ceiling only: each set's own share | minor | 660 | 76.8 | 83.9 | -7.1 (-10.0 to -4.2) | under 0.0001 |
| GiantSteps Key, 603 | shipped lean (55.2) | major | 73 | 52.1 | 45.2 | +6.8 (-1.4 to +16.4) | 0.227 |
| GiantSteps Key, 603 | shipped lean (55.2) | minor | 410 | 76.8 | 83.2 | -6.3 (-9.8 to -2.9) | 0.0003 |
| GiantSteps Key, 603 | club lean (65.6), every song | major | 73 | 47.9 | 42.5 | +5.5 (-2.7 to +13.7) | 0.344 |
| GiantSteps Key, 603 | club lean (65.6), every song | minor | 409 | 78.5 | 83.1 | -4.6 (-7.8 to -1.7) | 0.0054 |
| GiantSteps Key, 603 | style-following lean (this trial) | major | 75 | 48.0 | 42.7 | +5.3 (-1.3 to +13.3) | 0.289 |
| GiantSteps Key, 603 | style-following lean (this trial) | minor | 411 | 79.6 | 83.5 | -3.9 (-7.1 to -1.0) | 0.020 |
| GiantSteps Key, 603 | ceiling only: each set's genre labels | major | 74 | 43.2 | 39.2 | +4.1 (-4.1 to +12.2) | 0.508 |
| GiantSteps Key, 603 | ceiling only: each set's genre labels | minor | 422 | 79.9 | 83.2 | -3.3 (-6.2 to -0.5) | 0.038 |
| GiantSteps Key, 603 | ceiling only: each set's own share | major | 78 | 43.6 | 39.7 | +3.8 (-3.8 to +11.5) | 0.508 |
| GiantSteps Key, 603 | ceiling only: each set's own share | minor | 423 | 80.1 | 82.5 | -2.4 (-5.2 to +0.5) | 0.143 |
| GTZAN, 836 | shipped lean (55.2) | major | 277 | 82.7 | 87.4 | -4.7 (-8.7 to -0.7) | 0.035 |
| GTZAN, 836 | shipped lean (55.2) | minor | 328 | 72.0 | 67.1 | +4.9 (0.0 to +9.8) | 0.064 |
| GTZAN, 836 | club lean (65.6), every song | major | 270 | 81.1 | 85.9 | -4.8 (-8.9 to -0.7) | 0.029 |
| GTZAN, 836 | club lean (65.6), every song | minor | 340 | 73.5 | 67.9 | +5.6 (+0.6 to +10.6) | 0.034 |
| GTZAN, 836 | style-following lean (this trial) | major | 279 | 85.7 | 87.1 | -1.4 (-5.0 to +2.2) | 0.572 |
| GTZAN, 836 | style-following lean (this trial) | minor | 324 | 67.6 | 66.4 | +1.2 (-3.4 to +6.2) | 0.708 |
| GTZAN, 836 | ceiling only: each set's genre labels | major | 288 | 83.0 | 87.5 | -4.5 (-8.3 to -0.7) | 0.035 |
| GTZAN, 836 | ceiling only: each set's genre labels | minor | 358 | 76.5 | 65.4 | +11.2 (+6.1 to +16.2) | under 0.0001 |
| GTZAN, 836 | ceiling only: each set's own share | major | 273 | 82.4 | 87.2 | -4.8 (-8.8 to -0.7) | 0.035 |
| GTZAN, 836 | ceiling only: each set's own share | minor | 329 | 72.3 | 67.2 | +5.2 (+0.3 to +10.0) | 0.050 |
| All, 2,709 | shipped lean (55.2) | major | 648 | 71.6 | 63.4 | +8.2 (+4.8 to +11.4) | under 0.0001 |
| All, 2,709 | shipped lean (55.2) | minor | 1,368 | 73.3 | 79.4 | -6.1 (-8.3 to -3.9) | under 0.0001 |
| All, 2,709 | club lean (65.6), every song | major | 628 | 67.8 | 62.9 | +4.9 (+1.6 to +8.3) | 0.0049 |
| All, 2,709 | club lean (65.6), every song | minor | 1,394 | 76.1 | 79.6 | -3.5 (-5.5 to -1.5) | 0.0010 |
| All, 2,709 | style-following lean (this trial) | major | 645 | 69.0 | 63.4 | +5.6 (+2.6 to +8.5) | 0.0005 |
| All, 2,709 | style-following lean (this trial) | minor | 1,379 | 75.5 | 79.4 | -3.9 (-5.9 to -1.9) | 0.0002 |
| All, 2,709 | ceiling only: each set's genre labels | major | 649 | 68.0 | 63.6 | +4.3 (+1.2 to +7.6) | 0.010 |
| All, 2,709 | ceiling only: each set's genre labels | minor | 1,442 | 78.0 | 78.8 | -0.8 (-2.8 to +1.2) | 0.464 |
| All, 2,709 | ceiling only: each set's own share | major | 637 | 67.0 | 62.8 | +4.2 (+0.9 to +7.5) | 0.016 |
| All, 2,709 | ceiling only: each set's own share | minor | 1,412 | 76.8 | 79.6 | -2.8 (-4.7 to -0.8) | 0.0062 |

### (e): the kind the rule gives, and how often it is the right one

MTG and GiantSteps Key are club music (Beatport previews); GTZAN is not (its disco counts as other).

| Set | Clips | Club | Other | Unclear | Right kind, percent of all clips | Wrong kind, percent | Mean lean assumed, percent minor |
|---|---:|---:|---:|---:|---:|---:|---:|
| MTG, 1,270 | 1,270 | 787 | 155 | 328 | 62.0 | 12.2 | 67.9 |
| GiantSteps Key, 603 | 603 | 338 | 44 | 221 | 56.1 | 7.3 | 67.2 |
| GTZAN, 836 | 836 | 4 | 675 | 157 | 80.7 | 0.5 | 44.8 |
| All, 2,709 | 2,709 | 1129 | 874 | 706 | 66.4 | 7.5 | 60.6 |

GTZAN by its genre label:

| Genre | Clips | Club | Other | Unclear | Labels minor, percent | Keys right, shipped lean | Keys right, style-following lean |
|---|---:|---:|---:|---:|---:|---:|---:|
| blues | 98 | 0 | 57 | 41 | 96.9 | 37.8 | 35.7 |
| country | 99 | 0 | 57 | 42 | 5.1 | 85.9 | 83.8 |
| disco | 98 | 0 | 91 | 7 | 56.1 | 71.4 | 72.4 |
| hiphop | 80 | 2 | 72 | 6 | 83.8 | 43.8 | 43.8 |
| jazz | 79 | 0 | 71 | 8 | 34.2 | 51.9 | 54.4 |
| metal | 93 | 0 | 92 | 1 | 95.7 | 67.7 | 63.4 |
| pop | 94 | 2 | 81 | 11 | 53.2 | 80.9 | 76.6 |
| reggae | 97 | 0 | 87 | 10 | 45.4 | 75.3 | 75.3 |
| rock | 98 | 0 | 67 | 31 | 43.9 | 76.5 | 74.5 |

MTG by its genre label (genres with 20 clips or more):

| Genre | Clips | Club | Other | Unclear | Labels minor, percent |
|---|---:|---:|---:|---:|---:|
| Electronica / Downtempo | 162 | 25 | 38 | 99 | 46.9 |
| Psy-Trance | 88 | 88 | 0 | 0 | 83.0 |
| Breaks | 87 | 55 | 10 | 22 | 85.1 |
| Trance | 86 | 83 | 1 | 2 | 62.8 |
| Hip-Hop / R&B | 86 | 3 | 63 | 20 | 65.1 |
| Progressive House | 83 | 56 | 4 | 23 | 71.1 |
| Electro House | 82 | 68 | 0 | 14 | 72.0 |
| Hard Dance | 80 | 78 | 0 | 2 | 66.2 |
| Dubstep | 80 | 69 | 2 | 9 | 71.2 |
| Tech House | 75 | 47 | 0 | 28 | 74.7 |
| Drum & Bass | 74 | 64 | 2 | 8 | 75.7 |
| Techno | 73 | 62 | 1 | 10 | 80.8 |
| Deep House | 70 | 15 | 13 | 42 | 71.4 |
| House | 69 | 24 | 16 | 29 | 71.0 |
| Minimal | 63 | 44 | 1 | 18 | 73.0 |

GiantSteps Key by its genre label (genres with 20 clips or more):

| Genre | Clips | Club | Other | Unclear | Labels minor, percent |
|---|---:|---:|---:|---:|---:|
| progressive-house | 88 | 69 | 2 | 17 | 76.1 |
| tech-house | 81 | 25 | 4 | 52 | 87.7 |
| deep-house | 77 | 11 | 12 | 54 | 94.8 |
| trance | 58 | 57 | 0 | 1 | 87.9 |
| electro-house | 51 | 49 | 0 | 2 | 90.2 |
| house | 47 | 8 | 12 | 27 | 83.0 |
| drum-and-bass | 37 | 36 | 0 | 1 | 81.1 |
| techno | 34 | 13 | 1 | 20 | 82.4 |
| dubstep | 22 | 18 | 0 | 4 | 90.9 |
| electronica | 20 | 10 | 3 | 7 | 80.0 |

- **Verdict by the rule written beforehand.** The style-following lean changes keys right over all clips by +0.9 points (interval +0.1 to +1.7); its worst set changes by -1.3. It is not shown better than the shipped lean (a set falls by more than half a point).
- Same rule applied to the club lean for every song: +0.7 (interval 0.0 to +1.4); worst set -0.2.

<!-- tables: end -->
