# Key trial X10: the key model taught again by the shipped model

Dated Dec 4, 2026. The owner asked that Deckie's learned key model itself be made better. This is one attempt,
reported in full. Script: `kt_x10.py`; the plan, the candidate and what counts as better were fixed at its top and
committed (bf6f581) before any test score was looked at. **Evaluation only: no audio, data set or trained number is
committed, and no model file is published.**

Terms: a *shown key* is one the reader is at least half sure of (the shipped threshold, 0.5); the *home note* is the
note a song rests on; the *mode* is major or minor; *exact* means home note and mode both right.

## In plain words

**One attempt, and it does not earn replacing the shipped model by the rule fixed beforehand.** The shipped model
taught a fresh copy of itself on 6,862 open recordings it labelled, plus the same human labels. The new model (the
candidate, C0) is the same size and runs unchanged in the plain-Swift reader.

- **On MTG it is better.** Over every song it is right on 63.0 percent against 60.9 (80 songs only it has right, 54
  only the shipped model; sign test p = 0.03). Its shown keys are right on 72.6 percent against 69.9, at nearly the
  same share of songs shown (72.5 against 73.1), and it shows 2.2 fewer wrong keys per 100 songs. All three
  trainings of the new recipe beat all three trainings of the shipped recipe on MTG every-song exact (62.2 to 63.0
  against 59.1 to 60.8) and on wrong keys shown.
- **On the GiantSteps recordings it is not.** At the shipped model's share of songs shown it is 0.5 points worse on
  GiantSteps+ and 0.8 worse on GiantSteps Key; across the three trainings of each recipe the two are level there.
  The fixed rule asked for a gain on one of those sets as well, so the answer is **no**.
- **The MTG gain is the size of one training's wobble** on the measure the rule names (2.5 points; the shipped
  recipe's three trainings span 2.5), so by the rule it is **not beyond wobble** either.
- **Against Apple it is closer but not ahead.** On MTG, on the songs where it shows a key, it is level with Apple
  (72.6 against 72.7; X5's shipped figure was 1.3 behind). Pooled over MTG, GiantSteps Key and GTZAN (a measure
  added after the candidate was scored), it is 0.6 points behind (interval 2.5 behind to 1.1 ahead), where the
  shipped model is 1.5 behind. Its three trainings land 0.6, 1.8 and 0.9 behind; the shipped recipe's 0.9, 2.7 and
  2.6.

So the method moves the model in the right direction on two of the three bodies of music (MTG and GTZAN) and not
on the third, and no single training is clearly better everywhere. It is a candidate for confirmation on music
not yet read, not a replacement today.

## What I tried, and why

Letter X4 found that the model lands at about 61.5 percent exact on MTG whatever it is taught: human labels only,
the untrained reader's labels only, or both. Two limits stood out. Beyond the 1,129 human-labelled recordings, its
labels came from the untrained reader, which is right on about 65 percent of the keys it shows and weakest on the
mode; and only 2,000 of the open recordings were used, to save CPU time.

A better labeller now exists: the shipped model itself, which is better again when it reads a song at twelve pitch
shifts and averages (letter X4: about a point). So the attempt is **self-training**: the shipped model, read at
twelve pitch shifts, labels every open recording we may train on with its 24 probabilities; a fresh model of exactly
the shipped shape learns from those soft labels and from the same human labels. This is the standard way to turn a
reader that is too slow to ship (twelve readings) into one that is not ("noisy student", Xie et al., 2020).

Why this and not something else:

- **It keeps the reader as it is.** The new model has the shipped model's exact shape (235,598 numbers, 471,196
  bytes as 16-bit numbers, about 135 million multiply-adds for thirty seconds of music), so `LearnedKey.swift` runs
  it unchanged at the same size and speed. Only the file and its four pinned values (name, SHA-256, lean,
  temperature) would change.
- **It costs the same to train.** The student takes the shipped recipe's number of training steps, with the human
  labels at the same share of every batch.
- **It is not what the other trials test**: withholding keys when the mode is unclear (X6), averaging trainings at
  reading time (X7), music made by rule (X8), more test songs (X9).
- **Checked first and dropped**: keys written by the loops' own makers in Freesound names and tags. Only 124 loops
  beyond the human-labelled ones carry one, and where both exist they agree with the annotators on 42 of 56 (75
  percent). Too few and too noisy to matter.

## The training data

Every recording is under CC BY, CC0 or public domain, and each is listed with its source page and licence by the
same route as the shipped model's credit list (the list itself names people and is not committed).

| Source | Used as | Recordings | Licences |
|---|---|---:|---|
| Freesound Loop Dataset (Zenodo 3967852) | human key (the set's annotators), training | 545 | each loop's own: CC0 1.0 or CC BY 3.0 |
| Free Music Archive songs with an FMAK key (Zenodo 10719860, labels CC BY 4.0) | human key, training | 348 | each song's own: CC BY, CC0 or public domain |
| Open Well-Tempered Clavier, Book 1 (archive.org) | key from the title, training | 48 | public domain (the item states Public Domain Mark 1.0; earlier letters say CC0) |
| The same three sources, validation artists and uploaders | stopping pass and temperature only | 188 | as above |
| Free Music Archive thirty-second clips (`fma_large.zip`) | the teacher's 24 probabilities | 5,114 | CC BY 4,328, CC0 1.0 579, public domain 207 (the archive's 2017 licence record) |
| Freesound Loop Dataset loops with no human key | the teacher's 24 probabilities | 1,748 | CC0 1.0 or CC BY 3.0 |
| **All** | | **7,991** | |

The human-labelled part is exactly the shipped model's (941 training, 188 validation; the shipped credit list's
counts), and the rebuilt open set draws exactly the same 2,000 pseudo-labelled clips the shipped model learned from
(all 2,000 ids match its credit list). The teacher read 15,267 open recordings (5 more were too short for the
reader); of those, 2,449 were by a validation uploader or artist and left out, and on 5,956 the teacher showed no
key (most loops are drums), which leaves 6,862. Nothing from GiantSteps, Beatport, any non-commercial or
share-alike source, or the owner is in it. `python kt_x10.py record` writes every recording with its page and
licence to `$DECKIE_KT_CACHE/x10-student-credits.tsv` (7,991 rows, SHA-256
`40f37f507d0cfa4b7bf9a81c8a4bb676f402e03f1954bf9c35761bbf1e92804f`); like the shipped list, it names people and is
not committed.

## How it was measured

- **The outside sets**, never used to fit, tune or choose anything: the 1,270 GiantSteps-MTG-key clips with a plain
  label and an Apple reading (`x_clips_mtg_key.tsv`); the 468 single-key GiantSteps+ clips (modal names by their
  third, `x_clips_gsplus_key_modal.tsv`); the 604 GiantSteps Key clips (`x_clips_gs_key.tsv`). Audio: Zenodo
  records 1101082 (MD5 `f490ee6c23578482d6fcfa11b82636a1`, checked) and 1095691 (MD5
  `8ec9ade888d5a88ce435d7fda031929b`, checked), and the 604 GiantSteps Key files from the data set's own backup
  address, each matched to its MD5 in the data set's repository.
- **Every model is read as shipped**: its numbers folded and rounded to 16 bits, each song read once, whole, in
  stretches of 600 frames, the lean added and the temperature applied (`kt_x4.shipped_scores`, the Python reference
  of `LearnedKey.swift`). The published file is read with its pinned lean and temperature; each new model with its
  own, fitted exactly as letter X4 fitted the published one (lean from THE LEAN of 55.2 percent minor; temperature on
  the 188 validation recordings). Threshold 0.5 throughout.
- **The published file (S)**: `deckie-key-2b4fe8fa.f16`, fetched from the release `models-1` and checked against its
  pinned SHA-256. The Python reference reads it as the Swift reader does: on the first 17 MTG clips compared with
  letter X5's Swift sheet, the same likeliest key on all 17 and no probability more than 0.0005 apart.
- **Apple**: not run here; its MTG readings are the recorded ones (`x_clips_mtg_key.tsv`), compared by `kt_x5.py`'s
  paired comparison, unchanged.
- **Added after scoring (Dec 4, 2026)**: GTZAN (837 clips with a key label; fetched by `x9_fetch.sh` at its pinned
  commits) and the pooled comparison with Apple over MTG, GiantSteps Key and GTZAN (`kt_x9.py compare`'s measure),
  using Apple's readings from key trials X6 and X9. A peer session asked for it as the main measure against Apple
  after the candidate had already been scored on the three sets; it is reported as an addition, and nothing was
  chosen or changed because of it. The published file's pooled figures here are exactly trial X9's (2,016 clips,
  72.8 against 74.3).
- **Per-clip sheets**: `x10_clips_mtg.tsv`, `x10_clips_gsplus.tsv`, `x10_clips_gs.tsv`, `x10_clips_gtzan.tsv`: id, label (and Apple's key
  on MTG), the 24 probabilities of S and of the candidate C0, and each other run's likeliest key and its
  probability. Every table below is made from these sheets, the Apple sheets of trials X5 and X9, and the models' record (`python kt_x10.py tables`).

## The tables

<!-- tables: written by kt_x10.py tables; begin -->

### The check before the comparison

The published file read here (the Python reference of LearnedKey.swift) against letter X4's figures, and the shipped recipe retrained here (R0) against the published file, on the 1,270 MTG clips.

| On MTG | Letter X4 | Published file read here | R0, retrained here | R0 minus the file |
|---|---:|---:|---:|---:|
| a key shown, percent of songs | 73.1 | 73.1 | 71.7 | -1.3 |
| shown keys right | 69.9 | 69.9 | 71.0 | +1.1 |
| every song given a key: exact | 60.9 | 60.9 | 60.8 | -0.2 |
| the same, major-labelled | 59.8 | 59.8 | 56.5 | -3.4 |
| the same, minor-labelled | 61.4 | 61.4 | 62.7 | +1.2 |

R0 IS MORE THAN 1.0 POINT FROM THE PUBLISHED FILE ON A CHECKED MEASURE: the set-up differs from the shipped one; the candidate is compared with R0 to R2 as well.

### MTG, 1,270: the candidate against the published file

| Reader | Key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Home note only, percent | Those home notes right | Not sure | Every song given a key: exact | Major-labelled | Minor-labelled | Mode right when the home note is right | Right at the file's share shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 73.1 | 69.9 | 22.0 | 9.8 | 68.8 | 17.1 | 60.9 | 59.8 | 61.4 | 81.3 | 69.9 |
| Candidate (C0) | 72.5 | 72.6 | 19.8 | 10.3 | 69.5 | 17.2 | 63.0 | 58.5 | 64.9 | 83.4 | 72.4 |
| Apple (every song given a key) | 100.0 | 65.2 | 34.8 | | | | 65.2 | 41.5 | 75.6 | 85.4 | |

Every song given a key, C0 against S: 80 clips only C0 has right, 54 only S; sign test p = 0.030.
C0 against R0 (the shipped recipe retrained here): 70 clips only C0 has right, 42 only R0; sign test p = 0.010.
C0 against R1 (the shipped recipe retrained here): 102 clips only C0 has right, 52 only R1; sign test p = under 0.0001.
C0 against R2 (the shipped recipe retrained here): 105 clips only C0 has right, 65 only R2; sign test p = 0.0027.

### GiantSteps+, 468: the candidate against the published file

| Reader | Key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Home note only, percent | Those home notes right | Not sure | Every song given a key: exact | Major-labelled | Minor-labelled | Mode right when the home note is right | Right at the file's share shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 83.8 | 89.3 | 9.0 | 3.2 | 73.3 | 13.0 | 79.9 | 69.0 | 81.5 | 95.9 | 89.3 |
| Candidate (C0) | 83.8 | 88.8 | 9.4 | 4.3 | 75.0 | 12.0 | 78.8 | 67.2 | 80.5 | 95.8 | 88.8 |

Every song given a key, C0 against S: 7 clips only C0 has right, 12 only S; sign test p = 0.359.
C0 against R0 (the shipped recipe retrained here): 9 clips only C0 has right, 19 only R0; sign test p = 0.087.
C0 against R1 (the shipped recipe retrained here): 13 clips only C0 has right, 11 only R1; sign test p = 0.839.
C0 against R2 (the shipped recipe retrained here): 15 clips only C0 has right, 18 only R2; sign test p = 0.728.

### GiantSteps Key, 604: the candidate against the published file

| Reader | Key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Home note only, percent | Those home notes right | Not sure | Every song given a key: exact | Major-labelled | Minor-labelled | Mode right when the home note is right | Right at the file's share shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 80.0 | 73.1 | 21.5 | 5.1 | 61.3 | 14.9 | 63.6 | 41.9 | 67.5 | 91.4 | 73.1 |
| Candidate (C0) | 79.8 | 72.4 | 22.0 | 5.1 | 64.5 | 15.1 | 63.7 | 45.2 | 67.1 | 91.9 | 72.3 |

Every song given a key, C0 against S: 13 clips only C0 has right, 12 only S; sign test p = 1.000.
C0 against R0 (the shipped recipe retrained here): 12 clips only C0 has right, 18 only R0; sign test p = 0.362.
C0 against R1 (the shipped recipe retrained here): 19 clips only C0 has right, 9 only R1; sign test p = 0.087.
C0 against R2 (the shipped recipe retrained here): 18 clips only C0 has right, 20 only R2; sign test p = 0.871.

### Against Apple on the same songs (MTG; kt_x5.py's paired comparison)

| Clips where the reader shows a key at 0.5 | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Candidate (C0) | 921 | 72.6 | 72.7 | -0.1 | -2.9 to +2.8 | 88 | 89 | 1.000 |

| Wrong-mode keys (right home note, other mode) per 100 shown keys, on the same clips | Deckie | Apple |
|---|---:|---:|
| Published file (S), 928 clips | 14.0 | 12.0 |
| Candidate (C0), 921 clips | 12.6 | 11.6 |

| By the label's mode, clips where the reader shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S, major-labelled | 298 | 66.1 | 45.6 | +20.5 | +15.1 to +26.2 | 73 | 12 | under 0.0001 |
| S, minor-labelled | 630 | 71.7 | 83.3 | -11.6 | -14.8 to -8.4 | 22 | 95 | under 0.0001 |
| C0, major-labelled | 286 | 64.7 | 46.5 | +18.2 | +12.6 to +23.8 | 65 | 13 | under 0.0001 |
| C0, minor-labelled | 635 | 76.2 | 84.6 | -8.3 | -11.3 to -5.4 | 23 | 76 | under 0.0001 |

### How much one training run varies

Each run read as shipped. R: the shipped recipe (kt_x4.py cnn mix); C: the student recipe. Seeds: 0 is the shipped seeds (C0 is the candidate), then 1 and 2. "At S's share": shown keys right at the published file's share of songs shown.

| Set | Measure | S | R0 | R1 | R2 | R spread (max minus min) | C0 | C1 | C2 | C spread | C mean minus R mean |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG, 1,270 | key shown, percent | 73.1 | 71.7 | 72.2 | 72.4 | 0.7 | 72.5 | 70.2 | 73.0 | 2.8 | -0.2 |
| MTG, 1,270 | shown keys right | 69.9 | 71.0 | 68.7 | 68.9 | 2.3 | 72.6 | 70.9 | 71.8 | 1.8 | +2.2 |
| MTG, 1,270 | right at S's share | 69.9 | 70.7 | 68.2 | 68.6 | 2.5 | 72.4 | 69.9 | 71.9 | 2.5 | +2.2 |
| MTG, 1,270 | every song: exact | 60.9 | 60.8 | 59.1 | 59.8 | 1.7 | 63.0 | 62.2 | 62.8 | 0.8 | +2.8 |
| MTG, 1,270 | major-labelled | 59.8 | 56.5 | 60.6 | 60.9 | 4.4 | 58.5 | 61.4 | 59.3 | 2.8 | +0.4 |
| MTG, 1,270 | minor-labelled | 61.4 | 62.7 | 58.4 | 59.4 | 4.3 | 64.9 | 62.6 | 64.3 | 2.4 | +3.8 |
| MTG, 1,270 | wrong keys shown per 100 songs | 22.0 | 20.8 | 22.6 | 22.5 | 1.8 | 19.8 | 20.5 | 20.6 | 0.7 | -1.7 |
| GiantSteps+, 468 | key shown, percent | 83.8 | 81.6 | 82.9 | 80.8 | 2.1 | 83.8 | 82.5 | 85.9 | 3.4 | +2.3 |
| GiantSteps+, 468 | shown keys right | 89.3 | 89.3 | 87.6 | 89.2 | 1.6 | 88.8 | 87.3 | 88.8 | 1.5 | -0.4 |
| GiantSteps+, 468 | right at S's share | 89.3 | 89.0 | 86.7 | 88.8 | 2.3 | 88.8 | 87.0 | 89.5 | 2.6 | +0.3 |
| GiantSteps+, 468 | every song: exact | 79.9 | 81.0 | 78.4 | 79.5 | 2.6 | 78.8 | 77.8 | 80.6 | 2.8 | -0.6 |
| GiantSteps+, 468 | major-labelled | 69.0 | 67.2 | 67.2 | 69.0 | 1.7 | 67.2 | 72.4 | 67.2 | 5.2 | +1.1 |
| GiantSteps+, 468 | minor-labelled | 81.5 | 82.9 | 80.0 | 81.0 | 2.9 | 80.5 | 78.5 | 82.4 | 3.9 | -0.8 |
| GiantSteps+, 468 | wrong keys shown per 100 songs | 9.0 | 8.8 | 10.3 | 8.8 | 1.5 | 9.4 | 10.5 | 9.6 | 1.1 | +0.6 |
| GiantSteps Key, 604 | key shown, percent | 80.0 | 77.8 | 79.5 | 78.1 | 1.7 | 79.8 | 79.0 | 81.5 | 2.5 | +1.6 |
| GiantSteps Key, 604 | shown keys right | 73.1 | 73.4 | 70.6 | 73.3 | 2.8 | 72.4 | 70.2 | 72.8 | 2.5 | -0.6 |
| GiantSteps Key, 604 | right at S's share | 73.1 | 72.9 | 70.4 | 72.9 | 2.5 | 72.3 | 70.2 | 72.9 | 2.7 | -0.3 |
| GiantSteps Key, 604 | every song: exact | 63.6 | 64.7 | 62.1 | 64.1 | 2.6 | 63.7 | 61.6 | 64.4 | 2.8 | -0.4 |
| GiantSteps Key, 604 | major-labelled | 41.9 | 40.9 | 41.9 | 45.2 | 4.3 | 45.2 | 43.0 | 41.9 | 3.2 | +0.7 |
| GiantSteps Key, 604 | minor-labelled | 67.5 | 69.1 | 65.8 | 67.5 | 3.3 | 67.1 | 65.0 | 68.5 | 3.5 | -0.6 |
| GiantSteps Key, 604 | wrong keys shown per 100 songs | 21.5 | 20.7 | 23.3 | 20.9 | 2.6 | 22.0 | 23.5 | 22.2 | 1.5 | +0.9 |

| Model | Stopped at pass | Validation exact (unfolded) | Validation exact as shipped | Lean | Temperature | Bytes | SHA-256 of the file |
|---|---:|---:|---:|---:|---:|---:|---|
| S (published) | | | | 0.1097 | 1.3522 | 471,196 | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` |
| R0 | 104 | 70.7 | 70.2 | 0.1097 | 1.3984 | 471,196 | `afc687bb96a8250b9ae1d75bae9ec77d04a1027e5e804e1a8bae3f78803bc519` |
| R1 | 88 | 69.1 | 69.1 | 0.1097 | 1.3077 | 471,196 | `4f255ab2e257f31dd303fc4d464e2db237b02c7a749d93440c9c4b1864a415d0` |
| R2 | 80 | 68.1 | 68.6 | 0.1097 | 1.3077 | 471,196 | `4c397a725f58bb6c2cfdd58a3795adecfb7137beafc01996f683ed77ca1d1b83` |
| C0 | 68 | 72.9 | 72.3 | 0.0559 | 1.0694 | 471,196 | `f7640840a1590b5d9417674b68bec009106b73e067fc63c28c46b8e576ee64e1` |
| C1 | 56 | 71.8 | 71.8 | 0.0559 | 1.0694 | 471,196 | `c322d05dbe612a83551cdd2a697ff186219d8d0ea0cdb68a3700c0f4bd05b616` |
| C2 | 40 | 72.3 | 71.8 | 0.0559 | 0.9670 | 471,196 | `24ea5ba84f3581efc5019754e4b63aa4efe3840fe05490c164993834acfc4111` |

### Added after the candidate was scored: GTZAN (837 clips, other styles of music)

This set and the pooled measure below were added on Dec 4, 2026, after the candidate had been scored on the three sets above (at a peer session's request, when Apple's readings of GiantSteps Key and GTZAN reached `main`). The candidate was not changed and nothing was chosen from them.

| Reader | Key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Home note only, percent | Those home notes right | Not sure | Every song given a key: exact | Major-labelled | Minor-labelled | Mode right when the home note is right | Right at the file's share shown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 72.3 | 76.9 | 16.7 | 8.4 | 65.7 | 19.4 | 66.4 | 72.6 | 61.8 | 88.0 | 76.9 |
| Candidate (C0) | 73.7 | 77.3 | 16.7 | 6.5 | 72.2 | 19.8 | 67.5 | 72.0 | 64.1 | 89.5 | 77.4 |

Every song given a key, C0 against S: 45 clips only C0 has right, 36 only S; sign test p = 0.374.

### Added after the candidate was scored: against Apple, pooled over MTG, GiantSteps Key and GTZAN

kt_x9.py compare's measure: every clip with a plain label and an Apple key where the reader shows a key at 0.5. MTG: 1,270 clips with an Apple key; GiantSteps Key: 603 clips with an Apple key; GTZAN: 836 clips with an Apple key.

| Clips where the reader shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S), MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S), GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S), GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |
| Candidate (C0), MTG | 921 | 72.6 | 72.7 | -0.1 | -2.9 to +2.8 | 88 | 89 | 1.000 |
| Candidate (C0), GiantSteps Key | 482 | 72.4 | 76.3 | -3.9 | -7.1 to -0.8 | 20 | 39 | 0.018 |
| Candidate (C0), GTZAN | 617 | 77.3 | 76.2 | +1.1 | -2.3 to +4.5 | 60 | 53 | 0.573 |
| **Candidate (C0), pooled** | 2,020 | 74.0 | 74.7 | -0.6 | -2.5 to +1.1 | 168 | 181 | 0.521 |
| Candidate (C0), pooled, major-labelled | 634 | 70.2 | 63.7 | +6.5 | +3.0 to +9.9 | 84 | 43 | 0.0003 |
| Candidate (C0), pooled, minor-labelled | 1,386 | 75.8 | 79.7 | -3.9 | -6.0 to -1.8 | 84 | 138 | 0.0004 |

Every training run, pooled (each run read as shipped):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0 | 1,997 | 73.3 | 74.2 | -0.9 | -2.7 to +1.0 | 166 | 184 | 0.364 |
| R1 | 2,034 | 71.4 | 74.1 | -2.7 | -4.7 to -0.8 | 179 | 234 | 0.0078 |
| R2 | 2,003 | 72.0 | 74.6 | -2.6 | -4.5 to -0.7 | 167 | 219 | 0.0093 |
| C0 | 2,020 | 74.0 | 74.7 | -0.6 | -2.5 to +1.1 | 168 | 181 | 0.521 |
| C1 | 1,958 | 73.2 | 75.0 | -1.8 | -3.8 to +0.2 | 169 | 204 | 0.078 |
| C2 | 2,043 | 73.4 | 74.3 | -0.9 | -2.8 to +0.9 | 177 | 196 | 0.351 |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Better: at S's share shown, C0's most confident keys right more often than S's shown keys on MTG | +2.5 points | yes |
| ... and on at least one other set, not more than a point worse on the third | GiantSteps+ -0.5, GiantSteps Key -0.8 | no |
| ... and no more wrong keys shown per 100 songs on MTG | -2.1 per 100 songs | yes |
| Beyond wobble: the MTG gain above the largest gap between R0, R1, R2 on that measure | gain +2.5, largest gap 2.5 | no |
| Ahead of Apple on the same songs | -0.1 points, interval -2.9 to +2.8 | no |

**Better: no. Beyond wobble: no. Ahead of Apple: no.**

<!-- tables: end -->

## What can be said

1. **By the rules fixed beforehand, the candidate does not replace the shipped model.** It meets two of letter X4's
   three conditions (more right on MTG at the same share shown, +2.5 points; fewer wrong keys shown on MTG, 19.8
   against 22.0 per 100 songs) and fails the third (it is 0.5 and 0.8 points worse, not better, on the two
   GiantSteps sets). Its MTG gain (2.5) is not larger than the largest gap between three trainings of the shipped
   recipe (2.5). It is not ahead of Apple (-0.1 on MTG).
2. **The recipe, not only the one training, helps on MTG.** Every one of the three student trainings is right on
   more MTG songs than every one of the three shipped-recipe trainings (every song given a key: 62.2 to 63.0
   against 59.1 to 60.8; on average +2.8 points) and shows fewer wrong keys (19.8 to 20.6 per 100 songs against
   20.8 to 22.6). The candidate against R0, the shipped recipe retrained with the same seeds here: 70 songs only C0
   has right, 42 only R0 (p = 0.01). Most of the gain is on minor-labelled songs (+3.8 on average), the half where
   the shipped model trailed Apple.
3. **On the GiantSteps recordings the recipe makes no difference.** Averaged over three trainings, the student
   recipe is within 0.6 points of the shipped recipe on every main measure there, either way. On GTZAN (pop, rock,
   hip-hop and more), the candidate is 1.1 points ahead of the shipped model over every song, not significant (p =
   0.37).
4. **Against Apple, closer but behind.** Pooled over 2,020 shown clips, the candidate is 0.6 points behind Apple
   (interval -2.5 to +1.1, p = 0.52); the shipped model 1.5 behind on 2,016. The candidate's lead on major-labelled
   songs shrinks (+6.5, was +8.2) and its gap on minor-labelled songs closes by more (-3.9, was -6.1). GiantSteps
   Key is where Apple stays clearly ahead (-3.9, interval -7.1 to -0.8). No training of either recipe is ahead of
   Apple pooled.
5. **What the attempt shows about the model.** Labels from a better teacher over three times as much open audio
   moved MTG by two to three points at no cost in size or speed, the first lift on MTG any retraining of this model
   has given (letter X4's versions all landed at about 61.5). It did not move GiantSteps. Why the two Beatport sets
   differ I cannot say from these figures; one reading is that MTG's mix of styles is closer to the open audio than
   GiantSteps' (techno and house heavy) is. That is a guess, not a finding.
6. **Its confidence changed.** The candidate's fitted temperature is 1.07 where the shipped model's is 1.35: taught
   on soft answers, it is less over-sure before calibration. Its share of songs shown stays within a point of the
   shipped model's on every set.

**Plainly**: a modest, real-looking gain on one collection and on average against Apple, none on another. Not
enough, by the bar fixed first, to swap the file. The next step, if wanted, is to test the recipe on dance music no
trial has read yet before trying anything else on top of it.

## The candidate's file, and how to remake it

Not published and not committed. Made and kept outside the repository, as the rules require.

| | |
|---|---|
| File | `deckie-key-f7640840.f16`, 471,196 bytes (235,598 numbers as 16-bit floats, in `kt_x4.folded`'s order, the shipped shape) |
| SHA-256 | `f7640840a1590b5d9417674b68bec009106b73e067fc63c28c46b8e576ee64e1` |
| Pins it would need in `LearnedKey.Model` | name `deckie-key-f7640840`; minor lean `0.05586492144010538`; temperature `1.0693595448131188` |
| Recipe and seed | `kt_x10.py train student 400`: `torch.manual_seed(400)` set after the model is made (its first numbers from torch's default generator, as `kt_x4.py cnn mix` does), numpy `default_rng(0)` for the order, snippets and shifts; two threads; stopped at pass 68 of 120 on the validation recordings |
| Runs in the plain-Swift core | yes, unchanged: `deckie-keyparity --learned` (Swift 6.4.1, Linux) on every tenth clip of the three sets, 270 recordings: the same answer and likeliest key as the Python reference on all 270, no probability more than 0.000005 apart; 0.71 s for a two-minute song with two trainings running beside it (letter X4: half a second) |

To remake it (data fetched again; about 4 hours on 4 cores, most of it the fetch, the teacher and the training):

```bash
export DECKIE_KT_DATA=/path/outside/the/repo/data DECKIE_KT_CACHE=/path/outside/the/repo/cache
```

```bash
python kt_x10.py fetch --jobs 6 && python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 3 && python kt_x10.py feats --jobs 4
```

```bash
python kt_x10.py teacher --jobs 2 && python kt_x10.py train student 400 --threads 2 && python kt_x10.py read --jobs 3 && python kt_x10.py export student 400
```

The software here: Python 3.13, torch 2.15.0 (CPU), numpy 2.5.5, librosa and soundfile from `pip` on Dec 4, 2026.
A remake gives the same file only if the arithmetic runs the same way: the thread count and the library versions
change the last digits, and those change the training path (see the check: the shipped recipe retrained here is
not the shipped file). Compare a remake by its scores, not its hash. The other five runs: `train shipped 400|1|2`
and `train student 1|2`; their files' SHA-256 are in the table of models above.

## What I could not verify

- **That the shipped recipe was remade exactly.** The data are the same (the same 941 + 188 human-labelled
  recordings and the same 2,000 pseudo-labelled clips as the shipped credit list), but R0, trained here with the
  shipped seeds, is not the shipped file: two threads instead of four and other library versions change the
  arithmetic. It lands 1.3 points lower on keys shown and 1.1 higher on shown keys right on MTG, just outside the
  1.0-point check fixed beforehand, so by that rule the candidate is also compared with R0 to R2. I believe the gap
  is the ordinary spread of one training (see the table of runs), but that is not proved.
- **Whether the gain on MTG would hold on new dance music.** MTG has been read by letters X4, X5 and trials X6, X7
  and now this one. The two GiantSteps sets, which went the other way, are the same 604 recordings with two sets of
  labels, so they are one piece of evidence, not two.
- **The teacher's quality on dance music.** It was measured only on the 188 validation recordings (72.3 exact read
  once, 73.4 at twelve shifts), which the teacher's own training used to choose its stopping pass and temperature;
  those figures flatter it.
- **Apple.** Not run here. Its MTG keys are October's recorded readings; its GiantSteps Key and GTZAN keys are key
  trial X9's and X6's (iOS 27.2 in the iPad simulator).
- **The licences of the teacher-labelled audio**, beyond the sources' own records: the Free Music Archive's 2017
  licence field (as letter X4) and the Freesound Loop Dataset's metadata, not checked recording by recording. The
  open points of `DEPENDENCIES.md`, section 13 (credit for CC BY 3.0, uploaders' public-domain statements) apply
  here as they do to the shipped model; using the shipped model's answers as labels adds no new licence question
  that I know of, but that is for the attorney, not me.
- **A phone.** Size and arithmetic are the shipped model's exactly, and the plain-Swift reader runs the file
  unchanged on Linux; no phone or iPad was used.
- **A second round of self-training**, or any other variant: not tried. This is the one attempt, reported before
  any second.
