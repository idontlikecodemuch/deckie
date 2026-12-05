# Both key readers together (key trial X18)

Dec 4, 2026. Evaluation only: arithmetic on sheets already in this folder. No audio was read, nothing was trained,
fitted or tuned, and nothing that ships was changed. This does not make Deckie's key reader better; it asks what the
app could gain on an iPad or a Mac, where it has both Apple's key reader and its own, by using the two together.

**In one line.** No way of combining the two readers is clearly better than Apple alone over all 2,709 songs. The
best, "Apple's key unless Deckie is sure" (C3), is right on 68.5 percent of songs against Apple's 67.8 (+0.7 points,
95 percent interval -0.04 to +1.4, so just short of the bar), and changes Apple's key on 120 songs in 2,709. Its
gain is all on major-key songs (+3.2 points, interval +1.8 to +4.6); on minor-key songs it is level (-0.4).

**Read this first.** The rules were written knowing how the two readers differ on these same songs (Deckie stronger
on major-labelled songs, Apple on minor-labelled ones; letters X5, X6 and X9). So a gain here is a lead to confirm on
songs neither reader has been compared on, not a confirmation. Seven rules were scored, which is seven looks at the
same songs, with no correction for the number of looks; one of them coming out just above or below the line by chance
is to be expected.

## What was compared

- **The songs.** Letter X9's pooled set: every clip of MTG (1,270), GiantSteps Key with its original labels (603) and
  GTZAN (836) that has a plain major or minor label and a key from Apple; 2,709 in all, 840 labelled major and 1,869
  minor. GiantSteps+ is left out because it is the same recordings with other labels. Flats and sharps are matched
  as before ("Bb minor" is "A# minor").
- **The readers.** Apple's key is the one recorded in `x5_same_songs.tsv`, `x9_giantsteps_apple.tsv` and
  `x9_gtzan_apple.tsv` (its longest key range; Apple gives no probability). Deckie's is the shipped reader's 24
  probabilities per clip in `x6_probs_mtg.tsv`, `x9_gs_key.tsv` and `x9_gtzan.tsv`; its answer as shipped is a key
  when the likeliest key has probability 0.5 or more, else the home note when the home note's probability is 0.5 or
  more, else "not sure". Every clip's answer recomputed from its probabilities matches the sheet.
- **"Sure"** means Deckie's likeliest key has a probability of at least 0.8, fixed beforehand as "very likely", not
  tuned. Deckie is sure on 1,034 of the 2,709 clips.
- **The rules**, fixed and committed at the top of `kt_x18.py` before any was run:
  - **A0**, Apple alone. **D0**, Deckie alone, as shipped.
  - **C1, agreement only:** a key only when Deckie shows one and Apple names the same; otherwise the home note when
    both name the same one; otherwise not sure.
  - **C2, Deckie where it answers, Apple elsewhere.**
  - **C3, Apple unless Deckie is sure.**
  - **C4, the mode from the surer side:** Apple's key, but where both name the same home note and differ on major or
    minor, Deckie's mode if Deckie finds it at least twice as likely as Apple's mode on that note.
  - **C5, agreement first, then Deckie if sure, then the home note:** otherwise Apple's key, marked as unsure.
- **Right** means the home note and major or minor both match the label. **The comparison with Apple** is letter
  X5's, unchanged: on the clips where a rule shows a key, its share right minus Apple's on those same clips, with a
  paired bootstrap interval (10,000 draws, seed 20261204) and an exact sign test. **Better than Apple alone** means
  the difference is above zero and the whole interval is above zero.
- To remake the tables (Python 3 with numpy, from `mixer/keytrial`): `python kt_x18.py tables`.

## The tables

<!-- tables: written by kt_x18.py tables; begin -->

Clips: 2,709 (MTG 1,270, GiantSteps Key 603, GTZAN 836). Deckie is sure (its likeliest key at 0.8 or more) on 1,034 clips (38.2 percent). Intervals: paired bootstrap, 10,000 draws, seed 20261204; exact two-sided sign test.

### The check before the comparison

| D0 on the pooled set | Letter X9 | This run |
|---|---:|---:|
| clips where Deckie shows a key | 2,016 | 2,016 |
| Deckie right, percent | 72.8 | 72.8 |
| Apple right, percent | 74.3 | 74.3 |

The run reproduces letter X9's pooled row.

### Every rule, all three sets together (the main table)

"Rule minus Apple" is on the clips where the rule shows a key; for C2, C3 and C4 that is every clip. "Better than Apple alone": the difference above zero and its interval wholly above zero.

#### All three sets together

2,709 clips (major-labelled 840, minor-labelled 1,869).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 67.8 | 67.8 | 2,709 | 67.8 | | | | | | 9.6 | 9.6 | |
| D0, Deckie alone, as shipped | 74.4 | 8.3 | 72.8 | 54.2 | 2,016 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 | 10.0 | 9.6 | no |
| C1, agreement only | 58.1 | 12.2 | 82.7 | 48.0 | 1,573 | 82.7 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 6.9 | 6.9 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 66.7 | 66.7 | 2,709 | 67.8 | -1.1 | -2.5 to +0.2 | 166 | 196 | 0.127 | 9.9 | 9.6 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 68.5 | 68.5 | 2,709 | 67.8 | +0.7 | 0.0 to +1.4 | 63 | 44 | 0.081 | 9.3 | 9.6 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 68.1 | 68.1 | 2,709 | 67.8 | +0.3 | -0.5 to +1.1 | 65 | 57 | 0.526 | 9.3 | 9.6 | no |
| C5, agreement, then Deckie if sure, then home note | 89.2 | 10.8 | 70.2 | 62.6 | 2,416 | 69.5 | +0.8 | 0.0 to +1.7 | 63 | 44 | 0.081 | 6.7 | 7.0 | no |

**The ceiling:** on 76.7 percent of the clips at least one reader has the right key (Deckie's likeliest key, whatever its answer); 73.9 percent counting only the keys Deckie shows. Apple alone has 67.8.

**C5's keys marked as unsure** (Apple's key where the readers do not agree, Deckie is not sure and they do not share a home note): 723 clips (26.7 percent), right on 46.1 percent of them. Leaving them out, C5 shows a key on 62.5 percent of clips, right on 80.6 percent (Apple on the same clips 79.4).

**How often each rule changes Apple's key:** C2 on 443 clips; C3 on 120 clips; C4 on 138 clips; C5 on 120 clips.

### Split by the label's mode, all three sets together

#### Major-labelled clips

840 clips (major-labelled 840, minor-labelled 0).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 58.0 | 58.0 | 840 | 58.0 | | | | | | 17.3 | 17.3 | |
| D0, Deckie alone, as shipped | 77.1 | 5.8 | 71.6 | 55.2 | 648 | 63.4 | +8.2 | +4.8 to +11.4 | 91 | 38 | under 0.0001 | 13.6 | 17.9 | yes |
| C1, agreement only | 58.7 | 10.4 | 75.7 | 44.4 | 493 | 75.7 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 14.4 | 14.4 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 64.3 | 64.3 | 840 | 58.0 | +6.3 | +3.8 to +9.0 | 91 | 38 | under 0.0001 | 13.9 | 17.3 | yes |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 61.2 | 61.2 | 840 | 58.0 | +3.2 | +1.8 to +4.6 | 33 | 6 | under 0.0001 | 16.4 | 17.3 | yes |
| C4, the mode from the surer side | 100.0 | 0.0 | 61.0 | 61.0 | 840 | 58.0 | +3.0 | +1.5 to +4.5 | 33 | 8 | 0.0001 | 14.3 | 17.3 | yes |
| C5, agreement, then Deckie if sure, then home note | 91.1 | 8.9 | 64.4 | 58.7 | 765 | 60.9 | +3.5 | +2.0 to +5.1 | 33 | 6 | under 0.0001 | 12.2 | 13.1 | yes |

#### Minor-labelled clips

1,869 clips (major-labelled 0, minor-labelled 1,869).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 72.2 | 72.2 | 1,869 | 72.2 | | | | | | 6.1 | 6.1 | |
| D0, Deckie alone, as shipped | 73.2 | 9.4 | 73.3 | 53.7 | 1,368 | 79.4 | -6.1 | -8.3 to -3.9 | 75 | 158 | under 0.0001 | 8.3 | 5.6 | no |
| C1, agreement only | 57.8 | 13.1 | 85.9 | 49.7 | 1,080 | 85.9 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 3.5 | 3.5 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 67.8 | 67.8 | 1,869 | 72.2 | -4.4 | -6.0 to -2.8 | 75 | 158 | under 0.0001 | 8.0 | 6.1 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 71.8 | 71.8 | 1,869 | 72.2 | -0.4 | -1.3 to +0.4 | 30 | 38 | 0.396 | 6.0 | 6.1 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 71.3 | 71.3 | 1,869 | 72.2 | -0.9 | -1.9 to 0.0 | 32 | 49 | 0.075 | 7.0 | 6.1 | no |
| C5, agreement, then Deckie if sure, then home note | 88.3 | 11.7 | 72.9 | 64.4 | 1,651 | 73.4 | -0.5 | -1.5 to +0.5 | 30 | 38 | 0.396 | 4.1 | 4.2 | no |

### Each set alone

#### MTG

1,270 clips (major-labelled 386, minor-labelled 884).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 65.2 | 65.2 | 1,270 | 65.2 | | | | | | 11.2 | 11.2 | |
| D0, Deckie alone, as shipped | 73.1 | 9.8 | 69.9 | 51.1 | 928 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 | 14.0 | 12.0 | no |
| C1, agreement only | 53.6 | 16.1 | 81.4 | 43.6 | 681 | 81.4 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 9.3 | 9.3 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 64.3 | 64.3 | 1,270 | 65.2 | -0.9 | -3.1 to +1.2 | 95 | 107 | 0.439 | 12.7 | 11.2 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 66.3 | 66.3 | 1,270 | 65.2 | +1.1 | -0.1 to +2.3 | 34 | 20 | 0.076 | 11.1 | 11.2 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 64.9 | 64.9 | 1,270 | 65.2 | -0.3 | -1.7 to +1.0 | 36 | 40 | 0.731 | 11.5 | 11.2 | no |
| C5, agreement, then Deckie if sure, then home note | 85.4 | 14.6 | 67.8 | 58.0 | 1,085 | 66.5 | +1.3 | 0.0 to +2.7 | 34 | 20 | 0.076 | 8.1 | 8.2 | no |

Ceiling on MTG: 75.9 percent (Deckie's likeliest key), 72.7 (shown keys only).

#### GiantSteps Key

603 clips (major-labelled 93, minor-labelled 510).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 71.5 | 71.5 | 603 | 71.5 | | | | | | 4.5 | 4.5 | |
| D0, Deckie alone, as shipped | 80.1 | 5.1 | 73.1 | 58.5 | 483 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 | 4.8 | 3.9 | no |
| C1, agreement only | 67.8 | 5.8 | 81.4 | 55.2 | 409 | 81.4 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 3.7 | 3.7 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 68.0 | 68.0 | 603 | 71.5 | -3.5 | -6.0 to -1.0 | 20 | 41 | 0.0099 | 5.1 | 4.5 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 71.0 | 71.0 | 603 | 71.5 | -0.5 | -2.0 to +1.0 | 10 | 13 | 0.678 | 4.3 | 4.5 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 70.5 | 70.5 | 603 | 71.5 | -1.0 | -2.0 to 0.0 | 2 | 8 | 0.109 | 5.5 | 4.5 | no |
| C5, agreement, then Deckie if sure, then home note | 94.7 | 5.3 | 70.9 | 67.2 | 571 | 71.5 | -0.5 | -2.1 to +1.1 | 10 | 13 | 0.678 | 4.0 | 4.2 | no |

Ceiling on GiantSteps Key: 75.6 percent (Deckie's likeliest key), 74.8 (shown keys only).

#### GTZAN

836 clips (major-labelled 361, minor-labelled 475).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 69.1 | 69.1 | 836 | 69.1 | | | | | | 10.8 | 10.8 | |
| D0, Deckie alone, as shipped | 72.4 | 8.1 | 76.9 | 55.6 | 605 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 | 7.9 | 10.4 | no |
| C1, agreement only | 57.8 | 10.9 | 85.7 | 49.5 | 483 | 85.7 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 6.4 | 6.4 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 69.5 | 69.5 | 836 | 69.1 | +0.4 | -2.0 to +2.8 | 51 | 48 | 0.841 | 9.0 | 10.8 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 70.1 | 70.1 | 836 | 69.1 | +1.0 | -0.4 to +2.3 | 19 | 11 | 0.200 | 10.0 | 10.8 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 71.3 | 71.3 | 836 | 69.1 | +2.2 | +0.8 to +3.6 | 27 | 9 | 0.0039 | 8.6 | 10.8 | yes |
| C5, agreement, then Deckie if sure, then home note | 90.9 | 9.1 | 73.2 | 66.5 | 760 | 72.1 | +1.1 | -0.3 to +2.5 | 19 | 11 | 0.200 | 6.6 | 7.4 | no |

Ceiling on GTZAN: 78.8 percent (Deckie's likeliest key), 75.2 (shown keys only).

### Each set alone, by the label's mode (secondary)

#### MTG, major-labelled

386 clips (major-labelled 386, minor-labelled 0).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 41.5 | 41.5 | 386 | 41.5 | | | | | | 29.3 | 29.3 | |
| D0, Deckie alone, as shipped | 77.2 | 6.2 | 66.1 | 51.0 | 298 | 45.6 | +20.5 | +15.1 to +26.2 | 73 | 12 | under 0.0001 | 20.1 | 31.2 | yes |
| C1, agreement only | 51.6 | 15.0 | 62.3 | 32.1 | 199 | 62.3 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 26.1 | 26.1 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 57.3 | 57.3 | 386 | 41.5 | +15.8 | +11.4 to +20.5 | 73 | 12 | under 0.0001 | 20.7 | 29.3 | yes |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 47.7 | 47.7 | 386 | 41.5 | +6.2 | +3.9 to +8.8 | 25 | 1 | under 0.0001 | 27.5 | 29.3 | yes |
| C4, the mode from the surer side | 100.0 | 0.0 | 48.4 | 48.4 | 386 | 41.5 | +7.0 | +4.4 to +9.8 | 30 | 3 | under 0.0001 | 22.3 | 29.3 | yes |
| C5, agreement, then Deckie if sure, then home note | 87.0 | 13.0 | 53.0 | 46.1 | 336 | 45.8 | +7.1 | +4.5 to +10.1 | 25 | 1 | under 0.0001 | 19.6 | 21.7 | yes |

#### MTG, minor-labelled

884 clips (major-labelled 0, minor-labelled 884).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 75.6 | 75.6 | 884 | 75.6 | | | | | | 3.3 | 3.3 | |
| D0, Deckie alone, as shipped | 71.3 | 11.4 | 71.7 | 51.1 | 630 | 83.3 | -11.6 | -14.8 to -8.4 | 22 | 95 | under 0.0001 | 11.1 | 2.9 | no |
| C1, agreement only | 54.5 | 16.6 | 89.2 | 48.6 | 482 | 89.2 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 2.3 | 2.3 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 67.3 | 67.3 | 884 | 75.6 | -8.3 | -10.5 to -6.0 | 22 | 95 | under 0.0001 | 9.2 | 3.3 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 74.4 | 74.4 | 884 | 75.6 | -1.1 | -2.3 to 0.0 | 9 | 19 | 0.087 | 4.0 | 3.3 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 72.1 | 72.1 | 884 | 75.6 | -3.5 | -5.0 to -2.1 | 6 | 37 | under 0.0001 | 6.8 | 3.3 | no |
| C5, agreement, then Deckie if sure, then home note | 84.7 | 15.3 | 74.5 | 63.1 | 749 | 75.8 | -1.3 | -2.8 to 0.0 | 9 | 19 | 0.087 | 2.9 | 2.1 | no |

#### GiantSteps Key, major-labelled

93 clips (major-labelled 93, minor-labelled 0).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 37.6 | 37.6 | 93 | 37.6 | | | | | | 24.7 | 24.7 | |
| D0, Deckie alone, as shipped | 78.5 | 7.5 | 52.1 | 40.9 | 73 | 45.2 | +6.8 | -1.4 to +16.4 | 8 | 3 | 0.227 | 19.2 | 21.9 | no |
| C1, agreement only | 63.4 | 7.5 | 50.8 | 32.3 | 59 | 50.8 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 23.7 | 23.7 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 43.0 | 43.0 | 93 | 37.6 | +5.4 | -1.1 to +11.8 | 8 | 3 | 0.227 | 22.6 | 24.7 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 43.0 | 43.0 | 93 | 37.6 | +5.4 | +1.1 to +9.7 | 5 | 0 | 0.062 | 22.6 | 24.7 | yes |
| C4, the mode from the surer side | 100.0 | 0.0 | 39.8 | 39.8 | 93 | 37.6 | +2.2 | 0.0 to +5.4 | 2 | 0 | 0.500 | 22.6 | 24.7 | no |
| C5, agreement, then Deckie if sure, then home note | 94.6 | 5.4 | 44.3 | 41.9 | 88 | 38.6 | +5.7 | +1.1 to +11.4 | 5 | 0 | 0.062 | 21.6 | 23.9 | yes |

#### GiantSteps Key, minor-labelled

510 clips (major-labelled 0, minor-labelled 510).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 77.6 | 77.6 | 510 | 77.6 | | | | | | 0.8 | 0.8 | |
| D0, Deckie alone, as shipped | 80.4 | 4.7 | 76.8 | 61.8 | 410 | 83.2 | -6.3 | -9.8 to -2.9 | 12 | 38 | 0.0003 | 2.2 | 0.7 | no |
| C1, agreement only | 68.6 | 5.5 | 86.6 | 59.4 | 350 | 86.6 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 0.3 | 0.3 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 72.5 | 72.5 | 510 | 77.6 | -5.1 | -7.8 to -2.4 | 12 | 38 | 0.0003 | 2.0 | 0.8 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 76.1 | 76.1 | 510 | 77.6 | -1.6 | -3.3 to 0.0 | 5 | 13 | 0.096 | 1.0 | 0.8 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 76.1 | 76.1 | 510 | 77.6 | -1.6 | -2.7 to -0.6 | 0 | 8 | 0.0078 | 2.4 | 0.8 | no |
| C5, agreement, then Deckie if sure, then home note | 94.7 | 5.3 | 75.8 | 71.8 | 483 | 77.4 | -1.7 | -3.3 to 0.0 | 5 | 13 | 0.096 | 0.8 | 0.6 | no |

#### GTZAN, major-labelled

361 clips (major-labelled 361, minor-labelled 0).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 80.9 | 80.9 | 361 | 80.9 | | | | | | 2.5 | 2.5 | |
| D0, Deckie alone, as shipped | 76.7 | 5.0 | 82.7 | 63.4 | 277 | 87.4 | -4.7 | -8.7 to -0.7 | 10 | 23 | 0.035 | 5.1 | 2.5 | no |
| C1, agreement only | 65.1 | 6.1 | 93.2 | 60.7 | 235 | 93.2 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 2.1 | 2.1 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 77.3 | 77.3 | 361 | 80.9 | -3.6 | -6.6 to -0.6 | 10 | 23 | 0.035 | 4.4 | 2.5 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 80.3 | 80.3 | 361 | 80.9 | -0.6 | -2.2 to +0.8 | 3 | 5 | 0.727 | 3.0 | 2.5 | no |
| C4, the mode from the surer side | 100.0 | 0.0 | 79.8 | 79.8 | 361 | 80.9 | -1.1 | -2.5 to +0.3 | 1 | 5 | 0.219 | 3.6 | 2.5 | no |
| C5, agreement, then Deckie if sure, then home note | 94.5 | 5.5 | 80.9 | 76.5 | 341 | 81.5 | -0.6 | -2.3 to +1.2 | 3 | 5 | 0.727 | 2.3 | 1.8 | no |

#### GTZAN, minor-labelled

475 clips (major-labelled 0, minor-labelled 475).

| Rule | Shown, percent | Home note only, percent | Shown keys right, percent | All clips given a right key, percent | Clips shown | Apple right on those, percent | Rule minus Apple, points | 95 percent interval | Only rule right | Only Apple right | Sign test, p | Wrong mode per 100: rule | Apple | Better than Apple alone |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| A0, Apple alone | 100.0 | 0.0 | 60.2 | 60.2 | 475 | 60.2 | | | | | | 17.1 | 17.1 | |
| D0, Deckie alone, as shipped | 69.1 | 10.5 | 72.0 | 49.7 | 328 | 67.1 | +4.9 | 0.0 to +9.8 | 41 | 25 | 0.064 | 10.4 | 17.1 | no |
| C1, agreement only | 52.2 | 14.5 | 78.6 | 41.1 | 248 | 78.6 | 0.0 | 0.0 to 0.0 | 0 | 0 | 1.000 | 10.5 | 10.5 | no |
| C2, Deckie where it answers, Apple elsewhere | 100.0 | 0.0 | 63.6 | 63.6 | 475 | 60.2 | +3.4 | 0.0 to +6.7 | 41 | 25 | 0.064 | 12.4 | 17.1 | no |
| C3, Apple unless Deckie is sure | 100.0 | 0.0 | 62.3 | 62.3 | 475 | 60.2 | +2.1 | +0.2 to +4.0 | 16 | 6 | 0.052 | 15.4 | 17.1 | yes |
| C4, the mode from the surer side | 100.0 | 0.0 | 64.8 | 64.8 | 475 | 60.2 | +4.6 | +2.5 to +6.9 | 26 | 4 | under 0.0001 | 12.4 | 17.1 | yes |
| C5, agreement, then Deckie if sure, then home note | 88.2 | 11.8 | 66.8 | 58.9 | 419 | 64.4 | +2.4 | +0.2 to +4.5 | 16 | 6 | 0.052 | 10.0 | 11.9 | yes |

<!-- tables: end -->

## What can be said

1. **No rule clearly beats Apple alone over all the songs.** On the 2,709 songs together, none of the five ways of
   combining the readers has a difference above zero with its whole interval above zero. Two come within a hair:
   - **C3, Apple unless Deckie is sure**, is right on 68.5 percent of songs against Apple's 67.8: +0.7 points,
     interval -0.04 to +1.4 (sign test p = 0.08). It shows a key on every song, as Apple does, and changes Apple's
     key on 120 of them (4.4 percent); 63 of those changes make a wrong key right and 44 make a right key wrong.
   - **C5, agreement, then Deckie if sure, then the home note**, is +0.8 points on the 89.2 percent of songs where it
     shows a key (interval -0.04 to +1.7). Its keys are C3's keys; the difference is that on 10.8 percent of songs,
     where the two readers name the same home note but not the same key and Deckie is not sure, it shows the home
     note only. That costs songs shown and does not add right keys: 62.6 percent of all songs get a right key from
     C5, against 68.5 from C3.

   By the bar fixed beforehand, both are "not better", and with seven looks a result this close to the line is what
   chance alone often gives. They are leads, not findings.
2. **The gain, such as it is, is on major-key songs.** On the 840 major-labelled songs every rule that leans on
   Deckie beats Apple alone: C2 by 6.3 points, C3 by 3.2 (interval +1.8 to +4.6), C4 by 3.0, C5 by 3.5. On the 1,869
   minor-labelled songs none does: C3 is -0.4 (interval -1.3 to +0.4), C4 -0.9, and C2 is 4.4 points worse. This is
   the difference between the two readers that the rules were written around, so it is expected, not discovered.
   Because most dance music is labelled minor, the minor-key songs decide the total.
3. **Using Deckie wherever it answers (C2) is worse than Apple alone**, by 1.1 points over all songs (interval -2.5 to
   +0.2) and by 3.5 on GiantSteps (interval -6.0 to -1.0). Deckie's ordinary answers (probability 0.5 to 0.8) are
   not good enough to override Apple; only its very sure ones help.
4. **Agreement only (C1) is the most trustworthy and the least useful.** When both readers name the same key it is
   right 82.7 percent of the time, and wrong-mode errors fall to 6.9 per 100 shown keys from Apple's 9.6. But it
   shows a key on only 58.1 percent of songs, so only 48.0 percent of songs get a right key, against 67.8 from Apple
   alone. By construction it can never disagree with Apple on the songs it shows, so its paired difference is zero;
   what it offers is a "both readers agree" mark, not more right keys.
5. **The mode from the surer side (C4)** is +0.3 over all songs (interval -0.5 to +1.1): it helps on major-key songs
   (+3.0) and hurts on minor-key ones (-0.9). On GTZAN alone it is better than Apple (+2.2 points, interval +0.8 to
   +3.6), but on MTG it is level (-0.3) and on GiantSteps slightly behind (-1.0); one set out of three, among many
   looks, is not a finding.
6. **The harmful error** (the right home note with the wrong major or minor) is no worse under any rule that leans on
   Apple: 9.3 per 100 keys for C3 and C4 against Apple's 9.6 on the same songs, and 6.7 against 7.0 for C5. C2 makes
   slightly more (9.9 against 9.6).
7. **The ceiling** shows how much room there is: on 76.7 percent of songs at least one reader has the right key
   (73.9 counting only the keys Deckie shows), against 67.8 for Apple alone. The best rule recovers 0.7 of those 8.9
   points. The rest cannot be had without a better way of telling which reader is right on a given song.
8. **Which is simplest.** C3 is one comparison with one number: show Apple's key, unless Deckie's own key is at
   least 80 percent likely, then show Deckie's. It is also the rule with the most right keys over all songs, it never
   shows fewer keys than Apple, and it changes Apple's answer on only about one song in 23. If either combination is
   worth confirming, it is this one, on songs neither reader has been compared on.

## What I could not verify

- **Whether C3's lead is real.** It sits just at the line on songs the rule was written with knowledge of. Only a
  set of songs not used in letters X5, X6 and X9 can tell; none has been read by both readers yet.
- **The 0.8 and the "twice as likely".** Both were fixed beforehand and not tuned, so other values were not tried;
  whether another value would do better is not known, and trying values here would be tuning on the test songs.
- **Apple on a real device.** Every Apple key comes from the iPad simulator (iOS 27.2); whether a real iPad or Mac
  gives the same keys is not checked here, as in letter X6.
- **The labels** are the data sets' own; nothing here checks them by ear. GTZAN's blues labels in particular mix
  major and minor thirds (letter X9), which bears on GTZAN's minor-labelled rows.
- **Independence.** The bootstrap treats songs as independent. GiantSteps and MTG share some artists, and GTZAN has
  some repeated clips (letter X9).
- **What a DJ would see.** A key "marked as unsure" (C5) or a home note only (C1, C5) is counted here as a figure;
  whether a DJ would find those marks useful in the app is a design question this sheet cannot answer.
