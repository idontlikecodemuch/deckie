# Key trial X7: five trainings averaged, against Apple on the same songs

EVALUATION ONLY. Nothing that ships changed. No model file, audio or trained number is in the repository. The sheets
`x7_clips_mtg.tsv`, `x7_clips_gsplus.tsv`, `x7_clips_gs.tsv` and `x7_clips_gtzan.tsv` hold clip ids, labels, and
E5's and E5s's 24 probabilities for each clip.

**The answer.** No. Averaging five trainings, and reading each song at twelve pitch shifts, does not make Deckie's
shown keys right more often than Apple's. The named candidate, E5s, is level with Apple over the 2,080 clips it shows
across MTG, GiantSteps Key and GTZAN: 73.1 percent right against 74.3, a difference of -1.2 points (95 percent
interval -3.1 to +0.6). It is neither "ahead" nor "not behind and safer", because it gets the mode wrong a little more
often than Apple (10.2 against 9.4 per 100 shown).

## What changed after the brief, and when (Dec 4, 2026)

1. **Step 1's rule was revised after its numbers were seen, by the session that wrote the brief** (the rule was
   that session's, and it judged it too strict; the owner was told the same day). No figure against Apple had been
   computed at that point.
   - The first rule, which stays recorded and FAILED: one retraining (R0) within a point of the shipped reader on all
     three MTG figures. R0 was +1.47 on shown keys right and -1.05 on the share shown.
   - The revised rule, which passed: the published file read here reproduces the shipped figures within 0.2, and R0 is
     within a point on every song given a key.
   - The reason: step 1 was there to confirm the set-up. The published file reproduces the shipped figures exactly.
     The two figures that missed move with the 0.5 threshold, and with one training's luck.
2. **The pooled measure was added and made the main one, and E5s was named the candidate.** Both happened before any
   reader here was scored against Apple. Apple had by then read GiantSteps Key and GTZAN (letter X9).
   - E5s was named because it is the brief's whole proposal: both changes, and nothing else.
   - MTG alone is still reported, with the verdicts first fixed for it.

All three are written at the top of `kt_x7.py`, and were committed before the readings were made: commits "record
the revised step-1 rule" and "add the pooled measure".

## The checks before the figures

- **The data matches X4's.** Every file's checksum matched, and X4's lists of usable clips were rebuilt byte for byte.
  The training mix was 2,941 recordings plus 188 for validation, 52.4 percent minor, the same for every seed.
- **The shipped file reads here as it does in Swift.** The published file, read in Python here, gives the shipped
  figures to within 0.04.
  - It matches the Swift reader's likeliest key and shown-or-not on 1,269 of 1,270 MTG clips, 604 of 604 GiantSteps
    Key clips and 836 of 836 GTZAN clips.
  - Its pooled figures, 72.8 against Apple's 74.3 on 2,016 clips, are exactly letter X9's.

<!-- tables: written by kt_x7.py tables; begin -->

### Step 1: the set-up checked against the shipped reader (MTG, 1,270 clips)

| | Letter X4 (shipped) | S read here | S minus X4 | R0, retrained | R0 minus X4 | First rule: R0 within 1.0 | Revised rule |
|---|---:|---:|---:|---:|---:|---|---|
| every song given a key: exact | 60.9 | 60.94 | +0.04 | 60.71 | -0.19 | yes | S within 0.2: yes; R0 within 1.0: yes |
| shown keys right | 69.9 | 69.94 | +0.04 | 71.37 | +1.47 | NO | S within 0.2: yes |
| a key shown, percent of songs | 73.1 | 73.07 | -0.03 | 72.05 | -1.05 | NO | S within 0.2: yes |

S read here in Python gives the same likeliest key and the same shown-or-not as the Swift reader's run of letter X5 (x5_same_songs.tsv) on 1,269 of 1,270 clips. The first rule FAILS; the revised rule (Dec 4, 2026) passes.

Temperatures, fitted on the 188 validation recordings only: S 1.352; R0 1.352; M1 1.308; M2 1.308; M3 1.398; M4 1.398; M5 1.265; E5 1.223; E5s 1.223.

### The main measure: the keys each reader shows, against Apple's keys on the same MTG clips

| Reader | Key shown, percent of clips | Clips shown | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p | Wrong mode per 100 shown: Deckie | Apple | Every clip given a key, exact | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| S, the shipped file | 73.1 | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 | 14.0 | 12.0 | 60.9 | neither |
| R0, the shipped recipe retrained (original seed) | 72.0 | 915 | 71.4 | 72.2 | -0.9 | -4.0 to +2.3 | 106 | 114 | 0.637 | 13.8 | 11.8 | 60.7 | neither |
| M1, seed 1 alone | 72.2 | 917 | 68.7 | 72.1 | -3.4 | -6.5 to -0.2 | 98 | 129 | 0.046 | 16.0 | 12.2 | 59.1 | neither |
| M2, seed 2 alone | 72.6 | 922 | 69.0 | 72.6 | -3.6 | -6.8 to -0.3 | 98 | 131 | 0.034 | 15.3 | 11.1 | 59.5 | neither |
| M3, seed 3 alone | 71.7 | 911 | 72.1 | 73.2 | -1.1 | -4.1 to +1.9 | 93 | 103 | 0.520 | 12.6 | 11.0 | 61.4 | neither |
| M4, seed 4 alone | 70.1 | 890 | 69.3 | 72.9 | -3.6 | -7.0 to -0.2 | 100 | 132 | 0.042 | 15.3 | 11.6 | 58.3 | neither |
| M5, seed 5 alone | 72.3 | 918 | 72.1 | 71.9 | +0.2 | -2.9 to +3.4 | 111 | 109 | 0.946 | 12.3 | 11.2 | 61.5 | neither |
| E5, the five averaged | 74.1 | 941 | 70.6 | 72.6 | -2.0 | -5.0 to +1.0 | 99 | 118 | 0.222 | 13.8 | 11.1 | 61.2 | neither |
| E5s, the five averaged, twelve pitch shifts | 75.6 | 960 | 71.6 | 72.4 | -0.8 | -3.9 to +2.3 | 107 | 115 | 0.639 | 13.8 | 11.2 | 61.3 | neither |
| E5 + R1 | 64.8 | 823 | 73.1 | 73.5 | -0.4 | -3.4 to +2.7 | 81 | 84 | 0.876 | 9.7 | 8.6 | 61.2 | neither |
| E5s + R1 | 65.8 | 836 | 73.2 | 73.3 | -0.1 | -3.2 to +3.0 | 89 | 90 | 1.000 | 10.5 | 8.6 | 61.3 | neither |
| M1 + R1 | 64.3 | 817 | 71.1 | 71.6 | -0.5 | -3.8 to +2.7 | 89 | 93 | 0.824 | 12.2 | 11.1 | 59.1 | neither |
| M2 + R1 | 64.7 | 822 | 71.5 | 72.5 | -1.0 | -4.1 to +2.2 | 84 | 92 | 0.598 | 11.2 | 9.6 | 59.5 | neither |
| M3 + R1 | 64.7 | 822 | 73.6 | 73.1 | +0.5 | -2.6 to +3.5 | 82 | 78 | 0.813 | 10.0 | 10.0 | 61.4 | neither |
| M4 + R1 | 61.7 | 784 | 70.9 | 73.0 | -2.0 | -5.4 to +1.3 | 84 | 100 | 0.269 | 12.2 | 9.8 | 58.3 | neither |
| M5 + R1 | 63.7 | 809 | 73.5 | 72.6 | +1.0 | -2.2 to +4.2 | 92 | 84 | 0.598 | 9.8 | 9.1 | 61.5 | neither |

Ahead: the difference above zero and its interval clear of zero. Not behind and safer: the difference not below -1.3 and fewer wrong-mode keys per 100 shown than Apple on the same clips. The floor: a key shown on at least 55 percent of clips. Every row's interval comes from the same 10,000 draws' seed (kt_x5.py).

### The pooled measure: MTG, GiantSteps Key and GTZAN together (the main measure; added Dec 4, 2026, before any reader was scored against Apple)

Clips Apple has read: MTG 1,270, GiantSteps Key 603, GTZAN 836. S read here agrees with the Swift reader's sheets of letter X9 on the likeliest key and shown-or-not on 604 of 604 GiantSteps Key clips and 836 of 836 GTZAN clips. S here, pooled: 72.8 percent right against Apple's 74.3 on 2,016 shown clips (letter X9, the Swift reader: 72.8 against 74.3 on 2,016). The named candidate is E5s.

| Reader | Key shown, percent of clips | Clips shown | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p | Wrong mode per 100 shown: Deckie | Apple | Major-labelled: minus Apple (interval) | Minor-labelled: minus Apple (interval) | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| S, the shipped file | 74.4 | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 | 10.0 | 9.6 | +8.2 (+4.9 to +11.6) | -6.1 (-8.2 to -3.9) | neither |
| R0, the shipped recipe retrained (original seed) | 74.0 | 2,006 | 73.2 | 74.7 | -1.4 | -3.3 to +0.5 | 179 | 208 | 0.155 | 10.1 | 9.4 | +10.5 (+6.9 to +14.1) | -7.0 (-9.2 to -4.8) | neither |
| M1, seed 1 alone | 75.1 | 2,034 | 71.4 | 74.1 | -2.7 | -4.7 to -0.8 | 179 | 234 | 0.0078 | 11.2 | 10.0 | +8.1 (+4.6 to +11.6) | -7.8 (-10.1 to -5.6) | neither |
| M2, seed 2 alone | 74.1 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 | 10.5 | 9.1 | +8.0 (+4.4 to +11.6) | -7.7 (-9.9 to -5.5) | neither |
| M3, seed 3 alone | 73.4 | 1,989 | 73.6 | 75.0 | -1.4 | -3.3 to +0.4 | 163 | 191 | 0.151 | 9.3 | 8.9 | +7.8 (+4.3 to +11.4) | -5.7 (-7.8 to -3.5) | neither |
| M4, seed 4 alone | 72.7 | 1,969 | 71.9 | 74.8 | -2.9 | -4.9 to -1.0 | 167 | 225 | 0.0039 | 11.2 | 9.2 | +9.2 (+5.7 to +12.9) | -8.7 (-10.9 to -6.3) | neither |
| M5, seed 5 alone | 73.9 | 2,002 | 73.3 | 74.2 | -0.9 | -2.8 to +1.0 | 183 | 201 | 0.386 | 9.4 | 9.2 | +10.0 (+6.4 to +13.6) | -6.0 (-8.2 to -3.8) | neither |
| E5, the five averaged | 75.8 | 2,053 | 72.7 | 74.5 | -1.8 | -3.7 to +0.1 | 174 | 211 | 0.066 | 10.1 | 9.2 | +7.9 (+4.4 to +11.4) | -6.4 (-8.5 to -4.2) | neither |
| **E5s, the five averaged, twelve pitch shifts** (the named candidate) | 76.8 | 2,080 | 73.1 | 74.3 | -1.2 | -3.1 to +0.6 | 180 | 206 | 0.203 | 10.2 | 9.4 | +9.8 (+6.2 to +13.3) | -6.3 (-8.4 to -4.2) | neither |
| E5 + R1 | 69.6 | 1,886 | 74.5 | 75.5 | -1.0 | -2.8 to +0.8 | 148 | 166 | 0.337 | 7.3 | 7.4 | +6.9 (+3.6 to +10.5) | -4.7 (-6.8 to -2.5) | not behind and safer |
| E5s + R1 | 70.5 | 1,910 | 74.4 | 75.2 | -0.8 | -2.7 to +1.0 | 156 | 171 | 0.439 | 8.0 | 7.6 | +8.4 (+4.9 to +11.8) | -5.1 (-7.3 to -2.9) | neither |
| M1 + R1 | 69.9 | 1,893 | 73.2 | 74.4 | -1.3 | -3.2 to +0.6 | 166 | 190 | 0.223 | 8.8 | 9.0 | +7.7 (+4.0 to +11.2) | -5.7 (-8.0 to -3.4) | not behind and safer |
| M2 + R1 | 68.9 | 1,867 | 73.8 | 75.2 | -1.4 | -3.4 to +0.4 | 151 | 178 | 0.152 | 8.0 | 8.1 | +6.6 (+3.0 to +10.3) | -5.3 (-7.4 to -3.1) | neither |
| M3 + R1 | 68.8 | 1,864 | 74.5 | 75.2 | -0.7 | -2.5 to +1.2 | 147 | 160 | 0.493 | 7.5 | 8.1 | +7.0 (+3.5 to +10.6) | -4.3 (-6.5 to -2.2) | not behind and safer |
| M4 + R1 | 67.0 | 1,816 | 73.3 | 75.6 | -2.2 | -4.1 to -0.3 | 144 | 184 | 0.031 | 9.0 | 7.8 | +7.8 (+4.2 to +11.3) | -7.0 (-9.2 to -4.7) | neither |
| M5 + R1 | 68.2 | 1,848 | 74.5 | 74.9 | -0.4 | -2.4 to +1.5 | 158 | 166 | 0.697 | 7.5 | 7.8 | +8.2 (+4.7 to +11.9) | -4.6 (-6.8 to -2.3) | not behind and safer |

The five single trainings at the 0.5 threshold, pooled Deckie minus Apple: -2.7, -2.7, -1.4, -2.9, -0.9 (spread 2.0, standard deviation 0.9); E5: -1.8, E5s: -1.2.

The five single trainings + R1, pooled Deckie minus Apple: -1.3, -1.4, -0.7, -2.2, -0.4 (spread 1.8, standard deviation 0.7); E5 + R1: -1.0, E5s + R1: -0.8.

Each set alone (Deckie minus Apple on the clips the reader shows, points; its interval):

| Reader | MTG | GiantSteps Key | GTZAN |
|---|---:|---:|---:|
| S, the shipped file | -1.3 (-4.3 to +1.7), 928 shown | -4.3 (-7.5 to -1.2), 483 shown | +0.5 (-2.8 to +3.6), 605 shown |
| R0, the shipped recipe retrained (original seed) | -0.9 (-4.0 to +2.3), 915 shown | -5.6 (-8.9 to -2.3), 482 shown | +1.0 (-2.3 to +4.3), 609 shown |
| M1, seed 1 alone | -3.4 (-6.5 to -0.2), 917 shown | -5.8 (-9.2 to -2.5), 480 shown | +0.6 (-2.7 to +3.9), 637 shown |
| M2, seed 2 alone | -3.6 (-6.8 to -0.3), 922 shown | -4.4 (-7.4 to -1.3), 474 shown | 0.0 (-3.3 to +3.3), 612 shown |
| M3, seed 3 alone | -1.1 (-4.1 to +1.9), 911 shown | -4.5 (-7.6 to -1.3), 471 shown | +0.5 (-2.6 to +3.6), 607 shown |
| M4, seed 4 alone | -3.6 (-7.0 to -0.2), 890 shown | -5.6 (-9.0 to -2.5), 480 shown | +0.2 (-3.0 to +3.3), 599 shown |
| M5, seed 5 alone | +0.2 (-2.9 to +3.4), 918 shown | -5.4 (-8.7 to -2.1), 485 shown | +1.0 (-2.2 to +4.2), 599 shown |
| E5, the five averaged | -2.0 (-5.0 to +1.0), 941 shown | -5.0 (-8.1 to -1.9), 482 shown | +1.0 (-2.2 to +4.3), 630 shown |
| E5s, the five averaged, twelve pitch shifts | -0.8 (-3.9 to +2.3), 960 shown | -4.7 (-7.8 to -1.4), 490 shown | +0.8 (-2.2 to +3.8), 630 shown |
| E5 + R1 | -0.4 (-3.4 to +2.7), 823 shown | -3.7 (-6.9 to -0.6), 462 shown | +0.3 (-2.8 to +3.5), 601 shown |
| E5s + R1 | -0.1 (-3.2 to +3.0), 836 shown | -3.6 (-6.9 to -0.4), 467 shown | +0.5 (-2.5 to +3.5), 607 shown |
| M1 + R1 | -0.5 (-3.8 to +2.7), 817 shown | -5.2 (-8.7 to -2.0), 459 shown | +0.6 (-2.6 to +3.9), 617 shown |
| M2 + R1 | -1.0 (-4.1 to +2.2), 822 shown | -3.6 (-6.7 to -0.4), 449 shown | -0.5 (-3.9 to +2.9), 596 shown |
| M3 + R1 | +0.5 (-2.6 to +3.5), 822 shown | -4.0 (-7.1 to -0.7), 452 shown | +0.2 (-3.1 to +3.2), 590 shown |
| M4 + R1 | -2.0 (-5.4 to +1.3), 784 shown | -5.2 (-8.5 to -2.0), 460 shown | 0.0 (-3.1 to +3.1), 572 shown |
| M5 + R1 | +1.0 (-2.2 to +4.2), 809 shown | -4.5 (-7.7 to -1.3), 465 shown | +0.9 (-2.3 to +4.0), 574 shown |

### How much one training wobbles: each seed alone on every measure, with the 0.5 threshold

| Measure | M1 | M2 | M3 | M4 | M5 | Lowest | Highest | Spread | Standard deviation | E5 | E5s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG: key shown, percent of clips | 72.2 | 72.6 | 71.7 | 70.1 | 72.3 | 70.1 | 72.6 | 2.5 | 1.0 | 74.1 | 75.6 |
| MTG: shown keys right | 68.7 | 69.0 | 72.1 | 69.3 | 72.1 | 68.7 | 72.1 | 3.4 | 1.7 | 70.6 | 71.6 |
| MTG: Apple right on the same clips | 72.1 | 72.6 | 73.2 | 72.9 | 71.9 | 71.9 | 73.2 | 1.3 | 0.6 | 72.6 | 72.4 |
| MTG: Deckie minus Apple, points | -3.4 | -3.6 | -1.1 | -3.6 | 0.2 | -3.6 | 0.2 | 3.8 | 1.8 | -2.0 | -0.8 |
| MTG: interval, low end | -6.5 | -6.8 | -4.1 | -7.0 | -2.9 | -7.0 | -2.9 | 4.0 | 1.8 | -5.0 | -3.9 |
| MTG: interval, high end | -0.2 | -0.3 | 1.9 | -0.2 | 3.4 | -0.3 | 3.4 | 3.7 | 1.7 | 1.0 | 2.3 |
| MTG: wrong mode per 100 shown, Deckie | 16.0 | 15.3 | 12.6 | 15.3 | 12.3 | 12.3 | 16.0 | 3.7 | 1.7 | 13.8 | 13.8 |
| MTG: wrong mode per 100 shown, Apple | 12.2 | 11.1 | 11.0 | 11.6 | 11.2 | 11.0 | 12.2 | 1.2 | 0.5 | 11.1 | 11.2 |
| MTG: Deckie minus Apple, major-labelled | 22.0 | 21.3 | 21.0 | 23.4 | 25.2 | 21.0 | 25.2 | 4.2 | 1.7 | 20.8 | 23.8 |
| MTG: Deckie minus Apple, minor-labelled | -15.4 | -15.1 | -11.2 | -16.4 | -11.3 | -16.4 | -11.2 | 5.2 | 2.4 | -12.6 | -11.9 |
| MTG: every clip given a key, exact | 59.1 | 59.5 | 61.4 | 58.3 | 61.5 | 58.3 | 61.5 | 3.1 | 1.4 | 61.2 | 61.3 |
| MTG: stated confidence minus measured rate | 7.7 | 6.6 | 4.1 | 6.0 | 4.0 | 4.0 | 7.7 | 3.7 | 1.6 | 5.6 | 4.9 |
| Pooled: key shown, percent | 75.1 | 74.1 | 73.4 | 72.7 | 73.9 | 72.7 | 75.1 | 2.4 | 0.9 | 75.8 | 76.8 |
| Pooled: shown keys right | 71.4 | 72.0 | 73.6 | 71.9 | 73.3 | 71.4 | 73.6 | 2.1 | 0.9 | 72.7 | 73.1 |
| Pooled: Deckie minus Apple, points | -2.7 | -2.7 | -1.4 | -2.9 | -0.9 | -2.9 | -0.9 | 2.0 | 0.9 | -1.8 | -1.2 |
| Pooled: Deckie minus Apple, major-labelled | 8.1 | 8.0 | 7.8 | 9.2 | 10.0 | 7.8 | 10.0 | 2.2 | 1.0 | 7.9 | 9.8 |
| Pooled: Deckie minus Apple, minor-labelled | -7.8 | -7.7 | -5.7 | -8.7 | -6.0 | -8.7 | -5.7 | 3.0 | 1.3 | -6.4 | -6.3 |
| GiantSteps+: key shown, percent | 82.9 | 81.4 | 82.7 | 82.9 | 82.7 | 81.4 | 82.9 | 1.5 | 0.6 | 83.1 | 84.0 |
| GiantSteps+: shown keys right | 87.6 | 89.5 | 88.1 | 87.4 | 89.1 | 87.4 | 89.5 | 2.1 | 0.9 | 89.2 | 88.5 |
| GiantSteps+: every clip, exact | 78.4 | 79.1 | 81.0 | 78.4 | 79.7 | 78.4 | 81.0 | 2.6 | 1.1 | 80.6 | 80.8 |
| GiantSteps Key: key shown, percent | 79.5 | 78.5 | 78.0 | 79.5 | 80.3 | 78.0 | 80.3 | 2.3 | 0.9 | 79.8 | 81.1 |
| GiantSteps Key: shown keys right | 70.6 | 73.2 | 72.0 | 71.0 | 70.7 | 70.6 | 73.2 | 2.6 | 1.1 | 72.0 | 72.0 |
| GiantSteps Key: every clip, exact | 62.1 | 63.9 | 64.7 | 62.6 | 62.3 | 62.1 | 64.7 | 2.6 | 1.2 | 63.7 | 64.2 |

### How much one training wobbles: each seed alone on every measure, with rule R1

| Measure | M1 | M2 | M3 | M4 | M5 | Lowest | Highest | Spread | Standard deviation | E5 | E5s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG: key shown, percent of clips | 64.3 | 64.7 | 64.7 | 61.7 | 63.7 | 61.7 | 64.7 | 3.0 | 1.3 | 64.8 | 65.8 |
| MTG: shown keys right | 71.1 | 71.5 | 73.6 | 70.9 | 73.5 | 70.9 | 73.6 | 2.7 | 1.3 | 73.1 | 73.2 |
| MTG: Apple right on the same clips | 71.6 | 72.5 | 73.1 | 73.0 | 72.6 | 71.6 | 73.1 | 1.5 | 0.6 | 73.5 | 73.3 |
| MTG: Deckie minus Apple, points | -0.5 | -1.0 | 0.5 | -2.0 | 1.0 | -2.0 | 1.0 | 3.0 | 1.2 | -0.4 | -0.1 |
| MTG: interval, low end | -3.8 | -4.1 | -2.6 | -5.4 | -2.2 | -5.4 | -2.2 | 3.1 | 1.3 | -3.4 | -3.2 |
| MTG: interval, high end | 2.7 | 2.2 | 3.5 | 1.3 | 4.2 | 1.3 | 4.2 | 2.9 | 1.1 | 2.7 | 3.0 |
| MTG: wrong mode per 100 shown, Deckie | 12.2 | 11.2 | 10.0 | 12.2 | 9.8 | 9.8 | 12.2 | 2.5 | 1.2 | 9.7 | 10.5 |
| MTG: wrong mode per 100 shown, Apple | 11.1 | 9.6 | 10.0 | 9.8 | 9.1 | 9.1 | 11.1 | 2.0 | 0.7 | 8.6 | 8.6 |
| MTG: Deckie minus Apple, major-labelled | 21.8 | 19.3 | 19.8 | 20.7 | 21.8 | 19.3 | 21.8 | 2.5 | 1.1 | 19.0 | 21.3 |
| MTG: Deckie minus Apple, minor-labelled | -11.5 | -10.6 | -8.6 | -13.1 | -9.0 | -13.1 | -8.6 | 4.5 | 1.9 | -9.5 | -9.9 |
| MTG: every clip given a key, exact | 59.1 | 59.5 | 61.4 | 58.3 | 61.5 | 58.3 | 61.5 | 3.1 | 1.4 | 61.2 | 61.3 |
| MTG: stated confidence minus measured rate | 7.7 | 6.3 | 4.8 | 6.9 | 5.1 | 4.8 | 7.7 | 2.9 | 1.2 | 5.9 | 6.2 |
| Pooled: key shown, percent | 69.9 | 68.9 | 68.8 | 67.0 | 68.2 | 67.0 | 69.9 | 2.8 | 1.0 | 69.6 | 70.5 |
| Pooled: shown keys right | 73.2 | 73.8 | 74.5 | 73.3 | 74.5 | 73.2 | 74.5 | 1.4 | 0.6 | 74.5 | 74.4 |
| Pooled: Deckie minus Apple, points | -1.3 | -1.4 | -0.7 | -2.2 | -0.4 | -2.2 | -0.4 | 1.8 | 0.7 | -1.0 | -0.8 |
| Pooled: Deckie minus Apple, major-labelled | 7.7 | 6.6 | 7.0 | 7.8 | 8.2 | 6.6 | 8.2 | 1.6 | 0.6 | 6.9 | 8.4 |
| Pooled: Deckie minus Apple, minor-labelled | -5.7 | -5.3 | -4.3 | -7.0 | -4.6 | -7.0 | -4.3 | 2.7 | 1.1 | -4.7 | -5.1 |
| GiantSteps+: key shown, percent | 79.9 | 78.6 | 79.5 | 79.5 | 79.7 | 78.6 | 79.9 | 1.3 | 0.5 | 80.6 | 80.6 |
| GiantSteps+: shown keys right | 88.5 | 90.2 | 89.0 | 88.7 | 90.1 | 88.5 | 90.2 | 1.7 | 0.8 | 89.9 | 89.9 |
| GiantSteps+: every clip, exact | 78.4 | 79.1 | 81.0 | 78.4 | 79.7 | 78.4 | 81.0 | 2.6 | 1.1 | 80.6 | 80.8 |
| GiantSteps Key: key shown, percent | 76.0 | 74.3 | 74.8 | 76.2 | 77.0 | 74.3 | 77.0 | 2.6 | 1.1 | 76.5 | 77.3 |
| GiantSteps Key: shown keys right | 71.9 | 74.4 | 72.1 | 71.7 | 71.6 | 71.6 | 74.4 | 2.8 | 1.2 | 73.2 | 73.2 |
| GiantSteps Key: every clip, exact | 62.1 | 63.9 | 64.7 | 62.6 | 62.3 | 62.1 | 64.7 | 2.6 | 1.2 | 63.7 | 64.2 |

A single training's lead or lag over Apple is to be read against the spread of the five: a difference inside that spread may be the luck of one training.

### By the label's mode (MTG, the clips each reader shows)

| Reader | Labelled | Clips shown | Shown, percent of that mode's clips | Deckie right | Apple right | Deckie minus Apple | 95 percent interval | Sign test, p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S, the shipped file | major | 298 | 77.2 | 66.1 | 45.6 | +20.5 | +15.1 to +26.2 | under 0.0001 |
| S, the shipped file | minor | 630 | 71.3 | 71.7 | 83.3 | -11.6 | -14.8 to -8.4 | under 0.0001 |
| R0, the shipped recipe retrained (original seed) | major | 292 | 75.6 | 71.2 | 46.6 | +24.7 | +18.5 to +30.5 | under 0.0001 |
| R0, the shipped recipe retrained (original seed) | minor | 623 | 70.5 | 71.4 | 84.3 | -12.8 | -16.2 to -9.6 | under 0.0001 |
| E5, the five averaged | major | 298 | 77.2 | 67.8 | 47.0 | +20.8 | +14.8 to +26.5 | under 0.0001 |
| E5, the five averaged | minor | 643 | 72.7 | 71.9 | 84.4 | -12.6 | -15.9 to -9.5 | under 0.0001 |
| E5s, the five averaged, twelve pitch shifts | major | 298 | 77.2 | 69.8 | 46.0 | +23.8 | +18.1 to +29.9 | under 0.0001 |
| E5s, the five averaged, twelve pitch shifts | minor | 662 | 74.9 | 72.4 | 84.3 | -11.9 | -15.3 to -8.8 | under 0.0001 |
| E5 + R1 | major | 263 | 68.1 | 70.7 | 51.7 | +19.0 | +13.3 to +25.1 | under 0.0001 |
| E5 + R1 | minor | 560 | 63.3 | 74.3 | 83.8 | -9.5 | -12.7 to -6.2 | under 0.0001 |
| E5s + R1 | major | 263 | 68.1 | 72.6 | 51.3 | +21.3 | +15.2 to +27.4 | under 0.0001 |
| E5s + R1 | minor | 573 | 64.8 | 73.5 | 83.4 | -9.9 | -13.4 to -6.6 | under 0.0001 |

### Stated confidence against the measured rate (the shown keys)

| Reader | MTG: stated | measured | GiantSteps+: stated | measured | GiantSteps Key: stated | measured |
|---|---:|---:|---:|---:|---:|---:|
| S, the shipped file | 76.2 | 69.9 | 82.1 | 89.3 | 81.5 | 73.1 |
| R0, the shipped recipe retrained (original seed) | 75.6 | 71.4 | 82.1 | 88.7 | 80.8 | 72.0 |
| E5, the five averaged | 76.2 | 70.6 | 83.8 | 89.2 | 82.8 | 72.0 |
| E5s, the five averaged, twelve pitch shifts | 76.5 | 71.6 | 84.0 | 88.5 | 82.7 | 72.0 |
| E5 + R1 | 79.0 | 73.1 | 84.7 | 89.9 | 83.9 | 73.2 |
| E5s + R1 | 79.4 | 73.2 | 85.1 | 89.9 | 84.0 | 73.2 |

### Without Apple: letter X4's replacement rule against S

At S's share of songs shown on each set, the reader's most confident songs; S's shown keys right beside them. Replaces S: better on MTG and on one other set, and not more than a point worse on the third.

| Reader | MTG: S shows | S right | reader right | GiantSteps+: S shows | S right | reader right | GiantSteps Key: S shows | S right | reader right | Replaces S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R0, the shipped recipe retrained (original seed) | 73.1 | 69.9 | 71.1 | 83.8 | 89.3 | 88.0 | 80.0 | 73.1 | 71.8 | no |
| M1, seed 1 alone | 73.1 | 69.9 | 68.2 | 83.8 | 89.3 | 86.7 | 80.0 | 73.1 | 70.4 | no |
| M2, seed 2 alone | 73.1 | 69.9 | 69.0 | 83.8 | 89.3 | 88.5 | 80.0 | 73.1 | 72.7 | no |
| M3, seed 3 alone | 73.1 | 69.9 | 71.3 | 83.8 | 89.3 | 88.3 | 80.0 | 73.1 | 72.0 | no |
| M4, seed 4 alone | 73.1 | 69.9 | 68.1 | 83.8 | 89.3 | 87.0 | 80.0 | 73.1 | 70.8 | no |
| M5, seed 5 alone | 73.1 | 69.9 | 71.9 | 83.8 | 89.3 | 88.3 | 80.0 | 73.1 | 71.0 | no |
| E5, the five averaged | 73.1 | 69.9 | 71.2 | 83.8 | 89.3 | 88.5 | 80.0 | 73.1 | 71.8 | no |
| E5s, the five averaged, twelve pitch shifts | 73.1 | 69.9 | 72.3 | 83.8 | 89.3 | 88.5 | 80.0 | 73.1 | 71.8 | no |
| E5 + R1 | 73.1 | 69.9 | 73.1 (shows 64.8) | 83.8 | 89.3 | 89.9 (shows 80.6) | 80.0 | 73.1 | 73.2 (shows 76.5) | not read (R1 changes the share shown) |
| E5s + R1 | 73.1 | 69.9 | 73.2 (shows 65.8) | 83.8 | 89.3 | 89.9 (shows 80.6) | 80.0 | 73.1 | 73.2 (shows 77.3) | not read (R1 changes the share shown) |
| M1 + R1 | 73.1 | 69.9 | 71.1 (shows 64.3) | 83.8 | 89.3 | 88.5 (shows 79.9) | 80.0 | 73.1 | 71.9 (shows 76.0) | not read (R1 changes the share shown) |
| M2 + R1 | 73.1 | 69.9 | 71.5 (shows 64.7) | 83.8 | 89.3 | 90.2 (shows 78.6) | 80.0 | 73.1 | 74.4 (shows 74.3) | not read (R1 changes the share shown) |
| M3 + R1 | 73.1 | 69.9 | 73.6 (shows 64.7) | 83.8 | 89.3 | 89.0 (shows 79.5) | 80.0 | 73.1 | 72.1 (shows 74.8) | not read (R1 changes the share shown) |
| M4 + R1 | 73.1 | 69.9 | 70.9 (shows 61.7) | 83.8 | 89.3 | 88.7 (shows 79.5) | 80.0 | 73.1 | 71.7 (shows 76.2) | not read (R1 changes the share shown) |
| M5 + R1 | 73.1 | 69.9 | 73.5 (shows 63.7) | 83.8 | 89.3 | 90.1 (shows 79.7) | 80.0 | 73.1 | 71.6 (shows 77.0) | not read (R1 changes the share shown) |

### What the averaged readers cost

| Reader | Files | Bytes | Model readings a song | Python here, one thread, a two-minute song, seconds | Swift, scaled from letter X4's half a second for one reading |
|---|---:|---:|---:|---:|---:|
| S (as shipped) | 1 | 471,196 | 1 | 0.02 | about 0.5 |
| E5 | 5 | 2,355,980 | 5 | 0.11 | about 2.5 |
| E5s | 5 | 2,355,980 | 60 | 1.91 | about 30.0 |

The sheets x7_clips_*.tsv give E5's and E5s's 24 probabilities a clip to five decimals; read back from them, the shown-or-not and the key differ from the full numbers on 0 clip-readings (of 12,712).

<!-- tables: end -->

## What can be said

- **Not ahead of Apple.** No reader is ahead of Apple, on the pooled measure or on MTG alone. Every interval includes
  zero or lies below it.
  - The named candidate, E5s, comes out at -1.2 pooled and -0.8 on MTG, against S's -1.5 and -1.3.
  - That 0.3 to 0.5 point gain over the shipped file is far inside the noise.
- **One training's luck is about as big as the question.** The five single trainings land between -0.9 and -2.9
  against Apple, pooled: a spread of 2 points.
  - On MTG alone they span -3.6 to +0.2. Three of the five are significantly behind Apple there.
  - The shipped file (-1.5) and the original-seed retrain (-1.4) sit in the better half.
  - So a lead or lag of a point or two seen in one model says little.
- **Averaging buys about a point over a typical single training, not over the shipped file.** The five singles
  average -2.1 pooled; E5 is -1.8 and E5s -1.2. Averaging steadies the reader, and the pitch shifts add a little, as
  letter X4 found. Together they give back roughly what an unlucky seed loses. They do not lift Deckie past Apple.
  - E5 without shifts (-1.8) is worse than the shipped file.
  - E5s shows a key on a few more songs: 76.8 percent pooled, against 74.4 for the shipped file.
- **Rule R1 makes readers safer, not more accurate.** R1 shows a key only when it is at least twice as likely as the
  other mode on the same home note.
  - It cuts how often a key is shown, to 67 to 71 percent pooled, which is above the 55 percent floor.
  - It cuts wrong-mode errors to about Apple's level.
  - It narrows the gap to Apple to -0.4 to -2.2.
  - E5 + R1 and three single trainings with R1 earn "not behind and safer", each by a hair (for example 7.3 against
    7.4 wrong-mode errors per 100 shown). E5s + R1 does not.
  - That verdict comes from R1, not from averaging, and is too close to rely on.
  - R1 is the other session's subject (X6). It is reported here only because the brief asked for it.
- **The gap is in minor keys, and averaging does not touch it.**
  - On major-labelled clips every reader is 7 to 10 points ahead of Apple, pooled.
  - On minor-labelled clips every reader is 4 to 9 points behind.
  - Averaging moves neither split outside the five singles' spread.
  - Closing this gap is a question about the mode (letters X4 and X6). A lean toward minor chosen because of these
    figures would be tuning to the test clips, and none was tried.
- **The two GiantSteps sets.**
  - On GiantSteps Key alone, every reader is 3.6 to 5.8 points behind Apple.
  - On GTZAN, every reader is level with it.
  - Against the shipped file without Apple (letter X4's rule), no reader replaces it. E5s is better on MTG (72.3
    against 69.9) but slightly worse on GiantSteps+ (-0.8) and GiantSteps Key (-1.3).
- **Confidence.** Every reader states more confidence than it earns on MTG (about 5 points) and on GiantSteps Key
  (about 10), and less than it earns on GiantSteps+. Averaging does not change this.
- **Cost.**
  - Five files are 2.36 MB, against 0.47 MB for the shipped file.
  - Without pitch shifts (E5), reading costs five model readings a song: about 2.5 seconds in Swift for a two-minute
    song, against half a second.
  - With twelve shifts (E5s), it costs sixty: about 30 seconds.
  - The Swift times are scaled from letter X4's measured half a second for one reading (6 seconds for twelve), not
    measured here. In Python on one thread here, the model readings alone take 0.02, 0.11 and 1.9 seconds.
  - For the gain seen, 30 seconds a song is not worth paying.
- **A single model taught to copy the average is not worth a further step now.** Such a model ("distillation")
  would at best keep E5s's figures at one file's cost: about a point over a typical single training and 0.3 over the
  shipped file, still level with Apple and still behind on minor keys. It would not answer the owner's aim of a
  reader better than Apple's. The minor-key gap is where the points are.
  - It becomes worth doing only if a later change makes averaging pay. If several models are ever shipped, it is
    also the way to cut their cost.
- **What still needs confirming.** MTG was already looked at in letters X4 and X5. GiantSteps Key and GTZAN were
  first compared with Apple in letter X9 (the shipped reader only).
  - Every reader here was scored on clips whose overall figures for the shipped file were known.
  - No setting here was chosen on them.
  - A result that claims a lead would need clips Apple has not yet read. None is claimed.

## How to remake

From this folder, with `DECKIE_KT_DATA` and `DECKIE_KT_CACHE` set (README.md). The test sets, lists and training
audio come from `kt_fetch.py`, and GTZAN from `x9_fetch.sh` (its folder is passed to `kt_x7.py gtzan`).

```bash
python kt_extract.py --jobs 4 && python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4
python kt_x4.py cnn mix --threads 2                       # R0, the original seed, unchanged
python kt_x7.py train 1 --threads 2                       # M1; M2 to M5 were trained with --threads 1
python kt_x7.py gtzan <data folder of x9_fetch.sh> --jobs 2
python kt_x7.py read --jobs 4 && python kt_x7.py tables
```

| File (not committed) | Command | Seed | Stopped at pass (validation exact) | SHA-256, folded 16-bit numbers |
|---|---|---|---|---|
| R0, `x4_cnn_mix.pt` | `kt_x4.py cnn mix --threads 2` | the original's | 100 (69.1) | d8ba97a08d97d1b9bfdc1a92ecf77da205c78c9df290446586b348c8a27f0fc0 |
| M1, `x7_seed1.pt` | `kt_x7.py train 1 --threads 2` | 1 | 88 (69.1) | 4f255ab2e257f31dd303fc4d464e2db237b02c7a749d93440c9c4b1864a415d0 |
| M2, `x7_seed2.pt` | `kt_x7.py train 2 --threads 1` | 2 | 80 (69.1) | 6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225 |
| M3, `x7_seed3.pt` | `kt_x7.py train 3 --threads 1` | 3 | 112 (70.2) | 608f3c2c97ab6e2cba3598cfc595c8e4b1fb62c6aa582539f702173850a73f6c |
| M4, `x7_seed4.pt` | `kt_x7.py train 4 --threads 1` | 4 | 96 (71.3) | 64add2efce5f5d3a1f67ed5b93c269991c1f8358c09f56767c63dd2bff960744 |
| M5, `x7_seed5.pt` | `kt_x7.py train 5 --threads 1` | 5 | 68 (69.1) | f2664e8c93b93df6fd7f1867d1dab177cf56185d38b5555508e912144af2e724 |

All were made with torch 2.15.0 (CPU), numpy 2.5.5 and librosa 1.0.1. Another torch version or thread count takes a
different training path from the same seed, so another machine may make other files of about the same skill. Step 1
showed this: the same seed did not remake the shipped file.

## What I could not verify

- Which torch version and thread count made the shipped file. Neither is recorded, so I could not test whether
  matching them remakes it.
- The Swift reading time of E5 and E5s. It is scaled from letter X4's measurements, not run on a Mac or an iPad.
- That the Python reading of the five new models matches Swift's. This was checked only for the shipped file, on
  every clip. The new models use the same code path.
- Any result on clips that no reader of Deckie's or Apple's had been compared on before. None were available.
