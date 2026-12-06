# Key trial X21: telling the key model where the bars are

Dated Dec 5, 2026. One change of design for Deckie's learned key model, tested once and reported in full. Script:
`kt_x21.py`. The design, the one candidate and the measures were written at its top and committed (10e7e23) before
any model was trained or any test score was looked at. **Evaluation only: no audio, data set or trained number is
committed, and no model file is published.**

Words used: a key is a *home note* and a *mode* (major or minor). The *scale* is the seven notes a major key and its
relative minor share (the Camelot number). A *shown key* is one the reader is at least half sure of (the shipped
threshold, 0.5). *Not sure* (of the published file): it shows neither a key nor a home note. A *grid* is the constant
4/4 bar grid Deckie's engine fits to the beats its beat reader finds.

## In plain words

**Flat.** Telling the key model where the bars are did not change it beyond what one training's luck changes. The
candidate (B0) is 2.3 points behind Apple on the main measure (interval 4.3 behind to 0.4 behind); the three bar
trainings (1.2 to 2.3 behind) lie inside the range of the three shipped-recipe trainings made here (1.4 to 3.0
behind). On the part this was aimed at, the home note over every clip, the bar trainings get 73.9 to 74.9 percent
against 74.0 to 74.2 for the shipped recipe and 77.4 for Apple: at best a third of Apple's lead, and not reliably.
The small gain B0 shows is the same on clips without a grid as on clips with one, so it is not the bars at work.

## What I built, and why

**Why bars.** Key trial X19 found that Apple's lead is the home note (73.9 percent against 77.4 over every clip),
mostly "right notes, wrong home", and mostly in the clips the shipped reader is not sure of. Which note is home is
heard in time: it is what the bass and the chords land on at the strong beats, and where phrases come to rest at the
ends of bars. The shipped model averages its scores over every moment of a song without knowing which moments are
downbeats. Deckie's engine already knows.

**The beat reader.** The one that ships: Beat This! final0 (the pinned ONNX file of `core/Tools/fetch-models.sh`),
fed by the Beat This! package's own front end and peak picking, the pipeline `make_beat_fixtures.py` checks the Swift
port against; the beats become a grid by `fit_grid` in `mixer/analyze.py`, which `GridFit.swift` ports. It reads the
very signal the key model's spectrogram is made from, the same way for training recordings and test clips.

**No steady beat.** The engine's own rule decides: a grid exists when `fit_grid` returns one (16 beats or more) and its
confidence is at least 0.5, the level under which the engine flags `low_grid_confidence`. Otherwise the four bar
planes are zero. Zero is not a place in the bar (on a grid each pair of planes has length one), so the model can tell
"no bars" from any position, and it meets the same zeros in training (the Clavier recordings, loops with no steady
pulse) as on a test clip. The key is still read.

**The change: four input planes.** The principle, fixed first: tell the model, do not force it. The grid enters as
input beside the spectrogram, and the model learns from the labels what to make of it; nothing about which beats matter
is written in by hand, and the rest of the model is the shipped one. A spectrogram laid out per beat, the other way
the task named, would change the time scale every layer was built for and make the model a different model.

- The place in the bar is an angle, phi = (time since the first downbeat) / (four beats), modulo one, given as the
  cosine and sine of 2 pi phi (a bar is a circle; the angle has no seam at the bar line), and of 4 pi phi (the half
  bar: beats 1 and 3, the strong beats of 4/4, apart from 2 and 4).
- The beat itself is not given: at five frames a second a beat lasts 1.7 to 3 frames, too few to carry a cycle; a bar
  lasts 7 to 12.
- The planes are the same at every frequency and sit beside the spectrogram as four more input channels of the first
  layer: 1,200 more numbers (236,798 in all, 473,596 bytes as 16-bit numbers). Pitch shifts in training move the
  spectrogram and leave the planes.
- The start: the bar model is the shipped recipe's starting model for the same seed, with the 1,200 new weights at
  zero, and it sees the same batches. At its first step it computes what the shipped recipe computes; B_i and R_i
  differ only in what the teaching makes of the planes.

Everything else is the shipped recipe (`kt_x4.py cnn mix`): data, snippets, pitch shifts, steps, stopping rule, lean,
temperature, the 0.5 threshold.

**The runs.** Three trainings of the bar recipe (B0, B1, B2) and three of the unchanged shipped recipe (R0, R1, R2),
made here, one processor thread each; seeds 400 (the shipped seed), 1 and 2. **The candidate, named before any
training, is B0.** S is the published file `deckie-key-2b4fe8fa.f16`.

## The tables

Written by `python kt_x21.py tables` from the per-clip sheets alone (`x21_clips_mtg.tsv`, `x21_clips_gs.tsv`,
`x21_clips_gtzan.tsv`: clip ids, labels, Apple's key, the grid's tempo where the engine would keep a grid, the
published file's and the candidate's 24 probabilities, and each other run's likeliest key and its probability).

<!-- tables: written by kt_x21.py tables; begin -->

### The check of the set-up

The published file read here, pooled: 2,016 clips shown, right on 72.8 percent against Apple's 74.3 (x6_apple_gs_results.md: 2,016 clips, 72.8 against 74.3).

| On MTG | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |
|---|---:|---:|---:|
| a key shown, percent of clips | 73.1 | 71.0 | -2.0 |
| shown keys right | 69.9 | 71.7 | +1.8 |
| every clip given a key: exact | 60.9 | 61.6 | +0.6 |

R0 is more than 1.0 point from the published file on a checked measure: the retraining here is not the shipped file's exactly (see the spread of R0 to R2).

### How many recordings have a steady beat (a grid the engine keeps: fit_grid's confidence at least 0.5)

| Set | Clips | With a grid | Without |
|---|---:|---:|---:|
| MTG | 1,270 | 1,146 (90.2 percent) | 124 |
| GiantSteps Key | 604 | 554 (91.7 percent) | 50 |
| GTZAN | 837 | 686 (82.0 percent) | 151 |

Training recordings with a grid: 1,709 of 2,941.

### First, the part this is aimed at: the home note, every clip given a key

Over the clips with an Apple key (2,709 pooled). Not sure: the published file shows neither a key nor a home note. Kinds of wrong answer per 100 clips, as kt_x19.kind sorts them.

| Reader | Home note right, pooled | MTG | GiantSteps Key | GTZAN | S not sure, pooled: clips | home note right | S not sure, GiantSteps Key: clips | home note right | Scale right, pooled | Parallel | Relative | A neighbouring scale | Further away |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple | 77.4 | 76.4 | 76.0 | 79.9 | 468 | 53.4 | 89 | 50.6 | 72.3 | 9.6 | 4.5 | 10.0 | 8.2 |
| S | 73.9 | 75.0 | 69.7 | 75.5 | 468 | 40.6 | 89 | 29.2 | 68.8 | 10.7 | 5.5 | 11.4 | 9.1 |
| R0 | 74.0 | 75.0 | 69.8 | 75.7 | 468 | 41.9 | 89 | 37.1 | 68.9 | 10.5 | 5.4 | 12.2 | 8.4 |
| R1 | 74.0 | 74.9 | 69.3 | 76.1 | 468 | 40.2 | 89 | 31.5 | 67.6 | 12.0 | 5.6 | 11.8 | 8.6 |
| R2 | 74.2 | 75.4 | 70.8 | 74.8 | 468 | 40.6 | 89 | 34.8 | 67.7 | 11.7 | 5.3 | 11.6 | 9.0 |
| B0 | 74.9 | 75.7 | 70.6 | 76.9 | 468 | 43.8 | 89 | 33.7 | 68.0 | 11.8 | 4.9 | 11.7 | 8.5 |
| B1 | 73.9 | 74.8 | 68.3 | 76.6 | 468 | 40.0 | 89 | 25.8 | 68.6 | 10.9 | 5.6 | 12.2 | 8.3 |
| B2 | 74.5 | 75.5 | 70.1 | 76.0 | 468 | 43.2 | 89 | 36.0 | 68.8 | 10.6 | 5.0 | 11.7 | 8.9 |

Home note right, pooled: B 73.9 to 74.9; R 74.0 to 74.2; B mean minus R mean +0.4 points.

| The home note right, every clip given a key | Clips | The first, percent | The second, percent | First minus second, points | 95 percent interval | Only the first | Only the second | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate (B0) against Apple | 2,709 | 74.9 | 77.4 | -2.4 | -3.9 to -0.9 | 184 | 250 | 0.0018 |
| Published file (S) against Apple | 2,709 | 73.9 | 77.4 | -3.4 | -4.9 to -1.9 | 181 | 274 | under 0.0001 |
| Candidate (B0) against Published file (S) | 2,709 | 74.9 | 73.9 | +1.0 | 0.0 to +2.0 | 112 | 85 | 0.064 |
| The same on the clips S is not sure of: B0 against Apple | 468 | 43.8 | 53.4 | -9.6 | -15.0 to -4.3 | 61 | 106 | 0.0006 |
| The same on the clips S is not sure of: B0 against S | 468 | 43.8 | 40.6 | +3.2 | -1.3 to +7.9 | 69 | 54 | 0.207 |

### Main measure: against Apple, on the clips where the reader shows a key

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S), MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S), GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S), GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |
| Candidate (B0), MTG | 864 | 70.1 | 73.3 | -3.1 | -6.4 to +0.2 | 90 | 117 | 0.070 |
| Candidate (B0), GiantSteps Key | 468 | 72.6 | 77.4 | -4.7 | -7.9 to -1.5 | 20 | 42 | 0.0071 |
| Candidate (B0), GTZAN | 597 | 76.0 | 75.2 | +0.8 | -2.3 to +4.0 | 50 | 45 | 0.682 |
| **Candidate (B0), pooled** | 1,929 | 72.6 | 74.9 | -2.3 | -4.3 to -0.4 | 160 | 204 | 0.024 |
| Candidate (B0), pooled, major-labelled | 608 | 71.2 | 64.1 | +7.1 | +3.5 to +10.9 | 88 | 45 | 0.0002 |
| Candidate (B0), pooled, minor-labelled | 1,321 | 73.2 | 79.8 | -6.6 | -8.9 to -4.3 | 72 | 159 | under 0.0001 |

Every run, pooled (R: the shipped recipe retrained here; B: the bar recipe; 0, 1, 2 the seeds):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0 | 1,970 | 74.1 | 75.5 | -1.4 | -3.2 to +0.4 | 157 | 185 | 0.144 |
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| B0 | 1,929 | 72.6 | 74.9 | -2.3 | -4.3 to -0.4 | 160 | 204 | 0.024 |
| B1 | 1,937 | 73.6 | 74.8 | -1.2 | -3.1 to +0.6 | 158 | 182 | 0.212 |
| B2 | 2,022 | 72.9 | 74.9 | -2.0 | -3.8 to -0.1 | 162 | 202 | 0.041 |

### The mode, the key and the share shown, pooled over the three sets

Over the clips with an Apple key; Apple gives every clip a key.

| Measure | Apple | S | R0 | R1 | R2 | B0 | B1 | B2 | R spread | B spread | B mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Mode right when the home note is right: major-labelled | 77.1 | 82.2 | 82.6 | 83.5 | 83.9 | 83.6 | 81.2 | 81.2 | 1.3 | 2.4 | -1.4 |
| The same, minor-labelled | 92.2 | 87.1 | 87.3 | 83.9 | 84.4 | 84.5 | 87.2 | 87.8 | 3.4 | 3.4 | +1.3 |
| The same, mean of the two | 84.6 | 84.7 | 84.9 | 83.7 | 84.1 | 84.0 | 84.2 | 84.5 | 1.2 | 0.5 | -0.0 |
| Every clip given a key: exact | 67.8 | 63.2 | 63.5 | 62.0 | 62.5 | 63.1 | 63.0 | 63.8 | 1.5 | 0.8 | +0.6 |
| A key shown, percent of clips | 100.0 | 74.4 | 72.7 | 74.9 | 74.1 | 71.2 | 71.5 | 74.6 | 2.1 | 3.4 | -1.5 |
| Shown keys right | 67.8 | 72.8 | 74.1 | 71.3 | 72.0 | 72.6 | 73.6 | 72.9 | 2.8 | 1.0 | +0.6 |

### MTG, 1,270

Apple gives every clip a key; its column is over the 1,270 clips it read. Spread: highest minus lowest of the three trainings.

| Measure | Apple | S | R0 | R1 | R2 | R spread | B0 | B1 | B2 | B spread | B mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 73.1 | 71.0 | 72.4 | 72.6 | 1.6 | 68.0 | 68.9 | 72.3 | 4.3 | -2.3 |
| Shown keys right | 65.2 | 69.9 | 71.7 | 68.4 | 69.0 | 3.3 | 70.1 | 72.0 | 70.9 | 1.9 | +1.3 |
| Every clip given a key: exact | 65.2 | 60.9 | 61.6 | 58.8 | 59.5 | 2.8 | 60.4 | 60.9 | 61.3 | 0.9 | +0.9 |
| The same, major-labelled | 41.5 | 59.8 | 60.4 | 61.1 | 60.1 | 1.0 | 58.8 | 58.8 | 56.7 | 2.1 | -2.4 |
| The same, minor-labelled | 75.6 | 61.4 | 62.1 | 57.8 | 59.3 | 4.3 | 61.1 | 61.8 | 63.2 | 2.1 | +2.3 |
| The same: the number right | 70.4 | 65.8 | 66.1 | 63.6 | 64.2 | 2.5 | 65.1 | 65.9 | 65.4 | 0.8 | +0.8 |
| The same: the home note right | 76.4 | 75.0 | 75.0 | 74.9 | 75.4 | 0.5 | 75.7 | 74.8 | 75.5 | 0.9 | +0.3 |
| Mode right when the home note is right: major-labelled | 58.6 | 76.2 | 76.9 | 78.1 | 77.9 | 1.2 | 78.8 | 74.7 | 73.2 | 5.6 | -2.1 |
| The same, minor-labelled | 95.8 | 83.7 | 84.6 | 78.7 | 79.5 | 5.9 | 80.2 | 84.5 | 84.7 | 4.5 | +2.2 |
| The same, mean of the two | 77.2 | 80.0 | 80.7 | 78.4 | 78.7 | 2.3 | 79.5 | 79.6 | 79.0 | 0.6 | +0.1 |

### GiantSteps Key, 604

Apple gives every clip a key; its column is over the 603 clips it read. Spread: highest minus lowest of the three trainings.

| Measure | Apple | S | R0 | R1 | R2 | R spread | B0 | B1 | B2 | B spread | B mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 80.0 | 78.1 | 79.0 | 78.5 | 0.8 | 77.5 | 76.5 | 79.8 | 3.3 | -0.6 |
| Shown keys right | 71.5 | 73.1 | 72.9 | 70.2 | 73.2 | 3.0 | 72.6 | 72.5 | 72.8 | 0.3 | +0.6 |
| Every clip given a key: exact | 71.5 | 63.6 | 63.1 | 62.3 | 63.9 | 1.7 | 64.6 | 62.3 | 64.6 | 2.3 | +0.7 |
| The same, major-labelled | 37.6 | 41.9 | 44.1 | 41.9 | 45.2 | 3.2 | 43.0 | 41.9 | 40.9 | 2.2 | -1.8 |
| The same, minor-labelled | 77.6 | 67.5 | 66.5 | 65.9 | 67.3 | 1.4 | 68.5 | 65.9 | 68.9 | 2.9 | +1.2 |
| The same: the number right | 76.0 | 72.2 | 71.4 | 70.4 | 71.4 | 1.0 | 71.7 | 70.4 | 72.7 | 2.3 | +0.6 |
| The same: the home note right | 76.0 | 69.5 | 69.7 | 69.2 | 70.7 | 1.5 | 70.5 | 68.2 | 70.0 | 2.3 | -0.3 |
| Mode right when the home note is right: major-labelled | 60.3 | 68.4 | 67.2 | 68.4 | 71.2 | 4.0 | 70.2 | 68.4 | 69.1 | 1.8 | +0.3 |
| The same, minor-labelled | 99.0 | 95.0 | 94.4 | 93.4 | 93.5 | 1.1 | 94.9 | 94.9 | 95.7 | 0.8 | +1.4 |
| The same, mean of the two | 79.7 | 81.7 | 80.8 | 80.9 | 82.3 | 1.5 | 82.5 | 81.7 | 82.4 | 0.8 | +0.8 |

### GTZAN, 837

Apple gives every clip a key; its column is over the 836 clips it read. Spread: highest minus lowest of the three trainings.

| Measure | Apple | S | R0 | R1 | R2 | R spread | B0 | B1 | B2 | B spread | B mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 72.3 | 71.2 | 75.5 | 73.1 | 4.3 | 71.3 | 71.7 | 74.4 | 3.1 | -0.8 |
| Shown keys right | 69.1 | 76.9 | 78.5 | 76.3 | 75.7 | 2.9 | 76.0 | 76.7 | 75.9 | 0.7 | -0.6 |
| Every clip given a key: exact | 69.1 | 66.4 | 66.8 | 66.5 | 65.8 | 1.0 | 66.1 | 66.8 | 67.1 | 1.1 | +0.3 |
| The same, major-labelled | 80.9 | 72.6 | 72.3 | 72.6 | 71.5 | 1.1 | 71.5 | 72.0 | 72.0 | 0.6 | -0.3 |
| The same, minor-labelled | 60.2 | 61.8 | 62.6 | 62.0 | 61.6 | 1.1 | 62.0 | 62.8 | 63.4 | 1.5 | +0.7 |
| The same: the number right | 72.6 | 70.7 | 71.2 | 71.4 | 70.5 | 1.0 | 69.7 | 71.3 | 71.2 | 1.7 | -0.3 |
| The same: the home note right | 79.9 | 75.5 | 75.7 | 76.1 | 74.8 | 1.3 | 76.9 | 76.6 | 76.0 | 1.0 | +1.0 |
| Mode right when the home note is right: major-labelled | 97.0 | 91.3 | 91.9 | 92.3 | 93.1 | 1.2 | 91.2 | 90.6 | 91.9 | 1.3 | -1.2 |
| The same, minor-labelled | 77.9 | 85.2 | 85.1 | 83.6 | 84.0 | 1.6 | 81.7 | 84.5 | 85.6 | 3.8 | -0.3 |
| The same, mean of the two | 87.5 | 88.3 | 88.5 | 87.9 | 88.5 | 0.6 | 86.4 | 87.5 | 88.7 | 2.3 | -0.8 |

### With and without a steady beat (described; no rule uses it)

Over the clips with an Apple key, pooled. Shown keys right: on the clips where that reader shows a key.

| Clips | Count | Home note right: Apple | S | R mean | B0 | Shown keys right: S | R mean | B0 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| with a grid | 2,384 | 77.6 | 74.0 | 74.3 | 75.1 | 73.7 | 73.2 | 73.5 |
| without a grid | 325 | 75.4 | 73.2 | 72.7 | 73.5 | 66.3 | 67.3 | 65.5 |

### The trained files (none committed)

Each is remade by `python kt_x21.py train <recipe> <seed> --threads 1` and read by `python kt_x21.py read`.

| Run | Recipe and seed | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Numbers | Bytes | SHA-256 of the file (16-bit numbers, kt_x4.folded's order) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| S | the published file | | | | 0.1097 | 1.3522 | 235,598 | 471,196 | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` |
| R0 | `train shipped 400` | 120 | 69.1 | 68.1 | 0.1097 | 1.3984 | 235,598 | 471,196 | `4441812544850d1018b56cb2eeb3d6698946dd3cee773d13132b897899ce0117` |
| R1 | `train shipped 1` | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `train shipped 2` | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| B0 | `train bars 400` | 68 | 70.7 | 69.7 | 0.1097 | 1.3522 | 236,798 | 473,596 | `f7915e2c236487d8029bf6642e42b8831e92f0a20bc18644bc46a2b124e183f3` |
| B1 | `train bars 1` | 120 | 70.7 | 70.7 | 0.1097 | 1.4460 | 236,798 | 473,596 | `402d3c31c4c8a18057495a767f429f1bcd89062a18237f2d1816d1f102d4b67f` |
| B2 | `train bars 2` | 64 | 69.7 | 70.7 | 0.1097 | 1.2645 | 236,798 | 473,596 | `f29dd718178ccb9af2bfd33e4a07dfc282cfaa58edb62464a450bb183d7091d1` |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Ahead of Apple: B0's pooled difference above zero, interval excluding zero | -2.3 points, interval -4.3 to -0.4 | no |
| A gain beyond one training's luck, main measure: lowest B above highest R (pooled difference with Apple) | B -2.3 to -1.2; R -3.0 to -1.4 | no |
| A loss, main measure: highest B below lowest R | the same figures | no |
| A gain on the home note right, every clip, pooled: lowest B above highest R | B 73.9 to 74.9; R 74.0 to 74.2 | no |
| A loss on the home note: highest B below lowest R | the same figures | no |

**Ahead of Apple: no. The design against the shipped one: flat.**

<!-- tables: end -->

## What can be said

- **The set-up reads true.** The published file read here gives the figures of the earlier Apple comparison exactly
  (2,016 clips shown, 72.8 percent right against Apple's 74.3).
- **The beat reader finds a steady beat in most clips:** 90 percent of MTG, 92 of GiantSteps Key, 82 of GTZAN, and
  1,709 of the 2,941 training recordings (the Clavier recordings and many loops have none). So the bar model had
  bars to learn from in training and to use at test on most clips.
- **Against Apple, no gain.** On the clips where it shows a key the candidate is behind Apple pooled (2.3 points,
  sign test p = 0.024), as the shipped recipe's own retrainings are (1.4 to 3.0 behind). The published file is 1.5
  behind on the same measure. By set, the pattern is the old one: about even on GTZAN, behind on MTG and
  GiantSteps Key; ahead on major-labelled clips (7 points), behind on minor-labelled ones (6.6).
- **The home note, the aimed part: within luck.** B0 has the best home note of the six trainings (74.9 percent,
  one point above the published file, interval 0.0 to 2.0, p = 0.064), but B1 has the worst (73.9). The bar mean
  is 0.4 points above the shipped-recipe mean; the spread between seeds of the same recipe is up to a point. On the
  468 clips the published file is not sure of, the bar runs get 40.0 to 43.8 percent against 40.2 to 41.9; Apple
  gets 53.4. The lead Apple holds there is untouched.
- **Not the bars.** On the clips with a grid, B0's home note is 0.8 points above the shipped-recipe mean; on the
  clips without one, where its bar planes are zero, also 0.8. A gain from knowing the bars would show only where
  there are bars. What B0 has above the others is how its training went, not what the planes told it.
- **The kinds of wrong answer barely move.** Relative-key errors are a little fewer for B0 and B2 (4.9 and 5.0 per
  100 clips against 5.3 to 5.6), parallel and neighbouring-scale errors as before. The mode right when the home
  note is right is unchanged on average (84.0 to 84.5 against 83.7 to 84.9).
- **A little more holding back.** The bar models show a key on 1.5 points fewer clips on average and are right on
  0.6 points more of those they show; both inside the spread of three trainings.
- **On validation the bar runs looked better** (70.7, 70.7 and 69.7 percent of the 188 validation recordings
  against 69.1 for each shipped-recipe run). Validation also chooses the stopping pass, so it flatters every run,
  and the test sets do not bear the difference out.
- **The cost would be small.** 1,200 more numbers (0.5 percent), and the engine would read the key after the beats
  instead of before them. With no gain, there is nothing to pay for.

What this suggests, untested: the model is told where the bars are but still averages its scores over every moment
equally at the end, and nothing in the labels points it at the downbeats; a model that weighed moments by place in
the bar would be a different design and a separate trial. This cycle is reported flat before any such refinement.

## What I could not verify

- **The Swift side.** No Swift toolchain or phone was at hand. The bar model is the shipped network with a first
  layer of five inputs in place of one (1,200 more numbers, 236,798 in all, 474 kB as 16-bit numbers), so it fits
  where the shipped one fits, but `LearnedKey.swift` would need to take the four planes and the engine
  (`Analyser.swift`) would need to read the key after the beat stage rather than before it. That port, its parity
  with the Python reader and its speed on a phone were not done. The first layer has five times the inputs, about
  a sixth more arithmetic in all if done plainly; computed once per frame instead (the planes are the same at every
  frequency) it adds next to nothing. Not measured.
- **The beat reader in Python, not Swift.** The grids come from the Beat This! package's own front end and peak
  picking with the pinned ONNX file, and `fit_grid` from `mixer/analyze.py`. The Swift port is checked against this
  pipeline by `make_beat_fixtures.py` on a few clips, not here on these clips; any difference between them would
  move some clips across the 0.5 confidence line.
- **What the beat reader was trained on.** Beat This! was trained on public beat sets; I did not check whether any
  of them holds test songs. If some do, its grids on those clips would be better than on unseen music. That does
  not reach the key labels, but the grids on the test clips could be a little better than Deckie would find in use.
- **Apple was not run here.** Its keys are the ones recorded in earlier trials (`x5_same_songs.tsv`,
  `x9_giantsteps_apple.tsv`, `x9_gtzan_apple.tsv`), as in X16.
- **R0 is not the published file.** It is the shipped recipe trained here at the shipped seed; S, the published
  file, is shown beside it. Their difference is the machine and library versions, not the recipe.
- **Three trainings a side.** Spreads over three seeds show how much luck moves a result; they do not give its
  size with any precision.
- **The test sets are not fresh.** MTG, GiantSteps Key and GTZAN have been read by every earlier key trial; nothing
  here was chosen on them, but the design follows from X19, which looked at them.
- **Unread recordings.** As in X16, two FMAK recordings and one loop could not be decoded (1,129 of 1,132 human-
  labelled recordings used).

## How to remake it

```bash
export DECKIE_KT_DATA=/path/outside/the/repo/data DECKIE_KT_CACHE=/path/outside/the/repo/cache
```

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py fma && python kt_fetch.py wtc
```

```bash
bash x9_fetch.sh <folder> gtzan && ln -s <folder>/gtzan $DECKIE_KT_DATA/gtzan && bash ../../core/Tools/fetch-key-model.sh --into $DECKIE_KT_CACHE && bash ../../core/Tools/fetch-models.sh --beat-this
```

```bash
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x16.py feats --jobs 4 && python kt_x21.py grids --jobs 4
```

```bash
python kt_x21.py train bars 400 --threads 1     # the candidate; also bars 1, bars 2, shipped 400, shipped 1, shipped 2
```

```bash
python kt_x21.py read --jobs 4 && python kt_x21.py tables
```
