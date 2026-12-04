# Apple on the GiantSteps clips (key trial X6, part two)

Dec 4, 2026. Evaluation only: nothing that ships was changed, nothing was fitted or tuned, and no audio, no `.mu.json`
file and no trained number is committed.

**In one line.** On the GiantSteps dance clips, songs Apple's key reader had never been compared on, Deckie's shipped
key reader is behind Apple: on the clips where Deckie shows a key it is right 73.1 percent of the time against Apple's
77.4 (GiantSteps Key, 483 clips, 4.3 points behind, 95 percent interval -7.5 to -1.2), and 89.3 against 92.9 on the
revised GiantSteps+ labels (392 clips, 3.6 points behind, interval -7.1 to 0.0). None of X6's seven rules puts Deckie
ahead. Apple reads the same today as it did in October: 150 of 150 re-read MTG clips gave the same key.

**Over every song now read by both (letter X9's pooled set: MTG, GiantSteps Key and GTZAN, 2,016 recordings where
Deckie shows a key), Deckie is level with Apple:** 72.8 against 74.3 percent right, 1.5 points behind with a 95 percent
interval of -3.3 to +0.3, so not ahead and not clearly behind. It is ahead on major-labelled songs (+8.2 points) and
behind on minor-labelled ones (-6.1). On GTZAN alone (pop, hip-hop, disco, reggae, rock and others) it is level
(+0.5 points, interval -2.8 to +3.6), and on GTZAN's five party genres together also level (-0.9, interval -5.3 to
+3.6).

## How Apple was read

- **The audio**, fetched Dec 4, 2026 into a folder outside the repository: the 604 GiantSteps Key previews from the
  publisher's backup (`www.cp.jku.at/datasets/giantsteps/backup/`), each matching the data set's own MD5 (604 of 604),
  with its labels from the data set's repository; GiantSteps+ (Zenodo 1095691, `audio.zip` MD5
  `8ec9ade888d5a88ce435d7fda031929b` and `GiantSteps+.xlsx` MD5 `79ac74fe9d192514da1ffd686226c77b`, both matched); MTG
  (Zenodo 1101082, `audio.zip` MD5 `f490ee6c23578482d6fcfa11b82636a1`, matched) for the drift check.
- **The reader.** Apple's Music Understanding, through `tools/mubench` (unchanged), built with Xcode 27.2 (27B52) on
  macOS 26.6 (25G72), an Apple M5 Mac, and run in an iPad Pro 11-inch (M5) simulator made for this run, iOS 27.2
  (24B8117); mubench's `run.json` reads "iPad Version 27.2 (Build 24B8117)". One clip at a time, as for MTG: 605
  clips (the 604 and GiantSteps+'s clip 140603), 605 read, none failed, 5,375 seconds (about 9 seconds a clip).
- **Apple's key** for a clip is its longest key range, the rule used for MTG (`kt_x6.py apple`, the same reading as
  `mixer/key_outside_apple.py`). Apple reported one key range on 604 clips and none on clip 1234670, which is left
  out. `kt_x9.py apple giantsteps`, written separately for letter X9, reads the same files to the same 605 keys.
- **GTZAN, for letter X9**, the same day on the same simulator: the 837 clips with a key label, fetched and checked
  with `x9_fetch.sh`; 837 read, none failed, 1,559 seconds; Apple gave no key on one. `kt_x9.py apple gtzan` wrote
  `x9_gtzan_apple.tsv`, and `kt_x9.py compare` its table in `x9_more_songs.md`.
- **The comparison** is `kt_x6b.py tables`, fixed and committed before any score was looked at; the rules are
  `kt_x6.py`'s, unchanged, on the probabilities already in `x6_probs_gs.tsv` and `x6_probs_gsplus.tsv`.

<!-- tables: written by kt_x6b.py tables; begin -->

### The check before the comparison

| Set | Figure | Letter X4 | R0 in this run | Difference |
|---|---|---:|---:|---:|
| gs | shown keys right | 73.1 | 73.1 | -0.02 |
| gsplus | shown keys right | 89.3 | 89.3 | -0.01 |

Every figure is within 0.2 of the letter's and every answer matches the Swift reader's own.

### The drift check

| Drift check, 150 MTG clips | Clips |
|---|---:|
| the key now the same as the one recorded | 150 |
| a different key now (or none) | 0 |
| of those, no key now | 0 |
| of the different ones, right before (recorded key) | 0 |
| of the different ones, right now | 0 |
| all 150: right before / right now | 91 / 91 |

### R0, the reader as shipped, against Apple

Intervals: paired bootstrap, 10,000 draws, seed 20261204; exact two-sided sign test.

#### GiantSteps Key (original labels)

Clips with a plain label: 604; with an Apple key: 603 (major-labelled 93, minor-labelled 510); Apple gave no key on 1 (1234670). Deckie shows a key on 483 (80.1 percent).

| R0, as shipped | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Clips where Deckie shows a key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| the same, major-labelled | 73 | 52.1 | 45.2 | +6.8 | -1.4 to +16.4 | 8 | 3 | 0.227 |
| the same, minor-labelled | 410 | 76.8 | 83.2 | -6.3 | -9.8 to -2.9 | 12 | 38 | 0.0003 |
| Every clip given a key (Deckie's likeliest key) | 603 | 63.7 | 71.5 | -7.8 | -10.9 to -4.6 | 25 | 72 | under 0.0001 |
| the same, major-labelled | 93 | 41.9 | 37.6 | +4.3 | -3.2 to +11.8 | 9 | 5 | 0.424 |
| the same, minor-labelled | 510 | 67.6 | 77.6 | -10.0 | -13.3 to -6.7 | 16 | 67 | under 0.0001 |

Wrong mode (the right home note with the wrong mode) per 100 shown keys: Deckie 4.8, Apple 3.9 on the same 483 clips. Deckie shows a key on 78.5 percent of the major-labelled clips and 80.4 percent of the minor-labelled ones. R0's verdict in X6's words: neither.

#### GiantSteps+ (revised labels, 468 single-key clips)

Clips with a plain label: 468; with an Apple key: 467 (major-labelled 58, minor-labelled 409); Apple gave no key on 1 (1234670). Deckie shows a key on 392 (83.9 percent).

| R0, as shipped | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Clips where Deckie shows a key | 392 | 89.3 | 92.9 | -3.6 | -7.1 to 0.0 | 19 | 33 | 0.070 |
| the same, major-labelled | 46 | 82.6 | 67.4 | +15.2 | 0.0 to +30.4 | 11 | 4 | 0.118 |
| the same, minor-labelled | 346 | 90.2 | 96.2 | -6.1 | -9.5 to -2.9 | 8 | 29 | 0.0008 |
| Every clip given a key (Deckie's likeliest key) | 467 | 80.1 | 86.7 | -6.6 | -10.5 to -3.0 | 25 | 56 | 0.0008 |
| the same, major-labelled | 58 | 69.0 | 53.4 | +15.5 | +1.7 to +29.3 | 13 | 4 | 0.049 |
| the same, minor-labelled | 409 | 81.7 | 91.4 | -9.8 | -13.4 to -6.1 | 12 | 52 | under 0.0001 |

Wrong mode (the right home note with the wrong mode) per 100 shown keys: Deckie 2.0, Apple 1.5 on the same 392 clips. Deckie shows a key on 79.3 percent of the major-labelled clips and 84.6 percent of the minor-labelled ones. R0's verdict in X6's words: neither.

Secondary:

| Subset | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GiantSteps+, only the 229 clips labelled with a plain key and read by Apple, R0, shown keys | 187 | 87.7 | 90.9 | -3.2 | -9.1 to +2.7 | 13 | 19 | 0.377 |

### One row a rule

kt_x6.py's seven rules, unchanged, on the same clips. Verdicts as fixed in kt_x6.py: ahead (difference above zero, interval above zero); not behind and safer (difference not below -1.3 and fewer wrong-mode errors per 100 shown keys than Apple); fails the floor (a key shown on fewer than 55 percent of this set's clips).

#### GiantSteps Key (original labels): one row a rule

603 clips with an Apple key. Deckie and Apple are scored on the same clips: those where the rule shows a key.

| Rule | Shown, percent | Clips | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | Sign test, p | Wrong mode per 100: Deckie | Apple | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R0, as shipped | 80.1 | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 0.0099 | 4.8 | 3.9 | neither |
| R1, clear by its own probabilities (twice the other mode) | 77.4 | 467 | 73.4 | 77.5 | -4.1 | -7.3 to -0.9 | 0.016 | 4.3 | 3.6 | neither |
| R2a, the untrained reader does not contradict | 78.9 | 476 | 73.5 | 77.1 | -3.6 | -6.7 to -0.6 | 0.033 | 4.0 | 4.0 | neither |
| R2b, row A's mode agrees | 77.4 | 467 | 73.9 | 77.3 | -3.4 | -6.6 to -0.4 | 0.040 | 3.9 | 3.9 | neither |
| R3, R1 and R2b | 75.3 | 454 | 73.8 | 77.3 | -3.5 | -6.8 to -0.4 | 0.036 | 3.7 | 3.5 | neither |
| L, lean to 65 percent minor | 80.1 | 483 | 73.7 | 77.0 | -3.3 | -6.4 to -0.4 | 0.040 | 4.8 | 4.1 | neither |
| L+R1 | 77.9 | 470 | 74.3 | 77.0 | -2.8 | -5.7 to +0.2 | 0.092 | 3.8 | 3.8 | neither |

#### GiantSteps+ (revised labels, 468 single-key clips): one row a rule

467 clips with an Apple key. Deckie and Apple are scored on the same clips: those where the rule shows a key.

| Rule | Shown, percent | Clips | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | Sign test, p | Wrong mode per 100: Deckie | Apple | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R0, as shipped | 83.9 | 392 | 89.3 | 92.9 | -3.6 | -7.1 to 0.0 | 0.070 | 2.0 | 1.5 | neither |
| R1, clear by its own probabilities (twice the other mode) | 81.2 | 379 | 90.0 | 92.9 | -2.9 | -6.6 to +0.8 | 0.152 | 1.3 | 1.3 | neither |
| R2a, the untrained reader does not contradict | 82.9 | 387 | 89.9 | 92.8 | -2.8 | -6.5 to +0.8 | 0.152 | 1.3 | 1.6 | neither |
| R2b, row A's mode agrees | 81.2 | 379 | 90.5 | 92.9 | -2.4 | -5.8 to +1.1 | 0.233 | 0.8 | 1.3 | neither |
| R3, R1 and R2b | 79.0 | 369 | 90.8 | 93.0 | -2.2 | -5.7 to +1.4 | 0.291 | 0.5 | 1.1 | neither |
| L, lean to 65 percent minor | 83.5 | 390 | 90.3 | 92.6 | -2.3 | -5.6 to +1.0 | 0.233 | 2.1 | 2.1 | neither |
| L+R1 | 81.4 | 380 | 91.1 | 92.6 | -1.6 | -5.0 to +1.8 | 0.441 | 1.1 | 1.8 | neither |


<!-- tables: end -->

## What can be said

**Is Deckie ahead, level or behind Apple on these new songs?** Behind. On GiantSteps Key, of the 483 clips where
Deckie shows a key, Deckie names the right key on 73.1 percent and Apple on 77.4 percent of the same clips: 4.3
points behind, and the 95 percent interval (-7.5 to -1.2) lies wholly below zero, so this is unlikely to be chance.
On the revised GiantSteps+ labels the gap is 3.6 points (89.3 against 92.9 on 392 clips); its interval reaches zero
(-7.1 to 0.0), so on its own that set says "behind, or at best level". The two are the same recordings with two sets
of labels, so they are one confirmation, not two. When every clip is made to have a key, Apple's lead is larger: 7.8
points on GiantSteps Key and 6.6 on GiantSteps+.

**Where the gap comes from: minor keys.** On the major-labelled clips Deckie is ahead (+6.8 points on GiantSteps Key,
+15.2 on GiantSteps+, from few clips: 73 and 46); on the minor-labelled clips Apple is ahead (-6.3 and -6.1 points,
intervals wholly below zero). The same split was seen on MTG (letter X5: Deckie +20.5 on major, -11.6 on minor), where
Apple answers minor more often than the labels do. GiantSteps is about 85 percent minor-labelled and MTG about 70, so
the readers that are level on MTG come out with Apple ahead here. Wrong-mode errors (the right home note with the
wrong mode, the error that hurts a mix most) are few on both sets and close: 4.8 per 100 shown keys for Deckie against
3.9 for Apple on GiantSteps Key, 2.0 against 1.5 on GiantSteps+.

**Does any rule change that?** No. No rule puts Deckie ahead on either set, and none meets "not behind and safer".
Every rule narrows the gap a little. The most, L+R1 (lean to 65 percent minor, then show a key only when it is at
least twice as likely as the other mode on the same home note), leaves Deckie 2.8 points behind on GiantSteps Key
(interval -5.7 to +0.2) and 1.6 behind on GiantSteps+ (-5.0 to +1.8), showing a key on about 78 to 81 percent of
clips. R2b, X6's best rule on MTG, is 3.4 points behind on GiantSteps Key (interval -6.6 to -0.4). No rule falls
under X6's floor.

**Beside the MTG result.** On MTG the shipped reader was level with Apple: 69.9 against 71.2 percent (-1.3 points,
interval -4.3 to +1.7, letter X5), and X6's best rule there, R2b, was +0.7 (interval -2.2 to +3.7). On these new songs
it is 3.6 to 4.3 points behind. Deckie is not ahead of Apple on any set: level on MTG and on GTZAN, behind on
GiantSteps, and level over all three together (the last table), with its edge on major-key songs and its deficit on
minor-key songs, which are most of dance music. The drift check
rules out Apple having changed in between: 150 MTG clips re-read on this system gave exactly the keys recorded in
October, so the MTG and GiantSteps readings are of the same Apple reader.

## What I could not verify

- **The labels themselves.** They are the data sets' (GiantSteps Key's original labels and GiantSteps+'s revisions);
  nothing here checks them by ear. Where the two disagree, which is right decides some clips.
- **Whether Apple on a real iPad or Mac gives the same keys as the simulator.** Every Apple reading in this trial, MTG
  included, comes from the iPad simulator; the drift check shows it is stable from October to today, not that it
  matches a device.
- **Which macOS and Xcode versions read Apple's MTG keys in October.** Not recorded then; the drift check shows only
  that the keys did not change.
- **Overlap with the reader's training.** GiantSteps shares 36 artist or remixer names with MTG (`README.md`); I did
  not re-check how the shipped reader's training treated those clips.
- **One clip without an Apple key** (1234670) is left out of both sets; the GiantSteps+ plain-only secondary row has
  229 clips rather than 230 for that reason.

<!-- x9: written by kt_x6b.py tables; begin -->

### GTZAN by genre, and every set together by the label's mode (letter X9's sets)

kt_x5.compare unchanged, on the recordings where Deckie shows a key. The pooled set is kt_x9.py compare's: MTG (letter X5), GiantSteps Key with its original labels, and GTZAN.

| Recordings where Deckie shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GTZAN, blues | 74 | 44.6 | 28.4 | +16.2 | +6.8 to +25.7 | 13 | 1 | 0.0018 |
| GTZAN, country | 92 | 88.0 | 92.4 | -4.3 | -12.0 to +3.3 | 4 | 8 | 0.388 |
| GTZAN, disco | 80 | 75.0 | 80.0 | -5.0 | -13.8 to +3.8 | 5 | 9 | 0.424 |
| GTZAN, hiphop | 34 | 64.7 | 64.7 | 0.0 | -20.6 to +20.6 | 7 | 7 | 1.000 |
| GTZAN, jazz | 36 | 63.9 | 72.2 | -8.3 | -22.2 to +5.6 | 2 | 5 | 0.453 |
| GTZAN, metal | 65 | 83.1 | 81.5 | +1.5 | -7.7 to +10.8 | 5 | 4 | 1.000 |
| GTZAN, pop | 77 | 89.6 | 89.6 | 0.0 | -7.8 to +7.8 | 5 | 5 | 1.000 |
| GTZAN, reggae | 79 | 87.3 | 92.4 | -5.1 | -10.1 to -1.3 | 0 | 4 | 0.125 |
| GTZAN, rock | 68 | 79.4 | 72.1 | +7.4 | -4.4 to +17.6 | 10 | 5 | 0.302 |
| GTZAN, the five party genres together (disco, hiphop, pop, reggae, rock) | 338 | 81.1 | 82.0 | -0.9 | -5.3 to +3.6 | 27 | 30 | 0.791 |
| GTZAN, every genre | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| All sets together | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| All sets together, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.8 to +11.4 | 91 | 38 | under 0.0001 |
| All sets together, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.3 to -3.9 | 75 | 158 | under 0.0001 |

<!-- x9: end -->
