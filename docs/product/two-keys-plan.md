# Plan: the chord reader and two keys in Deckie (Dec 22, 2026)

A plan, not a decision. Nothing here is built. The numbers behind it are key trials X77 to X79
(`mixer/keytrial/README.md`); X79's plan ended READY TO BUILD on the owner's library.
X83 tried to better the chord reader and did not, so X79's is the one to build.

**What the DJ does: nothing.** Deckie reads the file and gives its answer. No listening check, no tap, no question.

## What changes

| | Today | After |
|---|---|---|
| Who reads the key | one model, over the whole song | the same model, plus a chord reader over the whole song, blended by three fixed numbers |
| What Deckie may answer | a key, a home note, not sure | a key, **two neighboring keys**, not sure |
| When it gives one key | probability 0.50 or more | 0.65 or more, on the blend |
| When it gives two | never | the two likeliest neighbors (a fifth away, or relative) reach 0.69 together |

On the owner's 228 songs: an answer on 85.1 percent, holding the right key on 84.0. With today's model alone, one key at
X70's cut-off of 0.71: 60.5 and 81.2. The home-note answer was not part of those trials; step 4 settles it.

## How two keys work without the DJ

- **On screen:** both codes in the key's place, likeliest first ("8A / 9A").
- **In the picks:** a song with two keys is compared under both, and **the lower of the two scores counts**. So Deckie
  offers it beside songs that fit whichever key is true. The code already compares a home note under two keys
  (`PairScoring`, D36), but takes the better of the two; for two keys the lower is the safe one.
- A key the DJ typed, or one a file's tags carry, keeps the place it has today.

## Steps

1. **Export.** `mixer/keytrial` writes the chord reader's numbers (about 275,000; about 550 KB at 16 bits) to one file, as the
   key model's are, with its SHA-256. Check that 16 bits change no answer on the 4,659 free songs.
2. **Tune.** The owner wants each song tuned before it is read (Dec 23). Measure how far the song is from A = 440 from its own
   spectral peaks (X64's rule, `kt_x64.py`), and where that estimate is clear (concentration 0.2 or more) move the note grid to
   match, for the key model and the chord reader alike. The audio is never changed. In this build it is worth +0.2 on all songs (-0.1 to +0.6, not
   shown) and +2.9 on the 7 in 100 that are 20 cents or more off (-0.3 to +6.1) (X88), so it is the first thing to drop if it costs time.
3. **Read.** `LearnedKey.swift` gains the chord reader. It uses the spectrogram already made, so no audio is decoded
   twice. New code: one small recurrent layer; the rest are layers it has. A fixture of made-up numbers checks Swift
   against Python, as today.
4. **Decide.** The blend, the two cut-offs and the pair rule, in one place. Test the home note's place first, on the free
   songs: keep it for songs that get neither one key nor two, or drop it.
5. **Write.** An optional `key_pair` block in the crate file, never beside a `key` block. Older readers ignore it.
6. **Use.** `PairScoring`, then Desk's and the booth's words, then the counts Desk reports.
7. **Prove.** Swift against Python on whole songs; the time per song before and after on the Mac and the iPad; then a
   rebuild of the owner's crate and a count of what changed.

**Stop if** Swift and Python differ on any answer, or the key step takes more than twice as long as today.

## What must be true about the numbers

- The chord reader learned only from made songs (AAM, CC BY 4.0) and chord sheets (McGill Billboard, CC0; Rock Corpus,
  CC BY 4.0), starting from Deckie's own key model. `DEPENDENCIES.md` gains the credits.
- X79's blend is used, not X77's: X77's three numbers were fitted on songs we may only test on. The two cut-offs were
  picked on those test songs. They decide when to show an answer, not what the answer is.

## The owner's to decide

1. Publish the new file as a release asset. Nothing works for testers without it.
2. "8A / 9A" on screen, or one code with a mark.
3. The lower of the two scores in the picks (the plan), or the better, as for a home note.
