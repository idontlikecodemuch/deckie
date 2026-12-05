# Key trial X8: teaching the mode with music made by rule

Dated Dec 4, 2026. The third idea of the view on branch `key/x5-view` (`mixer/keytrial/x5_view.md`, "Third: teach
the mode with music made by rule"): write short club-style pieces in chosen keys, add them to the training of
Deckie's key model, and see whether the model hears the mode better and whether the keys it shows become right more
often than Apple's on the same songs. **Evaluation only: nothing that ships changed. No model file was published,
and no audio, data set or trained number is in the repository.**

Terms: the *home note* is the note a song rests on (the A of A minor); the *mode* is major or minor; a *shown key*
is one the reader is at least half sure of; *twins* are two made pieces that differ only in the notes that carry the
mode.

## What was done

1. **A generator** (`kt_x8_made.py`). Pieces of 34 to 46 seconds in the manner of house, techno, disco, hip-hop and
   drum and bass: drums, a bass line, chords or stabs, and often a lead. Every pitched note is written as a step of
   a seven-note scale, so each pair is rendered twice: once in a major scale (the major scale, or with a flat
   seventh) and once in a minor one (natural, dorian, phrygian or harmonic minor). Nothing else differs between the
   twins: the same tempo, home note, parts, rhythm, sounds, levels, effects and noise. A check over 30 pairs (11,108
   notes) found no note that differs between twins other than a mode note moved by one or two semitones. The
   textures where the mode is hard are drawn often: one-chord vamps, bass with no third, power chords, rootless
   chords, borrowed chords (flat six, flat three, flat seven as major chords, the same in both twins), intros and
   breakdowns. One rule keeps the label honest: some part always plays the home chord's third. The pool: 1,200
   pairs for training (pair seeds 1000 to 2199) and 200 pairs held out (100000 to 100199), never trained on.
2. **The rules, fixed first.** `kt_x8.py`'s top was written and committed (f91f751) before any training ran and
   before any test score of this trial was looked at.
3. **Trainings.** The shipped recipe (`kt_x4.py cnn mix`) retrained with its original seed (the check), then three
   times with seeds 1 to 3 (the baseline); the made pieces added at 20 and at 40 percent of the training mix with
   seed 1, the share chosen on the validation artists only; then the chosen share with seeds 2 and 3 (the trial).
4. **Every model read as shipped**: folded to 16-bit numbers, each clip read whole, the shipped minor lean, a
   temperature fitted on the validation artists' recordings only, a key shown at probability 0.5.
5. **A measure added before the trial was scored.** At 22:45 UTC on Dec 4, 2026, after the check had passed and
   before the share was chosen or any trial run was scored, Apple's keys for GiantSteps Key and GTZAN arrived on
   `main` (letter X9). A pooled measure was added to the top of `kt_x8.py` (measure 5): the trial reader's shown keys
   against Apple's over MTG, GiantSteps Key and GTZAN together (2,709 clips with an Apple key). It is the main
   measure; MTG alone and the measures first fixed are still reported as fixed. No setting changed with it. Of the
   test figures, only the check's had been looked at by then.

<!-- tables: written by kt_x8.py report; begin -->

### The check before the trial

The seed-0 retrain of the shipped recipe, read as shipped, gives every MTG song a key and has 61.5 percent right; the shipped reader has 60.9. The rule asked for 59.9 to 61.9: within it.

### The share

Chosen on the validation artists only, before any trial arm was scored: 20 percent (validation exact as shipped: made 20 % 69.1, made 40 % 66.0).

### Every reader on MTG (1,270 clips)

| reader | key shown, percent | shown keys right | every song given a key: exact | major | minor | home note | mode given home note | its major | its minor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| the shipped reader (letter X4) | 73.1 | 69.9 | 60.9 | 59.8 | 61.4 | | | | |
| base, seed 0 (the check) | 72.8 | 71.2 | 61.5 | 59.1 | 62.6 | 75.0 | 82.0 | 75.5 | 84.9 |
| base, seed 1 | 72.3 | 71.8 | 62.0 | 58.5 | 63.6 | 76.1 | 81.6 | 74.1 | 85.0 |
| base, seed 2 | 71.0 | 71.0 | 59.8 | 58.5 | 60.4 | 74.8 | 80.0 | 75.6 | 82.0 |
| base, seed 3 | 71.9 | 71.0 | 59.7 | 58.0 | 60.4 | 73.3 | 81.4 | 75.9 | 84.0 |
| made 20 %, seed 1 | 69.0 | 70.2 | 59.6 | 58.8 | 60.0 | 74.9 | 79.6 | 77.7 | 80.4 |
| made 20 %, seed 2 | 74.3 | 72.0 | 61.9 | 58.0 | 63.6 | 74.3 | 83.3 | 73.9 | 87.7 |
| made 20 %, seed 3 | 73.2 | 72.4 | 62.8 | 57.0 | 65.4 | 75.7 | 83.0 | 72.1 | 88.0 |
| base, three seeds averaged | 71.7 | 71.8 | 60.9 | 57.8 | 62.3 | 75.2 | 81.0 | 73.8 | 84.4 |
| made 20 %, three seeds averaged (THE TRIAL READER) | 70.6 | 72.8 | 62.9 | 60.1 | 64.1 | 75.7 | 83.1 | 76.8 | 85.9 |
| Apple | 100.0 | 65.2 | 65.2 | | | | | | |

### The mode check (fixed: the gain must exceed the spread across seeds)

| mode right given the home note right, every song given a key | seed 1 | seed 2 | seed 3 | mean | range |
|---|---:|---:|---:|---:|---:|
| MTG, base | 81.6 | 80.0 | 81.4 | 81.0 | 1.6 |
| MTG, made 20 % | 79.6 | 83.3 | 83.0 | 81.9 | 3.7 |
| held-out made pieces (400), base | 83.2 | 85.0 | 84.7 | 84.3 | 1.7 |
| held-out made pieces (400), made 20 % | 86.1 | 88.7 | 87.9 | 87.6 | 2.7 |

On MTG the gain is +0.9 points against a spread of 3.7: the check FAILS. On the held-out made pieces the gain is +3.3 points.

### The common measure: the keys the reader shows, against Apple's on the same MTG clips

| reader | clips shown | percent of clips | reader right | Apple right | reader minus Apple | 95 percent interval | only reader right | only Apple right | sign test, p | wrong-mode errors per 100 shown keys: reader | Apple |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| base, seed 1 | 918 | 72.3 | 71.8 | 72.7 | -0.9 | -3.8 to +2.2 | 91 | 99 | 0.612 | 13.0 | 11.4 |
| base, seed 2 | 902 | 71.0 | 71.0 | 72.4 | -1.4 | -4.4 to +1.6 | 89 | 102 | 0.385 | 13.7 | 11.2 |
| base, seed 3 | 913 | 71.9 | 71.0 | 72.4 | -1.4 | -4.4 to +1.5 | 88 | 101 | 0.383 | 13.6 | 11.6 |
| made 20 %, seed 1 | 876 | 69.0 | 70.2 | 72.4 | -2.2 | -5.5 to +1.1 | 95 | 114 | 0.213 | 15.2 | 11.1 |
| made 20 %, seed 2 | 944 | 74.3 | 72.0 | 72.7 | -0.6 | -3.5 to +2.3 | 92 | 98 | 0.717 | 12.8 | 11.7 |
| made 20 %, seed 3 | 930 | 73.2 | 72.4 | 72.4 | 0.0 | -2.8 to +2.7 | 86 | 86 | 1.000 | 12.5 | 11.9 |
| base, three seeds averaged | 910 | 71.7 | 71.8 | 73.2 | -1.4 | -4.4 to +1.5 | 87 | 100 | 0.380 | 13.3 | 11.0 |
| made 20 %, three seeds averaged (THE TRIAL READER) | 896 | 70.6 | 72.8 | 73.4 | -0.7 | -3.6 to +2.2 | 86 | 92 | 0.708 | 12.9 | 11.3 |

The trial reader, by the label's mode:

| Clips where the trial reader shows a key | Clips | Trial reader right, percent | Apple right, percent | Trial reader minus Apple, points | 95 percent interval | Only Trial reader right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Major-labelled | 275 | 66.9 | 46.9 | +20.0 | +14.5 to +25.8 | 65 | 10 | under 0.0001 |
| Minor-labelled | 621 | 75.4 | 85.2 | -9.8 | -13.0 to -6.8 | 21 | 82 | under 0.0001 |

It shows a key on 71.2 percent of the major-labelled clips and 70.2 percent of the minor-labelled ones.

### The main measure: MTG, GiantSteps Key and GTZAN together (2,709 clips with an Apple key; added Dec 4, 2026, before any trial arm was scored)

The shipped reader on the same clips (letter X9, `x9_more_songs.md`): 2,016 shown, 72.8 percent right against Apple's 74.3, difference -1.5 points (interval -3.3 to +0.3).

| Reader, on the clips where it shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base, seed 1: 74.2 percent shown | 2,010 | 72.7 | 74.5 | -1.8 | -3.6 to 0.0 | 164 | 200 | 0.066 |
| base, seed 2: 73.3 percent shown | 1,985 | 73.2 | 74.7 | -1.5 | -3.3 to +0.4 | 159 | 188 | 0.133 |
| base, seed 3: 73.6 percent shown | 1,994 | 73.3 | 74.5 | -1.3 | -3.1 to +0.6 | 161 | 186 | 0.198 |
| made 20 %, seed 1: 71.4 percent shown | 1,934 | 72.8 | 74.6 | -1.9 | -3.8 to +0.1 | 157 | 193 | 0.061 |
| made 20 %, seed 2: 75.8 percent shown | 2,053 | 73.9 | 74.8 | -0.8 | -2.6 to +1.0 | 168 | 185 | 0.394 |
| made 20 %, seed 3: 75.2 percent shown | 2,036 | 74.2 | 74.6 | -0.4 | -2.2 to +1.4 | 164 | 172 | 0.703 |
| base, three seeds averaged: 73.2 percent shown | 1,982 | 73.8 | 75.1 | -1.3 | -3.1 to +0.6 | 159 | 184 | 0.195 |
| made 20 %, three seeds averaged (THE TRIAL READER): 73.1 percent shown | 1,980 | 74.9 | 75.2 | -0.3 | -2.1 to +1.5 | 159 | 165 | 0.781 |

Each set alone, and by the label's mode (the averaged readers):

| Reader and clips | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| base, three seeds averaged, MTG (1,270 with an Apple key) | 910 | 71.8 | 73.2 | -1.4 | -4.4 to +1.5 | 87 | 100 | 0.380 |
| base, three seeds averaged, GiantSteps Key (603 with an Apple key) | 470 | 73.0 | 76.8 | -3.8 | -6.8 to -0.9 | 18 | 36 | 0.020 |
| base, three seeds averaged, GTZAN (836 with an Apple key) | 602 | 77.6 | 76.6 | +1.0 | -2.3 to +4.3 | 54 | 48 | 0.621 |
| base, three seeds averaged, major-labelled | 629 | 72.2 | 64.2 | +7.9 | +4.6 to +11.4 | 87 | 37 | under 0.0001 |
| base, three seeds averaged, minor-labelled | 1,353 | 74.6 | 80.1 | -5.5 | -7.7 to -3.4 | 72 | 147 | under 0.0001 |
| made 20 %, three seeds averaged (THE TRIAL READER), MTG (1,270 with an Apple key) | 896 | 72.8 | 73.4 | -0.7 | -3.6 to +2.2 | 86 | 92 | 0.708 |
| made 20 %, three seeds averaged (THE TRIAL READER), GiantSteps Key (603 with an Apple key) | 487 | 73.3 | 76.2 | -2.9 | -5.7 to 0.0 | 18 | 32 | 0.065 |
| made 20 %, three seeds averaged (THE TRIAL READER), GTZAN (836 with an Apple key) | 597 | 79.4 | 77.1 | +2.3 | -0.8 to +5.5 | 55 | 41 | 0.184 |
| made 20 %, three seeds averaged (THE TRIAL READER), major-labelled | 617 | 71.5 | 63.9 | +7.6 | +4.2 to +11.0 | 83 | 36 | under 0.0001 |
| made 20 %, three seeds averaged (THE TRIAL READER), minor-labelled | 1,363 | 76.4 | 80.3 | -3.9 | -5.9 to -1.9 | 76 | 129 | 0.0003 |

### Without Apple: GiantSteps+ and GiantSteps Key

| reader | set | key shown, percent | shown keys right | the shipped reader's shown keys right | every song given a key: exact | mode given home note |
|---|---|---:|---:|---:|---:|---:|
| base, seed 1 | GiantSteps+, 468 | 84.2 | 87.6 | 89.3 | 80.1 | 96.2 |
| base, seed 1 | GiantSteps Key, 604 | 80.0 | 72.0 | 73.1 | 63.9 | 91.9 |
| base, seed 2 | GiantSteps+, 468 | 82.3 | 90.4 | 89.3 | 80.8 | 96.2 |
| base, seed 2 | GiantSteps Key, 604 | 78.5 | 72.8 | 73.1 | 63.7 | 92.1 |
| base, seed 3 | GiantSteps+, 468 | 82.1 | 88.5 | 89.3 | 79.7 | 95.6 |
| base, seed 3 | GiantSteps Key, 604 | 78.1 | 71.4 | 73.1 | 63.4 | 91.6 |
| made 20 %, seed 1 | GiantSteps+, 468 | 83.3 | 90.0 | 89.3 | 79.9 | 95.7 |
| made 20 %, seed 1 | GiantSteps Key, 604 | 79.1 | 73.0 | 73.1 | 63.7 | 90.6 |
| made 20 %, seed 2 | GiantSteps+, 468 | 85.0 | 88.4 | 89.3 | 81.0 | 96.7 |
| made 20 %, seed 2 | GiantSteps Key, 604 | 81.5 | 72.6 | 73.1 | 65.7 | 92.3 |
| made 20 %, seed 3 | GiantSteps+, 468 | 84.4 | 88.9 | 89.3 | 80.8 | 95.9 |
| made 20 %, seed 3 | GiantSteps Key, 604 | 81.0 | 72.8 | 73.1 | 64.4 | 91.3 |
| base, three seeds averaged | GiantSteps+, 468 | 81.6 | 90.1 | 89.3 | 81.0 | 96.2 |
| base, three seeds averaged | GiantSteps Key, 604 | 77.8 | 73.0 | 73.1 | 64.1 | 92.1 |
| made 20 %, three seeds averaged (THE TRIAL READER) | GiantSteps+, 468 | 84.2 | 90.1 | 89.3 | 81.8 | 96.7 |
| made 20 %, three seeds averaged (THE TRIAL READER) | GiantSteps Key, 604 | 80.6 | 73.3 | 73.1 | 65.7 | 93.0 |

### The held-out made pieces (never trained on)

| reader | exact | major twins | minor twins | home note | mode given home note |
|---|---:|---:|---:|---:|---:|
| base, seed 1 | 64.5 | 60.5 | 68.5 | 77.5 | 83.2 |
| base, seed 2 | 65.0 | 60.5 | 69.5 | 76.5 | 85.0 |
| base, seed 3 | 66.2 | 62.5 | 70.0 | 78.2 | 84.7 |
| made 20 %, seed 1 | 71.0 | 65.5 | 76.5 | 82.5 | 86.1 |
| made 20 %, seed 2 | 74.8 | 70.0 | 79.5 | 84.2 | 88.7 |
| made 20 %, seed 3 | 76.2 | 71.0 | 81.5 | 86.8 | 87.9 |
| base, three seeds averaged | 65.0 | 61.0 | 69.0 | 77.2 | 84.1 |
| made 20 %, three seeds averaged (THE TRIAL READER) | 75.2 | 69.5 | 81.0 | 85.2 | 88.3 |

### The verdict, by the rules fixed before scoring

- The mode check: fails (MTG gain +0.9 points, spread 3.7).
- Ahead of Apple (the trial reader): no (difference -0.7 points, interval -3.6 to +2.2).
- The floor (at least 55 percent shown): holds (70.6).
- Without Apple (shown keys right not below 89.3 and 73.1): holds (GiantSteps+ 90.1, GiantSteps Key 73.3).
- Made pieces put Deckie's shown keys ahead of Apple's on MTG (measures 2 to 4, as first fixed): NO.
- The main measure, pooled (measure 5): ahead no (difference -0.3 points, interval -2.1 to +1.5, 1,980 shown).
- Made pieces put Deckie's shown keys ahead of Apple's by the main measure, with the floor and without-Apple rules: NO.

### The trained models (none published, none committed)

| arm | seed | training clips (human, pseudo, made) | stopping pass | validation exact as trained | as shipped | temperature | SHA-256 of the folded 16-bit numbers |
|---|---:|---|---:|---:|---:|---:|---|
| base | 0 | 2941 (941, 2000, 0) | 120 | 70.7 | 70.2 | 1.398 | `2142b1ebef4e4a760faaad9bf72f20c97803f43da86ba51d18e8f156afdf76ed` |
| base | 1 | 2941 (941, 2000, 0) | 96 | 69.1 | 68.6 | 1.352 | `83335dd5cd1673987ca081cb46b9dceb2db4ef3cc1f062caeccb64f98b28d616` |
| base | 2 | 2941 (941, 2000, 0) | 112 | 69.1 | 69.1 | 1.398 | `980e622db9646391f367d0d85db1d24c01effa82bf06424bb337c812f5cd7ecb` |
| base | 3 | 2941 (941, 2000, 0) | 104 | 70.7 | 70.7 | 1.352 | `83a2f73e8a6173e7fa8dfb05ed3045a5c52d31a3fa0c63d3130422584fdba85f` |
| made20 | 1 | 3676 (941, 2000, 735) | 48 | 69.7 | 69.1 | 1.223 | `7b75020babac69add6cadbf5cc04082d252d088d73fbdeba759c88f2441e5858` |
| made20 | 2 | 3676 (941, 2000, 735) | 96 | 69.7 | 69.7 | 1.308 | `86ab6767f9775427462af53183a8761a0a18a5e04714b085163d457d7a045bb0` |
| made20 | 3 | 3676 (941, 2000, 735) | 108 | 69.7 | 67.6 | 1.352 | `7bb72147302cc0710ca14b0e758902c36c4f51f4776e9b2ae91d4d381f4130b5` |
| made40 | 1 | 4902 (941, 2000, 1961) | 56 | 67.0 | 66.0 (not chosen; no test set read) |  | `1c15f6830202d87f5e56823ba8228911893b51856102fb90bcc425523b80bb8d` |

<!-- tables: end -->

## What can be said

**The made pieces did not teach the model the mode on real recordings. By the rule fixed first, the trial has
failed.** Mode right given the home note right, on MTG, rose from 81.0 to 81.9 percent (means of three trainings
each), less than the spread between trainings (3.7 points). On the held-out made pieces it rose by 3.3 points (84.3
to 87.6). So the model learned the made pieces better, and that did not carry over to recordings.

**The keys shown are not ahead of Apple's, on either measure.**

- Main measure (MTG, GiantSteps Key and GTZAN pooled): the trial reader shows a key on 1,980 clips and is right on
  74.9 percent, Apple on 75.2: -0.3 points, interval -2.1 to +1.5. Level, not ahead. Averaging the three baseline
  trainings gives -1.3 (interval -3.1 to +0.6), and the shipped reader -1.5. The trial reader is 1 point nearer Apple
  than the averaged baseline, but the two intervals overlap almost completely, and this trial did not set out to
  measure that difference.
- MTG alone, the measure first fixed: -0.7 points (interval -3.6 to +2.2). Level.
- The pattern of earlier letters stays: ahead of Apple on major-labelled songs (+7.6 pooled), behind on minor-labelled
  ones (-3.9 pooled; -5.5 for the averaged baseline). Wrong-mode errors on MTG: 12.9 per 100 shown keys, Apple 11.3.
- The floor holds (70.6 percent of MTG shown) and without Apple nothing got worse (GiantSteps+ 90.1, GiantSteps Key
  73.3, against the shipped 89.3 and 73.1).

**Trainings wobble about as much as the made pieces moved anything.** Four retrains of the unchanged recipe give
59.7 to 62.0 percent exact on MTG; the three with made pieces give 59.6 to 62.8.

**What is missing.** The made pieces teach something the recordings do not need, or not enough of what they do. A
next try would need a different idea, not a bigger share: the 40 percent arm scored lower on the validation artists
(66.0 against 69.1). Per the brief, the trial stops here and nothing was tuned against the test sets.

**MTG has been looked at before** (letters X4, X5, X6); GiantSteps Key and GTZAN were first compared with Apple in
X6 and X9. A lead on any of them would still have needed confirming on clips Apple has not yet read.

## Sources and licences of every sound in the made pieces

Every sound in the made pieces is synthesised by `kt_x8_made.py` from numbers: no sample, recording, preset,
impulse response or sound font of anyone else's is used, and nothing is downloaded. So the made pieces carry no
licence of anyone else's; the code is the repository's.

| Sound | How it is made |
|---|---|
| Saw, square, pulse | band-limited oscillators (a polynomial correction at each jump), written here |
| Triangle, organ, piano-like, pluck | sums of sine harmonics with drawn weights, inharmonicity and decays |
| Detuned stack | three to six saws a few cents apart |
| FM tone | one sine bending the phase of another (two operators) |
| Sub bass | a sine an octave below the bass |
| Kick | a sine falling in pitch, with a short burst of filtered noise |
| Snare, clap | a decaying sine and band-passed noise; a clap is three noise bursts and a tail |
| Hi-hats | high-passed noise, half the time with six square tones mixed in |
| Toms and congas | sines falling slightly in pitch, at pitches drawn without regard to the key |
| Reverb | the pieces convolved with decaying, low-passed random noise (drawn per piece) |
| Echo, side-chain pump, saturation, tilt EQ, hiss, crackle | arithmetic on the mixed signal |

Filters are second-order Butterworth filters from scipy; random numbers from numpy's default generator, seeded per
pair.

The training's other sources are unchanged from the shipped recipe (letter X4, `README.md` of this folder): 711
Freesound loops (CC0 1.0 or CC BY 3.0), 373 FMAK songs (CC BY, CC0 or public domain), the Open Well-Tempered Clavier
(CC0), and 2,000 Free Music Archive clips (CC BY, CC0 or public domain) labelled by the untrained reader.

## What I could not verify

- **No person listened to the made pieces.** They were checked as notes and spectrograms only. The check that twins
  differ only in mode notes covered 30 pairs (11,108 notes), not all 1,400.
- **The trained files are not bit-identical to the shipped one.** The check retrain (seed 0) scores 61.5 on MTG
  against the shipped 60.9, within the one point allowed. It ran on torch 2.15.0 (CPU, one thread), and its numbers
  differ from the published file's.
- **The made pieces' home notes are uneven by chance**: C is home in 65 of the 1,200 training pairs. Over 3,000
  other seeds the draw is even, so this is chance, not a fault in the generator.
- **The training mix holds 735 made pieces**: 367 whole pairs and one twin whose partner was cut by the share's
  count (pair 1367).
- **The scoring was restarted once.** The driver that scored each run was replaced while trainings ran. No training
  was stopped or restarted. A run already scored was read again only to add GTZAN, and the reader read again had to
  match the one scored before (`score` refuses otherwise); it did each time.
- **The GTZAN audio is the copy the labels point to**, checked by git against its pinned commit. GTZAN's publisher
  gives no checksum of its own (letter X9).

## To remake

Data as in `README.md` ("Data", "Training on data that could ship", "Research X4"), then, from this folder:

```bash
venv/bin/python kt_ship.py feats --jobs 4
```

```bash
venv/bin/python kt_x4.py feats --jobs 4
```

```bash
mixer/keytrial/x9_fetch.sh "$DECKIE_KT_DATA/x9" gtzan     # GTZAN for measure 5 (from the repository's top)
```

```bash
venv/bin/python kt_x8.py feats --jobs 4
```

```bash
venv/bin/python kt_x8_made.py make --pairs 1200 --held 200 --jobs 4
```

```bash
venv/bin/python kt_x8.py train base 0 --threads 4
```

The same for `base 1`, `base 2`, `base 3`, `made20 1`, `made40 1`; then `kt_x8.py choose`; then the chosen arm with
seeds 2 and 3 (`made20 2`, `made20 3`); then `kt_x8.py score <arm> <seed>` for each run, `kt_x8.py check` and
`kt_x8.py report`. Each run's seed is its last argument. The seed rule is at the top of `kt_x8.py`. This trial's runs
used `--threads 1`, four at a time, torch 2.15.0+cpu and numpy 2.5.5. Another torch version or thread count gives
other numbers, so the SHA-256 in the last table is what these runs made, not a promise of bit-identical repeats.
