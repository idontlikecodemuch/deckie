# Key trial X32: the control for X31

Evaluation only. No audio, data set or trained number is in the repository, and no model file is published. The
runs, the one candidate (C0), the measures and the rule were fixed at the top of `kt_x32.py` and committed (187a0bb)
before any training ran and before any test score was looked at.

**Verdict, by the rule: mixed.** On the exact key the C runs sit inside the R range (61.8 to 63.3 percent of every
clip against 62.0 to 64.1). Against Apple, the best C run is 0.1 points above the best R run (0.8 behind against
0.9 behind), so by the letter of the rule the C runs do not "fall back into the R range" on both measures. In
substance the model alone gives no gain. And remade in one place, X31's gain itself does not hold: the UL runs are
inside the R range on the exact key too (62.3 to 63.7). **On this evidence the small model should not replace the
shipped one.**

## What was run

- **C0, C1, C2:** X31's small model (`ChromaNet`, 61,550 numbers) from random numbers, trained by the shipped recipe
  exactly as X31's `train UL` applies it, with the same three seeds. No no-label stage.
- **R0, R1, R2:** the shipped recipe on the shipped model (235,598 numbers).
- **UL0, UL1, UL2:** X31's recipe: the no-label stage, then the shipped recipe.
- **S:** the published file, for reference.

## Every run was made here (R0 did not match X31's)

The plan was to train R0 first and compare it with X31's R0. It did not match:

| | Here | X31 |
|---|---|---|
| SHA-256 of R0's numbers | `229c2a70...` | `675bcb35...` |
| Pass kept, validation exact | 120, 70.2 | 44, 70.7 |
| Test clips with the same top key and probability | 0 of 2,711 | |
| Test clips with the same top key | 2,330 of 2,711 | |

The published file reads exactly as in X31 here: all 2,711 clips' 24 probabilities are identical. So the features
are the same, and the difference comes from the training arithmetic on this machine. The software is the same: torch
2.15.0 CPU, numpy 2.5.5, one thread a run. As the plan says, R1, R2 and UL0 to UL2 were then trained here too, so
all nine runs compared on this page were made in one place. X31's runs are not used. C0 to C2 trained alongside R0,
one thread each, which the plan allows.

**The no-label pool is not X31's.** Key trial X20's pool is rebuilt from the catalogues as they stand on the day
(`kt_x20.py survey`, `lists`), and the Internet Archive's netlabel catalogue had changed since Dec 5. The pool had
9,419 entries here against X31's 10,952. The committed `x20_test.tsv` and `x20_train.tsv` were restored unchanged.
The no-label training had 11,152 recordings (5,906 whole songs and 5,246 thirty-second clips), 476.7 hours, against
X31's 11,407 recordings and 508.4 hours. Licences: CC BY, CC0 or public domain only, as in X31.

As in X31, the no-label stage failed the check in all three runs. The check counts how often two places of one
song agree on the likeliest scale; learning needs at least 50 percent and at least 30 points above the starting
numbers:

| Run | Two places agree, trained (percent) | Starting numbers (percent) | Learned | Hours of computing |
|---|---:|---:|---|---:|
| U0 | 52.8 | 32.4 | no | 3.3 |
| U1 | 46.6 | 28.4 | no | 3.3 |
| U2 | 47.9 | 25.8 | no | 3.2 |

## Reading the result

- **The home note (first measure):** flat everywhere. Over every clip with an Apple key it is right 73.7 to 73.9
  percent of the time for C, 74.0 to 74.2 for R and 72.9 to 74.1 for UL. Apple: 77.4.
- **The exact key (measure a):** C 61.8 to 63.3, R 62.0 to 64.1, UL 62.3 to 63.7. Apple: 67.8. The three ranges
  overlap. X31's ranges were 64.4 to 65.2 for UL and 62.0 to 63.5 for R. That gap closes here: the best R run is
  higher and every UL run lower.
- **Against Apple on the clips shown a key (measure b):** C 3.4 to 0.8 points behind, R 3.0 to 0.9 behind, UL 2.9
  behind to level. Each group's spread (2.1 to 2.9 points) is larger than any difference between groups.
- **At equal numbers of shown clips** (each reader's 1,900 surest clips): C 3.1 to 0.3 behind, R 2.1 to 0.9 behind,
  UL 2.9 behind to level. Same picture.
- **The candidate C0** is 3.4 points behind Apple (interval 5.5 to 1.4 behind), so it is not ahead.

The rule fixed in advance reads "mixed". The figures say there is no gain to attribute to either the model or its
no-label start. X31's UL-over-R result was within the variation between trainings and between machines. Because the
gain does not hold, nothing here calls for porting `ChromaNet` to the Swift core.

## One change after the plan was committed

The verdict table's code dropped Apple's value from one dictionary and stopped with an error the first time
`tables` ran. The fix is one line (commit history); no measure, run or rule changed.

<!-- tables: written by kt_x32.py tables; begin -->

### 1. First: the home note, every clip given a key

Over the clips with an Apple key; every reader's likeliest key. S not sure: the published file shows neither a key nor a home note at 0.5. Wrong answers by kind (kt_x19.kind), per 100 clips.

| Measure | Apple | S | R0 | R1 | R2 | UL0 | UL1 | UL2 | C0 | C1 | C2 | R spread | UL spread | C spread | C mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Home note right, pooled (2,709 clips) | 77.4 | 73.9 | 74.0 | 74.0 | 74.2 | 72.9 | 73.9 | 74.1 | 73.7 | 73.8 | 73.9 | 0.1 | 1.2 | 0.2 | -0.3 |
| Home note right, MTG (1,270 clips) | 76.4 | 75.0 | 74.5 | 74.9 | 75.4 | 73.8 | 74.6 | 74.3 | 74.0 | 74.6 | 74.3 | 0.9 | 0.8 | 0.6 | -0.6 |
| Home note right, GiantSteps Key (603 clips) | 76.0 | 69.7 | 69.7 | 69.3 | 70.8 | 68.5 | 68.8 | 70.1 | 70.0 | 69.3 | 70.0 | 1.5 | 1.7 | 0.7 | -0.2 |
| Home note right, GTZAN (836 clips) | 79.9 | 75.5 | 76.6 | 76.1 | 74.8 | 74.8 | 76.6 | 76.6 | 75.8 | 75.7 | 76.0 | 1.8 | 1.8 | 0.2 | +0.0 |
| Home note right, pooled, S not sure (468 clips) | 53.4 | 40.6 | 40.4 | 40.2 | 40.6 | 38.2 | 41.7 | 41.2 | 40.4 | 40.6 | 41.5 | 0.4 | 3.4 | 1.1 | +0.4 |
| Scale right, pooled (2,709 clips) | 72.3 | 68.8 | 69.3 | 67.6 | 67.7 | 69.0 | 69.7 | 67.9 | 67.1 | 69.1 | 68.3 | 1.7 | 1.8 | 1.9 | -0.0 |
| Scale right, pooled, S not sure (468 clips) | 54.3 | 43.6 | 41.5 | 41.7 | 41.0 | 44.0 | 45.9 | 44.4 | 42.5 | 44.4 | 44.4 | 0.6 | 1.9 | 1.9 | +2.4 |
| Key right, pooled (measure a) (2,709 clips) | 67.8 | 63.2 | 64.1 | 62.0 | 62.5 | 63.2 | 63.7 | 62.3 | 61.8 | 63.3 | 63.0 | 2.1 | 1.4 | 1.5 | -0.1 |
| Wrong: parallel, per 100, pooled (2,709 clips) | 9.6 | 10.7 | 9.9 | 12.0 | 11.7 | 9.7 | 10.2 | 11.8 | 11.9 | 10.4 | 10.8 | 2.1 | 2.1 | 1.4 | -0.2 |
| Wrong: relative, per 100, pooled (2,709 clips) | 4.5 | 5.5 | 5.1 | 5.6 | 5.3 | 5.8 | 6.0 | 5.6 | 5.4 | 5.8 | 5.3 | 0.4 | 0.4 | 0.5 | +0.1 |
| Wrong: a neighbouring scale, per 100, pooled (2,709 clips) | 10.0 | 11.4 | 12.1 | 11.8 | 11.6 | 12.6 | 11.5 | 11.3 | 11.7 | 11.4 | 11.9 | 0.6 | 1.3 | 0.6 | -0.2 |
| Wrong: further away, per 100, pooled (2,709 clips) | 8.2 | 9.1 | 8.7 | 8.6 | 9.0 | 8.7 | 8.6 | 9.0 | 9.3 | 9.1 | 8.9 | 0.4 | 0.5 | 0.4 | +0.3 |

### 2. Main measure (b): against Apple, on the clips where the reader shows a key at 0.5

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate (C0), MTG | 882 | 68.6 | 72.2 | -3.6 | -7.1 to -0.1 | 108 | 140 | 0.049 |
| Candidate (C0), GiantSteps Key | 472 | 68.9 | 77.1 | -8.3 | -11.7 to -4.9 | 17 | 56 | under 0.0001 |
| Candidate (C0), GTZAN | 627 | 77.4 | 76.9 | +0.5 | -2.7 to +3.7 | 53 | 50 | 0.844 |
| **Candidate (C0), pooled** | 1,981 | 71.4 | 74.9 | -3.4 | -5.5 to -1.4 | 178 | 246 | 0.0011 |
| Candidate (C0), pooled, major-labelled | 634 | 77.6 | 65.8 | +11.8 | +8.2 to +15.5 | 110 | 35 | under 0.0001 |
| Candidate (C0), pooled, minor-labelled | 1,347 | 68.5 | 79.1 | -10.6 | -13.0 to -8.2 | 68 | 211 | under 0.0001 |
| **X31's candidate (UL0), pooled** | 1,890 | 74.4 | 74.4 | 0.0 | -1.9 to +1.9 | 163 | 163 | 1.000 |
| X31's candidate (UL0), pooled, major-labelled | 590 | 72.5 | 64.6 | +8.0 | +4.4 to +11.5 | 83 | 36 | under 0.0001 |
| X31's candidate (UL0), pooled, minor-labelled | 1,300 | 75.2 | 78.8 | -3.6 | -5.8 to -1.5 | 80 | 127 | 0.0013 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |

Every run, pooled (R: the shipped recipe on the shipped model; UL: X31's no-label model, then the shipped recipe; C: this model from random numbers, then the shipped recipe; 0, 1, 2 the seeds):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0 | 1,989 | 73.7 | 74.5 | -0.9 | -2.7 to +1.0 | 164 | 181 | 0.389 |
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| UL0 | 1,890 | 74.4 | 74.4 | 0.0 | -1.9 to +1.9 | 163 | 163 | 1.000 |
| UL1 | 1,943 | 73.1 | 74.6 | -1.5 | -3.4 to +0.4 | 168 | 197 | 0.143 |
| UL2 | 1,904 | 71.5 | 74.4 | -2.9 | -4.9 to -0.9 | 170 | 225 | 0.0065 |
| C0 | 1,981 | 71.4 | 74.9 | -3.4 | -5.5 to -1.4 | 178 | 246 | 0.0011 |
| C1 | 1,941 | 74.0 | 74.9 | -0.8 | -2.7 to +1.0 | 162 | 178 | 0.416 |
| C2 | 1,909 | 72.9 | 74.3 | -1.4 | -3.3 to +0.5 | 166 | 193 | 0.170 |

At equal numbers of shown clips: each reader's 1,900 surest clips among the 2,709 with an Apple key, pooled (read beside the main measure; the rule does not use it):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 1,900 | 74.0 | 75.3 | -1.3 | -3.1 to +0.5 | 145 | 170 | 0.176 |
| R0 | 1,900 | 74.7 | 75.6 | -0.9 | -2.7 to +0.9 | 151 | 169 | 0.342 |
| R1 | 1,900 | 72.9 | 75.0 | -2.1 | -4.1 to -0.1 | 159 | 199 | 0.039 |
| R2 | 1,900 | 73.1 | 75.1 | -2.0 | -3.9 to -0.1 | 160 | 198 | 0.050 |
| UL0 | 1,900 | 74.3 | 74.3 | 0.0 | -1.9 to +1.9 | 165 | 165 | 1.000 |
| UL1 | 1,900 | 73.3 | 74.8 | -1.5 | -3.4 to +0.4 | 161 | 190 | 0.135 |
| UL2 | 1,900 | 71.5 | 74.4 | -2.9 | -4.9 to -0.9 | 169 | 224 | 0.0064 |
| C0 | 1,900 | 72.3 | 75.3 | -3.1 | -5.1 to -1.0 | 171 | 229 | 0.0043 |
| C1 | 1,900 | 74.7 | 75.0 | -0.3 | -2.2 to +1.5 | 160 | 166 | 0.782 |
| C2 | 1,900 | 73.0 | 74.4 | -1.4 | -3.4 to +0.5 | 164 | 191 | 0.168 |

### 3. MTG, 1,270

Apple gives every clip a key; its column is over the 1,270 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | UL0 | UL1 | UL2 | C0 | C1 | C2 | R spread | UL spread | C spread | C mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown at 0.5, percent of clips | 100.0 | 73.1 | 71.8 | 72.4 | 72.6 | 66.2 | 68.5 | 66.9 | 69.4 | 66.9 | 66.3 | 0.8 | 2.3 | 3.1 | -4.7 |
| Shown keys right | 65.2 | 69.9 | 71.5 | 68.4 | 69.0 | 72.9 | 71.7 | 67.4 | 68.6 | 72.5 | 70.9 | 3.0 | 5.5 | 3.9 | +1.0 |
| Every clip given a key: key right | 65.2 | 60.9 | 61.7 | 58.8 | 59.5 | 60.7 | 60.9 | 58.3 | 57.7 | 60.6 | 60.0 | 2.9 | 2.7 | 2.8 | -0.6 |
| Every clip: home note right | 76.4 | 75.0 | 74.5 | 74.9 | 75.4 | 73.8 | 74.6 | 74.3 | 74.0 | 74.6 | 74.3 | 0.9 | 0.8 | 0.6 | -0.6 |
| Mode right when the home note is right: major-labelled | 58.6 | 76.2 | 75.0 | 78.1 | 77.9 | 75.1 | 78.1 | 81.5 | 83.0 | 74.1 | 79.6 | 3.1 | 6.4 | 8.9 | +1.9 |
| The same, minor-labelled | 95.8 | 83.7 | 86.5 | 78.7 | 79.5 | 85.6 | 83.5 | 77.0 | 75.6 | 84.6 | 81.2 | 7.8 | 8.6 | 9.0 | -1.1 |
| The same, mean of the two | 77.2 | 80.0 | 80.8 | 78.4 | 78.7 | 80.3 | 80.8 | 79.2 | 79.3 | 79.3 | 80.4 | 2.3 | 1.6 | 1.1 | +0.4 |

### 3. GiantSteps Key, 604

Apple gives every clip a key; its column is over the 603 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | UL0 | UL1 | UL2 | C0 | C1 | C2 | R spread | UL spread | C spread | C mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown at 0.5, percent of clips | 100.0 | 80.0 | 78.8 | 79.0 | 78.5 | 74.3 | 76.2 | 74.2 | 78.1 | 77.0 | 76.5 | 0.5 | 2.0 | 1.7 | -1.5 |
| Shown keys right | 71.5 | 73.1 | 71.8 | 70.2 | 73.2 | 73.1 | 70.9 | 70.1 | 68.9 | 71.8 | 71.0 | 3.0 | 3.0 | 3.0 | -1.2 |
| Every clip given a key: key right | 71.5 | 63.6 | 63.4 | 62.3 | 63.9 | 63.2 | 62.4 | 63.1 | 61.9 | 64.1 | 63.6 | 1.7 | 0.8 | 2.2 | -0.0 |
| Every clip: home note right | 76.0 | 69.5 | 69.5 | 69.2 | 70.7 | 68.4 | 68.7 | 70.0 | 69.9 | 69.2 | 69.9 | 1.5 | 1.7 | 0.7 | -0.2 |
| Mode right when the home note is right: major-labelled | 60.3 | 68.4 | 67.2 | 68.4 | 71.2 | 67.3 | 67.2 | 71.2 | 69.5 | 69.0 | 69.6 | 4.0 | 4.0 | 0.7 | +0.4 |
| The same, minor-labelled | 99.0 | 95.0 | 95.3 | 93.4 | 93.5 | 96.4 | 94.9 | 93.1 | 91.7 | 96.4 | 94.3 | 1.9 | 3.2 | 4.7 | +0.1 |
| The same, mean of the two | 79.7 | 81.7 | 81.2 | 80.9 | 82.3 | 81.8 | 81.1 | 82.2 | 80.6 | 82.7 | 82.0 | 1.4 | 1.1 | 2.1 | +0.3 |

### 3. GTZAN, 837

Apple gives every clip a key; its column is over the 836 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | UL0 | UL1 | UL2 | C0 | C1 | C2 | R spread | UL spread | C spread | C mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown at 0.5, percent of clips | 100.0 | 72.3 | 71.8 | 75.5 | 73.1 | 71.8 | 73.4 | 72.6 | 75.0 | 74.9 | 72.4 | 3.7 | 1.6 | 2.6 | +0.6 |
| Shown keys right | 69.1 | 76.9 | 78.4 | 76.3 | 75.7 | 77.5 | 76.7 | 78.3 | 77.4 | 77.8 | 77.2 | 2.7 | 1.6 | 0.6 | +0.7 |
| Every clip given a key: key right | 69.1 | 66.4 | 68.1 | 66.5 | 65.8 | 67.0 | 68.8 | 67.9 | 67.9 | 66.9 | 67.3 | 2.3 | 1.8 | 1.0 | +0.5 |
| Every clip: home note right | 79.9 | 75.5 | 76.6 | 76.1 | 74.8 | 74.8 | 76.6 | 76.6 | 75.9 | 75.7 | 76.0 | 1.8 | 1.8 | 0.2 | +0.0 |
| Mode right when the home note is right: major-labelled | 97.0 | 91.3 | 92.0 | 92.3 | 93.1 | 91.5 | 92.7 | 95.5 | 94.7 | 92.4 | 93.3 | 1.2 | 4.0 | 2.3 | +1.0 |
| The same, minor-labelled | 77.9 | 85.2 | 86.4 | 83.6 | 84.0 | 88.1 | 87.5 | 83.1 | 85.1 | 84.9 | 84.7 | 2.9 | 5.0 | 0.5 | +0.2 |
| The same, mean of the two | 87.5 | 88.3 | 89.2 | 87.9 | 88.5 | 89.8 | 90.1 | 89.3 | 89.9 | 88.6 | 89.0 | 1.3 | 0.9 | 1.3 | +0.6 |

### 4. Beside the published figures: the weighted score on GiantSteps Key

mir_eval.key.weighted_score over the set's 604 clips, every clip given a key (Apple: its 603 clips); part credit for near misses, not the measure used elsewhere on this page.

| Reader | Weighted score |
|---|---:|
| Apple | 76.1 |
| S | 69.7 |
| R0 | 69.8 |
| R1 | 68.5 |
| R2 | 69.7 |
| UL0 | 69.6 |
| UL1 | 69.4 |
| UL2 | 69.8 |
| C0 | 68.5 |
| C1 | 70.6 |
| C2 | 69.9 |

### 5. The trained files (none committed)

SHA-256 of each model's numbers as 16-bit floats (R: kt_x4.folded's order, the shipped file's; C, UL: the state dict's order). Runs not listed are X31's (its page, section 6).

| Run | Command that remakes it | Stopped at pass | Validation exact (training) | Validation exact as read | Lean | Temperature | Numbers | Hours of training | SHA-256 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| R0 | `kt_x32.py train R 0` (seed 400) | 120 | 70.2 | 70.2 | 0.1097 | 1.3984 | 235,598 | 2.7 | `229c2a7036eafb036bd083d31b22c5cdbb34931798fa3614a732d84c23a25e0f` |
| R1 | `kt_x32.py train R 1` (seed 1) | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 2.4 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `kt_x32.py train R 2` (seed 2) | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 2.3 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| UL0 | `kt_x32.py train UL 0` (seed 400) | 88 | 69.7 | 68.6 | 0.1097 | 0.7395 | 61,550 | 2.9 | `02677f826a4fa915712f048e06867ce0402024bed6b79484daf1073b9af45b2f` |
| UL1 | `kt_x32.py train UL 1` (seed 1) | 60 | 69.7 | 68.6 | 0.1097 | 0.7647 | 61,550 | 2.9 | `b69b94465dd7f594457dd2227c445feaeeadf14f785c7924de993a2347a8ed8a` |
| UL2 | `kt_x32.py train UL 2` (seed 2) | 84 | 69.7 | 68.6 | 0.1097 | 0.7647 | 61,550 | 2.9 | `bccc96ef75fe1f7637f664ad86192939a34d46477fca9f5ad12853d326e85c01` |
| C0 | `kt_x32.py train C 0` (seed 400) | 60 | 69.7 | 68.6 | 0.1097 | 0.7395 | 61,550 | 3.2 | `041b7f5a0b33da0853fe36d3af867b097039904bb190dfd8b88c9fbfd28f4bd6` |
| C1 | `kt_x32.py train C 1` (seed 1) | 84 | 72.3 | 72.3 | 0.1097 | 0.7395 | 61,550 | 3.2 | `81bce4321da7a6841a47b0b94a76aa86eca05d6884109eebe0811e05fe190ec3` |
| C2 | `kt_x32.py train C 2` (seed 2) | 84 | 70.7 | 70.2 | 0.1097 | 0.7395 | 61,550 | 3.2 | `314e1d050019a679ccc10b27d2547282ff9bb21ab15691e8ccede2e1f2bd22cf` |

### The verdict, by the rule fixed before training

| Measure | C | R | UL | Apple | C against R | UL against R (X31's finding) |
|---|---|---|---|---|---|---|
| (a) Key right, every clip with an Apple key, pooled (percent) | 61.8 to 63.3 | 62.0 to 64.1 | 62.3 to 63.7 | 67.8 | in the R range or below | in the R range or below |
| (b) Main difference with Apple, pooled (points) | -3.4 to -0.8 | -3.0 to -0.9 | -2.9 to 0.0 | | partly above | partly above |
| Read beside: home note right, pooled (percent) | 73.7 to 73.9 | 74.0 to 74.2 | 72.9 to 74.1 | 77.4 | | |
| Read beside: 1,900 surest clips, difference with Apple (points) | -3.1 to -0.3 | -2.1 to -0.9 | -2.9 to 0.0 | | | |

C0 ahead of Apple (X31's rule): -3.4 points, interval -5.5 to -1.4: no.

**Mixed: neither the model alone nor the no-label start by the rule.**

<!-- tables: end -->
