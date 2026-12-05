# Key trial X17: one set of weights for all twelve keys

**In one line: the shared design does what it was built to do (a recording moved up a semitone gives exactly the
answer moved up a semitone), and it reads no better for it. The candidate is not ahead of Apple, and the three
shared trainings are not better than the three trainings of the shipped recipe.**

## The question

The shipped key model learns each of the twelve home notes separately. It is taught that keys move with pitch only
by showing it shifted copies of its training music. This trial asks whether a model that cannot do otherwise,
because one set of weights serves all twelve keys, reads keys better from the same training data.

## What was built, and why

The principle, fixed before anything was built: the model's sums must treat every semitone alike, so that turning
the input by a semitone can only turn the answer by a semitone.

- The model's picture of the sound has two rows per semitone over a little more than five octaves. It is laid on a
  ring of 144 rows (six whole octaves; the rows beyond the picture are empty).
- Every layer sees the ring as a ring: the pitch edge wraps round instead of ending. The time edge is unchanged.
- Pitch is halved once, to one row per semitone. The shipped model halves pitch three times, which is one reason
  it cannot be exact: a shift of one semitone is not a whole step after the second halving.
- The octaves are averaged onto a circle of twelve places. One small set of weights looks round that circle from
  each place and gives two scores there: major and minor with that place as home note. That is the 24 answers.
- So a key is not a thing the model stores twelve times. It is one pattern, read at twelve places.

Everything else is the shipped recipe (`kt_x4.py cnn mix`): the same data, the same shifted copies in training,
the same number of passes, the same way of choosing the stopping pass on the 188 validation recordings, the same
reading (16-bit numbers, the lean, a temperature fitted on validation, the threshold 0.5). The shifted copies were
kept for both designs so that the shape of the model is the only thing that differs; in real music a shift also
moves sound past the edges of the picture, and the copies teach that.

The test (`kt_x17.py selftest`): a picture turned by 1 to 11 semitones on the ring gives the same 24 scores turned
by as many places. It passes: the largest miss is 4.4e-16 in 64-bit arithmetic and 2.4e-07 with the 16-bit numbers
in 32-bit arithmetic, where the twelve places differ by 0.58. Two controls show the test can fail: a quarter-tone
turn misses by 1.36, and the shipped model's shape misses by 5.63. The same test on the three trained shared runs
is at the foot of the runs table below.

Size and speed: 220,696 numbers (441,392 bytes) against the shipped 235,598 (471,196 bytes). It does about 2.4
times the multiplications for each frame, because pitch is halved once and not three times; the Python reference
takes 0.047 seconds for a two-minute clip against 0.026.

## How it was run

- Six trainings in one environment: the shipped recipe at seeds 400, 1 and 2 (R0, R1, R2) and the shared design
  at the same seeds (E0, E1, E2). S is the published file.
- The candidate is E0, named in the script before any training began.
- The design, the candidate, the measures and the two rules of the verdict were committed before any test clip was
  read by a trained run.
- The machine stopped once while the three shared trainings were at pass 76 of 120. They were lost and started
  again from nothing with the same seeds; the three shipped-recipe trainings had finished and were kept. No test
  clip had been read at that point. The script now saves a training's state after every validation; none of the
  six finished trainings was resumed.
- One measure was added after the plan was committed and before any trained run had read a test clip: the home
  note right on every clip given a key (key trial X19's measure). It is marked as added in its table.

## The tables

<!-- tables: written by kt_x17.py tables; begin -->

### The check before the comparison

The published file read here, pooled over the three sets: a key shown on 2,016 clips with an Apple key, right on 72.8 percent against Apple's 74.3 (difference -1.5). On `main` (`x6_apple_gs_results.md`, read by the Swift reader): 2,016 clips, 72.8 against 74.3. The two agree within the tolerance fixed beforehand (10 clips, 0.3 points).

### The main measure: shown keys against Apple's on the same clips, pooled over MTG, GiantSteps Key and GTZAN

Clips with a plain label and an Apple key where the reader shows a key at 0.5. E0 is the candidate (the shared design); S is the published file.

| Reader, clips | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate (E0), MTG | 939 | 68.7 | 70.8 | -2.1 | -5.4 to +1.2 | 115 | 135 | 0.229 |
| Candidate (E0), GiantSteps Key | 470 | 71.3 | 75.1 | -3.8 | -7.0 to -0.6 | 20 | 38 | 0.025 |
| Candidate (E0), GTZAN | 634 | 75.4 | 75.4 | 0.0 | -3.2 to +3.3 | 57 | 57 | 1.000 |
| **Candidate (E0), pooled** | 2,043 | 71.4 | 73.2 | -1.9 | -3.9 to +0.1 | 192 | 230 | 0.072 |
| Candidate (E0), pooled, major-labelled | 658 | 73.6 | 62.5 | +11.1 | +7.6 to +14.7 | 114 | 41 | under 0.0001 |
| Candidate (E0), pooled, minor-labelled | 1,385 | 70.3 | 78.3 | -8.0 | -10.3 to -5.8 | 78 | 189 | under 0.0001 |
| Published file (S), MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S), GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S), GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |

Every run, pooled (R: the shipped recipe retrained here; E: the shared design):

| Run | Clips shown | Right, percent | Apple right, percent | Minus Apple, points | 95 percent interval | Sign test, p | Major-labelled, minus Apple | Minor-labelled, minus Apple |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 0.127 | +8.2 | -6.1 |
| R0 | 1,957 | 73.5 | 74.6 | -1.1 | -3.0 to +0.8 | 0.268 | +10.3 | -6.5 |
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 0.0031 | +8.2 | -8.3 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 0.0072 | +8.0 | -7.7 |
| E0 | 2,043 | 71.4 | 73.2 | -1.9 | -3.9 to +0.1 | 0.072 | +11.1 | -8.0 |
| E1 | 2,033 | 70.7 | 73.8 | -3.1 | -5.0 to -1.2 | 0.0019 | +7.5 | -8.0 |
| E2 | 2,063 | 68.1 | 73.4 | -5.4 | -7.5 to -3.2 | under 0.0001 | +12.0 | -13.8 |

| Pooled, minus Apple | The shipped recipe's runs (R) | The shared design's runs (E) | Mean of E minus mean of R |
|---|---:|---:|---:|
| all clips shown | -3.0 to -1.1 | -5.4 to -1.9 | -1.2 |
| major-labelled | +8.0 to +10.3 | +7.5 to +12.0 | +1.4 |
| minor-labelled | -8.3 to -6.5 | -13.8 to -8.0 | -2.5 |

### MTG, 1,270 clips (386 major-labelled, 884 minor-labelled)

| Measure | S | R0 | R1 | R2 | E0 | E1 | E2 | R spread | E spread | Mean of E minus mean of R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| a key shown, percent of clips | 73.1 | 69.6 | 72.4 | 72.6 | 73.9 | 73.2 | 74.6 | 3.0 | 1.3 | +2.4 |
| shown keys right | 69.9 | 71.5 | 68.4 | 69.0 | 68.7 | 67.2 | 64.1 | 3.0 | 4.6 | -3.0 |
| every clip given a key: exact | 60.9 | 60.1 | 58.8 | 59.5 | 60.6 | 60.2 | 55.7 | 1.3 | 5.0 | -0.6 |
| the same, major-labelled | 59.8 | 60.1 | 61.1 | 60.1 | 64.0 | 61.4 | 66.3 | 1.0 | 4.9 | +3.5 |
| the same, minor-labelled | 61.4 | 60.1 | 57.8 | 59.3 | 59.2 | 59.7 | 51.0 | 2.3 | 8.7 | -2.4 |
| every clip given a key: home note right | 75.0 | 74.6 | 74.9 | 75.4 | 75.0 | 74.4 | 73.8 | 0.7 | 1.2 | -0.6 |
| mode right when the home note is right, major-labelled | 76.2 | 77.1 | 78.1 | 77.9 | 81.5 | 81.4 | 82.1 | 1.1 | 0.6 | +4.0 |
| the same, minor-labelled | 83.7 | 82.1 | 78.7 | 79.5 | 80.6 | 80.7 | 72.2 | 3.3 | 8.6 | -2.3 |
| the mean of those two | 80.0 | 79.6 | 78.4 | 78.7 | 81.1 | 81.1 | 77.1 | 1.1 | 4.0 | +0.8 |

Apple on the 1,270 clips it gave a key (every clip given a key): exact 65.2, major-labelled 41.5, minor-labelled 75.6; mode right when the home note is right: major-labelled 58.6, minor-labelled 95.8, mean 77.2.

### GiantSteps Key, 604 clips (93 major-labelled, 511 minor-labelled)

| Measure | S | R0 | R1 | R2 | E0 | E1 | E2 | R spread | E spread | Mean of E minus mean of R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| a key shown, percent of clips | 80.0 | 79.1 | 79.0 | 78.5 | 77.8 | 79.1 | 79.1 | 0.7 | 1.3 | -0.2 |
| shown keys right | 73.1 | 71.8 | 70.2 | 73.2 | 71.3 | 73.2 | 67.2 | 3.0 | 6.1 | -1.2 |
| every clip given a key: exact | 63.6 | 62.7 | 62.3 | 63.9 | 64.1 | 65.2 | 59.9 | 1.7 | 5.3 | +0.1 |
| the same, major-labelled | 41.9 | 44.1 | 41.9 | 45.2 | 43.0 | 43.0 | 48.4 | 3.2 | 5.4 | +1.1 |
| the same, minor-labelled | 67.5 | 66.1 | 65.9 | 67.3 | 67.9 | 69.3 | 62.0 | 1.4 | 7.2 | -0.1 |
| every clip given a key: home note right | 69.5 | 70.2 | 69.2 | 70.7 | 70.5 | 70.5 | 68.4 | 1.5 | 2.2 | -0.2 |
| mode right when the home note is right, major-labelled | 68.4 | 69.5 | 68.4 | 71.2 | 70.2 | 70.2 | 75.0 | 2.8 | 4.8 | +2.1 |
| the same, minor-labelled | 95.0 | 92.6 | 93.4 | 93.5 | 94.0 | 95.9 | 89.8 | 0.9 | 6.1 | +0.1 |
| the mean of those two | 81.7 | 81.0 | 80.9 | 82.3 | 82.1 | 83.1 | 82.4 | 1.4 | 0.9 | +1.1 |

Apple on the 603 clips it gave a key (every clip given a key): exact 71.5, major-labelled 37.6, minor-labelled 77.6; mode right when the home note is right: major-labelled 60.3, minor-labelled 99.0, mean 79.7.

### GTZAN, 837 clips (361 major-labelled, 476 minor-labelled)

| Measure | S | R0 | R1 | R2 | E0 | E1 | E2 | R spread | E spread | Mean of E minus mean of R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| a key shown, percent of clips | 72.3 | 71.2 | 75.5 | 73.1 | 75.9 | 74.7 | 76.3 | 4.3 | 1.7 | +2.3 |
| shown keys right | 76.9 | 77.9 | 76.3 | 75.7 | 75.4 | 74.1 | 74.6 | 2.2 | 1.4 | -1.9 |
| every clip given a key: exact | 66.4 | 67.0 | 66.5 | 65.8 | 66.4 | 65.0 | 64.5 | 1.2 | 1.9 | -1.2 |
| the same, major-labelled | 72.6 | 71.7 | 72.6 | 71.5 | 73.1 | 71.2 | 75.1 | 1.1 | 3.9 | +1.2 |
| the same, minor-labelled | 61.8 | 63.4 | 62.0 | 61.6 | 61.3 | 60.3 | 56.5 | 1.9 | 4.8 | -2.9 |
| every clip given a key: home note right | 75.5 | 75.9 | 76.1 | 74.8 | 74.9 | 74.4 | 73.4 | 1.3 | 1.6 | -1.4 |
| mode right when the home note is right, major-labelled | 91.3 | 92.2 | 92.3 | 93.1 | 94.0 | 93.5 | 95.8 | 1.0 | 2.3 | +1.9 |
| the same, minor-labelled | 85.2 | 85.3 | 83.6 | 84.0 | 84.4 | 82.5 | 81.3 | 1.7 | 3.1 | -1.6 |
| the mean of those two | 88.3 | 88.7 | 87.9 | 88.5 | 89.2 | 88.0 | 88.5 | 0.8 | 1.2 | +0.1 |

Apple on the 836 clips it gave a key (every clip given a key): exact 69.1, major-labelled 80.9, minor-labelled 60.2; mode right when the home note is right: major-labelled 97.0, minor-labelled 77.9, mean 87.5.

### The twelve home notes: the exact key right, percent (every clip of the three sets given a key, 2,711 clips)

| Label's home note | Clips | S | R0 | R1 | R2 | E0 | E1 | E2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| C | 325 | 67.7 | 68.6 | 65.5 | 68.9 | 65.2 | 64.3 | 61.2 |
| C# | 188 | 64.9 | 61.2 | 63.3 | 61.7 | 63.3 | 61.7 | 61.7 |
| D | 254 | 67.3 | 65.7 | 65.7 | 63.4 | 67.3 | 62.6 | 63.0 |
| D# | 180 | 55.0 | 53.3 | 56.7 | 58.9 | 60.0 | 60.6 | 56.1 |
| E | 254 | 61.8 | 62.6 | 57.5 | 61.4 | 62.2 | 63.4 | 54.7 |
| F | 305 | 65.6 | 61.6 | 60.0 | 60.3 | 63.3 | 63.3 | 56.7 |
| F# | 151 | 63.6 | 62.3 | 60.9 | 59.6 | 61.6 | 62.3 | 54.3 |
| G | 274 | 59.5 | 59.9 | 59.5 | 62.8 | 62.4 | 65.0 | 58.8 |
| G# | 157 | 63.7 | 59.9 | 61.8 | 65.6 | 63.1 | 65.6 | 61.8 |
| A | 267 | 65.2 | 66.3 | 65.9 | 64.0 | 63.7 | 62.9 | 62.9 |
| A# | 171 | 61.4 | 66.1 | 62.6 | 57.3 | 62.0 | 60.2 | 62.0 |
| B | 185 | 57.8 | 61.1 | 62.2 | 60.5 | 61.1 | 59.5 | 57.8 |
| best minus worst | | 12.7 | 15.3 | 9.3 | 11.6 | 7.3 | 6.1 | 8.7 |
| standard deviation over the twelve | | 3.7 | 3.8 | 2.9 | 3.0 | 1.8 | 1.8 | 3.1 |

### The twelve home notes: the home note right, percent (every clip of the three sets given a key, 2,711 clips)

| Label's home note | Clips | S | R0 | R1 | R2 | E0 | E1 | E2 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| C | 325 | 80.0 | 80.3 | 76.9 | 80.0 | 76.9 | 76.3 | 74.5 |
| C# | 188 | 71.8 | 68.6 | 72.3 | 71.3 | 71.3 | 68.6 | 70.2 |
| D | 254 | 78.3 | 79.1 | 78.7 | 78.0 | 77.6 | 75.2 | 76.4 |
| D# | 180 | 65.6 | 67.8 | 70.0 | 72.8 | 72.8 | 72.8 | 69.4 |
| E | 254 | 76.4 | 74.4 | 73.6 | 73.6 | 75.2 | 75.6 | 72.0 |
| F | 305 | 77.0 | 73.1 | 72.1 | 74.1 | 74.4 | 74.8 | 72.5 |
| F# | 151 | 73.5 | 72.2 | 73.5 | 71.5 | 71.5 | 73.5 | 68.2 |
| G | 274 | 71.2 | 74.1 | 72.6 | 73.0 | 74.8 | 75.2 | 75.5 |
| G# | 157 | 75.8 | 72.6 | 74.5 | 77.7 | 76.4 | 77.1 | 75.2 |
| A | 267 | 74.5 | 76.0 | 76.4 | 77.2 | 74.2 | 73.4 | 74.2 |
| A# | 171 | 71.9 | 76.0 | 74.9 | 68.4 | 70.2 | 69.6 | 71.9 |
| B | 185 | 62.7 | 66.5 | 69.2 | 65.4 | 67.0 | 65.9 | 63.8 |
| best minus worst | | 17.3 | 13.8 | 9.6 | 14.6 | 10.5 | 11.1 | 12.6 |
| standard deviation over the twelve | | 4.9 | 4.1 | 2.7 | 4.0 | 3.0 | 3.3 | 3.5 |

### Added: the home note right, every clip given a key (key trial X19's measure)

Added on Dec 5, 2026, after the plan was committed and before any trained run had read a test clip. The clips are those Apple has read. "Not sure": the published file shows neither a key nor a home note.

| Clips | Number | S | R0 | R1 | R2 | E0 | E1 | E2 | Apple |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All three sets | 2,709 | 73.9 | 74.0 | 74.0 | 74.2 | 74.0 | 73.6 | 72.5 | 77.4 |
| GiantSteps Key | 603 | 69.7 | 70.3 | 69.3 | 70.8 | 70.6 | 70.6 | 68.5 | 76.0 |
| Where the published file is not sure, all three sets | 468 | 40.6 | 39.5 | 40.2 | 40.6 | 39.5 | 39.3 | 35.9 | 53.4 |
| Where the published file is not sure, GiantSteps Key | 89 | 29.2 | 33.7 | 31.5 | 34.8 | 34.8 | 33.7 | 31.5 | 50.6 |

### The runs

Each file is the run's numbers folded and rounded to 16-bit floats, as the shipped file is made; none is in the repository.

| Run | Design | Remade by | Stopped at pass | Validation exact | The same, read as shipped | Lean | Temperature | Numbers | Bytes | A real window shift moves the key with it, percent | Training time, hours | SHA-256 of the file |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| S | shipped | the published file |  |  |  | 0.1097 | 1.3522 | 235,598 | 471,196 | 85.8 |  | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` |
| R0 | shipped | `kt_x17.py train shipped 400 --threads 1` | 100 | 68.6 | 68.1 | 0.1097 | 1.3984 | 235,598 | 471,196 | 84.4 | 4.5 | `0f10a46fdd7e8a265ec33a0f9588ec54fb0f315d762d5f386adda33b913fb74e` |
| R1 | shipped | `kt_x17.py train shipped 1 --threads 1` | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | 85.0 | 4.5 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | shipped | `kt_x17.py train shipped 2 --threads 1` | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | 82.4 | 4.5 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| E0 | shared | `kt_x17.py train shared 400 --threads 1` | 100 | 71.8 | 71.8 | 0.1097 | 1.5463 | 220,696 | 441,392 | 90.6 | 5.7 | `8b6df35e5dc6f52f6f36d5338d14f1bf13f6b2dc8080cd7474188e012cdf2d24` |
| E1 | shared | `kt_x17.py train shared 1 --threads 1` | 72 | 70.2 | 69.7 | 0.1097 | 1.3522 | 220,696 | 441,392 | 89.5 | 5.7 | `0edddd0c443a5efa8db2a37ebd74680aa5d808196546b59180880b0c0bccdb18` |
| E2 | shared | `kt_x17.py train shared 2 --threads 1` | 44 | 70.7 | 70.2 | 0.1097 | 1.2228 | 220,696 | 441,392 | 89.2 | 5.6 | `32799108b068871fb848b85b2119db15ca03bda5a12e16a0be2781b4287361ce` |

The exact test on the trained shared runs (ten validation recordings laid on the ring and turned 1 to 11 semitones, the 16-bit numbers in 32-bit arithmetic): largest miss in any score E0 9.5e-07 where the twelve places differ by at least 6.87; E1 1.9e-06 where the twelve places differ by at least 5.14; E2 7.2e-07 where the twelve places differ by at least 4.34.

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Ahead of Apple: E0's pooled difference above zero and its interval excluding zero | -1.9 points, interval -3.9 to +0.1 | no |
| Beyond one training's luck: each of E0 to E2 above each of R0 to R2 on the pooled difference | E -1.9, -3.1, -5.4; R -1.1, -3.0, -2.7 | no |

**Ahead of Apple: no. Beyond one training's luck: no.**

<!-- tables: end -->

## What can be said

- **The candidate is not ahead of Apple.** On the 2,043 clips where it shows a key it is right on 71.4 percent
  against Apple's 73.2 on the same clips: 1.9 points behind, interval -3.9 to +0.1. The published file is 1.5
  points behind on its 2,016 clips.
- **The shared design is not better than the shipped recipe, and may be a little worse.** Pooled against Apple the
  three shared trainings are -1.9, -3.1 and -5.4; the three shipped-recipe trainings are -1.1, -3.0 and -2.7. The
  ranges overlap. The difference of the means, 1.2 points against the shared design, rests on one poor training
  (E2) and is inside what three trainings a side can show by luck.
- **The home note is no better.** Over every clip given a key, the home note is right on 74.0, 73.6 and 72.5
  percent (shared) against 74.0, 74.0 and 74.2 (shipped recipe) and Apple's 77.4. On GiantSteps Key: 70.6, 70.6,
  68.5 against 70.3, 69.3, 70.8 and Apple's 76.0. Apple's lead in the home note is untouched by this change.
- **It leans further to major.** In all three shared trainings, on MTG and GTZAN, mode is right more often on
  major-labelled clips (by 2 to 4 points). On minor-labelled clips it is right less often on average (by about 2
  points, most of it from E2). Against Apple the
  major-labelled lead is about the same or larger and the minor-labelled gap is larger (-8.0, -8.0, -13.8 against
  -6.5, -8.3, -7.7). The mean of the two modes moves by a point or less.
- **It reads the twelve home notes a little more evenly for the exact key, not for the home note.** Exact key:
  best minus worst 7.3, 6.1 and 8.7 points (shared) against 15.3, 9.3 and 11.6 (shipped recipe). Home note right:
  10.5, 11.1, 12.6 against 13.8, 9.6, 14.6, which is no clear difference. B and C# are the weak home notes in both
  designs, so the unevenness that remains comes from the music and the labels, not from the model's shape.
- **It looked better on validation and that did not carry over.** The shared trainings reached 70.2 to 71.8 percent
  on the 188 validation recordings against 68.6 to 69.1, and a real shift of the window moved the key with it on
  89 to 91 percent of readings against 82 to 85. One validation recording is half a point, so the first gap is
  two to six recordings. On 2,711 test clips there is no gain.
- **The shared trainings vary more.** E2 stopped early (pass 44) and reads minor-labelled clips clearly worse than
  the others. The spread of the three shared trainings is wider than that of the three shipped-recipe trainings on
  most measures.
- **It shows a key slightly more often and is right slightly less often when it does** (MTG and GTZAN: about 2
  points more shown, 2 to 3 points fewer right). A missing key is better than a wrong one, so this is the wrong
  direction.

In short: making the model exact under a semitone shift removes something the shipped model had already learnt
well enough from shifted copies. What holds the reader behind Apple is not that. The shipped model stays.

## What I could not verify

- **The plain-Swift port.** There is no Swift toolchain in this environment. The design uses only sums the Swift
  core already does (the same layers, with a wrapped edge and one averaging step), and its size and count of
  multiplications are given above, but no Swift code was written or timed. Since the design is not adopted, none
  is needed.
- **Speed on a phone.** Only the Python reference was timed, on a shared cloud machine.
- **Whether the published file is remade exactly here.** R0 is the shipped recipe at the shipped seed in this
  environment; it is not the same file as S (different SHA-256) and reads within a point or so of it. The
  comparison that matters is R against E, both made here.
- **Three trainings a side is a small sample.** It is enough to say there is no clear gain; it is not enough to
  say how much worse, if at all, the shared design is.
- **Apple's keys** were not read again here; they are the ones already recorded on `main`. The check at the top of
  the tables shows the published file read here matches `main` exactly on the pooled measure.
- **Remaking the files bit for bit.** The SHA-256 of each trained file and its command are in the runs table. The
  same command on another machine or another version of the training library may give slightly different numbers.

## Remaking this

```
python kt_x17.py selftest
python kt_x17.py feats
python kt_x17.py train shipped 400 --threads 1     (and seeds 1, 2; and `shared` for the three seeds)
python kt_x17.py read --jobs 4
python kt_x17.py tables
```

Per-clip sheets: `x17_clips_mtg.tsv`, `x17_clips_gs.tsv`, `x17_clips_gtzan.tsv` (id, label, Apple's key, the
candidate's 24 probabilities, every other run's key and probability) and `x17_runs.tsv`. The tables are made from
the sheets alone. No audio, data set or trained numbers are in the repository.
