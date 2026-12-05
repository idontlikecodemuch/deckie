# Key trial X23: the song's moments read in order

Dec 5, 2026. Evaluation only: no audio, data set or trained number is committed, and no model file is published. The
design, the one candidate (O1), the measures and the rules were fixed at the top of `kt_x23.py` and committed
(`c56be5c`) before any model was trained or any test score was looked at.

## The result in short

**Reading the song's moments in order does not move the home note, and it is not ahead of Apple.**

- **The home note**, which this was aimed at, does not move. Over the 2,709 clips it is right on 73.9 to 74.1
  percent for the three in-order trainings and 74.0 to 74.2 for three trainings of the shipped recipe (Apple 77.4).
  On the 469 clips the shipped reader is not sure of it is 40.5 to 41.2 against 40.1 to 40.9 (Apple 53.5). The
  mistakes keep the same kinds in the same shares: neighbouring scales 11.7 to 12.1 percent of clips against 11.6
  to 11.8, relatives 5.6 to 5.8 against 5.3 to 5.8.
- **Against Apple on the keys shown** the candidate O1 is 1.4 points behind (73.0 against 74.4 on 2,002 clips,
  interval -3.2 to +0.4): level, not ahead. The published file is 1.5 behind on the same measure.
- **The rule for a gain on that measure is met, by 0.01 points.** The lowest in-order run (O1, -1.399) is above the
  highest shipped-recipe run (R3, -1.408), less than one clip's difference. In plain words the in-order runs are
  -1.0 to -1.4 behind Apple and the shipped recipe -1.4 to -3.0: the in-order runs land at the good end of the
  shipped recipe's range every time, and two of three shipped-recipe runs land lower. Where it comes from is the
  mode on minor-labelled songs (pooled, with the home note right: 87.4 to 88.4 against 83.9 to 88.3), not the
  home note. That is a narrower spread, not a better best: R3 alone equals O1.
- **Cost**: 10,656 more numbers (+4.5 percent, 21 KB), +0.14 percent arithmetic.

## What was built, and why

**What one unit of the shipped model sees.** Measured on the model (`python kt_x23.py reach`: one input frame is
changed and the outputs that move are found): one unit at the end of the convolutions sees 70 frames, **14 seconds**,
and there is one unit every 8 frames, 1.6 seconds. The model scores each 14-second window on its own and averages the
windows' scores over the song. The mean is the same in any order, so nothing longer than 14 seconds, such as which
chord an eight- or sixteen-bar phrase returns to, can count except as how often each window's answer comes up.

**The change.** One layer between the per-moment features and the answer: a gated recurrent unit (GRU) with 24 numbers
of memory reads the 48 numbers of each 1.6-second step forward through the song, a second reads them backward, and the
two give 48 numbers per step. They are added to the step's own 48 numbers; the shipped 1x1 layer turns the sum into 24
scores, averaged over the song as before. Everything else is the shipped recipe (`kt_x4.py cnn mix`), threshold 0.5.

- *Recurrent, not attention.* Attention with no sense of position treats the song as a set, the same in any order;
  giving it positions means choosing a scale of distance tied to a length, and the model is taught on 30-second
  snippets and read on two-minute stretches. A recurrent layer reads order by construction, runs at any length with
  the same numbers and costs the same per step.
- *Both directions,* because a chord is heard as home by what leads to it and by what follows it.
- *Added to the step's own numbers,* so the shipped evidence stays and the layer can only add to it.

**A long song.** As shipped, a song is read in stretches of 600 frames (two minutes) and the stretches' scores are
averaged by length. Each stretch is read as one sequence of up to 75 steps, the memory starting empty at the stretch's
start in each direction: order counts inside a stretch, not across stretches. Every test clip is two minutes or
shorter, so each is one stretch. The model is taught on 30-second snippets (18 steps).

**Size and time** (`python kt_x23.py cost`):

| | Shipped | In order | Added |
|---|---:|---:|---:|
| Numbers in the file | 235,598 | 246,254 | 10,656 (+4.5 percent) |
| Bytes as 16-bit numbers | 471,196 | 492,508 | 21,312 |
| Multiply-adds, one two-minute stretch | 557.5 million | 558.3 million | 0.78 million (+0.14 percent) |
| CPU time, one two-minute stretch, one thread (PyTorch, read from the 16-bit numbers) | 35.7 ms | 43.6 ms | 7.9 ms |

The extra time in PyTorch is mostly the GRU's per-step overhead; the arithmetic it adds is a seventh of a percent. Its
steps must run one after another, but each is one 72 x 48 and one 72 x 24 matrix-times-vector per direction, a
logistic and a tanh: about forty lines of plain Swift, not written in this trial. Read from the 16-bit numbers, the
model's scores match PyTorch's to within 1e-4 (rounding).

<!-- tables: written by kt_x23.py tables; begin -->

### 1. The part this is aimed at: the home note, every clip given its likeliest key

Over the clips with an Apple key (2,709: key trial X19's). Not sure: S's answer is neither a key nor a home note (the committed sheets).

| Reader | All: home note right | MTG | GiantSteps Key | GTZAN | S not sure: clips | home note right | GiantSteps Key, S not sure: clips | home note right | All: scale right | S not sure: scale right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple | 77.4 | 76.4 | 76.0 | 79.9 | 469 | 53.5 | 89 | 50.6 | 72.3 | 54.4 |
| S (published file) | 73.9 | 75.0 | 69.7 | 75.5 | 469 | 40.7 | 89 | 29.2 | 68.8 | 43.7 |
| R1 | 74.0 | 74.9 | 69.3 | 76.1 | 469 | 40.1 | 89 | 31.5 | 67.6 | 41.8 |
| R2 | 74.2 | 75.4 | 70.8 | 74.8 | 469 | 40.7 | 89 | 34.8 | 67.7 | 41.2 |
| R3 | 74.0 | 75.0 | 70.5 | 75.1 | 469 | 40.9 | 89 | 36.0 | 69.6 | 45.2 |
| O1 (candidate) | 74.1 | 75.2 | 69.2 | 76.0 | 469 | 40.5 | 89 | 33.7 | 69.2 | 43.3 |
| O2 | 74.0 | 75.8 | 68.5 | 75.4 | 469 | 40.9 | 89 | 27.0 | 70.0 | 43.1 |
| O3 | 73.9 | 75.0 | 70.0 | 75.1 | 469 | 41.2 | 89 | 33.7 | 69.2 | 43.1 |

Every answer by kind, percent of the clips (all 2,709, and the clips S is not sure of):

| Reader | Clips | Right | Parallel | Relative | A neighbouring scale | Further away |
|---|---|---:|---:|---:|---:|---:|
| Apple | all, 2,709 | 67.8 | 9.6 | 4.5 | 10.0 | 8.2 |
| S (published file) | all, 2,709 | 63.3 | 10.7 | 5.5 | 11.4 | 9.1 |
| R1 | all, 2,709 | 62.0 | 12.0 | 5.6 | 11.8 | 8.6 |
| R2 | all, 2,709 | 62.5 | 11.7 | 5.3 | 11.6 | 9.0 |
| R3 | all, 2,709 | 63.8 | 10.2 | 5.8 | 11.8 | 8.3 |
| O1 (candidate) | all, 2,709 | 63.6 | 10.5 | 5.6 | 11.7 | 8.6 |
| O2 | all, 2,709 | 64.1 | 9.9 | 5.8 | 11.9 | 8.2 |
| O3 | all, 2,709 | 63.5 | 10.4 | 5.7 | 12.1 | 8.3 |
| Apple | S not sure, 469 | 47.3 | 6.2 | 7.0 | 19.2 | 20.3 |
| S (published file) | S not sure, 469 | 34.1 | 6.6 | 9.6 | 24.5 | 25.2 |
| R1 | S not sure, 469 | 32.8 | 7.2 | 9.0 | 27.3 | 23.7 |
| R2 | S not sure, 469 | 33.7 | 7.0 | 7.5 | 26.7 | 25.2 |
| R3 | S not sure, 469 | 34.8 | 6.2 | 10.4 | 25.8 | 22.8 |
| O1 (candidate) | S not sure, 469 | 33.5 | 7.0 | 9.8 | 25.2 | 24.5 |
| O2 | S not sure, 469 | 33.3 | 7.7 | 9.8 | 26.9 | 22.4 |
| O3 | S not sure, 469 | 33.5 | 7.7 | 9.6 | 26.2 | 23.0 |

O1's home note right, paired, against Apple's and against S's on the same clips:

| Comparison | Clips | The first right, percent | The second right, percent | First minus second, points | 95 percent interval | Only the first right | Only the second right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| O1 against Apple, all | 2,709 | 74.1 | 77.4 | -3.3 | -4.8 to -1.7 | 173 | 262 | under 0.0001 |
| O1 against S, all | 2,709 | 74.1 | 73.9 | +0.1 | -0.7 to +1.1 | 77 | 73 | 0.807 |
| O1 against Apple, S not sure | 469 | 40.5 | 53.5 | -13.0 | -18.1 to -7.9 | 50 | 111 | under 0.0001 |
| O1 against S, S not sure | 469 | 40.5 | 40.7 | -0.2 | -4.5 to +4.1 | 49 | 50 | 1.000 |
| O1 against Apple, GiantSteps Key | 603 | 69.2 | 76.0 | -6.8 | -9.8 to -3.6 | 25 | 66 | under 0.0001 |
| O1 against S, GiantSteps Key | 603 | 69.2 | 69.7 | -0.5 | -2.0 to +0.8 | 8 | 11 | 0.648 |
| O1 against Apple, GiantSteps Key, S not sure | 89 | 33.7 | 50.6 | -16.9 | -29.2 to -5.6 | 8 | 23 | 0.011 |
| O1 against S, GiantSteps Key, S not sure | 89 | 33.7 | 29.2 | +4.5 | -3.4 to +12.4 | 8 | 4 | 0.388 |

### 2. Main measure: against Apple, on the clips where the reader shows a key

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| O1 (candidate), MTG | 912 | 70.9 | 72.0 | -1.1 | -4.2 to +1.9 | 94 | 104 | 0.523 |
| O1 (candidate), GiantSteps Key | 486 | 71.0 | 76.7 | -5.8 | -9.1 to -2.5 | 19 | 47 | 0.0008 |
| O1 (candidate), GTZAN | 604 | 77.8 | 76.2 | +1.7 | -1.5 to +5.0 | 55 | 45 | 0.368 |
| **O1 (candidate), pooled** | 2,002 | 73.0 | 74.4 | -1.4 | -3.2 to +0.4 | 168 | 196 | 0.157 |
| O1 (candidate), pooled, major-labelled | 632 | 71.5 | 63.3 | +8.2 | +4.7 to +11.7 | 92 | 40 | under 0.0001 |
| O1 (candidate), pooled, minor-labelled | 1,370 | 73.7 | 79.6 | -5.8 | -8.0 to -3.6 | 76 | 156 | under 0.0001 |
| S (published file), pooled (its answers in the committed sheets) | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| O1 read in 30-second stretches, pooled (reported only) | 1,945 | 74.6 | 75.2 | -0.6 | -2.5 to +1.2 | 161 | 173 | 0.547 |

Every run, pooled (R: the shipped recipe trained here; O: in order; 1 to 3 the seeds):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| R3 | 1,989 | 73.6 | 75.0 | -1.4 | -3.3 to +0.4 | 163 | 191 | 0.151 |
| O1 | 2,002 | 73.0 | 74.4 | -1.4 | -3.2 to +0.4 | 168 | 196 | 0.157 |
| O2 | 2,038 | 72.9 | 73.9 | -1.0 | -2.9 to +0.8 | 174 | 195 | 0.298 |
| O3 | 1,981 | 72.9 | 74.3 | -1.3 | -3.2 to +0.6 | 162 | 188 | 0.181 |

### 3. MTG

Over the clips with an Apple key. Apple gives every clip a key. S's 'shown' is its answer 'key' in the committed sheets. Spread: highest minus lowest of three trainings.

| Measure | Apple | S | R1 | R2 | R3 | R spread | O1 | O2 | O3 | O spread | O mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 73.1 | 72.4 | 72.6 | 71.7 | 0.9 | 71.8 | 74.1 | 71.4 | 2.7 | +0.2 |
| Shown keys right | 65.2 | 69.9 | 68.4 | 69.0 | 72.1 | 3.7 | 70.9 | 70.4 | 70.0 | 0.9 | +0.6 |
| Every clip given a key: key right | 65.2 | 61.0 | 58.8 | 59.5 | 61.4 | 2.6 | 61.3 | 62.2 | 60.9 | 1.3 | +1.5 |
| Every clip: home note right | 76.4 | 75.0 | 74.9 | 75.4 | 75.0 | 0.5 | 75.2 | 75.8 | 75.0 | 0.8 | +0.3 |
| Mode right when the home note is right: major-labelled | 58.6 | 76.2 | 78.1 | 77.9 | 75.1 | 3.1 | 75.4 | 76.2 | 75.2 | 1.0 | -1.4 |
| The same, minor-labelled | 95.8 | 83.8 | 78.7 | 79.5 | 85.2 | 6.4 | 84.3 | 84.8 | 83.8 | 0.9 | +3.1 |
| The same, mean of the two | 77.2 | 80.0 | 78.4 | 78.7 | 80.1 | 1.7 | 79.8 | 80.5 | 79.5 | 0.9 | +0.9 |

### 3. GiantSteps Key

Over the clips with an Apple key. Apple gives every clip a key. S's 'shown' is its answer 'key' in the committed sheets. Spread: highest minus lowest of three trainings.

| Measure | Apple | S | R1 | R2 | R3 | R spread | O1 | O2 | O3 | O spread | O mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 80.1 | 79.1 | 78.6 | 78.1 | 1.0 | 80.6 | 80.8 | 78.8 | 2.0 | +1.4 |
| Shown keys right | 71.5 | 73.1 | 70.2 | 73.2 | 72.0 | 3.0 | 71.0 | 71.7 | 72.4 | 1.4 | -0.1 |
| Every clip given a key: key right | 71.5 | 63.7 | 62.4 | 64.0 | 64.8 | 2.5 | 62.9 | 63.8 | 64.5 | 1.7 | +0.0 |
| Every clip: home note right | 76.0 | 69.7 | 69.3 | 70.8 | 70.5 | 1.5 | 69.2 | 68.5 | 70.0 | 1.5 | -1.0 |
| Mode right when the home note is right: major-labelled | 60.3 | 68.4 | 68.4 | 71.2 | 69.5 | 2.8 | 70.2 | 71.2 | 69.5 | 1.7 | +0.6 |
| The same, minor-labelled | 99.0 | 95.0 | 93.4 | 93.5 | 95.6 | 2.3 | 94.2 | 96.9 | 95.9 | 2.7 | +1.5 |
| The same, mean of the two | 79.7 | 81.7 | 80.9 | 82.3 | 82.6 | 1.7 | 82.2 | 84.0 | 82.7 | 1.9 | +1.0 |

### 3. GTZAN

Over the clips with an Apple key. Apple gives every clip a key. S's 'shown' is its answer 'key' in the committed sheets. Spread: highest minus lowest of three trainings.

| Measure | Apple | S | R1 | R2 | R3 | R spread | O1 | O2 | O3 | O spread | O mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 72.4 | 75.6 | 73.2 | 72.6 | 3.0 | 72.2 | 73.0 | 71.7 | 1.3 | -1.5 |
| Shown keys right | 69.1 | 76.9 | 76.3 | 75.7 | 76.9 | 1.3 | 77.8 | 77.9 | 77.8 | 0.1 | +1.5 |
| Every clip given a key: key right | 69.1 | 66.4 | 66.6 | 65.8 | 66.7 | 1.0 | 67.7 | 67.2 | 66.7 | 1.0 | +0.8 |
| Every clip: home note right | 79.9 | 75.5 | 76.1 | 74.8 | 75.1 | 1.3 | 76.0 | 75.4 | 75.1 | 0.8 | +0.2 |
| Mode right when the home note is right: major-labelled | 97.0 | 91.3 | 92.3 | 93.1 | 92.1 | 1.1 | 92.4 | 92.3 | 92.2 | 0.1 | -0.2 |
| The same, minor-labelled | 77.9 | 85.2 | 83.8 | 83.9 | 86.3 | 2.5 | 86.5 | 86.7 | 86.1 | 0.6 | +1.7 |
| The same, mean of the two | 87.5 | 88.2 | 88.0 | 88.5 | 89.2 | 1.2 | 89.4 | 89.5 | 89.2 | 0.3 | +0.8 |

### 3. Pooled over the three sets

Over the clips with an Apple key. Apple gives every clip a key. S's 'shown' is its answer 'key' in the committed sheets. Spread: highest minus lowest of three trainings.

| Measure | Apple | S | R1 | R2 | R3 | R spread | O1 | O2 | O3 | O spread | O mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 74.4 | 74.9 | 74.1 | 73.4 | 1.4 | 73.9 | 75.2 | 73.1 | 2.1 | -0.0 |
| Shown keys right | 67.8 | 72.8 | 71.3 | 72.0 | 73.6 | 2.3 | 73.0 | 72.9 | 72.9 | 0.1 | +0.7 |
| Every clip given a key: key right | 67.8 | 63.3 | 62.0 | 62.5 | 63.8 | 1.8 | 63.6 | 64.1 | 63.5 | 0.6 | +1.0 |
| Every clip: home note right | 77.4 | 73.9 | 74.0 | 74.2 | 74.0 | 0.1 | 74.1 | 74.0 | 73.9 | 0.1 | -0.0 |
| Mode right when the home note is right: major-labelled | 77.1 | 82.2 | 83.5 | 83.9 | 81.9 | 2.0 | 82.5 | 82.8 | 82.2 | 0.6 | -0.6 |
| The same, minor-labelled | 92.2 | 87.2 | 83.9 | 84.4 | 88.3 | 4.3 | 87.4 | 88.4 | 87.6 | 1.0 | +2.3 |
| The same, mean of the two | 84.6 | 84.7 | 83.7 | 84.1 | 85.1 | 1.4 | 85.0 | 85.6 | 84.9 | 0.7 | +0.8 |

### The trained files (none committed)

Each is remade by `python kt_x23.py train <recipe> <seed> --threads 1` and read by `python kt_x23.py read`.

| Run | Command | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Numbers | Bytes | Training, hours | SHA-256 of the 16-bit numbers |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R1 | `train shipped 1` | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | 2.7 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `train shipped 2` | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | 2.7 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| R3 | `train shipped 3` | 112 | 70.2 | 70.2 | 0.1097 | 1.3984 | 235,598 | 471,196 | 2.7 | `608f3c2c97ab6e2cba3598cfc595c8e4b1fb62c6aa582539f702173850a73f6c` |
| O1 | `train order 1` | 112 | 69.1 | 69.1 | 0.1097 | 1.3984 | 246,254 | 492,508 | 2.8 | `0010f9165cc2b9cb411834605d71af090143d16a05c0cc38b44605fa7c51d84f` |
| O2 | `train order 2` | 88 | 67.6 | 67.6 | 0.1097 | 1.3522 | 246,254 | 492,508 | 2.8 | `a797aef1709c54d1e9729d024d2dd9d4290cd5865ef34914a332f3cc571adcf4` |
| O3 | `train order 3` | 120 | 69.7 | 69.1 | 0.1097 | 1.3984 | 246,254 | 492,508 | 2.5 | `35e342378ce47c772673028cc76df4555162d32f81101dec2bf0d517a4015e44` |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Ahead of Apple: O1's pooled difference above zero, interval excluding zero | -1.4 points, interval -3.2 to +0.4 | no |
| The design on the home note right, all 2,709 clips: lowest O above highest R (gain), highest O below lowest R (loss) | O 73.94 to 74.09; R 74.01 to 74.16 | flat |
| The design on the pooled difference with Apple on shown keys: lowest O above highest R (gain), highest O below lowest R (loss) | O -1.40 to -1.03; R -3.01 to -1.41 | a gain |
| The design on the home note right, the clips S is not sure of: lowest O above highest R (gain), highest O below lowest R (loss) | O 40.51 to 41.15; R 40.09 to 40.94 | flat |

**Ahead of Apple: no. On the home note right, all 2,709 clips: flat. On the pooled difference with Apple on shown keys: a gain. On the home note right, the clips S is not sure of: flat.**

<!-- tables: end -->

## What can be said

- **Order, read this way, adds nothing to the home note.** A two-way memory that runs over every 1.6-second step
  of a two-minute stretch, with every training recording and the shipped recipe's teaching, ends with the same home
  note as the plain mean, on all the clips and on the doubted ones, on each of the three sets. If the home note were
  in how the harmony moves over 14 seconds or more, this layer could have used it; as taught here it did not. Key
  trial X27 found that a smoothing that only resists changing key between moments is worse than the plain mean; this
  layer was free to learn more than continuity and learned nothing that moves the home note either.
- **Nothing here says order does not matter to listeners.** It says this model, taught on 30-second snippets of about
  3,000 recordings, does not find more in it. Most training recordings are 30 seconds or shorter (loops, Free Music
  Archive clips), so the layer rarely saw a long passage whole while learning.
- **What the in-order runs do show is steadiness, mostly in the mode.** Their three runs sit within 0.4 points of one
  another on the main measure where the shipped recipe's spread 1.6 points, and their minor-labelled mode is steadily
  where the published file's is. Three runs a side cannot tell whether that is the layer or chance; the shipped recipe
  has landed anywhere from 0.8 to 3.1 points behind Apple in earlier letters (X11, X16), and R1 to R3 fall inside that.
- **A lead, reported and not used:** O1 read in 30-second stretches (the length it was taught on) in place of
  two-minute ones shows 1,945 clips a key, right on 74.6 percent against Apple's 75.2 (-0.6, interval -2.5 to +1.2).
  That is a different set of clips from the reading as shipped, and no shipped-recipe run was read that way, so it
  is not a comparison; it is a reason to test the reading length on validation recordings before anything else.
- **Recommendation:** do not ship this layer for the home note. If the steadiness is wanted, the teacher method
  (X10, X11) gave a similar narrowing at no cost in size.

## What I could not verify

- **That the trained files can be remade bit for bit.** Each run sets its seed before the model is made and runs on
  one thread, so a rerun in the same environment should give the same file, but no run was repeated to check. The
  first four runs kept going while this session was idle for a time; each saves its state after every validation
  pass, and none had to pick up from a saved state (their logs show every pass in order).
- **The cost on a phone.** Size and arithmetic are counted; time was measured in PyTorch on this machine, not in
  Swift and not on a phone. The layer was not written in LearnedKey.swift.
- **Why the 30-second reading differs.** Not looked into, by the rule that nothing is chosen on test clips.
- **The published file itself.** It is not in this environment; its answers come from the committed sheets, as in key
  trial X19. Its figures here (home note 73.9 percent; 2,016 clips shown, 72.8 against 74.3) match X19 and X6, but
  its 24 probabilities were not read again here.
- **The doubted clips' count.** 469 clips, where the brief's figures (40.6 and 53.4 percent) suggest X19 counted one
  clip differently; here they are 40.7 and 53.5. Not traced.
- **Twenty of the 8,352 open clips could not be decoded**, as in the shipped run (8,332 read there too), and two
  human-labelled recordings (FMAK 61480 and 74090) and one loop shorter than 0.75 seconds were skipped; the training
  counts (941 human-labelled, 2,000 pseudo-labelled, 188 validation, 52.4 percent minor) are the shipped run's.

## How to remake it

```bash
export DECKIE_KT_DATA=/path/outside/the/repo/data DECKIE_KT_CACHE=/path/outside/the/repo/cache
python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py fma && python kt_fetch.py wtc && python kt_fetch.py tests
bash x9_fetch.sh <folder> gtzan          # and link <folder>/gtzan as $DECKIE_KT_DATA/gtzan
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x23.py feats --jobs 4
python kt_x23.py train order 1 --threads 1   # and order 2, order 3, shipped 1, shipped 2, shipped 3 (about 2.7 hours each)
python kt_x23.py read --jobs 4 && python kt_x23.py tables
```
