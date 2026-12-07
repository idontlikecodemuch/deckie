# Key trial X36: the dance-only lean on fresh songs, and Deckie against Apple

Dec 7, 2026. The plan is at the top of `kt_x36.py`, committed before any of these songs was sorted or read by Apple
(the cap was added after a 20-song pilot, from its timing alone). Evaluation only: nothing that ships changed, no
model was trained, no audio is kept.

## The verdict: NOT SHOWN

The shipped reader (S) with X29's dance-only lean and the club share counted outside these songs (65.6 percent
minor), against S with no rule, exact key on every scored song: **+0.1 points (95 percent interval -0.1 to +0.2)**.
The interval includes zero, so by the words fixed beforehand the rule is **not shown** to help. It is not shown to
harm either. The songs not sorted club are unchanged, as they must be.

**This is a random sample of F, stopped by its 12-hour cap.** F is the 4,659 fresh FMAK songs of key trial X35
(human-labelled Free Music Archive songs that no reader learned from). The run went through them in one seeded random
order and stopped at the cap with 3,980 done. Of those 3,980: 4 could not be decoded for the sort, and 2 were given no
key by Apple. That leaves **3,974 scored songs** (a sort and a plain key from Apple), 48.6 percent labelled minor.
Every song asked for was fetched.

Headline numbers on the 3,974 scored songs, every song given its likeliest key (exact key right, percent):

| | no rule | rule, club share 65.6 (deciding for S) | rule, club share 78.3 (counted partly on these songs' labels) |
|---|---:|---:|---:|
| S, the shipped file | 63.0 | 63.1 | 63.1 |
| E2, X34's four students together (not deciding) | 64.1 | 64.2 | 64.1 |
| Apple | 67.0 | | |

- **Few songs are sorted club: 8.3 percent (328), and 78.0 percent of them are labelled minor.** The lean moves the
  answer on very few songs: with 65.6, S's right-or-wrong changes on 4 songs (3 gained, 1 lost).
- **Apple is ahead.** On every song, Apple 67.0 against S 63.0 (-3.9 points, -5.1 to -2.8) and E2 64.1 (-2.9, -4.0 to
  -1.8). On the keys S shows (0.5; 3,043 songs, 76.6 percent), S 71.5 against Apple 73.3 on the same songs: -1.9
  (-2.9 to -0.8), behind; with the 65.6 rule, 71.6 against 73.4, -1.9 (-3.0 to -0.8). The
  lean changes none of this.
- **E2's "HOLDS" below is not the rule.** Measure 3, as the plan fixed it, compares every version with S with no
  rule. E2 is ahead of S with no rule at all (+1.0, +0.3 to +1.8), so every E2 row clears that bar. Comparing E2 with
  the rule against E2 with no rule (computed after the tables were seen, not in the plan) gives +0.1 (-0.0 to +0.3)
  with 65.6, and +0.1 (-0.1 to +0.3) with 78.3. For E2 too, the rule's own effect is not shown.


<!-- tables: written by kt_x36.py tables; begin -->

Songs of F done: 3,980 of 4,659 (**a random sample of F**: the run was stopped by its cap; the songs done are the first of F's seeded order). Sorted: 3,976; not fetched: 0; not sorted: 4. With a plain key from Apple (the scored songs): 3,974; sorted but no key from Apple: 2. Labelled minor among the scored songs: 48.6 percent. Sorted club: 8.3 percent of the scored songs (other 33.7, unclear 58.0).

Readers: S temperature 1.3522, E2 temperature 1.0341, both leaned to 55.2 percent minor; club songs leaned to 65.6 (outside-F share, deciding) or 78.3 (as fixed, counted partly on F's labels).

## Every scored song given a key (measures 2, 3 and 4)

Apple: exact 67.0 (Wilson 65.5 to 68.4); home note 69.9.

| Reader | Version | Exact (Wilson 95 %) | Minus S with no rule, points (95 %, paired bootstrap) | Club songs: minus S no rule | Not-club songs: minus S no rule | Home note | Mode right given home note: major-labelled | minor-labelled | Shown a key (0.5), % | Verdict |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---|
| S | no rule | 63.0 (61.5 to 64.5) |  | 0.0 | 0.0 | 66.3 | 93.8 | 96.3 | 76.6 |  |
| S | rule, outside-F share 65.6 (deciding for S) | 63.1 (61.6 to 64.6) | +0.1 (-0.1 to +0.2) | +0.6 | 0.0 | 66.3 | 93.8 | 96.4 | 76.5 | NOT SHOWN |
| S | rule as fixed, 78.3 (counted partly on F's labels) | 63.1 (61.6 to 64.6) | +0.1 (-0.1 to +0.3) | +0.9 | 0.0 | 66.4 | 93.6 | 96.6 | 76.8 | NOT SHOWN (not deciding) |
| E2 | no rule | 64.1 (62.6 to 65.5) | +1.0 (+0.3 to +1.8) | +0.3 | +1.1 | 67.3 | 93.0 | 97.4 | 77.9 |  |
| E2 | rule, outside-F share 65.6 (deciding for S) | 64.2 (62.7 to 65.7) | +1.2 (+0.4 to +1.9) | +1.8 | +1.1 | 67.4 | 93.0 | 97.5 | 78.1 | HOLDS (not deciding) |
| E2 | rule as fixed, 78.3 (counted partly on F's labels) | 64.1 (62.6 to 65.6) | +1.1 (+0.4 to +1.9) | +1.2 | +1.1 | 67.4 | 92.8 | 97.6 | 78.4 | HOLDS (not deciding) |

Every sorted song, with or without a key from Apple (3,976; not deciding): S with the outside-F share minus S with no rule +0.1 (-0.1 to +0.2).

## Keys shown (0.5) against Apple on the same songs (measure 1)

| Reader | Version | Songs shown a key | Reader right | Apple right | Reader minus Apple, points | 95 % interval | Only the reader right | Only Apple right | Sign test, p | Ahead? |
|---|---|---:|---:|---:|---:|---|---:|---:|---:|---|
| S | no rule | 3,043 | 71.5 | 73.3 | -1.9 | -2.9 to -0.8 | 112 | 169 | 0.0008 | behind |
| S | rule, outside-F share 65.6 (deciding for S) | 3,042 | 71.6 | 73.4 | -1.9 | -3.0 to -0.8 | 112 | 169 | 0.0008 | behind |
| S | rule as fixed, 78.3 (counted partly on F's labels) | 3,051 | 71.5 | 73.3 | -1.9 | -2.9 to -0.8 | 115 | 172 | 0.0009 | behind |
| E2 | no rule | 3,097 | 71.6 | 73.5 | -1.9 | -3.0 to -0.8 | 115 | 174 | 0.0006 | behind |
| E2 | rule, outside-F share 65.6 (deciding for S) | 3,104 | 71.6 | 73.5 | -1.9 | -3.0 to -0.8 | 116 | 175 | 0.0006 | behind |
| E2 | rule as fixed, 78.3 (counted partly on F's labels) | 3,116 | 71.4 | 73.3 | -1.9 | -3.0 to -0.8 | 118 | 176 | 0.0009 | behind |

Every scored song given a key, reader against Apple (no rule; the first Apple comparison on fresh songs):

| Reader | Songs | Reader exact | Apple exact | Reader minus Apple (95 %) | Sign test, p |
|---|---:|---:|---:|---|---:|
| S | 3,974 | 63.0 | 67.0 | -3.9 (-5.1 to -2.8) | under 0.0001 |
| E2 | 3,974 | 64.1 | 67.0 | -2.9 (-4.0 to -1.8) | under 0.0001 |

## The club-sorted songs alone

Scored songs sorted club: 328; labelled minor 78.0 percent. Apple exact on them 70.1.

| Reader | No rule | Outside-F share (65.6) | As fixed (78.3) |
|---|---:|---:|---:|
| S | 67.1 | 67.7 | 68.0 |
| E2 | 67.4 | 68.9 | 68.3 |

## Each X35 style with at least 100 scored songs

| Style | Songs | Labelled minor, % | Sorted club, % | Apple exact | S no rule | S outside-F | S as fixed | E2 no rule | E2 outside-F | E2 as fixed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Electronic | 1043 | 60.2 | 23.8 | 69.0 | 64.5 | 64.7 | 64.7 | 66.1 | 66.3 | 66.2 |
| Rock | 1005 | 45.3 | 2.4 | 62.6 | 59.0 | 59.0 | 58.8 | 59.9 | 59.9 | 59.9 |
| Pop | 636 | 37.9 | 2.7 | 70.6 | 67.3 | 67.3 | 67.3 | 67.9 | 67.9 | 67.8 |
| Folk | 402 | 33.3 | 0.2 | 61.4 | 57.7 | 57.7 | 57.7 | 60.9 | 60.9 | 60.9 |
| Experimental | 158 | 53.8 | 3.2 | 58.9 | 57.6 | 57.6 | 58.2 | 57.0 | 57.6 | 57.6 |
| Instrumental | 151 | 47.0 | 0.7 | 74.2 | 70.2 | 70.2 | 70.2 | 72.2 | 72.2 | 72.2 |
| International | 102 | 69.6 | 1.0 | 68.6 | 63.7 | 63.7 | 63.7 | 61.8 | 61.8 | 61.8 |
| Hip-Hop | 101 | 65.3 | 12.9 | 61.4 | 55.4 | 55.4 | 55.4 | 51.5 | 51.5 | 51.5 |

## How the sort lines up with the archive's own genre (every sorted song)

| Style (X35, the archive's first genre) | Songs | Club, % | Other, % | Unclear, % |
|---|---:|---:|---:|---:|
| Electronic | 1043 | 23.8 | 8.1 | 68.1 |
| Rock | 1005 | 2.4 | 66.9 | 30.7 |
| Pop | 636 | 2.7 | 31.4 | 65.9 |
| Folk | 404 | 0.2 | 27.7 | 72.0 |
| Experimental | 158 | 3.2 | 16.5 | 80.4 |
| Instrumental | 151 | 0.7 | 16.6 | 82.8 |
| International | 102 | 1.0 | 51.0 | 48.0 |
| Hip-Hop | 101 | 12.9 | 30.7 | 56.4 |
| Jazz | 70 | 4.3 | 52.9 | 42.9 |
| Blues | 69 | 0.0 | 31.9 | 68.1 |
| Soul-RnB | 55 | 18.2 | 36.4 | 45.5 |
| Classical | 51 | 0.0 | 25.5 | 74.5 |
| none | 46 | 6.5 | 45.7 | 47.8 |
| Country | 34 | 0.0 | 44.1 | 55.9 |
| Old-Time / Historic | 24 | 0.0 | 33.3 | 66.7 |
| Easy Listening | 16 | 12.5 | 0.0 | 87.5 |
| Spoken | 11 | 0.0 | 18.2 | 81.8 |

## The verdict, by the plan

S with the rule and the outside-F share (65.6), measure 3: **NOT SHOWN**. Beside it, not deciding: S with the rule as fixed (78.3, counted partly on these songs' labels) NOT SHOWN; E2 with the outside-F share HOLDS; E2 as fixed HOLDS. These are on a random sample of 3,980 of F's 4,659 songs.

<!-- tables: end -->

## Also computed after the tables were seen (not in the plan)

The rule's own effect on the same reader: with the rule minus without, paired bootstrap over the scored songs
(10,000 draws, seed 20261206).

| Reader | Club share | All 3,974 songs, points | Club-sorted songs only (328), points | Songs whose right-or-wrong changes |
|---|---|---|---|---|
| S | 65.6 | +0.1 (-0.1 to +0.2) | +0.6 (-0.6 to +1.8) | 4 (3 gained, 1 lost) |
| S | 78.3 | +0.1 (-0.1 to +0.3) | +0.9 (-1.5 to +3.4) | 17 (10 gained, 7 lost) |
| E2 | 65.6 | +0.1 (-0.0 to +0.3) | +1.5 (-0.3 to +3.4) | 9 (7 gained, 2 lost) |
| E2 | 78.3 | +0.1 (-0.1 to +0.3) | +0.9 (-1.8 to +3.7) | 19 (11 gained, 8 lost) |

## Expected beforehand, and what happened

| Expected (written in the plan) | What happened |
|---|---|
| About 5 to 15 percent of F sorted club | 8.3 percent. Right. |
| Club songs about 60 to 70 percent minor by label | 78.0 percent. Wrong: more minor than expected, close to X29's 78.3. |
| With 65.6, club songs gain 0 to 2 points and all songs 0.0 to 0.3; measure 3's interval includes zero: NOT SHOWN | Club songs +0.6, all songs +0.1 (-0.1 to +0.2): NOT SHOWN. Right. |
| The 78.3 version gains a little more on club songs, with a chance of losing on major club songs | Club songs +0.9 against +0.6, but 7 songs lost against 1 at 65.6. Roughly right; neither is shown. |
| Apple ahead of S and E2 on every song by 3 to 8 points | S -3.9, E2 -2.9. Right for S; E2 slightly closer than expected. |
| S level with or behind Apple on the keys shown | Behind: -1.9 (-3.0 to -0.8). |
| The lean will not change the Apple comparison | It did not (-1.9 with and without). Right. |
| Most club-sorted songs Electronic by the archive's genre; under a third of Electronic sorted club | 248 of the 328 club songs are Electronic, 23.8 percent of Electronic's 1,043. Right. |

Not expected: most of F is sorted unclear (58.0 percent); YAMNet's style classes give low scores on much of this
music, so neither group reaches twice the other.

## What is not known

- **The other 679 songs of F.** The run was stopped by the cap. The songs done are the start of a random order, so
  they are a random sample, but the numbers are not all of F.
- **Whether the rule would help on a library of club music.** Here only 8 percent of songs are sorted club, so even
  a real gain on them would barely move the whole. On the 328 club songs alone, every interval includes zero. A test
  set that is mostly club music is needed to say more.
- **Candidate A of X29** (three fresh trainings of the teacher recipe, with the rule) was not made; deferred.
- **Apple in the simulator.** Apple's keys were read by Music Understanding in the iOS simulator on this Mac
  (`tools/mubench`, unchanged), not on a device.
- **YAMNet here and in X25.** The sort used the published YAMNet in TensorFlow, as X25 did, but the two runs were not
  compared clip by clip.
- **How FMAK's people labelled the keys.**
- **F is not untouched.** X35 had already scored S and E2 on these songs, with no rule and with another rule. The
  dance-only rule, sorter and thresholds were fixed before F existed. The 78.3 share was counted partly on these
  songs' labels (231 of its 253 songs are in F) and does not decide.
