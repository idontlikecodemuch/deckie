# Key trial X27: other ways for the shipped key model to settle on one answer

Dec 5, 2026. No training; evaluation only. The rules, how one would be chosen, and the measures were written at the
top of `kt_x27.py` and pushed before any rule was run. The choice was made on the validation recordings alone and
pushed (`x27_choice.json`) before any test clip was scored. The test clips were then scored once, every rule.

## What was tried and what it found, in plain words

The shipped model gives 24 scores for every 1.6 seconds of a clip (a "moment"; a two-minute clip has 75) and the
shipped reader takes their plain mean. Letter X26 found that on the clips the reader doubts, those moments point to
different home notes, and the right one leads in part of the clip about half the time. So the question was whether
combining the same moments another way would settle on the right home note more often.

Sixteen ways were tried, each from a principle: a soft vote (mean of probabilities), weighing moments by how sure the
model is, keeping only the surest moments, keeping only the moments with the most pitched sound, a hard vote, the
home note most stretches agree on, a smoothing that reads the moments in order and resists changing key, the median,
and reading the clip at three or at twelve pitch positions and averaging.

**None is better than the plain mean.**

- **On the test clips no rule passes the test set beforehand** (the home note right on every clip rises with an
  interval that excludes zero, and no set falls by more than half a point). The plain mean has the home note right on
  73.9 percent of the 2,709 clips. The nearest are weighing by sureness and three pitch positions, both +0.3 points
  with intervals that reach zero. Twelve of the fifteen others are lower; nine of them clearly.
- **The rule chosen on validation did not carry over.** Twelve pitch positions was 3.0 points better on the
  validation recordings (interval +1.0 to +5.1) and 0.0 better on the test clips (-0.7 to +0.7). It costs twelve
  readings by the model. No single-reading rule beat the plain mean on validation either, so "the chosen rule at no
  extra cost" was the plain mean itself.
- **The doubted clips barely move.** Home note right on the 469 clips the shipped reader is not sure of: 40.7 percent
  with the plain mean, 42.6 at best (three pitch positions); Apple 53.5. On GiantSteps Key's 89 doubted clips the best
  rules reach 34.8 against 29.2, which is five clips, and Apple is at 50.6.
- **The model's surest moments are not its right ones.** Keeping only the surest quarter of each clip is 2.1 points
  worse. Keeping the most pitched half is 2.0 worse. Smoothing in order is 1.3 to 1.9 worse.
- **Among the keys shown, nothing gains on Apple.** The plain mean is 1.5 points behind Apple on 2,016 shown clips;
  no rule that shows about as many keys does better. Three rules look level with Apple (soft vote, hard vote,
  smoothing) only because they show far fewer keys (48 to 60 percent of clips against 74), the easier ones.
- **Cost** is nothing for the single-reading rules (hundredths of a millisecond of arithmetic, half a millisecond for
  the smoothing) and three or twelve times the model's reading time for the pitch-position rules.

So nothing here is worth shipping, and the reader stays as it is.

## The tables

<!-- validation: written by kt_x27.py validation; begin -->

### The validation recordings: the home note right, each recording read at 12 pitch positions

188 recordings by artists the shipped model did not learn from. The temperature fitted for M0 by the shipped recipe here is 1.352; the shipped reader's is 1.352.

| Rule | Home note right, percent | Less M0, points (interval) | Temperature fitted | |
|---|---:|---:|---:|---|
| M0, the plain mean (as shipped) | 78.9 | 0.0 (0.0 to 0.0) | 1.352 | **the chosen rule at no extra cost** |
| M1, mean of probabilities | 76.7 | -2.2 (-3.8 to -0.8) | 1.183 |  |
| M2, weighed by sureness | 78.5 | -0.5 (-0.9 to 0.0) | 1.398 |  |
| M3-25, surest three quarters | 78.2 | -0.7 (-1.5 to 0.0) | 1.446 |  |
| M3-50, surest half | 77.1 | -1.8 (-3.2 to -0.5) | 1.546 |  |
| M3-75, surest quarter | 75.9 | -3.1 (-5.1 to -1.2) | 1.768 |  |
| M4-25, most pitched three quarters | 78.3 | -0.6 (-1.6 to +0.3) | 1.352 |  |
| M4-50, most pitched half | 76.9 | -2.0 (-4.2 to -0.2) | 1.352 |  |
| M5, a vote of moments | 77.4 | -1.6 (-3.2 to -0.1) | 1.265 |  |
| M6-4, 4 stretches agree | 77.5 | -1.5 (-3.1 to 0.0) | 1.446 |  |
| M6-8, 8 stretches agree | 78.1 | -0.8 (-2.0 to +0.3) | 1.446 |  |
| M7-90, smoothing in order, stays 0.9 | 77.0 | -1.9 (-3.5 to -0.5) | 2.644 |  |
| M7-99, smoothing in order, stays 0.99 | 76.9 | -2.1 (-3.9 to -0.4) | 3.233 |  |
| M8, the median | 78.8 | -0.2 (-1.2 to +0.8) | 1.398 |  |
| S3, three pitch positions | 80.4 | +1.4 (+0.4 to +2.4) | 1.308 |  |
| S12, twelve pitch positions | 81.9 | +3.0 (+1.0 to +5.1) | 1.308 | **the chosen rule** |

Chosen before any test clip was scored: **S12, twelve pitch positions**; at no extra cost: **M0, the plain mean (as shipped)**.


<!-- validation: end -->

<!-- test: written by kt_x27.py test; begin -->

### The test clips: the home note right, every clip given a key

Apple: all 77.4; MTG 76.4; GiantSteps Key 76.0; GTZAN 79.9; on the clips the shipped reader is not sure of 53.5 (GiantSteps Key 50.6).

| Rule | All, 2,709 | Less M0, points (interval) | MTG | GiantSteps Key | GTZAN | Largest fall of a set, points | Not-sure clips, 469 | Not-sure clips of GiantSteps Key, 89 | Better by the rule |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| M0, the plain mean (as shipped) **(chosen at no extra cost)** | 73.9 | 0.0 (0.0 to 0.0) | 75.0 | 69.7 | 75.5 | 0.0 | 40.7 | 29.2 |  |
| M1, mean of probabilities | 72.9 | -1.0 (-1.8 to -0.3) | 74.4 | 70.0 | 72.7 | 2.8 | 39.0 | 32.6 | no |
| M2, weighed by sureness | 74.3 | +0.3 (0.0 to +0.7) | 75.4 | 69.8 | 75.8 | 0.0 | 42.0 | 30.3 | no |
| M3-25, surest three quarters | 73.8 | -0.1 (-0.7 to +0.4) | 74.7 | 70.3 | 74.9 | 0.6 | 41.2 | 34.8 | no |
| M3-50, surest half | 73.3 | -0.6 (-1.3 to +0.1) | 74.9 | 70.0 | 73.3 | 2.2 | 40.1 | 32.6 | no |
| M3-75, surest quarter | 71.8 | -2.1 (-3.1 to -1.1) | 74.1 | 69.3 | 70.2 | 5.3 | 36.7 | 32.6 | no |
| M4-25, most pitched three quarters | 73.3 | -0.7 (-1.3 to 0.0) | 74.4 | 69.5 | 74.3 | 1.2 | 38.2 | 29.2 | no |
| M4-50, most pitched half | 72.0 | -2.0 (-2.9 to -1.0) | 73.4 | 68.3 | 72.5 | 3.0 | 36.9 | 31.5 | no |
| M5, a vote of moments | 72.2 | -1.7 (-2.6 to -0.8) | 73.7 | 68.7 | 72.6 | 2.9 | 36.9 | 27.0 | no |
| M6-4, 4 stretches agree | 72.4 | -1.6 (-2.3 to -0.8) | 74.3 | 69.3 | 71.8 | 3.7 | 35.2 | 25.8 | no |
| M6-8, 8 stretches agree | 72.5 | -1.4 (-2.3 to -0.6) | 73.8 | 69.8 | 72.6 | 2.9 | 36.9 | 33.7 | no |
| M7-90, smoothing in order, stays 0.9 | 72.6 | -1.3 (-2.3 to -0.4) | 73.4 | 69.8 | 73.4 | 2.0 | 37.7 | 34.8 | no |
| M7-99, smoothing in order, stays 0.99 | 72.1 | -1.9 (-2.9 to -0.9) | 72.8 | 69.2 | 73.1 | 2.4 | 36.0 | 31.5 | no |
| M8, the median | 72.5 | -1.5 (-2.3 to -0.7) | 73.2 | 69.7 | 73.3 | 2.2 | 36.7 | 31.5 | no |
| S3, three pitch positions | 74.2 | +0.3 (-0.4 to +0.9) | 75.4 | 69.8 | 75.5 | 0.0 | 42.6 | 34.8 | no |
| S12, twelve pitch positions **(chosen)** | 74.0 | 0.0 (-0.7 to +0.7) | 75.2 | 69.8 | 75.1 | 0.4 | 40.9 | 32.6 | no |

### The test clips: keys, the mode, and the kinds of wrong answer, every clip given a key

| Rule | Keys right | Mode right when the home note is right | Parallel | Relative | A neighbouring scale | Further away |
|---|---:|---:|---:|---:|---:|---:|
| M0, the plain mean (as shipped) **(chosen at no extra cost)** | 63.2 | 85.5 | 10.7 | 5.5 | 11.4 | 9.1 |
| M1, mean of probabilities | 62.2 | 85.3 | 10.7 | 5.7 | 11.8 | 9.6 |
| M2, weighed by sureness | 63.6 | 85.7 | 10.6 | 5.5 | 11.4 | 8.8 |
| M3-25, surest three quarters | 63.2 | 85.6 | 10.6 | 5.7 | 11.6 | 8.9 |
| M3-50, surest half | 62.1 | 84.7 | 11.2 | 5.8 | 12.1 | 8.9 |
| M3-75, surest quarter | 61.3 | 85.4 | 10.5 | 5.9 | 13.3 | 9.0 |
| M4-25, most pitched three quarters | 62.8 | 85.6 | 10.5 | 5.7 | 12.0 | 9.0 |
| M4-50, most pitched half | 61.6 | 85.5 | 10.4 | 5.8 | 12.6 | 9.6 |
| M5, a vote of moments | 61.6 | 85.3 | 10.6 | 5.9 | 12.3 | 9.6 |
| M6-4, 4 stretches agree | 61.7 | 85.2 | 10.7 | 6.1 | 12.2 | 9.3 |
| M6-8, 8 stretches agree | 61.7 | 85.0 | 10.9 | 5.9 | 12.1 | 9.4 |
| M7-90, smoothing in order, stays 0.9 | 61.7 | 85.0 | 10.9 | 5.9 | 11.8 | 9.7 |
| M7-99, smoothing in order, stays 0.99 | 61.1 | 84.8 | 10.9 | 6.0 | 12.2 | 9.8 |
| M8, the median | 60.8 | 83.9 | 11.7 | 6.0 | 12.2 | 9.3 |
| S3, three pitch positions | 63.7 | 85.8 | 10.5 | 5.5 | 11.6 | 8.7 |
| S12, twelve pitch positions **(chosen)** | 63.6 | 85.9 | 10.4 | 5.5 | 11.8 | 8.6 |
| Apple | 67.8 | 87.6 | 9.6 | 4.5 | 10.0 | 8.2 |

### The test clips: the keys each rule would show at 0.5, against Apple's keys on the same clips

| Rule | Shown a key, percent of clips | Clips shown | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| M0, the plain mean (as shipped) **(chosen at no extra cost)** | 74.4 | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| M1, mean of probabilities | 55.9 | 1,515 | 76.0 | 76.4 | -0.5 | -2.5 to +1.6 | 117 | 124 | 0.699 |
| M2, weighed by sureness | 76.4 | 2,069 | 72.3 | 74.0 | -1.8 | -3.6 to 0.0 | 166 | 203 | 0.061 |
| M3-25, surest three quarters | 77.1 | 2,088 | 71.6 | 74.0 | -2.4 | -4.2 to -0.5 | 166 | 216 | 0.012 |
| M3-50, surest half | 80.3 | 2,176 | 69.4 | 73.0 | -3.6 | -5.5 to -1.7 | 177 | 255 | 0.0002 |
| M3-75, surest quarter | 82.2 | 2,226 | 68.0 | 72.2 | -4.2 | -6.2 to -2.2 | 196 | 289 | under 0.0001 |
| M4-25, most pitched three quarters | 74.8 | 2,025 | 72.2 | 74.3 | -2.1 | -4.0 to -0.2 | 161 | 203 | 0.031 |
| M4-50, most pitched half | 75.5 | 2,046 | 70.2 | 73.8 | -3.6 | -5.5 to -1.7 | 162 | 236 | 0.0002 |
| M5, a vote of moments | 59.6 | 1,614 | 73.5 | 74.2 | -0.7 | -2.8 to +1.2 | 132 | 144 | 0.508 |
| M6-4, 4 stretches agree | 84.1 | 2,279 | 68.2 | 71.7 | -3.5 | -5.4 to -1.6 | 190 | 270 | 0.0002 |
| M6-8, 8 stretches agree | 86.0 | 2,331 | 67.7 | 71.3 | -3.7 | -5.5 to -1.8 | 202 | 288 | 0.0001 |
| M7-90, smoothing in order, stays 0.9 | 47.8 | 1,295 | 75.4 | 75.6 | -0.2 | -2.5 to +2.0 | 105 | 108 | 0.891 |
| M7-99, smoothing in order, stays 0.99 | 48.7 | 1,318 | 75.3 | 75.3 | 0.0 | -2.2 to +2.2 | 105 | 105 | 1.000 |
| M8, the median | 75.2 | 2,038 | 69.9 | 73.9 | -4.0 | -5.8 to -2.1 | 165 | 246 | under 0.0001 |
| S3, three pitch positions | 75.2 | 2,038 | 72.6 | 74.2 | -1.6 | -3.4 to +0.2 | 167 | 200 | 0.095 |
| S12, twelve pitch positions **(chosen)** | 75.5 | 2,045 | 72.6 | 74.5 | -1.9 | -3.7 to 0.0 | 166 | 204 | 0.054 |

### Cost

The rule's own arithmetic on one two-minute clip (75 moments), in Python on this machine; the model's reading itself takes a few tenths of a second.

| Rule | Readings by the model | The rule's arithmetic, milliseconds | Needs |
|---|---:|---:|---|
| M0, the plain mean (as shipped) | 1 | 0.01 |  |
| M1, mean of probabilities | 1 | 0.02 | the model's per-moment scores kept, not only their mean |
| M2, weighed by sureness | 1 | 0.03 | the model's per-moment scores kept, not only their mean |
| M3-25, surest three quarters | 1 | 0.03 | the model's per-moment scores kept, not only their mean |
| M3-50, surest half | 1 | 0.03 | the model's per-moment scores kept, not only their mean |
| M3-75, surest quarter | 1 | 0.03 | the model's per-moment scores kept, not only their mean |
| M4-25, most pitched three quarters | 1 | 0.01 | the per-moment pitched share (one pass over the spectrogram) |
| M4-50, most pitched half | 1 | 0.01 | the per-moment pitched share (one pass over the spectrogram) |
| M5, a vote of moments | 1 | 0.01 | the model's per-moment scores kept, not only their mean |
| M6-4, 4 stretches agree | 1 | 0.04 | the model's per-moment scores kept, not only their mean |
| M6-8, 8 stretches agree | 1 | 0.05 | the model's per-moment scores kept, not only their mean |
| M7-90, smoothing in order, stays 0.9 | 1 | 0.46 | the model's per-moment scores kept, not only their mean |
| M7-99, smoothing in order, stays 0.99 | 1 | 0.46 | the model's per-moment scores kept, not only their mean |
| M8, the median | 1 | 0.02 | the model's per-moment scores kept, not only their mean |
| S3, three pitch positions | 3 | 0.02 |  |
| S12, twelve pitch positions | 12 | 0.08 |  |

### The verdict, by the rule written beforehand

- Better (the home note right on every clip rises with an interval that excludes zero, and no set falls by more than half a point): no rule.
- The chosen rule (S12, twelve pitch positions): not better. The chosen rule at no extra cost (M0, the plain mean (as shipped)): it is M0 itself.


<!-- test: end -->

## What it means for the trained trials

By the reading written beforehand, "no rule is better" means **the wavering is not noise that a better average
removes**. The model reads different things in different parts of a clip, the plain mean is already the best simple
summary of them, and nothing the model itself reports (how sure it is, how much pitched sound there is, what its
neighbours in time say, what most stretches say) picks out the parts that are right.

- **A learned weighting of moments (X15): less likely than X26 suggested.** Its cheap versions fail: weighing by
  sureness gains 0.3 at most, and dropping unsure or unpitched moments loses. X15 can only work if it learns a cue
  that is neither sureness nor pitched sound. If it comes out flat, this is why.
- **Reading the moments in order (X23): not helped by continuity alone.** A smoothing that only resists changing key
  is worse than the mean. X23 has to learn what the parts of a track are, not just that the key holds.
- **The bar grid (X21): not tested here.** It brings information no pooling of these scores can supply, so this
  neither favours nor disfavours it.
- **Learning (X24, and the labelling plan X20): favoured by elimination.** The fault is in what each moment hears,
  not in how the moments are added up. Reading at other pitch positions does not steady it either.

X26's finding stands but is narrower than it looked: the right home note does lead in part of half the doubted clips
the reader gets wrong, yet no simple signal says which part.

## What could not be verified

- **The validation recordings are a weak guide.** They are 188 short recordings (about 24 seconds, 15 moments) that
  are not club music; the test clips are mostly two minutes of club music. The one rule that looked good there
  (twelve pitch positions) did nothing on the test clips. No club recordings with labels exist on the training side
  to choose on, and choosing on the test clips was ruled out.
- **Only these rules and these settings.** The smoothing moves to any other key with equal chance; one that favours
  keys a fifth apart, or other stay probabilities, was not tried. No rule was adjusted after the scores were seen.
- **The bar grid** was not attempted: one moment of the model is 1.6 seconds, close to a bar, and nothing cheap here
  finds where a bar starts.
- **The shown-keys rows depend on each rule's temperature**, fitted on the same 188 validation recordings by the
  shipped recipe. Rules that show far fewer keys are not comparable with the shipped reader on that measure.
- **Timing** is of the Python arithmetic on this machine, not of the Swift core.
- **The scoring command ran more than once.** The first run was stopped by the machine for lack of memory before it
  printed anything; the fix was to how the cache is loaded. A later unchanged run, made to print a check line, writes
  the same tables. No rule or setting changed between runs.
- **The Python copy and the Swift core** differ on one clip of 2,709, a near tie (40.7 here against 40.6 from the
  sheets on the doubted clips).
