# Key model: what to run later, and what we know (Dec 22, 2026)

One run waits for the owner's Mac: Run E. It gives totals only; no song, name or path leaves the Mac, nothing is trained on
the library, and it changes nothing that ships. Runs A, B, C and D were made on Dec 22 (below).

## Run E: three questions at once (X82; needs the music drive)

1. One key against Apple's at every share of songs shown, with and without the chords, and where the gap lies.
2. A second photo: where the library holds another version of a song, does reading both help?
3. The songs added on Dec 10, with the chords.

In the environment of run B (the frozen bundle in place), in a folder with this branch's scripts:

```bash
python kt_x82.py count
```

This needs no drive. It says how many songs have another version and how many files the next step reads (at most
three a song; run B read one a song).

```bash
python kt_x82.py own
```

It writes `x82_own_library_results.md` and can be started again where it stopped. Then `tools/check-private.sh`, and
commit only that file.

**How to read it (fixed before the run).** Only question 2 has a word: HELPS if the interval is above zero. With few
songs it will be wide. 1 and 3 are looks.

## What runs A, B, C and D said (228 songs)

| Run | Question | Result | Word |
|---|---|---|---|
| A. X75 | Can the opening tell Deckie when to hide a key? | +0.0 (-5.1 to +2.9) | not shown; closed |
| **B. X77** | Do the chords make the key right more often? | 72.8 against 68.9, **+3.9 (+0.4 to +7.5)**; Apple 79.8 | **HELPS** |
| **C. X78** | When unsure, two neighboring keys? | an answer on **82.9** percent of songs against 60.5; it holds the right key on **83.6** against 81.2 | **WIN** |
| **D. X79** | Chords and two keys together, in a blend that may ship? | one key 72.4 against 68.9, +3.5 (+0.0 to +7.0); an answer on **85.1** percent, holding the right key on **84.0** | **READY TO BUILD** |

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
| **X77: chords, frozen** | 228 songs of the owner's library | 68.9 | **72.8** | **helps, +3.9 (+0.4 to +7.5)** |
| X80: chords, a blend that may ship | 135 mixes by 54 makers | 73.3 | 74.1 | not shown, +0.7 (-2.5 to +4.3) |
| X79 look: chords, a blend that may ship | 4,659 free songs | 66.1 | 68.1 | a lead only, +1.9 (+1.2 to +2.7) |
| X78: the singer alone, taken out of the mix | 432 sung close calls between a key and its fifth | 68.8 | 67.6 | not shown |

- **The chords work, by a little.** Three tests on songs from other sources give +2.5 pooled (about +0.7 to +4.3, 628 songs). The opening did
  not: its gain is a habit of the free song set.
- **The chords need whole songs.** On 30-second clips they add nothing.
- **The biggest failure is the home note, not the notes.** In about two thirds of its mistakes Deckie's key shares at
  least six of the seven notes with the right one. A fifth away is the largest single kind on the free songs (28
  percent of mistakes), and more than half of Apple's lead on the library (X66).
- **Making known clues louder does not help.** A look at 3,480 choices between a key and its fifth: the bass, the one
  note that differs and the bass's moves are each right 72 to 75 percent of the time alone, and each adds 0.1 to 0.2
  points to Deckie. In 64 percent of its fifth mistakes those clues point the wrong way too.
- **The singer does not settle it either** (X78). Nor does the song's last note (`docs/research/finding-home.md`).
- **Two neighbors when unsure work** (X78): on the library an answer on 82.9 percent of songs instead of 60.5, holding the
  right key on 83.6 instead of 81.2. A pair says less than one key, so this is not the same kind of right. On X80's
  fresh mixes: 85.5 percent of answers hold the right key on 82 percent of songs, and with the chords 87.6 on 88.
- **The lean toward minor does not travel.** Fitted on one producer it cost 3 points on the free songs (X79).

- **A second reader does not break the tie** (X81, a look): four more models, votes of the song's pieces and a specialist
  trained on close calls each add one point or less. Only the opening helps, and only on the free songs.

- **Remixes cannot teach the key** (X82): another mix of the same voice has the labelled key 17 percent of the time.
- **Better ears on made songs do not carry over** (X83): three times the made songs, F +0.1 (-0.4 to +0.5). Real voices laid over
  them did not help either.
- **The gap to Apple is in the unsure songs**: 90 percent of it on the quarter where Deckie gives its key less than 0.5.

## Not started

- **Another version as a second photo.** Where the DJ holds two versions of a song, read both. Not sized yet.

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
4. Show two neighboring keys when Deckie is unsure (X78): a WIN on the library. It needs a design for the screen.
5. Build the chord reader into Deckie (X77, X79): run D says ready. It learned only from CC BY 4.0 sets.

## If the cloud machine is gone

Making the bundle again needs everything under
`README.md`'s data section and the commands of X34, X75 and X76, then `python kt_x77.py fit`; a remade file has another
SHA-256 and would need its own test on the producer's tracks first.
