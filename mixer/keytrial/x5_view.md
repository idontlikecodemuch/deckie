# What would put Deckie's shown keys ahead of Apple's: a view

Dec 4, 2026. Written by the agent that built the learned key reader (key trials X2 to X4), in answer to key trial
X5 (`x5_same_songs_results.md`). Ideas and judgment only: nothing was built, trained or run for this page, and no
score was looked at beyond X5's published tables and the X4 tables already in this folder.

Terms: the *home note* is the note a song rests on (the A of A minor); the *mode* is major or minor; a *shown key*
is one the reader is at least half sure of; the *lean* is a fixed push toward minor.

## The short answer

The two readers are level because they fail on the same thing, the mode, and settle it in opposite ways. Apple
calls most songs minor; Deckie judges each song. On a set that is two thirds minor, those two habits score the
same. To get ahead Deckie has to become better at the mode itself, or decline to name a mode it is unsure of. My
order of preference: (1) show a key only when the mode is clear, (2) average several models, (3) teach the mode
with music made by rule, whose key is known because we wrote it.

One caution first. On 928 clips a lead has to be about four points before it is more than chance (X5's interval
is 6 points wide). None of the three ideas is likely to give four points alone. And Apple has been read on one
set only, so "ahead of Apple" can be measured in one place, which every new look wears down.

## 1. Why the two are level

**They make the same kind of mistake at the same rate.** Of Deckie's 279 wrong shown keys, 130 have the right
home note and the wrong mode, and 44 more are the relative key (same notes, other mode): 62 percent of its errors
are about mode. Apple's figure is 165 of 267, also 62 percent. Both find the home note about as often. Neither
hears the mode well.

**They settle doubt differently.** Apple is right on 83.3 percent of the minor clips and 45.6 of the major ones:
when unsure it says minor. Deckie is right on 71.7 and 66.1: it does not favour either. On these clips 630 of 928
are minor, so Apple's habit earns about what Deckie's even hand earns. On a set with more major songs Deckie would
lead; on one more minor still, Apple would. The level result is partly a fact about this set's mix.

**The lean moves Deckie along that same trade, not above it.** X4 measured it: leaning to 65.6 percent minor
raised shown keys right from 69.9 to 71.2, with Apple at 72.2 on those clips. Leaning further gains minor and
loses major, clip for clip. It can make Deckie resemble Apple; it cannot make it better than Apple.

**The model has reached what its teaching can give.** Every version trained in X3 and X4 lands within a point or
so on every-song exact on MTG: human labels only 61.5, the reader's own labels only 61.5, both 61.7, both plus
1,971 club excerpts 61.4. Changing the amount and kind of audio does not move it. Three reasons, in my order of
weight:

- *Few human labels, and not of club music.* 1,129 recordings: short loops, mixed-style songs, piano. The rest of
  the teaching is keys named by Deckie's untrained reader, which cannot teach what that reader does not know, and
  its weak point is also the mode.
- *The model is small and hears about a minute at a time* (235,598 numbers). That is enough for the home note and
  probably not the limit, since more data did not help; I would not enlarge it first.
- *The labels of the test set are themselves imperfect.* They come from a shop's listings checked by annotators,
  and mode in club music is often truly ambiguous (a bass line and a stab, no third). Some share of "wrong mode"
  is a disagreement no reader can win. I do not know how large; that 172 clips defeat both readers suggests it is
  not small.

## 2. Three ways to get ahead, in my order

For all three, the same discipline: every setting is fixed from a principle or from the training side's
validation artists, never from the test clips; the measure below is written into the script before the run; and
the result is looked at once.

**The common measure.** On the MTG clips where the new reader shows a key: its percent right minus Apple's on
those same clips, with the paired interval and sign test as in X5. *Ahead* means the difference is above zero and
the interval excludes zero. *Not behind and safer* means the difference is not below X5's -1.3 and wrong-mode
errors per 100 shown keys are fewer than Apple's on the same clips. A floor, fixed now: a key is still shown on at
least 55 percent of songs, so that a reader cannot win by going silent. Second check, without Apple: shown keys
right must not fall on GiantSteps+ or GiantSteps Key.

### First: show a key only when the mode is clear

*What.* Today a key is shown when its probability reaches one half. Add one condition: the key must also be at
least twice as likely as the other mode on the same home note. Otherwise show the home note only, which the
product already does. The "twice" is fixed here, from the plain reading "clearly more likely", not tuned.

*Why I expect it to work.* It aims at the one error that makes up nearly half of Deckie's wrong keys (130 of
279), and it follows the project's rule that a missing key is better than a wrong one. It also plays to where
Deckie differs from Apple: when Deckie is sure a song is major, Apple is often wrong, because Apple leans minor.
The songs this rule removes are the ones where Deckie's mode is a coin toss.

*Cost and risk.* A few lines in the reader, no retraining, no new file. Fewer keys shown; I would guess 5 to 10
points fewer songs, but that is a guess. The real risk: X5 found that raising the overall threshold from 0.6 to
0.9 leaves the two readers level, because songs easy for Deckie are easy for Apple. This rule selects on something
different (the mode, not overall sureness), so the outcome may differ, but it may not. Also, Deckie's confidence
runs 6 to 9 points too high on MTG, so "twice as likely" will be less than twice in fact.

*How we would know.* The common measure, plus one number named in advance: wrong-mode errors among shown keys
should fall from 14.0 per 100 to under Apple's 12.0 on the same clips.

### Second: average several models

*What.* Train the same model five times from different starting numbers on the same data and average their
answers; also read each song at a few pitch shifts and average (the trial did this; the shipped reader does not,
to save time). Ship either the five files or one model taught to copy the average.

*Why.* One training run wobbles by a point or more on these sets (the club retrain moved +0.9, -0.8, -1.4 with
nothing really changed). Averaging removes that wobble; in my experience of such models it adds a point or two and
makes the confidence more honest, which matters because the half-sure threshold decides what is shown.

*Cost and risk.* Four more training runs of about an hour each. Five files are 2.4 MB and five times the reading
time (about 2.5 seconds for a two-minute song); a single copying model costs nothing at run time but one more
training step. Low risk, small gain. It will not by itself open a four-point lead, and it does not touch the
cause, the mode. It makes the first idea work better, since that rule leans on the probabilities being honest.

*How we would know.* The common measure, and the replacement rule already fixed in X4 (at the shipped reader's
share of songs shown, right more often on MTG and one other set, not more than a point worse on the third).

### Third: teach the mode with music made by rule

*What.* Write a generator that makes short club-style pieces in a chosen key: a bass line, chords or a stab, a
lead, drums, in the sparse textures where mode is hard (no third in the bass, one-chord vamps, borrowed chords).
The key is known because we chose it, so the label is exact and nobody labels anything by hand. Sounds come from
our own synthesis or from samples under CC0. Add these to the training mix.

*Why.* It is the only route I can see to exact mode labels on club-like material that fits the rules: no
hand labelling, no licence question, as many examples as wanted, and each major piece can have a minor twin that
differs only in the notes that carry the mode, which is precisely what the model fails to attend to.

*Cost and risk.* The most work of the three: a week or so to make pieces varied enough to be worth learning from.
The risk is real: a model can learn to tell generated music from recorded music and gain nothing on recordings, or
learn our generator's habits. Published work on made-up training audio is mixed for this reason. I would give it
perhaps even odds of a visible gain. It is third because of cost, not because the idea is weaker; if it works it
is the one that raises the ceiling.

*How we would know.* The common measure, and a check fixed in advance that the gain is on mode: mode right given
the home note right, on MTG, should rise; if only the generated pieces improve, it has failed.

### Two things I would do beside these

- **Decide the lean on its merits, not as a way to win.** The club share (65.6 percent minor) is from a source
  other than the test set and brings Deckie to 71.2 against Apple's 72.2 on those clips. It is a fair setting and
  still on offer. It will not put Deckie ahead.
- **Get a second set that Apple has read.** Apple's keys exist for the MTG clips only. Having the Mac read
  GiantSteps+ and GiantSteps Key once would give two more places to compare, and keep MTG from being the only
  judge of every decision.

## 3. What not to repeat

- **More audio labelled by Deckie's own reader.** 2,000 clips taught as well as the human labels; 1,971 club
  excerpts on top moved nothing; club excerpts alone were 3 to 4 points worse. More of the same is flat.
- **Pretraining without labels.** Two forms of a pitch-shift objective were tried. The first could not learn (its
  loss sat at a dead point); the second learned little and the finished model was worse (59.0 against 61.5).
  A much larger effort might differ; a quick retry will not.
- **Tuning the threshold or the temperature.** X5 shows the comparison is level from 0.5 to 0.9. The confidence
  is too high by 6 to 9 points on MTG and GiantSteps Key and too low on GiantSteps+, so no one number fixes it.
- **Leaning hard toward minor.** At 85 percent minor the reader passes the old bar and reads like Apple, major
  songs and all. It is fitting the test set's mix by another name.
- **The 49-number learned profiles.** At equal share of songs shown they were behind the small model (67.9
  against 71.7).
- **Models trained elsewhere.** The published key models that score higher were trained on data under
  non-commercial or share-alike terms, or on the very sets we test on. They are for comparison only and cannot
  ship; and a model scored on songs it learned from tells nothing.
- **Open club music with human key labels.** A wide search found club audio under open licences but no key labels
  with it. The labelled club sets are the test sets, whose audio is shop previews.
- **Copying Apple's keys as teaching.** Not tried and not worth trying: a pupil does not beat its teacher on the
  teacher's own answers, and the terms are unclear.
- **Reading X4's "69.9 against 65.2" as a lead.** As X5 says, those were different songs. On the same songs it
  was level then too (X4, section 2a: 69.9 against 71.2).
