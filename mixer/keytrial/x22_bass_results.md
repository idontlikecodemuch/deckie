# Key trial X22: a dedicated ear for the bass

Dec 5, 2026. Evaluation only: no audio, data set or trained number is in the repository and no model file is
published. The design, the one candidate (B0), the measures and what counts were written at the top of `kt_x22.py`
and pushed (commit 36e5b13) before any model was trained or any test score was looked at. Tables are written by
`kt_x22.py tables` from the per-clip sheets `x22_clips_mtg.tsv`, `x22_clips_gs.tsv`, `x22_clips_gtzan.tsv`.

## What was built, and why

**The reason.** Key trial X19 found that Apple's lead over Deckie is the home note (73.9 against 77.4 percent, every
clip given a key), that the wrong home notes are mostly "right notes, wrong home" (a neighbouring scale or the
relative key), and that they sit in the clips the shipped reader is not sure of. In dance music and hip-hop the bass
mostly rests on the home note: the notes above say which scale, the bass says which of its notes is home.

**What the shipped model hears of the bass.** One spectrogram from a 0.37 s window, 24 bands to the octave from 55 Hz.
That window can neither hear below 55 Hz (where sub-bass sits) nor tell neighbouring semitones apart in its lowest
octave: a Hann window smears a pure tone over about 5 Hz either side, and a semitone is 3.3 Hz at 55 Hz. Measured on a
pure tone: at 55 Hz (A1) the band one semitone up reads 0.88 of the peak in the shipped input; at 82 Hz (E2) 0.74; at
110 Hz (A2) 0.40.

**The change.** A second spectrogram of the low register alone, with a window four times longer (65,536 samples,
1.5 s), the shortest power of two that tells neighbouring semitones apart down to 27.5 Hz (A0). 24 bands to the octave,
27.5 Hz to 214 Hz, framed on the same 0.2 s steps as the main input and moved by the same pitch shifts in training. On
the same pure tones, the band one semitone up reads 0.30 of the peak at 41 Hz (E1), 0.23 at 55 Hz. The long window
blurs short notes, which is wanted: the question is where the bass line rests, not each passing note. A small branch
of the model reads it (three blocks of two convolutions, 8, 16 and 16 feature maps, pooled in time only so the
semitone detail is kept, then one layer across the whole bass range) and joins the main path at the last layer, where
the 24 keys are scored together. Everything else is the shipped recipe (`kt_x4.py cnn mix`): the same data, snippets,
shifts, batches, loss, schedule, stopping rule, lean, temperature, reading in stretches of 600 frames, and the
threshold of 0.5.

**What it adds** (`python kt_x22.py cost`, one thread of this machine, a five-minute song):

| | Shipped | With the bass branch | Added |
|---|---:|---:|---:|
| Numbers (as read, batch normalisation folded in) | 235,598 | 272,768 | +37,170 (+15.8 percent) |
| Bytes as 16-bit numbers | 471,196 | 545,536 | +74,340 |
| Multiply-adds a frame of input | 929 thousand | 1,196 thousand | +29 percent |
| The model's reading time (Python, PyTorch) | 0.08 s | 0.12 s | +0.04 s |
| Spectrograms (NumPy FFT) | 0.41 s | 0.41 + 1.06 s | +1.06 s |

The bass spectrogram's 65,536-point FFT, five a second of audio, is most of the added time. The plain-Swift core's
RealFFT can compute it; filtering and decimating the audio first would cut it severalfold, at the cost of a second
definition to keep in step. Neither was built here.

**Checks that the set-up is the shipped one.** The training data is the shipped model's exactly: the 2,000 clips
labelled by the untrained reader and the 1,081 loops and FMAK songs and 48 Clavier recordings are, id for id, those
of the published credit list (`deckie-key-2b4fe8fa-credits.tsv`); 941 training and 188 validation recordings; the
training mix 52.4 percent minor. Every bass spectrogram has the same number of frames as its main spectrogram (6,219
recordings, none failed). The published file read here is checked against the repository's figures in the first table.

<!-- tables: written by kt_x22.py tables; begin -->

### The check of the set-up

The published file read here, pooled: 2,016 clips shown, right on 72.8 percent against Apple's 74.3 (x6_apple_gs_results.md: 2,016 clips, 72.8 against 74.3).

| On MTG | Published file read here | R0, the shipped recipe retrained here | R0 minus the file |
|---|---:|---:|---:|
| a key shown, percent of clips | 73.1 | 71.4 | -1.7 |
| shown keys right | 69.9 | 70.3 | +0.4 |
| every clip given a key: exact | 60.9 | 60.6 | -0.3 |

R0 is more than 1.0 point from the published file on a checked measure: the retraining here is not the shipped file's exactly (see the spread of R0 to R2).

### 1. The part this is aimed at: the home note, every clip given a key

Over the clips with an Apple key; every clip given the reader's likeliest key, shown or not (key trial X19's measure). "S not sure": the published file shows neither a key nor a home note. R: the shipped recipe retrained here; B: the bass recipe; 0, 1, 2 the seeds. Spread: highest minus lowest of three.

| Clips | Measure | Apple | S | R0 | R1 | R2 | R mean | R spread | B0 | B1 | B2 | B mean | B spread | B mean minus R mean |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All three, 2,709 | home note right | 77.4 | 73.9 | 74.3 | 74.0 | 74.2 | 74.2 | 0.3 | 74.1 | 74.0 | 73.2 | 73.7 | 0.9 | -0.4 |
| All three, 2,709 | scale right (the Camelot number) | 72.3 | 68.8 | 68.8 | 67.6 | 67.7 | 68.1 | 1.3 | 68.5 | 68.5 | 68.3 | 68.4 | 0.2 | +0.3 |
| MTG, 1,270 | home note right | 76.4 | 75.0 | 74.7 | 74.9 | 75.4 | 75.0 | 0.6 | 74.5 | 74.8 | 74.5 | 74.6 | 0.3 | -0.4 |
| MTG, 1,270 | scale right (the Camelot number) | 70.4 | 65.8 | 65.4 | 63.6 | 64.2 | 64.4 | 1.7 | 65.7 | 65.7 | 66.2 | 65.9 | 0.5 | +1.5 |
| GiantSteps Key, 603 | home note right | 76.0 | 69.7 | 70.8 | 69.3 | 70.8 | 70.3 | 1.5 | 70.0 | 70.8 | 69.0 | 69.9 | 1.8 | -0.4 |
| GiantSteps Key, 603 | scale right (the Camelot number) | 76.0 | 72.3 | 71.8 | 70.5 | 71.5 | 71.3 | 1.3 | 71.1 | 71.3 | 70.8 | 71.1 | 0.5 | -0.2 |
| GTZAN, 836 | home note right | 79.9 | 75.5 | 76.3 | 76.1 | 74.8 | 75.7 | 1.6 | 76.4 | 75.0 | 74.2 | 75.2 | 2.3 | -0.5 |
| GTZAN, 836 | scale right (the Camelot number) | 72.6 | 70.7 | 72.0 | 71.5 | 70.5 | 71.3 | 1.6 | 70.7 | 70.6 | 69.5 | 70.3 | 1.2 | -1.1 |
| All three, S not sure, 468 | home note right | 53.4 | 40.6 | 43.4 | 40.2 | 40.6 | 41.4 | 3.2 | 42.1 | 39.7 | 38.9 | 40.2 | 3.2 | -1.1 |
| All three, S not sure, 468 | scale right (the Camelot number) | 54.3 | 43.6 | 42.7 | 41.7 | 41.0 | 41.8 | 1.7 | 42.1 | 41.7 | 42.9 | 42.2 | 1.3 | +0.4 |
| MTG, S not sure, 217 | home note right | 53.0 | 40.6 | 39.6 | 40.6 | 41.9 | 40.7 | 2.3 | 42.4 | 39.6 | 41.9 | 41.3 | 2.8 | +0.6 |
| MTG, S not sure, 217 | scale right (the Camelot number) | 52.1 | 40.6 | 34.6 | 36.4 | 38.2 | 36.4 | 3.7 | 39.6 | 39.2 | 41.0 | 39.9 | 1.8 | +3.5 |
| GiantSteps Key, S not sure, 89 | home note right | 50.6 | 29.2 | 41.6 | 31.5 | 34.8 | 36.0 | 10.1 | 36.0 | 37.1 | 31.5 | 34.8 | 5.6 | -1.1 |
| GiantSteps Key, S not sure, 89 | scale right (the Camelot number) | 52.8 | 38.2 | 41.6 | 37.1 | 33.7 | 37.5 | 7.9 | 36.0 | 37.1 | 36.0 | 36.3 | 1.1 | -1.1 |
| GTZAN, S not sure, 162 | home note right | 55.6 | 46.9 | 49.4 | 44.4 | 42.0 | 45.3 | 7.4 | 45.1 | 41.4 | 38.9 | 41.8 | 6.2 | -3.5 |
| GTZAN, S not sure, 162 | scale right (the Camelot number) | 58.0 | 50.6 | 54.3 | 51.2 | 48.8 | 51.4 | 5.6 | 48.8 | 47.5 | 49.4 | 48.6 | 1.9 | -2.9 |

Every answer by kind, percent of the 2,709 clips (every clip given a key):

| Clips | Measure | Apple | S | R0 | R1 | R2 | R mean | R spread | B0 | B1 | B2 | B mean | B spread | B mean minus R mean |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All three, 2,709 | right | 67.8 | 63.2 | 63.6 | 62.0 | 62.5 | 62.7 | 1.6 | 63.6 | 63.5 | 62.5 | 63.2 | 1.1 | +0.5 |
| All three, 2,709 | parallel | 9.6 | 10.7 | 10.8 | 12.0 | 11.7 | 11.5 | 1.2 | 10.5 | 10.5 | 10.7 | 10.6 | 0.2 | -0.9 |
| All three, 2,709 | relative | 4.5 | 5.5 | 5.3 | 5.6 | 5.3 | 5.4 | 0.3 | 4.9 | 5.0 | 5.8 | 5.2 | 0.9 | -0.2 |
| All three, 2,709 | a neighbouring scale | 10.0 | 11.4 | 12.1 | 11.8 | 11.6 | 11.8 | 0.5 | 12.4 | 12.4 | 12.4 | 12.4 | 0.0 | +0.6 |
| All three, 2,709 | further away | 8.2 | 9.1 | 8.3 | 8.6 | 9.0 | 8.7 | 0.7 | 8.7 | 8.6 | 8.6 | 8.7 | 0.0 | +0.0 |

The same by set, the candidate beside the published file and Apple:

| Set | Reader | Right | Parallel | Relative | A neighbouring scale | Further away |
|---|---|---:|---:|---:|---:|---:|
| All three, 2,709 | Apple | 67.8 | 9.6 | 4.5 | 10.0 | 8.2 |
| All three, 2,709 | S | 63.2 | 10.7 | 5.5 | 11.4 | 9.1 |
| All three, 2,709 | B0 | 63.6 | 10.5 | 4.9 | 12.4 | 8.7 |
| MTG, 1,270 | Apple | 65.2 | 11.2 | 5.2 | 10.7 | 7.7 |
| MTG, 1,270 | S | 60.9 | 14.0 | 4.9 | 12.8 | 7.3 |
| MTG, 1,270 | B0 | 61.1 | 13.4 | 4.6 | 13.1 | 7.7 |
| GiantSteps Key, 603 | Apple | 71.5 | 4.5 | 4.5 | 10.1 | 9.5 |
| GiantSteps Key, 603 | S | 63.7 | 6.0 | 8.6 | 10.3 | 11.4 |
| GiantSteps Key, 603 | B0 | 64.2 | 5.8 | 7.0 | 11.6 | 11.4 |
| GTZAN, 836 | Apple | 69.1 | 10.8 | 3.5 | 8.7 | 7.9 |
| GTZAN, 836 | S | 66.4 | 9.1 | 4.3 | 10.2 | 10.0 |
| GTZAN, 836 | B0 | 67.0 | 9.4 | 3.7 | 11.7 | 8.1 |

### 2. Main measure: against Apple, on the clips where the reader shows a key

| Reader, set | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Published file (S), MTG | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| Published file (S), GiantSteps Key | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| Published file (S), GTZAN | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| **Published file (S), pooled** | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| Published file (S), pooled, major-labelled | 648 | 71.6 | 63.4 | +8.2 | +4.9 to +11.6 | 91 | 38 | under 0.0001 |
| Published file (S), pooled, minor-labelled | 1,368 | 73.3 | 79.4 | -6.1 | -8.2 to -3.9 | 75 | 158 | under 0.0001 |
| Candidate (B0), MTG | 921 | 70.7 | 72.0 | -1.3 | -4.2 to +1.6 | 91 | 103 | 0.430 |
| Candidate (B0), GiantSteps Key | 481 | 72.3 | 76.5 | -4.2 | -7.1 to -1.2 | 17 | 37 | 0.0091 |
| Candidate (B0), GTZAN | 610 | 75.9 | 75.7 | +0.2 | -3.1 to +3.4 | 51 | 50 | 1.000 |
| **Candidate (B0), pooled** | 2,012 | 72.7 | 74.2 | -1.5 | -3.4 to +0.2 | 159 | 190 | 0.108 |
| Candidate (B0), pooled, major-labelled | 634 | 69.6 | 63.2 | +6.3 | +2.8 to +9.9 | 87 | 47 | 0.0007 |
| Candidate (B0), pooled, minor-labelled | 1,378 | 74.1 | 79.2 | -5.2 | -7.2 to -3.0 | 72 | 143 | under 0.0001 |

Every run, pooled:

| Run | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |
| R0 | 1,985 | 72.7 | 74.5 | -1.8 | -3.6 to +0.1 | 158 | 193 | 0.069 |
| R1 | 2,028 | 71.3 | 74.3 | -3.0 | -5.0 to -1.0 | 176 | 237 | 0.0031 |
| R2 | 2,008 | 72.0 | 74.7 | -2.7 | -4.6 to -0.8 | 168 | 222 | 0.0072 |
| B0 | 2,012 | 72.7 | 74.2 | -1.5 | -3.4 to +0.2 | 159 | 190 | 0.108 |
| B1 | 1,979 | 73.8 | 74.5 | -0.7 | -2.5 to +1.1 | 166 | 180 | 0.485 |
| B2 | 1,986 | 71.9 | 73.9 | -2.0 | -3.8 to -0.2 | 155 | 194 | 0.042 |

### 3. The mode, the key and the share shown, each set and pooled

Over the clips with an Apple key. Apple gives every clip a key.

| Clips | Measure | Apple | S | R0 | R1 | R2 | R mean | R spread | B0 | B1 | B2 | B mean | B spread | B mean minus R mean |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All three, 2,709 | a key shown, percent of clips | 100.0 | 74.4 | 73.3 | 74.9 | 74.1 | 74.1 | 1.6 | 74.3 | 73.1 | 73.3 | 73.5 | 1.2 | -0.5 |
| All three, 2,709 | shown keys right | 67.8 | 72.8 | 72.7 | 71.3 | 72.0 | 72.0 | 1.4 | 72.7 | 73.8 | 71.9 | 72.8 | 1.9 | +0.8 |
| All three, 2,709 | the key right, every clip given a key | 67.8 | 63.2 | 63.6 | 62.0 | 62.5 | 62.7 | 1.6 | 63.6 | 63.5 | 62.5 | 63.2 | 1.1 | +0.5 |
| All three, 2,709 | mode right when the home note is right: major-labelled | 77.1 | 82.2 | 81.3 | 83.5 | 83.9 | 82.9 | 2.6 | 80.6 | 80.7 | 83.6 | 81.6 | 3.0 | -1.3 |
| All three, 2,709 | the same, minor-labelled | 92.2 | 87.1 | 87.5 | 83.9 | 84.4 | 85.3 | 3.6 | 88.3 | 88.2 | 86.2 | 87.6 | 2.1 | +2.3 |
| All three, 2,709 | the same, mean of the two | 84.6 | 84.7 | 84.4 | 83.7 | 84.1 | 84.1 | 0.7 | 84.4 | 84.5 | 84.9 | 84.6 | 0.5 | +0.5 |
| MTG, 1,270 | a key shown, percent of clips | 100.0 | 73.1 | 71.4 | 72.4 | 72.6 | 72.1 | 1.2 | 72.5 | 70.6 | 72.3 | 71.8 | 2.0 | -0.3 |
| MTG, 1,270 | shown keys right | 65.2 | 69.9 | 70.3 | 68.4 | 69.0 | 69.3 | 1.9 | 70.7 | 72.7 | 69.7 | 71.0 | 2.9 | +1.8 |
| MTG, 1,270 | the key right, every clip given a key | 65.2 | 60.9 | 60.6 | 58.8 | 59.5 | 59.7 | 1.8 | 61.1 | 61.1 | 61.0 | 61.1 | 0.1 | +1.4 |
| MTG, 1,270 | mode right when the home note is right: major-labelled | 58.6 | 76.2 | 74.9 | 78.1 | 77.9 | 77.0 | 3.2 | 73.9 | 73.8 | 76.2 | 74.6 | 2.4 | -2.4 |
| MTG, 1,270 | the same, minor-labelled | 95.8 | 83.7 | 84.0 | 78.7 | 79.5 | 80.8 | 5.3 | 85.7 | 85.4 | 84.6 | 85.3 | 1.1 | +4.5 |
| MTG, 1,270 | the same, mean of the two | 77.2 | 80.0 | 79.5 | 78.4 | 78.7 | 78.9 | 1.0 | 79.8 | 79.6 | 80.4 | 79.9 | 0.8 | +1.1 |
| GiantSteps Key, 603 | a key shown, percent of clips | 100.0 | 80.1 | 79.4 | 79.1 | 78.6 | 79.0 | 0.8 | 79.8 | 79.9 | 77.8 | 79.2 | 2.2 | +0.1 |
| GiantSteps Key, 603 | shown keys right | 71.5 | 73.1 | 72.0 | 70.2 | 73.2 | 71.8 | 3.0 | 72.3 | 72.4 | 72.1 | 72.3 | 0.3 | +0.5 |
| GiantSteps Key, 603 | the key right, every clip given a key | 71.5 | 63.7 | 64.5 | 62.4 | 64.0 | 63.6 | 2.2 | 64.2 | 64.3 | 62.7 | 63.7 | 1.7 | +0.1 |
| GiantSteps Key, 603 | mode right when the home note is right: major-labelled | 60.3 | 68.4 | 66.7 | 68.4 | 71.2 | 68.8 | 4.5 | 65.5 | 69.0 | 72.9 | 69.1 | 7.4 | +0.4 |
| GiantSteps Key, 603 | the same, minor-labelled | 99.0 | 95.0 | 95.1 | 93.4 | 93.5 | 94.0 | 1.7 | 95.9 | 94.3 | 93.8 | 94.7 | 2.0 | +0.7 |
| GiantSteps Key, 603 | the same, mean of the two | 79.7 | 81.7 | 80.9 | 80.9 | 82.3 | 81.4 | 1.5 | 80.7 | 81.6 | 83.4 | 81.9 | 2.7 | +0.5 |
| GTZAN, 836 | a key shown, percent of clips | 100.0 | 72.4 | 71.7 | 75.6 | 73.2 | 73.5 | 3.9 | 73.0 | 71.9 | 71.7 | 72.2 | 1.3 | -1.3 |
| GTZAN, 836 | shown keys right | 69.1 | 76.9 | 76.8 | 76.3 | 75.7 | 76.2 | 1.1 | 75.9 | 76.7 | 75.1 | 75.9 | 1.6 | -0.3 |
| GTZAN, 836 | the key right, every clip given a key | 69.1 | 66.4 | 67.3 | 66.6 | 65.8 | 66.6 | 1.6 | 67.0 | 66.5 | 64.5 | 66.0 | 2.5 | -0.6 |
| GTZAN, 836 | mode right when the home note is right: major-labelled | 97.0 | 91.3 | 90.9 | 92.3 | 93.1 | 92.1 | 2.2 | 90.7 | 90.7 | 93.9 | 91.8 | 3.2 | -0.3 |
| GTZAN, 836 | the same, minor-labelled | 77.9 | 85.2 | 86.0 | 83.8 | 83.9 | 84.6 | 2.2 | 85.2 | 87.0 | 81.2 | 84.5 | 5.9 | -0.1 |
| GTZAN, 836 | the same, mean of the two | 87.5 | 88.2 | 88.5 | 88.0 | 88.5 | 88.3 | 0.5 | 88.0 | 88.9 | 87.6 | 88.1 | 1.3 | -0.2 |

### The trained files (none committed)

Each is remade by `python kt_x22.py train <recipe> <seed> --threads 1` and read by `python kt_x22.py read`.

| Run | Command | Stopped at pass | Validation exact | Validation exact as shipped | Lean | Temperature | Numbers | Bytes | Hours | SHA-256 of the file (16-bit numbers, as read) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| S | the published file | | | | 0.1097 | 1.3522 | 235,598 | 471,196 | | `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d` |
| R0 | `train shipped 400` | 120 | 69.7 | 69.7 | 0.1097 | 1.3984 | 235,598 | 471,196 | 4.0 | `2f961c5bad35a761b5f6f6d8a642f6a21423a5cc59f2dc81ffda4aec2b26ad48` |
| R1 | `train shipped 1` | 88 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | 3.9 | `4b103b7721048313a7b631fd1e0e3135654712fa9639b5acd8b54902df57fe5f` |
| R2 | `train shipped 2` | 80 | 69.1 | 68.6 | 0.1097 | 1.3077 | 235,598 | 471,196 | 3.8 | `6649c38d1d8c865538a0a85573840d8c7a56b235512f2c0597e6d40c5323e225` |
| B0 | `train bass 400` | 68 | 69.1 | 69.7 | 0.1097 | 1.3522 | 272,768 | 545,536 | 4.8 | `c49f8a788f457e107960dd5ab146139a0eb6f2fa4b8ccb772619f4861a8e903d` |
| B1 | `train bass 1` | 92 | 67.6 | 67.0 | 0.1097 | 1.4460 | 272,768 | 545,536 | 4.8 | `a92f8c51ca70484e802daead242a09865576365220b28c98628603c44217ec5d` |
| B2 | `train bass 2` | 56 | 69.7 | 69.1 | 0.1097 | 1.2645 | 272,768 | 545,536 | 4.8 | `b8ec002099d9c150216e3079379d12e35fa4567bd525d1a986c999a6f24ab854` |

### The verdict, by the rules fixed before scoring

| Rule | Figures | Met |
|---|---|---|
| Ahead of Apple: B0's pooled difference above zero, interval excluding zero | -1.5 points, interval -3.4 to +0.2 | no |
| The home note right, every clip, pooled: lowest B above highest R (gain), highest B below lowest R (loss) | B 73.2 to 74.1; R 74.0 to 74.3 | flat |
| The pooled difference with Apple on shown keys: lowest B above highest R (gain), highest B below lowest R (loss) | B -2.0 to -0.7; R -3.0 to -1.8 | flat |
| The home note right where S is not sure, pooled (reported, not ruled on): lowest B above highest R (gain), highest B below lowest R (loss) | B 38.9 to 42.1; R 40.2 to 43.4 | flat |
| The scale right, every clip, pooled (reported, not ruled on): lowest B above highest R (gain), highest B below lowest R (loss) | B 68.3 to 68.5; R 67.6 to 68.8 | flat |
| The mode right given the home note, mean of major and minor, pooled (reported, not ruled on): lowest B above highest R (gain), highest B below lowest R (loss) | B 84.4 to 84.9; R 83.7 to 84.4 | a gain |

**Ahead of Apple: no. The bass branch against the shipped design: on the home note flat, on the main measure flat.**

<!-- tables: end -->

## What can be said

**The answer: flat. A second, sharper ear for the bass does not move the home note, and the candidate is not ahead
of Apple.** By the rules written before any training:

- **Against Apple** (the main measure, the keys the reader shows, pooled over MTG, GiantSteps Key and GTZAN): the
  candidate B0 is 1.5 points behind (72.7 against 74.2 percent on 2,012 clips; interval 3.4 behind to 0.2 ahead).
  That is the published file's figure (1.5 behind) and level with Apple within chance, not ahead.
- **The home note**, the part this was aimed at, does not improve. Every clip given a key, pooled: the bass recipe
  73.2 to 74.1 percent over three trainings (mean 73.7), the shipped recipe retrained here 74.0 to 74.3 (mean 74.2),
  Apple 77.4. On the clips the published file is not sure of, where Apple's lead is largest: 38.9 to 42.1 against
  40.2 to 43.4; Apple 53.4. On GiantSteps Key alone, the dance-music set where the bass should matter most: 69.0 to
  70.8 against 69.3 to 70.8; Apple 76.0. The three-point gap to Apple on the home note is untouched.
- **The main measure against the shipped design** is flat too: the bass trainings are 2.0 to 0.7 points behind Apple,
  the shipped-recipe trainings 3.0 to 1.8 behind. The ranges overlap by 0.2 points, so the rule fixed beforehand
  calls it flat. The bass runs sit a little higher on average (1.4 against 2.5 behind), about one training's luck.
- **What did move, though no rule was set on it:** the kind of mistake. In all three bass trainings fewer answers are
  the parallel key (10.5 to 10.7 percent against 10.8 to 12.0) and more are a neighbouring scale (12.4 in all three
  against 11.6 to 12.1). The mode right when the home note is right (mean of major and minor songs) is 84.4 to 84.9
  against 83.7 to 84.4. The lowest bass training is above the highest shipped one by 0.05 points before rounding,
  which is not a difference worth anything. In plain words: the bass ear helps a little with major or minor once
  the home note is found, and does not help find the home note. If anything it nudges the model one step round the
  wheel, toward the scale a fifth away (whose home note is a common bass note, the dominant).
- **Cost:** 37,170 more numbers (+15.8 percent) and a 65,536-point FFT five times a second, for no gain on the home
  note. On these results it is not worth carrying.

**Why it may have failed, as guesses, not findings.** (1) The shipped input already hears the bass's octave above
(110 to 220 Hz) clearly, where bass notes have strong overtones, so the extra detail below may add little. (2) In
dance music the bass often moves between the home note and the fifth or the fourth; a held-pitch detector hears
those as strongly as the home note, which fits the shift toward neighbouring-scale mistakes. (3) The labelled training
data (941 recordings, many of them short Freesound loops) may be too small to teach a new branch what a resting bass
means; the bass trainings' best validation came at passes 56, 68 and 92 of 120, the shipped ones' at 80, 88 and 120. None
of these was tested.

**What this says for the next step.** Two key trials have now given the model a different view of the sound in the
low register or the overtones (X12 and this one) and neither moved the home note. The home-note gap looks less like
something missing from the input than something missing from the teaching: the training labels, or how the model
weighs the moments of a song (key trials X15, X21 and X23 are testing the latter).

## What I could not verify

- **The Swift reader.** The plain-Swift core was not changed or run. The branch is written once in Python, as
  `kt_x22.shipped_scores_bass` (16-bit numbers, batch normalisation folded in, the same stretches of 600 frames),
  which agrees with the trained PyTorch model to within 0.00004 on a test input. Whether LearnedKey.swift would give
  the same answers, and the reading time on a phone, are not measured. The reading time above is one thread of this
  cloud machine, in Python.
- **The FFT's cost on a phone.** A 65,536-point FFT five times a second is most of the added time; its time in the
  plain-Swift RealFFT on a phone-class device was not measured.
- **The retraining matches the shipped file, but not exactly.** R0 (the shipped recipe, the shipped seeds) shows a key
  on 1.7 points fewer MTG clips than the published file, beyond the 1.0-point check written beforehand; its shown keys
  (+0.4) and its keys on every clip (-0.3) are within it, and its temperature differs (1.398 against 1.352). Key trial
  X16 made R0 in the same versions of Python, PyTorch and NumPy and was within the check. The difference is most
  likely the floating-point order of one machine against another. The comparison that counts, three bass trainings
  against three shipped ones made here side by side, does not depend on it.
- **Three trainings a recipe.** Spreads from three runs are rough; one training moves these figures by up to about a
  point pooled and up to 10 points on the 89 GiantSteps Key clips the published file is not sure of.
- **The guesses above** about why the branch did not help were not tested.
- **The test sets have been read in many letters.** These are descriptions of them, not fresh tests. Nothing here was
  chosen on them: the design, the candidate and the rules were committed before training, and every bass training is
  reported.

## How to remake it

Python 3.13, PyTorch 2.15.0 for CPU, NumPy 2.5.5, Linux, one thread a training (shipped recipe about 4 hours, the
bass recipe about 4.8, six at once on four processors). Each trained file's SHA-256 is in "The trained files" above;
the command and seed that remake it are in the same row.

```bash
export DECKIE_KT_DATA=<data folder outside the repository> DECKIE_KT_CACHE=<cache folder outside the repository>
python kt_x10.py fetch --jobs 12 && python kt_fetch.py tests && bash x9_fetch.sh $DECKIE_KT_DATA gtzan
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x22.py feats --jobs 4
python kt_x22.py train bass 400 --threads 1    # and bass 1, bass 2, shipped 400, shipped 1, shipped 2
python kt_x22.py read --jobs 4 && python kt_x22.py cost && python kt_x22.py tables
```

GiantSteps+'s audio download was cut off once by the network; this trial does not use it (`kt_fetch.py tests`
fetched MTG and GiantSteps Key, each checked; GiantSteps Key was fetched again on its own).
