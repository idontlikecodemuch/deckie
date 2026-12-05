# Key trial X24: the home note from music nobody labelled

Dec 5 and 6, 2026. Evaluation only: no audio, data set or trained number is in the repository, and no model file is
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
<!-- tables: end -->

## What can be said

(written after the tables)

## What I could not verify

(written after the tables)
