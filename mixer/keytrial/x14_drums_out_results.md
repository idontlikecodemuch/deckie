# Key trial X14: the drums taken out before the key model listens

Dated Dec 5, 2026. One change of design for Deckie's learned key model, tested once and reported in full. Script:
`kt_x14.py`; the design, the one candidate and the measures were fixed at its top and committed (8cd02b1) before any
test score was looked at. **Evaluation only: no audio, data set or trained number is committed, and no model file is
published.**

Terms: a *shown key* is one the reader is at least half sure of (the shipped threshold, 0.5); the *home note* is the
note a song rests on; the *mode* is major or minor; *exact* means home note and mode both right.

## In plain words

Showing the model the music with the drums turned down, beside the full sound, did not make it read the key better.
The candidate is not ahead of Apple (1.8 points behind on the clips where it shows a key, interval -3.8 to +0.1),
and across three trainings of each recipe the new design and the shipped one are level on every measure fixed
beforehand: no figure moved by more than the trainings differ among themselves. The one consistent sign points the
wrong way: the home note is right slightly less often with the extra layer. Apple's lead on minor-labelled songs is
untouched. The separation itself is cheap (about 30 to 40 ms for a two-minute song), so cost is not the reason to
leave it out; the lack of any gain is. **Recommendation: do not adopt it.**

## What I built, and why

**The question.** The shipped model and Apple's reader find the home note about equally often; Apple is better at
the mode on minor-labelled songs. Apple's reader very likely separates drums, bass, vocals and other instruments
before it judges the key. Deckie's model hears everything at once. Does it read the key better when it is also shown
the music with the drums turned down?

**The separation.** The model already works from a picture of the sound: 126 pitch bands (24 to the octave from
55 Hz), five frames a second. On that picture a held note is a thin line that runs on in time; a drum hit is a
smear across many bands that is gone a moment later. Two median filters tell them apart (the standard method,
Fitzgerald 2010):

- for each band, the middle value of five frames in time (one second): what is still there a moment later;
- for each frame, the middle value of 25 bands in pitch (half an octave either side): what the neighbours in pitch
  also have;
- each band of each frame keeps the share a² / (a² + b²) of its magnitude, a being the first value and b the
  second. A held note keeps nearly all of itself, a drum hit nearly none, steady noise half.

The two lengths were set by reasons, not by trying values on songs. Five frames: one hit lands in at most two
neighbouring frames, so five is the shortest window in which a single hit is always outvoted. Twenty-five bands: a
held note's peak, even a low bass note smeared to about 7 bands, is narrower than half the window, and a drum covers
an octave or more.

Tried once on a made-up mix before anything was trained (`python kt_x14.py made`; no recording involved):

| Part of the made-up mix | Its energy kept in the sustained layer, percent |
|---|---:|
| held chord (A, C, E) | 98 |
| short bass note (0.2 s, off the beat) | 83 |
| kick on every beat | 21 |
| snare on every second beat | 9 |
| hat on every half beat | 37 |

It is a rough split, far short of separating instruments, and its limits were written down beforehand: a kick on
every beat of a fast track looks steady in time, a kick tuned to a note is a note, and notes shorter than about
0.4 s lose part of their energy.

**The choice: the sustained part beside the full sound, not instead of it.** The principle is to take nothing away.
A split this rough removes some of the music with the drums, and a model cannot put back what a filter threw out,
while a layer it does not need costs it nothing to ignore. With both layers the new model can do everything the
shipped one can, so any difference between the two comes from what the sustained layer adds.

**The model.** The shipped shape with two input layers instead of one. Only the first layer of the model grows:
235,900 numbers against 235,598 (471,800 bytes against 471,196). Everything else is the shipped recipe
(`kt_x4.py cnn mix`): the same 941 human-labelled recordings and 2,000 pseudo-labelled clips, the same 188
validation recordings for the stopping pass and the temperature, the same lean, the same threshold of 0.5, read once
as shipped.

**What it would add in reading time.** Measured by `python kt_x14.py cost` on this machine (one thread of a 2.3 GHz
server processor), for a two-minute song:

| Step, two-minute song (601 frames) | Time |
|---|---:|
| the separation, written as plain loops in C (the same loops a Swift port would have; its output is identical to the Python used in training, largest difference 0) | 28 to 38 ms over two runs |
| the model, one layer as shipped (PyTorch, made-up numbers) | 25 ms |
| the model, two layers | 27 ms |
| for scale: the whole Swift read of a two-minute song, from letter X4 | about 0.5 s |

So the design would add roughly 30 to 40 ms to a read of about half a second, under a tenth, plus one more copy of
the spectrogram in memory (about 300 KB for two minutes) and 604 bytes of model file. Only the model's first layer
does more work: 11.3 million multiply-adds per 30 seconds instead of 5.7 million, of about 135 million in all. No
Swift version was written; these are stand-in timings on a server processor, not a phone.

**Six trainings, side by side.** The shipped recipe three times (R0, R1, R2) and the sustained recipe three times
(D0, D1, D2), on one machine. With one seed, both recipes see the same snippets at the same pitch shifts in the same
order; only the model's input differs. The candidate, named before any score: **D0**, the sustained recipe with the
shipped seeding.

**The data, fetched again for this trial** (`kt_fetch.py`, `x9_fetch.sh`; every file's checksum matched): the
training audio is the shipped model's and nothing else (711 Freesound loops under CC0 or CC BY, 373 FMAK songs and
8,352 Free Music Archive clips under CC BY, CC0 or public domain, 48 public-domain Clavier recordings; 8,332 of the
8,352 clips could be read, the same count as letter X4). The test sets were used for scoring only.

**What happened on the way, and what was added.** Three things changed after the plan was committed, all before any
trained model had read a test clip, and none of them touches the design, the candidate or the measures:

- *The first attempt was lost.* The cloud machine was paused while the six trainings were at passes 64 to 72 of 120.
  No model had been saved and no test clip had been read. All six were started again from nothing with the same
  seeds. Each training now saves its state at every validation pass and picks up from it; `x14_runs.tsv` records
  for each run whether it was picked up and after which pass.
- *The sustained layers are made once and shared.* Each sustained training first held its own copy (2.4 GB each,
  too much for the machine); they now read one copy on disk (`python kt_x14.py sustain`), stored at 16 bits.
- *Two figures were added on request*: the home note right on every clip given a key, and the same on the clips the
  shipped reader is not sure of. They were added to the script (commit 246fcff) before any candidate had been
  scored.

<!-- tables: written by kt_x14.py tables; begin -->

### The main measure: the candidate's shown keys against Apple's on the same clips

Clips with a plain label and an Apple key: MTG 1,270; GiantSteps Key 603; GTZAN 836. A key is shown at 0.5, as shipped. Intervals: paired bootstrap, 10,000 draws, seed 20261204.

| Clips where the reader shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| D0, sustained recipe, seed 400 (the candidate): MTG | 925 | 70.1 | 72.1 | -2.1 | -5.3 to +1.1 | 102 | 121 | 0.228 |
| D0, sustained recipe, seed 400 (the candidate): GiantSteps Key | 479 | 72.0 | 76.8 | -4.8 | -8.1 to -1.7 | 21 | 44 | 0.0059 |
| D0, sustained recipe, seed 400 (the candidate): GTZAN | 618 | 77.0 | 76.2 | +0.8 | -2.4 to +4.0 | 56 | 51 | 0.699 |
| **D0, sustained recipe, seed 400 (the candidate): pooled** | 2,022 | 72.7 | 74.5 | -1.8 | -3.8 to +0.1 | 179 | 216 | 0.070 |
| D0, sustained recipe, seed 400 (the candidate): pooled, major-labelled | 650 | 74.3 | 63.5 | +10.8 | +7.2 to +14.3 | 108 | 38 | under 0.0001 |
| D0, sustained recipe, seed 400 (the candidate): pooled, minor-labelled | 1,372 | 71.9 | 79.7 | -7.8 | -10.1 to -5.6 | 71 | 178 | under 0.0001 |
| Published file (S): MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S): GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S): GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S): pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S): pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S): pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |

**Ahead of Apple (the difference above zero and its interval excluding zero): no.** The candidate's pooled difference is -1.8 points, interval -3.8 to +0.1.

### Every training against Apple, pooled over the three sets

| Run | Clips shown a key | Deckie minus Apple, points | 95 percent interval | Major-labelled | Minor-labelled |
|---|---:|---:|---:|---:|---:|
| Published file (S) | 2,016 | -1.5 | -3.3 to +0.3 | +8.2 | -6.1 |
| R0, shipped recipe, seed 400 | 2,014 | -0.7 | -2.5 to +1.1 | +7.1 | -4.3 |
| R1, shipped recipe, seed 1 | 2,028 | -3.0 | -5.0 to -1.0 | +8.2 | -8.3 |
| R2, shipped recipe, seed 2 | 2,008 | -2.7 | -4.6 to -0.8 | +8.0 | -7.7 |
| D0, sustained recipe, seed 400 (the candidate) | 2,022 | -1.8 | -3.8 to +0.1 | +10.8 | -7.8 |
| D1, sustained recipe, seed 1 | 2,038 | -2.6 | -4.5 to -0.6 | +9.5 | -8.4 |
| D2, sustained recipe, seed 2 | 1,990 | -1.6 | -3.4 to +0.3 | +6.9 | -5.5 |

Pooled difference from Apple, all: shipped recipe mean -2.1 (spread 2.3), sustained recipe mean -2.0 (spread 1.0), sustained minus shipped +0.2; beyond luck: no.
Pooled difference from Apple, major-labelled: shipped recipe mean +7.7 (spread 1.1), sustained recipe mean +9.1 (spread 3.9), sustained minus shipped +1.3; beyond luck: no.
Pooled difference from Apple, minor-labelled: shipped recipe mean -6.7 (spread 4.0), sustained recipe mean -7.2 (spread 2.8), sustained minus shipped -0.5; beyond luck: no.

### MTG: 1,270 clips (386 major-labelled, 884 minor-labelled)

| Reader | Key shown, percent of clips | Shown keys right | Every clip given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | Minor-labelled | Mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (names a key for every clip; 1,270 clips it read) | 100.0 | 65.2 | 65.2 | 41.5 | 75.6 | 76.4 | 58.6 | 95.8 | 77.2 |
| Published file (S) | 73.1 | 69.9 | 60.9 | 59.8 | 61.4 | 75.0 | 76.2 | 83.7 | 80.0 |
| R0, shipped recipe, seed 400 | 71.9 | 72.3 | 62.4 | 59.6 | 63.6 | 75.2 | 75.9 | 86.2 | 81.1 |
| R1, shipped recipe, seed 1 | 72.4 | 68.4 | 58.8 | 61.1 | 57.8 | 74.9 | 78.1 | 78.7 | 78.4 |
| R2, shipped recipe, seed 2 | 72.6 | 69.0 | 59.5 | 60.1 | 59.3 | 75.4 | 77.9 | 79.5 | 78.7 |
| D0, sustained recipe, seed 400 (the candidate) | 72.8 | 70.1 | 60.4 | 63.0 | 59.3 | 75.1 | 79.7 | 80.7 | 80.2 |
| D1, sustained recipe, seed 1 | 73.1 | 68.5 | 59.5 | 61.1 | 58.8 | 75.0 | 78.9 | 79.6 | 79.3 |
| D2, sustained recipe, seed 2 | 70.6 | 70.9 | 61.2 | 57.5 | 62.8 | 74.4 | 73.8 | 86.2 | 80.0 |
| Shipped recipe, mean of three | 72.3 | 69.9 | 60.2 | 60.3 | 60.2 | 75.1 | 77.3 | 81.5 | 79.4 |
| Sustained recipe, mean of three | 72.2 | 69.8 | 60.4 | 60.5 | 60.3 | 74.8 | 77.5 | 82.2 | 79.8 |
| Sustained minus shipped | -0.1 | -0.1 | +0.1 | +0.3 | +0.1 | -0.3 | +0.2 | +0.7 | +0.4 |
| Shipped recipe, spread (highest minus lowest) | 0.7 | 3.8 | 3.5 | 1.6 | 5.8 | 0.5 | 2.2 | 7.5 | 2.6 |
| Sustained recipe, spread | 2.5 | 2.4 | 1.7 | 5.4 | 4.0 | 0.7 | 5.9 | 6.5 | 0.9 |
| Beyond luck (lowest sustained above highest shipped) | no | no | no | no | no | no | no | no | no |

### GiantSteps Key: 604 clips (93 major-labelled, 511 minor-labelled)

| Reader | Key shown, percent of clips | Shown keys right | Every clip given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | Minor-labelled | Mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (names a key for every clip; 603 clips it read) | 100.0 | 71.5 | 71.5 | 37.6 | 77.6 | 76.0 | 60.3 | 99.0 | 79.7 |
| Published file (S) | 80.0 | 73.1 | 63.6 | 41.9 | 67.5 | 69.5 | 68.4 | 95.0 | 81.7 |
| R0, shipped recipe, seed 400 | 79.8 | 73.0 | 65.4 | 44.1 | 69.3 | 71.4 | 67.2 | 95.7 | 81.4 |
| R1, shipped recipe, seed 1 | 79.0 | 70.2 | 62.3 | 41.9 | 65.9 | 69.2 | 68.4 | 93.4 | 80.9 |
| R2, shipped recipe, seed 2 | 78.5 | 73.2 | 63.9 | 45.2 | 67.3 | 70.7 | 71.2 | 93.5 | 82.3 |
| D0, sustained recipe, seed 400 (the candidate) | 79.3 | 72.0 | 63.4 | 43.0 | 67.1 | 69.5 | 70.2 | 94.5 | 82.3 |
| D1, sustained recipe, seed 1 | 81.8 | 69.0 | 61.4 | 43.0 | 64.8 | 68.0 | 69.0 | 93.8 | 81.4 |
| D2, sustained recipe, seed 2 | 78.8 | 71.2 | 63.2 | 44.1 | 66.7 | 68.2 | 71.9 | 96.1 | 84.0 |
| Shipped recipe, mean of three | 79.1 | 72.2 | 63.9 | 43.7 | 67.5 | 70.4 | 68.9 | 94.2 | 81.6 |
| Sustained recipe, mean of three | 80.0 | 70.8 | 62.7 | 43.4 | 66.2 | 68.6 | 70.4 | 94.8 | 82.6 |
| Sustained minus shipped | +0.9 | -1.4 | -1.2 | -0.4 | -1.3 | -1.8 | +1.4 | +0.6 | +1.0 |
| Shipped recipe, spread (highest minus lowest) | 1.3 | 3.0 | 3.1 | 3.2 | 3.3 | 2.2 | 4.0 | 2.3 | 1.4 |
| Sustained recipe, spread | 3.0 | 3.0 | 2.0 | 1.1 | 2.3 | 1.5 | 3.0 | 2.3 | 2.6 |
| Beyond luck (lowest sustained above highest shipped) | no | no | no | no | no | no | no | no | no |

### GTZAN: 837 clips (361 major-labelled, 476 minor-labelled)

| Reader | Key shown, percent of clips | Shown keys right | Every clip given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | Minor-labelled | Mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (names a key for every clip; 836 clips it read) | 100.0 | 69.1 | 69.1 | 80.9 | 60.2 | 79.9 | 97.0 | 77.9 | 87.5 |
| Published file (S) | 72.3 | 76.9 | 66.4 | 72.6 | 61.8 | 75.5 | 91.3 | 85.2 | 88.3 |
| R0, shipped recipe, seed 400 | 74.0 | 75.8 | 66.8 | 71.7 | 63.0 | 75.7 | 90.9 | 86.0 | 88.4 |
| R1, shipped recipe, seed 1 | 75.5 | 76.3 | 66.5 | 72.6 | 62.0 | 76.1 | 92.3 | 83.6 | 87.9 |
| R2, shipped recipe, seed 2 | 73.1 | 75.7 | 65.8 | 71.5 | 61.6 | 74.8 | 93.1 | 84.0 | 88.5 |
| D0, sustained recipe, seed 400 (the candidate) | 73.8 | 77.0 | 66.4 | 73.4 | 61.1 | 75.0 | 94.0 | 84.1 | 89.0 |
| D1, sustained recipe, seed 1 | 73.5 | 76.3 | 65.8 | 72.9 | 60.5 | 74.9 | 92.9 | 83.7 | 88.3 |
| D2, sustained recipe, seed 2 | 73.7 | 76.8 | 65.5 | 72.3 | 60.3 | 74.3 | 93.2 | 83.9 | 88.6 |
| Shipped recipe, mean of three | 74.2 | 75.9 | 66.4 | 71.9 | 62.2 | 75.5 | 92.1 | 84.5 | 88.3 |
| Sustained recipe, mean of three | 73.7 | 76.7 | 65.9 | 72.9 | 60.6 | 74.8 | 93.4 | 83.9 | 88.6 |
| Sustained minus shipped | -0.5 | +0.8 | -0.5 | +0.9 | -1.5 | -0.8 | +1.3 | -0.6 | +0.4 |
| Shipped recipe, spread (highest minus lowest) | 2.4 | 0.6 | 1.0 | 1.1 | 1.5 | 1.3 | 2.3 | 2.4 | 0.6 |
| Sustained recipe, spread | 0.4 | 0.8 | 1.0 | 1.1 | 0.8 | 0.7 | 1.0 | 0.4 | 0.7 |
| Beyond luck (lowest sustained above highest shipped) | no | no | no | no | no | no | no | no | no |

### The three sets pooled: 2,711 clips (840 major-labelled, 1871 minor-labelled)

| Reader | Key shown, percent of clips | Shown keys right | Every clip given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | Minor-labelled | Mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (names a key for every clip; 2,709 clips it read) | 100.0 | 67.8 | 67.8 | 58.0 | 72.2 | 77.4 | 77.1 | 92.2 | 84.6 |
| Published file (S) | 74.4 | 72.8 | 63.2 | 63.3 | 63.2 | 73.9 | 82.2 | 87.1 | 84.7 |
| R0, shipped recipe, seed 400 | 74.3 | 73.5 | 64.4 | 63.1 | 65.0 | 74.5 | 81.7 | 88.7 | 85.2 |
| R1, shipped recipe, seed 1 | 74.8 | 71.3 | 62.0 | 63.9 | 61.1 | 74.0 | 83.5 | 83.9 | 83.7 |
| R2, shipped recipe, seed 2 | 74.1 | 72.0 | 62.4 | 63.3 | 62.1 | 74.1 | 83.9 | 84.4 | 84.1 |
| D0, sustained recipe, seed 400 (the candidate) | 74.6 | 72.7 | 62.9 | 65.2 | 61.9 | 73.8 | 85.1 | 85.3 | 85.2 |
| D1, sustained recipe, seed 1 | 75.2 | 71.0 | 61.9 | 64.2 | 60.9 | 73.4 | 84.2 | 84.4 | 84.3 |
| D2, sustained recipe, seed 2 | 73.4 | 72.8 | 63.0 | 62.4 | 63.2 | 73.0 | 82.1 | 88.2 | 85.2 |
| Shipped recipe, mean of three | 74.4 | 72.3 | 62.9 | 63.5 | 62.7 | 74.2 | 83.0 | 85.6 | 84.3 |
| Sustained recipe, mean of three | 74.4 | 72.1 | 62.6 | 63.9 | 62.0 | 73.4 | 83.8 | 86.0 | 84.9 |
| Sustained minus shipped | 0.0 | -0.1 | -0.3 | +0.5 | -0.7 | -0.8 | +0.8 | +0.3 | +0.5 |
| Shipped recipe, spread (highest minus lowest) | 0.7 | 2.2 | 2.4 | 0.8 | 3.9 | 0.5 | 2.2 | 4.8 | 1.5 |
| Sustained recipe, spread | 1.8 | 1.9 | 1.1 | 2.9 | 2.4 | 0.8 | 3.0 | 3.8 | 0.9 |
| Beyond luck (lowest sustained above highest shipped) | no | no | no | no | no | no | no | no | no |

### Added before scoring: the home note right, every clip given a key

Clips with an Apple key only, so that Apple's row is on the same clips.

| Reader | MTG (1,270 clips) | GiantSteps Key (603 clips) | GTZAN (836 clips) | Pooled (2,709 clips) |
|---|---:|---:|---:|---:|
| Apple | 76.4 | 76.0 | 79.9 | 77.4 |
| Published file (S) | 75.0 | 69.7 | 75.5 | 73.9 |
| R0, shipped recipe, seed 400 | 75.2 | 71.5 | 75.7 | 74.5 |
| R1, shipped recipe, seed 1 | 74.9 | 69.3 | 76.1 | 74.0 |
| R2, shipped recipe, seed 2 | 75.4 | 70.8 | 74.8 | 74.2 |
| D0, sustained recipe, seed 400 (the candidate) | 75.1 | 69.7 | 75.0 | 73.9 |
| D1, sustained recipe, seed 1 | 75.0 | 68.2 | 74.9 | 73.4 |
| D2, sustained recipe, seed 2 | 74.4 | 68.3 | 74.3 | 73.0 |
| Shipped recipe, mean of three | 75.1 | 70.5 | 75.5 | 74.2 |
| Sustained recipe, mean of three | 74.8 | 68.7 | 74.7 | 73.4 |
| Sustained minus shipped | -0.3 | -1.8 | -0.8 | -0.8 |
| Shipped recipe, spread (highest minus lowest) | 0.5 | 2.2 | 1.3 | 0.5 |
| Sustained recipe, spread | 0.7 | 1.5 | 0.7 | 0.8 |
| Beyond luck (lowest sustained above highest shipped) | no | no | no | no |

### Added before scoring: the home note right, the clips the shipped reader is not sure of

Clips with an Apple key only, so that Apple's row is on the same clips.

| Reader | MTG (217 clips) | GiantSteps Key (89 clips) | GTZAN (163 clips) | Pooled (469 clips) |
|---|---:|---:|---:|---:|
| Apple | 53.0 | 50.6 | 55.8 | 53.5 |
| Published file (S) | 40.6 | 29.2 | 47.2 | 40.7 |
| R0, shipped recipe, seed 400 | 38.7 | 41.6 | 46.0 | 41.8 |
| R1, shipped recipe, seed 1 | 40.6 | 31.5 | 44.2 | 40.1 |
| R2, shipped recipe, seed 2 | 41.9 | 34.8 | 42.3 | 40.7 |
| D0, sustained recipe, seed 400 (the candidate) | 41.5 | 29.2 | 43.6 | 39.9 |
| D1, sustained recipe, seed 1 | 39.6 | 28.1 | 42.9 | 38.6 |
| D2, sustained recipe, seed 2 | 38.7 | 32.6 | 40.5 | 38.2 |
| Shipped recipe, mean of three | 40.4 | 36.0 | 44.2 | 40.9 |
| Sustained recipe, mean of three | 39.9 | 30.0 | 42.3 | 38.9 |
| Sustained minus shipped | -0.5 | -6.0 | -1.8 | -2.0 |
| Shipped recipe, spread (highest minus lowest) | 3.2 | 10.1 | 3.7 | 1.7 |
| Sustained recipe, spread | 2.8 | 4.5 | 3.1 | 1.7 |
| Beyond luck (lowest sustained above highest shipped) | no | no | no | no |

### D0 against R0 (the same seeding), every clip given a key

| Set | Clips | Only D0 right | Only R0 right | Sign test, p |
|---|---:|---:|---:|---:|
| MTG | 1,270 | 45 | 70 | 0.025 |
| GiantSteps Key | 604 | 9 | 21 | 0.043 |
| GTZAN | 837 | 35 | 38 | 0.815 |
| Pooled | 2,711 | 89 | 129 | 0.0081 |

### The check of the set-up (for information), on MTG

| On MTG | Letter X4 | Published file read here | R0, retrained here | R0 minus the file |
|---|---:|---:|---:|---:|
| a key shown, percent of clips | 73.1 | 73.1 | 71.9 | -1.2 |
| shown keys right | 69.9 | 69.9 | 72.3 | +2.4 |
| every clip given a key: exact | 60.9 | 60.9 | 62.4 | +1.4 |

### The trained files (none committed)

| Run | Command that remakes it | Numbers | Bytes at 16 bits | Stopped at pass | Validation exact | The same, as shipped | Lean | Temperature | Cut off and picked up after pass | SHA-256 of the file as shipped |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| S | `core/Tools/fetch-key-model.sh` | 235,598 | 471,196 |  |  |  | 0.1097 | 1.3522 | None | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` |
| R0 | `python kt_x14.py train shipped 400 --threads 1` | 235,598 | 471,196 | 120 | 68.6 | 69.1 | 0.1097 | 1.3984 | none | `626631b6087b1827d9a507172cc2bc8beef39e4b2dc82559ad7f84a8d532e492` |
| R1 | `python kt_x14.py train shipped 1 --threads 1` | 235,598 | 471,196 | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | none | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `python kt_x14.py train shipped 2 --threads 1` | 235,598 | 471,196 | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | none | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| D0 | `python kt_x14.py train sustained 400 --threads 1` | 235,900 | 471,800 | 100 | 69.1 | 68.6 | 0.1097 | 1.3522 | none | `7ff1d789be75c53a122f7f3a9c0e6212144917ca6c494c540fb191ec967c7586` |
| D1 | `python kt_x14.py train sustained 1 --threads 1` | 235,900 | 471,800 | 72 | 68.1 | 68.1 | 0.1097 | 1.2645 | none | `84961104d042aa7ee9ac60a95145d3c5907d93f9998c65259a74af52aebbd09e` |
| D2 | `python kt_x14.py train sustained 2 --threads 1` | 235,900 | 471,800 | 76 | 67.0 | 66.0 | 0.1097 | 1.3077 | none | `4d903e1b953d86a73b998a955fe58f03f92a28694a6a51fcd9ffb1f473dfb3df` |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Ahead of Apple: the candidate's pooled difference above zero, its interval excluding zero | -1.8 points, interval -3.8 to +0.1 | no |
| Beyond luck on the pooled difference from Apple: lowest of D0 to D2 above highest of R0 to R2 | sustained -1.8, -2.6, -1.6; shipped -0.7, -3.0, -2.7 | no |
| Beyond luck on the pooled mean of the two mode rates | sustained 85.2, 84.3, 85.2; shipped 85.2, 83.7, 84.1 | no |

<!-- tables: end -->

## What can be said

1. **The candidate is not ahead of Apple.** On the 2,022 clips where D0 shows a key it is right on 72.7 percent and
   Apple on 74.5: 1.8 points behind, interval -3.8 to +0.1. The published file stands at -1.5 by the same measure.
   The shape is the familiar one: well ahead on major-labelled clips (+10.8), well behind on minor-labelled (-7.8).
2. **The new design and the shipped recipe are level.** Means of three trainings, pooled: a key shown on 74.4
   percent of clips for both; shown keys right 72.1 against 72.3; every clip given a key 62.6 against 62.9; mode
   right when the home note is right 84.9 against 84.3. Every one of these differences is smaller than the spread
   among three trainings of one recipe (up to 2.4 points), and none passes the "beyond luck" rule on any set.
3. **The mode did not improve where it was meant to.** The aim was Apple's lead on minor-labelled songs. The mode
   rate on minor-labelled clips is 86.0 against 85.6, inside a spread of 4 to 5 points; the difference from Apple
   on minor-labelled clips is -7.2 against -6.7. Nothing there.
4. **The home note is, if anything, slightly worse.** With every clip given a key the home note is right on 73.4
   percent against 74.2 (Apple 77.4), and on the clips the shipped reader is not sure of 38.9 against 40.9 (Apple
   53.5). In both pooled figures all three sustained trainings sit below all three shipped ones, by margins of 0.1
   to 0.2 points at the closest. With three trainings a side that is a hint, not a finding, but it is the only
   consistent movement in the trial and it is downward. GiantSteps Key carries most of it.
5. **One seed is not a result.** D0 against R0, the pair with the same seeding, looks like a clear loss for the new
   design (89 clips only D0 right, 129 only R0 right, p = 0.008). But R0 happens to be the best of the three
   shipped trainings and the same recipe at other seeds lands 2 points lower. This is why the recipes were each
   trained three times; a single pair would have misled in either direction.
6. **Training-to-training luck is as large as the effects being chased.** The shipped recipe alone ranges from -0.7
   to -3.0 points against Apple depending on the seed. Any future trial that reports one training per design cannot
   tell a 2-point gain from nothing.
7. **Why it may not have helped** (reasoning, not tested): the model's first layers can already learn to discount
   short broad smears, which is all this separation does, so the second layer tells it little it could not work
   out. What Apple's reader very likely has, real separation of bass, vocals and instruments, is a different and
   much heavier thing than two median filters, and this trial says nothing about it.

**By the rules fixed before scoring: not ahead, and not beyond luck. The design should not be adopted.** This was
one full cycle; nothing was refined after the scores were seen.

## What I could not verify

- **No Swift was written or run.** The separation was timed as plain loops in C on a server processor, and checked
  to give the same numbers as the Python. Speed and exactness in the plain-Swift core on a phone are estimated, not
  measured.
- **The retrained shipped recipe is not the published file.** R0 uses the shipped seeding but does not reproduce
  the published model number for number (MTG shown keys right 72.3 against 69.9); the machine, library versions
  and thread count differ. The comparison that matters here, sustained against shipped, is between trainings made
  side by side on this machine.
- **Three trainings a side is a small sample.** "Beyond luck" as defined can only catch large effects. A real
  difference of under about one point, in either direction, cannot be ruled out, including the small drop in the
  home note.
- **Whether the separation removes drums in real recordings.** It was checked only on a made-up mix. I did not
  listen to or measure separated real tracks, and the limits written down beforehand (steady kicks on fast tracks,
  tuned kicks, short notes) were not measured.
- **The other design.** The sustained part alone, without the full sound, was not trained; the brief asked for one
  choice. The filter lengths (5 frames, 25 bands) were set by reasoning and not varied.
- **The first attempt.** Its six trainings were lost before any was saved, so they cannot be compared with the
  ones reported. The sustained layers of the training audio are stored at 16 bits; I did not test whether that
  rounding matters.
- **The labels and Apple's keys** are taken as given from the earlier trials' sheets; two clips have no Apple key
  and are left out of the comparisons with Apple.
- **One note on procedure:** the first `read` was started seconds before the last training had finished and
  stopped with an error. It wrote no file and printed no score.
