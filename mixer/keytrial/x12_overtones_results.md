# Key trial X12: overtones in view

Dated Dec 5, 2026. A new way to make Deckie's learned key model itself better, tried once: the model's first layer
is shown each pitch together with the pitches where its overtones lie. **Evaluation only: nothing that ships
changed. No model file was published, and no audio, data set or trained number is in the repository.** The sheet
`x12_clips.tsv` holds clip ids, labels, Apple's key, and each reader's key and probability.

**The answer.** No gain that can be told from chance. Over MTG, GiantSteps Key and GTZAN together, the model with
overtones in view shows keys that are right 72.4 percent of the time against the shipped recipe's 72.1, each the
mean of four trainings at the shipped reader's coverage: +0.3 points, 95 percent interval -1.5 to +2.3. By the rule
fixed before the run the two are **not told apart**. It costs a third more arithmetic, so it is not worth carrying
forward as it stands.

Terms: the *home note* is the note a song rests on (the A of A minor); the *mode* is major or minor; a *shown key*
is one the reader is at least half sure of; an *overtone* is one of the fainter, higher pitches every played note
sounds along with itself; a *training* is one run of teaching the model from a given starting seed.

## The idea, written before any score (Dec 5, 2026)

A played note also sounds at twice, three times, four times and five times its pitch. Three times is the note a
fifth above; five times is the major third. So a bass line on A puts faint energy on E and on C sharp that nobody
played. The learned reader's two commonest wrong keys are exactly those: the key a fifth away, and the right home
note with the wrong mode. Letter R found the same for the untrained readers and took overtones out by hand. The
learned model was never given the means: its layers look at small neighbourhoods of the spectrogram, and a pitch
does not meet its own octave inside one unit's view until the last block, where only one position every four
semitones is left. It can count how loud each pitch is; it cannot tell a played note from an overtone.

**The change.** The input stays the same spectrogram. The first layer reads nine copies of it, each moved along
the pitch axis, so that beside the loudness at a frequency f it sees the loudness at 2f, 3f, 4f, 5f, f/2, f/3, f/4
and f/5. No new audio, no new label, no teacher, the same front end. The model grows by 2,400 numbers (237,998
against 235,598) and about a third in arithmetic.

**The one candidate, H**: the shipped recipe with that one change. **The baseline, B**: the shipped recipe
unchanged. Both are trained here, four times each (seeds 1 to 4), because one training alone wobbles by about a
point (letter X7).

**The measures and the verdict** are at the top of `kt_x12.py`, fixed in the same commit as this page, before any
model of the trial was trained. In short, on MTG, GiantSteps Key and GTZAN together (the pool of letters X9 and
X7):

- M1: every clip given a key, percent exact.
- M2: shown keys right when each reader shows as many keys as the shipped reader does. This carries the verdict.
- M3: as shipped (a key shown at 0.5), against Apple on the same clips.
- **Better** means H minus B in M2 is above zero with a 95 percent interval clear of zero (the interval counts the
  chance in the clips and in the trainings), and M1 is not lower. **Worse** is the mirror. Anything else is **not
  told apart**. A true gain under about a point and a half is likely to land there with four trainings an arm.
- The idea also makes a prediction that can fail: fewer wrong keys a fifth away and fewer wrong modes on the right
  home note, and little change in relative keys.

## What changed after the plan, and when

Nothing in the idea, the candidate, the measures or the verdict changed. Two things happened in the running:

1. **The second round of trainings was run twice.** The cloud machine was paused while B3, H3, B4 and H4 were at
   pass 4 of 120, and they were lost. They were started again from nothing with the same seeds, as the plan says
   for a training that crashes. No test clip had been read by then. The first round (B1, H1, B2, H2) was complete
   and was kept.
2. **The per-clip sheet was added after the tables were first read.** `kt_x12.py tables` now also writes
   `x12_clips.tsv`. The tables were written again and are the same, figure for figure.

## What was done

1. **The plan was committed first** (commit d866b8e, Dec 5, 2026): this page's section above and the top of
   `kt_x12.py`, before any model of the trial was trained.
2. **The data of letters X2 to X4 was fetched again** with `kt_fetch.py`, and every file's checksum matched. The
   features came out as in letter X7: 1,129 human-labelled recordings and 8,332 open clips read, a training mix of
   2,941 recordings plus 188 for validation, 52.4 percent minor, the same for all eight trainings. GTZAN was
   fetched with `x9_fetch.sh`.
3. **A self-test on a made tone** (`kt_x12.py selftest`) confirmed that the nine copies look where a note's
   overtones are.
4. **Eight trainings**, four of the shipped recipe (B1 to B4) and four with overtones in view (H1 to H4), on one
   thread each, torch 2.15.0, about two hours each.
5. **Every model was read as shipped**, with the published file S beside them, and the tables were written once.

<!-- tables: written by kt_x12.py tables; begin -->

### The check before the figures

The published file S read here, MTG (1,270 clips): every song given a key 60.94 (shipped 60.9), shown keys right 69.94 (69.9), a key shown 73.07 (73.1). Pooled: 72.8 percent right against Apple's 74.3 on 2,016 shown clips (letter X9: 72.8 against 74.3 on 2,016). The check passes.

Clips in the pool (Apple has read them): MTG 1,270, GiantSteps Key 603, GTZAN 836; in all 2,709. S shows a key on 928 (MTG), 483 (GiantSteps Key), 605 (GTZAN): 2,016 in all, the coverage M2 is read at.

### The trainings (validation recordings only; no test clip)

| Training | Numbers | Stopped at pass | Validation exact, percent (188 recordings) | Temperature | Training time, hours |
|---|---:|---:|---:|---:|---:|
| B1 | 235,598 | 100 | 69.7 | 1.352 | 1.7 |
| B2 | 235,598 | 72 | 69.1 | 1.308 | 1.7 |
| B3 | 235,598 | 104 | 70.7 | 1.352 | 1.9 |
| B4 | 235,598 | 92 | 70.7 | 1.398 | 2.0 |
| H1 | 237,998 | 56 | 69.1 | 1.308 | 2.0 |
| H2 | 237,998 | 76 | 68.6 | 1.398 | 2.0 |
| H3 | 237,998 | 60 | 67.6 | 1.398 | 2.2 |
| H4 | 237,998 | 120 | 69.7 | 1.398 | 2.3 |

Validation exact, mean of four: B 70.1, H 68.8. HV, the H training with the highest validation exact (a tie to the lower seed): H4.

### The main table: the pool (MTG, GiantSteps Key and GTZAN together)

| Reader | M1: every clip given a key, exact | M2: shown keys right at the shipped coverage | M3: key shown, percent of clips | Clips shown | Deckie right | Apple right on the same clips | Deckie minus Apple, points | 95 percent interval | Wrong mode per 100 shown: Deckie | Apple |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S, the shipped file | 63.2 | 72.8 | 74.4 | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 10.0 | 9.6 |
| B1, the shipped recipe, seed 1 | 63.2 | 73.0 | 74.1 | 2,007 | 73.1 | 74.2 | -1.1 | -3.0 to +0.8 | 9.8 | 9.3 |
| B2, the shipped recipe, seed 2 | 63.2 | 72.4 | 72.5 | 1,964 | 73.1 | 74.0 | -0.9 | -2.9 to +0.9 | 9.4 | 9.5 |
| B3, the shipped recipe, seed 3 | 63.6 | 73.3 | 74.2 | 2,009 | 73.3 | 74.2 | -0.9 | -2.8 to +0.9 | 8.8 | 9.2 |
| B4, the shipped recipe, seed 4 | 60.5 | 69.8 | 72.5 | 1,965 | 70.3 | 74.7 | -4.4 | -6.4 to -2.3 | 12.1 | 9.1 |
| **B, mean of four** | **62.6** | **72.1** | 73.3 | 1,986 | 72.5 | 74.3 | -1.8 | | 10.0 | 9.3 |
| H1, overtones in view, seed 1 | 62.3 | 71.8 | 71.1 | 1,926 | 72.7 | 74.2 | -1.6 | -3.4 to +0.3 | 10.0 | 9.7 |
| H2, overtones in view, seed 2 | 62.3 | 71.3 | 72.6 | 1,968 | 71.8 | 75.1 | -3.3 | -5.2 to -1.4 | 10.8 | 9.3 |
| H3, overtones in view, seed 3 | 63.8 | 73.7 | 69.4 | 1,880 | 75.2 | 75.2 | +0.1 | -1.7 to +1.8 | 9.1 | 9.7 |
| H4, overtones in view, seed 4 | 63.8 | 72.9 | 74.8 | 2,025 | 72.9 | 73.9 | -1.0 | -2.9 to +0.8 | 9.4 | 9.7 |
| **H, mean of four** | **63.0** | **72.4** | 72.0 | 1,950 | 73.1 | 74.6 | -1.5 | | 9.9 | 9.6 |
| BE4, B's four averaged into one reader | 63.5 | 73.2 | 75.7 | 2,051 | 72.7 | 74.5 | -1.7 | -3.6 to +0.1 | 9.9 | 9.4 |
| HE4, H's four averaged into one reader | 64.6 | 74.0 | 75.1 | 2,034 | 73.8 | 74.4 | -0.6 | -2.4 to +1.2 | 9.4 | 9.7 |

### H minus B, and the verdict

| Measure | B, mean of four | H, mean of four | H minus B, points | 95 percent interval (clips and trainings) | Each B training | Each H training |
|---|---:|---:|---:|---:|---|---|
| M1: every clip given a key, exact | 62.6 | 63.0 | +0.4 | -1.2 to +2.2 | 63.2, 63.2, 63.6, 60.5 | 62.3, 62.3, 63.8, 63.8 |
| M2: shown keys right at the shipped coverage | 72.1 | 72.4 | +0.3 | -1.5 to +2.3 | 73.0, 72.4, 73.3, 69.8 | 71.8, 71.3, 73.7, 72.9 |
| M3: Deckie minus Apple on the keys shown at 0.5 | -1.8 | -1.5 | +0.4 | | -1.1, -0.9, -0.9, -4.4 | -1.6, -3.3, +0.1, -1.0 |

**Verdict by the rule fixed before the run: NOT TOLD APART.** (Better: H minus B in M2 above zero with its interval clear of zero, and M1 not below zero. Worse: M2 below zero with its interval clear of zero.)

Against Apple, the one file that would be carried forward (H4, chosen on the validation recordings): 72.9 percent right against Apple's 73.9 on the 2,025 clips it shows, -1.0 points (-2.9 to +0.8; only Deckie right 168, only Apple right 189, sign test p = 0.290); wrong mode per 100 shown 9.4 against Apple's 9.7: **not behind and safer**.

### Each set alone, and the label's mode (means of four trainings)

| Clips | Number | M1: B | H | H minus B | M2: B | H | H minus B | Deckie minus Apple at 0.5: B | H |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG | 1,270 | 60.4 | 61.1 | +0.7 | 70.1 | 70.4 | +0.3 | -1.5 | -0.8 |
| GiantSteps Key | 603 | 63.2 | 63.8 | +0.5 | 71.2 | 71.6 | +0.4 | -4.9 | -4.4 |
| GTZAN | 836 | 65.6 | 65.5 | -0.1 | 76.0 | 76.2 | +0.2 | +0.1 | -0.2 |
| major-labelled, the pool | 840 | 63.2 | 61.6 | -1.6 | 71.5 | 69.9 | -1.6 | +8.4 | +7.0 |
| minor-labelled, the pool | 1,869 | 62.3 | 63.7 | +1.3 | 72.4 | 73.6 | +1.1 | -6.7 | -5.4 |

GiantSteps+ (468 single-key clips, not in the pool: the same recordings as GiantSteps Key with revised labels). Every clip given a key, exact: S 79.9, B 78.9, H 79.5. A key shown at 0.5 and those right: S 83.8 and 89.3, B 81.7 and 88.6, H 81.6 and 89.1.

### What the idea predicted: wrong keys by kind (every clip of the pool given a key; per 100 clips; means of four)

| Reader | Right | A fifth away | Right home note, wrong mode | Relative key | Other |
|---|---:|---:|---:|---:|---:|
| S, the shipped file | 63.2 | 8.5 | 10.7 | 5.5 | 12.0 |
| B, mean of four | 62.6 | 8.6 | 11.1 | 5.6 | 12.0 |
| H, mean of four | 63.0 | 9.0 | 10.3 | 5.4 | 12.3 |
| H minus B | +0.4 | +0.3 | -0.9 | -0.2 | +0.3 |

The prediction: fewer keys a fifth away and fewer wrong modes on the right home note under H, and little change in relative keys.

<!-- tables: end -->

## What can be said

- **The check passed.** The published file read here gives the shipped figures on MTG and letter X9's pooled
  figures exactly, so the clips, labels and reading are the ones the earlier letters used.
- **No gain that can be told from chance.** H minus B is +0.4 points on every clip given a key (interval -1.2 to
  +2.2) and +0.3 on shown keys right at the shipped coverage (-1.5 to +2.3). The verdict is "not told apart".
- **The small plus rests on one weak training of the baseline.** B4 scored 60.5 on every clip given a key where
  B1 to B3 scored 63.2 to 63.6; H's four ran from 62.3 to 63.8. Without B4 the baseline's mean is 63.3, above H's
  63.0. This is the wobble letter X7 measured, seen again.
- **The prediction held by half.** Wrong modes on the right home note fell from 11.1 to 10.3 per 100 clips, as
  predicted. Keys a fifth away did not fall (8.6 to 9.0). Neither change is larger than what trainings differ by,
  and no interval was fixed for them, so neither is a finding.
- **What moved is the balance between the modes, not the total.** H is right more often on minor-labelled clips
  (+1.3 points) and less often on major-labelled ones (-1.6). That is the trade a lean toward minor makes, which
  letter X6 found does not put Deckie ahead. It fits the idea (fewer minor songs read as major once the
  overtone on the major third can be discounted), but it is paid for in major songs.
- **Against Apple nothing changed.** The mean difference on shown keys is -1.5 points for H and -1.8 for B. The
  one file that would be carried forward, H4, is at -1.0 (interval -2.9 to +0.8) with slightly fewer wrong modes
  than Apple, which letter X7's words call "not behind and safer". Two of the baseline's own trainings (B2 and B3)
  meet the same words, so this does not set H apart.
- **On the validation recordings H was a little lower** (68.8 percent against 70.1, means of four), and three of
  its four trainings stopped earlier (passes 56, 76 and 60). Every setting was kept as the shipped recipe has it,
  so H was not tuned.
- **The four averaged into one reader** do better under H than under B (64.6 against 63.5 on every clip given a
  key, 74.0 against 73.2 on shown keys right). This was reported, not part of the verdict, and it has no interval.
  It is one draw of each and should not be read as a result.
- **What this says about the model.** Letter X4 found that more data of the kinds at hand does not move it, and
  letter X7 that averaging trainings does not. This trial adds that giving the first layer a view of overtones
  does not either, to within about a point and a half. The remaining wrong keys are not mainly overtones the
  model could not see.
- **Recommendation.** Do not carry H forward. It costs a third more arithmetic and a change to the Swift reader
  for no gain that can be shown.

## What I could not verify

- **Whether a true gain under about a point and a half exists.** Four trainings an arm cannot show one; the plan
  said so before the run. Seeing half a point would take many more trainings than four an arm.
- **Whether H tuned for itself would do better.** Its trainings stopped earlier than B's, which may mean the
  shipped recipe's settings do not suit it. Tuning them would need more labelled recordings than the 188
  validation ones to choose on.
- **Whether the averaged readers' difference is real.** One reader of each was made.
- **Other ways of giving the model this view**: more or fewer copies, a wider first layer, or copies that reach
  above the 126 bands (the copy for 5f is silent above 415 Hz). One candidate was fixed and one was scored.
- **The Swift side.** H was read in Python only; no Swift reader for it was written or checked.
- **The test sets have been looked at many times** (letters X4 to X9, and this trial once). GiantSteps Key has 603
  of its 604 clips in the pool, because Apple gave no key for one.

## What I could not verify

(written after the tables)

## To remake

Data and features as in `README.md` ("Data", "Training on data that could ship", "Research X4", `kt_fetch.py`,
"Research X9"), the published file `deckie-key-2b4fe8fa.f16` in `$DECKIE_KT_CACHE`, then from this folder:

```bash
venv/bin/python kt_x7.py gtzan <folder> --jobs 4
```

```bash
venv/bin/python kt_x12.py selftest
```

```bash
venv/bin/python kt_x12.py train B 1 --threads 1
```

The same for `B 2`, `B 3`, `B 4`, `H 1`, `H 2`, `H 3`, `H 4` (about two hours each; four can run at once). Then:

```bash
venv/bin/python kt_x12.py read --jobs 4
```

```bash
venv/bin/python kt_x12.py tables
```

| File (not committed) | Seed | SHA-256, folded 16-bit numbers |
|---|---:|---|
| B1, `x12_B1.pt` | 1 | 2b44f16d453316e7ea78c035fa8ced832830e781cea4af3f821e92f1362b2c6a |
| B2, `x12_B2.pt` | 2 | 3afc6c74f52212a4bfe7c3311e7499fee35de9f5997f36677a1a18c3b358efd6 |
| B3, `x12_B3.pt` | 3 | 69f8fa2e7910ed6caba652a9890c6588bb30218d6d257568c12382887fa4e639 |
| B4, `x12_B4.pt` | 4 | 1e5361e241beaa1bf36e2fcd0b78f008fd8b193c91b38bdeba3b125493c2572e |
| H1, `x12_H1.pt` | 1 | b69324809df8bdd602e2e314e6053aef78fcad1863b9fe10b2ae099a98a321cb |
| H2, `x12_H2.pt` | 2 | 43cc15963ce6d208f28cb61aa80ee3f57de5eb06ac5f1e3aeaa5baf6eb313bbc |
| H3, `x12_H3.pt` | 3 | 597e05fa6154699a151513665e68c95dd6c543dde47a6357aae5688b3a483495 |
| H4, `x12_H4.pt` | 4 | 90adc8b4d10ce717435d660b5d264e977638e2ac4b6aecc25b9465c8c3868cd7 |

These hashes are what this machine made (one thread, torch 2.15.0, CPU). Another machine may make different ones.
