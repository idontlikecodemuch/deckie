# The learned key reader against Apple on the same songs (MTG)

Dated Dec 4, 2026. Decision D38 asks that the keys Deckie shows be judged against Apple's on the same songs.
Letter X4 (`docs/research/x4-key-complete.md`) set Deckie's shown keys (the songs it answers) beside Apple's rate
over every song; those are not the same songs. This sheet puts both readers on the same clips.
**Evaluation only: no reader, threshold or model was changed, and nothing was fitted to these clips.**

## How it was measured

- **The clips.** The 1,270 GiantSteps-MTG-key clips with a plain major or minor label and an Apple reading
  (`x_clips_mtg_key.tsv`, columns `key` and `Apple`).
- **Deckie.** The reader that ships: the Swift `LearnedKey` with the published file `deckie-key-2b4fe8fa.f16`
  (SHA-256 `2b4fe8fabf4fc5bd301e04af6c136afe76399f0077984a7f5df78b0ba0b07f7d`, checked), through
  `deckie-keyparity --learned`, built from this branch with Swift 6.4.1 on Linux. Every clip was read once, whole,
  as shipped. The audio is Zenodo record 1101082's `audio.zip` (MD5 `f490ee6c23578482d6fcfa11b82636a1`, checked),
  decoded to mono at 44.1 kHz the way `kt_x4.py`'s parity run decodes it. Per clip: `x5_same_songs.tsv`.
- **The sheet's columns.** `id`, `label`, `apple` (Apple's key); `answer` (`key`, `home` for the home note only,
  `none` for not sure); `shown` (the key or the home note Deckie shows, empty when not sure); `top_key` (its
  likeliest key, shown or not); `probability` (that key's probability, the number the 0.5 threshold is applied to);
  `home_probability` (the probability of the home note: both keys on it together).
- **Apple.** Not run here. Its key for each clip is the one recorded on Oct 29 and 30, 2026
  (`docs/research/r-key-parity.md`, "Apple's framework on the outside set").
- **Right** means the home note and the mode both match the label.
- **Fixed before any score was looked at:** the clips, what right means, the main measure, the mix measure, the
  secondary tables and the check against letter X4. They are written at the top of `kt_x5.py`.
- **To remake the tables** (no audio needed): `python kt_x5.py tables`, from `x5_same_songs.tsv` and
  `x_clips_mtg_key.tsv`. The intervals here were drawn with numpy 2.5.5.

## The tables

<!-- tables: written by kt_x5.py tables; begin -->

Clips: 1,270 (major-labelled 386, minor-labelled 884). The learned reader shows a key on 928, the home note only on 125, and is not sure on 217. Intervals: paired bootstrap, 10,000 draws, seed 20261204.

### The check before the comparison

| On these clips | Letter X4 | This run | Difference |
|---|---:|---:|---:|
| a key shown, percent of songs | 73.1 | 73.1 | -0.03 |
| shown keys right | 69.9 | 69.9 | +0.04 |
| every song given a key: exact | 60.9 | 61.0 | +0.12 |
| the same, major-labelled | 59.8 | 59.8 | +0.04 |
| the same, minor-labelled | 61.4 | 61.5 | +0.14 |

Every figure is within 0.2 of letter X4's.

### The main measure: the keys Deckie shows, against Apple's keys on the same clips

| Clips where Deckie shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| At 0.5, as shipped | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |

Of the 928 clips, both readers have 554 right and neither has 172; Deckie alone has 95 and Apple alone 107.

### The mix measure: what each reader's keys are, on those same clips

| The reader's key is | Deckie: clips | percent of the clips | percent of its wrong keys | Apple: clips | percent of the clips | percent of its wrong keys |
|---|---:|---:|---:|---:|---:|---:|
| right | 649 | 69.9 |  | 661 | 71.2 |  |
| right home note, wrong mode (the error that harms a mix) | 130 | 14.0 | 46.6 | 111 | 12.0 | 41.6 |
| the relative major or minor | 44 | 4.7 | 15.8 | 54 | 5.8 | 20.2 |
| a fifth away | 61 | 6.6 | 21.9 | 54 | 5.8 | 20.2 |
| other | 44 | 4.7 | 15.8 | 48 | 5.2 | 18.0 |
| all wrong keys | 279 | 30.1 | 100.0 | 267 | 28.8 | 100.0 |

### Secondary: the clips where Deckie does not show a key

Deckie shows no key on these clips. "Deckie's likeliest key" is the key it would have named had it been made to name one.

| Deckie's answer | Clips | Deckie's likeliest key right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Home note only | 125 | 43.2 | 52.8 | -9.6 | -20.0 to +0.8 | 16 | 28 | 0.096 |
| Not sure | 217 | 33.2 | 46.5 | -13.4 | -20.7 to -5.5 | 25 | 54 | 0.0015 |
| Both together | 342 | 36.8 | 48.8 | -12.0 | -18.1 to -5.8 | 41 | 82 | 0.0003 |
| All 1,270 clips, every song given a key (letter X4's 60.9 against 65.2) | 1,270 | 61.0 | 65.2 | -4.2 | -6.9 to -1.4 | 136 | 189 | 0.0039 |

Each rate's own 95 percent interval (Wilson): home note only: Deckie's likeliest key 34.8 to 52.0, Apple 44.1 to 61.3; not sure: Deckie's likeliest key 27.3 to 39.7, Apple 40.0 to 53.2.

### Secondary: the main measure by the label's mode

| Clips where Deckie shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Major-labelled | 298 | 66.1 | 45.6 | +20.5 | +15.1 to +26.2 | 73 | 12 | under 0.0001 |
| Minor-labelled | 630 | 71.7 | 83.3 | -11.6 | -14.8 to -8.4 | 22 | 95 | under 0.0001 |

Deckie shows a key on 77.2 percent of the major-labelled clips and on 71.3 percent of the minor-labelled ones.

### Secondary: the main measure at higher thresholds

The shipped threshold is 0.5 and is not changed; these rows only ask what the same comparison reads on the clips Deckie is surer of.

| Clips where Deckie's probability is at least | Clips | Percent of all clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 (as shipped) | 928 | 73.1 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| 0.6 | 751 | 59.1 | 73.4 | 74.6 | -1.2 | -4.3 to +1.9 | 64 | 73 | 0.494 |
| 0.7 | 583 | 45.9 | 77.7 | 76.2 | +1.5 | -1.7 to +4.8 | 52 | 43 | 0.412 |
| 0.8 | 427 | 33.6 | 81.3 | 78.0 | +3.3 | 0.0 to +6.6 | 34 | 20 | 0.076 |
| 0.9 | 214 | 16.9 | 87.4 | 87.9 | -0.5 | -3.7 to +2.3 | 5 | 6 | 1.000 |

<!-- tables: end -->

## What can be said

1. **On the same songs, Deckie's shown keys and Apple's keys are level.** On the 928 clips where Deckie shows a
   key, Deckie's key is right on 69.9 percent and Apple's on 71.2 percent; the difference of 1.3 points has a 95
   percent interval from 4.3 points behind to 1.7 points ahead, which includes zero (95 clips only Deckie has
   right, 107 only Apple; sign test p = 0.44), so neither reader can be called better there.
2. **Over all songs, Apple is right more often, and Deckie answers fewer songs.** Apple names a key for every one
   of the 1,270 clips and is right on 65.2 percent; Deckie shows a key on 73.1 percent of them and declines the
   rest, and if it were made to name a key for every clip it would be right on 61.0 percent, 4.2 points behind
   Apple (interval 6.9 to 1.4 points behind; sign test p = 0.004).
3. **It cannot be said that Deckie's keys are more accurate than Apple's.** Letter X4's "69.9 against 65.2" sets
   Deckie's rate on the songs it answers beside Apple's rate on every song; the songs Deckie answers are the easier
   ones, and on those Apple is right on 71.2 percent. Nor can anything be said from this sheet about music other
   than two-minute dance clips, about the other two sets, or about a newer release of Apple's framework.

**The mix measure.** On the 928 clips Deckie has the right home note with the wrong mode on 130 (14.0 percent) and
Apple on 111 (12.0 percent). No test was fixed beforehand for that difference, so these are counts, not a finding.
The other kinds of wrong key are within 1.1 points of each other.

**What lies under the level result (secondary tables).** The two readers are level for different reasons. On the
major-labelled clips Deckie shows, Deckie is right on 66.1 percent and Apple on 45.6; on the minor-labelled ones
Deckie is right on 71.7 and Apple on 83.3. Apple answers minor on 722 of the 928 clips and Deckie on 582, where the
labels have 630. Two in three of these clips are minor, and the overall figure depends on that share: a collection
with more major songs would favour Deckie, one with more minor songs Apple. On the clips where Deckie declines,
Apple is right on about half (48.8 percent of 342) and Deckie's likeliest key on 36.8 percent; they are the hard
songs for both. At higher thresholds the comparison stays level; the row at 0.8 has an interval that touches zero
and is one of several looks, so it is not a finding.

## What I could not verify

- **Apple was not run again here.** Its readings are the ones recorded on Oct 29 and 30, 2026: Apple's Music
  Understanding of iOS 27 in the iPad simulator, the longest key range of each clip
  (`docs/research/r-key-parity.md`). The repository records that system and not the macOS version of the Mac the
  simulator ran on. A later release of the framework may read differently.
- **The other two sets** (GiantSteps+ and GiantSteps Key) have no Apple readings, so this comparison is on MTG
  only.
- **The five clips Apple gave no key** (ids 277874, 299040, 574896, 797707, 1077935) are left out, as in letters R
  and X4.
- **The labels** are one annotator's, with known errors (letter X4, section 3). Both readers are judged against
  the same labels; I did not check whether the errors fall on one reader more than the other.
- **The decoder.** The reader is the shipped Swift one, but the clips were decoded to samples by the Python
  library the trial uses (as in `kt_x4.py`'s parity run), not by the engine's own MP3 decoder. The engine's
  command was not run on these clips.
- **The small differences from letter X4** (at most 0.14 of a point; this run has 775 of the 1,270 right where
  X4's rounded figure is 60.9) are within the check's 0.2. I did not trace them to a clip; X4's figures came from
  the Python reference, this run from the Swift reader.
- **Several secondary comparisons** are shown with no correction for the number of looks. Only the main measure
  was the question.
- **Music that is not a two-minute dance clip**: nothing here speaks to it.
