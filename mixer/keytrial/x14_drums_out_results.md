# Key trial X14: the drums taken out before the key model listens

Dated Dec 5, 2026. One change of design for Deckie's learned key model, tested once and reported in full. Script:
`kt_x14.py`; the design, the one candidate and the measures were fixed at its top and committed (8cd02b1) before any
test score was looked at. **Evaluation only: no audio, data set or trained number is committed, and no model file is
published.**

Terms: a *shown key* is one the reader is at least half sure of (the shipped threshold, 0.5); the *home note* is the
note a song rests on; the *mode* is major or minor; *exact* means home note and mode both right.

## In plain words

TODO

## What I built, and why

**The question.** The shipped model and Apple's reader find the home note about equally often; Apple is better at
the mode on minor-labelled songs. Apple's reader very likely separates drums, bass, vocals and other instruments
before it judges the key. Deckie's model hears everything at once. Does it read the key better when it is also shown
the music with the drums turned down?

**The separation.** The model already works from a picture of the sound: 126 pitch bands (24 to the octave from
55 Hz), five frames a second. On that picture a held note is a thin line that runs on in time; a drum hit is a
smear across many bands that is gone a moment later. Two median filters tell them apart (the standard method,
Fitzgerald 2010):

- for each band, the middle value of five frames in time (one second): what is still there a moment later;
- for each frame, the middle value of 25 bands in pitch (half an octave either side): what the neighbours in pitch
  also have;
- each band of each frame keeps the share a² / (a² + b²) of its magnitude, a being the first value and b the
  second. A held note keeps nearly all of itself, a drum hit nearly none, steady noise half.

The two lengths were set by reasons, not by trying values on songs. Five frames: one hit lands in at most two
neighbouring frames, so five is the shortest window in which a single hit is always outvoted. Twenty-five bands: a
held note's peak, even a low bass note smeared to about 7 bands, is narrower than half the window, and a drum covers
an octave or more.

Tried once on a made-up mix before anything was trained (`python kt_x14.py made`; no recording involved):

| Part of the made-up mix | Its energy kept in the sustained layer, percent |
|---|---:|
| held chord (A, C, E) | 98 |
| short bass note (0.2 s, off the beat) | 83 |
| kick on every beat | 21 |
| snare on every second beat | 9 |
| hat on every half beat | 37 |

It is a rough split, far short of separating instruments, and its limits were written down beforehand: a kick on
every beat of a fast track looks steady in time, a kick tuned to a note is a note, and notes shorter than about
0.4 s lose part of their energy.

**The choice: the sustained part beside the full sound, not instead of it.** The principle is to take nothing away.
A split this rough removes some of the music with the drums, and a model cannot put back what a filter threw out,
while a layer it does not need costs it nothing to ignore. With both layers the new model can do everything the
shipped one can, so any difference between the two comes from what the sustained layer adds.

**The model.** The shipped shape with two input layers instead of one. Only the first layer of the model grows:
235,900 numbers against 235,598 (471,800 bytes against 471,196). Everything else is the shipped recipe
(`kt_x4.py cnn mix`): the same 941 human-labelled recordings and 2,000 pseudo-labelled clips, the same 188
validation recordings for the stopping pass and the temperature, the same lean, the same threshold of 0.5, read once
as shipped.

**What it would add in reading time.** Measured by `python kt_x14.py cost` on this machine (one thread of a 2.3 GHz
server processor), for a two-minute song:

TODO cost table

**Six trainings, side by side.** The shipped recipe three times (R0, R1, R2) and the sustained recipe three times
(D0, D1, D2), on one machine. With one seed, both recipes see the same snippets at the same pitch shifts in the same
order; only the model's input differs. The candidate, named before any score: **D0**, the sustained recipe with the
shipped seeding.

**The data, fetched again for this trial** (`kt_fetch.py`, `x9_fetch.sh`; every file's checksum matched): the
training audio is the shipped model's and nothing else (711 Freesound loops under CC0 or CC BY, 373 FMAK songs and
8,352 Free Music Archive clips under CC BY, CC0 or public domain, 48 public-domain Clavier recordings; 8,332 of the
8,352 clips could be read, the same count as letter X4). The test sets were used for scoring only.

**What happened on the way, and what was added.** Three things changed after the plan was committed, all before any
trained model had read a test clip, and none of them touches the design, the candidate or the measures:

- *The first attempt was lost.* The cloud machine was paused while the six trainings were at passes 64 to 72 of 120.
  No model had been saved and no test clip had been read. All six were started again from nothing with the same
  seeds. Each training now saves its state at every validation pass and picks up from it; `x14_runs.tsv` records
  for each run whether it was picked up and after which pass.
- *The sustained layers are made once and shared.* Each sustained training first held its own copy (2.4 GB each,
  too much for the machine); they now read one copy on disk (`python kt_x14.py sustain`), stored at 16 bits.
- *Two figures were added on request*: the home note right on every clip given a key, and the same on the clips the
  shipped reader is not sure of. They were added to the script (commit 246fcff) before any candidate had been
  scored.

<!-- tables: written by kt_x14.py tables; begin -->
<!-- tables: end -->

## What can be said

TODO

## What I could not verify

TODO
