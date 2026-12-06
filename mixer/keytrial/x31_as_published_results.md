# Key trial X31: learning the key without labels, as published

Evaluation only. No audio, data set or trained number is in the repository, and no model file is published. The
plan, the one candidate (UL0) and the measures were fixed at the top of `kt_x31.py` and committed (0434dbf) before
any training ran and before any test score was looked at.

**In short.** The no-label stage, rebuilt from the papers and taught on 508 hours of open audio, did not learn the
key: none of the three runs passed the check fixed before any label was used. On its own (U) it is far below
everything else. Trained afterwards by the shipped recipe (UL), it matches the shipped recipe on the home note
(flat by the rule fixed in advance) and does slightly better against Apple on the clips where it shows a key, but it
is not ahead of Apple. Because the no-label stage learned little, that small gain cannot be credited to it.

## What was built, and why

The question: does the published way of learning a key from music nobody has labelled (STONE, Kong et al., ISMIR
2024; S-KEY, Kong et al., ICASSP 2025) give Deckie a better key reader than the shipped recipe, when built from the
papers and taught only on open audio Deckie may use?

- **The model** (`ChromaNet` in `kt_x31.py`, about 61,000 numbers). Seven convolution layers that wrap around along
  the pitch axis over a five-octave window, one pitch pooling from quarter tones to semitones, a sum over octaves into
  12 places, and two maps (major, minor): 24 outputs. Because every step wraps along pitch, moving the input by one
  semitone moves the 12 scales by exactly one place. `python kt_x31.py selftest` checks it (largest difference under
  1e-4). STONE's ConvNeXt layer sizes are not given in the papers; this model is sized for a phone.
- **The no-label teaching**, both parts of the method. The scale part: two places of one song are in the same key,
  and the same place read k semitones lower is in the key k semitones away (compared on the circle of fifths). The
  home part: of the two keys sharing the likeliest scale, the pseudo-label is the one whose home note has more energy
  in the music. A balance term keeps the batch's major share near one half. Weights 1, 1.5 and 15 (S-KEY), AdamW at
  1e-3 with a warm-up and a cosine fall. Details the papers leave open were read from S-KEY's code (MIT). Its weights
  are non-commercial, so they were deleted unread. STONE's repository has no licence, so it was not read.
- **Three readers:** U, the no-label model alone, its outputs put in order by two made recordings (C major, A minor);
  UL, the same model then trained by the shipped recipe (the candidate is UL0); R, the shipped recipe trained here.
  Three seeds each.

## How much audio the no-label stage had

| | Recordings | Hours |
|---|---:|---:|
| Whole songs (Free Music Archive 1,709; Internet Archive netlabels 4,452) | 6,161 | 464.0 |
| Free Music Archive 30-second clips | 5,246 | 44.4 |
| **Training, all** | **11,407** | **508.4** |
| Held out for the check (songs 305, clips 274) | 579 | 26.1 |

Licences: CC BY, CC0 or public domain only; each recording's source page and licence are recorded outside the
repository (`$CACHE/x31_pool.json`). Of key trial X20's 10,952 pool entries, 4,363 were not fetched: 3,330 releases
had no MP3 of 1.5 to 12 minutes, 999 had fewer songs than the entry asks for, and 34 failed to fetch or decode. These
are kt_x20's own rules. Also left out: 93 recordings by an artist of a validation recording, 572 shorter than two
15-second places, 1,898 clips whose whole song is in the pool, and 372 clips with a human key.

The papers used about 60,000 songs (STONE; S-KEY's smaller run) and about 1 million (S-KEY). This pool is about a
tenth of the smaller one by songs. Each no-label run saw 256,000 draws (8,000 steps of 32), set by this machine's
four processors.

## The check that the no-label stage learned anything (training side, before any label)

On the 579 held-out recordings, four fixed draws each: do the likeliest scales at two places of one song agree,
once each is turned back by its crop? Counted as learned if at least 50 % and at least 30 points above the same
network with its starting numbers.

| Run | Two places agree | Starting numbers | Above them | Learned | Same place, two crops agree | Mode same at two places | Major share |
|---|---:|---:|---:|---|---:|---:|---:|
| U0 | 54.9 % | 32.6 % | 22.3 | **no** | 85.4 % | 83.3 % | 64.5 % |
| U1 | 45.3 % | 27.6 % | 17.7 | **no** | 75.2 % | 82.2 % | 44.4 % |
| U2 | 46.0 % | 25.6 % | 20.4 | **no** | 74.1 % | 82.9 % | 45.7 % |

None of the three runs passes. As the plan says, the full cycle is run and reported all the same.

On the 188 labelled validation recordings (training side), after the calibration:

| Run | Scale right | Home note right | Key right |
|---|---:|---:|---:|
| U0 | 19.7 % | 60.1 % | 19.1 % |
| U1 | 19.1 % | 19.7 % | 17.6 % |
| U2 | 17.6 % | 18.1 % | 15.4 % |
| Untrained reader that labels the open clips | 68.6 % | 76.6 % | 67.0 % |

Chance for the scale is 8.3 %. The calibration is not what failed. If the model tracked the scale and only the made
recordings turned it wrongly, most validation recordings would point to one other turn. Instead the turn each
recording would need is spread out: the most common one covers 34, 20 and 24 of the 188 recordings. The model's
scale answer is steady within a song (the scale part's loss fell from 1.5 to about 0.7), but on these recordings it
follows the key only weakly.

The home part's pseudo-labels said major for about 90 % of draws in U0 and about 40 % in U1 and U2 by the end. The
balance term held the model's own major share near 63 % and 46 %. Those labels compare the energy at two places of
the model's own scale axis, so they depend on where each run happens to place its scales.

<!-- tables: written by kt_x31.py tables; begin -->

### 1. First: the home note, every clip given a key

Over the clips with an Apple key; every reader's likeliest key. S not sure: the published file shows neither a key nor a home note at 0.5. Wrong answers by kind (kt_x19.kind), per 100 clips.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | UL0 | UL1 | UL2 | R spread | U spread | UL spread | UL mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Home note right, pooled (2,709 clips) | 77.4 | 73.9 | 74.2 | 74.0 | 74.2 | 56.7 | 18.4 | 17.3 | 74.2 | 74.3 | 74.0 | 0.1 | 39.4 | 0.3 | +0.1 |
| Home note right, MTG (1,270 clips) | 76.4 | 75.0 | 75.3 | 74.9 | 75.4 | 61.7 | 15.5 | 15.6 | 75.0 | 74.2 | 74.1 | 0.5 | 46.2 | 0.9 | -0.7 |
| Home note right, GiantSteps Key (603 clips) | 76.0 | 69.7 | 69.8 | 69.3 | 70.8 | 65.2 | 25.9 | 22.2 | 69.5 | 71.0 | 69.7 | 1.5 | 43.0 | 1.5 | +0.1 |
| Home note right, GTZAN (836 clips) | 79.9 | 75.5 | 75.6 | 76.1 | 74.8 | 42.9 | 17.3 | 16.5 | 76.4 | 77.0 | 77.0 | 1.3 | 26.4 | 0.6 | +1.4 |
| Home note right, pooled, S not sure (468 clips) | 53.4 | 40.6 | 40.8 | 40.2 | 40.6 | 35.3 | 15.6 | 14.1 | 43.2 | 41.5 | 40.4 | 0.6 | 21.2 | 2.8 | +1.1 |
| Scale right, pooled (2,709 clips) | 72.3 | 68.8 | 68.6 | 67.6 | 67.7 | 9.3 | 17.6 | 16.1 | 69.5 | 70.4 | 70.1 | 1.0 | 8.3 | 0.9 | +2.0 |
| Scale right, pooled, S not sure (468 clips) | 54.3 | 43.6 | 42.1 | 41.7 | 41.0 | 9.8 | 18.4 | 16.0 | 45.7 | 44.0 | 43.6 | 1.1 | 8.5 | 2.1 | +2.8 |
| Wrong: parallel, per 100, pooled (2,709 clips) | 9.6 | 10.7 | 10.6 | 12.0 | 11.7 | 48.4 | 3.5 | 3.9 | 9.9 | 9.1 | 9.2 | 1.4 | 44.8 | 0.7 | -2.1 |
| Wrong: relative, per 100, pooled (2,709 clips) | 4.5 | 5.5 | 5.1 | 5.6 | 5.3 | 1.0 | 2.7 | 2.7 | 5.1 | 5.2 | 5.3 | 0.5 | 1.8 | 0.1 | -0.1 |
| Wrong: a neighbouring scale, per 100, pooled (2,709 clips) | 10.0 | 11.4 | 11.8 | 11.8 | 11.6 | 7.7 | 46.5 | 45.1 | 11.8 | 12.1 | 11.7 | 0.3 | 38.8 | 0.4 | +0.1 |
| Wrong: further away, per 100, pooled (2,709 clips) | 8.2 | 9.1 | 8.9 | 8.6 | 9.0 | 34.6 | 32.3 | 34.9 | 8.9 | 8.3 | 9.0 | 0.4 | 2.6 | 0.7 | -0.1 |

### 2. Main measure: against Apple, on the clips where the reader shows a key at 0.5

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate (UL0), MTG | 848 | 73.0 | 73.2 | -0.2 | -3.3 to +2.8 | 85 | 87 | 0.939 |
| Candidate (UL0), GiantSteps Key | 461 | 72.2 | 76.6 | -4.3 | -7.6 to -1.3 | 18 | 38 | 0.010 |
| Candidate (UL0), GTZAN | 595 | 76.5 | 76.0 | +0.5 | -2.7 to +3.7 | 50 | 47 | 0.839 |
| **Candidate (UL0), pooled** | 1,904 | 73.9 | 74.9 | -1.0 | -2.8 to +0.9 | 153 | 172 | 0.318 |
| Candidate (UL0), pooled, major-labelled | 590 | 73.1 | 65.9 | +7.1 | +3.6 to +10.7 | 82 | 40 | 0.0002 |
| Candidate (UL0), pooled, minor-labelled | 1,314 | 74.3 | 78.9 | -4.6 | -6.8 to -2.6 | 71 | 132 | under 0.0001 |
| No labels (U0), MTG | 546 | 10.3 | 74.4 | -64.1 | -69.4 to -58.6 | 47 | 397 | under 0.0001 |
| No labels (U0), GiantSteps Key | 323 | 3.4 | 80.2 | -76.8 | -81.7 to -71.5 | 8 | 256 | under 0.0001 |
| No labels (U0), GTZAN | 338 | 4.1 | 75.4 | -71.3 | -76.3 to -66.0 | 7 | 248 | under 0.0001 |
| **No labels (U0), pooled** | 1,207 | 6.7 | 76.2 | -69.5 | -72.5 to -66.3 | 62 | 901 | under 0.0001 |
| No labels (U0), pooled, major-labelled | 251 | 32.3 | 47.0 | -14.7 | -24.3 to -4.8 | 62 | 99 | 0.0044 |
| No labels (U0), pooled, minor-labelled | 956 | 0.0 | 83.9 | -83.9 | -86.2 to -81.6 | 0 | 802 | under 0.0001 |
| Published file (S), MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S), GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S), GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |

Every run, pooled (R: the shipped recipe trained here; U: the no-label model alone; UL: the no-label model, then the shipped recipe; 0, 1, 2 the runs):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0 | 1,981 | 72.2 | 74.1 | -1.8 | -3.7 to +0.1 | 161 | 197 | 0.064 |
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| U0 | 1,207 | 6.7 | 76.2 | -69.5 | -72.5 to -66.3 | 62 | 901 | under 0.0001 |
| U1 | 1,491 | 14.2 | 70.2 | -56.0 | -58.8 to -53.2 | 45 | 880 | under 0.0001 |
| U2 | 1,422 | 12.7 | 70.2 | -57.5 | -60.4 to -54.6 | 47 | 865 | under 0.0001 |
| UL0 | 1,904 | 73.9 | 74.9 | -1.0 | -2.8 to +0.9 | 153 | 172 | 0.318 |
| UL1 | 1,980 | 74.7 | 74.9 | -0.2 | -1.9 to +1.6 | 161 | 164 | 0.912 |
| UL2 | 1,967 | 75.1 | 75.0 | +0.2 | -1.6 to +1.9 | 161 | 158 | 0.911 |

### 3. MTG, 1,270

Apple gives every clip a key; its column is over the 1,270 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | UL0 | UL1 | UL2 | R spread | U spread | UL spread | UL mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown at 0.5, percent of clips | 100.0 | 73.1 | 70.8 | 72.4 | 72.6 | 43.0 | 51.5 | 48.3 | 66.8 | 69.8 | 69.8 | 1.8 | 8.5 | 3.1 | -3.1 |
| Shown keys right | 65.2 | 69.9 | 68.9 | 68.4 | 69.0 | 10.3 | 12.5 | 12.2 | 73.0 | 72.7 | 73.9 | 0.5 | 2.3 | 1.2 | +4.5 |
| Every clip given a key: key right | 65.2 | 60.9 | 60.7 | 58.8 | 59.5 | 11.7 | 12.3 | 11.8 | 62.5 | 62.5 | 62.4 | 1.9 | 0.6 | 0.2 | +2.8 |
| Every clip: home note right | 76.4 | 75.0 | 75.3 | 74.9 | 75.4 | 61.7 | 15.5 | 15.6 | 75.0 | 74.2 | 74.1 | 0.5 | 46.2 | 0.9 | -0.7 |
| Mode right when the home note is right: major-labelled | 58.6 | 76.2 | 75.2 | 78.1 | 77.9 | 94.2 | 61.1 | 60.0 | 77.9 | 73.0 | 72.0 | 2.9 | 34.2 | 5.9 | -2.8 |
| The same, minor-labelled | 95.8 | 83.7 | 83.2 | 78.7 | 79.5 | 2.8 | 81.0 | 78.0 | 85.8 | 89.5 | 89.9 | 4.4 | 78.2 | 4.1 | +7.9 |
| The same, mean of the two | 77.2 | 80.0 | 79.2 | 78.4 | 78.7 | 48.5 | 71.1 | 69.0 | 81.8 | 81.2 | 80.9 | 0.8 | 22.5 | 0.9 | +2.6 |

### 3. GiantSteps Key, 604

Apple gives every clip a key; its column is over the 603 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | UL0 | UL1 | UL2 | R spread | U spread | UL spread | UL mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown at 0.5, percent of clips | 100.0 | 80.0 | 79.5 | 79.0 | 78.5 | 53.5 | 55.0 | 51.7 | 76.3 | 78.0 | 77.2 | 1.0 | 3.3 | 1.7 | -1.8 |
| Shown keys right | 71.5 | 73.1 | 73.8 | 70.2 | 73.2 | 3.4 | 19.0 | 12.8 | 72.2 | 73.7 | 73.0 | 3.5 | 15.6 | 1.4 | +0.6 |
| Every clip given a key: key right | 71.5 | 63.6 | 64.9 | 62.3 | 63.9 | 5.3 | 19.5 | 16.6 | 63.2 | 65.9 | 63.7 | 2.6 | 14.2 | 2.6 | +0.6 |
| Every clip: home note right | 76.0 | 69.5 | 69.7 | 69.2 | 70.7 | 65.1 | 25.8 | 22.2 | 69.4 | 70.9 | 69.5 | 1.5 | 42.9 | 1.5 | +0.1 |
| Mode right when the home note is right: major-labelled | 60.3 | 68.4 | 72.4 | 68.4 | 71.2 | 100.0 | 0.0 | 12.5 | 64.3 | 67.2 | 65.6 | 4.0 | 100.0 | 2.9 | -5.0 |
| The same, minor-labelled | 99.0 | 95.0 | 96.4 | 93.4 | 93.5 | 1.6 | 79.7 | 78.6 | 95.3 | 97.3 | 96.1 | 3.1 | 78.1 | 2.0 | +1.8 |
| The same, mean of the two | 79.7 | 81.7 | 84.4 | 80.9 | 82.3 | 50.8 | 39.9 | 45.5 | 79.8 | 82.2 | 80.8 | 3.5 | 11.0 | 2.4 | -1.6 |

### 3. GTZAN, 837

Apple gives every clip a key; its column is over the 836 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | UL0 | UL1 | UL2 | R spread | U spread | UL spread | UL mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown at 0.5, percent of clips | 100.0 | 72.3 | 71.9 | 75.5 | 73.1 | 40.4 | 60.5 | 59.5 | 71.1 | 74.4 | 73.6 | 3.6 | 20.1 | 3.3 | -0.5 |
| Shown keys right | 69.1 | 76.9 | 76.1 | 76.3 | 75.7 | 4.1 | 13.2 | 13.1 | 76.5 | 78.5 | 78.6 | 0.6 | 9.1 | 2.1 | +1.8 |
| Every clip given a key: key right | 69.1 | 66.4 | 66.8 | 66.5 | 65.8 | 5.4 | 15.3 | 13.5 | 68.0 | 68.8 | 69.3 | 1.0 | 9.9 | 1.3 | +2.3 |
| Every clip: home note right | 79.9 | 75.5 | 75.6 | 76.1 | 74.8 | 43.0 | 17.3 | 16.5 | 76.5 | 77.1 | 77.1 | 1.3 | 26.5 | 0.6 | +1.4 |
| Mode right when the home note is right: major-labelled | 97.0 | 91.3 | 92.9 | 92.3 | 93.1 | 93.2 | 72.7 | 37.5 | 92.2 | 91.8 | 90.9 | 0.9 | 55.7 | 1.3 | -1.1 |
| The same, minor-labelled | 77.9 | 85.2 | 84.6 | 83.6 | 84.0 | 1.3 | 89.6 | 87.7 | 86.3 | 87.3 | 89.2 | 1.0 | 88.3 | 2.9 | +3.5 |
| The same, mean of the two | 87.5 | 88.3 | 88.8 | 87.9 | 88.5 | 47.2 | 81.1 | 62.6 | 89.3 | 89.5 | 90.0 | 0.9 | 33.9 | 0.8 | +1.2 |

### 4. Beside the published figures: the weighted score on GiantSteps Key

mir_eval.key.weighted_score over the set's 604 clips, every clip given a key (Apple: its 603 clips). It gives part credit for near misses (0.5 a fifth above, 0.3 the relative, 0.2 the parallel); it is not the measure used elsewhere on this page. S-KEY reports 71.7 (60,000 songs, no labels) and 72.1 (1 million songs); the supervised reader it compares with, 71.0.

| Reader | Weighted score |
|---|---:|
| Apple | 76.1 |
| S | 69.7 |
| R0 | 71.0 |
| R1 | 68.5 |
| R2 | 69.7 |
| U0 | 19.1 |
| U1 | 27.1 |
| U2 | 21.9 |
| UL0 | 69.8 |
| UL1 | 72.2 |
| UL2 | 70.4 |

### 5. The no-label stage and the check fixed before any label was used

| Run | Recordings | Hours | Steps | Hours of computing | (a) two places agree: trained | starting numbers | the same place at two crops | mode the same at two places | major share | Learned, by the rule | Calibration turns (major, minor) | Validation, read only: scale right | home note right | key right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---:|---:|---:|
| U0 | 11,407 | 508 | 8,000 | 4.1 | 54.9 | 32.6 | 85.4 | 83.3 | 64.5 | no | 3, 7 | 19.7 | 60.1 | 19.1 |
| U1 | 11,407 | 508 | 8,000 | 4.0 | 45.3 | 27.6 | 75.2 | 82.2 | 44.4 | no | 6, 8 | 19.1 | 19.7 | 17.6 |
| U2 | 11,407 | 508 | 8,000 | 4.0 | 46.0 | 25.6 | 74.1 | 82.9 | 45.7 | no | 6, 8 | 17.6 | 18.1 | 15.4 |

The untrained three-answer reader on the same validation recordings: scale right 68.6, home note 76.6, key 67.0.

### 6. The trained files (none committed)

SHA-256 of each model's numbers as 16-bit floats (R: kt_x4.folded's order, the shipped file's; U, UL: the state dict's order).

| Run | Command that remakes it | Stopped at pass | Validation exact (training) | Validation exact as read | Lean | Temperature | Numbers | SHA-256 |
|---|---|---:|---:|---:|---:|---:|---:|---|
| S | the published file | | | | 0.1097 | 1.3522 | 235,598 | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` (the file) |
| R0 | `train R 0` (seed 400) | 44 | 70.7 | 70.2 | 0.1097 | 1.2228 | 235,598 | `675bcb3578d1c0d845bd5b3afbc93bcd64c66f8aa5f0251d309a60546fab28b0` |
| R1 | `train R 1` (seed 1) | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `train R 2` (seed 2) | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| U0 | `pretrain 0`, `check 0` (seed 3100) |  |  | 19.1 | 0.0000 | 1.0000 | 61,550 | `14a1f2d7c84914d685f58560731a448c083f704e11474e373c10ec2bffc2f014` |
| U1 | `pretrain 1`, `check 1` (seed 3101) |  |  | 17.6 | 0.0000 | 1.0000 | 61,550 | `6f4563e6fa3eb9580cb8086392039704a9f7a7704bb8a6f4065af099659686e9` |
| U2 | `pretrain 2`, `check 2` (seed 3102) |  |  | 15.4 | 0.0000 | 1.0000 | 61,550 | `8e8431a4fb3bb019f6da9522ca4f0f40ea152c70615455643272ff123033fe05` |
| UL0 | `pretrain 0`, `check 0`, `train UL 0` (seed 400; then 400) | 76 | 69.7 | 69.7 | 0.1097 | 0.7908 | 61,550 | `5c70111ca3bce634457bbad81f770ba28c44c1e26479615d85e4b37afcd5cc00` |
| UL1 | `pretrain 1`, `check 1`, `train UL 1` (seed 1; then 1) | 48 | 69.7 | 69.7 | 0.1097 | 0.7395 | 61,550 | `7b2aef6cbc4ab062504096f8d8f99f8365e97687acf66f3180f4e9ca107eed39` |
| UL2 | `pretrain 2`, `check 2`, `train UL 2` (seed 2; then 2) | 48 | 68.1 | 67.0 | 0.1097 | 0.7395 | 61,550 | `875837d4c934136bf9c43025528edcdf75d3b77cd4b2eb8df439835616ed5a40` |

| Model | Numbers | Bytes at 16 bits | Multiply-adds, five-minute song | Python, one thread, five-minute song (s) |
|---|---:|---:|---:|---:|
| shipped model | 236,824 | 473,648 | 1,393 million | 0.12 |
| this model | 61,550 | 123,100 | 1,411 million | 0.13 |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Result |
|---|---|---|
| Ahead of Apple: UL0's pooled difference above zero, interval excluding zero | -1.0 points, interval -2.8 to +0.9 | no |
| The same for U0 | -69.5 points, interval -72.5 to -66.3 | no |
| Home note right, pooled: UL against R | UL 74.0 to 74.3; R 74.0 to 74.2; Apple 77.4 | flat |
| The main difference with Apple: UL against R | UL -1.0 to +0.2; R -3.0 to -1.8 | gain |
| Home note right, pooled: U against R | U 17.3 to 56.7 | loss |
| The main difference with Apple: U against R | U -69.5 to -56.0 | loss |

**Ahead of Apple: no. The home note against the shipped recipe: flat.**

<!-- tables: end -->

## What can be said

- **The published no-label method, as rebuilt here, did not work on this audio.** All three runs failed the check
  fixed in advance. Read on its own (U), it gets the key right on 5 to 20 % of clips, and on the papers' own weighted
  score on GiantSteps Key it reaches 19 to 27, against the 71.7 S-KEY reports. This does not show the papers are
  wrong. It shows that this rebuild, with this model, about 11,000 open recordings and about 4 hours of training a
  run, did not reproduce them.
- **The candidate (UL0) is not ahead of Apple.** Pooled over the three sets, on the clips where it shows a key, it is
  1.0 points behind Apple (interval -2.8 to +0.9; sign test p = 0.32). It is 4.3 points behind on GiantSteps Key.
  Like the published file, it does better than Apple on major-labelled clips (+7.1) and worse on minor-labelled ones
  (-4.6).
- **Against the shipped recipe trained here, the home note is flat.** Over every clip, the three UL runs give 74.0 to
  74.3 % and the three R runs 74.0 to 74.2 %.
- **On the main measure, the rule fixed in advance counts a gain over R.** The UL runs are at -1.0 to +0.2 against
  Apple and the R runs at -3.0 to -1.8. Two cautions apply. First, UL shows a key on fewer clips (on MTG 67 to 70 %
  against 71 to 73 %), and showing fewer keys can raise this measure. Second, the published file (S) is at -1.5,
  between the two groups. On every clip given a key, UL is also a little ahead: the scale is right on 69.5 to 70.4 %
  against 67.6 to 68.6 %, and the key is right on each set by 0.6 to 2.8 points more on average.
- **Where that small gain comes from is not known.** The no-label stage learned little, so the likeliest sources
  are the different model (61,550 numbers, built to move exactly with the pitch) or its starting numbers. The plan
  had no run of this model trained by the shipped recipe from random numbers, so the two cannot be told apart.
- **Cost in the plain-Swift core.** The model holds 61,550 numbers (123 KB at 16 bits) against the shipped model's
  236,824 (474 KB). It does the same arithmetic: 1.41 against 1.39 billion multiply-adds for a five-minute song.
  Python reads both in about 0.12 to 0.13 s on one thread. The Swift reading time should therefore be about the
  shipped model's: letter X4 measured about half a second for a two-minute song. A phone can carry it. But it cannot
  run in `LearnedKey.swift` unchanged. It needs convolutions that wrap along pitch, a dilated layer, an octave sum
  and a 120-band window, all new code, with a parity check against the Python reference.
- **Should it replace the present model?** Not on this evidence. It is not ahead of Apple, it is flat on the home
  note, and its gain on the main measure is small, partly bought by showing fewer keys, and of unknown cause. The
  smaller file is the one clear advantage.

## What I could not verify

- STONE's own code (no licence) and both papers' trained models (non-commercial) were not used, so this is a
  rebuild from the text. Where S-KEY's code and paper differ (the home note compared three semitones up or down; the
  balance weight 20 or 15), the paper was followed. The two choices are written at the top of `kt_x31.py`.
- Why the no-label stage failed. Likely causes, none tested: a model much smaller than STONE's; about 11,000
  recordings and 256,000 draws, against 60,000 songs and longer training; and the home part's pseudo-labels, which
  in this rebuild swung between runs (about 90 % major in U0, about 40 % in U1 and U2). Nothing was changed after
  the check, as the plan required.
- Whether UL's small gain over R comes from the model or from its no-label start (no control run; see above).
- The Swift reading time. It is estimated from the arithmetic, not measured: the model was not ported to the core.
- The licences of the open recordings were taken from the Free Music Archive's and the Internet Archive's metadata
  at fetch time, as key trial X20 takes them. They were not checked by hand.
