# Key trial X16: the Camelot number first, then A or B

Dated Dec 5, 2026. One change of design for Deckie's learned key model, tested once and reported in full. Script:
`kt_x16.py`. The design, the one candidate and the measures were written at its top and committed (4cdc4ff) before
any model was trained; one measure was added later (d7cceb8), after the trainings and before any trained model was
read on a test clip, and is marked as added. **Evaluation only: no audio, data set or trained number is committed,
and no model file is published.**

Words used: a key is a *home note* and a *mode* (major or minor). The *number* is the Camelot number, the seven
notes a major key and its relative minor share (8B is C major, 8A is A minor); the *letter* is A (minor) or B
(major). A *shown key* is one the reader is at least half sure of (the shipped threshold, 0.5). The *harmful
error* is the right home note with the wrong mode: three steps round the wheel, a clash in a mix.

## In plain words

**The result is flat. Asking the model for the number first and then the letter does not make it a better or a
worse reader, and it is not ahead of Apple.**

- **Against Apple (the main measure).** Over MTG, GiantSteps Key and GTZAN together, on the 2,030 clips where the
  candidate shows a key, it is right on 72.9 percent and Apple on 74.5: 1.7 points behind (interval 3.6 behind to
  0.2 ahead; 170 clips only the candidate has right, 204 only Apple). The published model is 1.5 behind on its
  2,016 clips. By the mode of the label nothing moved: 7.9 ahead on major-labelled clips, 6.1 behind on
  minor-labelled ones (published model: 8.2 ahead, 6.1 behind).
- **Against the shipped design, with luck measured.** Three trainings of the new design land 1.7, 1.6 and 1.3
  behind Apple; three trainings of the unchanged shipped recipe, made here the same way, land 0.8, 3.0 and 2.7
  behind. The new design's three sit inside the shipped recipe's range, so by the rule fixed beforehand this is
  neither a gain nor a loss.
- **The number, which this design is about.** On shown keys the number is right on 78.4, 77.7 and 79.5 percent
  for the three new trainings against 78.0, 76.1 and 77.0 for the shipped recipe's (Apple, on the same clips,
  about 79). The ranges overlap. The harmful error is made on 10.2, 10.3 and 9.0 of every 100 shown clips against
  9.2, 11.4 and 10.5 (Apple about 9.4). Not reduced.
- **The home note did not move** (74.4, 74.0, 73.9 percent of every clip against 74.0, 74.0, 74.2; Apple 77.4).
- **"Sure of the number, not of the letter" is not worth a fourth answer on this evidence.** The candidate is in
  that state on 170 of 2,711 clips, and the number it would show there is right on 56.5 percent of them, well
  below the 78.4 percent of its shown keys' numbers.

So the structure of the answer is not what holds the reader back. I would not refine this design further.

## What I built, and why

**The change.** The shipped model gives one score to each of the 24 keys. Here the same model gives twelve
*number* scores and twelve *letter* scores. The number scores become twelve probabilities that sum to one. Under
each number, one letter score says how likely B is against A if that number is the right one. A key's
probability is its number's probability times its letter's probability. That is again 24 probabilities that sum
to one, and from there the reader is the shipped one: the lean toward minor, one temperature, a key shown at
0.5, otherwise the home note at 0.5, otherwise not sure.

**How the two decisions share the model: two outputs of one model.** The principle, fixed first: both decisions
are read from the same notes, and the human-labelled set is small (941 training recordings). So every layer that
finds notes and weighs them is shared, and each decision's labels train those same layers; the two part only at
the last layer. Two separate models would double the work on a phone and split a small set's teaching in two, and
a separate judge is what key trial X13 tests. A wanted consequence: the model is the shipped model's layers with
nothing added or removed (235,598 numbers, 471,196 bytes as 16-bit numbers, the same arithmetic up to its 24
outputs), so size and speed are the shipped model's and the trial changes one thing only.

**What differs in the teaching, and what does not.** The loss is the shipped one (cross-entropy against the
label) on the 24 built probabilities. Written out, it is the number's loss plus the letter's, the letter's
counted only under the true number, with equal weight; no weight was chosen. The data, snippets, pitch shifts,
batches, steps, stopping rule, lean and temperature are the shipped recipe's (`kt_x4.py cnn mix`). What differs is
the form of the answer: a number's probability does not depend on how sure its letter is, and a letter score is
taught only by songs of its own number.

**What the reader should show when it is sure of the number and not of the letter.** The plan's answer was: the
number alone ("8": the song is 8A or 8B), since both keys of a number have the same seven notes. It was counted
and never used in a score. The count says not to add it (see "What can be said", point 6).

**The runs.** Three trainings of the new recipe (N0, N1, N2) and three of the unchanged shipped recipe (R0, R1,
R2), all made here, one processor thread each. N0 and R0 use the shipped seeds; the others seeds 1 and 2. Each
N starts from the same random numbers and sees the same batches as the R of its seed. **The candidate, named
before any training, is N0.** S is the published file `deckie-key-2b4fe8fa.f16`.

**Checks that the set-up is the shipped one.** The training data here is the shipped model's exactly: the same
941 training and 188 validation recordings and the same 2,000 clips labelled by the untrained reader as the
published credit list names, and the same lean (55.2 percent minor, from 1,726 electronic clips). The published
file read here gives the repository's figures exactly (2,016 clips shown, 72.8 percent right against Apple's
74.3), and its probabilities on a sample of 105 GTZAN clips match the plain-Swift reader's recorded ones to
within 0.001. R0, the shipped recipe retrained here, is within a point of the published file on MTG.

**What happened along the way.** The session's worker was restarted once, after the six trainings had finished;
no training was lost and none was run twice. No trained model was read on any test clip until the plan and the
added measure were committed.

## The tables

Written by `python kt_x16.py tables` from the per-clip sheets alone (`x16_clips_mtg.tsv`, `x16_clips_gs.tsv`,
`x16_clips_gtzan.tsv`: clip ids, labels, Apple's key, the published file's and the candidate's 24 probabilities,
and each other run's likeliest key and its probability). In tables headed "Deckie", Deckie is the reader named in
the row.

<!-- tables: written by kt_x16.py tables; begin -->

### The check of the set-up

The published file read here, pooled: 2,016 clips shown, right on 72.8 percent against Apple's 74.3 (x6_apple_gs_results.md: 2,016 clips, 72.8 against 74.3).

| On MTG | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |
|---|---:|---:|---:|
| a key shown, percent of clips | 73.1 | 72.4 | -0.7 |
| shown keys right | 69.9 | 70.4 | +0.5 |
| every clip given a key: exact | 60.9 | 61.4 | +0.5 |

R0 is within 1.0 point of the published file on each of the three: the set-up is the shipped one.

### Main measure: against Apple, on the clips where the reader shows a key

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S), MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S), GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S), GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |
| Candidate (N0), MTG | 930 | 70.8 | 72.3 | -1.5 | -4.5 to +1.5 | 95 | 109 | 0.363 |
| Candidate (N0), GiantSteps Key | 476 | 72.9 | 77.1 | -4.2 | -7.4 to -1.1 | 21 | 41 | 0.015 |
| Candidate (N0), GTZAN | 624 | 76.0 | 76.0 | 0.0 | -3.2 to +3.4 | 54 | 54 | 1.000 |
| **Candidate (N0), pooled** | 2,030 | 72.9 | 74.5 | -1.7 | -3.6 to +0.2 | 170 | 204 | 0.088 |
| Candidate (N0), pooled, major-labelled | 645 | 71.2 | 63.3 | +7.9 | +4.5 to +11.3 | 92 | 41 | under 0.0001 |
| Candidate (N0), pooled, minor-labelled | 1,385 | 73.6 | 79.8 | -6.1 | -8.3 to -4.0 | 78 | 163 | under 0.0001 |

Every run, pooled (R: the shipped recipe retrained here; N: the number-first recipe; 0, 1, 2 the seeds):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0 | 2,017 | 73.3 | 74.1 | -0.8 | -2.6 to +0.9 | 158 | 174 | 0.410 |
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| N0 | 2,030 | 72.9 | 74.5 | -1.7 | -3.6 to +0.2 | 170 | 204 | 0.088 |
| N1 | 2,067 | 72.3 | 74.0 | -1.6 | -3.5 to +0.3 | 189 | 223 | 0.104 |
| N2 | 1,972 | 73.5 | 74.8 | -1.3 | -3.1 to +0.6 | 163 | 189 | 0.183 |

### The Camelot number right (the key or its relative), against Apple, on the clips where the reader shows a key

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S), MTG | 928 | 74.7 | 77.0 | -2.4 | -5.1 to +0.3 | 71 | 93 | 0.101 |
| Published file (S), GiantSteps Key | 483 | 81.0 | 81.6 | -0.6 | -3.3 to +2.1 | 19 | 22 | 0.755 |
| Published file (S), GTZAN | 605 | 79.7 | 78.7 | +1.0 | -2.1 to +4.0 | 46 | 40 | 0.590 |
| **Published file (S), pooled** | 2,016 | 77.7 | 78.6 | -0.9 | -2.6 to +0.7 | 136 | 155 | 0.291 |
| Candidate (N0), MTG | 930 | 76.1 | 78.1 | -1.9 | -4.6 to +0.8 | 72 | 90 | 0.181 |
| Candidate (N0), GiantSteps Key | 476 | 81.5 | 81.3 | +0.2 | -2.3 to +2.7 | 19 | 18 | 1.000 |
| Candidate (N0), GTZAN | 624 | 79.5 | 79.2 | +0.3 | -2.7 to +3.2 | 46 | 44 | 0.916 |
| **Candidate (N0), pooled** | 2,030 | 78.4 | 79.2 | -0.7 | -2.4 to +0.9 | 137 | 152 | 0.410 |

The harmful error (the right home note with the wrong mode) per 100 shown clips, each reader beside Apple on the same clips, pooled:

| Run | Clips | The number right | Apple's number right | Harmful errors per 100, the reader | Harmful errors per 100, Apple |
|---|---:|---:|---:|---:|---:|
| S | 2,016 | 77.7 | 78.6 | 10.0 | 9.6 |
| R0 | 2,017 | 78.0 | 78.2 | 9.2 | 9.4 |
| R1 | 2,028 | 76.1 | 78.6 | 11.4 | 9.9 |
| R2 | 2,008 | 77.0 | 79.0 | 10.5 | 9.1 |
| N0 | 2,030 | 78.4 | 79.2 | 10.2 | 9.4 |
| N1 | 2,067 | 77.7 | 78.5 | 10.3 | 9.7 |
| N2 | 1,972 | 79.5 | 79.5 | 9.0 | 9.2 |

### N0, the published file and Apple on the same clips (1,873: an Apple key, and both N0 and S show a key)

| Reader | Exact key right | The number right | Harmful errors per 100 clips |
|---|---:|---:|---:|
| Candidate (N0) | 74.4 | 79.4 | 10.0 |
| Published file (S) | 75.1 | 80.1 | 9.3 |
| Apple | 75.6 | 80.1 | 9.3 |

| The number right | Clips | The first, percent | The second, percent | First minus second, points | 95 percent interval | Only the first | Only the second | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate (N0) against Apple | 1,873 | 79.4 | 80.1 | -0.6 | -2.2 to +1.0 | 119 | 131 | 0.487 |
| Published file (S) against Apple | 1,873 | 80.1 | 80.1 | 0.0 | -1.6 to +1.6 | 123 | 123 | 1.000 |
| Candidate (N0) against Published file (S) | 1,873 | 79.4 | 80.1 | -0.6 | -1.4 to +0.1 | 18 | 30 | 0.111 |

| Exact key right | Clips | The first, percent | The second, percent | First minus second, points | 95 percent interval | Only the first | Only the second | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate (N0) against Apple | 1,873 | 74.4 | 75.6 | -1.2 | -3.0 to +0.7 | 151 | 173 | 0.243 |
| Published file (S) against Apple | 1,873 | 75.1 | 75.6 | -0.5 | -2.3 to +1.3 | 155 | 165 | 0.615 |
| Candidate (N0) against Published file (S) | 1,873 | 74.4 | 75.1 | -0.6 | -1.4 to +0.1 | 20 | 32 | 0.126 |

| A harmful error made (lower is better) | Clips | The first, percent | The second, percent | First minus second, points | 95 percent interval | Only the first | Only the second | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Candidate (N0) against Apple | 1,873 | 10.0 | 9.3 | +0.7 | -0.5 to +2.0 | 84 | 70 | 0.295 |
| Published file (S) against Apple | 1,873 | 9.3 | 9.3 | +0.1 | -1.2 to +1.3 | 75 | 74 | 1.000 |
| Candidate (N0) against Published file (S) | 1,873 | 10.0 | 9.3 | +0.7 | +0.1 to +1.3 | 25 | 12 | 0.047 |

### MTG, 1,270

Apple gives every clip a key; its column is over the 1,270 clips it read. Spread: highest minus lowest of the three trainings.

| Measure | Apple | S | R0 | R1 | R2 | R spread | N0 | N1 | N2 | N spread | N mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 73.1 | 72.4 | 72.4 | 72.6 | 0.2 | 73.2 | 74.6 | 70.6 | 3.9 | +0.4 |
| Shown keys right | 65.2 | 69.9 | 70.4 | 68.4 | 69.0 | 2.0 | 70.8 | 70.5 | 71.7 | 1.1 | +1.7 |
| Every clip given a key: exact | 65.2 | 60.9 | 61.4 | 58.8 | 59.5 | 2.6 | 60.8 | 60.9 | 61.8 | 1.0 | +1.2 |
| The same, major-labelled | 41.5 | 59.8 | 58.3 | 61.1 | 60.1 | 2.8 | 59.6 | 61.4 | 58.3 | 3.1 | -0.1 |
| The same, minor-labelled | 75.6 | 61.4 | 62.8 | 57.8 | 59.3 | 5.0 | 61.3 | 60.6 | 63.3 | 2.7 | +1.8 |
| The same: the number right | 70.4 | 65.8 | 66.4 | 63.6 | 64.2 | 2.8 | 66.1 | 65.8 | 67.3 | 1.5 | +1.7 |
| The same: the home note right (added, see the top) | 76.4 | 75.0 | 74.5 | 74.9 | 75.4 | 0.9 | 75.6 | 75.1 | 75.3 | 0.5 | +0.4 |
| Mode right when the home note is right: major-labelled | 58.6 | 76.2 | 74.8 | 78.1 | 77.9 | 3.4 | 75.9 | 77.7 | 74.8 | 3.0 | -0.8 |
| The same, minor-labelled | 95.8 | 83.7 | 86.0 | 78.7 | 79.5 | 7.3 | 82.5 | 82.6 | 85.5 | 3.0 | +2.1 |
| The same, mean of the two | 77.2 | 80.0 | 80.4 | 78.4 | 78.7 | 2.0 | 79.2 | 80.1 | 80.1 | 0.9 | +0.6 |

### GiantSteps Key, 604

Apple gives every clip a key; its column is over the 603 clips it read. Spread: highest minus lowest of the three trainings.

| Measure | Apple | S | R0 | R1 | R2 | R spread | N0 | N1 | N2 | N spread | N mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 80.0 | 79.1 | 79.0 | 78.5 | 0.7 | 78.8 | 80.8 | 79.5 | 2.0 | +0.8 |
| Shown keys right | 71.5 | 73.1 | 73.0 | 70.2 | 73.2 | 3.0 | 72.9 | 71.1 | 71.7 | 1.8 | -0.3 |
| Every clip given a key: exact | 71.5 | 63.6 | 64.9 | 62.3 | 63.9 | 2.6 | 63.4 | 62.9 | 64.9 | 2.0 | +0.1 |
| The same, major-labelled | 37.6 | 41.9 | 44.1 | 41.9 | 45.2 | 3.2 | 44.1 | 46.2 | 45.2 | 2.2 | +1.4 |
| The same, minor-labelled | 77.6 | 67.5 | 68.7 | 65.9 | 67.3 | 2.7 | 66.9 | 65.9 | 68.5 | 2.5 | -0.2 |
| The same: the number right | 76.0 | 72.2 | 72.5 | 70.4 | 71.4 | 2.2 | 71.7 | 71.4 | 73.2 | 1.8 | +0.7 |
| The same: the home note right (added, see the top) | 76.0 | 69.5 | 70.5 | 69.2 | 70.7 | 1.5 | 69.9 | 69.9 | 70.4 | 0.5 | -0.1 |
| Mode right when the home note is right: major-labelled | 60.3 | 68.4 | 69.5 | 68.4 | 71.2 | 2.8 | 69.5 | 70.5 | 70.0 | 1.0 | +0.3 |
| The same, minor-labelled | 99.0 | 95.0 | 95.6 | 93.4 | 93.5 | 2.3 | 94.2 | 93.4 | 95.9 | 2.5 | +0.3 |
| The same, mean of the two | 79.7 | 81.7 | 82.6 | 80.9 | 82.3 | 1.7 | 81.9 | 81.9 | 82.9 | 1.1 | +0.3 |

### GTZAN, 837

Apple gives every clip a key; its column is over the 836 clips it read. Spread: highest minus lowest of the three trainings.

| Measure | Apple | S | R0 | R1 | R2 | R spread | N0 | N1 | N2 | N spread | N mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 72.3 | 74.1 | 75.5 | 73.1 | 2.4 | 74.6 | 75.5 | 71.1 | 4.4 | -0.5 |
| Shown keys right | 69.1 | 76.9 | 77.7 | 76.3 | 75.7 | 2.1 | 76.0 | 75.9 | 77.6 | 1.7 | -0.0 |
| Every clip given a key: exact | 69.1 | 66.4 | 67.7 | 66.5 | 65.8 | 1.9 | 66.8 | 66.3 | 66.3 | 0.5 | -0.2 |
| The same, major-labelled | 80.9 | 72.6 | 72.6 | 72.6 | 71.5 | 1.1 | 70.6 | 71.7 | 71.5 | 1.1 | -0.9 |
| The same, minor-labelled | 60.2 | 61.8 | 64.1 | 62.0 | 61.6 | 2.5 | 63.9 | 62.2 | 62.4 | 1.7 | +0.3 |
| The same: the number right | 72.6 | 70.7 | 72.0 | 71.4 | 70.5 | 1.6 | 71.3 | 71.4 | 71.8 | 0.5 | +0.2 |
| The same: the home note right (added, see the top) | 79.9 | 75.5 | 75.9 | 76.1 | 74.8 | 1.3 | 75.9 | 75.4 | 74.2 | 1.7 | -0.4 |
| Mode right when the home note is right: major-labelled | 97.0 | 91.3 | 91.9 | 92.3 | 93.1 | 1.2 | 91.1 | 92.2 | 91.5 | 1.1 | -0.9 |
| The same, minor-labelled | 77.9 | 85.2 | 87.1 | 83.6 | 84.0 | 3.6 | 85.6 | 84.6 | 87.6 | 3.0 | +1.0 |
| The same, mean of the two | 87.5 | 88.3 | 89.5 | 87.9 | 88.5 | 1.6 | 88.4 | 88.4 | 89.5 | 1.2 | +0.1 |

### Added before any trained model was read: the home note and the scale, every clip given a key

Asked for on Dec 5, 2026, after the trainings and before any of them was read on a test clip (key trial X19 found Apple's lead over every clip is the home note). Over the clips with an Apple key. Not sure: the published file shows neither a key nor a home note.

| Reader | Pooled: clips | Home note right | Scale right (the number) | GiantSteps Key: home note right | Scale right | Pooled, S not sure: clips | Home note right | Scale right | GiantSteps Key, S not sure: clips | Home note right | Scale right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Apple | 2,709 | 77.4 | 72.3 | 76.0 | 76.0 | 468 | 53.4 | 54.3 | 89 | 50.6 | 52.8 |
| S | 2,709 | 73.9 | 68.8 | 69.7 | 72.3 | 468 | 40.6 | 43.6 | 89 | 29.2 | 38.2 |
| R0 | 2,709 | 74.0 | 69.5 | 70.6 | 72.6 | 468 | 40.8 | 43.8 | 89 | 36.0 | 40.4 |
| R1 | 2,709 | 74.0 | 67.6 | 69.3 | 70.5 | 468 | 40.2 | 41.7 | 89 | 31.5 | 37.1 |
| R2 | 2,709 | 74.2 | 67.7 | 70.8 | 71.5 | 468 | 40.6 | 41.0 | 89 | 34.8 | 33.7 |
| N0 | 2,709 | 74.4 | 69.0 | 70.0 | 71.8 | 468 | 41.9 | 45.9 | 89 | 31.5 | 37.1 |
| N1 | 2,709 | 74.0 | 68.8 | 70.0 | 71.5 | 468 | 40.6 | 44.4 | 89 | 34.8 | 41.6 |
| N2 | 2,709 | 73.9 | 70.0 | 70.5 | 73.3 | 468 | 40.2 | 44.9 | 89 | 36.0 | 43.8 |

### The number alone: no key at 0.5, and the number (the sum of its two keys) at 0.5 or more

Counted only; no score above uses it. Under the shipped three answers these clips get the home note or not sure.

| Reader, set | Clips | A key shown | The number alone | Those numbers right, percent | A key or the number alone | Number right over both, percent |
|---|---:|---:|---:|---:|---:|---:|
| Published file (S), MTG | 1,270 | 928 | 64 | 65.6 | 992 | 74.1 |
| Published file (S), GiantSteps Key | 604 | 483 | 27 | 63.0 | 510 | 80.0 |
| Published file (S), GTZAN | 837 | 605 | 71 | 78.9 | 676 | 79.6 |
| **Published file (S), all three** | 2,711 | 2,016 | 162 | 71.0 | 2,178 | 77.2 |
| Candidate (N0), MTG | 1,270 | 930 | 74 | 58.1 | 1,004 | 74.8 |
| Candidate (N0), GiantSteps Key | 604 | 476 | 37 | 45.9 | 513 | 78.9 |
| Candidate (N0), GTZAN | 837 | 624 | 59 | 61.0 | 683 | 77.9 |
| **Candidate (N0), all three** | 2,711 | 2,030 | 170 | 56.5 | 2,200 | 76.7 |

### The trained files (none committed)

Each is remade by `python kt_x16.py train <recipe> <seed> --threads 1` and read by `python kt_x16.py read`.

| Run | Recipe and seed | Stopped at pass | Validation exact | Validation exact as shipped | Validation number right as shipped | Lean | Temperature | Bytes | SHA-256 of the file (16-bit numbers, kt_x4.folded's order) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| S | the published file | | | | | 0.1097 | 1.3522 | 471,196 | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` |
| R0 | `train shipped 400` | 120 | 71.3 | 70.2 | 71.3 | 0.1097 | 1.3522 | 471,196 | `48bf73dffe8971ed632c42a4d7f1b3964e43a69805189c9fd2c7394020e05915` |
| R1 | `train shipped 1` | 88 | 69.1 | 68.6 | 69.7 | 0.1097 | 1.3077 | 471,196 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `train shipped 2` | 80 | 69.1 | 68.6 | 70.7 | 0.1097 | 1.3077 | 471,196 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| N0 | `train number 400` | 104 | 70.2 | 70.2 | 71.8 | 0.1097 | 1.3077 | 471,196 | `0421e0d0a4b511747edb56db5bc317419a01ac2186cb208f5d5d8e4199b75f22` |
| N1 | `train number 1` | 88 | 70.7 | 70.7 | 70.7 | 0.1097 | 1.2228 | 471,196 | `27877f6b8a44a619e644a419677acf66824cf686a90643c038f6b65d1fe38e95` |
| N2 | `train number 2` | 88 | 68.1 | 67.0 | 69.1 | 0.1097 | 1.3522 | 471,196 | `8204dca41d0ee948c262a150a937e492368d39b5789b91a3d52981ee49e23983` |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Ahead of Apple: N0's pooled difference above zero, interval excluding zero | -1.7 points, interval -3.6 to +0.2 | no |
| A gain from the design beyond one training's luck: lowest N above highest R, pooled difference with Apple | N -1.7 to -1.3; R -3.0 to -0.8 | no |
| A loss from the design: highest N below lowest R | the same figures | no |
| The number right on shown clips: lowest N above highest R | N 77.7 to 79.5; R 76.1 to 78.0 | no |
| Harmful errors per 100 shown clips: highest N below lowest R | N 9.0 to 10.3; R 9.2 to 11.4 | no |

**Ahead of Apple: no. The design against the shipped one: flat.**

<!-- tables: end -->

## What can be said

1. **The design is flat against the shipped one.** On the main measure the three new trainings (1.7, 1.6, 1.3
   behind Apple) lie inside the range of the three shipped-recipe trainings (0.8, 3.0, 2.7 behind). The rule
   fixed beforehand asked for the lowest of one above the highest of the other; neither way holds.
2. **The candidate is not ahead of Apple.** 1.7 points behind, interval 3.6 behind to 0.2 ahead. The pattern by
   mode is the published model's: ahead on major-labelled clips (+7.9), behind on minor-labelled ones (-6.1).
3. **The number is not read better beyond luck.** On shown keys: 77.7 to 79.5 percent against 76.1 to 78.0. The
   mean is 1.5 points higher, but the ranges overlap, and on the 1,873 clips where the candidate and the
   published file both show a key the candidate's number is right slightly less often (79.4 against 80.1 for the
   published file and for Apple).
4. **The harmful error is not reduced.** 9.0 to 10.3 per 100 shown clips against 9.2 to 11.4 for the shipped
   recipe and about 9.4 for Apple. On the same 1,873 clips the candidate makes it on 10.0 of 100 and the
   published file on 9.3 (25 clips only the candidate gets wrong this way, 12 only the published file; sign test
   p = 0.047). That is one comparison among many and the retrained shipped models are no better than the
   candidate, so I read it as no change, not as harm.
5. **The home note, where key trial X19 found Apple's lead, did not move.** Every clip given a key: 73.9 to 74.4
   percent for the new design, 74.0 to 74.2 for the shipped recipe, 77.4 for Apple. The scale (the number) over
   every clip is 68.8 to 70.0 against 67.6 to 69.5 (Apple 72.3). On the 468 clips the published file is not sure
   of, the new trainings' scale is right on 44.4 to 45.9 percent against 41.0 to 43.8; that is all three above
   all three, but it is about ten clips, it was not a rule fixed beforehand, and Apple is at 54.3.
6. **Showing the number alone is not earned.** The candidate is sure of a number and of no key on 170 clips; that
   number is right on 56.5 percent of them (the published file read the same way: 162 clips, 71.0 percent).
   Adding those clips to the shown keys would lower the share of right numbers on what the user sees (76.7
   percent against 78.4). Such a song is better left as "not sure".
7. **Why it is flat, as far as I can tell.** With the same loss, number-then-letter is another way of writing
   the same 24 probabilities. Key trial X19 found that reading the shipped model's 24 numbers scale first changes
   nothing; this trial adds that training the model to answer that way changes nothing either. The model is
   short of information about which note is home, not of a better way to state its answer.
8. **Seen, not established.** The three new trainings are closer to each other on the main measure (0.4 points
   apart) than the three shipped-recipe ones (2.2). Three trainings each cannot tell that from chance.

## What I could not verify

- **The Swift reader.** The model has the shipped model's layers and count of numbers, and only the step from 24
  outputs to 24 probabilities differs (the function `probabilities` in `LearnedKey.swift`). I did not write or run
  that change: there is no Swift toolchain in this environment, and a flat result gives no reason to change the
  core. Every figure here is from the Python reference of the shipped reader.
- **A phone.** Not used. Size and arithmetic up to the 24 outputs are the shipped model's.
- **That R0 is the shipped file.** It is the same recipe, data and seeds, and lands within a point of the
  published file on MTG, but it is not the same file (one thread and other library versions change the
  arithmetic).
- **Apple.** Not run here. Its keys are the repository's recorded ones (October for MTG; key trials X9 and X6 for
  GiantSteps Key and GTZAN). One GiantSteps Key clip and one GTZAN clip have no Apple key and are left out of
  every comparison with Apple.
- **More than three trainings of each recipe.** The spread between trainings is measured on three.
- **Clips not read before.** All three test sets have been read by earlier trials. Nothing here was chosen on
  them, but they are not fresh.
- **Licences**, beyond the sources' own records, as for the shipped model (`DEPENDENCIES.md`, section 13): this
  trial uses the shipped model's training data and nothing else.
- **Any variant.** Separate weights for each decision's reading of the frequency axis, a weight on either
  decision's loss, a temperature for each decision: none was tried. This is the one cycle, reported before any
  refinement.

## How to remake it

```bash
export DECKIE_KT_DATA=/path/outside/the/repo/data DECKIE_KT_CACHE=/path/outside/the/repo/cache
```

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py fma && python kt_fetch.py wtc
```

```bash
bash x9_fetch.sh <folder> gtzan && ln -s <folder>/gtzan $DECKIE_KT_DATA/gtzan && bash ../../core/Tools/fetch-key-model.sh --into $DECKIE_KT_CACHE
```

```bash
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x16.py feats --jobs 4
```

```bash
python kt_x16.py train number 400 --threads 1     # the candidate; also number 1, number 2, shipped 400, shipped 1, shipped 2
```

```bash
python kt_x16.py read --jobs 4 && python kt_x16.py tables
```

Made here with Python 3.13, PyTorch 2.15.0 for CPU and NumPy 2.5.5, on Linux, one thread a training (between two
and a half and four hours each, six running at once on four processors). The table "The trained files" gives each file's SHA-256, recipe and
seed.
