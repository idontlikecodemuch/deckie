# Key model: what to run later, and what we know (Dec 22, 2026)

**Run G (X93, the key in the moment) waits for the owner's Mac.** Runs A to D were made on Dec 22 and Runs E and F on Dec 23; all gave totals only.

## Run G: the key in the moment, against Apple

With the Python of Run F, the music drive connected and the simulator free, from `mixer/keytrial`. Every step picks up where it stopped.

```bash
python kt_x93.py check
```

```bash
python kt_x93.py read && python kt_x93.py apple && python kt_x93.py own
```

`read` takes about 20 minutes, `apple` about two hours (an estimate from October's 0.6 s a window), `own` a minute. The first run fetches 517 MB from Zenodo. It writes
`x93_own_library_results.md`, totals only; which songs show a change, and when, stays in the private folder for the owner's ear.

## What runs A to F said (228 songs)

| Run | Question | Result | Word |
|---|---|---|---|
| A. X75 | Can the opening tell Deckie when to hide a key? | +0.0 (-5.1 to +2.9) | not shown; closed |
| **B. X77** | Do the chords make the key right more often? | 72.8 against 68.9, **+3.9 (+0.4 to +7.5)**; Apple 79.8 | **HELPS** |
| **C. X78** | When unsure, two neighboring keys? | an answer on **82.9** percent of songs against 60.5; it holds the right key on **83.6** against 81.2 | **WIN** |
| **D. X79** | Chords and two keys together, in a blend that may ship? | one key 72.4 against 68.9, +3.5 (+0.0 to +7.0); an answer on **85.1** percent, holding the right key on **84.0** | **READY TO BUILD** |
| E. X82 | Does another version of a song help? | 126 songs have one: +0.8 (-1.6 to +4.0) | not shown; closed |
| E. X82, a look | One key with the chords against Apple's | level up to 40 percent of songs shown; 72.4 against 79.8 on every song | behind |
| F. X87 | Does the first chord help? | 73.2 against 72.4, +0.9 (-3.9 to +5.7); Apple 79.8 | not shown; closed |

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
  That is the free songs. On the library it is spread over sure and unsure songs alike, and 26 of the 28 songs only Apple has right are
  near misses: a fifth away 9, the relative 11, the other mode 6.

- **As many minor songs as major ones** (X84): F +0.1 (-0.3 to +0.5). The lean was already doing that work. The relative is a mistake about home, as a
  fifth is: the same notes, another house.

- **The last two chords as a tie-breaker** (X85): right on 58.5 where Deckie's first pick is right on 70.9.
- **Tuning that follows the song** (X90): only 2 songs in 100 move 20 cents or more; one offset a song is enough.
- **A second opinion from a song's twelve notes** (X92): not shown, -0.2.
- **The chord at section starts** (X91): harms on songs it had not met, -1.0.
- **Loud and one-off sounds taken out of the picture** (X89; drums in training, X14): no gain; keeping only what repeats harms, -0.8.
- **The song beside two pure pictures of home** (X86): the closer is right on 60 of 100 close calls, Deckie's first pick on 69.

- **Every set with an Apple key, pooled** (a look, Dec 24: F's 3,974 songs and the 2,709 clips). One key on every song: today 65.1, with the chords 65.9, Apple 69.5.
  On the same songs no cut-off is clearly ahead of Apple (best: the surest 40 percent, 86.5 against 86.0, -0.3 to +1.2). One key or a pair, X79's cuts: 81.6 hold the right
  key against Apple's one key 76.5, on 72.5 percent of them.

- **The two keys of a pair trade places through the song** (a look on F, the main model on 20-second pieces, 907 pairs of five pieces or more): every piece prefers one of the two keys on 7 percent,
  four in five on 19, 60 to 80 percent on 47, about even on 26. On songs shown one key: 54, 30, 14 and 3. The winner of the vote is not a better pick: the first pick is right on 69.1 percent of the pairs
  that hold the right key, most pieces win on 65.9 (-3.2, -6.1 to -0.4). A one-sided vote is right no more often than a split one (69 and 67), and the votes add nothing to the confidence.
  On all of F, averaging 20-second pieces in place of the app's two-minute stretches: the main model alone +1.2 (+0.5 to +1.8), but with the chords +0.2 (-0.4 to +0.7).

- **A key on every segment would flicker** (a look on F, the main model on 20-second pieces, 4,153 songs of six pieces or more): one key all through on 21 percent; the middle song shows two keys and
  three changes. A piece names the song's labelled key on 56.0 percent (first 66.0, last 51.3), the whole song on 66.1; pieces sure by 0.65 are right on 68.1.

## Not started

- **Say when a song changes key, as the app does for tempo** ("128→140 BPM" only when it changes). A look, not a trial: is one key for the song far less likely than one key, then another (each 40 seconds
  or more)? Bar set on 240 songs of F, judged on 240 others with their last third moved up by hand: unchanged songs flagged 6.7 percent; a move of one half step noticed on 88, two on 82, a fifth on
  40 to 46; with the right step and place 67, 62 and 30 to 33. On all of F it flags 165 of 4,153. X93 does better: a change noticed on 94 and 85 percent of songs moved up a half and a whole step, at 3.5 percent of songs left alone. The library's labels name at most 17 songs that change key, so Run G makes its own changes.
  The crate already has `key.changes`, from an older reader, hidden since Nov 21 because it contradicts the song's key on about a quarter of songs; the picks compare whole-song keys, not the keys at
  the mix windows, though `docs/architecture/stage1-results.md` 1c asked for that. Both could use this reader.
- **Do the chords belong on club music?** A look on the same pool, X25's sorter: club -1.7 (-3.5 to +0.1), unclear +2.1 (+1.2 to +3.1), other +0.5 (-0.7 to +1.8).
  On whole club songs (429 of F: the archive's club genres or X25's sorter; half run about four minutes) -0.7 (-3.5 to +2.1); chords 68.1 against Apple 72.3 on the 408 it read.
  Clip length is not the reason: the middle two minutes of whole songs keep the chords' gain (club +1.8, -1.2 to +4.9; 1,200 others +2.6, +1.0 to +4.2).
  Leaving the chords off club songs: +0.4 (-0.0 to +0.8), seen after the fact. To see 1.5 points takes some 1,400 whole club songs; 300 bought ones would not settle it.
- **Deckie's confidence can be believed, and it is where Apple's lead lives** (a look, the same pool): sure by 90 percent or more, right on 92 (Apple 92 on the same songs); 80 to 90, 85 (84);
  70 to 80, 75 (75); 60 to 70, 65 (67); 50 to 60, 57 (62); under 50, 39 (49).
- **Apple on songs with a label it has not read**: 685 of F, X38's 265, X80's 135. On the Mac, X36's way; X36 read 3,974 in 12 hours.
- **Which way the relatives go on the library.** 27 of Deckie's 63 mistakes there name the relative key, 24 of them on the 164 songs only Hooktheory
  labels, which is also where all of Apple's lead is (135 against 118; 47 against 47 on the other 64). A look, totals only, from
  sheets already on the Mac, no drive: are they major songs called minor, or the reverse? It may point at a cause; nothing may be tuned on it.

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
2. Decided Dec 23, 2026: tune each song before it is read (X64). It is step 2 of `docs/product/two-keys-plan.md`. Inside the build it is
   worth +0.2 on all songs, not shown, and +2.9 on the 7 in 100 that are 20 cents or more off (X88).
3. Where Apple's reader exists, use its agreement as a second opinion (X57).
4. Show two neighboring keys when Deckie is unsure (X78): a WIN on the library. It needs a design for the screen.
5. Build the chord reader into Deckie (X77, X79): run D says ready. It learned only from CC BY 4.0 sets.

## If the cloud machine is gone

Making the bundle again needs everything under
`README.md`'s data section and the commands of X34, X75 and X76, then `python kt_x77.py fit`; a remade file has another
SHA-256 and would need its own test on the producer's tracks first.
