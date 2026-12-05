# Key trial X29: two candidates written down before any fresh song exists

Dated Dec 5, 2026. Decided by the owner that day: the combination below is recorded now, so that it cannot be
adjusted after fresh songs are scored. Nothing was trained for this page and nothing that ships changed. The same
text is at the top of `kt_x29.py`; if the two ever differ, the script's is the one that was fixed.

Words used: the **home note** is the note a song rests on; the **mode** is major or minor; the **lean** is the share
of music the reader assumes is minor when it turns its scores into probabilities (55.2 percent as shipped); a
**shown key** is one the reader is at least half sure of.

## What is fixed

**The lean rule, "dance only".** A song is sorted club, other or unclear exactly as key trial X25 sorts it
(`kt_x25.py`: from the sound-class scores the engine already computes, club when the club score is at least twice
the other score and at least 0.02). A club song is read assuming **78.3 percent** of such music is minor, X25's
count on human-labelled open recordings outside every test set. Every other song, other or unclear, is read with
the shipped lean, **55.2 percent**, exactly as today. The lean is applied the way the shipped reader applies it.
The threshold stays 0.5 and the three answers (a key, the home note, not sure) stay as shipped.

**Candidate A: the teacher recipe, with the lean rule.** The recipe is key trial X10's (`kt_x10.py`, recipe
"student": the shipped model labels open recordings and a new model of the same size learns from them). One
training differs from the next by about a point, so A is scored as **three trainings, seeds 0, 1 and 2**, made when
the fresh songs are scored. The verdict is on the mean of the three, and each is reported.

**Candidate B: the shipped file, with the lean rule.** No new training. It is what could ship soonest.

**The fresh songs.** Songs no key trial has scored a reader on. They are scored once.

**The measures, on the fresh songs Apple has read.**

1. Among the keys the candidate shows: its share right minus Apple's on the same songs, with the paired interval
   and sign test of `kt_x5.py`. **Ahead** means the difference is above zero and its interval excludes zero.
2. Every song given a key: the key right, beside Apple's and the shipped reader's.
3. Against the shipped reader on the same songs: **better** means the key right on every song is higher with a
   paired interval that excludes zero, and the songs not sorted club are not worse by more than half a point.
4. Reported beside them: the home note right, the mode right given the home note for major- and minor-labelled
   songs, the share of songs shown a key, and the share of songs sorted club.

**What may not change before then:** how a song is sorted, the two shares, the recipe, the seeds, the threshold,
and these measures.

## Why these two: a look back, not a test

Key trial X25 let the lean follow the style of the music. It gained on the two club sets and lost on GTZAN, because
one share for all music that is not club was too coarse, and so it failed its own bar. The question then asked was
what happens if the lean is changed for club songs only. The table answers it on the three sets every trial has
used. **It was computed after X25's results were seen, on clips that have been looked at many times, so it is the
reason for the candidates and not evidence that they work.** `python kt_x29.py lookback` remakes it from the sheets
in this folder.

Clips: 2,709 (MTG, GiantSteps Key and GTZAN with a plain label and an Apple key). Sorted club: 41.7 percent.
Apple, every clip given a key: 67.8.

| Reader | Lean | Key right, every clip | MTG | GiantSteps Key | GTZAN | Change from the same reader without the rule, points (interval) | Home note right | Keys shown | Deckie right | Apple right, same clips | Deckie minus Apple, points (interval) | major-labelled | minor-labelled |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| the shipped file | as shipped | 63.2 | 60.9 | 63.7 | 66.4 |  | 73.9 | 2,016 | 72.8 | 74.3 | -1.5 (-3.3 to +0.3) | +8.2 | -6.1 |
| the shipped file | dance only | 64.6 | 63.0 | 65.7 | 66.4 | +1.4 (+0.8 to +2.1) | 74.3 | 2,030 | 73.6 | 74.2 | -0.6 (-2.3 to +1.1) | +4.1 | -2.7 |
| the teacher recipe, one training (X10's C0) | as shipped | 64.6 | 63.0 | 63.8 | 67.5 |  | 74.1 | 2,020 | 74.0 | 74.7 | -0.6 (-2.4 to +1.1) | +6.5 | -3.9 |
| the teacher recipe, one training (X10's C0) | dance only | 65.9 | 64.8 | 66.2 | 67.5 | +1.4 (+0.6 to +2.1) | 74.6 | 2,047 | 75.1 | 74.5 | +0.5 (-1.2 to +2.2) | +1.9 | -0.1 |

What the look back shows, and no more:

- With the rule, both club sets gain about two points and GTZAN does not move, since almost none of it is sorted
  club. That is the fault of X25's rule removed.
- The rule and the teacher recipe add up. Together they are half a point ahead of Apple on the keys shown, which
  is level (the interval runs from 1.2 behind to 2.2 ahead), and the difference between major- and minor-labelled
  songs nearly closes (+1.9 and -0.1, from +8.2 and -6.1).
- The home note hardly moves (74.6 percent against Apple's 77.4). On every clip Apple is still ahead (67.8 against
  65.9). The rule changes what the reader assumes, not what it hears.

## What is not known

- **Whether any of it holds on fresh songs.** That is what the candidates are written down for.
- **The teacher recipe's row is one training** (X10's C0). Other trainings of the recipe land about a point either
  side. Candidate A is three trainings for that reason.
- **The sorting was run on previews and excerpts,** with the published sound classifier and not the engine's own
  copy of it (X25, "What I could not verify"). A whole song could sort differently.
- **The club share (78.3) rests on 253 recordings.**
- **The shipped file's first row reads 63.2 here and 63.3 in other letters:** the sheets used here come from a
  Python copy of the reader that differs from the Swift core on one clip of 2,709.
- **Where fresh songs will come from** is not settled: the sealed batch of the labelling plan
  (`docs/research/x20-labelling-plan.md`) once people have labelled it, or another source the owner approves.
