# Three ideas for making Deckie's shown keys right more often than Apple's on the same songs

Dated Dec 4, 2026. **Ideas only: nothing here was built or run.** Every figure is from
`x5_same_songs_results.md` or the letter named beside it. Not legal advice.

## What the tables say first

- **Where Apple wins is the mode on minor songs.** On the 928 clips Deckie shows, 107 are right only for Apple, and
  95 of those are minor-labelled. Deckie is ahead by 20.5 points on the major-labelled clips and behind by 11.6
  on the minor-labelled ones. Deckie answers minor on 582 clips, the labels have 630, Apple answers minor on 722.
- **Deckie's commonest wrong key is the right home note with the wrong mode**: 130 of its 279 wrong keys.
- **Declining more by the reader's own probability does not open a gap.** At 0.6, 0.7, 0.8 and 0.9 the two stay
  level: the songs Deckie is surest of are easier for Apple too. Letter X2's curves show the same (section 4.1).
- **So the lever is the mode**, either by not showing a key when the mode is in doubt (ideas 1 and 2) or by
  reading the mode better on the music at hand (idea 3).

## Idea 1. Show the home note when the model itself is undecided on the mode

- **What.** Keep the 0.5 rule, and add one: a key is shown only when it is at least twice as likely as the other
  key on the same home note (its probability is at least two thirds of `home_probability`). Otherwise Deckie shows
  the home note. The "twice" is chosen here from first principle, not from any clip; whoever runs this may choose
  another number, before looking.
- **Why it could work.** It aims at the 130 wrong-mode keys and nothing else. If every one of them became a home
  note and no right key were lost, shown keys would be right on 649 of 798, 81.3 percent; that is the ceiling, not
  a forecast. The clips it removes are likely among those only Apple has right (my inference, not counted), so
  Apple's rate on what is left should rise less than Deckie's. It also follows the rule that a missing key is
  better than a wrong one, and it should make the home-note answer, today the weakest (68.8 percent right), more
  often right.
- **Cost and risk.** No retraining and no new file; a few lines in `LearnedKey.decide`. Fewer keys shown. The
  model is 6 to 9 points too sure on dance music (letter X4, section 3), and some of its wrong modes may be
  confident ones this rule does not catch. I have not looked at how the 130 are spread.
- **How we would know.** Scored once from `x5_same_songs.tsv`, with no audio: letter X5's main measure on the
  clips shown under the new rule. Fixed beforehand: it works if the interval for Deckie minus Apple lies wholly
  above zero; a floor for the share of songs shown, named by the owner; home-note answers right at least as often
  as today.

## Idea 2. Show a key only when the untrained reader does not contradict its mode

- **What.** The untrained three-answer reader already runs on every song and its key is kept in the record. Where
  it names the same home note with the other mode, Deckie shows the home note instead of the key.
- **Why it could work.** Two methods agreeing is the project's oldest reliable signal: the untrained reader's home
  notes are right 79.2 percent of the time for that reason (letter X4, section 2), and agreement between readers
  is the signal letter X2 ordered the untrained readers' answers by. It is a second opinion on the exact error
  Deckie makes most.
- **Cost and risk.** Perhaps half a day; no extra reading time, no new file. The second opinion is not independent:
  2,000 of the model's 3,129 training recordings were labelled by that same reader, so the two may be wrong
  together more often than chance, and the rule would then remove right keys as readily as wrong ones.
- **How we would know.** Scored once from `x5_same_songs.tsv` and `three_answer_expected.tsv`, with no audio:
  the same measure, the same three conditions as idea 1. If ideas 1 and 2 are both tried, say beforehand which is
  the candidate and report both.

## Idea 3. A minor lean taken from the crate being built

- **What.** Today one lean (55.2 percent minor) is applied to every song. Instead, estimate the share of minor
  songs in the DJ's own crate from the reader's own probabilities over its songs, with no labels, and lean to that
  share, pulled toward 55.2 for a small crate. A techno crate would get a minor lean; a pop crate would not.
- **Why it could work.** The whole gap to Apple is on the minor half, and Apple's habit is to answer minor when
  unsure. A model that had learned dance music's own mix was ahead of Apple on the same songs (letter X2: 74.5
  against 71.6 at 80 percent shown, p 0.01), but its training data cannot ship. A stronger fixed lean was set
  aside for want of a source that is not Beatport (`x4-key-without-labelling.md`, route 6); the DJ's own music is
  such a source, and it answers D38's open question of whether the lean applies only to dance songs.
- **Cost and risk.** The largest of the three. A song's key would depend on the other songs in the crate, where
  Desk keeps one answer per file for every crate. An over-sure model can push the estimate too far, so the
  estimate needs a cap. It moves Deckie toward Apple's lean, which D38 says the bar should not reward: it would
  give up some of the 20.5 points on major songs to gain on minor ones. Whether an unlabelled estimate over a
  body of music counts as tuning to it is the owner's call.
- **How we would know.** Fixed beforehand: the estimating procedure and its cap; the lean estimated on the 604
  GiantSteps Key clips' audio alone (other dance clips, no labels read), then letter X5's main measure on the
  1,270 MTG clips. It works if the interval lies wholly above zero and the mean of the major-labelled and
  minor-labelled rates does not fall (today 68.9 for Deckie on the clips it shows, 64.5 for Apple; my arithmetic
  from the table, no interval). A second check that it does no harm on music that is not dance music needs
  labelled songs the model never trained on.

## Three cautions for whoever takes these up

- **The yardstick is short.** With 928 clips the interval is about 3 points either side. Deckie starts 1.3 behind,
  so a gain under 4 to 5 points cannot be shown as "better than Apple" on MTG alone, and a rule that shows fewer
  songs widens the interval. Apple's readings on the
  604 GiantSteps clips (a Mac, about 70 minutes at 7 seconds a clip) would give a second set.
- **MTG is no longer untouched for these ideas.** They come from its error tables. No number in them is taken from
  a clip, but a clean confirmation is a set whose comparison with Apple has not been looked at.
- **Not repeated here, because already weighed**: training on the GiantSteps clips (waits on the attorney), more
  pseudo-labels (measured flat), a stronger fixed lean (no source outside Beatport), twelve pitch shifts (about one
  point for twelve times the reading time).

**If one is tried first**: idea 1. It costs minutes to score and nothing to undo.
