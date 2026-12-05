# Key trial X28: propose, then pick

Dec 5, 2026. Evaluation only: no audio, data set or trained number is committed and no model file is published.
The plan, the candidate, the control and the measures were written at the top of `kt_x28.py` and committed
(83bef7d) before any training ran and before any test score of this trial was looked at. The commands are in
`README.md`.

## What I built and why

**The proposer** is the published file `deckie-key-2b4fe8fa.f16`, unchanged, read once as shipped. Its three
likeliest keys are the candidates. Three, from the figures in the brief: the right key is in its top two on 80.9
percent of the 2,709 test clips, top three on 87.6, top four on 91.0; the third candidate adds 6.7 points of reach,
the fourth 3.4, and every extra candidate is another chance to spoil a right first choice.

**The picker** is a second model, 106,492 numbers (the proposer has 235,598). It is shown one candidate at a time:
the spectrogram is moved so the candidate's home note always sits on the note A, and it gives two numbers, how well
the recording fits a major key and a minor key on that home note; the candidate's mode says which one is read. What
it has that the proposer does not:

1. **Lined up on the candidate, the mode given.** It answers "is this the key", having learned once what home sounds
   like, not "which of 24".
2. **One judgement on the whole recording.** The proposer scores each moment and averages the 24 scores over the
   clip; key trial X26 found that this moment-by-moment answer is what wavers on the clips Deckie doubts, while the
   notes hold still. The picker's layers describe each moment (the proposer's kind of layers, at two thirds of its
   width), then take the mean and the spread of those descriptions over the whole recording, and only then decide,
   with two small dense layers. It is taught on 60-second windows (the proposer: 30) and reads the whole clip.
3. **Taught on the proposer's own close calls.** For each labelled training recording: the right key against the
   two wrong keys the proposer ranks highest for it (run on the training recordings, read as shipped), softmax over
   the three, the right one the target.

What it was not given: no view below the proposer's 55 Hz (the spare low bands are spent on lining up, and below
about 45 Hz the front end cannot tell semitones apart), no bar grid and no separate bass view (other trials test
those, and adding them here would leave this one unable to say what helped).

It is taught only on the human-labelled training recordings of the shipped recipe (Freesound loops, FMAK songs and
Clavier recordings under CC0, CC BY or a public-domain mark): 941 recordings, 188 more for validation. Not on the
open clips labelled by the untrained reader (wrong about one time in three, exactly on near keys) and not on the
clips labelled by the shipped model itself (key trial X10's teacher): a picker taught to reproduce the proposer's
answers is the danger X13 showed. Each batch holds as many major as minor labels, so the picker has no lean of its
own and the shipped lean stays the only one.

**The join.** For the three candidates the proposer's probability is multiplied by exp(picker's number / t) and the
three are rescaled to the proposer's own total on them; the other 21 keys keep the proposer's probability. t is one
number per training, fitted on the validation recordings. Then the shipped three answers: a key at 0.5, the home
note at 0.5, or not sure.

**The control (U)** is the same picker taught against two random wrong keys in place of the close calls, so a
difference between K and U is the close calls' doing, and a gain both share is the split's.

Three seeds of each (K0 to K2, U0 to U2). The candidate, named before training: the published file with picker K0.

## Results

<!-- tables: written by kt_x28.py tables; begin -->
### The check before the comparison

| Set | Clips | Every probability within 0.001 of the sheet | Largest difference | Same likeliest key |
|---|---:|---:|---:|---:|
| MTG | 1,270 | 1,270 | 0.0005 | 1,269 |
| GiantSteps Key | 603 | 603 | 0.0004 | 603 |
| GTZAN | 836 | 836 | 0.0008 | 836 |

### The trainings

| Run | Taught against | Stopped at pass | Validation: proposer alone, key right | Validation: two-step, key right (t = 1) | Temperature t | Validation, two-step at t | Hours | SHA-256 of the trained file |
|---|---|---:|---:|---:|---:|---:|---:|---|
| K0 | the proposer’s close calls | 24 | 72.3 | 66.0 | 4.00 | 69.7 | 2.7 | `477feea9cdbc658c0c5d6ca2676cee59124a05f0d3e966230547fa4cd1c839b2` |
| K1 | the proposer’s close calls | 20 | 72.3 | 64.9 | 4.00 | 68.6 | 2.7 | `ff7e2b8b7ad7b783e5c1c5b120138eb9820eaddb766f576e6faa39078b1f6374` |
| K2 | the proposer’s close calls | 24 | 72.3 | 64.4 | 4.00 | 68.1 | 2.5 | `c70dfa31095ce2b8f724db548b49bc7f8a335f94ac9ec7f0f5f2a87111ea9f7e` |
| U0 | random wrong keys | 28 | 72.3 | 70.7 | 4.00 | 72.9 | 3.0 | `eaa606f4b6e755588ac9acbec5d8ae181b16f8cda66527d6317d98abfdbcae07` |
| U1 | random wrong keys | 36 | 72.3 | 72.3 | 4.00 | 72.3 | 3.1 | `a0961ce03c083b18b9850c6bc2fdf7606080e2b47157d3ffce236a48357cb5e9` |
| U2 | random wrong keys | 24 | 72.3 | 71.8 | 4.00 | 71.3 | 2.9 | `fb56a77d53c7d79dc02198ce24aae0d16717a25581db1761ef1fca9ade2e895f` |

Validation recordings: 188; training recordings: 941 (430 major, 511 minor). The close calls K is taught on, by kind: parallel 417, relative 299, a neighbouring scale 912, further away 254.

### First: every clip given its likeliest key

Key right, percent. S is the proposer alone (the published file); K the picker taught on the close calls; U the control taught on random wrong keys.

| Set | Right key in S's top two | Top three | S | K0 (the candidate) | K1 | K2 | K mean (range) | U0 | U1 | U2 | U mean (range) |
|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---|
| MTG | 83.5 | 89.1 | 60.9 | 61.3 | 61.5 | 61.3 | 61.4 (61.3 to 61.5) | 61.4 | 60.9 | 60.8 | 61.0 (60.8 to 61.4) |
| GiantSteps Key | 76.6 | 83.6 | 63.7 | 63.8 | 63.5 | 64.7 | 64.0 (63.5 to 64.7) | 64.8 | 64.5 | 64.0 | 64.5 (64.0 to 64.8) |
| GTZAN | 80.3 | 88.0 | 66.4 | 66.6 | 67.1 | 66.0 | 66.6 (66.0 to 67.1) | 66.9 | 67.2 | 65.8 | 66.6 (65.8 to 67.2) |
| Pooled | 81.0 | 87.5 | 63.2 | 63.5 | 63.7 | 63.5 | 63.6 (63.5 to 63.7) | 63.9 | 63.7 | 63.0 | 63.5 (63.0 to 63.9) |

Pooled: of the clips where the right key is S's second or third choice, how many the two-step reader gets right (recovered); of the clips where S's first choice is right, how many it gets wrong (spoiled).

| Run | S's second or third is right | Recovered | S's first is right | Spoiled | Net, clips | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|
| K0 | 658 | 55 | 1,713 | 48 | +7 | 0.555 |
| K1 | 658 | 43 | 1,713 | 31 | +12 | 0.201 |
| K2 | 658 | 50 | 1,713 | 42 | +8 | 0.466 |
| U0 | 658 | 51 | 1,713 | 34 | +17 | 0.082 |
| U1 | 658 | 50 | 1,713 | 38 | +12 | 0.241 |
| U2 | 658 | 39 | 1,713 | 44 | -5 | 0.661 |

Home note of the likeliest key right, percent, pooled: on every clip, and on the clips S is not sure of.

| Reader | Every clip | Clips S is not sure of |
|---|---:|---:|
| S | 73.9 | 40.6 (468 clips) |
| K0 | 74.2 | 41.7 (468 clips) |
| K1 | 73.9 | 41.2 (468 clips) |
| K2 | 73.9 | 41.0 (468 clips) |
| U0 | 74.5 | 42.9 (468 clips) |
| U1 | 74.3 | 42.7 (468 clips) |
| U2 | 73.8 | 40.8 (468 clips) |

Every clip's likeliest key by kind, percent of clips, pooled (kt_x19.kind).

| Reader | right | parallel | relative | a neighbouring scale | further away |
|---|---:|---:|---:|---:|---:|
| S | 63.2 | 10.7 | 5.5 | 11.4 | 9.1 |
| K0 | 63.5 | 10.7 | 5.5 | 11.3 | 9.1 |
| K1 | 63.7 | 10.3 | 5.3 | 11.6 | 9.2 |
| K2 | 63.5 | 10.4 | 5.6 | 11.5 | 9.0 |
| U0 | 63.9 | 10.7 | 5.4 | 11.3 | 8.8 |
| U1 | 63.7 | 10.6 | 5.2 | 11.6 | 8.9 |
| U2 | 63.0 | 10.8 | 5.5 | 11.8 | 8.9 |

### Main: against Apple on the clips where the reader shows a key

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S, MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| S, GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| S, GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **S, pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| K0, MTG | 945 | 69.6 | 70.8 | -1.2 | -4.1 to +1.8 | 99 | 110 | 0.489 |
| K0, GiantSteps Key | 489 | 72.2 | 77.1 | -4.9 | -8.0 to -1.8 | 18 | 42 | 0.0027 |
| K0, GTZAN | 622 | 76.8 | 75.7 | +1.1 | -2.1 to +4.3 | 55 | 48 | 0.555 |
| **K0, pooled** | 2,056 | 72.4 | 73.8 | -1.4 | -3.2 to +0.4 | 172 | 200 | 0.161 |
| K1, MTG | 948 | 69.9 | 71.3 | -1.4 | -4.2 to +1.6 | 93 | 106 | 0.395 |
| K1, GiantSteps Key | 494 | 72.5 | 77.1 | -4.7 | -7.9 to -1.6 | 20 | 43 | 0.0052 |
| K1, GTZAN | 637 | 75.8 | 75.7 | +0.2 | -3.0 to +3.3 | 56 | 55 | 1.000 |
| **K1, pooled** | 2,079 | 72.3 | 74.0 | -1.7 | -3.5 to +0.1 | 169 | 204 | 0.078 |
| K2, MTG | 950 | 69.6 | 70.9 | -1.4 | -4.3 to +1.6 | 96 | 109 | 0.402 |
| K2, GiantSteps Key | 490 | 72.7 | 77.1 | -4.5 | -7.6 to -1.6 | 19 | 41 | 0.0062 |
| K2, GTZAN | 632 | 75.9 | 75.9 | 0.0 | -3.2 to +3.3 | 54 | 54 | 1.000 |
| **K2, pooled** | 2,072 | 72.2 | 73.9 | -1.7 | -3.5 to +0.1 | 169 | 204 | 0.078 |
| U0, MTG | 970 | 69.3 | 70.0 | -0.7 | -3.8 to +2.3 | 104 | 111 | 0.682 |
| U0, GiantSteps Key | 500 | 72.2 | 77.2 | -5.0 | -8.2 to -2.0 | 19 | 44 | 0.0022 |
| U0, GTZAN | 646 | 75.4 | 75.2 | +0.2 | -3.1 to +3.4 | 56 | 55 | 1.000 |
| **U0, pooled** | 2,116 | 71.8 | 73.3 | -1.5 | -3.3 to +0.3 | 179 | 210 | 0.128 |
| U1, MTG | 965 | 69.0 | 71.3 | -2.3 | -5.3 to +0.6 | 95 | 117 | 0.149 |
| U1, GiantSteps Key | 504 | 71.6 | 76.4 | -4.8 | -7.7 to -1.6 | 21 | 45 | 0.0043 |
| U1, GTZAN | 639 | 75.4 | 75.6 | -0.2 | -3.3 to +3.1 | 53 | 54 | 1.000 |
| **U1, pooled** | 2,108 | 71.6 | 73.8 | -2.2 | -4.0 to -0.5 | 169 | 216 | 0.019 |
| U2, MTG | 954 | 68.4 | 70.5 | -2.1 | -5.1 to +0.9 | 100 | 120 | 0.200 |
| U2, GiantSteps Key | 503 | 71.6 | 77.1 | -5.6 | -8.9 to -2.4 | 21 | 49 | 0.0011 |
| U2, GTZAN | 636 | 75.9 | 76.1 | -0.2 | -3.3 to +3.0 | 51 | 52 | 1.000 |
| **U2, pooled** | 2,093 | 71.5 | 73.8 | -2.3 | -4.2 to -0.5 | 172 | 221 | 0.015 |

By the label's mode, pooled.

| Reader, label | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.8 to +11.4 | 91 | 38 | under 0.0001 |
| S, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.3 to -3.9 | 75 | 158 | under 0.0001 |
| K0, major-labelled | 654 | 71.3 | 62.4 | +8.9 | +5.5 to +12.2 | 95 | 37 | under 0.0001 |
| K0, minor-labelled | 1,402 | 73.0 | 79.1 | -6.1 | -8.2 to -4.0 | 77 | 163 | under 0.0001 |
| K1, major-labelled | 656 | 70.7 | 63.6 | +7.2 | +3.8 to +10.5 | 87 | 40 | under 0.0001 |
| K1, minor-labelled | 1,423 | 73.1 | 78.8 | -5.8 | -7.9 to -3.7 | 82 | 164 | under 0.0001 |
| K2, major-labelled | 665 | 70.8 | 63.5 | +7.4 | +3.9 to +10.7 | 92 | 43 | under 0.0001 |
| K2, minor-labelled | 1,407 | 72.9 | 78.9 | -6.0 | -8.1 to -3.8 | 77 | 161 | under 0.0001 |
| U0, major-labelled | 676 | 69.8 | 62.3 | +7.5 | +4.1 to +10.8 | 95 | 44 | under 0.0001 |
| U0, minor-labelled | 1,440 | 72.8 | 78.5 | -5.7 | -7.8 to -3.6 | 84 | 166 | under 0.0001 |
| U1, major-labelled | 661 | 69.3 | 62.8 | +6.5 | +3.2 to +9.8 | 90 | 47 | 0.0003 |
| U1, minor-labelled | 1,447 | 72.6 | 78.9 | -6.2 | -8.3 to -4.1 | 79 | 169 | under 0.0001 |
| U2, major-labelled | 669 | 71.6 | 63.2 | +8.4 | +5.1 to +11.7 | 96 | 40 | under 0.0001 |
| U2, minor-labelled | 1,424 | 71.4 | 78.8 | -7.4 | -9.5 to -5.2 | 76 | 181 | under 0.0001 |

### Keys shown

| Reader | MTG: shown, percent | wrong shown per 100 | GiantSteps Key: shown, percent | wrong shown per 100 | GTZAN: shown, percent | wrong shown per 100 | Pooled: shown, percent | wrong shown per 100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 73.1 | 22.0 | 80.1 | 21.6 | 72.4 | 16.7 | 74.4 | 20.3 |
| K0 | 74.4 | 22.6 | 81.1 | 22.6 | 74.4 | 17.2 | 75.9 | 20.9 |
| K1 | 74.6 | 22.4 | 81.9 | 22.6 | 76.2 | 18.4 | 76.7 | 21.2 |
| K2 | 74.8 | 22.8 | 81.3 | 22.2 | 75.6 | 18.2 | 76.5 | 21.2 |
| U0 | 76.4 | 23.5 | 82.9 | 23.1 | 77.3 | 19.0 | 78.1 | 22.0 |
| U1 | 76.0 | 23.5 | 83.6 | 23.7 | 76.4 | 18.8 | 77.8 | 22.1 |
| U2 | 75.1 | 23.7 | 83.4 | 23.7 | 76.1 | 18.3 | 77.3 | 22.0 |

Spread over the three trainings, pooled: mean (range).

| Measure | K | U |
|---|---|---|
| Every clip, key right | 63.6 (63.5 to 63.7) | 63.5 (63.0 to 63.9) |
| Shown keys: Deckie minus Apple, points | -1.6 (-1.7 to -1.4) | -2.0 (-2.3 to -1.5) |
| Shown, percent | 76.4 (75.9 to 76.7) | 77.7 (77.3 to 78.1) |
| Wrong keys shown per 100 | 21.1 (20.9 to 21.2) | 22.0 (22.0 to 22.1) |
| Home note right | 74.0 (73.9 to 74.2) | 74.2 (73.8 to 74.5) |
| Net recovered minus spoiled, clips | 9.0 (7.0 to 12.0) | 8.0 (-5.0 to 17.0) |

### Cost

| | Numbers | Bytes at 16 bits | Seconds for a five-minute song, one thread |
|---|---:|---:|---:|
| Proposer (the published file) | 235,598 | 471,196 | 0.073 |
| Picker, three home notes | 106,492 | 212,984 | 0.165 |
| Two-step reader | 342,090 | 684,180 | 0.238 |
<!-- tables: end -->

The clip counts: the plan's header said GiantSteps Key 604 and GTZAN 835; key trial X19's sheets, which define the
2,709 clips, hold 603 and 836 (1,270 + 603 + 836 = 2,709). The proposer read here gives the brief's 63.3 percent as
63.2: one MTG clip is a near tie (its two likeliest keys within 0.0005), and the reading here falls the other way.

## What can be said

**Did the picker pick better than the proposer? Not measurably.** Every clip given a key, pooled, the candidate (the
published file with picker K0) is right on 63.5 percent against the proposer's 63.2. Of the 658 clips where the right
key was the proposer's second or third choice it recovers 55; of the 1,713 where the proposer's first was right it
spoils 48. Net +7 clips, sign test p = 0.56. The fixed test asked for p under 0.05. All three K trainings net a few
clips ahead (+7, +12, +8), a quarter to a half of a point, and none is told from chance. The home note does not move
(74.2 against 73.9 on every clip; 41.7 against 40.6 on the 468 clips the proposer is not sure of), and the kinds of
wrong answers are unchanged: the other mode on the same home note is still 10.7 percent of clips.

**Close calls or the split?** Neither shows. K and U land together: 63.6 percent on average (range 63.5 to 63.7)
against 63.5 (63.0 to 63.9). The difference, 0.1 points, is far inside the ranges, so the close calls did nothing that
random wrong keys did not. The three K runs are all a little above the proposer, but one U run (U2, 63.0) is below
it. By the rule fixed beforehand, the split is not shown to help either.

The validation recordings said the same before any test clip was read, and more plainly. There the proposer alone is
right on 72.3 percent. With the picker at full weight the two-step reader is lower: 64.4 to 66.0 for K, 70.7 to 72.3
for U. The temperature fitted on those recordings went to the top of the fixed grid (4.0) for all six runs: the
validation recordings wanted the picker as weak as the plan allowed. At that weight it shifts only near-ties, which is
why the test figures barely move. The picker taught on close calls was the worse one on validation. Its training loss
stayed higher than the control's, and its validation score fell from pass 4 onward: it learns to separate its 941
training recordings' right keys from their near neighbours, and that does not carry to new recordings. With 941
labelled recordings, mostly short loops, a second model does not learn a finer ear for home than the first already
has. This matches key trial X27's finding (nothing the proposer says about itself picks out its right answers) and
X13's (a second model taught on the same material hears nothing new). Here the second model was given more than X13's
judge was (the whole-recording judgement, the close calls), and it was still not enough.

**Is it ahead of Apple? No.** Pooled over MTG, GiantSteps Key and GTZAN, on the clips where it shows a key, the
candidate is right on 72.4 percent against Apple's 73.8 on the same 2,056 clips: 1.4 points behind, interval 3.2
behind to 0.4 ahead, sign test p = 0.16. The proposer alone is 1.5 behind (3.3 behind to 0.3 ahead). The split by
the label's mode is the shipped one: ahead on major-labelled clips (+8.9), behind on minor-labelled ones (−6.1).
GiantSteps Key stays the set where Deckie trails (−4.9).

**A missing key is better than a wrong one**, and here it costs a little. The candidate shows a key on 75.9 percent
of clips against the proposer's 74.4, and shows 20.9 wrong keys per 100 songs against 20.3. The control shows more
(22.0).

**Cost.** The picker is 106,492 numbers (212,984 bytes at 16 bits), 45 percent of the proposer's size. Reading a
five-minute song on one thread takes 0.073 seconds for the proposer and 0.165 for the picker on three home notes:
the two-step reader takes about three times as long. Every layer is one LearnedKey.swift already computes, plus a mean
and spread over time and two small dense layers, so it would fit a phone. But it buys nothing that can be measured.

**What I would not do next:** refine this picker. The validation recordings say more teaching of the same kind makes
it worse. If the split is tried again, the picker needs material the proposer has not heard: more labelled
recordings (key trial X20's labelling plan) or a view the proposer lacks (key trials X21 and X22 test the bar grid
and the bass). Not more of the proposer's own mistakes.

## What I could not verify

- **The Swift core.** The picker was not ported to `LearnedKey.swift` and no parity run was made. The size and
  reading time are Python's (PyTorch, one thread, best of fifteen), not a phone's.
- **Whether a better temperature range would change the answer.** All six fitted temperatures sit at the grid's top
  edge (4.0), so the validation recordings may want the picker weaker still. A weaker picker can only move the
  reader closer to the proposer alone, which is the floor this trial already reports. It was not tried, because the
  grid was fixed before training.
- **Training to the end.** Each run kept its best validation pass from pass 20 on (passes 20 to 36). Validation fell
  after the first passes for the K runs, so a longer or shorter schedule was not tried. Choosing one would have meant
  tuning on the same 188 recordings.
- **That the close calls on the training recordings resemble those on new ones.** The proposer was taught on the
  picker's training recordings, so its runners-up there come from a model that has seen them (it is right on 79.8
  percent of them, against 72.3 on the validation recordings). Close calls from a proposer that had not seen the
  recordings (folds) might teach differently. That needs retraining the proposer per fold and was outside this cycle.
- **Apple's keys** come from the committed sheets (`x5_same_songs.tsv`, `x9_giantsteps_apple.tsv`,
  `x9_gtzan_apple.tsv`); Apple's reader was not run again here.

## Trained files

Not committed and not published. Each is remade by `python kt_x28.py train <K|U> <seed> --threads 1` after the steps
in `README.md` (seed 0: torch 400, numpy 0; seeds 1 and 2: both 1, both 2). The SHA-256 of each state file
(`$DECKIE_KT_CACHE/x28_<run>.pt`) is in the trainings table above. PyTorch 2.15.0 (CPU), one thread a training, six
at once on four cores; a rerun on other hardware or another PyTorch may not give the same bytes.
