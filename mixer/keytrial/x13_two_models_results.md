# Key trial X13: two models in place of one

Dated Dec 5, 2026. The owner proposed on Dec 4 that Deckie's key reader be two models instead of one. This trial
builds two such designs and scores them beside the present one-model design and beside Apple's key reader on the
same songs. Script: `kt_x13.py`; both designs, the seeds, the candidates, the measures and what counts were fixed
at its top and committed (512d4c3) before any training ran; design A's judge was chosen on the validation
recordings and committed (c9e1211) before any test set was read for either design. **Evaluation only: no audio,
data set or trained number is committed, and no model file is published.**

Terms: the *home note* is the note a song rests on (the A of A minor); the *mode* is major or minor; a *shown key*
is one the reader is at least half sure of (the shipped threshold, 0.5); *pooled* means MTG, GiantSteps Key and
GTZAN together (2,711 clips, 2,709 with an Apple key); *balanced* is the mean of the major-labelled and the
minor-labelled figure.

## In plain words

**Neither design puts Deckie ahead of Apple. One hears the mode a little better and shows fewer wrong keys; the
other, the proposal as written, is clearly worse.**

- **Design A (the shipped model names the home note, a second model judges the mode).** When the home note is
  right, the mode is right on 85.8 percent balanced (three trainings: 86.2, 85.4, 85.8) against 84.2 for the
  shipped recipe trained three times here (84.9, 83.7, 84.1) and 84.7 for the published file. By the rule fixed
  beforehand that is "hears the mode better" (+1.6, more than the larger spread, 1.2). The gain is on
  minor-labelled clips (88.1 against 84.6) and on MTG and GTZAN; on GiantSteps Key there is none (81.9 against
  81.8). Against Apple, on the songs where it shows a key, the candidate is **1.3 points behind** (73.4 against
  74.7 percent right; interval 3.2 behind to 0.7 ahead): level, not ahead. The published file is 1.5 behind. It
  shows a key on slightly fewer songs (73.1 percent against 74.4) and fewer wrong keys (19.4 per 100 songs against
  20.3).
- **Design B (one model taught only major, one only minor, the more confident answers).** Read as written, it
  shows a key on 53 percent of songs, is right on 58.5 percent of those, and is **13.8 points behind Apple**. With
  the two confidences made comparable in the fairest way found (below), it is **6.2 points behind Apple**
  (interval 8.4 to 4.0 behind), hears the mode worse than the present model (81.9 balanced against 84.2), and
  shows more wrong keys (22.6 per 100 songs against 20.3). All three trainings agree.
- **What the split itself is worth: nothing that could be measured.** A judge taught on exactly what the shipped
  model was taught (so that only the split differs) hears the mode no better than the shipped model (84.4 against
  84.7; one training). Design A's gain came with what its chosen judge was taught on: the shipped model's own
  labels on 6,862 more open recordings, and the made twins. Key trial X10 gave those same labels to one model of
  the present size and landed 0.6 behind Apple; design A's three trainings land 1.3, 0.4 and 0.7 behind, at twice
  the size and twice the model's reading time.
- **Cost.** Either design is two files of about 470,000 bytes (940,000 against 471,196) and twice the model's
  reading time. Design A also needs the spectrogram 148 bands wide instead of 126.

So: splitting the job does not make the mode better heard; feeding the mode more does, a little, and it does so
as well in one model. The proposal as written fails for a reason that is not a matter of tuning (see "What can be
said").

## What I built, and why

**The data and the set-up are key trial X10's**, fetched again here on Dec 5, 2026 by the scripts in this folder,
every file checked: the three test sets and GTZAN; 1,129 human-labelled recordings we may train on (941 for
training, 188 of other uploaders and artists held out as the validation recordings: 76 major, 112 minor); the
8,352 openly licensed Free Music Archive clips (8,332 readable, as in letter X4) and the Freesound loops without
a human key. The published file read here gives key trial X10's sheet of it to the last printed digit, and the
shipped recipe retrained here lands 0.1 point from it on MTG (the check, first table).

**Design A, home note then mode.**

- *The home note* is the shipped model's own: for each of the twelve notes, its major key's probability plus its
  minor key's. I did not train a new twelve-answer model: the home note is not where the two designs differ, a
  new model of the same shape on the same recordings would learn it again at a second model's cost, and keeping
  the published file means any change in the answers is the judge's doing alone.
- *The judge* is a second model with two answers. It sees the recording with the spectrogram's window moved so
  that the named home note is always the note A (the lowest band of the window and every 24th above). The cached
  spectrogram has 148 bands, enough for all twelve moves with no band wrapping round. In training the home note
  is the label's; in reading it is the shipped model's likeliest.
- *Its size* is the shipped model's but for the last layer. The first cycle should test the split, not a smaller
  model at the same time.
- *Equal numbers.* Every batch holds as much major as minor, so the judge has no lean of its own. The lean is
  added afterwards as the shipped one (55.2 percent minor, `x4_lean.json`; +0.21 on its minor answer), then one
  temperature fitted on the validation recordings.
- *What it is taught on.* Two judges were trained and one chosen on the validation recordings:
  - **J1, fed as the shipped recipe is**: the shipped recipe's own list (941 human-labelled recordings, the same
    2,000 open clips labelled by the untrained reader). It differs from the shipped model in the split alone.
  - **J2, fed for the mode**: the 941 human-labelled recordings; the 1,200 made twin pairs of key trial X8 (each
    pair one piece in a major and in a minor scale on the same home note, nothing else different; the generator
    was usable when this trial began, at commit aab1576; it is now on `main` unchanged);
    and the 6,862 open recordings the shipped model labels as in key trial X10 (5,114 Free Music Archive clips,
    1,748 loops), each at the teacher's home note with the teacher's share of minor as a soft target. The
    untrained reader's 2,000 labels are left out: letter X4 found them weakest on the mode.
  - On the 188 validation recordings, at the true home note, read as shipped: J1 85.4 percent balanced, **J2
    87.8**. J2 is design A's judge (`x13_choice.json`); it was then trained at two more seeds.
- *The 24 probabilities* are the shipped model's, with the likeliest home note's share divided between its major
  and minor key by the judge. Only that note can hold a key of 0.5 or more, so the judge runs once a song.

**Design B, the proposal as written.** Two models of the present shape with twelve answers each. One is taught
only on the major-labelled recordings of the shipped recipe's list (430 human-labelled, 969 of the untrained
reader's), the other only on the minor-labelled ones (511 and 1,031). Everything else is the shipped recipe.

- *B literal*: each model's confidence is calibrated on validation recordings of its own mode; the more confident
  model's key is the answer.
- *B joint, the fair run and the candidate.* A model that has never heard the other mode cannot say "this is not
  mine": on a minor song the major model still names a note, often with high confidence. What can be compared is
  how strongly each model's scores respond at all. The two models' scores are laid side by side as 24 and three
  numbers (a temperature for each model and one offset between them) are fitted on the validation recordings of
  both modes, weighed to the shipped lean. No test clip is used.

**Seeds.** Each design and the shipped recipe at three seeds (key trial X10's). The candidates were named
beforehand: A0 (the published file with judge J2, seed 0) and B0 (joint, seed 0).

**What each model was taught on, by source and licence** (`kt_x13.py sources`; the list with titles and pages
names people and stays outside the repository, as for X4 and X10):

| Used by | Source | Licence | Recordings |
|---|---|---|---:|
| every model | Free Music Archive, FMAK human key (labels CC BY 4.0) | CC BY 322, CC0 24, public domain 2 | 348 |
| every model | Freesound Loop Dataset, human key | CC BY 3.0 228, CC0 1.0 317 | 545 |
| every model | Open Well-Tempered Clavier, Book 1, key from the title | public domain | 48 |
| validation only (stopping pass, temperatures, the judge's choice) | FMAK songs and Freesound loops with a human key | CC BY 126, CC0 62 | 188 |
| the shipped recipe, design B, J1 | Free Music Archive clips labelled by the untrained reader | CC BY 1,717, CC0 212, public domain 71 | 2,000 |
| J2 (design A's judge) | Free Music Archive clips labelled by the shipped model | CC BY 4,328, CC0 579, public domain 207 | 5,114 |
| J2 | Freesound loops without a human key, labelled by the shipped model | CC BY 785, CC0 963 | 1,748 |
| J2 | made twins, synthesised by `kt_x8_made.py`; no outside sound | the repository's | 2,400 pieces |

Left out of J2's teacher-labelled recordings: 5,956 where the shipped model shows no key, 2,449 by a validation
uploader or artist. The test sets (MTG, GiantSteps, GTZAN) are used for nothing but the scores below.

**The run.** Thirteen trainings on four processor cores, about seven and a half hours; none failed or was
repeated. The session's worker process restarted once after the last training had finished and every reader had
been read; nothing was lost.

<!-- tables: written by kt_x13.py tables; begin -->

### The check before the comparison

The published file read here against key trial X10's sheet of it, over the four sets: the largest difference in any probability is 0.000000 (the same reading).

| On MTG, 1,270 | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |
|---|---:|---:|---:|
| every song given a key: exact | 60.9 | 61.0 | +0.1 |
| shown keys right | 69.9 | 69.3 | -0.6 |
| a key shown, percent of songs | 73.1 | 74.2 | +1.1 |

R0 is within 1.0 point of the published file on every song given a key: the set-up is the shipped one.

### Each reader on each set: the mode when the home note is right, and every clip given a key

Every clip is given its likeliest key for the columns from "Every song given a key" on; the first three columns use the 0.5 rule. Apple gives every clip a key.

**Pooled: MTG, GiantSteps Key and GTZAN, 2,711**

| Reader | A key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Every song given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | The same: minor-labelled | The same: balanced |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 74.4 | 72.8 | 20.3 | 63.2 | 63.3 | 63.2 | 73.9 | 82.2 | 87.1 | 84.7 |
| R0: the shipped recipe retrained, seed 0 | 75.5 | 71.7 | 21.4 | 63.4 | 64.9 | 62.7 | 74.5 | 84.2 | 85.5 | 84.9 |
| R1: seed 1 | 74.8 | 71.3 | 21.5 | 62.0 | 63.9 | 61.1 | 74.0 | 83.5 | 83.9 | 83.7 |
| R2: seed 2 | 74.1 | 72.0 | 20.7 | 62.4 | 63.3 | 62.1 | 74.1 | 83.9 | 84.4 | 84.1 |
| **Design A candidate (A0)**: S with the judge fed for the mode, seed 0 | 73.1 | 73.4 | 19.4 | 63.9 | 65.4 | 63.2 | 73.8 | 85.4 | 87.0 | 86.2 |
| A1: the same, seed 1 | 73.2 | 74.3 | 18.8 | 64.3 | 63.3 | 64.7 | 74.2 | 82.0 | 88.8 | 85.4 |
| A2: the same, seed 2 | 72.7 | 74.1 | 18.8 | 64.4 | 64.2 | 64.5 | 74.3 | 83.2 | 88.4 | 85.8 |
| AX: S with the judge fed as the shipped recipe is (not chosen), seed 0 | 72.2 | 72.3 | 20.0 | 62.2 | 65.1 | 60.8 | 73.8 | 84.7 | 84.0 | 84.4 |
| **Design B candidate (B0)**: joint, seed 0 | 70.5 | 68.0 | 22.6 | 58.5 | 61.2 | 57.2 | 72.7 | 87.0 | 77.7 | 82.3 |
| B1: joint, seed 1 | 70.7 | 68.2 | 22.5 | 59.1 | 64.3 | 56.8 | 73.2 | 85.6 | 78.4 | 82.0 |
| B2: joint, seed 2 | 70.7 | 67.3 | 23.1 | 58.3 | 62.5 | 56.4 | 73.0 | 85.1 | 77.5 | 81.3 |
| BL0: design B literal, seed 0 | 53.4 | 58.5 | 22.2 | 49.2 | 70.8 | 39.6 | 70.9 | 92.7 | 57.8 | 75.2 |
| BL1: literal, seed 1 | 53.8 | 60.2 | 21.4 | 49.8 | 69.0 | 41.2 | 70.2 | 90.2 | 61.2 | 75.7 |
| BL2: literal, seed 2 | 53.0 | 56.6 | 23.0 | 48.2 | 71.8 | 37.7 | 70.5 | 93.2 | 55.7 | 74.5 |
| Mean of R0 to R2 (the shipped recipe retrained) | 74.8 | 71.7 | 21.2 | 62.6 | 64.0 | 62.0 | 74.2 | 83.9 | 84.6 | 84.2 |
| Range of R0 to R2 | 1.4 | 0.7 | 0.7 | 1.4 | 1.5 | 1.7 | 0.5 | 0.7 | 1.6 | 1.2 |
| Mean of A0 to A2 (design A) | 73.0 | 73.9 | 19.0 | 64.2 | 64.3 | 64.1 | 74.1 | 83.5 | 88.1 | 85.8 |
| Range of A0 to A2 | 0.6 | 0.9 | 0.6 | 0.6 | 2.0 | 1.5 | 0.4 | 3.4 | 1.9 | 0.8 |
| Mean of B0 to B2 (design B joint) | 70.7 | 67.8 | 22.7 | 58.6 | 62.7 | 56.8 | 73.0 | 85.9 | 77.9 | 81.9 |
| Range of B0 to B2 | 0.2 | 0.9 | 0.7 | 0.8 | 3.1 | 0.9 | 0.6 | 1.9 | 1.0 | 1.0 |
| Mean of BL0 to BL2 (design B literal) | 53.4 | 58.5 | 22.2 | 49.1 | 70.6 | 39.5 | 70.5 | 92.0 | 58.3 | 75.1 |
| Range of BL0 to BL2 | 0.8 | 3.6 | 1.6 | 1.6 | 2.7 | 3.5 | 0.7 | 3.0 | 5.5 | 1.3 |
| Apple (2,709 clips it gave a key) | 100.0 | 67.8 | 32.2 | 67.8 | 58.0 | 72.2 | 77.4 | 77.1 | 92.2 | 84.6 |

**MTG, 1,270**

| Reader | A key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Every song given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | The same: minor-labelled | The same: balanced |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 73.1 | 69.9 | 22.0 | 60.9 | 59.8 | 61.4 | 75.0 | 76.2 | 83.7 | 80.0 |
| R0: the shipped recipe retrained, seed 0 | 74.2 | 69.3 | 22.8 | 61.0 | 61.4 | 60.9 | 75.0 | 79.0 | 82.4 | 80.7 |
| R1: seed 1 | 72.4 | 68.4 | 22.8 | 58.8 | 61.1 | 57.8 | 74.9 | 78.1 | 78.7 | 78.4 |
| R2: seed 2 | 72.6 | 69.0 | 22.5 | 59.5 | 60.1 | 59.3 | 75.4 | 77.9 | 79.5 | 78.7 |
| **Design A candidate (A0)**: S with the judge fed for the mode, seed 0 | 71.0 | 70.5 | 20.9 | 61.2 | 63.5 | 60.2 | 74.7 | 81.7 | 82.0 | 81.8 |
| A1: the same, seed 1 | 71.1 | 72.9 | 19.3 | 62.5 | 58.5 | 64.3 | 75.4 | 74.6 | 86.7 | 80.7 |
| A2: the same, seed 2 | 70.4 | 72.1 | 19.6 | 62.0 | 60.6 | 62.7 | 75.4 | 77.0 | 84.8 | 80.9 |
| AX: S with the judge fed as the shipped recipe is (not chosen), seed 0 | 70.1 | 69.3 | 21.5 | 58.9 | 62.4 | 57.4 | 74.6 | 80.1 | 78.5 | 79.3 |
| **Design B candidate (B0)**: joint, seed 0 | 69.7 | 62.6 | 26.1 | 54.2 | 59.3 | 51.9 | 73.4 | 83.9 | 69.7 | 76.8 |
| B1: joint, seed 1 | 69.4 | 61.3 | 26.9 | 53.3 | 61.9 | 49.5 | 73.3 | 81.8 | 68.5 | 75.2 |
| B2: joint, seed 2 | 68.7 | 60.7 | 27.0 | 53.0 | 60.6 | 49.7 | 73.3 | 81.5 | 68.2 | 74.9 |
| BL0: design B literal, seed 0 | 53.9 | 48.8 | 27.6 | 43.8 | 72.8 | 31.1 | 72.8 | 93.0 | 44.1 | 68.6 |
| BL1: literal, seed 1 | 54.7 | 50.8 | 26.9 | 44.3 | 69.4 | 33.3 | 72.1 | 89.3 | 47.7 | 68.5 |
| BL2: literal, seed 2 | 54.0 | 46.5 | 28.9 | 42.4 | 72.5 | 29.3 | 72.7 | 92.7 | 41.7 | 67.2 |
| Mean of R0 to R2 (the shipped recipe retrained) | 73.0 | 68.9 | 22.7 | 59.8 | 60.9 | 59.3 | 75.1 | 78.3 | 80.2 | 79.3 |
| Range of R0 to R2 | 1.8 | 0.9 | 0.3 | 2.2 | 1.3 | 3.1 | 0.5 | 1.1 | 3.7 | 2.3 |
| Mean of A0 to A2 (design A) | 70.8 | 71.8 | 19.9 | 61.9 | 60.9 | 62.4 | 75.2 | 77.7 | 84.5 | 81.1 |
| Range of A0 to A2 | 0.7 | 2.4 | 1.7 | 1.3 | 4.9 | 4.1 | 0.7 | 7.1 | 4.7 | 1.2 |
| Mean of B0 to B2 (design B joint) | 69.2 | 61.5 | 26.6 | 53.5 | 60.6 | 50.4 | 73.3 | 82.4 | 68.8 | 75.6 |
| Range of B0 to B2 | 1.0 | 1.9 | 0.9 | 1.2 | 2.6 | 2.4 | 0.1 | 2.3 | 1.5 | 1.9 |
| Mean of BL0 to BL2 (design B literal) | 54.2 | 48.7 | 27.8 | 43.5 | 71.6 | 31.2 | 72.5 | 91.7 | 44.5 | 68.1 |
| Range of BL0 to BL2 | 0.9 | 4.3 | 2.0 | 1.8 | 3.4 | 4.0 | 0.7 | 3.7 | 6.0 | 1.4 |
| Apple (1,270 clips it gave a key) | 100.0 | 65.2 | 34.8 | 65.2 | 41.5 | 75.6 | 76.4 | 58.6 | 95.8 | 77.2 |

**GiantSteps Key, 604**

| Reader | A key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Every song given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | The same: minor-labelled | The same: balanced |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 80.0 | 73.1 | 21.5 | 63.6 | 41.9 | 67.5 | 69.5 | 68.4 | 95.0 | 81.7 |
| R0: the shipped recipe retrained, seed 0 | 80.0 | 70.8 | 23.3 | 64.1 | 44.1 | 67.7 | 70.2 | 69.5 | 94.8 | 82.1 |
| R1: seed 1 | 79.0 | 70.2 | 23.5 | 62.3 | 41.9 | 65.9 | 69.2 | 68.4 | 93.4 | 80.9 |
| R2: seed 2 | 78.5 | 73.2 | 21.0 | 63.9 | 45.2 | 67.3 | 70.7 | 71.2 | 93.5 | 82.3 |
| **Design A candidate (A0)**: S with the judge fed for the mode, seed 0 | 79.1 | 72.6 | 21.7 | 63.6 | 41.9 | 67.5 | 69.5 | 68.4 | 95.0 | 81.7 |
| A1: the same, seed 1 | 79.6 | 72.6 | 21.9 | 64.2 | 41.9 | 68.3 | 69.5 | 68.4 | 96.1 | 82.3 |
| A2: the same, seed 2 | 78.5 | 72.6 | 21.5 | 63.9 | 40.9 | 68.1 | 69.7 | 67.9 | 95.3 | 81.6 |
| AX: S with the judge fed as the shipped recipe is (not chosen), seed 0 | 79.0 | 71.7 | 22.4 | 62.7 | 43.0 | 66.3 | 69.5 | 69.0 | 93.6 | 81.3 |
| **Design B candidate (B0)**: joint, seed 0 | 76.5 | 70.1 | 22.8 | 62.4 | 40.9 | 66.3 | 72.4 | 69.1 | 88.7 | 78.9 |
| B1: joint, seed 1 | 77.3 | 69.8 | 23.3 | 62.9 | 40.9 | 66.9 | 70.7 | 69.1 | 91.9 | 80.5 |
| B2: joint, seed 2 | 76.5 | 69.7 | 23.2 | 61.4 | 39.8 | 65.4 | 71.0 | 64.9 | 89.8 | 77.3 |
| BL0: design B literal, seed 0 | 53.3 | 60.9 | 20.9 | 51.7 | 47.3 | 52.4 | 68.0 | 77.2 | 75.7 | 76.4 |
| BL1: literal, seed 1 | 53.0 | 61.9 | 20.2 | 50.7 | 45.2 | 51.7 | 64.4 | 76.4 | 79.0 | 77.7 |
| BL2: literal, seed 2 | 50.5 | 58.4 | 21.0 | 49.5 | 46.2 | 50.1 | 66.7 | 76.8 | 73.8 | 75.3 |
| Mean of R0 to R2 (the shipped recipe retrained) | 79.1 | 71.4 | 22.6 | 63.4 | 43.7 | 67.0 | 70.0 | 69.7 | 93.9 | 81.8 |
| Range of R0 to R2 | 1.5 | 3.0 | 2.5 | 1.8 | 3.2 | 1.8 | 1.5 | 2.8 | 1.4 | 1.4 |
| Mean of A0 to A2 (design A) | 79.1 | 72.6 | 21.7 | 63.9 | 41.6 | 68.0 | 69.6 | 68.2 | 95.5 | 81.9 |
| Range of A0 to A2 | 1.2 | 0.0 | 0.3 | 0.7 | 1.1 | 0.8 | 0.2 | 0.6 | 1.1 | 0.7 |
| Mean of B0 to B2 (design B joint) | 76.8 | 69.9 | 23.1 | 62.3 | 40.5 | 66.2 | 71.4 | 67.7 | 90.2 | 78.9 |
| Range of B0 to B2 | 0.8 | 0.4 | 0.5 | 1.5 | 1.1 | 1.6 | 1.7 | 4.2 | 3.2 | 3.2 |
| Mean of BL0 to BL2 (design B literal) | 52.3 | 60.4 | 20.7 | 50.6 | 46.2 | 51.4 | 66.4 | 76.8 | 76.2 | 76.5 |
| Range of BL0 to BL2 | 2.8 | 3.5 | 0.8 | 2.2 | 2.2 | 2.3 | 3.6 | 0.8 | 5.3 | 2.4 |
| Apple (603 clips it gave a key) | 100.0 | 71.5 | 28.5 | 71.5 | 37.6 | 77.6 | 76.0 | 60.3 | 99.0 | 79.7 |

**GTZAN, 837**

| Reader | A key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Every song given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | The same: minor-labelled | The same: balanced |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 72.3 | 76.9 | 16.7 | 66.4 | 72.6 | 61.8 | 75.5 | 91.3 | 85.2 | 88.3 |
| R0: the shipped recipe retrained, seed 0 | 74.2 | 76.0 | 17.8 | 66.5 | 74.0 | 60.9 | 76.8 | 92.7 | 81.7 | 87.2 |
| R1: seed 1 | 75.5 | 76.3 | 17.9 | 66.5 | 72.6 | 62.0 | 76.1 | 92.3 | 83.6 | 87.9 |
| R2: seed 2 | 73.1 | 75.7 | 17.8 | 65.8 | 71.5 | 61.6 | 74.8 | 93.1 | 84.0 | 88.5 |
| **Design A candidate (A0)**: S with the judge fed for the mode, seed 0 | 72.0 | 78.4 | 15.5 | 68.1 | 73.4 | 64.1 | 75.6 | 92.7 | 87.9 | 90.3 |
| A1: the same, seed 1 | 71.8 | 77.9 | 15.9 | 67.0 | 74.0 | 61.8 | 75.7 | 92.4 | 85.2 | 88.8 |
| A2: the same, seed 2 | 71.9 | 78.2 | 15.7 | 68.3 | 74.0 | 64.1 | 76.0 | 92.7 | 87.6 | 90.2 |
| AX: S with the judge fed as the shipped recipe is (not chosen), seed 0 | 70.6 | 77.2 | 16.1 | 66.7 | 73.7 | 61.3 | 75.6 | 92.7 | 84.4 | 88.5 |
| **Design B candidate (B0)**: joint, seed 0 | 67.5 | 74.7 | 17.1 | 62.1 | 68.4 | 57.4 | 71.8 | 93.9 | 80.8 | 87.3 |
| B1: joint, seed 1 | 68.0 | 77.7 | 15.2 | 65.1 | 72.9 | 59.2 | 74.9 | 92.6 | 82.2 | 87.4 |
| B2: joint, seed 2 | 69.7 | 75.3 | 17.2 | 64.0 | 70.4 | 59.2 | 74.0 | 93.0 | 81.5 | 87.3 |
| BL0: design B literal, seed 0 | 52.9 | 71.8 | 14.9 | 55.8 | 74.8 | 41.4 | 70.0 | 95.4 | 65.0 | 80.2 |
| BL1: literal, seed 1 | 53.0 | 73.9 | 13.9 | 57.7 | 74.8 | 44.7 | 71.3 | 93.8 | 68.9 | 81.3 |
| BL2: literal, seed 2 | 53.2 | 71.0 | 15.4 | 56.2 | 77.6 | 39.9 | 70.0 | 96.9 | 64.0 | 80.4 |
| Mean of R0 to R2 (the shipped recipe retrained) | 74.3 | 76.0 | 17.8 | 66.3 | 72.7 | 61.5 | 75.9 | 92.7 | 83.1 | 87.9 |
| Range of R0 to R2 | 2.4 | 0.6 | 0.1 | 0.7 | 2.5 | 1.1 | 2.0 | 0.9 | 2.3 | 1.3 |
| Mean of A0 to A2 (design A) | 71.9 | 78.2 | 15.7 | 67.8 | 73.8 | 63.3 | 75.8 | 92.6 | 86.9 | 89.8 |
| Range of A0 to A2 | 0.2 | 0.6 | 0.4 | 1.3 | 0.6 | 2.3 | 0.4 | 0.3 | 2.7 | 1.5 |
| Mean of B0 to B2 (design B joint) | 68.4 | 75.9 | 16.5 | 63.8 | 70.5 | 58.6 | 73.6 | 93.2 | 81.5 | 87.3 |
| Range of B0 to B2 | 2.2 | 3.0 | 2.0 | 3.0 | 4.4 | 1.9 | 3.1 | 1.3 | 1.4 | 0.1 |
| Mean of BL0 to BL2 (design B literal) | 53.0 | 72.2 | 14.7 | 56.6 | 75.7 | 42.0 | 70.5 | 95.3 | 66.0 | 80.7 |
| Range of BL0 to BL2 | 0.2 | 2.9 | 1.6 | 1.9 | 2.8 | 4.8 | 1.3 | 3.1 | 5.0 | 1.1 |
| Apple (836 clips it gave a key) | 100.0 | 69.1 | 30.9 | 69.1 | 80.9 | 60.2 | 79.9 | 97.0 | 77.9 | 87.5 |

**GiantSteps+, 468 (not pooled)**

| Reader | A key shown, percent of songs | Shown keys right | Wrong keys shown per 100 songs | Every song given a key: exact | Major-labelled | Minor-labelled | Home note right | Mode right when the home note is right: major-labelled | The same: minor-labelled | The same: balanced |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 83.8 | 89.3 | 9.0 | 79.9 | 69.0 | 81.5 | 83.3 | 88.9 | 96.8 | 92.9 |
| R0: the shipped recipe retrained, seed 0 | 82.7 | 87.9 | 10.0 | 80.1 | 70.7 | 81.5 | 83.5 | 89.1 | 96.8 | 93.0 |
| R1: seed 1 | 82.7 | 87.1 | 10.7 | 78.2 | 67.2 | 79.8 | 82.5 | 88.6 | 95.6 | 92.1 |
| R2: seed 2 | 81.4 | 89.5 | 8.5 | 79.1 | 69.0 | 80.5 | 83.8 | 88.9 | 95.1 | 92.0 |
| **Design A candidate (A0)**: S with the judge fed for the mode, seed 0 | 82.3 | 88.8 | 9.2 | 79.5 | 69.0 | 81.0 | 83.3 | 88.9 | 96.2 | 92.6 |
| A1: the same, seed 1 | 82.9 | 88.9 | 9.2 | 80.6 | 69.0 | 82.2 | 83.5 | 88.9 | 97.4 | 93.1 |
| A2: the same, seed 2 | 81.8 | 88.5 | 9.4 | 79.9 | 67.2 | 81.7 | 83.8 | 86.7 | 96.5 | 91.6 |
| AX: S with the judge fed as the shipped recipe is (not chosen), seed 0 | 81.6 | 86.9 | 10.7 | 78.0 | 67.2 | 79.5 | 83.1 | 86.7 | 94.8 | 90.7 |
| **Design B candidate (B0)**: joint, seed 0 | 80.3 | 85.9 | 11.3 | 77.4 | 60.3 | 79.8 | 85.9 | 83.3 | 90.8 | 87.1 |
| B1: joint, seed 1 | 79.7 | 87.1 | 10.3 | 76.9 | 63.8 | 78.8 | 82.9 | 88.1 | 93.4 | 90.7 |
| B2: joint, seed 2 | 79.7 | 85.3 | 11.8 | 75.9 | 62.1 | 77.8 | 83.3 | 83.7 | 91.9 | 87.8 |
| BL0: design B literal, seed 0 | 56.2 | 76.8 | 13.0 | 66.9 | 69.0 | 66.6 | 81.6 | 90.9 | 80.8 | 85.8 |
| BL1: literal, seed 1 | 55.6 | 78.1 | 12.2 | 65.4 | 72.4 | 64.4 | 77.1 | 93.3 | 83.5 | 88.4 |
| BL2: literal, seed 2 | 52.6 | 74.0 | 13.7 | 62.2 | 65.5 | 61.7 | 78.4 | 88.4 | 78.1 | 83.2 |
| Mean of R0 to R2 (the shipped recipe retrained) | 82.3 | 88.1 | 9.8 | 79.1 | 69.0 | 80.6 | 83.3 | 88.9 | 95.8 | 92.4 |
| Range of R0 to R2 | 1.3 | 2.4 | 2.1 | 1.9 | 3.4 | 1.7 | 1.3 | 0.5 | 1.7 | 1.0 |
| Mean of A0 to A2 (design A) | 82.3 | 88.8 | 9.3 | 80.0 | 68.4 | 81.6 | 83.5 | 88.1 | 96.7 | 92.4 |
| Range of A0 to A2 | 1.1 | 0.4 | 0.2 | 1.1 | 1.7 | 1.2 | 0.4 | 2.2 | 1.2 | 1.5 |
| Mean of B0 to B2 (design B joint) | 79.9 | 86.1 | 11.1 | 76.7 | 62.1 | 78.8 | 84.0 | 85.0 | 92.0 | 88.5 |
| Range of B0 to B2 | 0.6 | 1.9 | 1.5 | 1.5 | 3.4 | 2.0 | 3.0 | 4.8 | 2.5 | 3.6 |
| Mean of BL0 to BL2 (design B literal) | 54.8 | 76.3 | 13.0 | 64.8 | 69.0 | 64.2 | 79.1 | 90.9 | 80.8 | 85.8 |
| Range of BL0 to BL2 | 3.6 | 4.1 | 1.5 | 4.7 | 6.9 | 4.9 | 4.5 | 5.0 | 5.5 | 5.2 |
| Apple (467 clips it gave a key) | 100.0 | 86.7 | 13.3 | 86.7 | 53.4 | 91.4 | 89.1 | 75.6 | 99.7 | 87.7 |

### Added after every reader was scored: the home note (key trial X19's measure)

Asked for on Dec 5, 2026, after the tables above existed; nothing was chosen from it. On the clips with an Apple key, the home note of each reader's likeliest key right: on every clip, and on the clips where the published file is not sure (neither a key nor a home note reaches 0.5).

| Reader | Pooled, every clip | MTG, every clip | GiantSteps Key, every clip | GTZAN, every clip | Pooled, the file not sure | MTG, the file not sure | GiantSteps Key, the file not sure | GTZAN, the file not sure |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Clips | 2,709 | 1,270 | 603 | 836 | 468 | 217 | 89 | 162 |
| Published file (S) | 73.9 | 75.0 | 69.7 | 75.5 | 40.6 | 40.6 | 29.2 | 46.9 |
| R0: the shipped recipe retrained, seed 0 | 74.5 | 75.0 | 70.3 | 76.8 | 42.1 | 41.0 | 34.8 | 47.5 |
| R1: seed 1 | 74.0 | 74.9 | 69.3 | 76.1 | 40.2 | 40.6 | 31.5 | 44.4 |
| R2: seed 2 | 74.2 | 75.4 | 70.8 | 74.8 | 40.6 | 41.9 | 34.8 | 42.0 |
| **Design A candidate (A0)**: S with the judge fed for the mode, seed 0 | 73.9 | 74.7 | 69.7 | 75.6 | 39.7 | 39.6 | 28.1 | 46.3 |
| A1: the same, seed 1 | 74.2 | 75.4 | 69.7 | 75.7 | 41.2 | 42.4 | 28.1 | 46.9 |
| A2: the same, seed 2 | 74.3 | 75.4 | 69.8 | 76.0 | 41.7 | 42.4 | 30.3 | 46.9 |
| AX: S with the judge fed as the shipped recipe is (not chosen), seed 0 | 73.8 | 74.6 | 69.7 | 75.6 | 39.1 | 38.2 | 29.2 | 45.7 |
| **Design B candidate (B0)**: joint, seed 0 | 72.7 | 73.4 | 72.5 | 71.8 | 38.2 | 39.2 | 42.7 | 34.6 |
| B1: joint, seed 1 | 73.2 | 73.3 | 70.8 | 74.9 | 39.5 | 39.6 | 37.1 | 40.7 |
| B2: joint, seed 2 | 73.0 | 73.3 | 71.1 | 73.9 | 39.7 | 38.2 | 39.3 | 42.0 |
| BL0: design B literal, seed 0 | 70.9 | 72.8 | 68.0 | 70.0 | 34.4 | 36.4 | 31.5 | 33.3 |
| BL1: literal, seed 1 | 70.2 | 72.1 | 64.5 | 71.3 | 34.0 | 35.9 | 24.7 | 36.4 |
| BL2: literal, seed 2 | 70.5 | 72.7 | 66.7 | 70.0 | 35.7 | 38.2 | 28.1 | 36.4 |
| Apple | 77.4 | 76.4 | 76.0 | 79.9 | 53.4 | 53.0 | 50.6 | 55.6 |

### The candidates' three answers, pooled and on each set

| Set | Reader | A key, percent of songs | Home note only | Those home notes right | Not sure |
|---|---|---:|---:|---:|---:|
| Pooled, 2,711 | S | 74.4 | 8.3 | 66.8 | 17.3 |
| Pooled, 2,711 | A0 | 73.1 | 9.6 | 66.8 | 17.3 |
| Pooled, 2,711 | B0 | 70.5 | 9.9 | 68.3 | 19.6 |
| MTG, 1,270 | S | 73.1 | 9.8 | 68.8 | 17.1 |
| MTG, 1,270 | A0 | 71.0 | 11.9 | 68.2 | 17.1 |
| MTG, 1,270 | B0 | 69.7 | 11.6 | 72.8 | 18.7 |
| GiantSteps Key, 604 | S | 80.0 | 5.1 | 61.3 | 14.9 |
| GiantSteps Key, 604 | A0 | 79.1 | 6.0 | 63.9 | 14.9 |
| GiantSteps Key, 604 | B0 | 76.5 | 7.0 | 64.3 | 16.6 |
| GTZAN, 837 | S | 72.3 | 8.4 | 65.7 | 19.4 |
| GTZAN, 837 | A0 | 72.0 | 8.6 | 65.3 | 19.4 |
| GTZAN, 837 | B0 | 67.5 | 9.4 | 62.0 | 23.1 |
| GiantSteps+, 468 (not pooled) | S | 83.8 | 3.2 | 73.3 | 13.0 |
| GiantSteps+, 468 (not pooled) | A0 | 82.3 | 4.7 | 77.3 | 13.0 |
| GiantSteps+, 468 (not pooled) | B0 | 80.3 | 6.0 | 82.1 | 13.7 |

### The main measure: against Apple on the same songs, where the reader shows a key

kt_x9.py compare's measure: every clip with an Apple key where the reader shows a key at 0.5; Deckie's share right minus Apple's on those clips.

| Reader, clips | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S, MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| S, GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| S, GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **S, pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| S, pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| S, pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |
| S, GiantSteps+ (not pooled) | 392 | 89.3 | 92.9 | -3.6 | -7.1 to 0.0 | 19 | 33 | 0.070 |
| A0, MTG | 902 | 70.5 | 72.5 | -2.0 | -5.2 to +1.3 | 107 | 125 | 0.264 |
| A0, GiantSteps Key | 478 | 72.6 | 76.8 | -4.2 | -7.3 to -1.0 | 20 | 40 | 0.013 |
| A0, GTZAN | 603 | 78.4 | 76.3 | +2.2 | -1.2 to +5.5 | 59 | 46 | 0.241 |
| **A0, pooled** | 1,983 | 73.4 | 74.7 | -1.3 | -3.2 to +0.7 | 186 | 211 | 0.228 |
| A0, pooled, major-labelled | 628 | 74.5 | 63.5 | +11.0 | +7.3 to +14.5 | 105 | 36 | under 0.0001 |
| A0, pooled, minor-labelled | 1,355 | 72.9 | 79.9 | -6.9 | -9.3 to -4.6 | 81 | 175 | under 0.0001 |
| A0, GiantSteps+ (not pooled) | 385 | 88.8 | 91.9 | -3.1 | -6.8 to +0.5 | 20 | 32 | 0.126 |
| B0, MTG | 885 | 62.6 | 72.4 | -9.8 | -13.7 to -6.0 | 111 | 198 | under 0.0001 |
| B0, GiantSteps Key | 462 | 70.1 | 76.8 | -6.7 | -10.2 to -3.2 | 18 | 49 | 0.0002 |
| B0, GTZAN | 564 | 74.6 | 74.8 | -0.2 | -3.7 to +3.4 | 49 | 50 | 1.000 |
| **B0, pooled** | 1,911 | 68.0 | 74.2 | -6.2 | -8.4 to -4.0 | 178 | 297 | under 0.0001 |
| B0, pooled, major-labelled | 604 | 72.0 | 62.3 | +9.8 | +5.8 to +13.7 | 108 | 49 | under 0.0001 |
| B0, pooled, minor-labelled | 1,307 | 66.1 | 79.7 | -13.6 | -16.1 to -11.0 | 70 | 248 | under 0.0001 |
| B0, GiantSteps+ (not pooled) | 376 | 85.9 | 92.0 | -6.1 | -9.8 to -2.4 | 15 | 38 | 0.0022 |

Every training, pooled:

| Reader | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S) | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0: the shipped recipe retrained, seed 0 | 2,046 | 71.7 | 73.7 | -2.0 | -3.9 to -0.1 | 172 | 213 | 0.041 |
| R1: seed 1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2: seed 2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| **Design A candidate (A0)**: S with the judge fed for the mode, seed 0 | 1,983 | 73.4 | 74.7 | -1.3 | -3.2 to +0.7 | 186 | 211 | 0.228 |
| A1: the same, seed 1 | 1,985 | 74.3 | 74.7 | -0.4 | -2.2 to +1.5 | 168 | 175 | 0.746 |
| A2: the same, seed 2 | 1,970 | 74.1 | 74.8 | -0.7 | -2.5 to +1.2 | 173 | 186 | 0.527 |
| AX: S with the judge fed as the shipped recipe is (not chosen), seed 0 | 1,958 | 72.3 | 74.4 | -2.1 | -4.0 to -0.1 | 176 | 217 | 0.043 |
| **Design B candidate (B0)**: joint, seed 0 | 1,911 | 68.0 | 74.2 | -6.2 | -8.4 to -4.0 | 178 | 297 | under 0.0001 |
| B1: joint, seed 1 | 1,917 | 68.2 | 73.9 | -5.6 | -7.9 to -3.4 | 190 | 298 | under 0.0001 |
| B2: joint, seed 2 | 1,917 | 67.3 | 74.2 | -6.9 | -9.1 to -4.7 | 165 | 297 | under 0.0001 |
| BL0: design B literal, seed 0 | 1,449 | 58.5 | 72.3 | -13.8 | -16.7 to -10.8 | 152 | 352 | under 0.0001 |
| BL1: literal, seed 1 | 1,459 | 60.2 | 73.2 | -13.0 | -15.8 to -10.1 | 152 | 341 | under 0.0001 |
| BL2: literal, seed 2 | 1,436 | 56.6 | 71.3 | -14.7 | -17.7 to -11.6 | 152 | 363 | under 0.0001 |
| For reference, key trial X10's candidate (one model, taught again by the shipped model), from its sheets | 2,020 | 74.0 | 74.7 | -0.6 | -2.5 to +1.1 | 168 | 181 | 0.521 |

| Wrong-mode keys (right home note, other mode) per 100 shown keys, pooled, on the clips the reader shows | Clips | Deckie | Apple |
|---|---:|---:|---:|
| S | 2,016 | 10.0 | 9.6 |
| A0 | 1,983 | 9.6 | 9.4 |
| B0 | 1,911 | 14.7 | 9.9 |

### The candidates against the published file, clip by clip (every song given a key, pooled)

| Candidate | Clips only the candidate has right | Clips only the published file has right | Sign test, p |
|---|---:|---:|---:|
| A0 | 93 | 76 | 0.218 |
| B0 | 170 | 299 | under 0.0001 |

### The trained files (kept outside the repository; none published)

| File | Remade by | Stopped at pass | Validation figure in training | Bytes | SHA-256 |
|---|---|---:|---:|---:|---|
| R0 | `kt_x13.py train R 0` | 100 | 72.3 (exact key) | 471,196 | `fa279177f99605e7c2aca75fabe87b6b814032c0463d8ae5bc6c606cd390cdda` |
| R1 | `kt_x13.py train R 1` | 88 | 69.1 (exact key) | 471,196 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `kt_x13.py train R 2` | 80 | 69.1 (exact key) | 471,196 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| BM, seed 0 | `kt_x13.py train BM 0` | 116 | 88.2 (home note, its own mode) | 470,020 | `7a12149040098d777d40b9c1361064d2fa2f651e90f8585829ef364f87c91625` |
| Bm, seed 0 | `kt_x13.py train Bm 0` | 76 | 82.1 (home note, its own mode) | 470,020 | `aee3f46fb68a3aee2800f3988d199eb4791220087e31f95ef436cd0d4a67e865` |
| BM, seed 1 | `kt_x13.py train BM 1` | 108 | 89.5 (home note, its own mode) | 470,020 | `4e894bc10785ec89ced03302546235dbf8073f97139a75445763c2ba539d113a` |
| Bm, seed 1 | `kt_x13.py train Bm 1` | 52 | 78.6 (home note, its own mode) | 470,020 | `a445f6fe82dce3cb3daf4f1ba2eb57922984ffd17c6f7f422ccb5c377187bc58` |
| BM, seed 2 | `kt_x13.py train BM 2` | 92 | 92.1 (home note, its own mode) | 470,020 | `cf2abc7d055c5ee4c920bc74bb30b1e8cb97ef28090a464a81bd4e39612f058f` |
| Bm, seed 2 | `kt_x13.py train Bm 2` | 84 | 78.6 (home note, its own mode) | 470,020 | `0b1f108f1947ccd20ba7a2bbc54d8c4beb9f5fb39309ffe966b7577fb663a9b5` |
| J2, seed 0 (the judge of A0) | `kt_x13.py train J2 0` | 72 | 87.8 (balanced mode) | 469,040 | `94562cedf9f1a439349d6cc78445600e69392ee9f98c4bc4e3433d28aa9f72ac` |
| J2, seed 1 (the judge of A1) | `kt_x13.py train J2 1` | 76 | 86.1 (balanced mode) | 469,040 | `03fd3d38e37d2c49bf6889189d8966243941e057c385a9ff8ba8c8ac21af5ceb` |
| J2, seed 2 (the judge of A2) | `kt_x13.py train J2 2` | 108 | 86.1 (balanced mode) | 469,040 | `7e05dba964578927871daaa04d56c89a5d0d1b59a44e9c3da7919028fc88d24e` |
| J1, seed 0 (the judge of AX) | `kt_x13.py train J1 0` | 40 | 85.4 (balanced mode) | 469,040 | `ce2226a4949d72447be07ee756625e6b109d2ceec3d7bfd16a2448aa8c97e6bc` |

| Reader | Numbers fitted on the validation recordings |
|---|---|
| R0 | lean +0.1097, temperature 1.308; exact key as shipped there 72.3 |
| R1 | lean +0.1097, temperature 1.308; exact key as shipped there 68.6 |
| R2 | lean +0.1097, temperature 1.308; exact key as shipped there 68.6 |
| A0 | training mix 49.9 percent minor, lean +0.2112, temperature 1.398; balanced mode accuracy as shipped there 87.8 |
| A1 | training mix 49.9 percent minor, lean +0.2112, temperature 1.265; balanced mode accuracy as shipped there 86.1 |
| A2 | training mix 49.9 percent minor, lean +0.2112, temperature 1.495; balanced mode accuracy as shipped there 86.1 |
| AX | training mix 50.0 percent minor, lean +0.2070, temperature 2.162; balanced mode accuracy as shipped there 85.4 |
| B0 and BL0 | literal: temperatures 1.223 (major), 1.446 (minor), exact key there 59.6; joint: 1.377, 1.359, offset +0.411, exact key there 64.4 |
| B1 and BL1 | literal: temperatures 1.144 (major), 1.398 (minor), exact key there 56.4; joint: 1.292, 1.366, offset +0.570, exact key there 61.2 |
| B2 and BL2 | literal: temperatures 1.144 (major), 1.546 (minor), exact key there 58.5; joint: 1.334, 1.429, offset +0.306, exact key there 65.4 |

Design A's judge, chosen on the 188 validation recordings (balanced mode accuracy at the true home note, read as shipped): J1 85.4, J2 87.8; chosen: J2.

### What each design costs

| Reader | Files | Numbers | Bytes as 16-bit numbers | Model time for a two-minute song, this machine, one thread, the Python reference, best of fifteen | Against the shipped reader |
|---|---:|---:|---:|---:|---:|
| The shipped reader: one model | 1 | 235,598 | 471,196 | 0.028 s | 1.00 times |
| Design A: the shipped model and the mode judge | 2 | 470,118 | 940,236 | 0.056 s | 2.01 times |
| Design B: a major model and a minor model | 2 | 470,020 | 940,040 | 0.056 s | 2.00 times |

The spectrogram (shared by every design) takes 0.102 s for the same song here. Design A's judge reads 126 of the 148 bands the trial caches, so the shipped front end's 126 bands would become 148 (the same transform, 22 more band sums a frame).

### By the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| design A hears the mode better: mean balanced figure above the shipped recipe's by more than the larger range | 85.8 against 84.2: +1.6; larger range 1.2 | yes |
| design A: the candidate ahead of Apple, pooled | -1.3 points, interval -3.2 to +0.7 | no |
| design A: each training above each of R0 to R2 against Apple | -1.3, -0.4, -0.7 against -2.0, -3.0, -2.7 | yes |
| design A: the candidate shows no more wrong keys per 100 songs than the published file | 19.4 against 20.3 | yes |
| design B joint hears the mode better: mean balanced figure above the shipped recipe's by more than the larger range | 81.9 against 84.2: -2.4; larger range 1.2 | no |
| design B joint: the candidate ahead of Apple, pooled | -6.2 points, interval -8.4 to -4.0 | no |
| design B joint: each training above each of R0 to R2 against Apple | -6.2, -5.6, -6.9 against -2.0, -3.0, -2.7 | no |
| design B joint: the candidate shows no more wrong keys per 100 songs than the published file | 22.6 against 20.3 | no |

<!-- tables: end -->

## What can be said

**Did either design hear the mode better?**

- *Design A, a little.* Pooled, with the home note right, the mode is right on 85.8 percent balanced against the
  shipped recipe's 84.2: more than either spread, so the fixed rule says yes. Against the published file itself
  (84.7) the three trainings are +1.5, +0.7 and +1.1: about the size of one training's wobble. Clip by clip over
  every song, the candidate has 93 clips right that the published file has wrong and 76 the other way (p = 0.22):
  not told from chance. The gain is on minor-labelled clips; on major-labelled ones it is flat. By set: MTG 81.1
  against 79.3, GTZAN 89.8 against 87.9, GiantSteps Key 81.9 against 81.8.
- *It is the feeding, not the split.* J1, the judge that heard only what the shipped model heard, gives 84.4
  (one training): no better than the shipped model's own 84.7. J2's edge came with the extra recordings. Which of
  the two extras did it was not separated here; key trial X8 found the made twins alone did not teach the mode on
  recordings, and key trial X10 found the shipped model's labels did help one model.
- *Design B, no: worse.* Joint, 81.9 balanced against 84.2. It is right on the mode of major-labelled clips more
  often (85.9 against 83.9) and of minor-labelled clips much less often (77.9 against 84.6). Read literally the
  imbalance is extreme: 92.0 and 58.3. The cause is the design: each model answers confidently on songs of the
  mode it never heard, and in these readings the major model is the more often confident of the two.
  Three fitted numbers can move the balance point between the models; they cannot give either model the knowledge
  that a song is not its kind.

**Did either get ahead of Apple?** No.

- Design A's candidate: 1,983 clips shown, 73.4 percent right against Apple's 74.7 on the same clips: -1.3 points,
  interval -3.2 to +0.7. Its other two trainings: -0.4 and -0.7. All three are above all three retrains of the
  shipped recipe (-2.0, -3.0, -2.7), which the fixed rule counts as beyond one training's luck; but design A
  stands on the published file's home notes, and the published file alone is -1.5, itself above the three
  retrains. Against the published file the gain is 0.2 to 1.1 points, inside the interval.
- By the label's mode the old pattern stays and widens slightly for the candidate: +11.0 on major-labelled clips,
  -6.9 on minor-labelled ones (the published file: +8.2 and -6.1).
- On GiantSteps Key, where Apple leads most, design A changes nothing (-4.2 against -4.3). The table added after
  scoring shows why: there Apple finds the home note on 76.0 percent of clips and every Deckie reader on about
  70, and design A takes its home note from the shipped model.
- Design B joint: -6.2 (interval -8.4 to -4.0); its three trainings -6.2, -5.6, -6.9. Literal: -13.8.
- For scale, key trial X10's one model taught on the shipped model's labels is -0.6 on the same measure.

**A missing key against a wrong one.** Design A shows a key on 73.1 percent of songs (74.4 for the published
file) and 19.4 wrong keys per 100 songs (20.3); its shown keys are right on 73.4 percent (72.8). Three trainings:
18.8 to 19.4 wrong per 100. Design B joint shows fewer keys (70.5 percent) and more wrong ones (22.6 per 100).

**What it costs.** Either design: two files, 940,236 or 940,040 bytes against 471,196, and twice the model's
reading time (0.056 s against 0.028 s for a two-minute song in the Python reference on one thread; the spectrogram,
0.10 s here, is shared, so a whole reading is about 1.2 times as long here). Letter X4 measured about half a
second for one reading in the plain-Swift reader; doubling the model's part of that gives at most about one
second a song. Design A's judge needs the spectrogram 148 bands wide (22 more band sums a frame, the same
transform). Every layer is of a kind `LearnedKey.swift` already computes.

**What follows.** Two models are not the way to the mode. The small gain design A shows is available to one
model at half the cost (X10). The clips where Apple is ahead are mostly ones where the home note, not the mode,
is missed (X19, and the added table here), which neither design touches.

## What I could not verify

- **Nothing runs in Swift.** No second model or 148-band spectrogram was added to the plain-Swift reader, so
  there is no parity run and no measured time on a device; the Swift times above are scaled from letter X4's.
- **Design A's spread is the judge's alone.** Its home notes are the published file's in all three trainings, and
  the published file is one training of the shipped recipe that happens to sit above the three retrains on the
  measure against Apple. Design A on a retrain's home notes was not read.
- **J1 was trained once.** "The split alone gives nothing" rests on one training of J1 beside three of the
  shipped recipe; one training's wobble on the balanced figure is about a point.
- **Which extra helped J2** (the shipped model's labels or the made twins) was not separated.
- **The judge's choice rests on 188 validation recordings**, 165 of them loops and none of them club tracks; 87.8
  against 85.4 is a difference of a few recordings.
- **A smaller judge, and a new home-note model, were not tried.** One full cycle is reported first, as asked.
- **Design B has other possible repairs** (teaching each model some recordings of the other mode as "not mine", or
  a third model that picks between them). Each makes it a different design, close to design A, and none was run.
- **Whether a trained file can be remade bit for bit** on another machine was not tested; each file's SHA-256, its
  command and its seed are in the table above.
- **No fresh songs.** MTG has been read by many trials, GiantSteps Key and GTZAN by several; Apple's keys are the
  committed sheets', not read again. A lead on these sets would have needed confirming on clips not yet read; there
  is none to confirm.
- **The home-note table was added after scoring**, at another session's request following key trial X19; nothing
  was chosen from it.
