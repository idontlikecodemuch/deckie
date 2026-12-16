# The case for teaching the key reader on bought chart recordings

Dated Dec 16, 2026. Written for the owner, and for the attorney the owner asks. Not legal advice: it states what
was measured, what would be bought, and the questions only an attorney can answer. It builds on two earlier
pages, `key-labelled-music.md` (Dec 6) and `key-labelled-compilations.md` (Dec 7); their counts and prices are
used here unchanged. Nothing was bought and no audio was fetched for this page.

Words used here. A song's **key** is its **home note** and its **mode** (major or minor). A key **a fifth away**
has the right mode and a home note seven semitones off; it is the mildest miss for mixing. **Chart music** means
bought pop, hip-hop, R&B, rock and soul, as against club music and the free music Deckie was taught on.

## 1. The decision asked for

Deckie's key reader has only ever learned from recordings under CC BY, CC0 or public-domain terms, and by the
decision of Dec 7, 2026 bought music is for testing only. The request is to put three questions to the attorney
(section 4) and, if the answers allow, to change that rule for **one small trial whose model never ships**
(section 5). Shipping a model taught on bought recordings is a second, later decision and is not asked for here.

## 2. Why now: what the last ten trials found

**The gap that is left is on chart music, and it is one kind of mistake.**

| Music | Deckie right | Apple right | Gap |
|---|---:|---:|---:|
| 30-second clips of bought music (GTZAN, 836) | 67.8 | 69.1 | 1.3 |
| Fresh Free Music Archive songs (3,974, corrected labels) | 67.6 | 70.6 | 3.0 |
| The owner's library (228 songs with a key set by people) | 68.9 | 79.8 | 10.9 |

On the owner's library (key look X66) the gap splits like this:

| The key given is | Deckie | Apple | Of the gap |
|---|---:|---:|---:|
| a fifth away | 9.6 | 3.5 | 6.1 |
| the relative key | 10.5 | 9.2 | 1.3 |
| the other mode, same home note | 2.6 | 0.9 | 1.7 |
| other | 8.3 | 6.6 | 1.7 |

Deckie gives a key a fifth away on 7.6 to 9.6 percent of songs on every set, public or private. Apple does so on
6 to 8 percent of the public sets and on 3.5 percent of the owner's library. So chart music is not harder for
Deckie; Apple knows where home sits in chart songs and Deckie was never shown such songs with their keys. That
last sentence is a reading of the counts, not a measured fact.

**Everything inside today's rules has been tried.** Each line is a trial with its plan fixed beforehand:

| Tried | Result (points of right keys) |
|---|---|
| Apple's keys as the teacher on free music (X58) | no better than Deckie teaching itself (+0.1) |
| People's labels on the same free music (X59) | not shown (-0.2) |
| A model twice as wide (X60) | not shown (0.0) |
| Training without dropout (X61) | harms (-0.8) |
| Weighing a song's opening (X63) | +4.1 on free music, not shown on the owner's library (-1.8) |
| Moving the grid to the song's tuning (X64) | helps a little (+0.4) |
| Teaching on off-pitch audio (X65) | not shown (+0.4) |
| Hiding likely fifth mistakes (X67) | fewer fifths shown, more of the worse mistakes |
| A reader built on open chord sheets of chart songs (X67) | 52 percent alone, adds nothing |
| Made-up songs with a known home (X37, earlier) | learned the made songs, carried nothing to recordings |

**The one thing that moved a number was labels by people on the kind of music being read.** Key trial X62 put
1,395 club clips labelled by experts into training: +2.4 points on GiantSteps Key, a club test set, against the
control (+0.6 to +4.2), and +3.6 by that set's first labels (+2.0 to +5.3).

## 3. The doubts, stated plainly

- **More labels alone do little.** X59 added people's labels on free music and gained nothing. X62's gain over
  the model simply hearing the same clips with its own answers was not shown (+1.2, -0.4 to +2.8). An earlier
  learning curve gave about one point for ten times the labels. The case rests on the music being of a kind
  Deckie has not heard, not on the count.
- **The chart songs that can be bought with usable labels are older than the gap.** The open-label lists are US
  chart pop, rock and soul of 1958 to 2005. Most of the gap on the owner's library is on songs labelled by
  Hooktheory (Deckie 68.9, Apple 82.3 on those 164; 68.8 against 73.4 on the other 64), and Hooktheory's songs
  cannot be trained on by its terms. Whether older chart music teaches what is missing is not known.
- **Most open labels give the home note only.** Of the 926 open-label songs 140 have a full key and 677 the home
  note only. A fifth mistake is a home-note mistake, so these labels aim at the right thing, but the mode would
  be read from the annotators' chords or left open in training.
- **My guess at the size, no more than a guess:** +2 to +4 points on chart music if it behaves like X62, and it
  may be nothing.

## 4. The questions for the attorney

The facts each needs are in `key-labelled-music.md` (store terms, section 1) and `key-labelled-compilations.md`
(each list's terms).

1. **Recordings.** The owner buys a recording lawfully. Deckie computes a spectrogram from it, trains a model on
   that, and keeps or deletes the audio; no audio and no spectrogram ever leaves the owner's machine. May that
   model's numbers ship in a commercial app? Does the answer differ between
   (a) a CD bought new or second-hand, which carries no online terms, and
   (b) a download, where the store's terms speak to it: Apple's say content may not be used "to train, fine-tune,
   or improve any artificial intelligence model", Qobuz restricts use "in connection with artificial intelligent
   technologies", Bandcamp licenses "solely for personal, non-commercial use", and Beatport's could not be read?
2. **A model that never ships.** The same use, for a trial only: the model is trained to measure whether the
   purchase is worth making, is scored, and is deleted or kept private. Is that use allowed where shipping is
   not, and for CDs and downloads alike?
3. **Label lists with no licence.** The KeyFinder list (1,000 club tracks, a copyright line only), Isophonics
   and the Robbie Williams set state no licence. Their content is facts: this recording is in this key. May
   such a list be used as training labels for a model that ships? It is published from the UK; does a database
   right matter for an app sold there and in the EU?
4. **What reduces the risk.** Does it help to delete the audio once the spectrogram is made, to keep proof of
   purchase for every recording, to disclose the training sources as Deckie already does (decision D15), or to
   limit training to recordings bought on CD?

**Two things that may not need the attorney.** The KeyFinder list's author publishes it beside an open-source
program; a short written permission from him to use the keys as training labels would settle question 3 for
the pile that matters most to DJs. And music made to be licensed, with the composer's own key attached and
terms that allow training, would sidestep question 1 altogether; whether such chart-style music exists in
useful amounts has not been researched.

## 5. If the answers allow a trial: buy little, seal a test first

What could be trained on, from the earlier sorting:

| Pile | Songs left to find | Full key | Stands in the way |
|---|---:|---:|---|
| Open labels (McGill Billboard CC0, Rock Corpus CC BY 4.0): chart pop, rock, soul | 894 | 140, and 677 with the home note only | question 1 |
| No licence stated (KeyFinder, Isophonics, Robbie Williams): 980 of them club music | 1,158 | 1,127 | questions 1 and 3 |
| Hooktheory only | 14,471 | 11,361 | not trainable as its terms are written |

The whole of the first two piles is about 2,100 songs and $2,100 to $3,000. The trial needs far less:

1. **Buy a first batch of about 400 songs for about $500**, on CD where the attorney prefers it: roughly half
   chart songs with open labels, half KeyFinder club tracks if question 3 allows them.
2. **Before anything is trained, set a third aside at random as a sealed test** and never train on it. With the
   owner's 228 library songs that makes a chart-and-club test of about 360 songs, enough to show a gain of about
   two to two and a half points between two models read on the same songs.
3. **One trial, its plan committed first:** today's training recipe with the other two thirds added as
   people-labelled recordings, four models against the control's four. The measure is the right key on the
   sealed test and the owner's library together; the share of keys a fifth away is reported beside it.
4. **Then decide.** If it helps, the rest of the purchase and the shipping question (question 1 in full) are
   worth their cost. If it is not shown, buying stops at about $500 and the bought songs remain a test set,
   which the Dec 7 decision already allows.

## 6. If the answer is no

Nothing that ships changes, and these stand:

- Where Apple's reader is there, Deckie shows a key only where the two agree: 83.4 percent right on 76.8 percent
  of the owner's songs (X57).
- Where it is not, Deckie alone shows a key on 85.5 percent of the owner's songs and 75.4 percent of those are
  right. On the club test sets, by the experts' sheets, about 79 percent of the keys the best unshipped reader
  shows are right.
- Counting keys that mix (right, a fifth away or the relative key) Deckie is at 89.0 percent on the owner's
  library against Apple's 92.5.
- Bought music can still be bought for testing, which makes every later number on chart music surer.

## Sources

Key trial results in `mixer/keytrial/` (README sections X57 to X67 and the results files they name). Lists,
prices and terms: `docs/research/key-labelled-music.md` and `docs/research/key-labelled-compilations.md`, which
link every source they read.
