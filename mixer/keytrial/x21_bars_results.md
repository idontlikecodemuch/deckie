# Key trial X21: telling the key model where the bars are

Dated Dec 5, 2026. One change of design for Deckie's learned key model, tested once and reported in full. Script:
`kt_x21.py`. The design, the one candidate and the measures were written at its top and committed (10e7e23) before
any model was trained or any test score was looked at. **Evaluation only: no audio, data set or trained number is
committed, and no model file is published.**

Words used: a key is a *home note* and a *mode* (major or minor). The *scale* is the seven notes a major key and its
relative minor share (the Camelot number). A *shown key* is one the reader is at least half sure of (the shipped
threshold, 0.5). *Not sure* (of the published file): it shows neither a key nor a home note. A *grid* is the constant
4/4 bar grid Deckie's engine fits to the beats its beat reader finds.

## In plain words

(written after the tables)

## What I built, and why

**Why bars.** Key trial X19 found that Apple's lead is the home note (73.9 percent against 77.4 over every clip),
mostly "right notes, wrong home", and mostly in the clips the shipped reader is not sure of. Which note is home is
heard in time: it is what the bass and the chords land on at the strong beats, and where phrases come to rest at the
ends of bars. The shipped model averages its scores over every moment of a song without knowing which moments are
downbeats. Deckie's engine already knows.

**The beat reader.** The one that ships: Beat This! final0 (the pinned ONNX file of `core/Tools/fetch-models.sh`),
fed by the Beat This! package's own front end and peak picking, the pipeline `make_beat_fixtures.py` checks the Swift
port against; the beats become a grid by `fit_grid` in `mixer/analyze.py`, which `GridFit.swift` ports. It reads the
very signal the key model's spectrogram is made from, the same way for training recordings and test clips.

**No steady beat.** The engine's own rule decides: a grid exists when `fit_grid` returns one (16 beats or more) and its
confidence is at least 0.5, the level under which the engine flags `low_grid_confidence`. Otherwise the four bar
planes are zero. Zero is not a place in the bar (on a grid each pair of planes has length one), so the model can tell
"no bars" from any position, and it meets the same zeros in training (the Clavier recordings, loops with no steady
pulse) as on a test clip. The key is still read.

**The change: four input planes.** The principle, fixed first: tell the model, do not force it. The grid enters as
input beside the spectrogram, and the model learns from the labels what to make of it; nothing about which beats matter
is written in by hand, and the rest of the model is the shipped one. A spectrogram laid out per beat, the other way
the task named, would change the time scale every layer was built for and make the model a different model.

- The place in the bar is an angle, phi = (time since the first downbeat) / (four beats), modulo one, given as the
  cosine and sine of 2 pi phi (a bar is a circle; the angle has no seam at the bar line), and of 4 pi phi (the half
  bar: beats 1 and 3, the strong beats of 4/4, apart from 2 and 4).
- The beat itself is not given: at five frames a second a beat lasts 1.7 to 3 frames, too few to carry a cycle; a bar
  lasts 7 to 12.
- The planes are the same at every frequency and sit beside the spectrogram as four more input channels of the first
  layer: 1,200 more numbers (236,798 in all, 473,596 bytes as 16-bit numbers). Pitch shifts in training move the
  spectrogram and leave the planes.
- The start: the bar model is the shipped recipe's starting model for the same seed, with the 1,200 new weights at
  zero, and it sees the same batches. At its first step it computes what the shipped recipe computes; B_i and R_i
  differ only in what the teaching makes of the planes.

Everything else is the shipped recipe (`kt_x4.py cnn mix`): data, snippets, pitch shifts, steps, stopping rule, lean,
temperature, the 0.5 threshold.

**The runs.** Three trainings of the bar recipe (B0, B1, B2) and three of the unchanged shipped recipe (R0, R1, R2),
made here, one processor thread each; seeds 400 (the shipped seed), 1 and 2. **The candidate, named before any
training, is B0.** S is the published file `deckie-key-2b4fe8fa.f16`.

## The tables

Written by `python kt_x21.py tables` from the per-clip sheets alone (`x21_clips_mtg.tsv`, `x21_clips_gs.tsv`,
`x21_clips_gtzan.tsv`: clip ids, labels, Apple's key, the grid's tempo where the engine would keep a grid, the
published file's and the candidate's 24 probabilities, and each other run's likeliest key and its probability).

<!-- tables: written by kt_x21.py tables; begin -->
<!-- tables: end -->

## What can be said

(written after the tables)

## What I could not verify

- **The Swift side.** No Swift toolchain or phone was at hand. The bar model is the shipped network with a first
  layer of five inputs in place of one (1,200 more numbers, 236,798 in all, 474 kB as 16-bit numbers), so it fits
  where the shipped one fits, but `LearnedKey.swift` would need to take the four planes and the engine
  (`Analyser.swift`) would need to read the key after the beat stage rather than before it. That port, its parity
  with the Python reader and its speed on a phone were not done. The first layer has five times the inputs, about
  a sixth more arithmetic in all if done plainly; computed once per frame instead (the planes are the same at every
  frequency) it adds next to nothing. Not measured.
- **The beat reader in Python, not Swift.** The grids come from the Beat This! package's own front end and peak
  picking with the pinned ONNX file, and `fit_grid` from `mixer/analyze.py`. The Swift port is checked against this
  pipeline by `make_beat_fixtures.py` on a few clips, not here on these clips; any difference between them would
  move some clips across the 0.5 confidence line.
- **What the beat reader was trained on.** Beat This! was trained on public beat sets; I did not check whether any
  of them holds test songs. If some do, its grids on those clips would be better than on unseen music. That does
  not reach the key labels, but the grids on the test clips could be a little better than Deckie would find in use.
- **Apple was not run here.** Its keys are the ones recorded in earlier trials (`x5_same_songs.tsv`,
  `x9_giantsteps_apple.tsv`, `x9_gtzan_apple.tsv`), as in X16.
- **R0 is not the published file.** It is the shipped recipe trained here at the shipped seed; S, the published
  file, is shown beside it. Their difference is the machine and library versions, not the recipe.
- **Three trainings a side.** Spreads over three seeds show how much luck moves a result; they do not give its
  size with any precision.
- **The test sets are not fresh.** MTG, GiantSteps Key and GTZAN have been read by every earlier key trial; nothing
  here was chosen on them, but the design follows from X19, which looked at them.
- **Unread recordings.** As in X16, two FMAK recordings and one loop could not be decoded (1,129 of 1,132 human-
  labelled recordings used).

## How to remake it

```bash
export DECKIE_KT_DATA=/path/outside/the/repo/data DECKIE_KT_CACHE=/path/outside/the/repo/cache
```

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py fma && python kt_fetch.py wtc
```

```bash
bash x9_fetch.sh <folder> gtzan && ln -s <folder>/gtzan $DECKIE_KT_DATA/gtzan && bash ../../core/Tools/fetch-key-model.sh --into $DECKIE_KT_CACHE && bash ../../core/Tools/fetch-models.sh --beat-this
```

```bash
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x16.py feats --jobs 4 && python kt_x21.py grids --jobs 4
```

```bash
python kt_x21.py train bars 400 --threads 1     # the candidate; also bars 1, bars 2, shipped 400, shipped 1, shipped 2
```

```bash
python kt_x21.py read --jobs 4 && python kt_x21.py tables
```
