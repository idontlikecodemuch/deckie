#!/usr/bin/env python3
"""Key trial X10: the learned key model taught again by the shipped model itself, on all the open audio we may use.

  python kt_x10.py fetch [--jobs 4]       label tables and training audio under $DECKIE_KT_DATA (fsl, fmak, wtc, fma),
                                          the loops without a human key (fslu) and the published model file
  python kt_x10.py feats [--jobs 4]       spectrograms of the loops without a human key and of the three outside sets
  python kt_x10.py teacher [--jobs 4]     the published model reads every open recording at twelve pitch shifts
                                          -> $CACHE/x10_teacher.npz
  python kt_x10.py train <recipe> <seed> [--threads 4]    recipe "shipped" (kt_x4.py cnn mix) or "student" (below)
                                          -> $CACHE/x10_<recipe>_<seed>.pt and .npz
  python kt_x10.py read                   every model read as shipped on the validation recordings and the three
                                          outside sets -> x10_clips_mtg.tsv, x10_clips_gsplus.tsv, x10_clips_gs.tsv
  python kt_x10.py tables                 every table, from the sheets alone -> x10_core_model_results.md
  python kt_x10.py export student 400     the candidate's file as LearnedKey.swift loads it (not committed)

EVALUATION ONLY. No audio, data set or trained number is written into the repository, and no model file is
published. The sheets hold clip ids, labels and the readers' 24 probabilities.

FIXED BEFORE ANY TEST SCORE WAS LOOKED AT (Dec 4, 2026). Nothing below is fitted, tuned or chosen on the three
outside sets (MTG, GiantSteps+, GiantSteps Key). Settings come from the shipped recipe or from a stated principle;
the stopping pass and the temperature come from the shipped recipe's validation recordings, as in letter X4.

WHY THIS. Letter X4 found every version of the model lands at about 61.5 exact on MTG whatever its labels: human
only, the untrained reader's labels only, or both. Two limits stand out. The labels beyond the 1,129 human ones come
from the untrained reader, which is right on about 65 percent of the keys it shows on MTG, weakest on the mode; and
only 2,000 of the open recordings were used, for CPU time. A better labeller now exists, the shipped model, and it is
better still read at twelve pitch shifts (about a point, letter X4). Teaching a fresh model on a better labeller's
soft answers over far more audio ("self-training", Xie et al., CVPR 2020, "noisy student") is the standard way to
turn a better reader that is too slow to ship into one that is not. The student keeps the shipped model's exact
shape, so LearnedKey.swift runs it unchanged, at the same size (471,196 bytes) and speed. Ideas tested elsewhere
are not repeated: rules that withhold a key (X6), averaging trainings at reading time (X7), music made by rule (X8),
more test songs (X9). Checked first and dropped: keys written by the loops' own makers in Freesound names and tags
(only 124 new loops, 75 percent agreement with the annotators where both exist).

THE TEACHER. The published file deckie-key-2b4fe8fa.f16 (SHA-256 checked), read as kt_x4.shipped_scores reads it,
at each pitch shift of kt_cnn.TTA (-4 to +7 semitones, twelve readings), the answers turned back to the clip's own
pitch and their log-probabilities averaged (kt_cnn.predict's way), then the pinned lean added and the pinned
temperature applied: its own calibrated probabilities.

THE OPEN RECORDINGS IT LABELS. Every recording we may train on that has no human key:
  * the Free Music Archive's thirty-second clips of the 8,352 tracks under CC BY, CC0 or public domain (as letter X4:
    licence titles of the Attribution family with no NonCommercial, ShareAlike or NoDerivatives term, "CC0 1.0
    Universal", "Public Domain", "Public Domain Mark 1.0"; "Public Domain / Sound Recording Common Law Protection" left
    out);
  * the Freesound Loop Dataset's loops under CC0 1.0 or CC BY 3.0 that are not among the human-labelled loops, read as
    letter X3 reads a loop (repeated to at least 24 s; shorter than 0.75 s left out).
  Left out: any FMAK song (they are human-labelled), any recording by a validation uploader or artist (the shipped
  recipe's validation recordings, group % 5 == 0, stay unseen), and any recording whose teacher answer is not a key
  (its top probability under 0.5, the shipped rule for showing a key). A used recording's target is the teacher's 24
  probabilities, not one key.

THE STUDENT ("student" recipe). kt_cnn.Net, unchanged, from new random numbers. The shipped recipe's human-labelled
  training recordings (unchanged, one-hot targets) and the teacher-labelled open recordings (soft targets). Every
  batch of 32 holds h human-labelled recordings, h = round(32 * H / (H + 2000)) with H the human-labelled training
  count, so the human labels keep the share and the exposure they have in the shipped recipe; the rest of the batch
  is teacher-labelled. Total steps: the shipped recipe's (120 passes of ceil((H + 2000) / 32) steps), so the cost of
  training is the same; one "pass" below means that many steps. The same snippets, pitch shifts, optimiser, learning
  rate schedule, loss (cross-entropy against the target), validation every 4 passes on the shipped recipe's
  validation recordings and stopping rule (the best validation exact from pass 40 on). Lean: THE LEAN (x4_lean.json)
  against the student's training mix as its batches hold it (h/32 times the human share of minor plus the rest times
  the teacher targets' mean minor mass). Temperature: fitted as kt_x4.main_export fits it, on the validation
  recordings read as shipped. Exported as kt_x4.folded does (16-bit numbers), read once, as shipped.

THE CANDIDATE, named here: the student recipe with seed 400 (torch.manual_seed(400), numpy default_rng(0) for the
  order, snippets and shifts), as the shipped recipe's seeds. It is the one model scored against the shipped one.

HOW MUCH ONE TRAINING RUN VARIES. Both recipes trained three times, every run read as shipped:
  shipped recipe R0 (seeds as shipped: kt_x4.py cnn mix unchanged), R1, R2 (torch.manual_seed and the training
  default_rng both 1, then 2; the 2,000 pseudo-labelled clips drawn with default_rng(0) as kt_x4 draws them);
  student recipe C0 (the candidate), C1, C2 (seeds 1, then 2).
  The spread of R0 to R2 and of C0 to C2 is reported on every measure. Nothing is chosen among them.

THE CHECK BEFORE THE COMPARISON. R0 read as shipped must land within 1.0 point of the published file on MTG on each
  of: every song given a key, exact; shown keys right; a key shown, percent of songs. If not, the set-up is not the
  shipped one, and the candidate is compared with R0 to R2 as well as with the file, and the report says so.

THE MEASURES, on the three outside sets (MTG: the 1,270 clips with a plain label and an Apple reading; GiantSteps+:
  the 468 single-key clips, modal names by their third; GiantSteps Key: the 604 with a plain label), for the published
  file S and the candidate C0, both at the shipped threshold 0.5:
  * a key shown, percent of songs; shown keys right; home note only and those right; not sure; wrong keys shown per
    100 songs;
  * every song given a key: exact, major-labelled, minor-labelled; the mode right when the home note is right;
  * shown keys right at S's share of songs shown (C0's most confident songs);
  * C0 against S on every song given a key: the clips only one has right and the exact sign test.
  Against Apple (MTG only), kt_x5.py's paired comparison unchanged: on the clips where C0 shows a key at 0.5, C0's
  share right minus Apple's on those same clips, the paired bootstrap's 95 percent interval (10,000 draws, seed
  20261204) and the exact sign test; the same for S, beside it.

WHAT COUNTS AS BETTER, fixed here.
  Better: letter X4's replacement rule against S: at S's share of songs shown on each set, C0's most confident songs
    are right more often than S's shown keys on MTG and on at least one of the other two sets, and not more than a
    point worse on the third; and C0 shows no more wrong keys per 100 songs than S on MTG (a missing key is better
    than a wrong one).
  Beyond wobble: on MTG, C0's gain at S's share shown is larger than the largest gap on that measure between any two
    of R0, R1, R2.
  Ahead of Apple: kt_x5's rule, the difference above zero and its interval excluding zero.
  MTG is the set looked at in letters X4 and X5 and by other trials since; a gain here needs clips not yet read to be
  confirmed."""
