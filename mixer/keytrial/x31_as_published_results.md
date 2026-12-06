# Key trial X31: learning the key without labels, as published

Evaluation only. No audio, data set or trained number is in the repository, and no model file is published. The
plan, the one candidate (UL0) and the measures were fixed at the top of `kt_x31.py` and committed (0434dbf) before
any training ran and before any test score was looked at.

**Status: in progress.** The tables below are written by `python kt_x31.py tables` once every reader has been read;
until then they are empty. Training-side figures (no test clip) are filled in as they arrive.

## What was built, and why

The question: does the published way of learning a key from music nobody has labelled (STONE, Kong et al., ISMIR
2024; S-KEY, Kong et al., ICASSP 2025) give Deckie a better key reader than the shipped recipe, when built from the
papers and taught only on open audio Deckie may use?

- **The model** (`ChromaNet` in `kt_x31.py`, about 61,000 numbers). Seven convolution layers that wrap around along
  the pitch axis over a five-octave window, one pitch pooling from quarter tones to semitones, a sum over octaves into
  12 places, and two maps (major, minor): 24 outputs. Because every step wraps along pitch, moving the input by one
  semitone moves the 12 scales by exactly one place. `python kt_x31.py selftest` checks it (largest difference under
  1e-4). STONE's ConvNeXt layer sizes are not given in the papers; this model is sized for a phone.
- **The no-label teaching**, both parts of the method. The scale part: two places of one song are in the same key,
  and the same place read k semitones lower is in the key k semitones away (compared on the circle of fifths). The
  home part: of the two keys sharing the likeliest scale, the pseudo-label is the one whose home note has more energy
  in the music. A balance term keeps the batch's major share near one half. Weights 1, 1.5 and 15 (S-KEY), AdamW at
  1e-3 with a warm-up and a cosine fall. Details the papers leave open were read from S-KEY's code (MIT). Its weights
  are non-commercial, so they were deleted unread. STONE's repository has no licence, so it was not read.
- **Three readers:** U, the no-label model alone, its outputs put in order by two made recordings (C major, A minor);
  UL, the same model then trained by the shipped recipe (the candidate is UL0); R, the shipped recipe trained here.
  Three seeds each.

## How much audio the no-label stage had

| | Recordings | Hours |
|---|---:|---:|
| Whole songs (Free Music Archive 1,709; Internet Archive netlabels 4,452) | 6,161 | 464.0 |
| Free Music Archive 30-second clips | 5,246 | 44.4 |
| **Training, all** | **11,407** | **508.4** |
| Held out for the check (songs 305, clips 274) | 579 | 26.1 |

Licences: CC BY, CC0 or public domain only; each recording's source page and licence are recorded outside the
repository (`$CACHE/x31_pool.json`). Of key trial X20's 10,952 pool entries, 4,363 were not fetched: 3,330 releases
had no MP3 of 1.5 to 12 minutes, 999 had fewer songs than the entry asks for, and 34 failed to fetch or decode. These
are kt_x20's own rules. Also left out: 93 recordings by an artist of a validation recording, 572 shorter than two
15-second places, 1,898 clips whose whole song is in the pool, and 372 clips with a human key.

The papers used about 60,000 songs (STONE; S-KEY's smaller run) and about 1 million (S-KEY). This pool is about a
tenth of the smaller one by songs. Each no-label run saw 256,000 draws (8,000 steps of 32), set by this machine's
four processors.

## The check that the no-label stage learned anything (training side, before any label)

On the 579 held-out recordings, four fixed draws each: do the likeliest scales at two places of one song agree,
once each is turned back by its crop? Counted as learned if at least 50 % and at least 30 points above the same
network with its starting numbers.

| Run | Two places agree | Starting numbers | Above them | Learned | Same place, two crops agree | Mode same at two places | Major share |
|---|---:|---:|---:|---|---:|---:|---:|
| U0 | 54.9 % | 32.6 % | 22.3 | **no** | 85.4 % | 83.3 % | 64.5 % |
| U1 | 45.3 % | 27.6 % | 17.7 | **no** | 75.2 % | 82.2 % | 44.4 % |
| U2 | 46.0 % | 25.6 % | 20.4 | **no** | 74.1 % | 82.9 % | 45.7 % |

None of the three runs passes. As the plan says, the full cycle is run and reported all the same.

On the 188 labelled validation recordings (training side), after the calibration:

| Run | Scale right | Home note right | Key right |
|---|---:|---:|---:|
| U0 | 19.7 % | 60.1 % | 19.1 % |
| U1 | 19.1 % | 19.7 % | 17.6 % |
| U2 | 17.6 % | 18.1 % | 15.4 % |
| Untrained reader that labels the open clips | 68.6 % | 76.6 % | 67.0 % |

Chance for the scale is 8.3 %. The calibration is not what failed. If the model tracked the scale and only the made
recordings turned it wrongly, most validation recordings would point to one other turn. Instead the turn each
recording would need is spread out: the most common one covers 34, 20 and 24 of the 188 recordings. The model's
scale answer is steady within a song (the scale part's loss fell from 1.5 to about 0.7), but on these recordings it
follows the key only weakly.

The home part's pseudo-labels said major for about 90 % of draws in U0 and about 40 % in U1 and U2 by the end. The
balance term held the model's own major share near 63 % and 46 %. Those labels compare the energy at two places of
the model's own scale axis, so they depend on where each run happens to place its scales.

<!-- tables: written by kt_x31.py tables; begin -->
<!-- tables: end -->

## What can be said

To be written when the tables are complete.

## What I could not verify

- STONE's own code (no licence) and both papers' trained models (non-commercial) were not used, so this is a
  rebuild from the text. Where S-KEY's code and paper differ (the home note compared three semitones up or down; the
  balance weight 20 or 15), the paper was followed. The two choices are written at the top of `kt_x31.py`.
- The model is smaller than STONE's and saw about a twelfth of the smaller published run's draws.
