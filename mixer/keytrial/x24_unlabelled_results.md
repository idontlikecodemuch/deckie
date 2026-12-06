# Key trial X24: the home note from music nobody labelled

Dec 5 and 6, 2026. **Result: flat.** The pretraining learned the scale without labels (its check passed) but
less than the plain rule the product already has, and after the shipped recipe the home note and the comparison with
Apple are where three plain retrainings put them. Evaluation only: no audio, data set or trained number is in the repository, and no model file is
published. The plan, the one candidate (U0) and the measures were written at the top of `kt_x24.py` and pushed
(commit 629b256) before any pretraining or training ran and before any test score was looked at.

Words used: a key is a **home note** and a **mode** (major or minor); its **scale** is its seven notes. C major and
A minor share a scale (**relatives**); C major and C minor share a home note (**parallel**); a **neighbouring scale**
is one step round the circle of fifths. *Pretraining* is teaching the model's layers on audio with no labels before
the labelled recordings are used.

## Step 1. What has been published, and what went wrong before

### The published work

| Method | What it is | Dance-music result, labels used | What went wrong, as the authors say | Code and model licence |
|---|---|---|---|---|
| STONE, Kong et al., ISMIR 2024 ([arXiv 2407.07408](https://arxiv.org/abs/2407.07408), [code](https://github.com/deezer/stone)) | Two 15 s places of one song are taken to be in the same key; a place moved by c semitones is in the key c semitones away. The model's 12 outputs are read as one point on the circle of fifths, and the loss asks two places' points to differ by exactly the known turn. Its model (about 47,000 numbers by the repository's settings; the paper gives none) sums its pitch axis over octaves *by construction*. 60,000 songs. | None on GiantSteps. On FMAK (Free Music Archive songs), no labels: the scale right or a fifth off (KSEA) 77 to 79 percent, against 81 for a supervised model. With all 1,159 GiantSteps MTG Key labels added (Semi-TONE): 72.6 MIREX on FMAK; 10 percent of those labels match full supervision. | It finds the scale only: it cannot tell a major key from its relative minor. Without the octave sum, or without its loss, the model collapses to answering C. Training on the agreement term alone can collapse. The absolute key needs a C major recording to set. | No licence file in the repository: all rights reserved. |
| S-KEY, Kong et al., ICASSP 2025 ([arXiv 2501.12907](https://arxiv.org/abs/2501.12907), [code](https://github.com/deezer/skey)) | STONE plus a second term for the home within the scale, still with no labels: of the scale's two candidate homes (the major key's note and the relative minor's), the one with more energy in the recording is the target; a balance term keeps half the answers major. 24 outputs. | **GiantSteps Key, no labels: 71.7 MIREX (60,000 songs), 72.1 (1 million)**, against 71.0 for a supervised reader (madmom) read the same way. GTZAN 70.9 and 74.4. GiantSteps MTG Key not reported. | A 24-key taxonomy fits blues, jazz and some hip-hop badly; labelling conventions differ between sets. The paper's weights and the code's differ (the code uses +3 where the paper writes -3 for the relative's note). | Code MIT. **Weights non-commercial only** (the README says so). |
| PESTO, Riou et al., ISMIR 2023 ([arXiv 2309.02265](https://arxiv.org/abs/2309.02265), [code](https://github.com/SonyCSLParis/pesto)) | The same idea for the pitch of one voice: two pitch-shifted copies of a frame, the output asked to move by exactly the shift. 28,900 numbers, built to move with the pitch. | Not a key method; no key results. | Single voices only; with music in the background raw pitch accuracy falls to about 50 percent. | LGPL-3.0. |
| SPICE, Gfeller et al., 2020 ([arXiv 1910.11664](https://arxiv.org/abs/1910.11664)) | Two pitch-shifted slices; the difference of the outputs must track the shift. | Not a key method. | Single voices only. | Not checked. |
| MT², Kong et al., 2025 ([arXiv 2507.12996](https://arxiv.org/abs/2507.12996), [code](https://github.com/deezer/mt2)) | A transformer of 5.3 million numbers with STONE's loss beside a contrastive one, 100,000 songs. | GiantSteps Key 0.70 to 0.73 MIREX, but through a layer **trained on FMAK's labels**. | Not stated for key. | Code MIT; weights not stated. |

Sources read: the arXiv pages and the repositories' raw files on Dec 5, 2026. Not confirmed from the sources: STONE's
parameter count (counted from its configuration), the hours of audio and the computing time of any of them.

What the literature says for this trial, plainly. (1) No published method reports GiantSteps MTG Key without labels,
and only S-KEY reports GiantSteps Key: about level with a supervised reader, with a model smaller than Deckie's.
Size is not the limit. (2) Every one of these models that works without labels is **built** so that its answer moves
with the pitch (an octave sum, or a layer that keeps transpositions). Deckie's model is not: after three halvings of
the pitch axis it reads the whole axis with one learned layer. STONE's authors report that without the octave sum
the model collapses. (3) The scale objective alone cannot reach the home note; S-KEY's second term is the only
published way to aim at it without labels, and it is a rule (more energy on the candidate home) checked by
agreement, not a new kind of knowledge. (4) No released weights may be used here (non-commercial or no licence);
the method is rebuilt from the papers.

### The attempt that failed here, and what is different

Letter X4's `kt_x4.py cnn ssl` (and `x5_view.md` on the branch `key/x5-view`, "What not to repeat") tried STONE's
idea on the shipped model: the 24 outputs folded to 12 scales, the loss asking two places' points on the circle to
differ by the known turn. Its first form did not move in five passes (all answers undecided, so the loss had no
slope); its second added a term asking every answer to be decided, and learned little (the finished model 59.0
against 61.5 on MTG). It ran 3,132 steps, had no pair of the same place at two pitches, taught the scale only, and
had no check of what the pretraining had learned.

Smoke tests here, on 20 unlabelled songs before the plan was fixed (no label, no test clip), found why: on this
model **every agreement objective tried goes undecided from random numbers**, S-KEY's loss as published (the loss
sat at its dead value 1.5), the same with X4's "be decided" term, and a teacher-student form (DINO, Caron et al.,
[arXiv 2104.14294](https://arxiv.org/abs/2104.14294)). The model does not yet move with the pitch, so any decided
answer is punished more than an undecided one, and it never finds out that moving with the pitch would pay. What
worked: start from a rule. For the first 2,000 steps each view's target is mixed with the scale a plain seven-note
template hears in the other view; the rule's weight falls to zero; afterwards the model learns only from agreement
across places and pitches. In the smoke test the model then moved with the pitch (the same place at two pitches
gave the same scale on 52 percent of views by step 500) and kept improving after the rule was gone (67 percent at
step 1,500), and S-KEY's home term learned.

So, against X4: a start that gets off the dead point; the home term, aimed at the home note, not the scale only; a
same-place-at-two-pitches pair; four times the steps on 32 recordings of three views, half of each batch club music
from whole songs; and a check, fixed in advance, of what the pretraining learned before any label is used. Why I
expected it to learn: the smoke test learned; S-KEY reaches a supervised reader's level on GiantSteps Key with less;
and the home-note gap is mostly neighbouring scales (letter X19), which is what hearing the scale across a whole song
should mend. Why it may not: the model may learn little beyond the template it started from (the shipped recipe
already teaches from a rule's answers), and the shipped recipe, run unchanged afterwards for 120 passes at full
learning rate, may wash out what was learned.

I did not judge the trial impossible within the model's size: the size is not the problem, the structure is, and
the start from a rule is a way round it that the smoke test showed working.

## Step 2. What was built

`kt_x24.py`, every setting at its top. In short:

- **Unlabelled audio** (CC BY, CC0 or public domain, each source recorded): the Free Music Archive's open 30 s clips
  (letter X4's 8,352) and the open songs of key trial X20's training batch (`x20_train.tsv`; Internet Archive
  netlabels and Free Music Archive whole tracks, mostly club styles and hip-hop). Left out: songs with a human key,
  every recording by an artist of a validation recording, clips whose whole song is in X20's batch, and one recording
  in 20, held out for the check. The amounts are in the tables below.
- **Pretraining**: the shipped model unchanged, 12,000 steps of 32 recordings, three 15 s views each (one place, the
  same place at another pitch, another place); the scale term (each view learns the teacher's scale on each other
  view, turned by the pitch difference), started from the template as above; S-KEY's home and balance terms from
  step 1,000.
- **The check** (before any label is used): on held-out unlabelled recordings, how often two places of one song give
  the same scale once each is turned back by its own pitch shift, against the same network with random numbers;
  learned if at least 50 percent and at least 30 points above random. Read beside it, choosing nothing: the scale,
  home note and key on the validation recordings.
- **Fine-tuning**: `kt_x4.py cnn mix` unchanged, threshold 0.5, from the pretrained numbers (U0, U1, U2) or from
  random ones (R0, R1, R2); U_i and R_i see the same batches.

## Results

<!-- tables: written by kt_x24.py tables; begin -->

### 1. The part this is aimed at: the home note, every clip given a key

Over the clips with an Apple key; every reader's likeliest key. Not sure: the published file shows neither a key nor a home note at 0.5. Wrong answers by kind (kt_x19.kind), per 100 clips.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | R spread | U spread | U mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Home note right, pooled (2,709 clips) | 77.4 | 73.9 | 74.4 | 74.0 | 74.2 | 74.6 | 73.3 | 73.9 | 0.4 | 1.3 | -0.2 |
| Home note right, MTG (1,270 clips) | 76.4 | 75.0 | 75.5 | 74.9 | 75.4 | 75.7 | 75.2 | 74.8 | 0.6 | 0.9 | +0.0 |
| Home note right, GiantSteps Key (603 clips) | 76.0 | 69.7 | 70.8 | 69.3 | 70.8 | 70.8 | 69.2 | 69.7 | 1.5 | 1.7 | -0.4 |
| Home note right, GTZAN (836 clips) | 79.9 | 75.5 | 75.2 | 76.1 | 74.8 | 75.7 | 73.6 | 75.7 | 1.3 | 2.2 | -0.4 |
| Home note right, pooled, S not sure (468 clips) | 53.4 | 40.6 | 41.2 | 40.2 | 40.6 | 41.2 | 39.7 | 41.9 | 1.1 | 2.1 | +0.3 |
| Home note right, GiantSteps Key, S not sure (89 clips) | 50.6 | 29.2 | 33.7 | 31.5 | 34.8 | 36.0 | 24.7 | 36.0 | 3.4 | 11.2 | -1.1 |
| Scale right, pooled (2,709 clips) | 72.3 | 68.8 | 68.8 | 67.6 | 67.7 | 68.9 | 68.8 | 68.6 | 1.2 | 0.3 | +0.7 |
| Scale right, pooled, S not sure (468 clips) | 54.3 | 43.6 | 42.5 | 41.7 | 41.0 | 41.2 | 45.1 | 42.1 | 1.5 | 3.8 | +1.1 |
| Wrong: parallel, per 100, pooled (2,709 clips) | 9.6 | 10.7 | 10.8 | 12.0 | 11.7 | 10.6 | 10.7 | 10.6 | 1.2 | 0.1 | -0.8 |
| Wrong: relative, per 100, pooled (2,709 clips) | 4.5 | 5.5 | 5.2 | 5.6 | 5.3 | 4.9 | 6.1 | 5.3 | 0.4 | 1.3 | +0.1 |
| Wrong: a neighbouring scale, per 100, pooled (2,709 clips) | 10.0 | 11.4 | 11.9 | 11.8 | 11.6 | 12.0 | 11.9 | 12.8 | 0.3 | 0.8 | +0.5 |
| Wrong: further away, per 100, pooled (2,709 clips) | 8.2 | 9.1 | 8.5 | 8.6 | 9.0 | 8.5 | 8.6 | 8.0 | 0.5 | 0.6 | -0.4 |

### 2. Main measure: against Apple, on the clips where the reader shows a key

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S), MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S), GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S), GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |
| Candidate (U0), MTG | 916 | 71.9 | 71.9 | 0.0 | -2.7 to +2.7 | 84 | 84 | 1.000 |
| Candidate (U0), GiantSteps Key | 480 | 72.7 | 76.9 | -4.2 | -7.3 to -1.0 | 20 | 40 | 0.013 |
| Candidate (U0), GTZAN | 626 | 77.5 | 75.9 | +1.6 | -1.8 to +4.8 | 59 | 49 | 0.387 |
| **Candidate (U0), pooled** | 2,022 | 73.8 | 74.3 | -0.5 | -2.2 to +1.3 | 163 | 173 | 0.623 |
| Candidate (U0), pooled, major-labelled | 641 | 70.5 | 63.3 | +7.2 | +3.9 to +10.5 | 81 | 35 | under 0.0001 |
| Candidate (U0), pooled, minor-labelled | 1,381 | 75.4 | 79.4 | -4.1 | -6.2 to -2.0 | 82 | 138 | 0.0002 |

Every run, pooled (R: the shipped recipe retrained here; U: pretrained without labels, then the shipped recipe; 0, 1, 2 the seeds):

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0 | 2,045 | 73.2 | 74.3 | -1.1 | -3.0 to +0.7 | 179 | 202 | 0.260 |
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| U0 | 2,022 | 73.8 | 74.3 | -0.5 | -2.2 to +1.3 | 163 | 173 | 0.623 |
| U1 | 2,017 | 72.1 | 74.4 | -2.3 | -4.3 to -0.4 | 170 | 217 | 0.019 |
| U2 | 1,967 | 73.6 | 74.7 | -1.1 | -2.9 to +0.7 | 156 | 178 | 0.250 |

### 3. MTG, 1,270

Apple gives every clip a key; its column is over the 1,270 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | R spread | U spread | U mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 73.1 | 73.2 | 72.4 | 72.6 | 72.1 | 72.1 | 69.4 | 0.9 | 2.7 | -1.5 |
| Shown keys right | 65.2 | 69.9 | 71.9 | 68.4 | 69.0 | 71.9 | 70.5 | 72.1 | 3.5 | 1.6 | +1.7 |
| Every clip given a key: key right | 65.2 | 60.9 | 61.8 | 58.8 | 59.5 | 61.7 | 61.1 | 61.3 | 3.0 | 0.6 | +1.3 |
| Every clip: home note right | 76.4 | 75.0 | 75.5 | 74.9 | 75.4 | 75.7 | 75.2 | 74.8 | 0.6 | 0.9 | +0.0 |
| Mode right when the home note is right: major-labelled | 58.6 | 76.2 | 77.2 | 78.1 | 77.9 | 73.1 | 76.8 | 73.7 | 0.9 | 3.7 | -3.2 |
| The same, minor-labelled | 95.8 | 83.7 | 84.0 | 78.7 | 79.5 | 85.2 | 83.3 | 85.8 | 5.3 | 2.5 | +4.0 |
| The same, mean of the two | 77.2 | 80.0 | 80.6 | 78.4 | 78.7 | 79.2 | 80.1 | 79.7 | 2.2 | 0.9 | +0.4 |

### 3. GiantSteps Key, 604

Apple gives every clip a key; its column is over the 603 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | R spread | U spread | U mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 80.0 | 80.8 | 79.0 | 78.5 | 79.5 | 79.5 | 79.0 | 2.3 | 0.5 | -0.1 |
| Shown keys right | 71.5 | 73.1 | 71.5 | 70.2 | 73.2 | 72.7 | 70.8 | 72.5 | 3.0 | 1.9 | +0.4 |
| Every clip given a key: key right | 71.5 | 63.6 | 63.9 | 62.3 | 63.9 | 64.9 | 62.3 | 63.7 | 1.7 | 2.6 | +0.3 |
| Every clip: home note right | 76.0 | 69.5 | 70.7 | 69.2 | 70.7 | 70.7 | 69.0 | 69.5 | 1.5 | 1.7 | -0.4 |
| Mode right when the home note is right: major-labelled | 60.3 | 68.4 | 67.8 | 68.4 | 71.2 | 68.3 | 70.7 | 68.4 | 3.4 | 2.4 | +0.0 |
| The same, minor-labelled | 99.0 | 95.0 | 94.0 | 93.4 | 93.5 | 95.6 | 93.3 | 95.3 | 0.7 | 2.3 | +1.1 |
| The same, mean of the two | 79.7 | 81.7 | 80.9 | 80.9 | 82.3 | 82.0 | 82.0 | 81.9 | 1.4 | 0.1 | +0.6 |

### 3. GTZAN, 837

Apple gives every clip a key; its column is over the 836 clips it read; the others over every clip of the set.

| Measure | Apple | S | R0 | R1 | R2 | U0 | U1 | U2 | R spread | U spread | U mean minus R mean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A key shown, percent of clips | 100.0 | 72.3 | 74.9 | 75.5 | 73.1 | 74.8 | 74.2 | 72.6 | 2.4 | 2.2 | -0.6 |
| Shown keys right | 69.1 | 76.9 | 76.2 | 76.3 | 75.7 | 77.5 | 75.4 | 76.5 | 0.6 | 2.1 | +0.4 |
| Every clip given a key: key right | 69.1 | 66.4 | 65.9 | 66.5 | 65.8 | 66.9 | 65.2 | 65.9 | 0.7 | 1.7 | -0.1 |
| Every clip: home note right | 79.9 | 75.5 | 75.3 | 76.1 | 74.8 | 75.7 | 73.6 | 75.7 | 1.3 | 2.2 | -0.4 |
| Mode right when the home note is right: major-labelled | 97.0 | 91.3 | 91.2 | 92.3 | 93.1 | 91.8 | 93.5 | 93.4 | 2.0 | 1.7 | +0.7 |
| The same, minor-labelled | 77.9 | 85.2 | 84.7 | 83.6 | 84.0 | 85.6 | 84.6 | 81.9 | 1.2 | 3.7 | -0.1 |
| The same, mean of the two | 87.5 | 88.3 | 87.9 | 87.9 | 88.5 | 88.7 | 89.1 | 87.6 | 0.6 | 1.4 | +0.3 |

### 4. The pretraining and the check fixed before any label was used

| Pretraining | Recordings | Hours | Steps | Hours of computing | Offset r (share of votes) | (a) two places agree: pretrained | random network | the same place at two pitches: pretrained | random | Learned, by the rule | (b) validation: scale right | home note right | key right | random: scale | home | key |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | 7,667 | 160 | 12,000 | 6.3 | 0 (37 %) | 61.0 | 8.6 | 88.3 | 9.4 | yes | 56.4 | 68.1 | 51.6 | 9.0 | 3.2 | 2.1 |
| 1 | 7,667 | 160 | 12,000 | 6.1 | 0 (39 %) | 61.0 | 8.6 | 87.6 | 9.4 | yes | 56.4 | 71.8 | 51.6 | 10.6 | 14.4 | 6.9 |
| 2 | 7,667 | 160 | 12,000 | 6.1 | 0 (37 %) | 61.7 | 8.6 | 88.1 | 9.4 | yes | 59.0 | 72.3 | 54.8 | 9.0 | 8.5 | 6.9 |

The untrained three-answer reader on the same validation recordings: scale right 68.6, home note 76.6, key 67.0.

### 5. The trained files (none committed)

Remade by `python kt_x24.py pretrain <n> --threads 1` (U runs only), then `python kt_x24.py train <recipe> <seed> --threads 1`, and read by `python kt_x24.py read`.

| Run | Command | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Bytes | SHA-256 of the file (16-bit numbers, kt_x4.folded's order) |
|---|---|---:|---:|---:|---:|---:|---:|---|
| S | the published file | | | | 0.1097 | 1.3522 | 471,196 | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` |
| R0 | `train shipped 400` | 100 | 68.1 | 68.1 | 0.1097 | 1.3077 | 471,196 | `70f1e4be56e0c96792239d71dc3efab328833002e037f9282e9b2081989dcfff` |
| R1 | `train shipped 1` | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | 471,196 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `train shipped 2` | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | 471,196 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| U0 | `pretrain 0`, `train pre 400` | 116 | 68.6 | 67.6 | 0.1097 | 1.4460 | 471,196 | `7ef90863fd8cfa7b2b0455aaa4f6e29d40c88633ed49a3835a7280a9a0143c47` |
| U1 | `pretrain 1`, `train pre 1` | 48 | 70.7 | 70.7 | 0.1097 | 1.3077 | 471,196 | `4395c54d597fe0c16d96ddfb4ce24025c57c9e36b7281427bc3d19f0f3b57b36` |
| U2 | `pretrain 2`, `train pre 2` | 76 | 68.6 | 68.6 | 0.1097 | 1.3984 | 471,196 | `6c0a5662fad996fd60a69ff8c6122943ef851724b607e9f816a66c7548699d33` |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Ahead of Apple: U0's pooled difference above zero, interval excluding zero | -0.5 points, interval -2.2 to +1.3 | no |
| The aimed part: home note right, pooled, lowest U above highest R | U 73.3 to 74.6; R 74.0 to 74.4; Apple 77.4 | flat |
| The main difference with Apple: lowest U above highest R | U -2.3 to -0.5; R -3.0 to -1.1 | flat |

**Ahead of Apple: no. The home note against the shipped recipe: flat.**

<!-- tables: end -->

## What can be said

**The pretraining learned something, and the finished model is no better for it.**

- **The pretraining did learn.** All three pass the check fixed beforehand. On held-out unlabelled songs, two places
  of one song give the same scale 61 to 62 percent of the time, against 8.6 for the same network with random
  numbers. The same place heard at two pitches gives the same scale, turned back, 88 percent of the time. On the
  validation recordings the pretrained model, before any label, has the scale right on 56 to 59 percent and the home
  note on 68 to 72. This is the first time an unlabelled objective has learned on this model.
- **It knows less than the plain rule.** The untrained reader, a fixed template the product already has, scores
  68.6 (scale) and 76.6 (home note) on the same recordings. What 160 hours of agreement taught is below what the
  rule it started from already knew.
- **After the shipped recipe it is flat on the part it was aimed at.**
  - The home note right over every clip (pooled, 2,709 clips): 73.3, 73.9 and 74.6 for the three pretrained runs,
    against 74.0 to 74.4 for three runs of the shipped recipe. Apple is at 77.4. The ranges overlap, so by the rule
    fixed beforehand this is flat.
  - On the clips the shipped reader is not sure of: 39.7 to 41.9 against 40.2 to 41.2 (Apple 53.4).
  - The wrong answers by kind do not move beyond one training's luck: neighbouring scales 12.0 to 12.8 per 100
    against 11.6 to 11.9; relatives 4.9 to 6.1 against 5.2 to 5.6.
- **Not ahead of Apple.**
  - The candidate U0 shows a key on 2,022 clips and is right on 73.8 percent, against Apple's 74.3 on the same
    clips: 0.5 points behind, interval 2.2 behind to 1.3 ahead.
  - The three pretrained runs are 0.5, 2.3 and 1.1 behind; the three shipped-recipe runs 1.1, 3.0 and 2.7. The
    pretrained runs sit about a point nearer Apple on average, but the ranges overlap.
  - So this is flat by the rule fixed beforehand. The mode split is the same as for every earlier reader: ahead of
    Apple on major-labelled songs (+7.2), behind on minor (-4.1).
- **The mode** (right when the home note is right, the mean of major and minor songs) is 79.2 to 80.1 on MTG
  against 78.4 to 80.6, and level on GiantSteps Key and GTZAN. The share shown a key is level or a point lower.
- **Why it did not carry through**, as far as the figures show:
  - The pretraining's knowledge was below what the shipped recipe already teaches. That recipe trains on 2,000 clips
    labelled by the same kind of rule, plus the human labels.
  - The pretrained start did give a head start: on validation, U0 and U2 were at 66.0 and 67.6 percent after 8
    passes, against 44 to 55 for the runs from random numbers. But at the stopping pass all six runs were between
    68.1 and 70.7.
  - So 120 passes of the shipped recipe at full learning rate bring both starts to the same place. Gentler
    fine-tuning (fewer passes, a lower rate, the early layers held) might keep more, but that was not this trial's
    design and has not been tried.
  - The pretrained runs also needed a higher temperature (U0 1.45, U2 1.40, against 1.31), meaning they were more
    over-confident before calibration.
- **What this says about learning the home note without labels on this model.** With this model's structure,
  agreement objectives cannot start on their own (the smoke tests). Started from a rule, they learn the scale but not
  past the rule. The home-note gap to Apple, mostly neighbouring scales, is untouched. The published method works
  on models built to move with the pitch, and that is being tested separately (key trial X31).

## What I could not verify

- **Whether S-KEY as published would do better on a model built to move with the pitch.** Not tried here (X31
  does).
- **Whether the template start limits what the pretraining can learn.** I did not run a pretraining without it at
  full length. In the smoke tests every form without it went undecided within a few hundred steps, but those runs
  were on 20 songs and short.
- **Whether longer pretraining would pass the rule.** The agreement was still creeping up at 12,000 steps (two
  places 79 to 81 percent on the pretraining's own views, against 76 at step 6,000). The validation reading was taken
  once, at the end, so its trend is unknown.
- **The published papers' figures.** STONE's parameter count, the hours of audio and the computing time of the
  published methods were not stated or could not be confirmed. The S-KEY paper and its code differ on the relative's
  note (-3 against +3); I used the music's definition, the relative minor three semitones below the major key's
  home.
- **Who the X20 songs are by.** The netlabel songs' style tags are the uploaders' and often wrong. The pretraining
  audio is "mostly club" by those tags, not by listening.
- **Exact remaking.** R0 here is the shipped recipe with the published file's seed, but not the same file: 20 of the
  8,352 open clips could not be decoded here. On MTG R0 shows a key on 73.2 percent against the file's 73.1, and its
  shown keys are right on 71.9 against 69.9, within the 3.5-point spread of the three trainings. Every training here
  was run once; the 16-bit files' SHA-256 are in the tables. Rerunning on another machine or PyTorch version (here
  2.15.0, CPU) may not give the same bytes.

### The pretrained files (none committed)

`python kt_x24.py pretrain <n> --threads 1`, seed 1000 + n for torch and numpy; 12,000 steps; 1,560 X20 songs and
6,107 Free Music Archive clips (159.7 hours). SHA-256 of each as 16-bit numbers in kt_x4.folded's order (471,196
bytes):

| Pretraining | Hours of computing | SHA-256 |
|---|---:|---|
| 0 | 6.3 | `b11d5e186311d9156f12b3a713aebb0403a7b4bc45ce08e3e3b043d503a90600` |
| 1 | 6.1 | `7babef23466d5dc02f80cc001e4789053eb6b2cd9e24779a614f56973b4b5ea4` |
| 2 | 6.1 | `6fa16ae0461dcaa1be63940e489b66c6e4842226ad55e495214b04d62c0b0ec4` |

### Notes on the run

- Two code faults were found and fixed during the run; neither touched the plan or any score. (1) A file-name clash:
  the fine-tuned U runs first saved under the pretraining's own names; U2 stopped at its first step and was
  restarted, and the files were renamed `x24_tuned_<seed>`. (2) A waiting script matched itself and delayed R1 by
  about ten minutes.
- The measuring code was checked against the published figures before any trained model was read: the published
  file's home note 73.9 against Apple's 77.4, the error kinds 10.7, 5.5, 11.4 and 9.1 (letter X19), and 2,016 clips
  shown at 72.8 (letter X9). All match.
