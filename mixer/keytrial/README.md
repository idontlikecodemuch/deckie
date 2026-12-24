# The own-key trial (research X2)

A bench and a set of experiments asking whether a key reader Deckie owns can be good enough to show. The letter is
`docs/research/x2-own-key-trial.md`; the running notes are `docs/research/briefs/checkin-key.md`.

**Evaluation only.** Nothing trained here ships, and no weights, audio or data set are in the repository. The data
sets are third-party (their labels CC BY-SA 4.0 or unlicensed, their audio Beatport's and the labels'). They are read
by path from a folder outside the repository.

## Data (fetched Nov 13, 2026; none committed)

| Set | Source | What | Size | Licence |
|---|---|---|---|---|
| GiantSteps-MTG-key | Zenodo record 1101082, `audio.zip`, `Beatport-EDM-Key-Dataset.xlsx` | 1,486 two-minute Beatport clips; 1,275 with a plain major or minor label | 2.13 GB (MD5 f490ee6c23578482d6fcfa11b82636a1) | labels CC BY-SA 4.0; audio Beatport's and the labels' |
| GiantSteps+ | Zenodo record 1095691, `audio.zip`, `GiantSteps+.xlsx` | 600 clips, the revised labels of the 604; 468 single-key, 230 plain | 856 MB | labels CC BY-SA 4.0; audio Beatport's and the labels' |
| GiantSteps Key | `github.com/GiantSteps/giantsteps-key-dataset` (labels, checksums); audio from `www.cp.jku.at/datasets/giantsteps/backup/` | 604 clips, original labels | 834 MB, all 604 checksums matched | none stated; audio Beatport's and the labels' |

GiantSteps+ and GiantSteps Key are the same recordings with different labels; no clip is shared with the MTG set, and
36 artist or remixer names are (39 MTG clips, left out of training whenever a model is scored on the other sets).
The data set's own download script was read, not run.

```bash
export DECKIE_KT_DATA=/path/outside/the/repo/data      # mtg/audio, mtg/Beatport-EDM-Key-Dataset.xlsx, gsplus/GiantSteps+.xlsx, gs/audio, gs/repo
export DECKIE_KT_CACHE=/path/outside/the/repo/cache    # about 2 GB of features
```

## Python

```bash
python3 -m venv venv
venv/bin/pip install numpy scipy soundfile librosa soxr scikit-learn onnx onnxruntime
venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
```

## Commands, in order (run from this folder)

```bash
venv/bin/python kt_extract.py --jobs 4      # one decode per clip: peaks, note transcription, log-frequency spectrogram (about 15 minutes on 4 cores)
```

```bash
venv/bin/python kt_bench.py                 # phase 1: letter R's three readers re-run and checked against its sheets; folds; bench_readers.tsv
```

```bash
venv/bin/python kt_modefeats.py             # phase 2: per-clip measurements for the mode rules
```

```bash
OMP_NUM_THREADS=1 venv/bin/python kt_mode.py   # phase 2: every mode rule, true home note and the readers'; mode_results.tsv, mode_clips.tsv
```

```bash
venv/bin/python kt_cnn.py cv --threads 3    # phase 3: the small convolutional model, five artist-grouped folds (about 25 minutes a fold, CPU)
```

```bash
venv/bin/python kt_cnn.py cross --threads 3 # phase 3: train on MTG, score both GiantSteps sets; train on GiantSteps Key, score MTG
```

```bash
venv/bin/python kt_cnn.py sections          # the model's answer on each third of a clip (a confidence signal)
```

```bash
venv/bin/python kt_cnn.py cost              # parameters, file size, CPU time for a five-minute song
```

```bash
OMP_NUM_THREADS=1 venv/bin/python kt_x.py   # every reader on every set, four measures, trade-off curve, open mode; x_results.tsv, x_clips_*.tsv
```

```bash
OMP_NUM_THREADS=1 venv/bin/python kt_pc.py  # precision against coverage, confidence signals, calibration; pc_curves.tsv
```

```bash
OMP_NUM_THREADS=1 venv/bin/python kt_curve.py   # phase 4: learned profiles against the number of labelled songs; curve_results.tsv
```

## The three-answer reader's reference and parity (D33)

```bash
venv/bin/python kt_three.py expected --jobs 4   # the Python reference on every clip -> three_answer_expected.tsv (about 16 minutes)
```

```bash
venv/bin/python kt_three.py parity ../../core/.build/release/deckie-keyparity   # the Swift reader on the same samples (about 25 minutes)
```

```bash
venv/bin/python kt_three.py fixture ../../core/Tests/DeckieCoreTests/Fixtures/three_answer.json   # the generated fixture of the Swift test
```

## Training on data that could ship (research X3)

More data, fetched Nov 14, 2026, for evaluation only, none committed. Only the files used were pulled, by HTTP range
requests into the archives (`kt_remote_zip.py`):

| Set | Source | Used | Licence |
|---|---|---|---|
| Freesound Loop Dataset | Zenodo 3967852 (`annotations.zip`, and `metadata.json` and 711 wav files out of `FSL10K.zip`) | 711 loops whose annotators agree on a key and mode | each loop's own: CC0 1.0 (380) or CC BY 3.0 (331); loops under other licences are not used |
| FMAK | Zenodo 10719860 (`fma_keys_metadata.csv`, and 373 mp3 files out of its ten zips), joined with `tracks.csv` of the Free Music Archive's `fma_metadata.zip` | 373 songs | labels CC BY 4.0; each song's own: CC BY (347), CC0 or public domain (26) |
| Open Well-Tempered Clavier, Book 1 | archive.org item `bach-well-tempered-clavier-book-1` (48 mp3 files) | 48 recordings, the key from each title | CC0 |
| AAM, Artificial Audio Multitracks | Zenodo 5794629 (`0001-1000-annotations-v1.1.0.zip`, and the 1,000 mixes read one by one out of `0001-1000-audio-mixes.zip`; no audio kept) | 1,000 made pop-rule songs, each section's key from the generator | CC BY 4.0 |
| Bach chorales (scores) | the music21 corpus (`pip install music21`) | 412 chorales, rendered by `kt_scores.py` | compositions public domain; the encodings' terms are the corpus's |

Layout under `$DECKIE_KT_DATA`: `fsl/annotations.zip`, `fsl/metadata.json`, `fsl/audio/<freesound id>.wav`;
`fmak/usable.json` (track id to label, licence, artist, genre), `fmak/audio/<track id>.mp3`; `wtc/tracks.json`,
`wtc/audio/<nn>.mp3`.

```bash
venv/bin/python kt_made.py --n 1500 --jobs 4     # program-written dance clips to a chosen key (features only)
```

```bash
venv/bin/python kt_scores.py --jobs 2            # public-domain chorales rendered with our synthesiser voices (features only)
```

```bash
venv/bin/python kt_ship.py feats --jobs 4        # features of the real, shippable audio
```

```bash
OMP_NUM_THREADS=1 venv/bin/python kt_ship.py profiles   # learned profiles on every source and mix -> ship_results.tsv
```

```bash
venv/bin/python kt_ship.py cnn --threads 4       # the small convolutional model on three mixes (about 20 minutes each)
```

```bash
OMP_NUM_THREADS=1 venv/bin/python kt_ship.py report     # the model's tables
```

## Research X4: without labelling, and the reader that can ship

More data, fetched Nov 14, 2026, for evaluation only, none committed: the thirty-second clips of the 8,352 Free
Music Archive tracks whose own licence is CC BY, CC0 or public domain (`tracks.csv` of `fma_metadata.zip`; tracks
marked "Public Domain / Sound Recording Common Law Protection" left out), read one by one out of `fma_large.zip`
(`https://os.unil.cloud.switch.ch/fma/`; `kt_remote_zip.py`, 7.9 GB) into `$DECKIE_KT_DATA/fma/audio/<track id>.mp3`
with `$DECKIE_KT_DATA/fma/usable.json` (track id to licence, artist, top-level genres).

```bash
venv/bin/python kt_x4.py feats --jobs 4                       # the untrained reader and the spectrogram, per clip
OMP_NUM_THREADS=1 venv/bin/python kt_x4.py pseudo             # pseudo-labels, THE LEAN -> x4_lean.json, profiles
venv/bin/python kt_x4.py cnn ssl --threads 4                  # pretrained with no labels, then the human labels
venv/bin/python kt_x4.py cnn mix --threads 4                  # human labels + 2,000 pseudo-labels (the one chosen)
venv/bin/python kt_x4.py cnn pseudo --threads 4               # pseudo-labels only
OMP_NUM_THREADS=1 venv/bin/python kt_x4.py report             # -> x4_results.md
OMP_NUM_THREADS=1 venv/bin/python kt_x4.py ship               # readers as three-answer readers -> x4_ship_results.md
OMP_NUM_THREADS=1 venv/bin/python kt_x4.py export mix         # as shipped -> x4_shipped_results.md, core/.models/deckie-key.f16
OMP_NUM_THREADS=1 venv/bin/python kt_x4.py record mix         # every training recording, its page and licence (not committed)
OMP_NUM_THREADS=1 venv/bin/python kt_x4.py fixture            # the Swift test's fixture, for a model of made-up numbers
venv/bin/python kt_x4.py parity mix "<path>/deckie-keyparity --learned <path>/deckie-key.f16"   # Swift against this file
```

`kt_fetch.py` (written for X7) fetches all of the data above again, checking every file's checksum:

```bash
venv/bin/python kt_fetch.py tests && venv/bin/python kt_fetch.py lists      # the test sets; the lists of usable clips
venv/bin/python kt_fetch.py fsl && venv/bin/python kt_fetch.py fmak && venv/bin/python kt_fetch.py fma && venv/bin/python kt_fetch.py wtc
```

The rules fixed before scoring (the lean, the candidate, the thresholds, what "beats" means) are written at the
top of `kt_x4.py` and above `main_ship`.

## Research X7: five trainings averaged, against Apple

```bash
venv/bin/python kt_x7.py step1 --jobs 4                  # the shipped file and one retrain (kt_x4.py cnn mix) on MTG
venv/bin/python kt_x7.py train 1 --threads 1             # and 2, 3, 4, 5: the shipped recipe with seeds 1 to 5 (about 2 hours each on one thread)
venv/bin/python kt_x7.py read --jobs 4                   # every reader on the validation recordings and the three sets
venv/bin/python kt_x7.py tables                          # -> x7_averaged_results.md, x7_clips_*.tsv
```

The rules, fixed before any test score was looked at, and the one change made after step 1, are at the top of
`kt_x7.py`. `core/.models/deckie-key.f16` and the list `record` writes are not in the
repository: no trained numbers are committed, and the list names people.

## Research X9: more songs to test on (Dec 4, 2026)

Fetched Dec 4, 2026, for evaluation only, none committed, by `x9_fetch.sh <folder>` (each file checked). The
candidates, the number of clips needed and Deckie's figures are in `x9_more_songs.md`.

| Set | Source | What | Licence |
|---|---|---|---|
| GiantSteps Key with GiantSteps+ | as above; the one GiantSteps+ clip not among the 604 (140603) out of Zenodo 1095691's `audio.zip` by range requests | 605 Beatport previews | as above |
| GTZAN | audio from `github.com/audiocontentanalysis/dataset-gtzan` (the copy the labels point to), labels from `github.com/alexanderlerch/gtzan_key`, both at pinned commits | 1,000 thirty-second clips in ten genres, 837 with a key | labels MIT; audio none stated (excerpts of commercial recordings) |

```bash
python kt_x9.py need                                              # the clips a paired comparison with Apple needs
python kt_x9.py run giantsteps <folder> <path>/deckie-keyparity <path>/deckie-key-2b4fe8fa.f16   # -> x9_gs_key.tsv, x9_gsplus.tsv
python kt_x9.py run gtzan <folder> <path>/deckie-keyparity <path>/deckie-key-2b4fe8fa.f16        # -> x9_gtzan.tsv
python kt_x9.py tables                                            # Deckie's figures -> x9_more_songs.md
python kt_x9.py manifest giantsteps <folder> <out.json>           # on the Mac: what tools/mubench reads; then apple, compare
```

## Research X8: music made by rule, to teach the mode

Short club-style pieces in chosen keys, made by `kt_x8_made.py` from our own synthesis only, in twin pairs that
differ only in the notes that carry the mode; added to the shipped recipe's training and compared with three
retrains without them. Rules fixed at the top of `kt_x8.py` before any test score was looked at; results in
`x8_made_music_results.md`. No audio, made piece or trained number is committed. Result (Dec 5, 2026): the mode did not
improve on real recordings (MTG +0.9 points, less than the 3.7-point spread between trainings), and the trial reader is
level with Apple, not ahead: over MTG, GiantSteps Key and GTZAN pooled it is -0.3 points (interval -2.1 to +1.5).

```bash
venv/bin/python kt_x8_made.py make --pairs 1200 --held 200 --jobs 4   # the twin pool, spectrograms only
venv/bin/python kt_x8.py feats --jobs 4                               # the test sets' spectrograms
venv/bin/python kt_x8.py train base 0 --threads 4                     # and base 1-3, made20 1, made40 1
venv/bin/python kt_x8.py choose                                       # the share, on the validation artists -> x8_share.json
venv/bin/python kt_x8.py score base 0                                 # each run, read as shipped
venv/bin/python kt_x8.py check && venv/bin/python kt_x8.py report     # -> x8_made_music_results.md, x8_clips_*.tsv
```

## Key trial X12: overtones in view (Dec 5, 2026)

The model's first layer is shown each pitch beside the pitches where its overtones lie (nine copies of the same
spectrogram, moved along the pitch axis). The idea, the one candidate, the measures and the verdict are fixed at the
top of `kt_x12.py`; the results are in `x12_overtones_results.md`. Evaluation only. It needs the data and features
of X2 to X4 above, GTZAN as X9 fetches it, and the published file `deckie-key-2b4fe8fa.f16` in `$DECKIE_KT_CACHE`.

```bash
venv/bin/python kt_x12.py selftest                       # the stack on a made tone
venv/bin/python kt_x7.py gtzan <folder> --jobs 4         # GTZAN's spectrograms (the folder x9_fetch.sh wrote)
venv/bin/python kt_x12.py train B 1 --threads 1          # and seeds 2, 3, 4: the shipped recipe (about 2 hours each, four at a time)
venv/bin/python kt_x12.py train H 1 --threads 1          # and seeds 2, 3, 4: the same with overtones in view
venv/bin/python kt_x12.py read --jobs 4                  # the shipped file and the eight trainings, read as shipped
venv/bin/python kt_x12.py tables                         # -> x12_overtones_results.md, x12_clips.tsv
```

## Key trial X23: the song's moments read in order (Dec 5, 2026)

A two-way recurrent layer (24 numbers of memory each way) between the model's per-moment features and its answer, so
the order of the 1.6-second moments can count; three trainings against three of the shipped recipe. The design, the
candidate (O1), the measures and the rules are at the top of `kt_x23.py`; the results are in
`x23_in_order_results.md` and the per-clip sheets `x23_clips_*.tsv`. Result: the home note does not move (74.0
percent, Apple 77.4) and the candidate is level with Apple on the keys it shows (-1.4 points, interval -3.2 to +0.4).

```bash
venv/bin/python kt_x23.py reach                          # how far one unit of the shipped model sees (14 s)
venv/bin/python kt_x23.py feats --jobs 4                 # the three test sets' spectrograms
venv/bin/python kt_x23.py train order 1 --threads 1      # and order 2, 3, shipped 1, 2, 3 (about 2.7 hours each)
venv/bin/python kt_x23.py read --jobs 4                  # every run read as shipped -> x23_clips_*.tsv
venv/bin/python kt_x23.py cost && venv/bin/python kt_x23.py tables   # -> x23_in_order_results.md
```

## Files

| File | What |
|---|---|
| `kt.py` | data sets by path, labels, artist-grouped folds, the scorer, sign test and intervals |
| `kt_extract.py` | features (cached outside the repository) |
| `kt_bench.py` | the bench: letter R's readers 3f, A and B, unchanged, from `../key_parity.py` and `../key_overtones.py` |
| `kt_modefeats.py`, `kt_mode.py` | the mode alone |
| `kt_prof.py`, `kt_curve.py` | learned key profiles: the smallest trained reader (25 to 169 numbers), and its learning curve |
| `kt_cnn.py` | the small convolutional model |
| `kt_x.py`, `kt_pc.py` | the scoring tables |
| `kt_three.py` | the three-answer reader's Python reference, its parity run against the Swift port, and the test fixture |
| `kt_ship.py`, `kt_made.py`, `kt_scores.py`, `kt_remote_zip.py` | research X3: readers trained only on data that could ship |
| `kt_x4.py` | research X4: pseudo-labels, no-label pretraining, the lean, the reader as shipped, its export, record, fixture and parity |
| `kt_fetch.py` | every data set of X2 to X4 fetched again, each file's checksum checked |
| `kt_x7.py` | research X7: five trainings averaged and read at twelve pitch shifts, against Apple |
| `kt_x12.py` | key trial X12: the first layer shown each pitch beside its overtones (harmonic stacking), four trainings against four of the shipped recipe |
| `kt_x23.py` | key trial X23: the song's moments read in order by a recurrent layer, three trainings against three of the shipped recipe |
| `kt_x5.py` | research X5: the learned reader against Apple on the same MTG clips |
| `kt_x6.py` | key trial X6: rules that show a key only when the mode is clear, and a stronger lean, on the shipped reader's 24 probabilities (`x6_probs_*.tsv`, `x6_mode_clear_results.md`); also the GiantSteps clip list for Apple's bench on a Mac and its results as `x6_apple_gs.tsv` |
| `kt_x9.py`, `x9_fetch.sh` | research X9: the clips needed, the reader on the new sets, the Mac step's list and join |
| `kt_x8_made.py`, `kt_x8.py` | research X8: the generator of twin pieces, and the trial (training, reading as shipped, the tables) |
| `kt_x22.py` | key trial X22: a second, finer spectrogram of the bass (27.5 to 214 Hz) with its own branch of the model, three trainings against three of the shipped recipe |
| `kt_x18.py` | key trial X18: Apple's reader and Deckie's together, seven rules on letter X9's pooled set, from the sheets alone (`x18_both_readers_results.md`) |
| `kt_x28.py`, `x28_clips_*.tsv` | key trial X28: the shipped model proposes three keys, a second model lined up on each candidate picks; a control taught on random wrong keys (`x28_propose_pick_results.md`) |
| `kt_x20.py`, `x20_test.tsv`, `x20_train.tsv` | key trial X20: open songs for people to label (the sealed test batch and the training batch: id, source, licence, style), a sample fetched for the labelling page, training songs picked by the readers' doubt, and two labellers compared (`docs/research/x20-labelling-plan.md`, `tools/key-labelling/`) |
| `kt_x25.py`, `x25_clips.tsv`, `x25_style_lean_results.md` | key trial X25: a lean toward minor that follows the style of the music, from YAMNet's style classes, with shares counted from FMAK; the kind and lean given to each clip |
| `kt_x29.py`, `x29_candidates.md` | key trial X29: two candidates written down before any fresh song exists (the teacher recipe and the shipped file, each with a lean toward minor for club songs only), the measures they will be scored by, and the look back that led to them, remade from the sheets in this folder |
| `kt_x14.py` | key trial X14: the sustained part of the spectrogram as a second layer for the model, six trainings, the tables |
| `kt_x31.py`, `x31_clips_*.tsv`, `x31_as_published_results.md` | key trial X31: STONE and S-KEY rebuilt from the papers (a semitone-turning model taught with no labels on open audio), alone, then trained by the shipped recipe, beside the shipped recipe; the candidate's 24 probabilities per test clip |
| `kt_x32.py`, `x32_clips_*.tsv`, `x32_control_results.md` | key trial X32: X31's control, the same small model trained by the shipped recipe from random numbers; the shipped recipe trained again here and matched against X31's |
| `kt_x33.py`, `x33_clips.tsv`, `x33_diagnosis.md` | key trial X33: why the home note stays flat, from the sheets alone: the clips every Deckie reader misses and what kind of mistake each is, Apple on them, the labels' own quality (MTG's confidence mark, GiantSteps+ against GiantSteps Key), the ceiling it allows, and the learning curve read at two, five and ten times the human labels |
| `kt_x34.py`, `x34_clips_*.tsv`, `x34_eighty_results.md` | key trial X34: can Deckie find a song's key more than 80 percent of the time; three measures fixed beforehand; the open recordings labelled a second time by four students together, and four second-round students read together |
| `kt_x35.py`, `x35_clips_fmak.tsv`, `x35_library_share_results.md` | key trial X35: a library's own share of minor, estimated with no labels (X34's lead), on 4,659 FMAK songs nothing here had read; the rule is harmful and is dropped |
| `kt_x36.py`, `x36_clips_fmak.tsv`, `x36_dance_fresh_results.md` | key trial X36: X29's dance-only lean on 3,974 of X35's fresh songs (a random sample stopped by a 12-hour cap), and Apple's key on the same songs; the lean is not shown to help, and Apple is ahead |
| `kt_x37.py`, `kt_x37_made.py`, `x37_made_songs_results.md` | key trial X37: whole made dance songs with the home note known by construction (pairs that share seven notes and differ in home), six of them in every training batch; the model learns the made songs and reads real music no better |
| `kt_x38.py`, `x38_tracks.tsv`, `x38_producer_results.md` | key trial X38: one producer's 265 openly licensed tracks (CC BY 4.0 and CC0) with the keys the producer states, first as a test no reader has heard, then added to the human-labelled training recordings; the home note rises by 0.8 points on the pooled test clips and not at all on the fresh songs |
| `kt_x39.py`, `x39_double_dose_results.md` | key trial X39: X37's made songs at twice the dose (12 in a batch of 32), judged on dance clips; not shown to help, and no better than six |
| `kt_x40.py`, `kt_x40_parts.py`, `x40_recorded_parts_results.md` | key trial X40: training songs put together from recorded parts (recorded instrument notes replaying X37's made songs, and key-named loops mixed over drum loops), six a batch; the home note on dance clips is not shown to rise (+0.5, -0.3 to +1.4), the same as synthesised made songs |
| `kt_x41.py`, `x41_notes_only_results.md`, `x41_single_notes_results.md` | key trial X41: a model taught only on single recorded notes (NSynth, 53 instruments), never a song or a key; a song's key read from the notes it hears, alone and as a second opinion beside the key models; random stacks of notes and, as a control, single notes |
| `kt_x42.py`, `x42_kit_results.md`, `x42_kit_<single, stacks, arranged, arranged_seed1..3>_results.md` | key trial X42: X41's note model with a kit of 598 instruments a dance record is made from (NSynth's training part), taught three ways (single notes, random stacks, notes arranged as bass, chord and lead) and also saying which note is lowest; alone it reads a dance song's home note nearly as well as the key models, and as a second opinion it adds under half a point |
| `kt_x43.py`, `x43_notes_first_results.md` | key trial X43: the key model started from X42's arranged note model in place of random numbers, the control's recipe otherwise; the home note on dance clips is not shown to rise (+0.5), while the exact key rises on GiantSteps Key and GiantSteps+ and not on fresh electronic songs |
| `kt_x44.py`, `x44_three_stages_results.md` | key trial X44: one model taken through notes (1,006 instruments), then arrangements, then music, with note practice kept in every batch to the end; it keeps its notes (F1 93 to 94 at the end) and reads keys no better than the control or X43: of the keys shown on club tracks -0.3 (-1.6 to +1.0) |
| `kt_x45.py`, `x45_agreement_results.md` | key trial X45: nothing trained; a key shown only when the key models and X42's note models name the same home note, against the key models alone showing as many keys; no gain on club tracks, and a count of how far the two readers share their mistakes |
| `kt_x46.py`, `x46_stack_results.md` | key trial X46: everything that showed a lead at once (round-2 teacher, the start from a note model, the producer's tracks, four read together, the note models joined at reading); of the keys shown on club tracks -0.5 (-1.6 to +0.6), and the stack without the note models is no different from round 2 alone |
| `kt_x47.py`, `x47_no_bass_results.md` | key trial X47: the control's recipe with everything under 200 Hz silenced, as a second reader beside the key models; it reads nearly as well as they do and makes the same mistakes, so it adds nothing |
| `kt_x48.py`, `x48_pick_results.md` | key trial X48: a picker between the key models' two likeliest keys; every reader in the cache scored as that picker, and a new chord reader (taught which chord sounds in an arranged moment of recorded notes); no reader picks better than the key models' own order once the lean is the club's own, and that lean alone is worth +1.9 on club tracks |
| `kt_x49.py`, `x49_bass_look.md`, `x49_bass_results.md` | key trial X49: two readers on the control's recipe, one hearing only 27.5 to 214 Hz through X22's low-register spectrogram, one hearing nothing under 403 Hz; the bass alone names the home note on 64.7 percent of club tracks and errs differently from the key models, yet joined to them or used as a gate it is not shown to help, and the +1.5 on exact key is a shift towards minor, not a better home note |
| `kt_x50.py`, `x50_labels_look.md` | key trial X50: a count, no reader and no verdict; GiantSteps Key's first labels against the checked ones, clip by clip: 77 of 604 labels change and 137 clips are left out, and of the 98 answers among Deckie's surest 70 percent that the first sheet calls wrong, the checked sheet sides with Deckie on 44 and against it on 18 |
| `kt_x51.py`, `x51_half_results.md` | key trial X51: the control's recipe with half the human-labelled or half the teacher-labelled recordings taken away, to see whether the key model is short of labelled music; neither cut is shown to lower the exact key on 7,370 clips (+0.6, 0.0 to +1.2, and +0.2, -0.3 to +0.8), so more music of the same kind is worth little |
| `kt_x52.py`, `x52_label_kinds_look.md` | key trial X52: a count, no reader and no verdict; the kinds of label the annotators gave (two acceptable keys, a home note with no major or minor, no key, how sure they were) and the key models on each; with any listed key accepted they are right on 82.1 percent of GiantSteps Key's revised clips, and on MTG's confident labels they match Apple on the home note while Apple wins by calling minor more often |
| `kt_x53.py`, `x53_expert_measure_results.md` | key trial X53: every reader in the cache on two measures, the one we had and the experts' sheets as written (any listed key counts, no-key clips call for silence; 1,985 clips); no retrained reader differs on either, and the club lean on the clips Deckie's style tagger sorts as club helps on both (+2.0 and +1.7 points of the keys shown) |
| `kt_x54.py`, `x54_club_unlabelled_results.md` | key trial X54: a diagnostic, never shipped; the key model hears 1,058 of MTG's club clips with no label but its own and is scored on GiantSteps Key, which it never heard; NOT SHOWN on the measure fixed beforehand (+1.2 points, -0.4 to +2.8, on the experts' sheet), a lead by the first labels (+2.2, +0.7 to +3.8) |
| `kt_x55.py`, `x55_open_club_results.md` | key trial X55: X54's recipe on music a shipped model may hear, 2,280 CC BY club tracks from the Internet Archive's Jamendo mirror labelled by the key model itself; NOT SHOWN on the measure fixed beforehand (+0.5 points of the keys shown, -0.4 to +1.5), about one point on every clip (+0.9, +0.1 to +1.7), nearly all of it on GiantSteps Key; no harm away from club music |
| `kt_x56.py`, `x56_what_is_seen_look.md` | key trial X56: a look, no verdict; of the keys each reader shows by itself Deckie's are right 7 points more often than Apple's (it stays silent where unsure, Apple answers everything), on the same tracks the two are level, and Apple's key used only to decide whether to show Deckie's gives 80 percent right at 80 percent of tracks shown |
| `kt_x57.py`, `x57_own_library_second_opinion_results.md` | key trial X57: X56's second-opinion rules on the owner's own library, from X30's private sheets on the owner's Mac (no audio read, totals only), the plan fixed before any rule was scored there; LEVEL by the plan: the shipped file showing its key on 80 percent of songs, those where its key is Apple's first, is right on 80.8 percent against 79.8 for all of Apple's keys (+0.9, -3.2 to +5.0), and 75.4 by the shipped rule alone |
| `kt_x58.py`, `x58_apple_teacher_results.md` | key trial X58 (a diagnostic; its models never ship): can the key model learn from Apple's keys at build time, with no Apple where it runs; F's Apple-keyed songs split by artist, half heard with Apple's key as the label (AP) or with the control's own answers (SF), the other half the test; HELPS by the plan (AP minus the control +1.0, +0.1 to +2.0), but the model taught by its own answers gains the same (+0.9; AP minus SF +0.1, -0.7 to +0.9): the gain is from hearing the songs, not from Apple's keys |
| `kt_x59.py`, `x59_true_labels_results.md` | key trial X59 (a diagnostic; its models never ship): what a perfect teacher would add; X58's half A taught with the people's own labels, against X58's arm taught by the control's own answers; NOT SHOWN (-0.2, -1.0 to +0.7): the people's labels add nothing over hearing the songs, and the model reads the very songs it was taught at 66.1 percent, so it does not hold what it is taught |
| `kt_x60.py`, `x60_wider_model_results.md` | key trial X60 (a diagnostic; its models never ship): is the key model too small; X34's round-1 recipe with the model twice as wide (24 feature maps doubling to 192), against the control's same two seeds on the 7,370 clips; NOT SHOWN (0.0, -0.5 to +0.5): more than three times the numbers hold nothing more |
| `kt_x61.py`, `x61_no_dropout_results.md` | key trial X61 (a diagnostic; its models never ship): is the key model held back by how it is trained; X34's round-1 recipe with dropout switched off, against the control's same two seeds on the 7,370 clips; HARMS (-0.8, -1.4 to -0.2): the restraint earns its keep and stays |
| `kt_x62.py`, `x62_club_labels_results.md` | key trial X62 (a diagnostic; its models never ship): what experts' labels on club music are worth; X54's recipe with MTG's 1,395 expert-labelled clips in place of the model's own answers on them, scored on GiantSteps Key; NOT SHOWN over the model's own answers (+1.2, -0.4 to +2.8), +2.4 (+0.6 to +4.2) over the control, and the model reads the clips it was taught at 66.8 percent |
| `kt_x63.py`, `x63_opening_look.md`, `x63_own_library_results.md` | key trial X63: a song's opening as Deckie's own second opinion; a change to how a song is read (20-second pieces, the first weighing nine times), nothing trained; found on F in a look (+4.1 points of exact keys, +3.1 to +5.0), the plan and the test on the owner's library fixed before that test is run; the look on F is in `x63_opening_look.md`; on the owner's library NOT SHOWN (-1.8, -6.1 to +2.6 on 228 songs; +3.1, -6.2 to +12.5 on the 64 with a label other than Hooktheory's): `x63_own_library_results.md` |
| `kt_x64.py`, `x64_tuning_results.md` | key trial X64: songs that are not at concert pitch; each song's tuning estimated from its own spectra and its spectrogram made on a grid moved to it where the estimate is concentrated, read by the control's models unchanged (nothing trained); the rule developed on GiantSteps Key, MTG and GTZAN and fixed before F is scored; HELPS by the plan, by a little (+0.4, +0.1 to +0.8; songs 30 cents or more off 41.8 to 46.4), and it adds to X63's opening-weighted reading (+0.2, -0.2 to +0.6 on top of it); results in `x64_tuning_results.md` |
| `kt_x65.py`, `x65_detuned_training_results.md` | key trial X65 (a diagnostic; its models never ship): teaching the model on off-pitch audio; X34's round-1 recipe with half of the training clips moved by up to 40 cents, made from the clip's own spectrogram by mixing neighbouring bins, against the control's four models on the 7,370 clips; NOT SHOWN (+0.4, -0.1 to +0.8), and the songs 30 cents or more off are read no better (30.9 to 29.4): what is wrong with them is not that the model never heard such audio |
| `kt_x66.py`, `x66_own_library_mistakes_look.md` | key look X66 (no verdict): the kinds of mistakes Deckie and Apple make on the owner's library, counted from X30's private sheets on the owner's Mac (no audio read, nothing trained or tuned, totals only); more than half of the eleven-point gap is keys a fifth away (Deckie 9.6 percent of songs, Apple 3.5) |
| `kt_x67.py`, `x67_theory_reader_look.md` | key look X67 (no verdict): can a fifth mistake be spotted from Deckie's own probabilities, and can open chord sheets of chart songs (McGill Billboard, the Rock Corpus) tell home from its fifth; on the public sets neither helps: a rule aimed at fifths shows fewer of them and more of the worse mistakes, and a reader built on the sheets' chord counts is right on 52 percent and adds nothing beside Deckie |
| `kt_x68.py`, `x68_own_library_surest_look.md` | key look X68 (no verdict): how right Deckie's surest keys are on the owner's library by how many songs are shown a key, counted from X30's private sheets on the owner's Mac (no audio read, nothing trained or tuned, no cut-off chosen, totals only); the shipped file's surest 70 percent of songs are 80.0 percent right (73.6 to 86.0), level with all of Apple's keys (79.8) and behind Apple on those same songs (84.4) |
| `kt_x69.py` | key trial X69: six changes to how the key model is taught, two of them new (clips mixed with a second clip in the same key; four windows of a song scored together as the reader averages them) and four standard (averaged weights, softened labels, stretch tilt and mask, whitened input), each screened on two seeds against the control; none reaches +0.3 on the exact key (bags and whitened input harm, the other four are not shown), so no stack and the control stands |
| `x69_six_changes_results.md` | X69's and X71's tables |
| (in `kt_x69.py`) | key trial X71: the arms of X69 that gave more right keys among the keys shown, in one recipe on four seeds; NOT SHOWN (-0.2 on the keys shown), the control stands |
| `kt_x72.py` (and arm P in `kt_x69.py`) | key trial X72: made songs that follow pop's rules (the first 1,000 mixes of AAM, CC BY 4.0, each section's key written down by the program that made it), six spans in every training batch, four seeds against the control; NOT SHOWN (-0.1), the control stands |
| `kt_x73.py` (and arms R and L in `kt_x69.py`) | key trial X73: the loop reader; the length of the music's repeating loop found from the spectrogram itself, and the model shown either a second plane in which only what repeats is left (R) or one averaged turn of the loop laid out the same whatever the tempo (L, a second reader beside the control); neither helps |
| `x73_loop_reader_results.md` | X73's table for L as a second reader |
| `kt_x74.py`, `x74_own_ear_results.md` | key trial X74: the model as its own ear; each of the three likeliest keys played under the song as a steady note or chord and the song read again (D), or the song lined up on each and compared with recordings of known key (N); and which 20 seconds tell the three apart best; neither ear helps |
| `kt_x75.py`, `x75_opening_doubt_results.md`, `x75_own_library_results.md` | key trial X75: a song's opening as a reason to doubt; the key and probability left alone, and which keys are shown chosen by a score that also knows whether the first 20 seconds agree; fitted on F, tested once on the owner's library; NOT SHOWN (+0.0) |
| `kt_x76.py`, `x76_chord_order_results.md`, `x76_full_song_look.md` | key trial X76: the chords, read in order; a chord reader taught on 1,000 made songs with the chord known on every beat, and a home reader taught on open chord sheets with the chords in order, against the same reader with the order destroyed; no help by the plan |
| `kt_x77.py`, `x77_producer_results.md`, `x77_own_library_results.md` | key trial X77: the song's opening and its chords beside the shipped reading, weights frozen on F, tested on X38's 265 tracks and on the owner's library; its trained numbers are in a file that is not committed; the chords HELP on the owner's library (+3.9, +0.4 to +7.5) after +2.3 on the 265 |
| `kt_x78.py`, `x78_singer_results.md`, `x78_pairs_results.md` | key trial X78: ask the singer; the voice taken out of the mix and its tune followed, to settle a key against its fifth on F's 829 closest calls; NOT SHOWN, and no better than the shipped pick; beside it, two neighboring keys shown when one is unsure: a WIN on the owner's library |
| `kt_x79.py`, `x79_free_songs_results.md`, `x79_own_library_results.md` | key trial X79: the chord reader with a blend set only on songs that may be trained on, and two neighbors on top of it; the first blend HARMED (one producer's lean), the second, its lean set without labels, +1.9 on F as a look and +3.5 (+0.0 to +7.0) on the owner's library: READY TO BUILD by its plan |
| `kt_x80.py`, `x80_labels.tsv`, `x80_mixes_results.md` | key trial X80: a fresh test set, 135 full mixes by 54 makers who state the key; the chords +0.7 there, NOT SHOWN alone; for testing only, most are NonCommercial |
| `kt_x81.py` | key look X81 (no verdict): a second reader to choose between two shown keys; nothing but the opening helps, and the opening is F's own habit |
| `kt_x82.py`, `x82_other_versions_results.md`, `x82_own_library_results.md` | key trial X82: other versions of the same song as a second photo; NOT SHOWN on open mixes and on the owner's library; and one key against Apple's on the library at every share of songs shown |
| `kt_x83.py`, `x83_better_ears_results.md` | key trial X83: better ears for the chord reader, taught on three times the made songs, or also on real voices laid over them; better on clips, NOT SHOWN on F (+0.1) |
| `kt_x84.py`, `x84_minor_songs_results.md` | key trial X84: the chord-order reader taught on as many minor chord sheets as major ones; it no longer needs a lean, NOT SHOWN on F (+0.1) |
| `kt_x85.py`, `x85_endings_look.md`, `x85_mixes_results.md` | key look X85: a song's last two chords do not break a tie between two keys; its first chord does on F (+4.3 on every song) and is NOT SHOWN on X80's mixes (+2.2) or X38 (+0.0) |
| `kt_x86.py`, `x86_pure_pictures_look.md`, `x86_one_bar_look.md` | key look X86: the song's picture beside a pure picture of each of two homes; the closer is right on 60 percent of close calls where Deckie's first pick is right on 69 |
| `kt_x87.py`, `x87_open_sets.md`, `x87_own_library_results.md` | key trial X87: a song's first chord on the owner's library, frozen: +0.9, NOT SHOWN, closed (Run F) |
| `kt_x88.py`, `x88_tuning_in_the_build_results.md` | key trial X88: the song tuned first, inside the build: +0.2, not shown; +2.9 on songs 20 cents or more off |
| `kt_x89.py`, `x89_cleaned_picture_results.md` | key trial X89: loud and one-off sounds taken out of the picture, three ways: none helps, one harms |
| `kt_x90.py`, `x90_drift_look.md` | key trial X90: tuning that follows the song; 2.0 percent of songs move 20 cents or more, under the plan's bar, stopped |
| `kt_x91.py`, `x91_section_starts_results.md` | key trial X91: the chord at section starts: harms on songs it had not met (-1.0) |
| `kt_x92.py`, `x92_twelve_numbers_results.md` | key trial X92: a second opinion from a song's twelve notes, learned from open songs only: not shown (-0.2) |
| `kt_x93.py`, `x93_open_results.md` | key trial X93: a second key shown only when a song lastingly changes key; helps on the free songs (+3.6 at the end of the song); the owner's library and Apple wait for Run G |
| `RUN_LATER.md` | what the last five runs on the owner's Mac said, with what is known and what is undecided (Dec 22, 2026) |
| `kt_x70.py` | key trial X70: a stricter cut-off for which keys are shown, fixed on the development clips (0.71 for the shipped file, 0.69 for the control) so that four in five keys shown are right, then tested on the fresh songs and, for the shipped file, on the owner's library, against 80 percent and against all of Apple's keys; on the fresh songs above 80 and ahead of all of Apple's keys (83.5 percent right on the 52.8 percent shown; Apple 70.6), level with Apple on the same songs; on the owner's library at 80 and level with all of Apple's keys (81.2 percent right on the 60.5 percent shown; Apple 79.8) |
| `x70_cutoff_results.md`, `x70_own_library_results.md` | X70's tables: the fresh songs, and the owner's library (totals only) |
| `*.tsv` | per-clip keys and per-reader scores (clip ids and keys only; no audio, no artist names) |

## Protocol

- **Folds.** Five, grouped by artist and named remixer (clips sharing any name fall in one group; 1,269 groups on MTG),
  balanced for major and minor. A clip's fold depends only on the data set's spreadsheet.
- **Untrained rules** have no fitted value. Where one is picked among several it is picked on folds 0 to 2 and
  reported on folds 3 and 4.
- **Trained rules** are fitted on four folds and scored on the fifth; across sets they are fitted on one set and
  scored on another. Every trained row is marked EVALUATION ONLY.
- **Scores.** Exact key; home note (exact or the parallel key); mode given the right home note; within one step on
  the Camelot wheel (exact, relative, or a fifth either way); and, when a reader may decline, the share of clips shown
  a key and how often a shown key is right.

## Key trial X10: the model taught again by the shipped model

`kt_x10.py` (Dec 4, 2026; the plan fixed at its top before any test score). The published model, read at twelve
pitch shifts, labels the open recordings (the Free Music Archive's CC BY, CC0 and public-domain clips, and the
Freesound Loop Dataset's CC0 and CC BY loops with no human key); a fresh model of the shipped shape learns from those
soft labels and the human labels. Results: `x10_core_model_results.md`; per-clip sheets `x10_clips_*.tsv`. The
loops and FMAK songs go under `$DECKIE_KT_DATA` as for X3 and X4; GTZAN, for the measure added after scoring, is
linked in as `$DECKIE_KT_DATA/gtzan` from `x9_fetch.sh`'s folder.

```bash
python kt_x10.py fetch --jobs 6                          # label tables and the training audio; the published model
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 3 && python kt_x10.py feats --jobs 4
python kt_x10.py teacher --jobs 2                        # the published model reads the open recordings
python kt_x10.py train student 400 --threads 2           # the candidate (also: shipped 400|1|2, student 1|2)
python kt_x10.py read --jobs 3 && python kt_x10.py tables
python kt_x10.py export student 400                      # the file, outside the repository
python kt_x10.py parity <file> ../../core/.build/release/deckie-keyparity
```

## Key trial X13: two models in place of one

`kt_x13.py` (Dec 5, 2026; both designs, the seeds, the candidates, the measures and what counts fixed at its top
before any training ran). Design A: the shipped model names the home note and a second model, shown the recording
with that note moved to a fixed place, judges major or minor. Design B: one model taught only on major-key
recordings and one only on minor-key recordings, the more confident answering. Results:
`x13_two_models_results.md`; per-clip sheets `x13_clips_*.tsv`; the judge chosen on the validation recordings:
`x13_choice.json`. The data are X10's (above), fetched and read by X10's commands; the made twins come from
`kt_x8_made.py` on the branch `key/x8-made-music` at its pinned commit (`git fetch origin key/x8-made-music` first).

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py wtc && python kt_fetch.py fma
bash x9_fetch.sh <folder> gtzan && ln -s <folder>/gtzan $DECKIE_KT_DATA/gtzan
python kt_x10.py fetch --jobs 8                          # the loops without a human key; the published model
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x10.py feats --jobs 4
python kt_x10.py teacher --jobs 4 && python kt_x13.py twins --jobs 4
python kt_x13.py train R 0                               # and 1, 2: the shipped recipe (about 3 hours each on one thread)
python kt_x13.py train BM 0 && python kt_x13.py train Bm 0    # and 1, 2: design B's two models
python kt_x13.py train J1 0 && python kt_x13.py train J2 0 && python kt_x13.py choose   # design A's two judges; the choice
python kt_x13.py train J2 1                              # and 2: the chosen judge (J1 or J2, as x13_choice.json says)
python kt_x13.py read --jobs 4 && python kt_x13.py cost && python kt_x13.py tables && python kt_x13.py sources

## Key trial X20: songs for people to label (Dec 5, 2026)

`kt_x20.py` (standard library only). The plan, the sources and the method are in `docs/research/x20-labelling-plan.md`;
the page is `tools/key-labelling/`. Nothing fetched is committed; use a folder outside the repository.

```bash
python3 kt_x20.py survey <data>                         # catalogues and counts by style and licence
python3 kt_x20.py lists <data>                          # -> x20_test.tsv, x20_train.tsv; <data>/x20_pool.tsv, x20_check.tsv
python3 kt_x20.py fetch <data> x20_train.tsv --n 100 --with-checks 5 --seed 1   # songs and the page's list
python3 kt_x20.py compare labels-A.csv labels-B.csv --checks <data>/x20_check.tsv --out agreed.csv
```

## Key trial X16: the Camelot number first, then A or B

`kt_x16.py` (Dec 5, 2026; the plan fixed at its top before any model was trained). The shipped model's layers,
unchanged, giving twelve number scores (the key signature, the Camelot number) and twelve letter scores (A or B
given the number) where the shipped model gives 24 key scores; the 24 probabilities are built from the two and the
reader is otherwise the shipped one. Three trainings of it and three of the unchanged shipped recipe. Result: flat.
The candidate is 1.7 points behind Apple pooled over MTG, GiantSteps Key and GTZAN (interval 3.6 behind to 0.2
ahead); the three new trainings (1.3 to 1.7 behind) lie inside the range of the three shipped-recipe ones (0.8 to 3.0
behind); the number right and the harmful error are unchanged beyond one training's luck. Results:
`x16_number_first_results.md`; per-clip sheets `x16_clips_*.tsv`. Data as for X4 and X9; GTZAN is linked in as
`$DECKIE_KT_DATA/gtzan` from `x9_fetch.sh`'s folder.

```bash
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x16.py feats --jobs 4
python kt_x16.py train number 400 --threads 1            # the candidate (also: number 1|2, shipped 400|1|2)
python kt_x16.py read --jobs 4 && python kt_x16.py tables
```

## Key trial X25: a lean that follows the style (Dec 5, 2026)

Evaluation only; reads the committed probability sheets, and the test audio only for YAMNet's style classes.
Needs the test audio (`x9_fetch.sh`, and MTG's `audio.zip` as above), FMAK's labels and `fma_metadata.zip`
(`kt_fetch.py lists`), and YAMNet's published weights and source files (`core/Tools/fetch-vocal-models.sh` names
them) in a Python with TensorFlow.

```
python kt_x25.py shares <fma_metadata.zip> <fma_keys_metadata.csv>     # the share of minor for each kind, from FMAK
YAMNET_DIR=<folder> python kt_x25.py style mtg|gs|gtzan <audio folder>  # YAMNet's mean class scores per clip
python kt_x25.py score <GiantSteps Key repo>/annotations/genre           # -> x25_clips.tsv, x25_style_lean_results.md
```

## Key trial X28: propose, then pick

`kt_x28.py` (Dec 5, 2026; the design, the candidate, the control and the measures fixed at its top and committed
before any training ran). The shipped model proposes its three likeliest keys; a second model (the picker, 106,492
numbers), shown the recording moved so one candidate's home note sits at a fixed place and judging the whole
recording at once, scores each candidate; its score and the shipped probability are multiplied. The picker is taught
on the human-labelled training recordings against the wrong keys the shipped model itself ranks highest for each; a
control is taught against random wrong keys. Results: `x28_propose_pick_results.md`; per-clip sheets
`x28_clips_*.tsv`. Data as for X4 and X9 (no Free Music Archive clips are needed); GTZAN is linked in as
`$DECKIE_KT_DATA/gtzan` from `x9_fetch.sh`'s folder; the published file in `$DECKIE_KT_CACHE`.

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py wtc
bash x9_fetch.sh <folder> gtzan && ln -s <folder>/gtzan $DECKIE_KT_DATA/gtzan
bash ../../core/Tools/fetch-key-model.sh --into $DECKIE_KT_CACHE
python kt_x28.py feats --jobs 4 && python kt_x28.py propose --jobs 4
python kt_x28.py train K 0 --threads 1                  # and K 1, K 2, U 0, U 1, U 2 (about 2 hours each; resumable)
python kt_x28.py read --jobs 4 && python kt_x28.py cost && python kt_x28.py tables
```

## Key trial X14: the drums taken out before the model listens

`kt_x14.py` (Dec 5, 2026; the plan fixed at its top before any test score). The model's spectrogram is split by
median filters into a sustained part (what holds across time) and the rest; the model is shown the sustained part as
a second layer beside the full sound. Three trainings of that and three of the unchanged shipped recipe, side by
side; the candidate is scored against Apple pooled over MTG, GiantSteps Key and GTZAN. Results:
`x14_drums_out_results.md`; per-clip sheets `x14_clips_*.tsv`; the trained files' hashes and commands
`x14_runs.tsv`. No audio, data set or trained number is committed.

```bash
python kt_fetch.py tests && python kt_fetch.py lists                 # the data, as for X7; then fsl, fmak, fma, wtc
bash x9_fetch.sh $DECKIE_KT_DATA gtzan                               # GTZAN, under $DECKIE_KT_DATA/gtzan
bash ../../core/Tools/fetch-key-model.sh --into $DECKIE_KT_CACHE     # the published model, for reference
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x14.py feats --jobs 4
python kt_x14.py made                                                # the separation on a made-up mix
python kt_x14.py sustain --jobs 4                                      # the sustained layers of the training audio, made once
python kt_x14.py train shipped 400 --threads 1                       # also shipped 1|2 and sustained 400|1|2
python kt_x14.py read --jobs 4 && python kt_x14.py tables
python kt_x14.py cost                                                # what the separation adds in reading time
```

## Key trial X17: one set of weights for all twelve keys

`kt_x17.py` (Dec 5, 2026; the plan fixed at its top before any test score). The key model rebuilt so that a
recording moved up a semitone gives exactly the answer moved up a semitone: the pitch axis laid on a ring of six
octaves, every layer wrapping round it, pitch halved once to semitones, the octaves averaged onto a circle of
twelve, and one pattern read at each of the twelve places with a major and a minor answer. Three trainings of that
beside three of the shipped recipe, on the shipped recipe's data. Flat: the candidate is 1.9 points behind Apple on
the keys it shows (interval 3.9 behind to 0.1 ahead), the shared trainings are no better than the shipped recipe's,
and the home note does not move. Results: `x17_shared_weights_results.md`; per-clip sheets `x17_clips_*.tsv` and
`x17_runs.tsv`. Data as for X4 and X10.

```bash
python kt_x17.py selftest                                # a shifted input gives exactly the shifted answer
python kt_x17.py feats --jobs 4
python kt_x17.py train shared 400 --threads 1            # the candidate (also shared 1|2 and shipped 400|1|2)
python kt_x17.py read --jobs 4 && python kt_x17.py tables
```

## Key trial X22: a dedicated ear for the bass

`kt_x22.py` (Dec 5, 2026; result: flat, B0 1.5 points behind Apple on the keys shown, interval 3.4 behind to 0.2 ahead; the home note
73.2 to 74.1 percent over three trainings against 74.0 to 74.3 for the shipped recipe; the design, the candidate B0, the measures and what counts fixed at its top and committed
before any training). Beside the shipped input, the model is given a second spectrogram of the low register alone: a
65,536-sample window (1.5 s), so that neighbouring semitones are told apart down to 27.5 Hz, 24 bands to the octave
from 27.5 Hz to 214 Hz, read by its own small branch (time pooled, frequency never) that joins the main path at the
last layer. 37,170 numbers more (+15.8 percent) and one 65,536-point FFT a frame. Three trainings of it and three of
the unchanged shipped recipe. Results: `x22_bass_results.md`; per-clip sheets `x22_clips_*.tsv`. Data as for X10 and
X16; GTZAN in `$DECKIE_KT_DATA/gtzan` from `x9_fetch.sh`.

```bash
python kt_x10.py fetch --jobs 12 && python kt_fetch.py tests && bash x9_fetch.sh $DECKIE_KT_DATA gtzan
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x22.py feats --jobs 4
python kt_x22.py train bass 400 --threads 1               # the candidate (also: bass 1|2, shipped 400|1|2); resumes if stopped
python kt_x22.py read --jobs 4 && python kt_x22.py cost && python kt_x22.py tables

## Key trial X21: telling the key model where the bars are

`kt_x21.py` (Dec 5, 2026; the plan fixed at its top before any model was trained). The beat reader that ships (Beat
This! final0 and `fit_grid`, which `GridFit.swift` ports) gives each clip a 4/4 bar grid where the engine would keep
one (confidence at least 0.5); the place in the bar enters the shipped model as four more input planes beside the
spectrogram (zero where there is no grid), in training and test alike; everything else is the shipped recipe. Three
trainings of it and three of the unchanged shipped recipe. Result: flat. The candidate is 2.3 points behind Apple
pooled over MTG, GiantSteps Key and GTZAN (interval 4.3 to 0.4 behind); the three bar trainings (1.2 to 2.3 behind)
lie inside the range of the three shipped-recipe ones (1.4 to 3.0 behind); the home note right over every clip is
73.9 to 74.9 percent against 74.0 to 74.2 (Apple 77.4), and the same small gain shows on clips without a grid.
Results: `x21_bars_results.md`; per-clip sheets `x21_clips_*.tsv`. Needs the Beat This! model
(`core/Tools/fetch-models.sh --beat-this`) and the `beat_this` package.

```bash
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x16.py feats --jobs 4 && python kt_x21.py grids --jobs 4
python kt_x21.py train bars 400 --threads 1              # the candidate (also: bars 1|2, shipped 400|1|2)
python kt_x21.py read --jobs 4 && python kt_x21.py tables
```

## Key trial X24: the home note from music nobody labelled (Dec 5 and 6, 2026)

`kt_x24.py` (the plan, the one candidate U0 and the measures fixed at its top before any pretraining or training).
The model's layers are first taught on open unlabelled music (the Free Music Archive's open clips and key trial X20's
training batch of open songs) by S-KEY's scale and home terms, rebuilt from the papers in a teacher-student form
started from a plain seven-note template; then the shipped recipe (`kt_x4.py cnn mix`) runs unchanged. Three
trainings of it and three of the shipped recipe. Results: `x24_unlabelled_results.md`; per-clip sheets
`x24_clips_*.tsv`. Data as for X4 and X9 (GTZAN linked in as `$DECKIE_KT_DATA/gtzan`); X20's songs fetched by
`kt_x20.py` into `$DECKIE_KT_DATA/x20` (one stream per host is enough: split `x20_train.tsv` by source).

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py wtc && python kt_fetch.py fma
python kt_x20.py survey $DECKIE_KT_DATA/x20 && python kt_x20.py fetch $DECKIE_KT_DATA/x20 x20_train.tsv --n 0 --with-checks 0
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x24.py feats --jobs 4 && python kt_x24.py pool --jobs 4
python kt_x24.py pretrain 0 --threads 1                  # and 1, 2 (about six hours each; resumes where it stopped)
python kt_x24.py check 0                                 # and 1, 2: did the pretraining learn anything (no test clip)
python kt_x24.py train shipped 400 --threads 1           # and 1, 2: the shipped recipe (R0, R1, R2)
python kt_x24.py train pre 400 --threads 1               # and 1, 2: the same from pretraining 0, 1, 2 (U0, U1, U2)
python kt_x24.py read --jobs 4 && python kt_x24.py tables
```

## Key trial X31: learning the key without labels, as published (Dec 5, 2026)

`kt_x31.py` (the plan, the one candidate and the measures fixed at its top before any training ran). STONE and S-KEY
rebuilt from the papers: a model whose answer turns by exactly one place when its input turns by a semitone
(`selftest`), taught with no labels on every open recording fetched (the Free Music Archive's open clips and key
trial X20's pool), put in order by two made recordings (U), then trained by the shipped recipe (UL, the candidate),
beside the shipped recipe trained here (R). Results: `x31_as_published_results.md`; per-clip sheets
`x31_clips_*.tsv`. Data as for X4, X9 and X20 (`kt_x20.py survey` and `lists` into `$DECKIE_KT_DATA/x20`; GTZAN linked
in as `$DECKIE_KT_DATA/gtzan`); `pip install mir_eval` for the published weighted score.

```bash
python kt_x31.py selftest
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x16.py feats --jobs 4
python kt_x31.py pool --jobs 6                           # fetches X20's pool once, keeps spectrograms only (hours)
python kt_x31.py pretrain 0 --threads 1                  # and 1, 2: the no-label stage (resumes)
python kt_x31.py check 0                                 # and 1, 2: the check, then the calibration
python kt_x31.py train UL 0 --threads 1                  # and 1, 2; also train R 0|1|2
python kt_x31.py read --jobs 4 && python kt_x31.py cost && python kt_x31.py tables
```

## Key trial X32: the control X31 lacked (Dec 6, 2026)

`kt_x32.py` (the runs, the candidate C0, the measures and the rule fixed at its top and committed before any training).
X31's small model (`ChromaNet`, 61,550 numbers) trained by the shipped recipe from random numbers, with no no-label
stage (C0, C1, C2; the seeds of X31's UL and R runs), to tell whether X31's gain came from the model or from its
no-label start. The shipped recipe's R0 is trained again here first and matched against X31's by hash and per-clip
answers; when it matches, R and UL are read from X31's sheets. It did not match (the published file reads
identically, the training arithmetic differs), so all nine runs were trained here, with the no-label pool rebuilt
from today's catalogues (11,152 recordings against X31's 11,407). Result: mixed by the rule, no gain in substance.
On the exact key over every clip, C is 61.8 to 63.3 percent, R 62.0 to 64.1 and UL 62.3 to 63.7 (Apple 67.8). Against
Apple, C is 3.4 to 0.8 points behind and R 3.0 to 0.9 behind. X31's UL gain does not hold when remade in one place.
The small model should not replace the shipped one. Results: `x32_control_results.md`; per-clip sheets
`x32_clips_*.tsv`. Data as for X4, X9, X16 and X31 (X20's pool, for the no-label stage); GTZAN in
`$DECKIE_KT_DATA/gtzan` from `x9_fetch.sh`; the published file in `$DECKIE_KT_CACHE`.

```bash
python kt_fetch.py tests && python kt_fetch.py lists && python kt_fetch.py fsl && python kt_fetch.py fmak && python kt_fetch.py wtc && python kt_fetch.py fma
bash x9_fetch.sh $DECKIE_KT_DATA gtzan && bash ../../core/Tools/fetch-key-model.sh --into $DECKIE_KT_CACHE
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x16.py feats --jobs 4
python kt_x20.py survey $DECKIE_KT_DATA/x20 && python kt_x20.py lists $DECKIE_KT_DATA/x20 && git checkout x20_test.tsv x20_train.tsv
python kt_x31.py pool --jobs 4 && python kt_x31.py pretrain 0 --threads 1   # and 1, 2; then check 0, 1, 2 (only because R0 did not match)
python kt_x32.py train R 0 --threads 1                   # and R 1|2, C 0|1|2, UL 0|1|2 (2.3 to 3.2 hours each on one thread; resumes)
python kt_x32.py read --jobs 4 && python kt_x32.py match && python kt_x32.py tables
```

## Key trial X33: why the home note stays flat (Dec 6, 2026)

Diagnosis only: nothing trained. `kt_x33.py` reads the per-clip sheets of key trials X7 to X31 (87 trained readers),
and, by path, the two label spreadsheets (MTG's `Beatport-EDM-Key-Dataset.xlsx`, Zenodo 1101082; `GiantSteps+.xlsx`,
Zenodo 1095691). Results: `x33_diagnosis.md`. In short: the 87 readers share 88 percent of their home-note mistakes
and all miss the same 340 clips, about half of which look like label problems. GiantSteps Key's labels agree with a
second expert annotation on 77.8 percent of clips. The estimated ceiling for an honest reader is about 88 pooled (no
lower than about 78). The learning curve gives about a point for ten times the human labels. No open club or pop key
labels exist, so stage 2 trained nothing.

```bash
python3 kt_x33.py diagnose                                                   # -> tables, x33_clips.tsv
python3 kt_x33.py labels <folder>/Beatport-EDM-Key-Dataset.xlsx <folder>/GiantSteps+.xlsx
python3 kt_x33.py curve
```

## Key trial X34: more than 80 percent (Dec 6, 2026)

`kt_x34.py` (the question, what was known beforehand, the three measures and the candidate fixed at its top and
committed before any training). Evaluation only; no model file was made public and none is committed. The candidate:
key trial X10's student recipe trained four times; those four together, at twelve shifts, label the open recordings a
second time; four second-round students are read together, each once (E2). Results: `x34_eighty_results.md`; per-clip
sheets `x34_clips_*.tsv` (E2's probabilities).

```bash
python kt_x10.py fetch --jobs 8 && python kt_fetch.py tests && bash x9_fetch.sh $DECKIE_KT_DATA gtzan
python kt_ship.py feats --jobs 4 && python kt_x4.py feats --jobs 4 && python kt_x10.py feats --jobs 4
python kt_extract.py --sets mtg --jobs 4 && python kt_x7.py gtzan
python kt_x10.py teacher --jobs 4                        # the published model reads the open recordings
python kt_x34.py train 1 400 --threads 1                 # and 1, 2, 3 (about 2.5 hours each, one core)
python kt_x34.py teacher 2 --jobs 4                      # the four together read the open recordings
python kt_x34.py train 2 400 --threads 1                 # and 1, 2, 3
python kt_x34.py read --jobs 4 && python kt_x34.py tables
```

**The verdict, by the measures fixed beforehand.**

| measure | the bar | published file | E2 | Apple | verdict |
|---|---|---:|---:|---:|---|
| M1: every clip, exact, pooled MTG, GiantSteps Key and GTZAN, original labels | above 80.0 | 63.3 | 65.2 | 67.8 | **not met** |
| M2: every clip, exact, GiantSteps+ (468 single-key clips, checked labels) | above 80.0; "clearly" if the interval's low end is above 80.0 | 79.9 | 80.6 (76.7 to 83.9) | 86.5 | **met by the number, not clearly** |
| M3: keys shown (top probability at least 0.5) that are right, pooled | above 80.0 | 72.8 on 74.4 % | 73.3 on 77.6 % | | **not met** |

- E2 is better than the published file on every clip, pooled: +1.9 points (95 % interval +0.8 to +3.0). It is still
  behind Apple: -2.6 (-4.4 to -0.9). One second-round student alone (D0, the one-file form) is at 64.2.
- E2 can show a key on 56.8 percent of the pooled clips with 80 percent of them right (the published file: 48.9).
- With the set's own share of minor estimated from E2's answers (designed after a look, so a lead, not a result): 66.2
  pooled, 82.9 on GiantSteps+ (79.2 to 86.0).
- Where the labels are surest (the 390 GiantSteps clips on which both labellings agree), E2 is right on 82.1 percent,
  Apple on 89.2.
- Apple's 86.5 on GiantSteps+ counts the one clip Apple did not read as wrong; on the 467 it read, 86.7.
- This trial was numbered X32 where it was run, at the same time as the control above; it is X34 here. The gain
  over the published file comes with four files read together, four times the reading work on a device. Key trial
  X32 found single trainings of one recipe 2 points apart on this measure, so D0's 64.2 is inside that spread.
- The pooled column counts 2,711 clips, two more than the plan's 2,709: the two clips Apple did not read are kept for
  Deckie's own score and left out of the comparison with Apple. The path to GTZAN's features was fixed after the plan.

**What it means.** M1 was expected not to pass and did not: no reader measured here or published reaches 80 percent
on these labels, the two labellings of the GiantSteps recordings agree with each other on only 83.5 percent, and
Apple and Deckie name the same key against the label on 14.5 percent of clips. The best reader of the earlier trials is at 65.4 pooled, all 71 of
their trained readers voting together at 64.7, and E2 at 65.2. What is left is labelled songs of the kinds people play (key trial X20), not another
model.

## Key trial X35: a library's own share of minor (Dec 6, 2026)

`kt_x35.py` (the plan, the songs, the rule and the verdict's wording fixed at its top and committed before any song
was read). Evaluation only; nothing trained, nothing that ships changed. X34 reported, marked as designed after a
look, that estimating a set's share of minor from the reader's own answers lifted its scores on MTG, GiantSteps Key and GiantSteps+ (and lowered GTZAN's). This
trial tests that on songs nothing here had read: FMAK's labelled songs that are not shippable and share no artist
with anything a reader learned from (4,675 listed; 15 not decoded, one too short; 4,659 read, whole songs, 48.6
percent labelled minor). Their recordings are non-commercial, share-alike or no-derivatives: read for this
evaluation, the audio deleted once its spectrogram is made. Each style with at least 100 songs is one library.
Results: `x35_library_share_results.md`; per-song sheet `x35_clips_fmak.tsv`. It needs X34's trained files and
`x34_read.npz` in `$DECKIE_KT_CACHE`.

```bash
python kt_fetch.py lists                                 # the archive's table and FMAK's labels
python kt_x35.py fetch --jobs 12                         # each song fetched, turned into a spectrogram, deleted (about 50 minutes)
python kt_x35.py read --jobs 4 && python kt_x35.py tables
```

**The verdict, by the plan: harmful; the lead is dropped.**

| reader | exact, no rule | exact, with the rule | with minus without (95 %) | verdict |
|---|---:|---:|---|---|
| S, the published file, on the eight style libraries (4,219 songs; the primary) | 62.5 | 61.6 | -0.9 (-1.6 to -0.3) | **harmful** |
| E2, X34's four together, on the same | 63.5 | 62.9 | -0.5 (-1.1 to +0.0) | not shown |

- The estimate overshoots. Pop is 37.0 percent minor by its labels and the rule estimates 21.7 (S) and 25.2 (E2);
  pop loses 4.4 and 4.1 points. Electronic, the one style like the sets the lead was seen on, gains 0.3 (S).
- Smaller libraries are no better: cut into libraries of 20, 50 and 200 songs, S loses 1.4, 0.8 and 1.0 points.
- X34's gains on GiantSteps Key and GiantSteps+ were the rule fitting sets that are mostly minor; it was a lead
  found after a look and it does not hold.

**Also measured, for the first time on these styles** (rock, electronic, pop, folk and others, half major). The
exact key on all 4,659 songs: S 63.0 percent (61.6 to 64.4), E2 64.0 (62.6 to 65.4); E2 minus S +1.0 (+0.3 to +1.7;
this difference was computed after the plan). The home note is right on 66.2 (S) and 67.3 (E2), against 74 to 75 on
MTG, GiantSteps Key and GTZAN pooled: on these styles the home note, not the mode, is where the reader fails.

## Key trial X36: the dance-only lean on fresh songs, and Deckie against Apple (Dec 6 and 7, 2026)

`kt_x36.py` (the plan, the club share, the measures and the verdict's wording fixed at its top and committed before
any song was sorted or read by Apple). Evaluation only; nothing trained, nothing that ships changed. It scores key
trial X29's candidate B, the shipped file with the "dance only" lean (club-sorted songs read as mostly minor), on
F, X35's 4,659 fresh FMAK songs, and reads Apple's key on the same songs for the first time. X29's club share, 78.3
percent, was counted on FMAK, and 231 of its 253 club-genre songs are in F; outside F there are only 22, fewer than
X25's written minimum of 100, so the deciding share is X25's written fallback, 65.6. Per song: fetched, sorted by
the published YAMNet as X25 sorts, read by Apple through `tools/mubench` in the iOS simulator, and deleted; the
readers' probabilities come from X35's sheet. The run went through F in a seeded random order and stopped at its
12-hour cap with 3,980 songs done, 3,974 scored. Results: `x36_dance_fresh_results.md`; per-song sheet
`x36_clips_fmak.tsv` (id, label, style, sort, the two group scores, Apple's key).

```bash
python kt_x36.py plan-share <tracks.csv> <genres.csv> <fma_keys_metadata.csv>   # the club share outside F (no label of F read)
python kt_x36.py fetch --sim <simulator> --hours 12      # per song: fetch, sort, Apple, delete (needs DECKIE_X36_DIR, YAMNET_DIR, MUBench installed)
python kt_x36.py tables                                  # -> x36_dance_fresh_results.md, x36_clips_fmak.tsv
```

**The verdict, by the plan: not shown.** The shipped file with the rule and the 65.6 share against itself with no
rule, exact key on every scored song: +0.1 points (-0.1 to +0.2).

| on 3,974 scored songs (a random sample of F) | no rule | rule, 65.6 (deciding) | rule, 78.3 (counted partly on these songs' labels) |
|---|---:|---:|---:|
| S, the published file | 63.0 | 63.1 | 63.1 |
| E2, X34's four together (not deciding) | 64.1 | 64.2 | 64.1 |
| Apple | 67.0 | | |

- Only 8.3 percent of the songs are sorted club (78.0 percent of them labelled minor); the lean changes S's
  right-or-wrong on 4 songs. Most of F (58 percent) is sorted unclear.
- Apple is ahead on these songs: on every song by 3.9 points over S (-5.1 to -2.8) and 2.9 over E2; on the keys S
  shows, by 1.9 (S 71.5, Apple 73.3; -2.9 to -0.8). The lean does not change that.

## Songs added to the owner's library on Dec 10, 2026: a first look (Dec 13, 2026)

`kt_own_added.py` (a sibling of key trial X30 that imports its functions unchanged; the plan at its top committed
before any of these songs was matched or read). Evaluation only and private: nothing trained or tuned, no rule
changed after a number was seen, every per-song file in X30's private folder. The songs are in no crate file, so
artist and title come from the file name and are matched to X30's lists by X30's strict rules; songs X30 already
scored are left out. The shipped file and Apple (through `tools/mubench` in the simulator) read each whole file in
place. Results: `own_added_results.md`.

```bash
python kt_own_added.py selftest     # made-up names and numbers
python kt_own_added.py run          # match, deckie, style, apple, tables (needs the private config and the drive)
```

**No verdict by the plan: too few songs.** Of 242 files, 25 were scored, 21 with a full key (11 KeyFinder, 1 from
an open list, 9 Hooktheory only); 28 strict matches were left out as already in X30.

| exact key, 21 full-key songs | every song | the 17 songs the shipped file shows a key |
|---|---:|---:|
| the shipped file, as shipped | 57.1 | 52.9 |
| Apple | 61.9 | 64.7 |

- The shipped file minus Apple: -4.8 points on every song (-23.8 to +14.3); without the Hooktheory-only songs (12)
  -8.3 (-25.0 to 0.0), and on the KeyFinder songs alone (11) -9.1 (-27.3 to 0.0). One to three songs separate the
  readers in every slice.
- Home note right on every full-key song: the shipped file 71.4, Apple 76.2.

## Key trial X37: made songs that sound like songs (Dec 9 and 10, 2026)

`kt_x37.py` (the plan, the rule of home, the measure and the verdict's wording fixed at its top and committed before
any training) and `kt_x37_made.py` (the generator). Nothing that ships changed. The earlier made-music trials used
short simple loops whose home chord always came first. This one makes whole dance tracks of 32 to 64 bars (drums,
bass, chords, a tune, sections, a mix) in families of two: the same seven notes, tempo, sounds and arrangement,
with a different home. The home is known because the song is built on it: the bass and the tune rest on it, and in
30 percent of songs the loop does not open on it. 700 families (1,400 songs) go into training, six made songs in
each batch of 32 beside 10 human-labelled and 16 teacher-labelled recordings; everything else is X34's round-1
recipe, whose four students are the control. Results: `x37_made_songs_results.md`.

```bash
python kt_x37_made.py make --families 700 --held 100 --jobs 4   # 700 training families and 100 held out
python kt_x37.py train <400|1|2|3> --threads 1          # resumes from its checkpoint if the machine restarts
python kt_x37.py read --jobs 4
python kt_x37.py tables                                 # -> x37_made_songs_results.md
```

**The verdict, by the plan: not shown.** Home note right, pooled over the 2,711 test clips, the four made-group
models together against the four controls together: -0.1 points (-0.8 to +0.6).

| | control, four together | made songs, four together | difference |
|---|---:|---:|---|
| home note, pooled 2,711 (the measure) | 74.8 | 74.7 | -0.1 (-0.8 to +0.6) |
| exact key, pooled 2,711 | 64.6 | 64.8 | +0.3 (-0.6 to +1.1) |
| home note, 4,659 fresh songs | 67.2 | 67.5 | +0.2 (-0.3 to +0.8) |
| home note, the 1,232 electronic among them | 68.0 | 68.7 | +0.6 (-0.5 to +1.8) |
| home note, 200 held-out made songs (not a test of Deckie) | 69.5 | 79.5 | |

- The model did learn the made songs: on held-out families it finds the home in 79.5 percent against the control's
  69.5, and in dorian songs 87.5 against 59.4. That skill did not carry to real recordings.
- No set moved by more than a point either way; MTG fell by 1.0 (-2.0 to -0.1) and GTZAN rose by 1.0 (-0.4 to
  +2.4), which is what four comparisons of this size give by chance.
- The trainer was changed after the plan was committed so that a training survives a restart of the machine (the
  first run was lost to one at pass 28 to 32). The check: seeds 1, 2 and 3 repeat the first run's first validation
  figure exactly; seed 400 does not repeat between runs, by X10's design.

## Key trial X38: one producer's tracks with stated keys (Dec 10, 2026)

`kt_x38.py` (the plan, the measure and the verdict's wording fixed at its top and committed before any training)
and `x38_tracks.tsv` (every track: its page, stated key, licence and genre). Nothing that ships changed. 265 tracks
by one producer on the Free Music Archive, 262 CC BY 4.0 and 3 CC0, each page stating its key; newer than every
collection the trials use, so no reader has heard them. Part 1 scores the readers on them. Part 2 adds them to the
941 human-labelled training recordings (1,206) in X34's round-1 recipe and asks whether other music is read better.
Results: `x38_producer_results.md`.

```bash
python kt_x38.py train <400|1|2|3> --threads 1          # resumes from its checkpoint if the machine restarts
python kt_x38.py read --jobs 4                          # after kt_x37.py read
python kt_x38.py tables                                 # -> x38_producer_results.md
```

**Part 1, the tracks as a test.** The published reader finds the stated key on 71.3 percent of the 265 (65.6 to
76.4) and the home note on 78.9; on the 76 electronic tracks 64.5 and 73.7. Half the tracks are labelled minor.

**Part 2, the verdict by the plan: helps.** Home note right, pooled over the 2,711 test clips, the four models
trained with the tracks together against the four controls together: +0.8 points (+0.2 to +1.4).

| | control, four together | with the tracks, four together | difference |
|---|---:|---:|---|
| home note, pooled 2,711 (the measure) | 74.8 | 75.6 | +0.8 (+0.2 to +1.4) |
| exact key, pooled 2,711 | 64.6 | 65.0 | +0.4 (-0.3 to +1.2) |
| home note, MTG 1,270 | 76.5 | 76.5 | 0.0 (-0.9 to +0.8) |
| home note, GiantSteps Key 604 | 69.4 | 70.2 | +0.8 (-0.3 to +2.2) |
| home note, GTZAN 837 | 76.2 | 78.3 | +2.0 (+1.0 to +3.2) |
| home note, 4,659 fresh songs | 67.2 | 67.0 | -0.2 (-0.7 to +0.3) |
| home note, the 1,232 electronic among them | 68.0 | 68.1 | +0.1 (-0.9 to +1.1) |

- The gain is GTZAN's: 2.0 points there, nothing on MTG, and nothing on the fresh songs, the largest and newest
  set. The tracks are mostly hip-hop, rock, pop and country, which is GTZAN's kind of music.
- The exact key does not move by an amount this test can see, on any set.
- These tracks may train a shipped model, with attribution; 265 more of this kind is worth under a point.
- The trainings were interrupted by a restart of the machine at passes 84 to 88 of 120 and resumed from their
  checkpoints.

## Key trial X39: a double dose of made songs (Dec 10, 2026)

`kt_x39.py` (the plan fixed at its top and committed before any training). Nothing that ships changed. X37's
recipe with twelve made songs in each batch of 32 in place of six (10 human-labelled, 12 made, 10
teacher-labelled), judged where the made songs belong: the home note on 1,836 dance clips (GiantSteps Key's 604
and F's 1,232 electronic songs; MTG, which is club music too, was left out of this grouping by mistake). Results:
`x39_double_dose_results.md`.

```bash
python kt_x39.py train <400|1|2|3> --threads 1 && python kt_x39.py read --jobs 4 && python kt_x39.py tables
```

**The verdict, by the plan: not shown.** The double dose against the control: +0.6 points (-0.5 to +1.7); six
made songs a batch gave +0.5 (-0.3 to +1.4). Twice the made songs did no more than the first dose, and on the
clips outside the grouping the double dose is 0.5 lower (-1.1 to +0.1).

## Key trial X40: songs put together from recorded parts (Dec 10 and 11, 2026)

`kt_x40.py`, `kt_x40_parts.py` (the plan fixed at the top of `kt_x40.py` and committed before any training; the
trial waited behind X41 to X49 and was trained last). Nothing that ships changed. X37's made songs were
synthesised and did not help; the gap might have been the sound. Here 2,800 training songs are built from
recorded parts: 1,400 of X37's made songs replayed by recorded instruments over a recorded drum loop, and 1,400
mixes of key-named loops moved to a new home. Six of them take six teacher-labelled places in each batch of
X34's round-1 recipe; four seeds read together (ER), against the control (EC) and X37's four (EM). The measure
is X39's, fixed before X45 set the owner's: the home note on the 1,836 dance clips. Results:
`x40_recorded_parts_results.md`.

```bash
python kt_x40_parts.py make --n 1400 --jobs 2           # the 2,800 songs -> cache
python kt_x40.py train <400|1|2|3> --threads 1          # about 3 hours each on one core
python kt_x40.py read --jobs 4 && python kt_x40.py tables   # -> x40_recorded_parts_results.md
```

**The verdict, by the plan: not shown.** Home note right on the 1,836 dance clips, recorded parts against the
control: +0.5 points (-0.3 to +1.4).

| | control | synthesised made songs (X37) | recorded parts | parts minus control |
|---|---:|---:|---:|---|
| home note, 1,836 dance clips (the measure) | 68.5 | 69.0 | 69.0 | +0.5 (-0.3 to +1.4) |
| exact key, 1,836 dance clips | 64.7 | 65.6 | 64.9 | +0.3 (-0.6 to +1.1) |
| exact key, GiantSteps Key 604 | 62.7 | 63.7 | 62.9 | +0.2 (-1.5 to +1.7) |
| exact key, F electronic 1,232 | 65.6 | 66.5 | 65.9 | +0.3 (-0.8 to +1.4) |
| exact key, GiantSteps+ 468 | 79.7 | 80.3 | 79.1 | -0.6 (-2.6 to +1.3) |
| exact key, MTG, GTZAN and the rest of F, 5,534 | 64.1 | 64.2 | 64.3 | +0.2 (-0.3 to +0.7) |

- The sound was not the gap. Recorded parts and synthesised parts land on the same number (parts minus made
  songs, home note: -0.1, -0.8 to +0.7).
- By the plan's own "what follows": open recorded parts, used this way, do not move the key, and a licensed pool
  of key-named parts would have to be argued on other grounds.
- Major or minor falls on GiantSteps+ (-1.9, -3.6 to -0.2), one row among many that decide nothing. The
  producer's 76 tracks are too few to read.

## Key trial X41: a model that has only ever heard notes (Dec 10, 2026)

`kt_x41.py` (the plan, the join and the measure fixed at its top and committed before any training). Nothing that
ships changed. A model of the key model's shape is taught which of the twelve notes are sounding in four seconds
of recorded instrument notes (NSynth's validation and test parts, CC BY 4.0: 13,229 notes of 53 instruments, ten
instruments held out), one to four at once, half over an open drum loop; no scale, chord or key chooses the notes.
It hears a song four seconds at a time; the average is how much of each note the song holds. The key is read from
that by textbook profiles (T) or by 26 numbers learned on the 941 training recordings (H), and H is joined to the
key models (EC, X34's four round-1 students) as a second opinion whose weight is chosen on the 188 validation
recordings. Added after the plan and before any result: the same model taught on single notes only.

```bash
python kt_x41.py pool --jobs 2 && python kt_x41.py train && python kt_x41.py read --jobs 2 && python kt_x41.py tables
python kt_x41.py pool --single && python kt_x41.py train --single && python kt_x41.py read --single && python kt_x41.py tables --single
```

**The verdict, by the plan: not shown.** The weight chosen on validation is zero for both note models (any weight
above zero lowers the validation recordings), so the joined reader is EC.

| home note right, 1,836 dance clips | stacks of notes (the plan) | single notes (the control) |
|---|---:|---:|
| the note model on held-out instruments, F1 | 90.7 | 98.1 |
| T, textbook profiles, alone | 63.3 | 55.8 |
| H, 26 learned numbers, alone | 64.7 | 58.9 |
| EC, the key models | 68.5 | 68.5 |
| EC with the note model | 68.5 | 68.5 |

- A model that never heard a song is within four points of the key models on dance music.
- Single notes teach the easier task better and the useful one worse: six points lower on real songs.
- Key trial X42 takes this further: a larger kit, notes laid out as in a track, and the lowest note.

## Key trial X42: the note model with a DJ's kit, taught three ways (Dec 10, 2026)

`kt_x42.py` (the plan fixed at its top and committed before any model of the trial was trained; the three repeats
were added after the first results and are marked so). Nothing that ships changed. X41's note model with three
changes: a kit of 598 instruments of the kind a dance record is made from (NSynth's training part, CC BY 4.0:
63,828 notes; 90 instruments held out), a second answer from the model (which note is the lowest sounding), and
three ways of laying the notes out: one note alone (the control), one to four random notes at once (X41's way),
and a moment of a track (a bass on a chord's root, the chord in the middle, sometimes a lead above and a drum
loop). None of the three is ever given a key. The join and the measure are X41's.

```bash
python kt_x42.py kit < nsynth-train.jsonwav.tar.gz && python kt_x42.py census
python kt_x42.py pool <1|k|2> && python kt_x42.py train <1|k|2> [--seed n] && python kt_x42.py read <1|k|2> [--seed n]
python kt_x42.py tables                                 # -> x42_kit_results.md and one file per note model
```

**The verdicts, by the plan: one helps of three, and it did not repeat.** The plan reads one helps among three as
a lead to confirm; the three repeats of the arranged model are that check.

| home note right, 1,836 dance clips | single | stacks | arranged | arranged again, seeds 1, 2, 3 |
|---|---:|---:|---:|---|
| the note model on held-out instruments, F1 | 98.6 | 90.2 | 96.7 | 96.8, 96.8, 96.6 |
| H, the learned numbers, alone | 58.9 | 66.4 | 67.3 | 66.8, 66.9, 66.7 |
| EC, the key models | 68.5 | 68.5 | 68.5 | 68.5 |
| EC with the note model, minus EC | +0.2 | 0.0 | +0.7 | +0.5, +0.3, +0.2 |
| its 95 percent interval | -0.5 to +0.8 | weight zero | +0.1 to +1.3 | -0.3 to +1.4, -0.5 to +1.1, -0.4 to +0.8 |

- A model that has only heard arranged notes, never a song or a key, finds a dance song's home note on 67
  percent of clips; the key models, trained on songs with keys, on 68.5. On GiantSteps+ it is level with them
  (83.8 against 83.3).
- The order is the plan's: arranged above stacks above single, alone. The larger kit lifts the stacks model from
  64.7 (X41) to 66.4; arranging the notes adds about half a point more; single notes alone are far behind.
- As a second opinion the arranged model is above zero in all four trainings and clears the bar in one; the
  four average +0.4. It puts 17 to 33 of EC's 579 wrong homes right and 10 to 26 right ones wrong.
- The exact key does not move (+0.3, -0.3 to +1.0, in the first training).

## Key trial X43: the key model started from a model that knows notes (Dec 10, 2026)

`kt_x43.py` (the plan, the measure and what follows fixed at its top and committed before any training). Nothing
that ships changed. X34's round-1 recipe with one change: every layer but the last starts from one of X42's four
arranged note models in place of random numbers. Four trainings against the four controls, each group read
together. Results: `x43_notes_first_results.md`.

```bash
python kt_x43.py train <400|1|2|3> --threads 1          # after kt_x42.py train 2 [--seed n]
python kt_x43.py read --jobs 4 && python kt_x43.py tables   # -> x43_notes_first_results.md
```

**The verdict, by the plan: not shown.** Home note right on the 1,836 dance clips, notes first against the
control: +0.5 points (-0.3 to +1.4).

| | control, four together | notes first, four together | difference |
|---|---:|---:|---|
| home note, 1,836 dance clips (the measure) | 68.5 | 69.0 | +0.5 (-0.3 to +1.4) |
| exact key, 1,836 dance clips | 64.7 | 65.5 | +0.8 (-0.1 to +1.7) |
| major or minor, 1,836 dance clips | 80.5 | 81.4 | +0.9 (+0.1 to +1.7) |
| exact key, GiantSteps Key 604 | 62.7 | 65.1 | +2.3 (+0.8 to +4.0) |
| exact key, F electronic 1,232 | 65.6 | 65.7 | +0.1 (-1.1 to +1.2) |
| exact key, GiantSteps+ 468 | 79.7 | 82.3 | +2.6 (+0.9 to +4.5) |
| exact key, the 5,534 clips that are not dance | 64.1 | 64.1 | 0.0 (-0.5 to +0.5) |
| exact key, the producer's 76 electronic tracks | 67.1 | 64.5 | -2.6 (-7.9 to +2.6) |

- The rows under the measure decide nothing, and there are many of them. Read as a lead: GiantSteps Key and
  GiantSteps+ rise by two points or more in exact key, mostly through major or minor. They are the same 604
  recordings under two labellings, so that is one observation, not two. MTG's 1,270 clips, the other set of
  released club tracks and no clip shared with it, do not move (exact key +0.1, -1.2 to +1.3; computed after the
  tables), nor do the fresh electronic songs.
- "Not dance" in the table is misnamed: it holds MTG, which is club music. The dance measure of X39 to X43
  (GiantSteps Key and F's electronic songs) leaves MTG out.
- Nothing fell by an amount this test can see. The producer's 76 tracks are too few to read.
- Single models, home note on the dance clips: control 67.5 to 68.8, notes first 67.9 to 68.7.

## Key trial X44: notes, then arrangements, then music (Dec 10 and 11, 2026)

`kt_x44.py` (the plan fixed at its top and committed before any training). Nothing that ships changed. The first
of the four ideas of Dec 10. One model through three stages: every note recording there is (1,006 instruments,
single notes and stacks), then arranged moments and made songs, then X34's round-1 recipe on music with six
places of each batch given to note practice, so the notes are not forgotten. A second last layer answers which
notes sound; the reader that is scored is the key model alone. Four seeds, read together (EQ), against the
control (EC) and X43's four (EP). Results: `x44_three_stages_results.md`.

```bash
python kt_x44.py train <400|1|2|3> --threads 1          # three stages, about 4 hours each on one core
python kt_x44.py read --jobs 4 && python kt_x44.py tables   # -> x44_three_stages_results.md
```

**The verdict, by the plan: not shown.** Club tracks (MTG and GiantSteps Key, 1,874 clips), of the keys shown
the percent right, EQ against the control at as many keys: -0.3 points (-1.6 to +1.0).

| | control | X43, notes first | X44, three stages | X44 minus control |
|---|---:|---:|---:|---|
| club tracks, of the keys shown, right (the measure) | 72.2 | 72.4 | 71.8 | -0.3 (-1.6 to +1.0) |
| club tracks, the surest 70 percent, right | 74.3 | 74.0 | 75.1 | |
| club tracks, every clip, exact key | 63.1 | 63.9 | 63.7 | +0.6 (-0.6 to +1.9) |
| club tracks, every clip, home note | 74.2 | 74.4 | 74.5 | +0.4 (-0.6 to +1.4) |
| GiantSteps Key 604, exact key | 62.7 | 65.1 | 64.6 | +1.8 (+0.2 to +3.5) |
| MTG 1,270, exact key | 63.3 | 63.4 | 63.3 | 0.0 (-1.7 to +1.7) |
| GiantSteps+ 468, exact key | 79.7 | 82.3 | 82.5 | +2.8 (+0.9 to +4.7) |
| GTZAN 837, exact key | 67.9 | 68.5 | 69.8 | +1.9 (+0.1 to +3.7) |
| F electronic 1,232, exact key | 65.6 | 65.7 | 65.8 | +0.2 (-1.1 to +1.5) |
| the rest of F 3,427, exact key | 63.5 | 63.3 | 63.3 | -0.2 (-1.0 to +0.6) |

- The stages did what they were built to do. The note answers stood at F1 94 to 95 after the arrangements and
  93 to 94 at the end of the music stage, so the model kept its notes. After four passes of music the validation
  score was 61 to 65 percent, where a random start has 29. The end is the same as every other recipe's:
  validation exact 69.1 to 73.9 across the seeds, the control 69.7 to 72.9.
- Knowing notes is therefore not what the key models lack. X41 to X44 say the same thing four ways: a model can
  name the notes that sound and still not name the home note more often.
- The rows under the measure decide nothing. Read as a lead, X44 repeats X43's pattern (GiantSteps Key and
  GiantSteps+ up, the same recordings; MTG and the fresh songs flat) and adds GTZAN (+1.9). X44 and X43 do not
  differ anywhere (-0.2 exact on club tracks, -1.4 to +1.0).
- Apple on the same clips: 73.1 right on the clips the control shows, 74.3 on the clips X44 shows. Neither
  reader is ahead of Apple on club tracks under the original labels.

## Key trial X45: show a key only when two differently taught readers agree (Dec 10, 2026)

`kt_x45.py` (the plan fixed at its top and committed before any score). Nothing trained, nothing that ships
changed; every answer comes from the cache of X34, X37 and X42. The owner's measure from here on: of the keys
Deckie shows, the percent right, against Apple on the same clips, on club tracks (MTG's 1,270 and GiantSteps Key's
604 clips; X39 to X43's "dance" left MTG out). The rule tested: show the key models' key (EC, top probability at
least 0.5) only where X42's four arranged note models, read together (N), name the same home note; against EC
alone showing as many keys, its surest ones. Results: `x45_agreement_results.md`.

```bash
python kt_x45.py tables                                 # -> x45_agreement_results.md
```

**The verdict, by the plan: not shown.** Club tracks, of the keys shown the percent right, the gate against EC
alone at the same number of keys: +0.0 points (-1.1 to +1.1).

| club tracks, 1,874 clips | keys shown | of them right | Apple on the same clips |
|---|---:|---:|---:|
| EC, the shipped rule | 76.8 | 72.2 | 73.2 (EC -1.0, -3.2 to +1.2) |
| the gate (EC and N agree on the home note) | 70.7 | 74.0 | 74.8 (-0.8, -2.9 to +1.3) |
| EC alone, as many keys as the gate | 70.7 | 74.0 | |

- Agreement buys nothing that EC's own confidence does not already give: dropping EC's least sure keys does the
  same. The stricter gate (N names the same key) is worse than that, -1.4 (-2.9 to +0.0).
- The note models are the most different reader in these trials, and still mostly wrong where EC is. Of EC's
  wrong home notes on club tracks, N has 81.6 percent wrong too and names the very same wrong note on 67.1
  percent. Between EC and any other key model (computed after the tables: the published file, one control alone,
  X37's and X43's groups) those figures are 93 to 96 and 85 to 90. At least one of EC and N has the home note
  right on 78.9 percent of club clips, EC alone on 74.2; with another key model in N's place, 75 to 76.
- N read as four together finds the home note on 72.5 percent of club clips (EC 74.2), and on 84.4 against the
  checked GiantSteps+ labels (EC 83.3).
- Against Apple on the keys EC shows: level on MTG (+0.3, -2.6 to +3.2), behind on GiantSteps Key (-3.5, -6.6 to
  -0.4), behind on the fresh songs that are not electronic (-2.0, -3.2 to -0.8).

## Key trial X46: the stack of what helped (Dec 10 and 11, 2026)

`kt_x46.py` (the plan fixed at its top and committed before any training). Nothing that ships changed. The third
of the four ideas of Dec 10: every change that showed a lead, at once. The stack (EK): X34's round-2 teacher
(7,150 teacher-labelled recordings), each model started from one of X42's arranged note models (X43), the
producer's 265 tracks with stated keys in the human-labelled pool (X38), four seeds read together. EKN is EK with
X42's four note models joined at reading, their power chosen on the validation recordings (0.25). Results:
`x46_stack_results.md`.

```bash
python kt_x46.py train <400|1|2|3> --threads 1          # about 3 hours each on one core
python kt_x46.py read --jobs 4 && python kt_x46.py tables   # -> x46_stack_results.md
```

**The verdict, by the plan: not shown.** Club tracks (1,874 clips), of the keys shown the percent right, EKN
against the control at as many keys: -0.5 points (-1.6 to +0.6).

| club tracks, 1,874 clips | control | round 2 alone (E2) | the stack (EK) | the stack with note models (EKN) |
|---|---:|---:|---:|---:|
| of the keys shown, right (the measure) | 72.2 | 71.8 | 71.8 | 71.7 |
| minus the control | | -0.3 (-1.3 to +0.6) | -0.3 (-1.4 to +0.7) | -0.5 (-1.6 to +0.6) |
| the surest 70 percent, right | 74.3 | 73.8 | 74.0 | 74.1 |
| every clip, exact key | 63.1 | 63.9 | 63.5 | 62.2 |
| every clip, home note | 74.2 | 74.7 | 74.5 | 74.0 |

- **The leads do not add up.** The stack reads like round 2 alone: exact key on club tracks +0.4 against the
  control (-0.6 to +1.4), round 2 +0.7; GiantSteps Key +1.8 and +2.0. The note-model start and the producer's
  tracks add nothing to a round-2 model.
- **Joining the note models at reading costs exact key on club tracks** (-1.0, -2.1 to +0.1; MTG -1.6, -3.1 to
  -0.2), although the validation recordings asked for it (72.9 to 74.5 on 188 recordings, a difference of three
  recordings). Their one visible gain is outside the measure: the rest of F, of the keys shown +1.0 (+0.3 to
  +1.7), and GTZAN's home note +1.4 (+0.2 to +2.6).
- Apple on the same clips: 73.1 right where the control shows a key, 74.0 where EKN does.
- With X43, X44, X45, X47, X48 and X49 this closes the four ideas of Dec 10 and their follow-ups. None moves
  the keys Deckie shows on club tracks. The one gain found on the way is X48's lean fitted to club tracks
  (+1.9 on exact key), found after the first scores and not yet confirmed on unseen songs.

## Key trial X47: a second reader that never hears the bass (Dec 10, 2026)

`kt_x47.py` (the plan fixed at its top and committed before any training). The fourth of the four ideas of
Dec 10, proposed by an agent that read every result: the key models take the loudest low note for the home note
(X37: on made songs with the bass on the fifth, the home note right on 44 to 50 percent; X33), so teach a second
reader with everything under 200 Hz silent and read the two together. The control's recipe otherwise, four
trainings (EB), joined to the control's four (EC) as EC plus w times EB, w chosen on the validation recordings.
Results: `x47_no_bass_results.md`.

```bash
python kt_x47.py train 400 --threads 1                  # and 1, 2, 3 (about 2.5 hours each, one core)
python kt_x47.py read --jobs 4 && python kt_x47.py tables
```

**The verdict, by the plan: not shown.** The validation recordings chose w = 0, EC alone, so the joined reader
is EC and the difference on the measure is nothing.

| club tracks, 1,874 clips | EC | EB (no bass) |
|---|---:|---:|
| home note right | 74.2 | 72.5 |
| exact key right | 63.1 | 62.3 |
| surest 70 percent, exact key right | 74.3 | 72.2 |
| of EC's wrong home notes, EB wrong too | | 86.0 |
| ... and naming the very same wrong note | | 72.5 |
| at least one of the two has the home note | 77.8 | |

- The bass is not where the mistakes come from. A reader that cannot hear under 200 Hz is 1.7 points behind on
  the home note and wrong on the same clips, with the same wrong note on nearly three in four of them. The key
  models already read the key from the middle of the spectrum; the low end adds a little and misleads rarely.
- On X37's made songs with the bass on the fifth (18 songs), EB has the home note on 66.7 percent against EC's
  50.0: the effect the idea was built on is real there, and too rare in real club tracks to matter.
- As a picker between EC's two likeliest keys (X48), EB is right on 76.1 percent against EC's own 77.2.
- With the note models (X45), the made-song models, the notes-first models and the chord reader (X48), this is
  the fifth differently taught reader that shares EC's mistakes. At least one of two readers has the home note
  on 78 to 79 percent of club clips at best. What is wrong on the other fifth is not something a second reader
  of this spectrogram hears; the labels (X34: the two labellings of GiantSteps agree on 83.5 percent) and
  songs that leave the key open are the likelier reasons.

## Key trial X48: a picker between the two likeliest keys (Dec 10, 2026)

`kt_x48.py` (the plan fixed at its top and committed before any score; two sections were added after the first
scores and say so). On club tracks the key models (EC) have the right key first on 63.1 percent of clips and
among their two likeliest on 81.8, so a second reader that only chooses between those two could be worth up to
18.7 points. Every reader in the cache was scored as that picker, and one new reader was taught for it: the
chord reader, the key model's network taught on X42's arranged moments of recorded notes to say which chord is
sounding (on held-out instruments the chord right on 97.6 percent). A song's chords are read two ways: the time
spent on each chord (CT) and a small head over that time (CH). Results: `x48_pick_results.md`.

```bash
python kt_x48.py pool                                   # the chord of each arranged moment -> cache
python kt_x48.py train --threads 2                      # the chord reader, 6,000 steps
python kt_x48.py read --jobs 4                          # the chord reader over every set
python kt_x48.py tables                                 # -> x48_pick_results.md
```

**The verdict, by the plan: not shown.** Club tracks, the exact key on every clip, the chord decider against
the control decider: -0.7 points (-1.8 to +0.3).

Choosing between EC's two keys with nothing fitted (the 1,532 club clips with the right key among the two; EC's
own order is right on 77.2 percent of them, which is 63.1 percent of every clip):

| reader as the picker | right | against EC's own order |
|---|---:|---:|
| the published file (S) | 76.0 | -1.2 (-2.7 to +0.2) |
| X37's made-song models (EM) | 77.3 | +0.1 (-1.0 to +1.3) |
| X43's notes-first models (EP) | 78.0 | +0.8 (-0.4 to +1.9) |
| X39's double-dose models (ED) | 76.6 | -0.7 (-2.2 to +0.8) |
| X42's note models (N) | 72.8 | -4.4 (-6.5 to -2.3) |
| X47's bass-blind models (EB) | 76.1 | -1.1 (-2.8 to +0.5) |
| chord time (CT) | 64.6 | -12.7 (-15.3 to -10.1) |
| chord head (CH) | 75.5 | -1.7 (-4.0 to +0.5) |

- No reader picks better than EC's own order. Half of these pairs are major against minor on one home note, and
  there the question is mostly the lean: 78.9 percent are labelled minor, EC says minor on 76.0, the note models
  on 62.9, chord time on 43.3 and the chord head on 84.3. A reader gains or loses by how often it says minor,
  not by hearing the third better.
- The plan's decider fitted its lean on the validation recordings and the producer's tracks, which are half
  major, and lost 2.6 points to EC on club tracks. That was a flaw in the plan, so two deciders were added and
  are leads, not verdicts. With no lean at all, the chord decider is +1.6 on club tracks (+0.6 to +2.6) and
  +2.1 against the checked GiantSteps+ labels.
- With the club's own lean (every weight fitted on MTG to read GiantSteps Key, and the reverse), EC and the lean
  alone reach 65.0 percent, +1.9 over EC as it stands (+0.6 to +3.2), and the surest 70 percent are right on
  75.3 against 74.3. On top of that lean no reader adds anything: the chord reader -0.1 (-1.1 to +1.0), the
  rest -0.5 to 0.0 (the bass-blind models, scored when X47 was read, -0.3). The chord reader's +1.6 was the lean arriving by another door.
- What stands: a lean that is the style's own is worth about two points on club tracks (X25 and X35 said the
  same of a library's own share of minor), and Deckie needs a way to know the style. A picker between the top
  two has nothing left to pick with: each reader hears the same evidence as EC.

## Key trial X49: the bass alone, and everything but the bass (Dec 10 and 11, 2026)

`kt_x49.py` (the plan fixed at its top and committed before the look and before any training; what was added
later is marked in the file and in the results). Nothing that ships changed. The owner's question after X47: is
the bass not the home key's indicator, and could a reader that hears only the bass be a second picker? X47 had
silenced only what lies under 200 Hz of a spectrogram that hears nothing under 55 Hz. Here, two readers on the
control's recipe, two seeds each:

- **EL, bass only**: X22's low-register spectrogram (a 1.5-second window, 27.5 to 214 Hz), nothing else.
- **EH, no bass at all**: the shipped spectrogram with every band under 403 Hz silent.

Results: `x49_bass_look.md` (no training: the loudest and the most-held low note of each club clip) and
`x49_bass_results.md`.

```bash
python kt_x49.py feats --jobs 4                         # low-register spectrograms, 10,703 recordings -> cache
python kt_x49.py look                                   # -> x49_bass_look.md
python kt_x49.py train <bass|high> <400|1> --threads 1  # about 3 hours each on one core
python kt_x49.py read && python kt_x49.py tables        # -> x49_bass_results.md
```

**The verdict, by the plan: not shown, for either reader.** Club tracks (1,874 clips), of the keys shown the
percent right, the key models joined with the reader against the key models alone at as many keys: with the
bass reader +1.0 (-0.2 to +2.3); with the no-bass reader the validation recordings chose to leave it out.

| club tracks, 1,874 clips | key models (EC) | bass only (EL) | nothing under 403 Hz (EH) | EC with EL |
|---|---:|---:|---:|---:|
| home note right | 74.2 | 64.7 | 65.8 | 74.0 |
| exact key right | 63.1 | 53.3 | 57.7 | 64.7 |
| of EC's wrong home notes, the reader is right | | 19.8 | 13.4 | |
| of EC's wrong home notes, the reader names the same wrong note | | 48.6 | 64.7 | |
| EC or the reader right (home note) | | 79.3 | 77.6 | |
| the surest 70 percent, right | 74.3 | 60.8 | 67.8 | 75.0 |

- **The bass does carry the home note.** From 27.5 to 214 Hz alone, kick drum and all, a model names it on 64.7
  percent of club tracks, as often as a model that hears everything above 403 Hz. The look's loudest low note,
  with no training, is the home note on 43.1 percent.
- **Its mistakes are the most different of any reader tried.** Where the key models have the home note wrong,
  the bass reader names the same wrong note on 48.6 percent; X47's reader did on 72.5 and a second pair of key
  models does on 93.8. One of the two is right on 79.3 percent.
- **That difference is not shown to be usable.** Joined to the key models the home note does not rise (-0.2,
  -1.1 to +0.7). Exact key rises +1.5 (+0.4 to +2.6), and a check made after the tables says why: the bass
  reader calls 78.8 percent of club tracks minor, the key models 68.1, the labels 74.4, and joining moves the
  key models to 71.3. With the bass reader's major-or-minor evidence taken out of the join the gain is gone
  (exact 62.9), and beside X48's club lean the join is worse than the lean alone (-2.0, -3.3 to -0.8). So the
  gain is the style-specific lean found in X48 once more, not a second opinion on the home note.
- **Nor is it a gate** (added after the plan and the look; a lead). A key shown only where the bass reader names
  the same home note is right on 75.7 percent of 60.8 percent of clips; the key models' own surest 60.8 percent
  are right on 76.9 (-1.2, -3.0 to +0.5). The no-bass reader as gate: -2.5 (-3.9 to -1.3). The loudest low note
  as gate: -6.1 (-9.5 to -2.9). As a picker between the key models' two likeliest keys the loudest low note
  makes 95 answers wrong for 50 it makes right.
- What stays open: one model given both spectrograms at once, so that it can learn when to trust the bass. X22
  tried a dedicated low-register input and did not show a gain; nothing here says it would now.

## Key trial X50: a look at the answer sheet (Dec 11, 2026)

`kt_x50.py`. A count: nothing trained, no new reader, no verdict. GiantSteps Key (604 clips, labels as first
published) and GiantSteps+ (468 of the same recordings, labels checked by hand, clips with no single clear key
left out) are two answer sheets for one set of recordings. Results: `x50_labels_look.md`.

```bash
python kt_x50.py                                        # -> x50_labels_look.md
```

| GiantSteps Key | n | key models right, first sheet | checked sheet | Apple right, first sheet | checked sheet |
|---|---:|---:|---:|---:|---:|
| every clip | 604 | 62.7 | 79.9 | 71.4 | 86.5 |
| label kept by the checked sheet | 390 | 81.0 | 81.0 | 89.2 | 89.2 |
| label changed | 77 | 6.5 | 74.0 | 16.9 | 72.7 |
| left out of the checked sheet | 137 | 42.3 | | 51.1 | |

- **The first sheet cannot be read above about 80 percent by anyone.** A reader that named the checked key on
  every checked clip would score 83.5 percent on those clips by the first sheet, and the 137 left-out clips have
  no single clear key to be right about. "More than 80 percent of every clip" on club tracks, by the labels X37
  to X49 are scored on, sits at or above what the sheet allows.
- **Most of what the first sheet calls Deckie's confident mistakes are not.** Among the surest 70 percent of
  clips (423), 98 are wrong by the first sheet: on 44 the checked sheet names Deckie's key, on 18 it still says
  wrong, 36 are left out. On the checked clips among them Deckie is right on 93.9 percent. Counting the left-out
  clips as all wrong, by their first label, or as all right gives 77.1, 86.5 and 95.0 percent.
- **Apple's lead is real and is on the clean labels**: 89.2 against 81.0 where the two sheets agree. On the keys
  Deckie shows the gap is small (88.6 against Apple's 90.3 by the checked sheet, X44's table); the lead is
  mostly among the clips Deckie declines to name.
- MTG's 1,270 clips have one sheet only, of the same kind as GiantSteps Key's first. Nothing here measures it;
  the same reader scores the same there (63.3), which is what a sheet of the same quality would give.

## Key trial X51: is the key model short of labelled music? (Dec 11, 2026)

`kt_x51.py` (the plan fixed at its top and committed before any training). Nothing that ships changed. X37 to X49
changed what the model learns from, how it starts and how it is read, and all end where the control ends. A
model that is short of labelled music gets worse when half of it is taken away. X34's round-1 recipe, steps and
batch unchanged, with a seeded random half of one pool removed; seeds 400 and 1 read together, against the
control's same two seeds (EC2). Results: `x51_half_results.md`.

```bash
python kt_x51.py train <human|teacher> <400|1> --threads 1   # about 3 hours each on one core
python kt_x51.py read --jobs 4 && python kt_x51.py tables    # -> x51_half_results.md
```

**The verdict, by the plan: not shown, for either pool.** Exact key on the 7,370 clips of MTG, GiantSteps Key,
GTZAN and F, the control minus the cut group.

| | control (941 human-labelled, 6,862 teacher-labelled) | half the human-labelled (470) | half the teacher-labelled (3,431) |
|---|---:|---:|---:|
| exact key, 7,370 clips (the measure) | 64.3 | 63.7 | 64.0 |
| control minus it | | +0.6 (0.0 to +1.2) | +0.2 (-0.3 to +0.8) |
| home note, 7,370 clips | 69.9 | 69.7 | 69.9 |
| exact key, club tracks 1,874 | 63.7 | 62.5 | 62.4 |
| exact key, MTG 1,270 | 64.1 | 61.6 | 61.9 |
| exact key, GiantSteps Key 604 | 62.7 | 64.4 | 63.6 |
| exact key, F 4,659 | 63.9 | 63.7 | 64.1 |

- Taking half the music away costs half a point at most. If the next doubling is worth what the last one was,
  twice the open labelled music would buy about half a point: not the road to 80.
- The human labels' interval touches zero (+0.6, 0.0 to +1.2), and the teacher that labelled the other pool
  learned from all of them, so this understates them a little. It does not change the size of the answer.
- MTG alone falls with either cut (-2.5 and -2.2 points of exact key) while GiantSteps Key rises; the two club
  sets move in opposite directions, as they did in X43, X44 and X46. One row among many; it decides nothing.
- By the plan's "what follows": the work goes to the answer sheets (X50) and to what the model is shown, not to
  how much.

## Key trial X52: the kinds of label, and the key models on each (Dec 11, 2026)

`kt_x52.py`. A count: nothing trained, no new reader, no verdict. The owner's question: do many dance tracks have
no key, or a key in a different sense? The annotators of both club sets could say so: two acceptable keys
("A minor | A major"), a home note with no major or minor ("A other"), no key ("X"), and a confidence of 2, 1 or
0 (Faraldo's 2017 thesis, the source of both sheets). The test sets of X5 to X51 keep only clips with one plain
key. Results: `x52_label_kinds_look.md`.

```bash
python kt_x52.py                                        # -> x52_label_kinds_look.md
```

GiantSteps Key's 604 clips by their GiantSteps+ row (499 revised by the checkers, 100 carried over unrevised, 5
absent). "Any listed" accepts every key the checkers wrote, and the home note alone where they wrote none;
"mixable" adds a fifth either way and the relative key, the moves a DJ's wheel calls compatible.

| the checkers wrote | n | key models right, first sheet | right, any listed | Apple right, any listed | key models mixable | a key is shown | of those, right |
|---|---:|---:|---:|---:|---:|---:|---:|
| one key, minor | 333 | 69.4 | 82.3 | 92.2 | 94.9 | 86.2 | 90.9 |
| one key, major | 42 | 45.2 | 69.0 | 52.4 | 78.6 | 85.7 | 75.0 |
| two keys on one home note (both thirds) | 44 | 63.6 | 88.6 | 88.6 | 100.0 | 68.2 | 90.0 |
| two keys on two home notes | 47 | 31.9 | 89.4 | 93.6 | 95.7 | 74.5 | 97.1 |
| a home note, no major or minor | 23 | 43.5 | 82.6 | 69.6 | 91.3 | 47.8 | 100.0 |
| every revised clip with a key or home note | 496 | | 82.1 | 87.5 | 93.8 | 81.0 | 90.0 |

- **One revised clip in four has no single key** (124 of 499: both thirds, two home notes, no third, or none),
  and the first sheet names the one right key on only 59.5 percent of the revised clips (297 of 499). X50's "390
  labels kept" counted the 100 unrevised rows as kept; the first sheet is worse than X50 said.
- **Scored the way the checkers scored, the key models are right on 82.1 percent of every revised clip that has
  a key, and of the keys Deckie shows 90.0 percent are right** (81 percent of clips shown). Apple: 87.5.
- **Deckie already holds back on the ambiguous ones.** It shows a key on 86 percent of one-key clips, 68 percent
  of both-thirds clips and 48 percent of clips with no major or minor.
- **For mixing, 93.8 percent of answers are the key or a compatible neighbour.**

MTG's 1,270 test clips are all one-key labels, of which 1,120 are marked confident:

| MTG | n | key models exact | home note | major or minor | Apple exact | home note | major or minor | key models say minor | Apple says minor |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| confident, labelled minor | 769 | 67.9 | 78.7 | 78.4 | 80.1 | 83.6 | 91.8 | 78.4 | 91.8 |
| confident, labelled major | 351 | 62.4 | 80.9 | 70.9 | 44.2 | 73.2 | 50.1 | 29.1 | 49.9 |
| confident, both | 1,120 | 66.2 | 79.4 | 76.1 | 68.8 | 80.4 | 78.8 | 62.9 | 78.7 |
| ambivalent (1) | 135 | 42.2 | 56.3 | | 40.0 | | | | |

- **On the home note Deckie and Apple are level** (79.4 and 80.4). Apple's lead on club tracks is major or minor,
  and it comes from calling minor: Apple answers minor on 78.7 percent of these clips and is right on half of
  the major ones. This is the club lean of X25 and X48 seen from the other side.
- **Where the annotators were unsure, both readers fall to about 40 percent.** Those 150 clips are 12 percent
  of MTG's test set and cannot be told from the rest without the sheet.
- MTG's confident labels are still read at 66 percent, far below GiantSteps Key's revised ones (82): MTG was
  drawn to hold more major tracks (31 percent against 11), and major is where both readers are weakest.

A companion reading of the literature (not committed; summarised here): in this music minor mostly means the
natural minor, with Phrygian and Dorian colouring and almost no harmonic minor; about 7 percent of analysed
clips have no third above the home note; key changes are rare (about 3.5 percent); the published score of other
DJ tools on GiantSteps Key's first sheet is 72 percent (Rekordbox) and 67 (Mixed In Key 7) (Knees et al., ISMIR
2015); two annotators of electronic loops agreed on the home note 68 percent of the time and on the mode 70
(Ramires et al., ISMIR 2020).

## Key trial X53: two measures, the one we had and the experts' own (Dec 11, 2026)

`kt_x53.py` (the plan fixed at its top and committed before any score of this trial). Evaluation only; nothing
trained. The owner keeps both measures for now. **A**: MTG's 1,270 and GiantSteps Key's 604 clips by their first
labels, as in X45 to X49. **B**: the experts' sheets as written, 1,985 clips (GiantSteps Key's 499 revised clips
and all 1,486 of MTG's sheet, the 216 set aside until now included): any key the annotators listed is right, a
home note alone where they wrote no major or minor, and on a no-key clip the right answer is to show nothing.
Each reader against the control at as many keys as the control shows. Results: `x53_expert_measure_results.md`.

```bash
python kt_x53.py feats --jobs 4                         # the 216 extra MTG clips' spectrograms
python kt_x53.py read --jobs 4 && python kt_x53.py tables   # -> x53_expert_measure_results.md
```

| of the keys shown, percent right | A | minus the control | B | minus the control |
|---|---:|---|---:|---|
| the control (EC) | 72.2 | | 76.6 | |
| X34 round 2 | 71.8 | -0.3 (-1.3 to +0.6) | 76.4 | -0.3 (-1.2 to +0.7) |
| X43, notes first | 72.4 | +0.3 (-0.7 to +1.3) | 76.8 | +0.2 (-0.8 to +1.2) |
| X44, three stages | 71.8 | -0.3 (-1.7 to +1.0) | 76.6 | -0.1 (-1.4 to +1.3) |
| X46, the stack | 71.8 | -0.3 (-1.4 to +0.7) | 76.2 | -0.5 (-1.5 to +0.5) |
| the control, club lean on every clip | 73.8 | +1.7 (0.0 to +3.2) | 78.2 | +1.5 (-0.1 to +3.1) |
| the control, club lean on the clips sorted club | 74.2 | **+2.0 (+0.7 to +3.3)** | 78.4 | **+1.7 (+0.4 to +3.0)** |

- **The measure was not hiding a better reader.** The retrained readers are level with the control on B as on A.
- **The club lean helps on both measures, in the form that could ship today**: the lean a 78.3-percent-minor
  library calls for (X25's share, counted elsewhere), on the 1,125 clips Deckie's own style tagger sorts as
  club. By the plan this goes to a confirmation on clips nobody has scored; both sets have been scored many
  times and the lean has been seen on them before (X25, X48), so this is the same lead, now on the fairer
  sheet.
- **On B, Deckie and Apple are level on the keys Deckie shows**: 77.5 against 77.6 on the 1,351 shown clips
  where Apple's key is on hand. On every clip Apple leads, 71.5 against 68.6; the club lean closes two thirds of
  that (70.3 to 70.7).
- **B is two different sets.** Of the keys shown, 90.0 percent are right on GiantSteps Key's revised clips and
  73.9 on MTG's confident ones; where MTG's annotators were less sure 66.1, and where they were unsure 22.6.
  Deckie stays silent on 73 percent of the 78 no-key clips.
- **Mode open, by this rule, is not the annotators' ambiguity.** It adds 183 home-note answers, 67.8 percent of
  them right, below the keys shown; 149 fall on clips with one clear key and 21 on the 121 clips the annotators
  marked both thirds or no major or minor. A model's doubt between major and minor is not yet a sign that the
  music has no mode.

## Key trial X54: has the key model simply never heard club music? (Dec 11, 2026)

`kt_x54.py` (the plan fixed at its top and committed before any training of this trial). A diagnostic: the
models trained here are never shipped, because the clips they hear are Beatport previews. What the key model
learns from is Freesound loops, archive songs and 48 preludes and fugues; about 500 tracks of the whole open
archive carry a club genre tag. Here the control's four key models (EC) label MTG's 1,486 clips themselves, no
label of the set read; the 1,058 clips where EC shows a key become a third pool, six of each batch's 32 rows,
X34's round-1 recipe otherwise. Four seeds read together (EU), scored on GiantSteps Key, which no model here has
heard in any form. Results: `x54_club_unlabelled_results.md`.

```bash
for s in 400 1 2 3; do python kt_x54.py train $s --threads 1; done
python kt_x54.py read --jobs 4 && python kt_x54.py tables   # -> x54_club_unlabelled_results.md
```

- **NOT SHOWN on the measure fixed beforehand.** GiantSteps Key's 496 revised clips with a key or a home note,
  any listed key right, every clip: EU 83.3 against EC 82.1, +1.2 points (-0.4 to +2.8).
- **A lead by the first labels**, which decide nothing here: every clip 64.9 against 62.7, +2.2 (+0.7 to +3.8);
  of the keys shown 73.9 against 72.1, +1.8 (+0.4 to +3.3); the home note +1.0 (-0.2 to +2.2).
- **About half of that is a shift toward minor, which the club lean already gives.** With the club lean on both
  readers the first-label lead is +1.3 (+0.3 to +2.3) and the experts' sheet +0.8 (-0.4 to +2.0); the home note
  keeps its +1.0 (+0.2 to +2.0). EU's own lean on minor is 0.003 where EC's is 0.056: it learned part of the
  lean from the clips.
- **On MTG, whose clips EU heard without labels (not a test),** every clip is level (+0.2) and the home note
  -0.4; with the club lean, of the keys shown, 74.0 against 72.3, +1.6 (+0.4 to +2.8).
- **Apple stays ahead on GiantSteps Key on every clip** (87.7 on the experts' sheet, 71.5 by the first labels);
  of the keys shown with the club lean, EU 91.3 against Apple's 90.4 on the same clips.
- So: a thousand clips of the right style, with no labels, are worth about one point of home note on club
  music nobody trained on. It is the first change to training since X34 that moves a club set at all, and it is
  small. Whether open-licensed club music in larger number does the same for a model that may ship is the next
  question.

## Key trial X55: open-licensed club music, labelled by the key model itself (Dec 11 and 12, 2026)

`kt_x55.py` (the plan fixed at its top and committed before any training of this trial). X54's recipe on music
a shipped model may hear. The Internet Archive mirrors Jamendo; 2,510 of its items have a CC BY album licence
and a club tag. Their 5,421 tracks were listed, 5,223 are plain CC BY by their own line of the item's licence
file and last a minute or more (65 tracks inside CC BY albums are NC, SA or ND and are left out), and 3,245 are
kept at no more than 20 of one creator (692 creators). About two minutes from the middle of each were fetched,
turned into a spectrogram, and the audio deleted; 3,242 decoded. The control's four key models (EC) show a key
on 2,280 of them (70.3 percent; 76.3 percent of those minor, beside the 78.3 percent the club lean is built on),
and those are the pool: six of each batch's 32 rows, X34's round-1 recipe otherwise. Four seeds read together
(EO). No track list, audio or spectrogram is committed. Results: `x55_open_club_results.md`.

```bash
python kt_x55.py list && python kt_x55.py meta && python kt_x55.py feats --jobs 4 && python kt_x55.py label
for s in 400 1 2 3; do python kt_x55.py train $s --threads 1; done
python kt_x55.py read --jobs 4 && python kt_x55.py tables   # -> x55_open_club_results.md
```

- **NOT SHOWN on the measure fixed beforehand.** The experts' sheets, both club sets (1,985 clips), club lean on
  the clips sorted club for both readers, of the keys shown: EO 78.3 against EC 77.7, +0.5 points (-0.4 to +1.5).
- **About one point on every clip**, which decides nothing here: +0.9 (+0.1 to +1.7) on the experts' sheets,
  +1.0 (+0.2 to +1.9) by the first labels.
- **Nearly all of it is on GiantSteps Key, and it is the home note.** There the first labels give +2.2 (+0.8 to
  +3.6) on every clip, X54's figure again, and the home note +1.7 (+0.3 to +3.0). On MTG nothing moves (+0.5,
  -0.6 to +1.5; home note -0.2). X54 found the same on MTG although its models had heard those very clips.
- **Twice X54's music gave what X54 gave.** The gain does not look like one that grows with more of the same.
- **Against Apple on the same clips**, Deckie showing its surest 80 percent, club lean on: EO 77.4 against
  Apple's 76.7, +0.7 (-1.0 to +2.6); EC +0.1. Level.
- **No harm away from club music.** GTZAN -0.1 (-1.3 to +1.1), F electronic +0.5, the rest of F +0.2.
- A container restart stopped the four trainings at pass 56; they were resumed from their checkpoints.

## Key trial X56: what the person sees, and Apple's reader as a second opinion (Dec 12, 2026)

`kt_x56.py`. A look from the cache, no verdict: nothing trained, and the rules were written and looked at
together on sets scored many times, so every figure is a lead to confirm. 1,769 clips of measure B where Apple
was run (GiantSteps Key's 499 revised clips and MTG's 1,270), X53's scoring, each of Deckie's readers with the
club lean on the clips sorted club. Results: `x56_what_is_seen_look.md`.

```bash
python kt_x56.py     # -> x56_what_is_seen_look.md
```

- **Two different questions have been one.** From X45 on, Deckie was held against Apple on the same clips: whose
  ear is better. There the two are level (X55's reader +1.0, -0.9 to +2.9, by the shipped rule). What a person
  sees is another thing: Apple gives a key on 99.9 percent of tracks and no sureness, and 71.4 percent of its
  keys are right; Deckie shows a key on 79 percent of tracks and 79.0 percent of those are right, +7.6 points
  (+5.5 to +9.7). The whole of that lead is knowing when to stay silent.
- **Apple's key as a second opinion** (on an iPad or a Mac the app has both readers, X18), used only to decide
  whether Deckie shows its own key. The two agree on 75 percent of tracks, and there 81.8 percent are right
  (94.6 on GiantSteps Key, 76.2 on MTG). Where they agree first, then Deckie's surest, to 80 percent of
  tracks: 80.3 percent right with X55's reader, 79.6 with the control's.
- **On the same tracks the second opinion does not make Deckie's ear better than Apple's** (+0.8, -0.3 to
  +2.0): it picks the tracks both get right.
- MTG stays the wall: no rule here puts its shown keys above 76 percent.

## Key trial X57: the second opinion on the owner's own library (Dec 13 and 14, 2026)

`kt_x57.py` (the plan fixed at its top, written in a session that cannot see the private folder, before any of
these rules was scored on these songs). X56's rules were written while looking at club sets scored many times.
The owner's library is the one set no rule here was tuned on, and X30 found Apple ahead on it. X57 is arithmetic
on X30's private sheets (the shipped file's 24 probabilities, Apple's key, the sorting, the matched labels): no
audio is read, the drive is not needed, and only totals and percentages are printed or written, under every rule
of X30. Fixed beforehand: rule R2 (the songs where Deckie's key is Apple's first, then Deckie's surest, to 80
percent of songs), the shipped file, of the keys shown against all of Apple's keys; AHEAD, BEHIND or LEVEL by
the interval. With some 250 songs the interval is about five points either way.

```bash
python kt_x57.py selftest   # anywhere: the table code on made-up numbers
python kt_x57.py            # on the owner's Mac, main checkout -> x57_own_library_second_opinion_results.md
```

Run once, as written, by the main session on the owner's Mac (main, 37d3456). Results:
`x57_own_library_second_opinion_results.md`. 228 full-key songs; Apple gives a key on every one and 79.8 percent
of its keys are right.

- **LEVEL by the plan.** The shipped file showing its own key on 80 percent of songs, those where its key is
  Apple's first and then its surest: 80.8 percent of the keys shown are right, +0.9 points against all of
  Apple's keys (-3.2 to +5.0).
- **It lifts Deckie's own shown keys by five points.** By the shipped rule alone the file shows a key on 85.5
  percent of songs and 75.4 percent are right (-4.4 against Apple's keys, -9.8 to +0.9).
- **Where the two readers disagree, Apple is right three times as often.** They give the same key on 76.8
  percent of songs, right there on 83.4. On the other 23 percent Deckie is right on 20.8 percent and Apple on
  67.9. On the club sets (X56's clips and readers, a count from the cache) the two are near even where they
  disagree, Deckie right on 37 to 38 percent and Apple on 39 to 42; on this library, mostly pop, hip-hop and
  R&B, the shipped file's own key is not worth showing against Apple's.
- **Reported, deciding nothing:** only where the two agree, 76.8 percent of songs shown and 83.4 right, +3.6
  (+0.4 to +6.9); the same first and then Apple's key where Deckie is least sure, to 80 percent, 82.4 right,
  +2.6 (-0.3 to +5.7). Six rules and two readers were scored, so one interval clear of zero is a lead.
- Candidate B (the dance-only lean) reads the same within a point. Without the Hooktheory-only songs 64 remain
  and the intervals are some nine points either way.

## Key trial X58: Apple's keys as a teacher at build time (Dec 14, 2026)

`kt_x58.py` (the plan fixed at its top and committed before any training). A diagnostic: nothing that ships
changed, and its models never ship. Some versions of Deckie run where Apple's reader does not exist, so the key
model itself has to get better. X54 and X55 let the model label new music itself and gained about a point; a
model learns little from its own answers. Apple's reader is a different ear, and where the two disagree on the
owner's library Apple is right three times as often (X57). X58 asks whether Apple's keys, used only while the
model is built, teach it something its own answers do not. F's 3,974 songs with a key from Apple (X36) are split
by artist: half A (2,161 songs) is heard in training and no person's label on it is read, half B (1,813) is the
test, scored by the people's labels. Two arms on X34's round-1 recipe with six half-A songs in each batch, seeds
400 and 1: AP learns Apple's key on them, SF learns the control's own 24 probabilities. Fixed beforehand: half
B, exact key, every song, AP minus the control's same two seeds; HELPS, HARMS or NOT SHOWN by the interval.
AP minus SF is what Apple's keys add over hearing the songs.

```bash
python kt_x58.py train <AP|SF> <400|1> --threads 1   # about 3 hours each on one core
python kt_x58.py read --jobs 4 && python kt_x58.py tables   # -> x58_apple_teacher_results.md
```

Results: `x58_apple_teacher_results.md`.

- **HELPS by the plan, and not because of Apple.** AP minus the control on half B: +1.0 points of exact key
  (+0.1 to +2.0), 63.5 against 62.5. The model taught by its own answers gains the same: SF minus the control
  +0.9 (-0.1 to +1.9), and AP minus SF +0.1 (-0.7 to +0.9). The point comes from hearing the songs; Apple's keys
  add nothing that can be measured here. The plan's verdict was fixed on AP against the control; the second arm
  is there to say what the verdict means, and it says this.
- **Why Apple's keys teach so little:** on half A they match the people's labels on 67.2 percent of songs and
  the control's own keys on 64.9. Labels two points cleaner than the model's own are not a teacher. Apple still
  leads on half B as a reader, 66.6 against 63.5.
- Of the keys shown, at the control's count (76.7 percent of songs): AP 71.3 against 70.3, +1.0 (0.0 to +2.0);
  SF 69.9, -0.4 (-1.4 to +0.7). One row; AP's key is Apple's on 79.0 percent of half B against 77.2 for the
  control and for SF, so AP has moved a little toward Apple.
- Sets no arm heard, first labels: GiantSteps Key +2.0 for AP (+0.5 to +3.5) and +1.5 for SF; MTG -0.3 and
  -0.9; GTZAN +1.3 and -0.7; no interval but GiantSteps' clear of zero. The same pattern as X54 and X55.
- **What follows.** Three trials (X54, X55, X58) now give about one point for music heard without labels,
  whoever labels it, and the question of Apple's terms does not arise: there is nothing here worth asking it
  for. A second reader lifts the shown keys only when it is about as good as the first and wrong in different
  places (X56, X57); Deckie's rule-based reader is neither (a count from `bench_readers.tsv`: right on 53.7
  percent of the club clips, and putting the songs where it agrees first makes the shown keys 2.1 points worse,
  -3.2 to -1.0).

## Key trial X59: what would a perfect teacher add? (Dec 14, 2026)

`kt_x59.py` (the plan fixed at its top and committed before any training). A diagnostic: nothing that ships
changed, and its models never ship. X58 found Apple's keys no better a teacher than the model's own answers, and
Apple's keys are only two points cleaner than those. X59 puts the people's own labels on the same 2,161 songs of
half A, as good as labels get, and tests on the same half B: it bounds every teacher there could be, Apple, a
better reader, or people labelling open-licensed songs (X20). Fixed beforehand: half B, exact key, every song, HL
(people's labels) minus X58's SF (own answers); LABELS ARE THE ROAD at +3.0 points or more with the interval
above zero, LABELS HELP A LITTLE under that, NOT SHOWN if the interval holds zero.

```bash
python kt_x59.py train <400|1> --threads 1   # about 3 hours each on one core
python kt_x59.py read && python kt_x59.py tables   # -> x59_true_labels_results.md
```

Results: `x59_true_labels_results.md`.

- **NOT SHOWN by the plan.** HL minus SF on half B: -0.2 points of exact key (-1.0 to +0.7); 63.3 against 63.4,
  with Apple's keys (X58's AP) at 63.5 and the control at 62.5. The best labels there are add nothing over the
  model's own answers on the same songs. No teacher is the road: not Apple, not a better reader, not people
  labelling two thousand more songs for this model.
- **The model does not hold what it is taught** (counts made after the results, from the readings and the model
  files; not part of the plan). HL heard each song of half A some 80 times with its label, and reads half A at
  66.1 percent by those same labels, against 64.8 for the control, which never saw them. On 300 of its own
  human-labelled training clips the control is right on 78.7 percent, on the validation clips 71.3. A model that
  cannot give back the labels it was trained on is not short of labels; it is too small, held back too hard by
  how it is trained, or the labels cannot be learned from what it is shown.
- **F's labels are part of it.** On half B, HL and Apple give the same key on 78.0 percent of songs, and the
  person's label is that key on only 74.2 percent of those. Two readers built apart agree against the label on
  one song in four of the ones they agree on: either both make the same mistakes, or a good share of F's labels
  are not the key a listener would give. This caps what any reader can score on F and says nothing about the
  club sets' expert sheets.
- Of the keys shown at the control's count, HL 71.1 against SF 69.9 (+1.2, +0.1 to +2.2), as Apple's keys did
  (71.3): one row, clear of zero by a tenth. Sets no arm heard: nothing moves (MTG +0.2, GiantSteps Key -0.2,
  GTZAN +0.6 against SF).
- By the plan's "what follows": the next trial is of the model's size, X60, already training. X51, X58 and X59
  all asked what more or better labels would do for a model of this size; if the model is the limit, their
  answers were about the model, and are open again for a larger one.

## Key trial X60: is the key model too small? (Dec 14, 2026)

`kt_x60.py` (the plan fixed at its top and committed before any training). A diagnostic: nothing that ships
changed, and its models never ship. Every trial since X34 changed the music, the teacher, the start or the
reading, and all end within a point or two of the control. The model's own size has never been varied: 12
feature maps doubling to 96, some 236,000 numbers. X60 trains X34's round-1 recipe, to the row, with the model
twice as wide (some 800,000 numbers), seeds 400 and 1, against the control's same two seeds. Fixed beforehand,
X51's measure: exact key on the 7,370 clips of MTG, GiantSteps Key, GTZAN and F, the wide model minus the
control; HELPS, HARMS or NOT SHOWN by the interval. The control's seeds 2 and 3 against its seeds 400 and 1,
through the same table code before any training: -0.1 (-0.6 to +0.4), with single sets moving by up to 1.7
points; that is what two seeds differ by when nothing differs.

```bash
python kt_x60.py train <400|1> --threads 1   # about 7.5 hours each on one core
python kt_x60.py read && python kt_x60.py tables   # -> x60_wider_model_results.md
```

Results: `x60_wider_model_results.md`.

- **NOT SHOWN by the plan.** The wide model: 64.2 percent of exact keys on the 7,370 clips against the
  control's 64.3, 0.0 points (-0.5 to +0.5); the home note +0.1 (-0.3 to +0.6); of the keys shown +0.1. More
  than three times the numbers hold nothing more. Validation 68.6 and 69.1 against the control's 69.7 and 71.3.
- GiantSteps Key +1.7 (-0.2 to +3.5), MTG -0.4, GTZAN -0.7, F 0.0: no set's interval is clear of zero, and the
  control's other two seeds differed from these two by as much on single sets with nothing changed (above).
- By the plan's "what follows": the model's size is not the limit, and the shipped size stays. With X61 (the
  restraint) the model itself is ruled out as far as width and dropout go; X62 asks the last question about
  labels.

## Key trial X61: is the key model held back by how it is trained? (Dec 14, 2026)

`kt_x61.py` (the plan fixed at its top and committed before any training). A diagnostic: nothing that ships
changed, and its models never ship. X59 found the model does not hold what it is taught. Its size is one cause
there could be (X60); the other is the restraint its training puts on it: a fifth of the feature maps dropped
at random after every block, chosen at the start for 941 labelled clips and never varied. X61 trains X34's
round-1 recipe, to the row, at the shipped size with the dropout at 0, seeds 400 and 1, against the control's
same two seeds. Fixed beforehand, X51's and X60's measure: exact key on the 7,370 clips, the changed model minus
the control; HELPS, HARMS or NOT SHOWN by the interval.

```bash
python kt_x61.py train <400|1> --threads 1   # about 3 hours each on one core
python kt_x61.py read && python kt_x61.py tables   # -> x61_no_dropout_results.md
```

Results: `x61_no_dropout_results.md`.

- **HARMS by the plan.** Without dropout: 63.5 percent of exact keys on the 7,370 clips against the control's
  64.3, -0.8 points (-1.4 to -0.2); the home note -0.6 (-1.2 to 0.0). MTG loses most (-2.0, -3.8 to -0.3), F
  -0.6, GTZAN -0.7, GiantSteps Key +0.3. Validation 69.1 and 69.1 against the control's 69.7 and 71.3.
- By the plan's "what follows": the restraint is earning its keep and stays. The model is not being held back
  by its dropout; let go, it learns its training clips' quirks and reads new music worse. So what X59 saw (a
  model that does not give back its training labels) is not a model starved of freedom.

## Key trial X62: what are experts' labels on club music worth? (Dec 14, 2026)

`kt_x62.py` (the plan fixed at its top and committed before any training). A diagnostic: nothing that ships
changed, and its models never ship (MTG's recordings are Beatport's). X59's teacher was poor: F's labels match
the key two readers agree on only 74 percent of the time. The club sets have experts' sheets, the published
models that do best on GiantSteps Key learned from MTG's labelled clips, and nothing here has ever learned from
an expert's label on a club track. X62 is X54 with the experts' labels in place of the model's own answers:
1,395 of MTG's 1,486 clips, six rows of each batch, four seeds, scored on GiantSteps Key, which shares no
recording with MTG. Fixed beforehand, X54's measure: GiantSteps Key's 496 revised clips, any listed key, every
clip, ML (experts' labels) minus EU (X54: own answers); LABELS ARE THE ROAD at +3.0 points or more with the
interval above zero, LABELS HELP A LITTLE under that, NOT SHOWN if the interval holds zero. If it is the road,
the number is what people labelling open-licensed club tracks (X55's 3,242) would be buying.

```bash
python kt_x62.py train <400|1|2|3> --threads 1   # about 3 hours each on one core
python kt_x62.py read --jobs 4 && python kt_x62.py tables   # -> x62_club_labels_results.md
```

Results: `x62_club_labels_results.md`.

- **NOT SHOWN by the plan.** ML minus EU on GiantSteps Key's 496 revised clips, any listed key: +1.2 points
  (-0.4 to +2.8), 84.5 against 83.3. The experts' labels on 1,395 club clips add about a point over the model's
  own answers on those clips, and the interval holds zero.
- **Against the control the whole of it is real, and small.** ML minus EC: +2.4 (+0.6 to +4.2) on the experts'
  sheet, +3.6 (+2.0 to +5.3) by the first labels (66.4 against 62.7), the largest gain of any trial since X34;
  about half of it is hearing the clips (X54) and half the labels. With the club lean on every clip it is +1.4
  (-0.4 to +3.2): part of what the labels teach is that club music is mostly minor, which the lean already
  gives. Of the keys shown, 91.5 percent right against the control's 90.0 (+1.5, -0.2 to +3.3). No harm away
  from club music: GTZAN 0.0, F +0.5 (0.0 to +1.0).
- **Again the model does not hold what it is taught.** It heard each of MTG's clips some 80 times with the
  experts' key, and reads MTG's 1,270 test clips at 66.8 percent by those same labels (the control, which never
  saw a label of theirs, 63.3). Twice the width does not change what the model reads (X60) and less restraint
  makes it worse (X61). Random 30-second windows at random pitches leave nothing to memorise a clip by, so the
  model keeps only rules that hold across clips, and the rules it can form from what it is shown stop at about
  two clips in three on this set.
- By the plan's "what follows": not even the labels the published models learn from move this model by three
  points. With the music (X51, X54, X55), every teacher (X58, X59, X62), the size (X60) and the restraint (X61)
  ruled out, what is left is what the model is shown, and the rule for which keys to show.

## Key trial X63: a song's opening as Deckie's own second opinion (Dec 14, 2026)

`kt_x63.py` (the rule and the test fixed at its top, after a look on F and before any run on the owner's
library). Nothing is trained and nothing that ships changes here. Two research agents surveyed the published
methods and the benchmarks first: the best published small models are at about 67 percent of exact keys on the
Free Music Archive key set and 68 to 72 on GiantSteps Key, where Deckie's readers already are (67.5 on F by the
corrected sheet the field now uses, FMAKv2, which changes 185 of F's labels), and no published technique shows
more than about two points. What Apple has over Deckie on F is fewer mix-ups between related keys, not fewer far
misses. Looking for what could tell related keys apart, F's songs were read in 20-second pieces:

- **The first 20 seconds alone give the key as often as the rest of the song together** (65.9 percent against
  67.4 for the whole song, corrected sheet), and each later tenth of the song is worse than the one before, down
  to 52 at the end. On excerpts cut from inside songs (GiantSteps Key, MTG) the first piece is no better than
  the others, so this is the song's opening and not the reading.
- **The opening and the rest are two readings about equally good and wrong in different places**: they give
  different keys on 36 percent of songs and the label is as often the one's as the other's. That is what made
  Apple's reader worth having as a second opinion (X56, X57), and what Deckie's differently taught models are
  not (they agree on 95 percent of clips).
- **The rule:** the first piece weighs nine times, so that the opening counts about as much as the rest. Exact
  keys on F's 4,659 songs: 67.4 to 71.4, +4.1 (+3.1 to +5.0); the weight chosen on half A, +3.4 (+1.9 to +5.0)
  on half B; every style gains. On the songs Apple read, Deckie goes from 3.0 points behind to level (+0.7, -0.6
  to +1.9).

Both halves of F were seen in the look, so F decides nothing. Fixed for the owner's library, on the owner's Mac,
once: X30's strict full-key songs, each file's pieces read by the shipped reader with the published file; the
right key on every song, the opening-weighted reading minus the stored whole-song reading; HELPS, HARMS or NOT
SHOWN by the interval. With some 230 songs the interval is about four points either way.

```bash
python kt_x63.py read --jobs 3 && python kt_x63.py tables   # F by pieces -> x63_opening_look.md
python kt_x63.py selftest                                   # anywhere: the cutting, the pooling and the tables
python kt_x63.py own && python kt_x63.py own-tables         # on the owner's Mac -> x63_own_library_results.md
```

The look on F, made repeatable: `x63_opening_look.md` (the control's four models and X55's four give the same
picture: +4.1 and +3.8 on all of F, +3.4 and +3.5 on half B; of the surest 75 percent of the songs Apple read,
80.0 and 80.3 percent right against 70.6 for all of Apple's keys).

Results on the owner's library (`x63_own_library_results.md`, run once on the Mac by the main session, commit
`5472a35`; totals only). **NOT SHOWN by the plan:** on the 228 strict full-key songs the opening-weighted reading
is right on 67.1 percent against 68.9 for the stored whole-song reading, -1.8 (-6.1 to +2.6); Apple 79.8. The
pieces weighed alike give 69.7, so the cutting costs nothing and the weight is what fails to help. Of the keys
shown by the shipped rule 73.3 percent are right against 75.4. On the 64 songs with a label other than
Hooktheory's it is +3.1 (-6.2 to +12.5), too few to say; on the 28 songs sorted club -10.7 (-25.0 to +3.6).

What this leaves: the gain on F is real on F (the weight chosen on one half held on the other) and does not
carry to bought chart music, where an opening is often an intro; on F itself Pop and Soul-RnB gained least (+1.1
and +1.6). So the opening is not a rule for every song and nothing that ships changes. The every-song number on
F by the reading that ships stays the one to quote (67.3 on the corrected sheet); 71.4 is what the same models
reach on that set with a reading fitted to it.

## Key trial X64: songs that are not at concert pitch (Dec 14, 2026)

`kt_x64.py` (the rule and the test fixed at its top before any tuned reading of F is scored). Nothing is trained
and nothing that ships changes. The model's spectrogram sits on a fixed grid from A = 440 Hz and its training
shifts are whole semitones; no trial has dealt with tuning. A look from the cached spectrograms: on the 18
percent of the 7,370 clips with the most energy between the semitones the control is right on 54.8 percent
against about 66 on the rest (F: 47.0, with 13 percent of those songs a semitone off). X64 estimates each song's
tuning from its own spectral peaks and makes its spectrogram on a grid moved to it. Developed on GiantSteps Key,
MTG and GTZAN, whose audio is on disk: tuned on every clip it loses (-0.6, -1.4 to +0.2; the estimate is poor on
club music), tuned only where the estimate is concentrated (0.2 or more) it gains +0.3 (0.0 to +0.7), and clips
30 cents or more off go from 45.6 to 51.2. Fixed beforehand for F, fetched again with no label read: exact key
by the first labels, every song, the rule minus the plain reading; HELPS, HARMS or NOT SHOWN by the interval.

```bash
python kt_x64.py dev --jobs 4                              # the development sets, tuned
python kt_x64.py fetch --jobs 4                            # F again (about 9 hours), each song deleted after
python kt_x64.py read && python kt_x64.py tables           # -> x64_tuning_results.md
```

Results (`x64_tuning_results.md`; all 4,659 songs fetched and read, and the plain spectrogram made again from
the fetched audio matches the cached one on 100.0 percent). **HELPS by the plan, by a little:** the rule 64.5
percent against 64.0 on the plain grid, +0.4 (+0.1 to +0.8); on the corrected sheet 67.8 against 67.3, +0.6
(+0.2 to +0.9). Tuned on every song does no worse here (+0.5, +0.1 to +1.0), unlike on the club sets. Few songs
are off pitch (7.4 percent by 20 cents or more, 4.2 percent by 30 or more), which is why the total moves so
little; on those the gain is real and the reading stays poor: 20 to 30 cents off 55.0 to 57.7, 30 or more 41.8
to 46.4, against about 69 for songs at concert pitch. So most of what is wrong with off-pitch songs is not the
grid; the model was never taught on such audio, and teaching it with shifts of part of a semitone is the open
follow-up. With X63's opening-weighted reading the two add up: 71.4 on the plain grid, 71.7 by the rule (+0.2,
-0.2 to +0.6), and +4.4 (+3.4 to +5.4) for both together against the plain whole-song reading. Nothing that
ships has changed; the estimate costs one more pass over the song's spectra.

## Key trial X65: teaching the model on off-pitch audio (Dec 14, 2026)

`kt_x65.py` (the change, the test and the measure fixed at its top before any training). A diagnostic: its models
never ship. X64 left off-pitch songs read badly even on a grid moved to their tuning (30 cents or more off: 46.4
percent against about 69 at concert pitch), and the model has never been taught on such audio. Here half of the
training clips are moved by up to 40 cents either way, by mixing each spectrogram bin with its neighbour (checked
first against real off-pitch clips: correlation 0.994 with the true spectrogram). Everything else is X34's
round-1 recipe; four seeds against the control's four. The measure, fixed: exact key on the 7,370 clips, read
plain, the new models minus the control; HELPS, HARMS or NOT SHOWN by the interval.

```bash
python kt_x65.py selftest
python kt_x65.py train <400|1|2|3> --threads 1             # about 3 hours each, resumes from its checkpoint
python kt_x65.py read && python kt_x65.py tables           # -> x65_detuned_training_results.md
```

Results (`x65_detuned_training_results.md`; the machine restarted at pass 40 of 120 and the trainings went on
from their checkpoints). **NOT SHOWN by the plan:** 64.6 percent against the control's 64.2 on the 7,370 clips,
+0.4 (-0.1 to +0.8). GiantSteps Key +1.7 (+0.3 to +3.0) and GTZAN +1.0 (-0.5 to +2.4); MTG -0.2 and F +0.3
(-0.3 to +0.8); of the keys shown, level (0.0, -0.5 to +0.5). On F by the song's offset, by the first labels:
20 to 30 cents off 46.3 to 49.7 (+3.4, -0.7 to +8.1), 30 cents or more off 30.9 to 29.4 (-1.5, -6.2 to +3.1),
and with X64's rule on top the two readers are level (64.5 and 64.4). So teaching the model off-pitch audio
does not mend the off-pitch songs, and neither did moving the grid: those songs are hard for another reason
(for a song near 50 cents off the label itself can fall a semitone either way: by the corrected sheet the same
songs are read at 41.8, by the first at 30.9). The change does no harm and may help a little; it is not worth a
recipe change on this evidence, and tuning is closed as a road to more than about half a point.

## Key look X66: what the gap to Apple on the owner's library is made of (Dec 15, 2026)

`kt_x66.py`. A look with no verdict. On the public sets Deckie and Apple are close (30-second clips of bought
music 67.8 against 69.1 with the control's four models; F 67.3 against 70.6), and on the owner's library they are
eleven points apart (68.9 against 79.8). X63, X64 and X65 did not move that, and no count says what it is made
of. X66 counts, from X30's private sheets and with no audio read, each reader's keys as right, a fifth away, the
relative key, the other mode on the same home note, or other, for all the strict full-key songs and for the
Hooktheory-only songs and the rest apart. It runs on the owner's Mac; only totals are written.

```bash
python kt_x66.py selftest
python kt_x66.py            # on the owner's Mac -> x66_own_library_mistakes_look.md
```

Results (`x66_own_library_mistakes_look.md`, run on the Mac by the main session, commit `91fd3af`; totals only).
On the 228 songs:

| the key given is | Deckie | Apple | of the gap |
|---|---:|---:|---:|
| right | 68.9 | 79.8 | 10.9 |
| a fifth away | 9.6 | 3.5 | 6.1 |
| the relative key | 10.5 | 9.2 | 1.3 |
| the other mode, same home note | 2.6 | 0.9 | 1.7 |
| other | 8.3 | 6.6 | 1.7 |

- **More than half of the gap is keys a fifth away.** Of the 36 songs where only Apple is right, Deckie's key is
  a fifth away on 18, the relative key on 9. On the Hooktheory-only songs Apple gives a fifth on 1.8 percent
  against Deckie's 9.8; on the other 64 songs it is 7.8 against 9.4.
- **Deckie's share of fifths is the same everywhere** (from the cached readings: F 9.2, GTZAN 7.6, GiantSteps Key
  8.1, MTG 8.2) and goes either way about as often (F, labels in major: a fifth above 5.6, below 4.8). Apple's is
  6 to 8 on the public sets and falls to 3.5 only here. So chart music is not harder for Deckie; Apple knows
  something about where home sits in chart songs that Deckie was never taught, and Deckie's training has no
  chart music in it.
- The right key is among Deckie's first two on 78 to 84 percent of the public clips, and on a little over half
  of its fifth mistakes the label is its second choice.
- Counting keys that mix (right, a fifth away or the relative key) the two are closer: 89.0 against 92.5.

What follows. The earlier made-music trial (X37) taught the model made songs (67.5 to 79.0 on held-out made
songs) with nothing carried to recordings, so making songs from open chord sheets of chart music is not tried.
What is left is recordings of chart music with keys set by people in training, which is the owner's and the
attorney's question (`docs/research/key-labelled-compilations.md`), or Apple as the second opinion where Apple
is there (X57).

## Key look X67: spotting fifth mistakes, and chart chord sheets as a second reader (Dec 15, 2026)

`kt_x67.py`, results in `x67_theory_reader_look.md`. A look on the public sets with no verdict; nothing trained,
nothing that ships changes. After X66 the owner asked two things.

**Can a likely fifth mistake be detected and its key not shown?** Partly, and it does not pay. Deckie is less
sure on its fifth mistakes (median probability 0.58 against 0.85 on right keys), so the shipped rule already
hides about four in ten of them. A rule aimed at fifths (hide the keys whose two fifth neighbours hold the most
probability, showing as many keys as the shipped rule) shows fewer fifths and more of the worse mistakes: on F
fifths among the keys shown fall from 7.5 to 5.5 percent and right keys from 71.6 to 68.9; on GTZAN 6.1 to 3.6
and 77.6 to 74.8. A milder version is about level (F 71.2, fifths 6.2). Fifth mistakes can be traded for other
mistakes, not removed, and a fifth is the mildest miss for mixing.

**Can open chord sheets of chart songs be used directly, with no recordings?** They exist and were used: 890
McGill Billboard sheets (Burgoyne, Wild and Fujinaga; CC0) and the 200 songs of the Rock Corpus (de Clercq and
Temperley; CC BY 4.0), chords with the home note set by experts, read from the ChoCo collection. They say how
much of a song sits on each chord counted from home (major-home songs: I 38.7 percent, IV 18.7, V 17.3). A
theory reader was built on that: the chords and bass heard in a clip (plain templates on a chroma from Deckie's
own spectrogram), each of the 24 keys scored by how well they fit the sheets' counts.

- Alone it is right on 52.1 percent of GTZAN and 53.8 of F (Deckie 67.9 and 64.0) and gives more fifths, not
  fewer (14.8 and 11.7 percent against 7.6 and 9.2).
- Added to Deckie's scores, or choosing only among Deckie's key and its two fifths: GTZAN 68.0, F 64.1, MTG
  lower. Nothing.
- As a second opinion for which keys to show it is worth less than Deckie's own sureness (GTZAN 75.4 percent
  right against the shipped rule's 77.6 at the same share shown).

The sheets tell where home is once the chords are known; the weak step is hearing the chords in a mix, which
plain templates do worse than Deckie's model already does. A reader of chords good enough to use the sheets
would itself have to be taught on recordings with chord labels, which is the same question of recordings.

```bash
python -I kt_x67.py stats && python kt_x67.py feats && python kt_x67.py tables
```

## Key look X68: Deckie right on the majority of songs (Dec 16, 2026)

`kt_x68.py`. A look with no verdict. With a key on every song Deckie is right on about two in three. Showing a
key only where it is surest, the control's four models alone are four in five right on their surest half to two
thirds of the public songs (from the cached readings):

| set | every song | surest 50 percent | 60 | 70 | 80 | 80 percent right is held up to |
|---|---:|---:|---:|---:|---:|---|
| F, corrected labels (4,659) | 67.3 | 84.3 | 81.0 | 77.8 | 74.9 | 64 percent of songs |
| F, first labels | 64.0 | 79.9 | 76.8 | 73.8 | 71.2 | 50 |
| GTZAN (837) | 67.9 | 84.7 | 82.5 | 78.8 | 76.4 | 68 |
| GiantSteps Key, first labels (604) | 62.7 | 80.5 | 78.5 | 76.8 | 73.1 | 51 |
| MTG, first labels (1,270) | 63.3 | 79.5 | 77.2 | 73.5 | 70.4 | 49 |

On the owner's library only two points are known for the shipped file (76.4 percent right on its surest 80
percent, 75.4 on the 85.5 percent the shipped rule shows). X68 counts the rest of that curve from X30's private
sheets, with no audio read and no cut-off chosen: the surest 40 to 90 percent of songs, with intervals, Apple on
the same songs, and the fifths among the keys shown.

```bash
python kt_x68.py selftest
python kt_x68.py            # on the owner's Mac -> x68_own_library_surest_look.md
```

Results (`x68_own_library_surest_look.md`, run on the Mac by the main session, commit `1bbd4c0`; totals only).
The shipped file on the 228 songs:

| songs shown a key | of them right | interval | Apple on the same songs | a fifth away | least sure key shown |
|---|---:|---|---:|---:|---:|
| the surest 50 percent | 81.6 | 74.1 to 88.4 | 86.8 | 2.6 | 0.80 |
| the surest 60 percent | 81.0 | 74.2 to 87.2 | 86.9 | 2.2 | 0.72 |
| the surest 70 percent | 80.0 | 73.6 to 86.0 | 84.4 | 3.8 | 0.64 |
| the surest 80 percent | 76.4 | 70.1 to 82.3 | 81.9 | 4.4 | 0.54 |
| every song | 68.9 | 62.7 to 74.6 | 79.8 | 9.6 | |

- **Four in five right on the surest 70 percent of the owner's songs**, which is level with all of Apple's keys
  (79.8) and four to six points behind Apple on those same songs. Apple gives no sureness, so it cannot pick
  them; the songs Deckie is sure of are songs Apple also finds easy.
- **The fifths go with the unsure keys here**: 9.6 percent of all songs, 3.8 of the surest 70 percent.
- On the 64 songs with a label other than Hooktheory's the surest 80 percent are 80.4 percent right, the same
  as Apple there.
- The same comparison on the public sets, the control's four models against Apple on the songs Apple read: on
  the surest 60 percent Deckie 81.5 and Apple 82.0 on F (corrected labels), 82.5 and 78.9 on GTZAN, 78.5 and
  80.1 on GiantSteps Key, 77.2 and 75.6 on MTG; all of Apple's keys are right on 70.6, 69.1, 71.5 and 65.2.

The shares and cut-offs above were read off the library after the fact and the intervals are six points either
way, so no cut-off is chosen by this look. A rule would have its cut-off fixed on the public sets first.

## Key trial X69: six changes to how the key model is taught (Dec 16, 2026)

`kt_x69.py` (the arms, the screen, the rule for the stack and the measure fixed at its top before any training).
The owner asked for the untried ideas to be run out before the key model is updated: at least five tests, at
least two of them new. Each arm keeps the control's recipe and changes one thing; all but the last leave the
model as shipped, so their files would drop into the reader that ships.

| arm | what changes | kind |
|---|---|---|
| M mashups | half of the training clips are mixed with a second clip of the same mode, moved so the two share a key; the label is the shared key | new |
| B bags | four windows of one song are scored together, averaged as the reader averages a song, and the song's label is asked of the average | new |
| E averaged weights | the model kept is the running average of its weights, not the pass that scored best on 188 clips | standard, untried here |
| S softened labels | a fifth of each label spread over the two keys a fifth away, the relative key and the other mode | published for key reading |
| A stretch, tilt and mask | windows stretched in time, tilted toward bass or treble, a band silenced | standard, untried here |
| W whitened input | each bin's mean over the window taken off before the model sees it | published for key reading |

The screen: each arm on seeds 400 and 1 against the control's same two, exact key on the 7,370 clips (X60's
measure); HELPS, HARMS or NOT SHOWN by the interval. The stack: every arm at +0.3 points or better, in one
recipe on all four seeds, against the control's four and beside Apple on the songs Apple read. If no arm
reaches +0.3 the control stands.

```bash
python kt_x69.py selftest
python kt_x69.py train <arms> <400|1|2|3> --threads 1       # arms: letters of M B E S A W; about 3 hours each
python kt_x69.py read <arms> && python kt_x69.py tables     # -> x69_six_changes_results.md
```

Results (`x69_six_changes_results.md`): **no arm reaches +0.3; by the rule there is no stack and the control
stands.** Exact key on the 7,370 clips against the control's 64.3 (seeds 400 and 1): mashups 64.0 (-0.3, -0.8
to +0.2, NOT SHOWN); bags 63.6 (-0.6, -1.1 to -0.1, HARMS, nearly all of it on MTG); averaged weights 64.4
(+0.1, NOT SHOWN); softened labels 64.0 (-0.3, NOT SHOWN); stretch, tilt and mask 64.3 (+0.0, NOT SHOWN);
whitened input 62.6 (-1.7, -2.5 to -0.9, HARMS). Beside the measure: four arms gave more right keys among the
keys shown at the control's share of songs (mashups +0.6, stretch, tilt and mask +0.6, softened labels +0.5,
averaged weights +0.4); X71 below tests that as its own question.

## Key trial X70: a stricter cut-off, so that four in five keys shown are right (Dec 16, 2026)

`kt_x70.py` (the rule and the test fixed at its top before any fresh or library song is scored at the cut-off).
Nothing is trained. A key is shown when its probability reaches a cut-off; today that is 0.50. The cut-off here
is the lowest at which the keys shown on the 2,711 development clips (GTZAN, GiantSteps Key, MTG) are 80 percent
right: 0.71 for the shipped file (48.7 percent of those clips shown), 0.69 for the control's four models (55.0).

The test: on F (4,659 fresh songs, corrected sheet) the percent right among the keys shown, ABOVE, AT or BELOW
80 by the interval; and the keys shown against all of Apple's keys on the songs Apple read, AHEAD, LEVEL or
BEHIND. The same for the shipped file on the owner's library, one run on the owner's Mac, totals only. Known
beforehand: X68 already showed the shipped file's surest 60 and 70 percent on the library (81.0 and 80.0 right)
and the control's on F; the cut-off was chosen on neither.

```bash
python kt_x70.py dev        # the cut-offs, from the development clips
python kt_x70.py tables     # F -> x70_cutoff_results.md
python kt_x70.py own        # on the owner's Mac -> x70_own_library_results.md
```

Results on F (`x70_cutoff_results.md`): **ABOVE 80 and AHEAD of all of Apple's keys, both readers.** The
shipped file at 0.71 shows a key on 52.8 percent of the fresh songs and 83.5 percent of those are right (82.0 to
84.9); the control at 0.69 shows 58.2 percent, 81.7 right (80.3 to 83.2). All of Apple's keys on the songs it
read: 70.6. Keys a fifth away among the keys shown fall from 7.8 percent to 4.8. Two limits. The comparison is
of Deckie's chosen half against every key Apple gives; on the very songs Deckie shows, Apple is right as often
(84.0 against 83.5). And by the first labels, before the field's corrections, the shipped file is at 80 (79.1,
77.5 to 80.7) and the control below it (77.5). At today's 0.50 both show about 77 percent of songs, 75 right.

On the owner's library (`x70_own_library_results.md`, one run on the Mac, 228 songs): **AT 80 and LEVEL with all
of Apple's keys.** The shipped file at 0.71 shows a key on 60.5 percent of the songs and 81.2 percent of those
are right (74.4 to 87.3); all of Apple's keys 79.8 (difference +1.3, -4.8 to +7.6); Apple on the songs shown
87.0. Keys a fifth away among the keys shown: 2.2 percent, from 5.1 at 0.50. With 228 songs the interval is too
wide to place it above 80.

## Key trial X71: the changes that sharpened the keys shown, stacked (Dec 16, 2026)

Planned after four of X69's six arms were screened and before the last two. None of the four moved the exact
key (bags HARMS, the rest NOT SHOWN, so by X69's rule there is no stack yet), but mashups, averaged weights
and softened labels each gave more right keys among the keys shown (+0.6, +0.4, +0.5 points at the control's
share of songs). The last pair then added stretch, tilt and mask (+0.6) by the same rule, so the stack is
those four (MESA); whitened input harms. That is the measure the product leans on, so it gets its own test, fixed in `kt_x69.py`'s
docstring: every arm with the keys shown at +0.3 or better in its screen and the exact key not harmed, in one
recipe on four seeds, against the control's four models, by the tables' column for the keys shown. Said
beforehand: the arms were picked on the same clips with two of the four seeds, so a HELPS here is weaker
evidence than a fresh test would give.

Results (`x69_six_changes_results.md`): **NOT SHOWN; the control stands.** The stack (mashups, averaged weights,
softened labels, stretch tilt and mask) on four seeds: of the keys shown 72.2 percent right against the
control's 72.4 (-0.2, -0.7 to +0.4); exact key 64.2 against 64.2 (-0.1, -0.6 to +0.4). The gains each arm
showed alone on two seeds did not add up and did not hold on four; they were most likely chance. One set
moved: GiantSteps Key +2.5 (+1.0 to +4.1), with MTG -0.9.

## Key trial X72: made songs that follow pop's rules (Dec 16, 2026)

`kt_x72.py` (the plan, the candidate and the measure fixed at its top before any of the songs was heard). The
owner asked for a web search with unexpected turns. Four searches ran (open data, the papers of 2022 to 2026,
what makers of DJ tools and patents do, and what listeners and theorists use to find home). What came back:

- Papers, as the search read them, agree with our own diagnostics: the ceiling is not the model's size or the
  number of labels (a 330-million-parameter model scores 72.2 where a small one scores 70.6; 1M songs against
  60k adds 0.4). The best published reader (78 weighted on GiantSteps Key) was taught on some 394,000 mostly
  made songs.
- Two experts agree on a pop song's key 98 percent of the time, so the pop fifth mistakes are not label noise.
- On pop chord sheets, where a chord falls in the bar and in the loop tells home from its fifth (77 to 91
  percent); here bar position (X21), order (X23) and a bass branch (X22) were each tried and flat.
- A DJ maker's patented vote among the likeliest keys by their kinship was tried at once on the cached
  readings and loses 4 to 8 points on every set; dropped.
- One open source of pop-like songs with sure keys turned up: AAM (CC BY 4.0), 3,000 songs written by a program
  from pop's rules and played by sampled instruments.

X72 tests that source: the control's recipe with 6 of each batch's 22 teacher-labelled clips replaced by spans
of the first 1,000 AAM mixes, four seeds against the control's four, exact key on the 7,370 clips. Earlier made
songs (X37, X39, X40) did not help; these are whole pop arrangements, which those were not.

```bash
python kt_x72.py feats --jobs 4 && python kt_x72.py look
python kt_x69.py train P <400|1|2|3> --threads 1 && python kt_x69.py read P && python kt_x69.py tables
```

Results (`x69_six_changes_results.md`): **NOT SHOWN; the control stands.** 992 of the songs gave 2,640
single-key spans (35.9 hours, half of them minor). Four seeds: exact key 64.1 against the control's 64.2
(-0.1, -0.6 to +0.4); keys a fifth away 8.8 against 8.8; of the keys shown 72.2 against 72.4. GiantSteps Key
rises (+2.2, +0.3 to +4.0), the fresh songs lean down (-0.5), GTZAN, the set nearest to pop, does not move
(+0.0). Made pop songs join the earlier made songs: heard, learned, and no help on real music.

## Key trial X73: the loop reader (Dec 17, 2026)

`kt_x73.py` (the fold, the two candidates and the measures fixed at its top before any training). The owner
chose this as the next build after X72. The search of Dec 16 found that on pop chord sheets a chord's place in
the repeating loop tells home from its fifth (77 to 91 percent); bar position (X21), order (X23) and a bass
branch (X22) were flat here, and none of them showed the model the loop.

The loop's length needs no beat reader: music that repeats every P frames matches itself when slid by P. On
100 GTZAN clips the fold finds loops of 2.6 to 11.5 seconds (middle 5.6) that match themselves 0.32 in the
middle clip. Two candidates on seeds 400 and 1: **R**, a second input plane in which every frame is the
average of the frames whole loops away, so chords and bass stay and the rest fades; **L**, the model shown only
one averaged turn of the loop, 50 frames long whatever the tempo, as a second reader beside the control.

Measures: exact key on the 7,370 clips. R against the control's same seeds. L by what it adds: the control's
two with L's two, against the control's two with two ordinary models. A HELPS is confirmed on four seeds
before anything is said to work.

```bash
python kt_x73.py selftest
python kt_x69.py train <R|L> <400|1> --threads 1 && python kt_x69.py read <R|L> && python kt_x69.py tables
python kt_x73.py tables        # -> x73_loop_reader_results.md
```

Results (`x73_loop_reader_results.md`, and rows R and L of `x69_six_changes_results.md`): **neither helps; the
control stands.** Seeds 400 and 1, 7,370 clips. R, the repeat plane: 63.7% against the control's 64.3%, -0.6
(-1.1 to -0.0), HARMS; GiantSteps -2.4; a fifth away 9.3% against 8.8%. L alone: 63.1%, -1.2 (-1.8 to -0.5). L
as a second reader beside the control: 64.1%, against 64.4% for the control with two ordinary models; the
measure -0.3 (-0.7 to +0.1), NOT SHOWN. Neither moved the fifth-away errors down, which was the point of it.
The reader finds the loop's length but not where it starts; no seeds 2 and 3 were trained, as nothing passed.

## Key trial X74: the model as its own ear (Dec 22, 2026)

`kt_x74.py` (the two ears, the rule and the test fixed at its top before any score). The owner asked whether a
second run of the model could choose among the three likeliest keys the way a listener would, by trying each and
keeping the one that fits. X28 (a second model on the song lined up on each candidate) and X48 (every other reader
as a picker) did not beat the first reader's own order. Untried: playing each candidate's note or chord under the
song and reading it again, and comparing the lined-up song with recordings of known key. Nothing is trained but the
two or three weights of the rule, on the development clips; the test is F, once.

```bash
python kt_x74.py selftest
python kt_x74.py read dev && python kt_x74.py choose
python kt_x74.py read F && python kt_x74.py tables        # -> x74_own_ear_results.md
```

Results (`x74_own_ear_results.md`): **neither ear helps; the shipped order stands.** On F's 4,659 songs, the right
key on every song: the shipped file's order 66.1; the sound 65.1, -1.1 (-1.6 to -0.5), HARMS; the picture 66.4,
+0.3 (-0.2 to +0.7), NOT SHOWN. The sound had gained 1.7 points on the development clips; it did so by calling more
songs minor (F 53.7 percent against the shipped 49.2 and the labels' 48.6), X48's finding once more. The part of the
song, a look on 1,713 unsure songs with the right key among the three: the opening alone puts the right one first on
65.6 percent (the whole song 60.4), the second piece 54.6, the middle, the loudest and the ending 43 to 46. The
opening's lead may be F's own (X63).

## Key trial X75: a song's opening as a reason to doubt (Dec 22, 2026)

`kt_x75.py` (the score and the test fixed at its top before the fit and before any library song is scored with it).
X63 let a song's opening choose the key, which helped on F and not on the owner's library. Here the key is left alone
and the opening only says how far to trust it. On F, where the score is fitted, that looks worth some ten more songs
shown in a hundred at the same share right; F decides nothing, because F's openings are unusually telling. The test
is the owner's library, once, from the private sheets X30 and X63 left on the Mac (no audio read, totals only). Known
against it beforehand: X63's table there has songs whose opening and rest agree right on 77.0 percent, no better than
the shipped file's own surest.

```bash
python kt_x75.py read && python kt_x75.py fit        # -> x75_opening_doubt_results.md; the weights go into WEIGHTS
python kt_x75.py own                                 # on the owner's Mac -> x75_own_library_results.md
python kt_x75.py selftest
```

The fit on F (`x75_opening_doubt_results.md`, 5-fold; it decides nothing): at as many keys as X70's cut-off shows,
85.2 percent right against 83.5; at 70 percent of songs shown, 80.4 against 77.3. The weights are in `WEIGHTS`.

On the owner's library (`x75_own_library_results.md`, 228 songs): **NOT SHOWN**, +0.0 (-5.1 to +2.9). Closed.

## Key trial X76: the chords, read in order (Dec 22, 2026)

`kt_x76.py` (the two readers, the control, the gates and the test fixed at its top before any training). X67 counted
the chords it heard and lost to the shipped file. Here the chords are heard by a reader taught on full mixes with the
chord known on every beat (AAM, CC BY 4.0) and read in order by a small network taught on open chord sheets (McGill
Billboard, CC0; Rock Corpus, CC BY 4.0). The control is the same network with the order destroyed. The test is X74's:
choosing among the shipped file's three likeliest keys on F.

```bash
python kt_x76.py selftest
python kt_x76.py chords && python kt_x76.py order
python kt_x76.py read dev && python kt_x76.py read F && python kt_x76.py tables   # after X74's readings
```

Results (`x76_chord_order_results.md`): **HARMS by the plan; the shipped order stands.** The chord reader names the
chord on 95.5 percent of the held-out made songs' time. On held-out chord sheets order helps a little over counting
(30 seconds with three chords in ten misheard: 68.8 against 63.8 percent; 120 seconds: 77.6 against 76.7). Alone on
recordings the order reader has 56.0 on GTZAN (X67's counting reader 52.1, the first gate passed), 45 to 46 on the
club sets and 61.4 on F (X67's 53.8). The rule fitted on the development clips gave it no weight (-0.01), and on F
the rule is 65.9 against 66.1, -0.2 (-0.4 to -0.0).

After the verdict, a look with no plan (`python kt_x76.py look`, `x76_full_song_look.md`): with weights fitted on F
itself (10-fold) the chords do add to the shipped file on F's whole songs, about a point more than four more
ordinary key models do and about a point on top of the opening; most of it is counting, and order's own share is
not shown. On the 30-second development clips the same fit adds nothing on GTZAN or MTG. Read alone, O falls from 61.4
percent of whole songs to 54.3 when it hears only the middle 30 seconds. So the chords are a lead for whole songs
and not a result: F fitted its own weights here.

## Key trial X77: the opening and the chords, frozen (Dec 22, 2026)

`kt_x77.py` (the reading, the weights' file and both tests fixed at its top before either test set was read with it).
X76's look had the shipped file, the first 20 seconds and the chord reader together at 71.6 percent of F against
66.1, with weights F fitted itself. Here the weights are frozen and the reading is scored on whole songs that did not
choose them: X38's 265 tracks (here), and the owner's library (on the owner's Mac, totals only). The steps for the
Mac are in `RUN_LATER.md`.

```bash
python kt_x77.py fit && python kt_x77.py producer      # -> x77_producer_results.md
python kt_x77.py check                                 # on the owner's Mac: what is still missing, reading no music
python kt_x77.py own && python kt_x77.py own-tables    # on the owner's Mac -> x77_own_library_results.md
```

Test 1 (`x77_producer_results.md`; 265 tracks, the shipped file right on 71.3 percent): **NOT SHOWN.** The opening and
the chords together, the measure, 72.5, +1.1 (-1.9 to +4.5). Of its parts the chords alone have 73.6, +2.3 (-0.0 to
+4.9), and the opening alone 70.6, -0.8 (-3.4 to +1.9): the opening's gain is F's own and the chords' may not be.
After this and before any library song was read with it, test 2's measure was changed to the chords alone; the file's
top says so.

Test 2, the owner's library (`x77_own_library_results.md`; 228 songs, run on the Mac on Dec 22): the chords **HELP.**
72.8 percent right against 68.9, +3.9 (+0.4 to +7.5); keys a fifth away 5.7 percent against 9.6; Apple 79.8, still 7.0
ahead (1.8 to 12.3). Both tests pooled: +3.0 (about +0.9 to +5.1). At the same number of keys shown nothing is gained (81.2 both
ways): the gain is on songs Deckie was unsure of. The opening is -3.5 there and is closed. On the first pass 49 of 251
songs could not be read, for a reason not found; run again, all were. Totals of the partial set were seen before the
full ones; nothing was changed in between.

## Key trial X78: ask the singer (Dec 22, 2026)

`kt_x78.py` (plan committed before any full song was scored; the reasons are in `docs/research/finding-home.md`). The
voice is taken out of the mix, its tune followed, and four clues read from it: the shipped file on the voice alone, the
note the tune works on, the note it rests on, and the note its lines start on. The songs are F's 829 closest calls
between a key and its fifth, where 258 of the 399 fifth mistakes are; 432 of them are sung enough to count.

```bash
python kt_x78.py read SRC DST && python kt_x78.py facts DST OUT && python kt_x78.py tables OUT   # -> x78_singer_results.md
python kt_x78.py pairs                                                                           # -> x78_pairs_results.md
```

**NOT SHOWN.** The singer beside the shipped file's lead: +0.9 (-0.7 to +2.5), and the finer ruler went down (-7.7,
-14.2 to -1.5). Alone the singer is right on 57.6 percent, the band on 66.4, the shipped file on 68.8. Where singer and
band disagree, which is on half the songs, the stated key follows the singer 36 percent of the time.

Two single clues read HELPS in the table (the voice +1.6, the starts +1.9). They are not leads: each is measured from
the lead refitted on 432 songs, which itself fell to 66.7. Against the shipped file's own pick, a check made after the
verdict, they are -0.5 (-3.5 to +2.5) and -0.2 (-3.2 to +2.8). No clue here beats the pick already made.

The office and the house: on these songs the note the tune rests on is the home note in 22 percent and its fifth in 29;
the note it works on, 20 and 28. Resting tells no more than working does. The voice comes from a separator, which leaks
and smears, and the songs were picked for being hard, so this says the clue does not help Deckie, not that singers do
not know.

Two neighbors (`x78_pairs_results.md`; a look, not a verdict): a key where the file is sure (0.71) and the pick with
its likeliest neighbor where it is not answers 75 percent of F's held-out half and holds the stated key on 82 percent of
those; one key at 0.71 answers 52 percent, right on 84. A pair says less than a key. The same rule on
the owner's library, its cuts fixed (`x78_own_library_results.md`, 228 songs): **a WIN by the plan.** An answer on 82.9
percent of songs against 60.5, holding the right key on 83.6 (78.0 to 88.6) against 81.2. In the pairs alone, 22 percent of the
songs, the right key is inside 90.2 percent of the time (81.1 to 97.8), where Apple's one key is right on 60.8.

## Key trial X79: the chords with a blend that may ship (Dec 22, 2026)

`kt_x79.py` (plan committed first; one change, marked in the file). X77's chord reader learned from CC BY 4.0 sets, but
the three numbers that blend it with the shipped file were fitted on F, whose recordings are NC, SA or ND. So the blend is
made again on songs that may be trained on, and X78's two-neighbors rule is laid on top.

```bash
python kt_x79.py fit && python kt_x79.py lean && python kt_x79.py free   # -> x79_free_songs_results.md
python kt_x79.py own                                                     # on the owner's Mac -> x79_own_library_results.md
```

Test 1, all three numbers fitted on X38's 265 tracks: **HARMS**, -1.2 (-2.2 to -0.2) on F. The two weights came out as F's
own did; the lean toward minor is the one producer's (the shipped file says minor on 67 percent of X38, the producer on
50). A look at the cause: a lean with no chords gains 0.0 on F and on X38, so X77's gain is the chords'.

The lean was then set with no labels, so that the blend says minor as often as the shipped file does over 636 open songs. With
it, a look and not a test: 68.1 on F against 66.1, +1.9 (+1.2 to +2.7), and on the half that did not choose the cuts an
answer on 76.6 percent of songs, holding the right key on 83.3 (X78's rule: 74.8 and 81.7).

Test 2, the owner's library (`x79_own_library_results.md`, 228 songs, Dec 22): **READY TO BUILD by the plan.** One key on
every song 72.4 against 68.9, +3.5 (+0.0 to +7.0; the interval touches zero, so by itself NOT SHOWN); Apple 79.8. With the rule an answer on 85.1
percent of songs, holding the right key on 84.0 (X78's rule: 82.9 and 83.6; +2.2 of all songs, -1.8 to +6.1, NOT
SHOWN). Inside its pairs the right key is one of the two 94.4 percent of the time. Apple's one key is right on 80.4 of the songs answered.

## Key trial X80: full mixes by many makers who state the key (Dec 22, 2026)

`kt_x80.py` (plan committed before any label was settled; `x80_labels.tsv` committed before any of the music was fetched).
ccMixter's remixes whose text answers a search for a key were listed (1,706), those naming one home note picked by rule
(260), and each one's words read by the assistant that ran this, with no reader's answer seen: 177 kept, 145 after a limit of ten a maker. One could not be
fetched and nine could not be decoded, which leaves **135 mixes by 54 makers**, 101 with a full key. The music was
deleted once read. Most of it is NonCommercial: for testing only, never for training.

```bash
python kt_x80.py catalog && python kt_x80.py candidates     # words only; then the labels are settled by reading
python kt_x80.py read && python kt_x80.py tables            # -> x80_mixes_results.md
```

**NOT SHOWN** alone: X79's blend 74.1 against the shipped file's 73.3, +0.7 (-2.5 to +4.3, over makers); X77's blend the same.
X77's blend over its three tests (X38, the library, this; 628 songs): +2.5 (about +0.7 to +4.3). So the chords' gain
stands, smaller than on the library.

What is shown, on the 101 full keys: the shipped file at X70's cut 83.6 percent right on 66 percent of songs (73.0 to
92.9); X78's two neighbors 85.5 on 82 percent (75.3 to 94.1); X79's rule, chords and two neighbors, 87.6 on 88 percent (77.6 to
95.8). A look after the verdict: as a share of all songs, X79's rule gives an answer holding the right key 6.9 points
more often than X78's (+2.3 to +12.1).

## Key look X81: a second reader for the tie (Dec 22, 2026)

`kt_x81.py` (no verdict; no plan). On F, X79's rule shows a pair on 967 songs and the stated key is one of the two on 776. The
first of the two is right on 69.1 percent of those. Which reader could choose better?

| tie-breaker, fitted on F in ten folds | right | minus the blend's own first pick |
|---|---:|---|
| four more models of the same kind (a second read) | 68.8 | -0.3 (-1.4 to +1.0) |
| votes of the song's pieces, and its ending | 69.2 | +0.1 (-1.0 to +1.3) |
| a specialist trained only on these close calls, the song lined up on each key | 69.8 | +0.8 (-1.8 to +3.4) |
| every reading but the opening | 70.1 | +1.0 (-1.0 to +3.1) |
| the first 20 seconds | 74.4 | +5.3 (+2.3 to +8.1) |

Only the opening helps, and it is F's habit: it lost ground on X38 (-0.8) and on the owner's library (-3.5). Six readers that hear the same
recording are all wrong together on 12.5 percent of the pairs and all right on 33. The specialist is a small linear
one on averaged pictures; a deep one with many more close calls was not tried. A tie-breaker should hear something else: the
DJ's ear, another version of the song, or a model taught on one voice over different chords.

## Key trial X82: other versions of the same song (Dec 22, 2026)

`kt_x82.py`, test 1 (`x82_other_versions_results.md`). X80's labelled mixes, each read together with up to four other
mixes of the same voice, equal say. On the 76 mixes that have one: 76.3 against 73.7 alone, +2.6 (-7.9 to +13.4): **NOT
SHOWN**. The voice alone added to the mix: -1.3 (-11.1 to +8.1), NOT SHOWN.

**The versions do not share a key.** Another mix's key is the labelled one on 16.8 percent; the gate asked for 50, so teaching by
versions does not start and the 4,401 CC BY remixes stay where they are. Checked after the verdict, because so low a number could be a
mistake in the pairing: four pairs looked up again by hand were right; two other mixes of one voice share a key 27 percent of the
time, and 46 percent where Deckie is sure of both. The labelled mixes may move more than most, since a maker who changes the
key is likelier to write it down. In nine pairs of keys the versions chose the right one eight times where Deckie's first
choice had five: too few to say anything.

Test 2, the owner's library (`x82_own_library_results.md`, Dec 23). 126 of the 228 songs have another version: 73.0 right with it against
72.2 alone, +0.8 (-1.6 to +4.0): **NOT SHOWN**; on the 26 whose length differs by 10 seconds or more, no change. These versions do share the
key far more often (70.9 percent have the labelled one, about as often as Deckie is right at all), so they are prints of one photo and
repeat its mistakes. Closed.

## Where the gap to Apple is (Dec 22, 2026; a look)

F's 3,974 songs with an Apple key, one key on every song, X79's blend against Apple: 68.3 and 70.6. By how sure the blend is:

| the blend's own probability | songs | Deckie | Apple | difference | share of the gap |
|---|---:|---:|---:|---|---:|
| under 0.35 | 341 | 28.2 | 36.7 | -8.5 (-14.1 to -2.9) | 32 |
| 0.35 to 0.5 | 700 | 45.7 | 53.3 | -7.6 (-11.3 to -4.0) | 58 |
| 0.5 to 0.65 | 707 | 60.3 | 62.2 | -2.0 (-5.1 to +1.1) | 15 |
| 0.65 and over | 2,226 | 84.0 | 83.9 | about level | -4 |

It is not one style: rock holds 37 percent of it, electronic 22, pop 11. X83 goes after the unsure songs through the chords.

## Key trial X83: better ears for the chords (Dec 22, 2026)

`kt_x83.py`, `x83_better_ears_results.md`. The chord reader taught again, on 2,700 made songs in place of 900 (M), and on the same with one
of 553 CC BY solo voices laid over half of the windows (V). On the 2,711 development clips the chords alone find the key on
50.5 percent (M), 48.4 (V) and 48.7 (X76's). M went to the test: on F, one key on every song, 68.1 against X79's 68.1,
+0.1 (-0.4 to +0.5): **NOT SHOWN**. On the unsure songs +0.4 (-1.2 to +2.1). Against Apple the picture is X79's: level up to 70
percent of songs shown, 2.3 points behind on every song.

What it says: M names 97.2 percent of the chords of held-out made songs, up from 95.5, and that bought nothing on real ones. More made
music is not the way to the unsure songs. X79's chord reader stands and is the one to build. More human labels are not
an obvious way either (X51: half of them taken away lowered nothing).

## The owner's library against Apple, with the chords (Run E, Dec 23, 2026; a look)

From `x82_own_library_results.md`, one key, 228 songs. Level with Apple up to 40 percent of songs shown (86.8 and 86.8); behind from there: 84.2 and
87.7 at 50 percent, 80.3 and 85.4 at 60, 76.4 and 84.1 at 80, 72.4 and 79.8 on every song (-7.5, -12.7 to -2.2).

- **The gap is not only in the unsure songs here**, as it was on F. Of the net 17 songs, 4 are where the blend gives under 0.5, 5 between 0.5
  and 0.65, and 8 at 0.65 and over.
- **The misses are near misses.** On the 28 songs only Apple has right, Deckie's key is a fifth away on 9, the relative on 11, the
  other mode on 6 and elsewhere on 2. Major against minor is in 17 of the 28. On F the mode is right on 81.9 percent with the chords, 83.7 for Apple: 1.8 of
  the 2.3 points between them. One lean more or less toward minor does not close it (best +0.1).
- On F, a key that is right, a fifth away or the relative: 83.8 with the chords, 84.3 for Apple, -0.5 (standard error 0.5), and level at every share of
  songs shown. A softer measure than the right key: a pick chosen by a key a fifth off can be two steps from the truth.
- The 21 full-key songs added on Dec 10: right on 12 now, 14 with the chords, 13 for Apple. X79's rule answers on 12 and holds the right key on
  9.

## Key trial X84: as many minor songs as major ones (Dec 23, 2026)

`kt_x84.py`, `x84_minor_songs_results.md`. X76's order reader learned from chord sheets of which 16 percent are minor, and X79's lean of 0.68 covers for
it. Taught again with a minor sheet in half of the draws, three seeds: on held-out sheets minor songs 66.0 right against 54.9, major 77.5 against
82.0; on the development clips the blend 63.0 against 62.3, so it went to the test. On F, one key on every song: 68.2 against X79's 68.1, +0.1 (-0.3
to +0.5): **NOT SHOWN**.

What it says. The balanced reader's own lean came out at 0.02, so the lean had been standing in for the missing minor songs, and did it as well.
The mistakes did not move: the relative 6.7 percent before and after, the other mode 3.4 and 3.4, a fifth 9.2 and 9.1. The relative is not a
mistake about major or minor so much as about home: C major and A minor have the same seven notes. Of the 28 library songs only Apple
has right, 20 are that kind (the relative 11, a fifth 9) and 6 are true major or minor (the same home, the other mode).
On the development clips, 30 seconds each, no blend reaches the shipped file alone (63.3): the chords need a whole song.

## Key look X85: how a song ends, and how it begins (Dec 23, 2026)

`kt_x85.py`, `x85_endings_look.md`, `x85_mixes_results.md`. The owner's idea: compare the last two chords with the two shown keys and break the tie.
On F's 776 pairs the last chord is one key's home chord on 51.3 percent and is right on 58.5 of them, where Deckie's first pick is right on 70.9.
A key and its relative have the same six plain chords, so fitting chords to notes says nothing there. The last chord is
home on 36.8 percent of F and on 50 to 55 percent of the open chord sheets: songs fade, or stop in the middle of a loop.

The first chord is home on 59.1 percent of F and 70 to 72 of the sheets. Given a say of 0.5 beside X79's blend, with weights from the
sheets alone, every song on F goes from 68.1 to 72.3, +4.3 (+3.3 to +5.2); the say was chosen on F. Elsewhere: X38 +0.0 (-3.4 to +3.4); X80's 135
mixes, fixed before they were fetched, 76.3 against 74.1, +2.2 (-3.1 to +7.0), **NOT SHOWN**. Openings also failed twice on
the owner's library (X63, X77). So most of the gain is F's own habit until a set that is not F says otherwise.

## Key look X86: the song beside two pure pictures (Dec 23, 2026)

`kt_x86.py`, `x86_pure_pictures_look.md`. The owner's idea: when two keys tie, set the song's whole picture beside a pure picture of each home and take
the closer. Eight ways: the home chord or a whole key played by rule; the whole picture, twelve notes, the bass, or the model's
own inner view. On F's 754 close calls the closer picture is right on 54.5 to 59.9 percent, Deckie's first pick on 68.7, and no way
adds to Deckie's lead (all eight together -1.1, -2.8 to +0.7). It is not a fault in the match: both made clips come out right all eight ways, and of three
candidates it finds the key on 95 to 97 percent of the songs Deckie is surest of. A close call is a song that looks like both.

Squashed into one bar of twelve notes (`x86_one_bar_look.md`), all time gone: the closest pure home chord is right on 57.3 percent of all F, and a small
reader taught on F's own bars on 65.6, against 66.1 for the shipped file and 68.1 for X79's blend. So nearly all the model knows is in the bar. Correcting
X79's blend with that reader gives +0.8 (+0.1 to +1.5); it learned from F itself, so X92 asks again with one that did not.
(Corrected twice on Dec 23. The first run lined every bar up on Deckie's own pick, which told the reader that pick. The second folded two rows a note from the
untuned picture, which gives a flat song's notes to the note below. The bars are now folded at each song's own tuning, from the rows that sit on a note.)

**Home is quiet when Deckie is wrong** (`kt_x86.py home`, `x86_quiet_home_look.md`; seen by eye on ten songs' bars, then counted on F). Deckie is right on 86.3 percent of
the songs whose home is the loudest note and on 5.5 of those where five or more notes are louder. Two causes, found apart:

- **The label is wrong.** Judged by the notes alone, on 212 songs (4.6 percent) the labelled key's seven notes hold at least 15 points less of the sound than the best
  seven do. 166 of them are among the 576 with a quiet home. Deckie is right on 1.9 percent of the 212 and Apple on 2.2, and both most often name one same other
  key. The notes sit a half step below the label on 69 and a half step above on 14; why is not known. Without the 212, Deckie is right on
  71.4 percent of F and Apple on 73.8: both rise, the gap stays.
- **The song hardly plays its home.** On the 287 with a quiet home whose label fits the notes, Deckie names home on 16.4 percent, Apple on 29.6, and the first chord is home on
  47.7. The open chord sheets, marked by musicians, say the same: home is as rare on 61 of 1,178 songs, and the first chord is home on 45.9
  percent of those. So what tells home there is where the song starts, not how much is played. It is X85's clue, which did not carry to the owner's library (X87).

## Key trial X87: the first chord on the owner's library (Dec 23, 2026)

`kt_x87.py`, `x87_open_sets.md`. X85's rule, frozen, with the chord sheets' shares written as whole percents. On the open sets it scores as X85 did: F +4.3
(the say was chosen there), X38 +0.0 (-3.8 to +3.8), X80's mixes +3.0 (-2.8 to +8.1). 

**The library, Run F** (`x87_own_library_results.md`): 73.2 against 72.4, +0.9 (-3.9 to +5.7): **NOT SHOWN**, closed by the plan. 16 songs put right, 14
spoiled; Apple 79.8. The first chord is home on 40.4 percent there (F 59.1, the mixes 46.5). The answer rule answers more often (89.0 against
85.1) and is right less often (82.3 against 84.0). Over the three sets that are not F, 628 songs, the rule gains 6 songs net.

A look at the same tables, after the fact. X79's blend is right, a fifth away or on the relative for 205 of the 228 songs (89.9 percent). Its largest
mistake is the relative, 27 songs, and 24 of them are among the 164 songs whose only label is Hooktheory's; on the 64 with another label
it is 3 (one-sided chance 0.025). Apple's whole lead is there too: 135 against 118 of the 164, and 47 against 47 of the 64. The two
groups differ in their songs as well as in who labelled them, so this does not say the labels are wrong; Apple agrees with them.

The broader set does not repeat that cluster. On the 3,974 songs of F that Apple read, the relative is 6.6 percent of X79's answers and 6.0 of Apple's
(a fifth 9.0 against 7.7), and it goes both ways: 113 of 2,043 major songs called the relative minor, 148 of 1,931 minor songs called the
relative major. So the lean toward minor is not what makes them there. Right, a fifth away or the relative: 83.8 against 84.3.

## Key trial X88: the song tuned first, inside the build (Dec 23, 2026)

`kt_x88.py`, `x88_tuning_in_the_build_results.md`. X64's rule (measure the song's distance from A = 440, move the note grid to match where the estimate is
clear) had been read only with the control's models. Read with the file that ships and the chord reader, on F: 68.3 against 68.1, +0.2 (-0.1 to +0.6),
**NOT SHOWN** on all songs. On the 343 songs 20 cents or more off it is +2.9 (-0.3 to +6.1). The owner wants it, it does no harm, and it is in the build plan.
Today's app tunes only its older, untrained reader (`NoteChroma.swift`), not the learned one.

## Key trial X89: loud and one-off sounds taken out of the picture (Dec 23, 2026)

`kt_x89.py`, `x89_cleaned_picture_results.md`. The owner's question: should a scream, a drum or a bass drop come out before Deckie reads? X14 had taken the drums out
in training, with no gain. Three ways at reading time, fixed first, on F: every moment held to the song's middle loudness, -0.0 (-0.3 to +0.3), **NOT SHOWN**; each note held
to its own usual top, -0.3 (-0.6 to +0.0), **NOT SHOWN**; only what comes back elsewhere in the song kept, -0.8 (-1.4 to -0.2), **HARMS**. The songs whose
home is among the eight quieter notes do not gain either (9.4 plain; 9.5, 9.2, 8.5). On a made-up loop all three do remove a scream and a drum hit, so the
cleaning works; such sounds are just not what makes Deckie wrong. The harm may mean that things that happen once carry some of the key; that was not tested.

## Key trial X90: tuning that follows the song (Dec 23, 2026)

`kt_x90.py`, `x90_drift_look.md`. X64 and X88 measure one offset for a whole song. Should it follow a song whose pitch moves? On 400 songs of F drawn at random, the offset taken from the 20
seconds around each moment spans 20 cents or more on 2.0 percent, and 50 or more on none. The plan's bar was 3 percent, so the trial stops: one offset a song is enough. The rule
works (on made songs that slide 80 cents it follows within 0.1 cent) if a set ever needs it.

## Key trial X91: the chord at section starts (Dec 23, 2026)

`kt_x91.py`, `x91_section_starts_results.md`. If the first chord says home, does the chord that lands when a new section starts? On the 287 quiet songs it is home on 25 percent, against
11 at random moments. A small say, picked on half of F, gave +0.7 (-0.0 to +1.5) on the other half and +2.3 (0.0 to +4.9) on X38. Frozen and asked of songs it
had not met, 2,711 development clips and X80's 135 mixes: -1.0 (-1.8 to -0.3), **HARMS**. The clips carry that (-1.1; the mixes +0.7, -1.5 to +3.7), and on the mixes random moments did as well. Closed.

## Key trial X92: a second opinion from twelve numbers (Dec 23, 2026)

`kt_x92.py`, `x92_twelve_numbers_results.md`. X86's one-bar reader learned from F itself and added +0.8 there. Here a reader of the same twelve notes learned only from songs a shipped model
may learn from (371 readable FMAK songs under open licences and X38's 265), its shape, say and lean chosen on those. Eight hidden numbers were taken; held out, it is right on 73.6 percent of
X38, where X79's blend gets 71.7. On F, asked once: alone 63.8 against 66.1 for the shipped file, and beside X79's blend -0.2 (-0.6 to +0.2), **NOT SHOWN**. So X86's +0.8 was F's
own habit. A reader this small comes within about two points of the shipped file, which says how much of a key is in the bar, and that Deckie already has it. Closed.

## Key trial X93: the key in the moment (Dec 24, 2026)

`kt_x93.py`, `x93_open_results.md`. A DJ needs the key where the mix happens, and a key for every 20 seconds flickers. So Deckie keeps one key for the song and shows a second only when the
song clearly and lastingly moves: two keys a step apart explain it better than one, or a part comes back moved by that step, as a lifted last chorus does. The ten numbers that weigh those
clues were fitted on 636 CC BY and CC0 songs, the bar was set on half of F. In McGill Billboard (CC0) the home note changes in 67 of 739 songs, 9 in 100, mostly up a half or a whole step.

On 456 songs of F no choice was made on, the key at the end of the song:

| songs | the key in the moment | one key a song |
|---|---:|---:|
| left alone | 66.2 | 68.0 |
| last part moved up a half step | 61.8 | 3.7 |
| last part moved up a whole step | 58.6 | 2.0 |
| 91 to 9, as in Billboard | 65.7 | 62.1 |

+3.6 (+2.2 to +4.7): **HELPS**. **What it does not do:** these changes were made, by moving the last part of the picture. On Schubert's Winterreise (CC BY 3.0, keys through time by three experts), where the
key moves about every 25 seconds and often only between major and minor, it shows no change in any of 48 recordings, so it gains nothing there. Real pop changes and Apple are Run G.
