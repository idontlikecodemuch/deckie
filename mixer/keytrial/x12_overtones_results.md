# Key trial X12: overtones in view

Dated Dec 5, 2026. A new way to make Deckie's learned key model itself better, tried once: the model's first layer
is shown each pitch together with the pitches where its overtones lie. **Evaluation only: nothing that ships
changed. No model file was published, and no audio, data set or trained number is in the repository.**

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

(nothing so far)

## What was done

(written after the run)

<!-- tables: written by kt_x12.py tables; begin -->
<!-- tables: end -->

## What can be said

(written after the tables)

## What I could not verify

(written after the tables)

## To remake

(written after the run)
