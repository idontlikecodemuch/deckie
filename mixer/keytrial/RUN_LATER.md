# Key model: what to run later, and what we know (Dec 22, 2026)

Three runs wait for the owner's Mac. All give totals only; no song, name or path leaves the Mac, and nothing is
trained on the library. Neither changes what ships.

| Run | Question | Needs | Time |
|---|---|---|---|
| **A. X75** | Can a song's opening tell Deckie when to hide a key? | The Mac. **No music drive**: it reads sheets saved by earlier runs | About a minute |
| **B. X77** | Do the song's chords make the key right more often? | The Mac, **the music drive**, and the file `x77_bundle.npz` | Not timed on the Mac; it can be stopped and started again |
| **C. X78** | When unsure, is it worth showing two neighboring keys? | The Mac. **No music drive** | About a minute |

## Before you start (once)

1. On the Mac, in the Deckie checkout, make a folder with this branch's scripts. It finds the private folder of the
   main checkout by itself.

```bash
git fetch origin claude/dreamy-bell-fhxee0 && git worktree add ../deckie-keytrial origin/claude/dreamy-bell-fhxee0
```

2. Go to it, in the Python environment the earlier library runs used.

```bash
cd ../deckie-keytrial/mixer/keytrial
```

3. For run B, that environment also needs PyTorch.

```bash
python -m pip install torch soundfile soxr
```

4. For run B, put `x77_bundle.npz` in the private folder, in `x77/` (`.scratch/key-own-library/x77/` in the main
   checkout), or name its place in `KT_X77_BUNDLE`. It holds trained numbers, so it is not in the repository; it was
   handed to the owner on Dec 22, 2026. The script refuses any other version of the file (the SHA-256 is pinned in
   `kt_x77.py`).

## Run A: the opening as doubt (no drive)

```bash
python kt_x75.py own
```

It writes `x75_own_library_results.md`. Expect little: on the producer's 265 tracks the same score was worth +0.5
(-3.1 to +3.6).

## Run C: two neighbors when unsure (no drive)

```bash
python kt_x78.py own
```

It writes `x78_own_library_results.md`.

## Run B: the chords (drive connected)

1. See what is missing. This reads no music.

```bash
python kt_x77.py check
```

2. Try five songs.

```bash
python kt_x77.py own --limit 5
```

3. Read the rest. If it stops, run it again and it carries on.

```bash
python kt_x77.py own
```

4. Make the totals.

```bash
python kt_x77.py own-tables
```

It writes `x77_own_library_results.md`. Then, for all runs, `tools/check-private.sh`, and commit only the
results files.

## How to read the results (fixed before the runs)

| Run | Look at | It goes further if |
|---|---|---|
| A | Table A, first row, "difference" | the verdict is HELPS |
| B | Table A, the CHORDS row, "minus the shipped file" | the verdict is HELPS; or it is above +1 and, joined with the producer's test (+2.3), the interval is above 0 |
| C | Table A, second row | the last line says WIN: the answers hold the right key on 80 percent or more, and at least ten points more songs get one |

The library has 228 songs that count, so an interval is four or five points either way. NOT SHOWN means too few songs to say, not
that it failed. Each run is made once; the weights are not changed after looking. If B goes further, the next step is
building the chord reader into Deckie and testing it there, not shipping it.

## What we know so far

Percent of songs with the right key. Each row's own comparison is in its results file.

| Test | Songs | Deckie now | With the idea | Word |
|---|---:|---:|---:|---|
| X74: each candidate's note played under the song | 4,659 free songs | 66.1 | 65.1 | harms |
| X74: which lined-up picture is closest to known songs | 4,659 free songs | 66.1 | 66.4 | not shown |
| X76: chords in order, weights from short clips | 4,659 free songs | 66.1 | 65.9 | harms |
| X76 look: chords, weights from these same songs | 4,659 free songs | 66.1 | 67.8 | a lead only |
| X76 look: opening and chords, weights from these same songs | 4,659 free songs | 66.1 | 71.6 | a lead only |
| **X77: chords, frozen** | 265 producer's tracks | 71.3 | **73.6** | not shown, +2.3 (-0.0 to +4.9) |
| X77: opening and chords, frozen (that test's measure) | 265 producer's tracks | 71.3 | 72.5 | not shown, +1.1 (-1.9 to +4.5) |
| X77: opening, frozen | 265 producer's tracks | 71.3 | 70.6 | not shown, -0.8 (-3.4 to +1.9) |
| X78: the singer alone, taken out of the mix | 432 sung close calls between a key and its fifth | 68.8 | 67.6 | not shown |

- **The chords are the lead.** They held up on songs from another source. The opening did not: its gain is a habit of
  the free song set, as X63 found on the library.
- **The chords need whole songs.** On 30-second clips they add nothing.
- **The biggest failure is the home note, not the notes.** In about two thirds of its mistakes Deckie's key shares at
  least six of the seven notes with the right one. A fifth away is the largest single kind on the free songs (28
  percent of mistakes), and more than half of Apple's lead on the library (X66).
- **Making known clues louder does not help.** A look at 3,480 choices between a key and its fifth: the bass, the one
  note that differs and the bass's moves are each right 72 to 75 percent of the time alone, and each adds 0.1 to 0.2
  points to Deckie. In 64 percent of its fifth mistakes those clues point the wrong way too.
- **The singer does not settle it either** (X78). Nor does the song's last note (`docs/research/finding-home.md`).
- **Two neighbors when unsure look useful** (X78, a look on the free songs): an answer on 75 percent of songs instead of
  52, holding the right key on 82 percent instead of 84.

## Not started

- **The listening check.** Deckie plays the home notes of its two or three likeliest keys under an unsure song and the
  DJ taps the one that fits. With a perfect ear and three choices, about 82 percent of the free songs would be right;
  with an ear right nine times in ten, about 78. It needs a small page and a few listeners. Which part of the song to
  play is open: the loudest part was the worst for the model, and the opening's lead may be the song set's own.

- **Swap the furniture.** One vocal over different chords: what stays put is home. The open vocals site ccMixter lists
  about 1,480 voice-only uploads and 4,401 remixes marked CC BY, which the repository's rules let us train on. Few state a key (80 of
  the voices), so the training would have to work without labels.
  Deckie already names the home note of a clean solo voice on 80 percent of 69 such recordings (62 on the 32 not by one
  prolific singer), so the voice does carry home.

## Decisions waiting for the owner

1. Ship the stricter cut-off of 0.71 (X70): on the library a key on 60.5 percent of songs, 81.2 percent of them right,
   level with Apple's 79.8 on every song.
2. Ship the tuning step for songs off concert pitch (X64): about +0.4.
3. Where Apple's reader exists, use its agreement as a second opinion (X57).
4. Show two neighboring keys when Deckie is unsure (X78). It has not been tried on the library.

## If the cloud machine is gone

Runs A, B and C need only the branch, the bundle and the Mac. Making the bundle again needs everything under
`README.md`'s data section and the commands of X34, X75 and X76, then `python kt_x77.py fit`; a remade file has another
SHA-256 and would need its own test on the producer's tracks first.
