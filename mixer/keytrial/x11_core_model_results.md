# Key trial X11: the core key model taught by its own reading of open music

Dec 5, 2026. Evaluation only: no audio, data set or trained numbers are committed, and no model file is published.
The rules, the candidate and the measures were written at the top of `kt_x11.py` and pushed before any training was
scored on a test clip. The pooled measure against Apple was added on Dec 4, 2026, also before any score (the first
student was still training). The tables below were made by one run of `kt_x11.py tables`.

## What was tried, and why

The shipped model learned from 941 songs with a human key label and 2,000 open songs labelled by an older reader.
Letters X4 and X5 showed more of the same kind of label did not help. So the model's shape, size and reading were
left alone and only its teaching changed:

- **Teacher.** The shipped model itself read every open clip at 12 pitch shifts (4 semitones down to 7 up), averaged.
  Averaging over shifts makes the teacher steadier than the reader it teaches.
- **Open clips.** 11,537: Free Music Archive 7,888 and netlabel club excerpts 3,649, each under a licence that allows
  this use (sources and licences as recorded in letter X4 and `DEPENDENCIES.md`). Left out: 371 with a human label
  and 74 by artists of validation songs.
- **Student.** A model of the same shape (235,598 numbers, 471,196 bytes as 16-bit floats) trained from scratch on the
  human labels plus the teacher's 24 probabilities (not just its top key) for the 6,976 open clips where the teacher
  shows a key. Twice the shipped training's steps. Read exactly as the shipped model is read.
- **Candidate, named beforehand:** student seed 1. Students 2 and 3 and two fresh trainings of the shipped recipe
  ("X4's recipe", seeds 1 and 2) are there only to show how much one training differs from another.
- **Chosen without test clips:** the pass kept is the best on validation artists; the lean toward minor is letter
  X4's (55.2 percent); the temperature is fitted on validation songs. The temperature search steps in a grid of about
  3 percent, which is why the three students share 1.000 and the two re-trainings share 1.308.

## What can be said in plain words

1. **The candidate is not ahead of Apple.** Over the 2,057 clips of the three sets where it shows a key, it is right on
   73.5 percent and Apple on 74.3: -0.8 points, interval -2.6 to +0.9. Level, as the shipped model is (-1.5, interval
   -3.3 to +0.3).
2. **The teaching seems to help a little, but the test fixed in advance does not confirm it.** Pooled difference to
   Apple: students -0.8, -0.9, -0.1; the shipped recipe -1.5 (the shipped file), -3.1, -2.6. Every student is above
   every training of the shipped recipe on the pooled figure and on MTG. But the gain-or-wobble rule written
   beforehand needed that on MTG and one GiantSteps set, and it holds on MTG only. And the replacement rule fails:
   against the shipped file the candidate is +2.9 on MTG, -0.5 on GiantSteps+, -1.4 on GiantSteps Key. By the rules,
   the candidate does not replace the shipped model.
3. **The shipped file is the best of three trainings of its own recipe.** The two re-trainings are behind Apple (-3.1
   and -2.6, both intervals below zero). So the shipped file sits at the lucky end of its recipe; the students'
   advantage over the recipe (about 1.8 points on average) is larger than their advantage over the shipped file.
4. **One training differs from another by 1.3 to 1.4 points among students and 2.0 to 2.7 among the shipped recipe**
   (shown keys right at the shipped coverage, lowest to highest of three). The students are steadier.
5. **Where the candidate moved.** MTG: every song given a key 63.1 percent right against 60.9 (minor-labelled 64.1
   against 61.4), wrong-mode errors 12.0 per 100 shown keys against 14.0, and slightly more songs shown a key (74.2
   against 73.1 percent). The GiantSteps sets did not move beyond wobble.
6. **The gap to Apple is still in minor-labelled songs** (candidate -4.5, shipped -6.1) and on GiantSteps Key (-4.3
   for both). On major-labelled songs every training is 7 to 9 points ahead of Apple. No lean was changed because of
   these figures.

## The tables

<!-- tables: written by kt_x11.py tables; begin -->

### The main measure: against Apple on MTG, GiantSteps Key and GTZAN together

On the clips with an Apple key where the reader shows a key; kt_x5.compare unchanged. This measure was added on Dec 4, 2026, before any training of this letter was scored on a test clip.

| Reader, and the clips | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **the shipped reader: all three sets** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| the shipped reader: major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| the shipped reader: minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |
| the shipped reader: MTG alone | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| the shipped reader: GiantSteps Key alone | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| the shipped reader: GTZAN alone | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **student 1 (THE CANDIDATE): all three sets** | 2,057 | 73.5 | 74.3 | -0.8 | -2.6 to +0.9 | 165 | 182 | 0.390 |
| student 1 (THE CANDIDATE): major-labelled | 651 | 69.6 | 62.5 | +7.1 | +3.7 to +10.3 | 86 | 40 | under 0.0001 |
| student 1 (THE CANDIDATE): minor-labelled | 1,406 | 75.2 | 79.7 | -4.5 | -6.5 to -2.4 | 79 | 142 | under 0.0001 |
| student 1 (THE CANDIDATE): MTG alone | 942 | 72.5 | 72.5 | 0.0 | -2.8 to +2.9 | 93 | 93 | 1.000 |
| student 1 (THE CANDIDATE): GiantSteps Key alone | 485 | 71.8 | 76.1 | -4.3 | -7.4 to -1.4 | 18 | 39 | 0.0075 |
| student 1 (THE CANDIDATE): GTZAN alone | 630 | 76.2 | 75.6 | +0.6 | -2.5 to +3.8 | 54 | 50 | 0.769 |
| **student 2 (for the wobble only): all three sets** | 2,086 | 72.7 | 73.6 | -0.9 | -2.7 to +0.9 | 181 | 200 | 0.356 |
| student 2 (for the wobble only): major-labelled | 656 | 70.3 | 62.7 | +7.6 | +4.3 to +11.0 | 91 | 41 | under 0.0001 |
| student 2 (for the wobble only): minor-labelled | 1,430 | 73.8 | 78.7 | -4.8 | -7.0 to -2.7 | 90 | 159 | under 0.0001 |
| student 2 (for the wobble only): MTG alone | 965 | 70.8 | 71.3 | -0.5 | -3.5 to +2.4 | 101 | 106 | 0.781 |
| student 2 (for the wobble only): GiantSteps Key alone | 487 | 72.3 | 75.8 | -3.5 | -6.6 to -0.4 | 21 | 38 | 0.036 |
| student 2 (for the wobble only): GTZAN alone | 634 | 76.0 | 75.6 | +0.5 | -2.8 to +3.8 | 59 | 56 | 0.852 |
| **student 3 (for the wobble only): all three sets** | 2,068 | 73.9 | 74.0 | -0.1 | -1.9 to +1.7 | 178 | 180 | 0.958 |
| student 3 (for the wobble only): major-labelled | 654 | 72.2 | 63.5 | +8.7 | +5.4 to +12.2 | 97 | 40 | under 0.0001 |
| student 3 (for the wobble only): minor-labelled | 1,414 | 74.8 | 78.9 | -4.2 | -6.2 to -2.1 | 81 | 140 | under 0.0001 |
| student 3 (for the wobble only): MTG alone | 945 | 72.8 | 71.9 | +1.0 | -1.9 to +3.8 | 101 | 92 | 0.565 |
| student 3 (for the wobble only): GiantSteps Key alone | 488 | 72.7 | 76.0 | -3.3 | -6.4 to -0.4 | 19 | 35 | 0.040 |
| student 3 (for the wobble only): GTZAN alone | 635 | 76.5 | 75.7 | +0.8 | -2.5 to +3.9 | 58 | 53 | 0.704 |
| **X4's recipe trained again, seed 1 (for the wobble only): all three sets** | 2,026 | 71.2 | 74.3 | -3.1 | -5.0 to -1.1 | 175 | 237 | 0.0026 |
| X4's recipe trained again, seed 1 (for the wobble only): major-labelled | 656 | 71.6 | 63.6 | +8.1 | +4.6 to +11.6 | 99 | 46 | under 0.0001 |
| X4's recipe trained again, seed 1 (for the wobble only): minor-labelled | 1,370 | 71.0 | 79.4 | -8.4 | -10.7 to -6.1 | 76 | 191 | under 0.0001 |
| X4's recipe trained again, seed 1 (for the wobble only): MTG alone | 917 | 68.3 | 72.3 | -4.0 | -7.2 to -0.9 | 96 | 133 | 0.017 |
| X4's recipe trained again, seed 1 (for the wobble only): GiantSteps Key alone | 477 | 70.4 | 76.5 | -6.1 | -9.4 to -2.7 | 21 | 50 | 0.0008 |
| X4's recipe trained again, seed 1 (for the wobble only): GTZAN alone | 632 | 76.1 | 75.5 | +0.6 | -2.5 to +4.0 | 58 | 54 | 0.777 |
| **X4's recipe trained again, seed 2 (for the wobble only): all three sets** | 1,993 | 72.2 | 74.8 | -2.6 | -4.5 to -0.7 | 166 | 218 | 0.0092 |
| X4's recipe trained again, seed 2 (for the wobble only): major-labelled | 640 | 72.0 | 64.1 | +8.0 | +4.4 to +11.4 | 95 | 44 | under 0.0001 |
| X4's recipe trained again, seed 2 (for the wobble only): minor-labelled | 1,353 | 72.3 | 79.9 | -7.6 | -9.8 to -5.3 | 71 | 174 | under 0.0001 |
| X4's recipe trained again, seed 2 (for the wobble only): MTG alone | 914 | 69.3 | 72.9 | -3.6 | -6.8 to -0.4 | 98 | 131 | 0.034 |
| X4's recipe trained again, seed 2 (for the wobble only): GiantSteps Key alone | 471 | 73.0 | 77.5 | -4.5 | -7.6 to -1.3 | 18 | 39 | 0.0075 |
| X4's recipe trained again, seed 2 (for the wobble only): GTZAN alone | 608 | 76.0 | 75.7 | +0.3 | -2.8 to +3.6 | 50 | 48 | 0.920 |

- **Verdict.** The candidate is not ahead of Apple on the pooled measure (-0.8 points, interval -2.6 to +0.9). The pooled difference across the three students: -0.8, -0.9, -0.1; across the three trainings of X4's recipe (the shipped file first): -1.5, -3.1, -2.6.
- The shipped numbers read here (Python, spectrogram from soundfile and a 44.1 kHz resample) and by the Swift core (x9_gtzan.tsv) give a different answer on 0 of 836 GTZAN clips.

### Against Apple, on MTG: the keys each reader shows, against Apple's keys on the same clips

| reader | clips shown a key, percent | clips | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | only Deckie right | only Apple right | sign test, p | wrong mode per 100 shown: Deckie | Apple | stated confidence of shown keys | verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| the shipped reader | 73.1 | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 | 14.0 | 12.0 | 76.2 | neither |
| student 1 (THE CANDIDATE) | 74.2 | 942 | 72.5 | 72.5 | 0.0 | -2.8 to +2.9 | 93 | 93 | 1.000 | 12.0 | 11.4 | 76.3 | neither |
| student 2 (for the wobble only) | 76.0 | 965 | 70.8 | 71.3 | -0.5 | -3.5 to +2.4 | 101 | 106 | 0.781 | 13.1 | 11.4 | 76.3 | neither |
| student 3 (for the wobble only) | 74.4 | 945 | 72.8 | 71.9 | +1.0 | -1.9 to +3.8 | 101 | 92 | 0.565 | 12.3 | 11.6 | 76.7 | neither |
| X4's recipe trained again, seed 1 (for the wobble only) | 72.2 | 917 | 68.3 | 72.3 | -4.0 | -7.2 to -0.9 | 96 | 133 | 0.017 | 16.5 | 12.1 | 76.4 | neither |
| X4's recipe trained again, seed 2 (for the wobble only) | 72.0 | 914 | 69.3 | 72.9 | -3.6 | -6.8 to -0.4 | 98 | 131 | 0.034 | 15.2 | 11.1 | 75.6 | neither |

### On the three sets

| reader | set | key shown, percent | shown keys right | home note only, percent | not sure, percent | every song given a key: exact | major | minor | home note right | mode right when the home note is right: major-labelled | minor-labelled | shown keys right at the shipped reader's coverage |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| the shipped reader | MTG, 1,270 | 73.1 | 69.9 | 9.8 | 17.1 | 60.9 | 59.8 | 61.4 | 75.0 | 76.2 | 83.7 | 69.9 |
| the shipped reader | GiantSteps+, 468 | 83.8 | 89.3 | 3.2 | 13.0 | 79.9 | 69.0 | 81.5 | 83.3 | 88.9 | 96.8 | 89.3 |
| the shipped reader | GiantSteps Key, 604 | 80.0 | 73.1 | 5.1 | 14.9 | 63.6 | 41.9 | 67.5 | 69.5 | 68.4 | 95.0 | 73.1 |
| student 1 (THE CANDIDATE) | MTG, 1,270 | 74.2 | 72.5 | 9.8 | 16.1 | 63.1 | 60.6 | 64.1 | 76.1 | 77.0 | 85.5 | 72.8 |
| student 1 (THE CANDIDATE) | GiantSteps+, 468 | 83.3 | 89.0 | 3.8 | 12.8 | 79.9 | 67.2 | 81.7 | 83.1 | 86.7 | 97.4 | 88.8 |
| student 1 (THE CANDIDATE) | GiantSteps Key, 604 | 80.3 | 71.8 | 4.5 | 15.2 | 64.2 | 45.2 | 67.7 | 70.0 | 68.9 | 95.6 | 71.6 |
| student 2 (for the wobble only) | MTG, 1,270 | 76.0 | 70.8 | 9.3 | 14.7 | 61.9 | 59.1 | 63.1 | 74.8 | 76.0 | 85.8 | 71.7 |
| student 2 (for the wobble only) | GiantSteps+, 468 | 84.2 | 89.6 | 4.7 | 11.1 | 80.1 | 69.0 | 81.7 | 83.3 | 90.9 | 96.8 | 89.8 |
| student 2 (for the wobble only) | GiantSteps Key, 604 | 80.6 | 72.3 | 6.1 | 13.2 | 64.2 | 43.0 | 68.1 | 69.5 | 72.7 | 95.3 | 72.7 |
| student 3 (for the wobble only) | MTG, 1,270 | 74.4 | 72.8 | 10.5 | 15.1 | 63.1 | 60.9 | 64.0 | 75.7 | 76.8 | 86.3 | 73.1 |
| student 3 (for the wobble only) | GiantSteps+, 468 | 83.5 | 90.3 | 5.1 | 11.3 | 80.1 | 70.7 | 81.5 | 83.3 | 87.2 | 97.4 | 90.1 |
| student 3 (for the wobble only) | GiantSteps Key, 604 | 80.8 | 72.7 | 6.0 | 13.2 | 63.9 | 45.2 | 67.3 | 69.4 | 70.0 | 95.8 | 73.1 |
| X4's recipe trained again, seed 1 (for the wobble only) | MTG, 1,270 | 72.2 | 68.3 | 11.3 | 16.5 | 58.6 | 60.6 | 57.7 | 75.0 | 77.7 | 78.2 | 67.9 |
| X4's recipe trained again, seed 1 (for the wobble only) | GiantSteps+, 468 | 82.7 | 87.3 | 4.7 | 12.6 | 77.6 | 67.2 | 79.0 | 81.6 | 88.6 | 95.9 | 87.0 |
| X4's recipe trained again, seed 1 (for the wobble only) | GiantSteps Key, 604 | 79.0 | 70.4 | 6.1 | 14.9 | 61.4 | 41.9 | 65.0 | 68.2 | 68.4 | 93.5 | 70.4 |
| X4's recipe trained again, seed 2 (for the wobble only) | MTG, 1,270 | 72.0 | 69.3 | 11.0 | 17.0 | 59.7 | 60.4 | 59.4 | 75.3 | 78.2 | 79.8 | 69.0 |
| X4's recipe trained again, seed 2 (for the wobble only) | GiantSteps+, 468 | 80.8 | 89.2 | 5.1 | 14.1 | 79.7 | 69.0 | 81.2 | 84.2 | 88.9 | 95.4 | 88.8 |
| X4's recipe trained again, seed 2 (for the wobble only) | GiantSteps Key, 604 | 78.0 | 73.0 | 5.8 | 16.2 | 64.4 | 45.2 | 67.9 | 71.2 | 70.0 | 93.8 | 72.9 |

### The verdicts fixed in advance

- **The replacement rule.** The candidate against the shipped reader, shown keys right at the shipped reader's coverage: +2.9 on MTG, -0.5 on GiantSteps+, -1.4 on GiantSteps Key: it would not replace the shipped reader by the rule.
- **Gain or wobble.** On the same figure, lowest to highest among the three students / among the three trainings of X4's recipe: MTG 1.4 / 2.0 points; GiantSteps+ 1.3 / 2.3 points; GiantSteps Key 1.4 / 2.7 points. All three students above all three of X4's recipe: MTG yes, GiantSteps+ no, GiantSteps Key no. A difference between the candidate and the shipped reader is not more than one training's variation.

### The trainings

THE LEAN 55.2 percent minor. Open clips the teacher read: 11537 (Free Music Archive 7888, netlabel club excerpts 3649; left out: {'has a human label': 371, 'by an artist of a validation song': 74}). The teacher shows a key on 6976 of them (Free Music Archive 5114, club 1862); those are the student's open recordings.

| training | command | training recordings | passes | pass kept | exact on the validation artists at that pass | minutes | training mix, percent minor | temperature | SHA-256 of its numbers as 16-bit floats (471,196 bytes) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| student 1 (THE CANDIDATE) | `python kt_x11.py train student 1 --threads 4` | 7917 | 90 | 50 | 71.8 | 109 | 56.3 | 1.000 | `f67ab04d663857e9f95ccdbd834238f2745800d04be732c1834a9a2a6a930624` |
| student 2 (for the wobble only) | `python kt_x11.py train student 2 --threads 4` | 7917 | 90 | 56 | 73.4 | 102 | 56.3 | 1.000 | `80797597441fd352fc20c2f8e7dda8a3b5c8e269821d16f7033d0b7e616a3ba4` |
| student 3 (for the wobble only) | `python kt_x11.py train student 3 --threads 4` | 7917 | 90 | 88 | 73.4 | 98 | 56.3 | 1.000 | `7dd357357734937ca6cbb0b9fe9a5317184171b6403c3df94ca3126283b90efa` |
| X4's recipe trained again, seed 1 (for the wobble only) | `python kt_x11.py train base 1 --threads 4` | 2941 | 120 | 88 | 70.7 | 52 | 52.4 | 1.308 | `c2deb0e4cb804740fab1ffe9a657b4ec51641ee53ecc52d0d29257498cad1c3f` |
| X4's recipe trained again, seed 2 (for the wobble only) | `python kt_x11.py train base 2 --threads 4` | 2941 | 120 | 80 | 69.7 | 50 | 52.4 | 1.308 | `e7aac2bbe5d75c99bac4518bd29fe5c8293287edf13296d7db5487d328988b0b` |


<!-- tables: end -->

## To remake the candidate

`python kt_x11.py teach`, then `python kt_x11.py train student 1 --threads 4` (seed 1), then
`python kt_x11.py read student 1`, `python kt_x11.py gtzan <folder x9_fetch.sh filled>` and `python kt_x11.py tables`,
with `DECKIE_KT_DATA` and `DECKIE_KT_CACHE` set as for letter X4. SHA-256 of the candidate's numbers as 16-bit floats
(471,196 bytes): `f67ab04d663857e9f95ccdbd834238f2745800d04be732c1834a9a2a6a930624`. The file exists only in this
session's cache. Training on four CPU threads was not checked to give the same bytes on another machine.

Per-clip sheets for the candidate (id, label, 24 probabilities): `x11_probs_mtg.tsv`, `x11_probs_gsplus.tsv`,
`x11_probs_gs.tsv`, `x11_probs_gtzan.tsv`.

## What could not be verified

- **The Swift core.** The candidate was read by the Python copy of the core's arithmetic, not by the core. That copy
  gives the shipped model's answers exactly on GTZAN (0 of 836 differ from the core's sheet). The candidate has the
  shipped model's shape, so its size and speed are the same; this was not run on a phone.
- **What caused the students' edge.** They had more open clips, soft teaching and twice the steps at once. No training
  separates the three.
- **MTG is not a fresh test.** It was looked at in letters X4 and X5. GTZAN and Apple's GiantSteps keys are new to this
  model family, but GTZAN is thirty-second clips of mostly non-club music.
- **The shipped training's start.** In letter X4 the model was created before the seed was set, so the shipped file
  cannot be remade bit for bit; the two "X4's recipe" trainings here set the seed first.
- **A small leak in letter X4, not here.** X4's open pool included the 371 human-labelled Free Music Archive songs.
  They are left out here.
- **Only three trainings a side.** The spread figures are rough.
