# Key trial X15: the key model weighs the moments of a song

Dated Dec 5, 2026. One change of design for Deckie's learned key model, tested for one full cycle: in place of the
plain average of the key scores over time, the model learns how much each moment of the song should count.
**Evaluation only: nothing that ships changed. No model file was published, and no audio, data set or trained number
is in the repository.**

**The result in one paragraph.** The weighing does what it was built to do and it does not make a better reader. The
one candidate is not ahead of Apple on the same songs: 1.2 points behind on the clips where it shows a key (interval
3.0 behind to 0.6 ahead); the shipped reader is 1.5 behind on the same measure. Over three trainings of each recipe,
no measure differs between the weighing and the shipped recipe by more than one training's luck. The home note, where
key trial X19 found Apple's lead to lie, does not move: 72.8 percent right for the weighing against 73.4 for the
shipped recipe and 77.4 for Apple.

Terms: the *home note* is the note a song rests on (the A of A minor); the *mode* is major or minor; a *shown key* is
one the reader is at least half sure of; a *moment* is 1.6 seconds of the song, the step at which the model makes
its 24 key scores; the *weighing* is the changed model; the *shipped recipe* is `kt_x4.py cnn mix`, unchanged.

## What was built, and why

1. **The change.** The shipped model makes 24 key scores for every moment and gives the song their plain mean, so a
   bar of drums counts as much as a bar of chords. The weighing gives every moment one weight between 0 and 1,
   read from the 48 numbers the model already holds for that moment, and the song's scores are the weighted mean.
   It adds 49 numbers to 235,598 (98 bytes as 16-bit floats). Nothing else in the model, the data, the input or the
   threshold of 0.5 changes.
2. **The principle, fixed first** (the top of `kt_x15.py`, committed as 69aa782 before any training ran). The weight
   is learned, not a hand-made measure of how tonal a frame is, because a hand-made measure needs a rule and a
   setting fitted to nothing. It lies between 0 and 1 and the weights are divided by their sum, so a moment can
   count for nothing or for one full moment, never for more; the usual "attention" can put a whole song on one
   moment, and a missing key is better than a wrong one. There is one weight for a moment, not one for each key. The
   weights start at one half, so the first answer is the shipped model's plain mean, and both recipes start from the
   same numbers and see the same clips in the same order at each seed.
3. **A long song read in two-minute stretches.** Each stretch hands back the sum of its weighted scores and the sum
   of its weights; the song's scores are the first sums added up, divided by the second sums added up. A moment
   counts the same whichever stretch it falls in, and a stretch of drums counts for less than a stretch with chords.
   A last stretch under 16 frames is left out unless it is the only one, as shipped.
4. **Six trainings in one environment**: the shipped recipe and the weighing, seeds 1, 2 and 3 each, one thread
   each. The three trainings of the shipped recipe came out with the same SHA-256 as key trial X8 recorded for them,
   so this environment makes the shipped recipe exactly as that trial did.
5. **Every model read as shipped**: folded to 16-bit numbers, each clip read whole in stretches, the shipped minor
   lean, a temperature fitted on the validation artists' recordings only, a key shown at probability 0.5.
6. **One candidate, named without the test clips**: the weighing's seed with the highest exact key on the validation
   artists' recordings, a tie going to the lower seed. That is seed 3. The choice was committed (0111255) before any
   reader of this trial read a test clip; `score` refuses to run until the choice is on file.

## What happened on the way

- **The first six trainings were lost.** The machine was paused while they ran, and all six stopped unfinished
  (passes 64 to 72 of 120). They were started again from nothing with the same seeds, as a crashed training would
  be. No training had finished, no candidate had been named and no test clip had been read by then. The trainings
  that were started again gave the same validation figure as the lost ones at every pass the lost ones had reached,
  for all six. A save point every fourth pass was added to `train` at the restart; no training was interrupted
  afterwards, so it was never used on a real training.
- **One measure was added** at 14:55 UTC on Dec 5, 2026, before the candidate was named and before any test clip was
  read: key trial X19's home note right, on every clip given a key and on the clips the shipped reader is not sure
  of (section 4 below). It was asked for by the session that wrote this trial's brief, after X19 arrived on `main`.
  No candidate had been scored when it was added. It changes no reader, rule, candidate or verdict.

<!-- tables: written by kt_x15.py report; begin -->

### The checks of the set-up

(a) The published file read here, on the 1,270 MTG clips:

| | Letter X4 | Read here | Difference |
|---|---:|---:|---:|
| a key shown, percent of songs | 73.1 | 73.07 | -0.03 |
| shown keys right | 69.9 | 69.94 | +0.04 |
| every song given a key: exact | 60.9 | 60.94 | +0.04 |

Every figure is within 0.2: the clips, the decoding and the reading are the shipped ones.

(b) The shipped recipe retrained here, seeds 1 to 3, against key trial X8's record of the same three trainings: the file's SHA-256 is seed 1 the same, seed 2 the same, seed 3 the same. On MTG, every song given a key: 62.0, 59.8, 59.7; mean 60.5 against the shipped 60.9 (X8's three: 62.0, 59.8, 59.7): within one point.

### The candidate

Named from the validation artists' recordings only (188), before any test set was read: the weighing, seed 3. Exact key there, read as shipped: the weighing seed 1 69.1, seed 2 68.6, seed 3 70.7; the shipped recipe seed 1 68.6, seed 2 69.1, seed 3 70.7.

### 1. The main measure: MTG, GiantSteps Key and GTZAN together (2,709 clips with an Apple key)

The shipped reader on these clips (letter X9, the Swift reader): 2,016 shown, 72.8 percent right against Apple's 74.3, difference -1.5 points (interval -3.3 to +0.3).

| Reader, on the clips where it shows a key | Clips | Reader right, percent | Apple right, percent | Reader minus Apple, points | 95 percent interval | Only Reader right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| the published file, read here: 74.4 percent shown | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| the shipped recipe, seed 1: 74.2 percent shown | 2,010 | 72.7 | 74.5 | -1.8 | -3.6 to 0.0 | 164 | 200 | 0.066 |
| the shipped recipe, seed 2: 73.3 percent shown | 1,985 | 73.2 | 74.7 | -1.5 | -3.3 to +0.4 | 159 | 188 | 0.133 |
| the shipped recipe, seed 3: 73.6 percent shown | 1,994 | 73.3 | 74.5 | -1.3 | -3.1 to +0.6 | 161 | 186 | 0.198 |
| the weighing, seed 1: 74.2 percent shown | 2,010 | 72.7 | 74.5 | -1.8 | -3.6 to 0.0 | 159 | 195 | 0.063 |
| the weighing, seed 2: 74.5 percent shown | 2,019 | 70.2 | 73.9 | -3.8 | -5.8 to -1.8 | 176 | 252 | 0.0003 |
| the weighing, seed 3 (THE CANDIDATE): 73.1 percent shown | 1,979 | 73.4 | 74.6 | -1.2 | -3.0 to +0.6 | 155 | 178 | 0.228 |
| the shipped recipe, three seeds averaged: 73.2 percent shown | 1,982 | 73.8 | 75.1 | -1.3 | -3.1 to +0.6 | 159 | 184 | 0.195 |
| the weighing, three seeds averaged: 72.8 percent shown | 1,973 | 73.1 | 74.5 | -1.4 | -3.2 to +0.5 | 161 | 189 | 0.149 |

By the label's mode, and each set alone (reader minus Apple on the clips the reader shows, points, with the interval and the number of clips):

| Reader | Major-labelled | Minor-labelled | MTG | GiantSteps Key | GTZAN |
|---|---:|---:|---:|---:|---:|
| the published file, read here | +8.2 (+4.9 to +11.6), 648 | -6.1 (-8.2 to -3.9), 1,368 | -1.3 (-4.3 to +1.7), 928 | -4.3 (-7.5 to -1.2), 483 | +0.5 (-2.8 to +3.6), 605 |
| the shipped recipe, seed 1 | +6.6 (+3.1 to +10.2), 635 | -5.7 (-7.8 to -3.6), 1,375 | -0.9 (-3.8 to +2.2), 918 | -5.0 (-8.1 to -1.9), 483 | -0.7 (-4.1 to +2.8), 609 |
| the shipped recipe, seed 2 | +8.7 (+5.2 to +12.2), 629 | -6.2 (-8.3 to -4.1), 1,356 | -1.4 (-4.4 to +1.6), 902 | -4.9 (-7.8 to -1.9), 474 | +1.1 (-2.1 to +4.4), 609 |
| the shipped recipe, seed 3 | +7.8 (+4.5 to +11.3), 629 | -5.4 (-7.5 to -3.3), 1,365 | -1.4 (-4.4 to +1.5), 913 | -5.1 (-8.3 to -1.9), 472 | +2.0 (-1.2 to +5.3), 609 |
| the weighing, seed 1 | +5.5 (+2.0 to +9.1), 635 | -5.2 (-7.3 to -3.1), 1,375 | -0.7 (-3.6 to +2.3), 916 | -5.1 (-8.2 to -2.1), 486 | -0.8 (-4.3 to +2.6), 608 |
| the weighing, seed 2 | +9.3 (+5.8 to +12.9), 659 | -10.1 (-12.4 to -7.7), 1,360 | -3.1 (-6.3 to +0.1), 932 | -7.4 (-10.9 to -4.1), 487 | -1.8 (-5.2 to +1.5), 600 |
| the weighing, seed 3 (THE CANDIDATE) | +7.5 (+4.2 to +10.9), 626 | -5.2 (-7.3 to -3.1), 1,353 | -0.6 (-3.3 to +2.4), 906 | -5.4 (-8.6 to -2.3), 478 | +1.3 (-2.0 to +4.5), 595 |
| the shipped recipe, three seeds averaged | +7.9 (+4.6 to +11.4), 629 | -5.5 (-7.7 to -3.4), 1,353 | -1.4 (-4.4 to +1.5), 910 | -3.8 (-6.8 to -0.9), 470 | +1.0 (-2.3 to +4.3), 602 |
| the weighing, three seeds averaged | +8.1 (+4.6 to +11.6), 632 | -5.9 (-8.0 to -3.8), 1,341 | -0.2 (-3.2 to +2.8), 904 | -4.4 (-7.6 to -1.3), 476 | -0.8 (-4.2 to +2.5), 593 |

**The verdict, by the rule fixed before scoring.** The candidate is NOT ahead of Apple: -1.2 points (interval -3.0 to +0.6) on 1,979 shown clips; only the candidate right on 155, only Apple right on 178, sign test p = 0.228.

### 2. Each test set, every reader

**MTG, 1,270**

| Reader | Key shown, percent of clips | shown keys right | wrong keys shown for every 100 clips | every clip given a key: exact | the same, major-labelled | the same, minor-labelled | mode right when the home note is right: major-labelled | the same: minor-labelled | the same: mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (every clip given a key; 1270 clips) | 100.0 | 65.2 | 34.8 | 65.2 | 41.5 | 75.6 | 58.6 | 95.8 | 77.2 |
| the published file, read here | 73.1 | 69.9 | 22.0 | 60.9 | 59.8 | 61.4 | 76.2 | 83.7 | 80.0 |
| the shipped recipe, seed 1 | 72.3 | 71.8 | 20.4 | 62.0 | 58.5 | 63.6 | 74.1 | 85.0 | 79.6 |
| the shipped recipe, seed 2 | 71.0 | 71.0 | 20.6 | 59.8 | 58.5 | 60.4 | 75.6 | 82.0 | 78.8 |
| the shipped recipe, seed 3 | 71.9 | 71.0 | 20.9 | 59.7 | 58.0 | 60.4 | 75.9 | 84.0 | 79.9 |
| the weighing, seed 1 | 72.1 | 71.7 | 20.4 | 62.0 | 58.8 | 63.5 | 73.5 | 86.8 | 80.2 |
| the weighing, seed 2 | 73.4 | 67.9 | 23.5 | 59.2 | 63.7 | 57.2 | 81.2 | 78.9 | 80.1 |
| the weighing, seed 3 (THE CANDIDATE) | 71.3 | 71.7 | 20.2 | 60.6 | 58.0 | 61.7 | 75.2 | 84.9 | 80.0 |
| the shipped recipe, three seeds averaged | 71.7 | 71.8 | 20.2 | 60.9 | 57.8 | 62.3 | 73.8 | 84.4 | 79.1 |
| the weighing, three seeds averaged | 71.2 | 71.9 | 20.0 | 62.3 | 61.1 | 62.8 | 77.6 | 84.9 | 81.2 |

**GiantSteps Key, 604**

| Reader | Key shown, percent of clips | shown keys right | wrong keys shown for every 100 clips | every clip given a key: exact | the same, major-labelled | the same, minor-labelled | mode right when the home note is right: major-labelled | the same: minor-labelled | the same: mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (every clip given a key; 603 clips) | 100.0 | 71.5 | 28.5 | 71.5 | 37.6 | 77.6 | 60.3 | 99.0 | 79.7 |
| the published file, read here | 80.0 | 73.1 | 21.5 | 63.6 | 41.9 | 67.5 | 68.4 | 95.0 | 81.7 |
| the shipped recipe, seed 1 | 80.0 | 72.0 | 22.4 | 63.9 | 40.9 | 68.1 | 67.9 | 95.6 | 81.7 |
| the shipped recipe, seed 2 | 78.5 | 72.8 | 21.4 | 63.7 | 44.1 | 67.3 | 70.7 | 95.6 | 83.1 |
| the shipped recipe, seed 3 | 78.1 | 71.4 | 22.4 | 63.4 | 45.2 | 66.7 | 70.0 | 95.3 | 82.6 |
| the weighing, seed 1 | 80.5 | 71.6 | 22.8 | 64.2 | 40.9 | 68.5 | 67.9 | 96.2 | 82.0 |
| the weighing, seed 2 | 80.6 | 69.4 | 24.7 | 61.4 | 46.2 | 64.2 | 72.9 | 94.3 | 83.6 |
| the weighing, seed 3 (THE CANDIDATE) | 79.1 | 70.7 | 23.2 | 63.7 | 45.2 | 67.1 | 72.4 | 95.5 | 84.0 |
| the shipped recipe, three seeds averaged | 77.8 | 73.0 | 21.0 | 64.1 | 44.1 | 67.7 | 69.5 | 95.8 | 82.7 |
| the weighing, three seeds averaged | 78.8 | 71.8 | 22.2 | 63.7 | 44.1 | 67.3 | 69.5 | 95.8 | 82.7 |

**GTZAN, 837**

| Reader | Key shown, percent of clips | shown keys right | wrong keys shown for every 100 clips | every clip given a key: exact | the same, major-labelled | the same, minor-labelled | mode right when the home note is right: major-labelled | the same: minor-labelled | the same: mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (every clip given a key; 836 clips) | 100.0 | 69.1 | 30.9 | 69.1 | 80.9 | 60.2 | 97.0 | 77.9 | 87.5 |
| the published file, read here | 72.3 | 76.9 | 16.7 | 66.4 | 72.6 | 61.8 | 91.3 | 85.2 | 88.3 |
| the shipped recipe, seed 1 | 72.8 | 74.7 | 18.4 | 64.6 | 69.5 | 60.9 | 91.6 | 85.0 | 88.3 |
| the shipped recipe, seed 2 | 72.9 | 77.0 | 16.7 | 66.8 | 72.6 | 62.4 | 92.3 | 86.8 | 89.5 |
| the shipped recipe, seed 3 | 72.8 | 78.2 | 15.9 | 66.4 | 71.7 | 62.4 | 92.5 | 86.8 | 89.7 |
| the weighing, seed 1 | 72.6 | 75.0 | 18.2 | 64.2 | 68.4 | 60.9 | 90.8 | 85.0 | 87.9 |
| the weighing, seed 2 | 71.7 | 74.3 | 18.4 | 64.5 | 74.8 | 56.7 | 94.4 | 84.6 | 89.5 |
| the weighing, seed 3 (THE CANDIDATE) | 71.1 | 78.2 | 15.5 | 66.1 | 71.5 | 62.0 | 92.8 | 86.5 | 89.7 |
| the shipped recipe, three seeds averaged | 71.9 | 77.6 | 16.1 | 66.8 | 72.0 | 62.8 | 92.2 | 86.7 | 89.4 |
| the weighing, three seeds averaged | 70.8 | 75.9 | 17.1 | 65.9 | 72.6 | 60.9 | 91.9 | 85.5 | 88.7 |

**GTZAN, hip-hop alone, 81**

| Reader | Key shown, percent of clips | shown keys right | wrong keys shown for every 100 clips | every clip given a key: exact | the same, major-labelled | the same, minor-labelled | mode right when the home note is right: major-labelled | the same: minor-labelled | the same: mean of the two |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple (every clip given a key; 80 clips) | 100.0 | 52.5 | 47.5 | 52.5 | 38.5 | 55.2 | 83.3 | 92.5 | 87.9 |
| the published file, read here | 42.0 | 64.7 | 14.8 | 44.4 | 15.4 | 50.0 | 25.0 | 89.5 | 57.2 |
| the shipped recipe, seed 1 | 45.7 | 64.9 | 16.0 | 49.4 | 30.8 | 52.9 | 57.1 | 87.8 | 72.5 |
| the shipped recipe, seed 2 | 45.7 | 67.6 | 14.8 | 48.1 | 23.1 | 52.9 | 42.9 | 90.0 | 66.4 |
| the shipped recipe, seed 3 | 45.7 | 67.6 | 14.8 | 49.4 | 30.8 | 52.9 | 50.0 | 90.0 | 70.0 |
| the weighing, seed 1 | 46.9 | 65.8 | 16.0 | 48.1 | 15.4 | 54.4 | 33.3 | 88.1 | 60.7 |
| the weighing, seed 2 | 39.5 | 68.8 | 12.3 | 49.4 | 38.5 | 51.5 | 62.5 | 94.6 | 78.5 |
| the weighing, seed 3 (THE CANDIDATE) | 42.0 | 70.6 | 12.3 | 49.4 | 30.8 | 52.9 | 50.0 | 90.0 | 70.0 |
| the shipped recipe, three seeds averaged | 43.2 | 65.7 | 14.8 | 50.6 | 30.8 | 54.4 | 50.0 | 92.5 | 71.2 |
| the weighing, three seeds averaged | 43.2 | 65.7 | 14.8 | 50.6 | 30.8 | 54.4 | 50.0 | 90.2 | 70.1 |

### 3. The spread: three trainings of each recipe

**The main measure** (reader minus Apple, points, on the clips each reader shows)

| Measure | Shipped recipe: seed 1 | seed 2 | seed 3 | mean | range | Weighing: seed 1 | seed 2 | seed 3 | mean | range | Weighing minus shipped recipe | More than one training's luck |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| pooled | -1.8 | -1.5 | -1.3 | -1.5 | 0.5 | -1.8 | -3.8 | -1.2 | -2.2 | 2.6 | -0.7 | no |
| pooled, major-labelled | 6.6 | 8.7 | 7.8 | 7.7 | 2.1 | 5.5 | 9.3 | 7.5 | 7.4 | 3.7 | -0.3 | no |
| pooled, minor-labelled | -5.7 | -6.2 | -5.4 | -5.8 | 0.8 | -5.2 | -10.1 | -5.2 | -6.8 | 4.9 | -1.0 | no |
| MTG | -0.9 | -1.4 | -1.4 | -1.2 | 0.6 | -0.7 | -3.1 | -0.6 | -1.4 | 2.6 | -0.2 | no |
| GiantSteps Key | -5.0 | -4.9 | -5.1 | -5.0 | 0.2 | -5.1 | -7.4 | -5.4 | -6.0 | 2.2 | -1.0 | no |
| GTZAN | -0.7 | 1.1 | 2.0 | 0.8 | 2.6 | -0.8 | -1.8 | 1.3 | -0.4 | 3.2 | -1.3 | no |
| pooled: clips shown, percent of those with an Apple key | 74.2 | 73.3 | 73.6 | 73.7 | 0.9 | 74.2 | 74.5 | 73.1 | 73.9 | 1.5 | +0.2 | no |

"More than one training's luck": the difference of the means is larger in size than the larger of the two ranges (the rule fixed before scoring).

**MTG, 1,270**

| Measure | Shipped recipe: seed 1 | seed 2 | seed 3 | mean | range | Weighing: seed 1 | seed 2 | seed 3 | mean | range | Weighing minus shipped recipe | More than one training's luck |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| key shown, percent of clips | 72.3 | 71.0 | 71.9 | 71.7 | 1.3 | 72.1 | 73.4 | 71.3 | 72.3 | 2.0 | +0.6 | no |
| shown keys right | 71.8 | 71.0 | 71.0 | 71.2 | 0.8 | 71.7 | 67.9 | 71.7 | 70.5 | 3.8 | -0.8 | no |
| wrong keys shown for every 100 clips | 20.4 | 20.6 | 20.9 | 20.6 | 0.5 | 20.4 | 23.5 | 20.2 | 21.4 | 3.4 | +0.7 | no |
| every clip given a key: exact | 62.0 | 59.8 | 59.7 | 60.5 | 2.4 | 62.0 | 59.2 | 60.6 | 60.6 | 2.8 | +0.1 | no |
| the same, major-labelled | 58.5 | 58.5 | 58.0 | 58.4 | 0.5 | 58.8 | 63.7 | 58.0 | 60.2 | 5.7 | +1.8 | no |
| the same, minor-labelled | 63.6 | 60.4 | 60.4 | 61.5 | 3.2 | 63.5 | 57.2 | 61.7 | 60.8 | 6.2 | -0.7 | no |
| mode right when the home note is right: major-labelled | 74.1 | 75.6 | 75.9 | 75.2 | 1.8 | 73.5 | 81.2 | 75.2 | 76.6 | 7.7 | +1.4 | no |
| the same: minor-labelled | 85.0 | 82.0 | 84.0 | 83.7 | 3.0 | 86.8 | 78.9 | 84.9 | 83.6 | 7.9 | -0.1 | no |
| the same: mean of the two | 79.6 | 78.8 | 79.9 | 79.4 | 1.1 | 80.2 | 80.1 | 80.0 | 80.1 | 0.1 | +0.6 | no |

**GiantSteps Key, 604**

| Measure | Shipped recipe: seed 1 | seed 2 | seed 3 | mean | range | Weighing: seed 1 | seed 2 | seed 3 | mean | range | Weighing minus shipped recipe | More than one training's luck |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| key shown, percent of clips | 80.0 | 78.5 | 78.1 | 78.9 | 1.8 | 80.5 | 80.6 | 79.1 | 80.1 | 1.5 | +1.2 | no |
| shown keys right | 72.0 | 72.8 | 71.4 | 72.1 | 1.4 | 71.6 | 69.4 | 70.7 | 70.6 | 2.2 | -1.5 | no |
| wrong keys shown for every 100 clips | 22.4 | 21.4 | 22.4 | 22.0 | 1.0 | 22.8 | 24.7 | 23.2 | 23.6 | 1.8 | +1.5 | no |
| every clip given a key: exact | 63.9 | 63.7 | 63.4 | 63.7 | 0.5 | 64.2 | 61.4 | 63.7 | 63.1 | 2.8 | -0.6 | no |
| the same, major-labelled | 40.9 | 44.1 | 45.2 | 43.4 | 4.3 | 40.9 | 46.2 | 45.2 | 44.1 | 5.4 | +0.7 | no |
| the same, minor-labelled | 68.1 | 67.3 | 66.7 | 67.4 | 1.4 | 68.5 | 64.2 | 67.1 | 66.6 | 4.3 | -0.8 | no |
| mode right when the home note is right: major-labelled | 67.9 | 70.7 | 70.0 | 69.5 | 2.8 | 67.9 | 72.9 | 72.4 | 71.1 | 5.0 | +1.5 | no |
| the same: minor-labelled | 95.6 | 95.6 | 95.3 | 95.5 | 0.4 | 96.2 | 94.3 | 95.5 | 95.3 | 1.9 | -0.2 | no |
| the same: mean of the two | 81.7 | 83.1 | 82.6 | 82.5 | 1.4 | 82.0 | 83.6 | 84.0 | 83.2 | 2.0 | +0.7 | no |

**GTZAN, 837**

| Measure | Shipped recipe: seed 1 | seed 2 | seed 3 | mean | range | Weighing: seed 1 | seed 2 | seed 3 | mean | range | Weighing minus shipped recipe | More than one training's luck |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| key shown, percent of clips | 72.8 | 72.9 | 72.8 | 72.8 | 0.1 | 72.6 | 71.7 | 71.1 | 71.8 | 1.6 | -1.0 | no |
| shown keys right | 74.7 | 77.0 | 78.2 | 76.6 | 3.4 | 75.0 | 74.3 | 78.2 | 75.8 | 3.8 | -0.8 | no |
| wrong keys shown for every 100 clips | 18.4 | 16.7 | 15.9 | 17.0 | 2.5 | 18.2 | 18.4 | 15.5 | 17.4 | 2.9 | +0.4 | no |
| every clip given a key: exact | 64.6 | 66.8 | 66.4 | 65.9 | 2.2 | 64.2 | 64.5 | 66.1 | 64.9 | 1.9 | -1.0 | no |
| the same, major-labelled | 69.5 | 72.6 | 71.7 | 71.3 | 3.0 | 68.4 | 74.8 | 71.5 | 71.6 | 6.4 | +0.3 | no |
| the same, minor-labelled | 60.9 | 62.4 | 62.4 | 61.9 | 1.5 | 60.9 | 56.7 | 62.0 | 59.9 | 5.3 | -2.0 | no |
| mode right when the home note is right: major-labelled | 91.6 | 92.3 | 92.5 | 92.1 | 0.9 | 90.8 | 94.4 | 92.8 | 92.7 | 3.6 | +0.6 | no |
| the same: minor-labelled | 85.0 | 86.8 | 86.8 | 86.2 | 1.8 | 85.0 | 84.6 | 86.5 | 85.4 | 1.9 | -0.8 | no |
| the same: mean of the two | 88.3 | 89.5 | 89.7 | 89.2 | 1.3 | 87.9 | 89.5 | 89.7 | 89.0 | 1.7 | -0.1 | no |

**GTZAN, hip-hop alone, 81**

| Measure | Shipped recipe: seed 1 | seed 2 | seed 3 | mean | range | Weighing: seed 1 | seed 2 | seed 3 | mean | range | Weighing minus shipped recipe | More than one training's luck |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| key shown, percent of clips | 45.7 | 45.7 | 45.7 | 45.7 | 0.0 | 46.9 | 39.5 | 42.0 | 42.8 | 7.4 | -2.9 | no |
| shown keys right | 64.9 | 67.6 | 67.6 | 66.7 | 2.7 | 65.8 | 68.8 | 70.6 | 68.4 | 4.8 | +1.7 | no |
| wrong keys shown for every 100 clips | 16.0 | 14.8 | 14.8 | 15.2 | 1.2 | 16.0 | 12.3 | 12.3 | 13.6 | 3.7 | -1.6 | no |
| every clip given a key: exact | 49.4 | 48.1 | 49.4 | 49.0 | 1.2 | 48.1 | 49.4 | 49.4 | 49.0 | 1.2 | 0.0 | no |
| the same, major-labelled | 30.8 | 23.1 | 30.8 | 28.2 | 7.7 | 15.4 | 38.5 | 30.8 | 28.2 | 23.1 | 0.0 | no |
| the same, minor-labelled | 52.9 | 52.9 | 52.9 | 52.9 | 0.0 | 54.4 | 51.5 | 52.9 | 52.9 | 2.9 | 0.0 | no |
| mode right when the home note is right: major-labelled | 57.1 | 42.9 | 50.0 | 50.0 | 14.3 | 33.3 | 62.5 | 50.0 | 48.6 | 29.2 | -1.4 | no |
| the same: minor-labelled | 87.8 | 90.0 | 90.0 | 89.3 | 2.2 | 88.1 | 94.6 | 90.0 | 90.9 | 6.5 | +1.6 | no |
| the same: mean of the two | 72.5 | 66.4 | 70.0 | 69.6 | 6.0 | 60.7 | 78.5 | 70.0 | 69.8 | 17.8 | +0.1 | no |

### 4. The home note right (key trial X19's measure, added before the candidate was named and before any test clip was read)

Every clip that has an Apple key, given its likeliest key, shown or not. "Not sure": the clips where the shipped reader (the Swift reader's sheets of letters X5 and X9) answers neither a key nor a home note.

| Reader | Every clip given a key: all 2,709 | MTG, 1,270 | GiantSteps Key, 603 | GTZAN, 836 | The shipped reader not sure: all 469 | Not sure: MTG, 217 | Not sure: GiantSteps Key, 89 | Not sure: GTZAN, 163 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple | 77.4 | 76.4 | 76.0 | 79.9 | 53.5 | 53.0 | 50.6 | 55.8 |
| the shipped reader (the Swift reader's sheets) | 73.9 | 75.0 | 69.7 | 75.5 | 40.7 | 40.6 | 29.2 | 47.2 |
| the published file, read here | 73.9 | 75.0 | 69.7 | 75.5 | 40.7 | 40.6 | 29.2 | 47.2 |
| the shipped recipe, seed 1 | 73.8 | 76.1 | 69.7 | 73.4 | 39.9 | 45.2 | 31.5 | 37.4 |
| the shipped recipe, seed 2 | 73.6 | 74.8 | 69.3 | 74.8 | 38.2 | 39.2 | 29.2 | 41.7 |
| the shipped recipe, seed 3 | 72.7 | 73.3 | 69.2 | 74.3 | 34.1 | 31.8 | 30.3 | 39.3 |
| the weighing, seed 1 | 73.3 | 75.2 | 69.7 | 73.2 | 39.4 | 41.9 | 32.6 | 39.9 |
| the weighing, seed 2 | 72.2 | 74.3 | 67.5 | 72.2 | 37.7 | 39.2 | 30.3 | 39.9 |
| the weighing, seed 3 (THE CANDIDATE) | 72.9 | 74.0 | 69.0 | 73.9 | 36.2 | 35.5 | 30.3 | 40.5 |
| the shipped recipe, three seeds averaged | 73.9 | 75.2 | 69.7 | 74.9 | 40.7 | 42.9 | 32.6 | 42.3 |
| the weighing, three seeds averaged | 73.8 | 75.4 | 69.3 | 74.5 | 41.2 | 41.9 | 31.5 | 45.4 |

The spread:

| Measure | Shipped recipe: seed 1 | seed 2 | seed 3 | mean | range | Weighing: seed 1 | seed 2 | seed 3 | mean | range | Weighing minus shipped recipe | More than one training's luck |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| home note right, every clip given a key: all 2,709 | 73.8 | 73.6 | 72.7 | 73.4 | 1.1 | 73.3 | 72.2 | 72.9 | 72.8 | 1.2 | -0.6 | no |
| home note right, MTG, 1,270 | 76.1 | 74.8 | 73.3 | 74.7 | 2.8 | 75.2 | 74.3 | 74.0 | 74.5 | 1.2 | -0.2 | no |
| home note right, GiantSteps Key, 603 | 69.7 | 69.3 | 69.2 | 69.4 | 0.5 | 69.7 | 67.5 | 69.0 | 68.7 | 2.2 | -0.7 | no |
| home note right, GTZAN, 836 | 73.4 | 74.8 | 74.3 | 74.2 | 1.3 | 73.2 | 72.2 | 73.9 | 73.1 | 1.7 | -1.0 | no |
| home note right, the shipped reader not sure: all 469 | 39.9 | 38.2 | 34.1 | 37.4 | 5.8 | 39.4 | 37.7 | 36.2 | 37.8 | 3.2 | +0.4 | no |
| home note right, not sure: MTG, 217 | 45.2 | 39.2 | 31.8 | 38.7 | 13.4 | 41.9 | 39.2 | 35.5 | 38.9 | 6.5 | +0.2 | no |
| home note right, not sure: GiantSteps Key, 89 | 31.5 | 29.2 | 30.3 | 30.3 | 2.2 | 32.6 | 30.3 | 30.3 | 31.1 | 2.2 | +0.7 | no |
| home note right, not sure: GTZAN, 163 | 37.4 | 41.7 | 39.3 | 39.5 | 4.3 | 39.9 | 39.9 | 40.5 | 40.1 | 0.6 | +0.6 | no |

### A look at the weights (not a measure; the validation artists' recordings only)

The candidate's weights over the 188 validation recordings (6,184 moments): mean 0.81; 5th, 25th, 50th, 75th and 95th percentiles 0.10, 0.76, 0.96, 0.99, 1.00; under 0.1 on 5.0 percent of moments, under 0.5 on 14.9, over 0.9 on 63.4. In the median recording, half of the weight lies on the heaviest 47 percent of its moments (50 percent would be a plain mean).

Thirty seconds of made drums in front of thirty seconds of each recording, equally loud: the mean weight is 0.02 on the drum half and 0.79 on the music half; the music half weighs more on 100 percent of recordings.

| Reader (seed 3) | Music alone: exact | key shown | probability of the labelled key | Drums in front: exact | key shown | probability of the labelled key | Same likeliest key as alone |
|---|---:|---:|---:|---:|---:|---:|---:|
| the shipped recipe | 70.7 | 74.5 | 56.7 | 68.6 | 41.5 | 38.4 | 87.8 |
| the weighing (the candidate) | 69.7 | 73.4 | 55.0 | 70.2 | 71.8 | 54.8 | 95.2 |

Long recordings (23 validation recordings longer than two minutes, the longest 5.6 minutes), read in two-minute stretches against read whole: the shipped recipe: largest difference in any probability 0.017 (median 0.004), the same answer on 23 of 23; the weighing: largest difference in any probability 0.024 (median 0.003), the same answer on 23 of 23.

### The trained files (none published, none committed)

| Recipe | Seed | Training clips (human, pseudo) | Numbers | Stopping pass | Validation exact as trained | as shipped | Temperature | Lean | SHA-256 of the 16-bit numbers | Remade by |
|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|
| the shipped recipe | 1 | 2941 (941, 2000) | 235,598 | 96 | 69.1 | 68.6 | 1.352 | +0.1097 | `83335dd5cd1673987ca081cb46b9dceb2db4ef3cc1f062caeccb64f98b28d616` | `python kt_x15.py train base 1 --threads 1` |
| the shipped recipe | 2 | 2941 (941, 2000) | 235,598 | 112 | 69.1 | 69.1 | 1.398 | +0.1097 | `980e622db9646391f367d0d85db1d24c01effa82bf06424bb337c812f5cd7ecb` | `python kt_x15.py train base 2 --threads 1` |
| the shipped recipe | 3 | 2941 (941, 2000) | 235,598 | 104 | 70.7 | 70.7 | 1.352 | +0.1097 | `83a2f73e8a6173e7fa8dfb05ed3045a5c52d31a3fa0c63d3130422584fdba85f` | `python kt_x15.py train base 3 --threads 1` |
| the weighing | 1 | 2941 (941, 2000) | 235,647 | 96 | 69.7 | 69.1 | 1.398 | +0.1097 | `6f71c5a1fdf9fddef982cdccc892f2c3e29cf8d0a7608ef249cacbc228614cb4` | `python kt_x15.py train gate 1 --threads 1` |
| the weighing | 2 | 2941 (941, 2000) | 235,647 | 56 | 71.3 | 68.6 | 1.183 | +0.1097 | `6ba805083227130af2eed8178a70f201c1ad74b421d07c0a95af7881f5f6c975` | `python kt_x15.py train gate 2 --threads 1` |
| the weighing | 3 | 2941 (941, 2000) | 235,647 | 104 | 70.7 | 70.7 | 1.398 | +0.1097 | `0f214bd86c7adff3a8a6db9a80536ac4b95f0921d6450b55a33ac9bf3fc150b7` | `python kt_x15.py train gate 3 --threads 1` |

Every training: torch 2.15.0+cpu, numpy 2.5.5, one thread; the seed is the command's last number (numpy default_rng(seed), torch.manual_seed(400 + seed)). The training list is the same for all six (SHA-256 of its sorted ids `1db4e75a0aa5b03abe8aad5199e32080613b04cf865f9c227915fe4e6d8fc44e`: the same in every run).

### What the weighing costs

| Reader | Numbers | Bytes as 16-bit floats | Python here, one thread, a two-minute clip, seconds |
|---|---:|---:|---:|
| the shipped recipe | 235,598 | 471,196 | 0.04 |
| the weighing | 235,647 | 471,294 | 0.04 |

The sheets `x15_clips_mtg.tsv`, `x15_clips_gs.tsv` and `x15_clips_gtzan.tsv` hold the candidate's 24 probabilities for every clip to six decimals; read back from them, the likeliest key or the shown-or-not differs from the full numbers on 0 clips. `python kt_x15.py compare` remakes the candidate's main measure from them without audio or a model.

<!-- tables: end -->

## What can be said

1. **The candidate is not ahead of Apple.** On the 1,979 clips where it shows a key it has 73.4 percent right and
   Apple 74.6: 1.2 points behind, interval 3.0 behind to 0.6 ahead. The shipped reader stands at 1.5 behind
   (3.3 behind to 0.3 ahead). The pattern by mode is the shipped reader's: ahead of Apple on major-labelled clips
   (+7.5), behind on minor-labelled ones (-5.2), and behind on GiantSteps Key (-5.4, interval excludes zero).
2. **The weighing is no better and no worse than the shipped recipe, as far as three trainings can tell.** No
   measure in section 3 or 4 differs between the two recipes by more than one training's luck. The means lean very
   slightly against the weighing (pooled against Apple -2.2 to the shipped recipe's -1.5), and all of that comes
   from one training.
3. **The weighing's trainings were less alike.** Seed 2 of the weighing stopped early (pass 56 of 120), reads
   minor-labelled clips worse (10.1 points behind Apple there) and is 3.8 points behind Apple pooled (interval 5.8
   to 1.8 behind). The ranges of the weighing are wider than the shipped recipe's
   on most measures. With three trainings this cannot be told apart from chance, but it is a cost if it is real: a
   retrain would be less sure to land well.
4. **The home note does not move** (X19's measure, the figures to look at first). Every clip given a key: the
   weighing 72.8 percent right on average over its three trainings (the candidate 72.9), the shipped recipe 73.4,
   the shipped reader 73.9, Apple 77.4. On GiantSteps Key: 68.7, 69.4, 69.7 and 76.0. On the 469 clips the shipped
   reader is not sure of: 37.8, 37.4, 40.7 and Apple's 53.5. The gap to Apple that X19 found is as wide with the
   weighing as without it.
5. **The weights themselves work.** On the validation artists' recordings the candidate gives most moments nearly
   full weight (half of them above 0.96) and a few nearly none (5 percent below 0.1). With thirty seconds of made
   drums put in front of thirty seconds of music, the drums get a mean weight of 0.02 and the music 0.79; the
   shipped recipe then shows a key on 41.5 percent of recordings where it showed one on 74.5, while the weighing
   shows one on 71.8 where it showed 73.4, with as many right. So the weighing does keep keyless stretches from
   thinning out the answer.
6. **Why it does not help on the test sets, as far as this trial shows.** The test clips are short excerpts: 30
   seconds on GTZAN, at most two minutes on MTG and GiantSteps Key. On them the weighing shows a key about as often
   as the shipped recipe (73.9 against 73.7 percent) and is right as often. Keyless stretches thinning out the
   average is therefore not what holds the reader back on these clips. What holds it back, by X19's measure, is the
   home note on the clips it is not sure of, and weighing the moments does not change that.
7. **Size and speed.** 49 more numbers (471,294 bytes against 471,196) and one more sum of 48 products for each
   1.6 seconds of song: nothing a phone would notice. The port to the plain-Swift core would be small. On this
   evidence there is no reason to make it.
8. **Where it could still matter.** Deckie reads whole songs, and whole club tracks open and close with a minute or
   more of drums. No test set here has such songs, so the one case the weighing is built for was measured only
   with made drums on validation recordings (point 5), not on labelled whole songs.

## What I could not verify

- **Whole songs.** No test clip is longer than two minutes, so the reading of a long song in stretches was never
  used on a test clip. It was checked only on 23 validation recordings (the longest 5.6 minutes): read in stretches
  and read whole, the answer is the same on all 23 and no probability differs by more than 0.024.
- **The Swift reader.** `LearnedKey.swift` was not changed and nothing was run in Swift; the reading here is the
  Python reference of that reader's arithmetic with the weight added. A port needs: 49 more numbers at the end of
  the file (48 for the weight, then one), for each moment one number `a` = the 48 features times the 48 numbers plus
  the one, held between -30 and +30, weight = 1 / (1 + exp(-a)); for each stretch the sum of weight times scores and
  the sum of weights; the song's scores = the first sums added over stretches divided by the second. Whether Swift's
  32-bit arithmetic gives the same keys as this Python reading was not tested.
- **Speed on a phone.** The timing in the tables is Python on this machine, one thread; it shows only that the two
  recipes cost the same here.
- **Whether the weighing makes training less steady** (point 3): three trainings of each recipe cannot settle it.
- **The spread rule is rough.** "More than one training's luck" compares means of three with ranges of three; a
  small real difference in either direction would not be seen by it.
- **The restart.** The trainings started again match the lost ones only as far as the lost ones had got (validation
  figures to passes 64 to 72); beyond that there is nothing to compare with for the weighing. For the shipped recipe
  the SHA-256 equal to X8's record covers the whole training.
- **The look at the weights** uses the validation artists' recordings, which also chose each training's stopping
  pass and the candidate, and made drums of one simple kind (a kick, a clap, a hat). Real intros are more varied.
- **Apple's keys** and the shipped reader's answers were taken from the sheets already in the repository
  (`x_clips_mtg_key.tsv`, `x9_giantsteps_apple.tsv`, `x9_gtzan_apple.tsv`, `x5_same_songs.tsv`, `x9_gs_key.tsv`,
  `x9_gtzan.tsv`); Apple's reader was not run here. The published file read here remakes letter X4's and X19's
  figures from them.
- **`README.md` of this folder** was not edited, to keep this branch from clashing with the other trials' branches;
  the commands are below.

## How to remake it

With the data of the shipped model (`kt_fetch.py`, `x9_fetch.sh`), torch 2.15.0 and numpy 2.5.5, in this folder:

```
python kt_x15.py feats --jobs 4
python kt_x15.py train base 1 --threads 1      # and base 2, base 3, gate 1, gate 2, gate 3
python kt_x15.py candidate                     # refuses to choose again once x15_candidate.json exists
python kt_x15.py score S 0                     # then score base 1 ... gate 3
python kt_x15.py look
python kt_x15.py report                        # the tables above and the three sheets
python kt_x15.py compare                       # the candidate's main measure from the committed sheets alone
```

Each trained file's SHA-256, command and seed are in "The trained files" above. The per-clip sheets
`x15_clips_mtg.tsv`, `x15_clips_gs.tsv` and `x15_clips_gtzan.tsv` hold each clip's id, label and the candidate's 24
probabilities.
