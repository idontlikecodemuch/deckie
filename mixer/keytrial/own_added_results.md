# Songs added to the owner's library on Dec 10, 2026: a first look at the key readers (Dec 13, 2026)

Written from `kt_own_added.py` (its plan was committed before any of these songs was matched or read). Totals and
percentages only; every per-song file stays in the private folder on the owner's Mac. Evaluation only: these songs
are never used to train or tune anything, and no rule, threshold or setting was changed after a number was seen.

**No verdict.** 21 songs with a full key is far too few to decide anything. The numbers below are a first look, and
the intervals (95 percent, bootstrap over songs, 10,000 draws, seed 20261204) are wide: most of them span 30 to 40
points.

## The songs

- 242 music files were added, all different files. 2 had no " - " between artist and title in the file name and
  were left out, so 240 were matched.
- 57 matched a list entry made by people under key trial X30's strict rules, and 30 more only under its loose rules
  (counted, never scored: mostly a different artist credit, a few with version words).
- 28 of the 57 were already in X30's scored set and were left out: 7 are the same file, 21 are another copy of a
  song X30 already scored.
- 4 were left out because two lists give them different keys.
- **25 songs were scored**: 21 with a full key (8 of them labelled minor) and 4 with a home note only. 3 are on more
  than one list.

| Labels from | Full key | Home note only |
|---|---:|---:|
| KeyFinder | 11 | 0 |
| open lists (Billboard, Rock Corpus) | 1 | 2 |
| Isophonics | 0 | 0 |
| Hooktheory only | 9 | 2 |
| All | 21 | 4 |

Every scored song was read by the shipped file and given a key by Apple (Apple read all 25 in place in the
simulator; nothing was copied). YAMNet sorted the 21 full-key songs club 7, other 8, unclear 6 (reported only).

## The full-key songs

"Shown" means the shipped file is sure enough to show its key (probability at least 0.5), as the app does.

### All 21

| Measure | Songs | Shipped file, percent (interval) | Apple, percent (interval) |
|---|---:|---:|---:|
| Exact key, every song | 21 | 57.1 (38.1 to 76.2) | 61.9 (42.9 to 81.0) |
| Exact key, the songs the shipped file shows a key | 17 | 52.9 (29.4 to 76.5) | 64.7 (41.2 to 88.2) |
| Home note, every song | 21 | 71.4 (52.4 to 90.5) | 76.2 (57.1 to 95.2) |
| Share shown a key | 21 | 81.0 (61.9 to 95.2) | |

The shipped file minus Apple, exact key: -4.8 points on every song (paired interval -23.8 to +14.3; the shipped
file alone right on 2 songs, Apple alone on 3) and -11.8 on the shown songs (-35.3 to +11.8; 1 against 3).

### Without the Hooktheory-only songs (12)

| Measure | Songs | Shipped file, percent (interval) | Apple, percent (interval) |
|---|---:|---:|---:|
| Exact key, every song | 12 | 58.3 (33.3 to 83.3) | 66.7 (41.7 to 91.7) |
| Exact key, the songs the shipped file shows a key | 10 | 60.0 (30.0 to 90.0) | 70.0 (40.0 to 100.0) |
| Home note, every song | 12 | 75.0 (50.0 to 100.0) | 75.0 (50.0 to 100.0) |
| Share shown a key | 12 | 83.3 (58.3 to 100.0) | |

The shipped file minus Apple: -8.3 points on every song (-25.0 to 0.0) and -10.0 on the shown songs (-30.0 to
0.0). The two readers differ on one song only, which Apple has right.

### The KeyFinder songs alone (11)

| Measure | Songs | Shipped file, percent (interval) | Apple, percent (interval) |
|---|---:|---:|---:|
| Exact key, every song | 11 | 54.5 (27.3 to 81.8) | 63.6 (36.4 to 90.9) |
| Exact key, the songs the shipped file shows a key | 9 | 55.6 (22.2 to 88.9) | 66.7 (33.3 to 88.9) |
| Home note, every song | 11 | 72.7 (45.5 to 100.0) | 72.7 (45.5 to 100.0) |
| Share shown a key | 11 | 81.8 (54.5 to 100.0) | |

The same single song separates the two readers here.

## The home-note songs (4)

Home note right: the shipped file 3 of 4, Apple 2 of 4.

## In plain words

On these few new songs Apple is right a little more often than the shipped file, in every slice, but by one to
three songs, and the two are right or wrong on the same songs nearly every time. Both get the home note (the note a
song comes back to) right more often than the whole key, which means some misses are the right note in the wrong
mode (major for minor or the reverse). Both readers score lower here than on X30's 228 full-key songs of the
owner's (there Apple was right on 79.8 percent, and the shipped file on 75.4 percent of the keys it shows); with 21
songs that may be chance.

## What could not be verified

- **Matching by file name.** These songs are in no crate file, so artist and title came from the file name alone,
  not from tags or a person checking. A file name can carry a wrong or shortened artist credit, and X30's
  version-word rule only sees what the name says: a remaster, a re-recording or a different mix that the name does
  not mention would be scored as the listed recording. Lengths were checked only where the list gives one (5 songs).
- **Whether a disc is a continuous DJ mix.** Some of the added collections are on more than one disc. If a disc is
  a mixed set, its tracks may start or end blended into the next, or be cut short, and a reader then hears parts of
  other songs. This was not checked by listening.
- **Tiny counts.** 21 full-key songs, 12 outside Hooktheory, 11 KeyFinder, 4 home-note songs. One song moves a share
  by 5 to 25 points. The intervals are wide and the sign tests far from small; nothing here is a finding.
- **The labels themselves.** As in X30, the lists' keys are taken as right; they are people's labels for the
  original recordings and were not checked by ear against these files.
