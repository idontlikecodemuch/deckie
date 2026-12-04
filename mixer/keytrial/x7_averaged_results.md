# Key trial X7: five trainings averaged, against Apple on the same songs

**Stopped at step 1.** The brief's first step was to retrain the shipped recipe once, unchanged and with its
original seed, and confirm it lands within a point of the shipped reader on the 1,270 MTG clips. It did not, so
seeds 2 to 5 were not trained, and no averaged reader was built or scored. EVALUATION ONLY: nothing that ships
changed. No model file, audio or trained number is in the repository.

## What was done

- Letter X4's data was fetched again with `kt_fetch.py`, and every file's checksum matched: MTG, GiantSteps+,
  GiantSteps Key (604 of 604), 711 Freesound loops, 373 FMAK songs, 8,352 Free Music Archive clips and 48 Clavier
  recordings. `kt_fetch.py lists` rebuilt X4's list of usable clips byte for byte. The training mix was the same:
  2,941 training and 188 validation recordings, 52.4 percent minor.
- The published file `deckie-key-2b4fe8fa.f16` (SHA-256 checked) read here gives the shipped figures exactly: 60.94,
  69.94 and 73.07. The reading code, the clips and the labels are therefore the same.
- `kt_x4.py cnn mix` was run once, unchanged (R0), and read as shipped with its own temperature.

## The check

<!-- tables: written by kt_x7.py tables; begin -->

### Step 1: the set-up checked against the shipped reader (MTG, 1,270 clips)

| | Letter X4 (shipped) | S read here | R0, retrained | R0 minus X4 | Within 1.0 |
|---|---:|---:|---:|---:|---|
| every song given a key: exact | 60.9 | 60.94 | 60.71 | -0.19 | yes |
| shown keys right | 69.9 | 69.94 | 71.37 | +1.47 | NO |
| a key shown, percent of songs | 73.1 | 73.07 | 72.05 | -1.05 | NO |

R0's temperature, fitted on the 188 validation recordings: 1.3522 (the shipped file's, pinned: 1.3522).

STEP 1 FAILS: R0 is more than a point from the shipped reader. Nothing further was trained or read.

<!-- tables: end -->

## What can be said

- Retraining the shipped recipe does not remake the shipped file. R0's numbers barely correlate with the shipped
  file's (0.05), and it stopped at pass 100 where the original stopped at 104. It is a different model of about the
  same skill.
  - It gives a key to every song about as well as the original (-0.2).
  - It shows a key on one point fewer songs, and gets 1.5 points more of the shown keys right.
  - So it fails the check by being a little more careful, not by being worse.
- The likeliest cause is the computer, not the data. Training with a different number of threads, or with another
  torch version, takes a different path from the first step, even with the same seed. This run used 2 threads and
  torch 2.15.0 (CPU). Letter X4 used 4 threads, and its torch version is not recorded.
- What this means for X7: one retraining alone moved shown keys right by 1.5 points. That is more than X7's
  "not behind" margin (-1.3). Any single model's lead or lag over Apple of that size may be the luck of one training.
  This is the case for averaging several, and also a warning against reading much into one retraining's figures.
- No figure against Apple was computed in this trial. MTG was already looked at in letters X4 and X5, so even a
  passing result would need clips Apple has not yet read to confirm it.

## How to remake

From this folder, with `DECKIE_KT_DATA` and `DECKIE_KT_CACHE` set (README.md):

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py fma && python kt_fetch.py wtc
python kt_extract.py --jobs 4 && python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4
python kt_x4.py cnn mix --threads 2          # R0; the original seed, unchanged
python kt_x7.py step1 --jobs 4                # the table above
```

| File (not committed) | Command | Seed | SHA-256, folded 16-bit numbers |
|---|---|---|---|
| R0, `x4_cnn_mix.pt` | `kt_x4.py cnn mix --threads 2` | the original's (torch default, data draw 0) | d8ba97a08d97d1b9bfdc1a92ecf77da205c78c9df290446586b348c8a27f0fc0 |
| M1, `x7_seed1.pt` (trained, not read) | `kt_x7.py train 1 --threads 2` | 1 | 4f255ab2e257f31dd303fc4d464e2db237b02c7a749d93440c9c4b1864a415d0 |

Because of the threads and torch version, these hashes are what this run made. Another machine may make different ones.

## What I could not verify

- Which torch version and thread count made the shipped file. Neither is recorded, so I could not test whether
  matching them would remake it.
- Whether the check would pass with another training. I did not retrain to try for a pass: that would mean choosing
  among trainings by their test score.
- Every result of the X7 question itself (E5, E5s, R1, against Apple). The brief says to stop here.
