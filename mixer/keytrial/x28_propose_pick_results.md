# Key trial X28: propose, then pick

Dec 5, 2026. Evaluation only: no audio, data set or trained number is committed and no model file is published.
The plan, the candidate, the control and the measures were written at the top of `kt_x28.py` and committed
(83bef7d) before any training ran and before any test score of this trial was looked at. The commands are in
`README.md`.

## What I built and why

**The proposer** is the published file `deckie-key-2b4fe8fa.f16`, unchanged, read once as shipped. Its three
likeliest keys are the candidates. Three, from the figures in the brief: the right key is in its top two on 80.9
percent of the 2,709 test clips, top three on 87.6, top four on 91.0; the third candidate adds 6.7 points of reach,
the fourth 3.4, and every extra candidate is another chance to spoil a right first choice.

**The picker** is a second model, 106,492 numbers (the proposer has 235,598). It is shown one candidate at a time:
the spectrogram is moved so the candidate's home note always sits on the note A, and it gives two numbers, how well
the recording fits a major key and a minor key on that home note; the candidate's mode says which one is read. What
it has that the proposer does not:

1. **Lined up on the candidate, the mode given.** It answers "is this the key", having learned once what home sounds
   like, not "which of 24".
2. **One judgement on the whole recording.** The proposer scores each moment and averages the 24 scores over the
   clip; key trial X26 found that this moment-by-moment answer is what wavers on the clips Deckie doubts, while the
   notes hold still. The picker's layers describe each moment (the proposer's kind of layers, at two thirds of its
   width), then take the mean and the spread of those descriptions over the whole recording, and only then decide,
   with two small dense layers. It is taught on 60-second windows (the proposer: 30) and reads the whole clip.
3. **Taught on the proposer's own close calls.** For each labelled training recording: the right key against the
   two wrong keys the proposer ranks highest for it (run on the training recordings, read as shipped), softmax over
   the three, the right one the target.

What it was not given: no view below the proposer's 55 Hz (the spare low bands are spent on lining up, and below
about 45 Hz the front end cannot tell semitones apart), no bar grid and no separate bass view (other trials test
those, and adding them here would leave this one unable to say what helped).

It is taught only on the human-labelled training recordings of the shipped recipe (Freesound loops, FMAK songs and
Clavier recordings under CC0, CC BY or a public-domain mark): 941 recordings, 188 more for validation. Not on the
open clips labelled by the untrained reader (wrong about one time in three, exactly on near keys) and not on the
clips labelled by the shipped model itself (key trial X10's teacher): a picker taught to reproduce the proposer's
answers is the danger X13 showed. Each batch holds as many major as minor labels, so the picker has no lean of its
own and the shipped lean stays the only one.

**The join.** For the three candidates the proposer's probability is multiplied by exp(picker's number / t) and the
three are rescaled to the proposer's own total on them; the other 21 keys keep the proposer's probability. t is one
number per training, fitted on the validation recordings. Then the shipped three answers: a key at 0.5, the home
note at 0.5, or not sure.

**The control (U)** is the same picker taught against two random wrong keys in place of the close calls, so a
difference between K and U is the close calls' doing, and a gain both share is the split's.

Three seeds of each (K0 to K2, U0 to U2). The candidate, named before training: the published file with picker K0.

## Results

<!-- tables: written by kt_x28.py tables; begin -->
<!-- tables: end -->
