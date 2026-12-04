# Show a key only when the mode is clear (key trial X6)

Dated Dec 4, 2026. Key trial X5 (`x5_same_songs_results.md`) found Deckie's shown keys and Apple's keys level on the
same songs (MTG, 928 clips: 69.9 against 71.2 percent right), with Deckie's commonest wrong key the right home note
in the wrong mode. This trial tests, with no retraining, rules that show a key only when the mode is clear, and a
stronger lean toward minor, as the view in `x5_view.md` (branch `key/x5-view`) proposed.
**Evaluation only: nothing that ships was changed, and nothing was fitted or tuned to these clips.**

## How it was measured

- **The rules and the measure were fixed before any score was looked at**, at the top of `kt_x6.py`, and committed
  and pushed in a commit of their own before the run (the first commit on this branch).
- **Deckie.** The reader that ships: the Swift `LearnedKey` with the published file `deckie-key-2b4fe8fa.f16`
  (SHA-256 `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d`, checked by
  `core/Tools/fetch-key-model.sh` and again by the script), through `deckie-keyparity --learned`, built from this
  branch with Swift 6.4.1 (the release toolchain for Ubuntu 24.04, its signature checked) on Linux. The tool already
  prints all 24 probabilities (six decimals), so no flag was added and nothing in `core/` changed. Every clip of
  the three sets was read once, decoded to mono 44.1 kHz as `kt_x5.py` decodes.
- **The audio**, fetched Dec 4, 2026, none committed: MTG, Zenodo 1101082 `audio.zip` (MD5
  `f490ee6c23578482d6fcfa11b82636a1`, matched) and `Beatport-EDM-Key-Dataset.xlsx` (MD5
  `fbd16ee3ff89b07db48267b8fe61554c`, matched Zenodo's); GiantSteps+, Zenodo 1095691 `audio.zip` (MD5
  `8ec9ade888d5a88ce435d7fda031929b`, matched) and `GiantSteps+.xlsx` (MD5 `79ac74fe9d192514da1ffd686226c77b`,
  matched); GiantSteps Key, the 604 files from the JKU backup, every one matched against the data set's own MD5
  list. GiantSteps+ is read from the GiantSteps Key files, as `kt.load` does, except clip 140603, which only
  GiantSteps+ has: 2,091 distinct files in all.
- **Row A** (for R2b): `kt_bench.py`'s reader A, unchanged, computed from the same decoded samples. As a check, its
  likeliest key was compared with the column "A (harmonic discount)" committed in `x_clips_*_key.tsv` (see below).
- **The untrained three-answer reader** (for R2a): its answers as committed in `three_answer_expected.tsv`.
- **Apple.** Not run here; its MTG keys are the ones recorded Oct 29 and 30, 2026 (`x_clips_mtg_key.tsv`).
- **The sheets** `x6_probs_mtg.tsv` (1,486 clips), `x6_probs_gsplus.tsv` (600) and `x6_probs_gs.tsv` (604): `id`,
  `label` (the data set's own label), `answer` (the Swift reader's own: `key`, `home`, `none`), the 24 probabilities
  named `C major` to `B minor`, and `rowA_modes` (twelve letters, C to B: `m` where row A scores that home note's
  minor key above its major key, `M` where below). Two columns beyond id, label and the probabilities: `answer`
  checks the rules' R0 against the reader, and `rowA_modes` lets R2b be remade without audio. No audio and no
  trained number is in them.
- **To remake the tables** (no audio needed): `python kt_x6.py tables`. The intervals were drawn with numpy 2.5.5.

## The tables

<!-- tables: written by kt_x6.py tables; begin -->

MTG clips: 1,270 (major-labelled 386, minor-labelled 884). GiantSteps+: 468. GiantSteps Key: 604. Intervals: paired bootstrap, 10,000 draws, seed 20261204. L's shift: +0.4120 added to the lean (55.2 to 65 percent minor), +0.3047 after the temperature.

### The check before the comparison

| Set | Figure | Letter X4 / X5 | R0 in this run | Difference |
|---|---|---:|---:|---:|
| mtg | a key shown, percent | 73.1 | 73.1 | -0.03 |
| mtg | shown keys right | 69.9 | 69.9 | +0.04 |
| mtg | R0's answer the Swift reader's own, clips | 1270 | 1270 | 0 |
| gsplus | shown keys right | 89.3 | 89.3 | -0.01 |
| gsplus | R0's answer the Swift reader's own, clips | 468 | 468 | 0 |
| gs | shown keys right | 73.1 | 73.1 | -0.02 |
| gs | R0's answer the Swift reader's own, clips | 604 | 604 | 0 |

Every figure is within 0.2 of the letter's and every answer matches.

### One row a rule

MTG, 1,270 clips with an Apple reading. Deckie and Apple are scored on the same clips: those where the rule shows a key. Wrong mode: the right home note with the wrong mode, per 100 shown keys. GiantSteps columns: the share shown, then the shown keys right (R0's: 89.3 and 73.1).

| Rule | Shown, percent of 1,270 | Clips | Deckie right | Apple right | Deckie minus Apple, points | 95 percent interval | Sign test, p | Wrong mode per 100: Deckie | Apple | GiantSteps+ shown / right | GiantSteps Key shown / right | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R0, as shipped | 73.1 | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 0.439 | 14.0 | 12.0 | 83.8 / 89.3 | 80.0 / 73.1 | neither |
| R1, clear by its own probabilities (twice the other mode) | 65.4 | 830 | 71.4 | 71.9 | -0.5 | -3.5 to +2.5 | 0.816 | 11.2 | 9.8 | 81.0 / 90.0 | 77.3 / 73.4 | neither |
| R2a, the untrained reader does not contradict | 69.5 | 883 | 71.0 | 71.5 | -0.5 | -3.4 to +2.5 | 0.824 | 12.3 | 11.0 | 82.7 / 89.9 | 78.8 / 73.5 | neither |
| R2b, row A's mode agrees | 65.3 | 829 | 72.7 | 72.0 | +0.7 | -2.2 to +3.7 | 0.687 | 10.5 | 10.6 | 81.0 / 90.5 | 77.3 / 73.9 | not behind and safer |
| R3, R1 and R2b | 60.4 | 767 | 73.1 | 72.6 | +0.5 | -2.5 to +3.7 | 0.800 | 9.4 | 9.1 | 78.8 / 90.8 | 75.2 / 73.8 | neither |
| L, lean to 65 percent minor | 73.0 | 927 | 71.1 | 72.3 | -1.2 | -4.0 to +1.5 | 0.450 | 12.6 | 11.4 | 83.3 / 90.3 | 80.0 / 73.7 | neither |
| L+R1 | 66.9 | 849 | 72.1 | 72.3 | -0.2 | -3.1 to +2.6 | 0.934 | 10.6 | 10.2 | 81.2 / 91.1 | 77.8 / 74.3 | neither |

Verdicts as fixed in kt_x6.py: ahead (difference above zero, interval above zero); not behind and safer (difference not below -1.3, and Deckie's wrong-mode errors per 100 shown keys fewer than Apple's); fails the floor (a key shown on fewer than 55 percent of the 1,270); fails the GiantSteps check (shown keys right less often than R0's on GiantSteps+ or GiantSteps Key).

### The same, by the label's mode

| Rule, clips where it shows a key | Clips | Shown, percent of the label's clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R0, major-labelled | 298 | 77.2 | 66.1 | 45.6 | +20.5 | +15.1 to +26.2 | 73 | 12 | under 0.0001 |
| R0, minor-labelled | 630 | 71.3 | 71.7 | 83.3 | -11.6 | -14.8 to -8.4 | 22 | 95 | under 0.0001 |
| R1, major-labelled | 267 | 69.2 | 68.2 | 49.8 | +18.4 | +12.4 to +24.3 | 61 | 12 | under 0.0001 |
| R1, minor-labelled | 563 | 63.7 | 73.0 | 82.4 | -9.4 | -12.6 to -6.2 | 20 | 73 | under 0.0001 |
| R2a, major-labelled | 284 | 73.6 | 67.3 | 47.5 | +19.7 | +14.1 to +25.4 | 68 | 12 | under 0.0001 |
| R2a, minor-labelled | 599 | 67.8 | 72.8 | 82.8 | -10.0 | -13.2 to -6.8 | 21 | 81 | under 0.0001 |
| R2b, major-labelled | 264 | 68.4 | 65.9 | 47.7 | +18.2 | +12.5 to +23.9 | 60 | 12 | under 0.0001 |
| R2b, minor-labelled | 565 | 63.9 | 75.9 | 83.4 | -7.4 | -10.4 to -4.4 | 20 | 62 | under 0.0001 |
| R3, major-labelled | 246 | 63.7 | 67.5 | 50.4 | +17.1 | +11.0 to +23.2 | 54 | 12 | under 0.0001 |
| R3, minor-labelled | 521 | 58.9 | 75.8 | 83.1 | -7.3 | -10.6 to -4.0 | 18 | 56 | under 0.0001 |
| L, major-labelled | 283 | 73.3 | 60.8 | 46.3 | +14.5 | +8.8 to +20.5 | 57 | 16 | under 0.0001 |
| L, minor-labelled | 644 | 72.9 | 75.6 | 83.7 | -8.1 | -11.0 to -5.1 | 25 | 77 | under 0.0001 |
| L+R1, major-labelled | 261 | 67.6 | 62.1 | 48.3 | +13.8 | +8.0 to +19.5 | 49 | 13 | under 0.0001 |
| L+R1, minor-labelled | 588 | 66.5 | 76.5 | 83.0 | -6.5 | -9.5 to -3.6 | 22 | 60 | under 0.0001 |

### Each rule against R0, in clips

| Rule | Shown keys | R0's shown keys it withholds | of those, Deckie right | Deckie wrong mode | Apple right | Keys it shows that R0 does not |
|---|---:|---:|---:|---:|---:|---:|
| R1 | 830 | 98 | 56 | 37 | 64 | 0 |
| R2a | 883 | 45 | 22 | 21 | 30 | 0 |
| R2b | 829 | 99 | 46 | 43 | 64 | 0 |
| R3 | 767 | 161 | 88 | 58 | 104 | 0 |
| L | 927 | 45 | 19 | 12 | 19 | 44 |
| L+R1 | 849 | 111 | 55 | 40 | 66 | 32 |

<!-- tables: end -->

## What can be said

**First, what these numbers can bear.** MTG is the set these ideas came from: letters X4 and X5 looked at it, and
the rules were written after reading X5's tables. Seven rules are seven looks at the same clips, with no correction
for that. A result here is a lead to check, not a confirmation; confirmation needs clips Apple has not yet read
(the GiantSteps sets, once the Mac has read them, are the next place; see the last section).

1. **No rule is ahead of Apple.** The best difference is R2b's, +0.7 points (Deckie right on 72.7 percent of the
   829 clips it shows a key on, Apple on 72.0), with a 95 percent interval from 2.2 behind to 3.7 ahead (sign test
   p = 0.69). Every rule's interval includes zero. On these clips, a rule of this kind does not put Deckie's shown
   keys ahead of Apple's.
2. **One rule is "not behind and safer", by the narrowest margin: R2b** (show a key only when the untrained row A
   agrees on its mode). Its difference, +0.7, is above -1.3, and its wrong-mode errors are 87 of 829 shown keys
   (10.5 per 100) against Apple's 88 on the same clips (10.6). The test was fixed as "fewer"; one clip is fewer,
   and no interval was fixed for that comparison, so this is a pass on the letter of the rule and a tie in
   substance. It costs 99 of the 928 shown keys (65.3 percent of songs shown instead of 73.1): 46 of those were
   right and 43 were the wrong mode.
3. **Every other rule is neither ahead nor safer.** Each one narrows the gap a little, but Apple's rate rises with
   Deckie's: the clips a rule takes away are hard for Apple too. Deckie's rate rises by 1.1 to 3.2 points, Apple's
   on the same clips by 0.3 to 1.4, so the difference moves from -1.3 to between -1.2 and +0.7, never far enough
   to be told from chance.
   - **R1** (twice as likely as the other mode): -0.5 points; wrong mode 11.2 per 100 against Apple's 9.8. Costs
     98 shown keys (65.4 percent shown); 56 of them were right.
   - **R2a** (the untrained three-answer reader does not name the other mode): -0.5; 12.3 against 11.0. Costs 45
     (69.5 percent shown).
   - **R3** (R1 and R2b): +0.5, interval -2.5 to +3.7; 9.4 against 9.1. Costs 161 (60.4 percent shown).
   - **L** (lean to 65 percent minor): -1.2; 12.6 against 11.4. Shows about as many keys (73.0 percent): it drops
     45 and adds 44, and moves right answers from major songs to minor ones (major-labelled 66.1 to 60.8 percent
     right, minor-labelled 71.7 to 75.6), as X4 and the view said a lean would.
   - **L+R1**: -0.2; 10.6 against 10.2. Costs 79 net (66.9 percent shown).
4. **None fails the floor or the GiantSteps check.** The fewest keys shown is R3's 60.4 percent, above 55. On
   GiantSteps+ and GiantSteps Key every rule's shown keys are right at least as often as the shipped reader's (89.3
   and 73.1); the gains there are small (at most 1.8 and 1.2 points), and the rules show a key on 0 to 5 points
   fewer of those clips.
5. **What lies under it.** Every rule lowers Deckie's wrong-mode errors (from 14.0 per 100 shown keys to between
   9.4 and 12.6), which is what the rules aim at; but Apple's fall on the same clips too, from 12.0 to between 9.1
   and 11.4, because the clips where Deckie's mode is unclear are largely those where the mode is unclear to Apple
   as well. Only under R2b does Deckie end with fewer than Apple, by one clip. Across every
   rule the split by the label's mode stays as X5 found it: Deckie well ahead on major-labelled clips (+13.8 to
   +20.5 points) and well behind on minor-labelled ones (-6.5 to -11.6). Two in three of these clips are minor,
   so the overall figure stays near level.

**In one line:** withholding unclear modes makes Deckie's shown keys a little more often right (69.9 to up to 73.1
percent) at a cost of up to 13 points of songs shown, but Apple, scored on the same songs, improves too, by less;
the gap closes from -1.3 to at best +0.7 points, inside the noise. No rule is ahead, and R2b is "not behind and
safer" by one clip.

## What I could not verify

- **Whether R2b's one-clip edge in wrong-mode errors is real.** No interval was fixed for that count, and with 87
  against 88 there is nothing to tell from chance.
- **Any of this on songs Apple has not been checked on.** Apple's keys exist for MTG only; the GiantSteps check
  here is without Apple (Deckie against itself).
- **Apple was not run again.** Its keys are the ones recorded Oct 29 and 30, 2026, Music Understanding of iOS 27
  in the iPad simulator; a later release may read differently.
- **The five MTG clips Apple gave no key** (ids 277874, 299040, 574896, 797707, 1077935) are left out, as in X4 and
  X5. Their rows are in `x6_probs_mtg.tsv`.
- **Row A** was checked against the committed per-clip keys as far as the sheet allows: on every one of the 2,347
  labelled clips (1,275, 468, 604) the mode row A gives on the home note of its committed likeliest key is that
  key's mode, and on twelve GiantSteps Key clips read one by one its likeliest key was the committed one. Its 24
  scores themselves are not committed, so a full match was not checked.
- **The three-answer reader** is taken from its committed Python reference (`three_answer_expected.tsv`), not run
  again; the Swift port's parity with it is D33's and was not re-checked here.
- **L is computed from the printed probabilities** (six decimals), by the exact relation between the lean and the
  probabilities, not by running the reader with a different lean. Rounding at six decimals cannot move a
  probability across 0.5 or a factor of two except in a tie closer than a millionth; I did not look for such ties.
- **The decoder.** As in X5, the clips were decoded by the trial's Python library (soundfile and soxr), not by the
  engine's own MP3 decoder; the MTG probabilities are identical to X5's on all 1,270 clips.
- **The labels** are one annotator's per set, with known errors, and mode in club music is often truly ambiguous.
  Both readers are judged against the same labels.
- **Music other than two-minute dance clips**: nothing here speaks to it.

## For the Mac: Apple on the GiantSteps clips, ready for the join

One reading serves both GiantSteps sets: they are the same recordings, so Apple reads 605 files (the 604 GiantSteps
Key clips and clip 140603, which only GiantSteps+ has). In this order:

1. **The audio.** As `README.md` in this folder says: the 604 GiantSteps Key files from
   `https://www.cp.jku.at/datasets/giantsteps/backup/<id>.LOFI.mp3` into `$DECKIE_KT_DATA/gs/audio/`, each checked
   against the data set's `md5/<id>.LOFI.md5` (its labels in `$DECKIE_KT_DATA/gs/repo`, a clone of
   `github.com/GiantSteps/giantsteps-key-dataset`); Zenodo 1095691's `audio.zip` (MD5
   `8ec9ade888d5a88ce435d7fda031929b`) unpacked into `$DECKIE_KT_DATA/gsplus/audio/`, with `GiantSteps+.xlsx`
   (MD5 `79ac74fe9d192514da1ffd686226c77b`) in `$DECKIE_KT_DATA/gsplus/`.
2. **The clip list.** From this folder: `python kt_x6.py manifest <folder>/gs_manifest.json`. It should say 605 clips.
3. **Apple's bench.** Build `tools/mubench/MUBench.xcodeproj` for the iPad simulator, as for the MTG
   clips (Apple's Music Understanding of iOS 27), install it on a booted iPad simulator (`xcrun simctl install`),
   then `xcrun simctl launch --console <simulator> io.deckie.mubench -manifest <folder>/gs_manifest.json -outdir <folder>/mu_gs`
   with full paths. About 7 seconds a clip, so a little over an hour; a stopped run can be started again with the
   same command and skips the clips already written.
4. **The sheet.** `python kt_x6.py apple <folder>/mu_gs` writes `x6_apple_gs.tsv` in this folder.

**What is needed back:** `x6_apple_gs.tsv`, one row a clip with the columns `id`, `Apple` (the key as `A minor`,
`C# major`; empty when Apple gave none) and `ranges` (how many key ranges Apple reported); Apple's key is its
longest key range, the rule used for the MTG clips (`mixer/key_outside_apple.py`). Also the `os` line of
`<folder>/mu_gs/run.json`, and the macOS and Xcode versions, so that the release read is recorded. The `id` column
joins `x6_probs_gs.tsv` and `x6_probs_gsplus.tsv` directly. Nothing else of the `.mu.json` files is needed, and none
of them, nor any audio, is to be committed.
