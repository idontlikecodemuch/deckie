# Key trial X26: what the clips Deckie doubts have in common

Dec 5, 2026. A description only: nothing was trained, tuned or chosen. **The test clips were measured on purpose, to
describe them**; their labels and both readers' answers sort them into groups, and nothing seen here sets any number
in any reader. Seven questions, and what each answer would mean, were written at the top of `kt_x26.py` and pushed
before any measurement. An eighth question and one comparison column were added after the first tables were seen;
both are marked.

The clips are the 2,709 of MTG, GiantSteps Key and GTZAN that Apple has read. "Doubted" means the shipped reader
answers "not sure": 217 MTG clips, 89 GiantSteps Key, 163 GTZAN. On them Deckie's home note is right on 41, 29 and 47
percent and Apple's on 53, 51 and 56. MTG and GiantSteps Key are club music; GTZAN is other music in 30-second clips.

## What the doubted clips are like, in plain words

**1. In what the sound is made of, they are ordinary clips.** Against the clips Deckie shows a key for, the doubted
clips have as much pitched sound, as much drums-only time, bass that sits no lower, a beat as strong and as steady,
and as much of their pitched sound above the bass. None of these differs by the rule set beforehand. They are spread
over genres: no genre group holds half of them. (Drum and bass has the most, 38 percent not sure; deep house, minimal,
hip-hop and house 23 to 27; trance, psy-trance and progressive house about 5.)

**2. What differs is how the model reads them: its answer does not hold still.** Read a quarter of the clip at a time,
the model gives one home note for all four quarters on 70 to 74 percent of the club clips it shows a key for, and on 3
percent of the doubted ones. The music does not explain that: on the club sets the notes themselves are about as
steady from quarter to quarter in doubted clips as in the others (question 8). The music holds still and the model
wavers. On GTZAN the notes are less steady too.

**3. The right answer is often there in part of the clip.** On doubted clips where the whole-clip home note is wrong,
the label's home note is the model's likeliest in at least one quarter for about half (50, 46 and 50 percent), and in
two quarters or more for 16 to 26 percent. Any one other note turns up that way 9 to 16 percent of the time, so this
is three to five times chance.

**4. Deckie is torn between keys a fifth apart, not between major and minor.** On doubted clips its likeliest two keys
are neighbouring scales 52 to 54 percent of the time, further apart 17 to 22, relatives 15 to 22, and parallel (same
home note, other mode) only 9 to 10. On the clips it shows a key for, the usual pair is parallel. The label's key is
its first or second choice on about half the doubted clips (59, 46, 56 percent) and third or lower on the rest.

**5. The plain cues are weaker there too.** The strongest low note is the label's home note on 23 to 25 percent of the
doubted club clips against 35 to 38 percent of the shown ones. A reader that just answers with that note is worse than
Deckie in every group, the doubted clips included.

**6. The half Apple gets are the ones where a cue exists.** Among doubted clips, where Apple has the home note the
strongest low note is the home note on 31 to 33 percent (13 to 16 where Apple has not), and the right home note is the
model's likeliest in some quarter on 78 to 83 percent (46 to 61 where Apple has not). So about half the doubted clips
hold the answer in a form a reader can find, and Deckie finds it in pieces without settling on it.

## The tables

<!-- tables: written by kt_x26.py tables; begin -->

### The groups

| Set | Group | Clips | Deckie: home note right | Apple: home note right |
|---|---|---:|---:|---:|
| MTG | Deckie shows a key | 928 | 83.9 | 83.2 |
| MTG | Deckie home note only | 125 | 68.0 | 66.4 |
| MTG | Deckie not sure | 217 | 40.6 | 53.0 |
| GiantSteps Key | Deckie shows a key | 483 | 77.8 | 81.4 |
| GiantSteps Key | Deckie home note only | 31 | 58.1 | 64.5 |
| GiantSteps Key | Deckie not sure | 89 | 29.2 | 50.6 |
| GTZAN | Deckie shows a key | 605 | 84.8 | 86.8 |
| GTZAN | Deckie home note only | 68 | 60.3 | 76.5 |
| GTZAN | Deckie not sure | 163 | 47.2 | 55.8 |

### Measurements with a scale: the middle clip of each group

"Chance higher" is the chance that a not-sure clip scores higher than a clip shown a key; 0.50 is no difference.

| Measurement | Set | Deckie shows a key | home note only | not sure | chance higher | not sure, Apple has the home note | not sure, Apple has not | differs by the rule |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Pitched share, percent | MTG | 29.9 | 29.3 | 30.6 | 0.52 | 31.6 | 29.6 | no |
| Pitched share, percent | GiantSteps Key | 30.8 | 26.0 | 29.7 | 0.43 | 30.5 | 28.9 |  |
| Pitched share, percent | GTZAN | 37.1 | 35.8 | 36.6 | 0.48 | 37.4 | 35.7 |  |
| Drums-only moments, percent of the clip | MTG | 21.0 | 23.0 | 19.6 | 0.49 | 18.2 | 20.8 | no |
| Drums-only moments, percent of the clip | GiantSteps Key | 20.0 | 31.6 | 24.8 | 0.59 | 23.6 | 27.2 |  |
| Drums-only moments, percent of the clip | GTZAN | 4.6 | 6.0 | 4.6 | 0.52 | 4.6 | 4.6 |  |
| Notes in use | MTG | 9.8 | 9.9 | 10.4 | 0.64 | 10.5 | 10.4 | no |
| Notes in use | GiantSteps Key | 10.1 | 9.5 | 10.4 | 0.56 | 10.4 | 10.2 |  |
| Notes in use | GTZAN | 10.7 | 10.8 | 11.1 | 0.68 | 11.1 | 11.1 |  |
| Pitched sound above 220 Hz, percent | MTG | 23.4 | 21.4 | 22.5 | 0.48 | 22.5 | 22.8 | no |
| Pitched sound above 220 Hz, percent | GiantSteps Key | 26.3 | 18.8 | 24.4 | 0.41 | 25.3 | 22.7 |  |
| Pitched sound above 220 Hz, percent | GTZAN | 34.8 | 29.8 | 32.0 | 0.45 | 31.1 | 33.2 |  |
| Bass energy under 55 Hz, percent of the bass | MTG | 32.5 | 40.5 | 33.8 | 0.52 | 32.7 | 34.3 | no |
| Bass energy under 55 Hz, percent of the bass | GiantSteps Key | 45.5 | 48.5 | 45.1 | 0.50 | 45.4 | 44.7 |  |
| Bass energy under 55 Hz, percent of the bass | GTZAN | 12.2 | 14.1 | 10.2 | 0.48 | 9.9 | 12.1 |  |
| Beat strength, 0 to 100 | MTG | 67.3 | 65.7 | 64.3 | 0.44 | 65.8 | 62.1 | no |
| Beat strength, 0 to 100 | GiantSteps Key | 67.3 | 75.2 | 70.0 | 0.54 | 70.7 | 67.5 |  |
| Beat strength, 0 to 100 | GTZAN | 39.3 | 31.2 | 37.2 | 0.45 | 37.0 | 37.3 |  |
| Tempo found, beats a minute | MTG | 72.8 | 69.8 | 74.9 | 0.51 | 74.9 | 77.7 | no |
| Tempo found, beats a minute | GiantSteps Key | 64.6 | 63.8 | 68.0 | 0.51 | 68.9 | 68.0 |  |
| Tempo found, beats a minute | GTZAN | 107.7 | 110.0 | 107.7 | 0.51 | 110.0 | 105.5 |  |
| Notes steady between quarters, 0 to 100 (question 8, added later) | MTG | 91.0 | 90.1 | 85.8 | 0.41 | 85.7 | 87.0 | no |
| Notes steady between quarters, 0 to 100 (question 8, added later) | GiantSteps Key | 85.9 | 93.8 | 89.0 | 0.54 | 86.8 | 92.5 |  |
| Notes steady between quarters, 0 to 100 (question 8, added later) | GTZAN | 77.7 | 72.8 | 62.5 | 0.36 | 60.1 | 64.2 |  |

### Yes-or-no measurements: percent of each group

| Measurement | Set | Deckie shows a key | home note only | not sure | not sure less shown, points | not sure, Apple has the home note | not sure, Apple has not | differs by the rule |
|---|---|---:|---:|---:|---:|---:|---:|---|
| The seven strongest notes are the label's scale | MTG | 20.2 | 11.2 | 16.1 | -4.0 | 19.1 | 12.7 | no |
| The seven strongest notes are the label's scale | GiantSteps Key | 23.6 | 9.7 | 28.1 | +4.5 | 44.4 | 11.4 |  |
| The seven strongest notes are the label's scale | GTZAN | 35.7 | 16.2 | 30.7 | -5.0 | 37.4 | 22.2 |  |
| The bass note is the label's home note | MTG | 37.6 | 30.4 | 22.6 | -15.0 | 31.3 | 12.7 | no |
| The bass note is the label's home note | GiantSteps Key | 34.6 | 29.0 | 24.7 | -9.9 | 33.3 | 15.9 |  |
| The bass note is the label's home note | GTZAN | 42.5 | 41.2 | 16.6 | -25.9 | 18.7 | 13.9 |  |
| Tempo steady across the four quarters | MTG | 74.7 | 79.2 | 69.1 | -5.6 | 73.9 | 63.7 | no |
| Tempo steady across the four quarters | GiantSteps Key | 71.4 | 83.9 | 67.4 | -4.0 | 71.1 | 63.6 |  |
| Tempo steady across the four quarters | GTZAN | 66.8 | 60.3 | 61.3 | -5.4 | 60.4 | 62.5 |  |
| The four quarters give one home note | MTG | 73.8 | 33.6 | 2.8 | -71.0 | 2.6 | 2.9 | yes |
| The four quarters give one home note | GiantSteps Key | 70.0 | 32.3 | 3.4 | -66.6 | 2.2 | 4.5 |  |
| The four quarters give one home note | GTZAN | 40.2 | 19.1 | 0.0 | -40.2 | 0.0 | 0.0 |  |
| The label's home note is the likeliest in some quarter | MTG | 89.0 | 83.2 | 70.5 | -18.5 | 82.6 | 56.9 | yes |
| The label's home note is the likeliest in some quarter | GiantSteps Key | 83.4 | 71.0 | 61.8 | -21.6 | 77.8 | 45.5 |  |
| The label's home note is the likeliest in some quarter | GTZAN | 91.2 | 79.4 | 71.2 | -20.1 | 79.1 | 61.1 |  |

### Question 3: the home note from three readers

The bass reader answers with the strongest low note. "Bass first or second" counts the second strongest low note as well.

| Set | Group | Clips | Deckie | Apple | The bass reader | Bass first or second | Bass reader right where Deckie is wrong | Bass reader, less Deckie, points |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| MTG | Deckie shows a key | 928 | 83.9 | 83.2 | 37.6 | 61.5 | 15.4 | -46.3 |
| MTG | Deckie home note only | 125 | 68.0 | 66.4 | 30.4 | 47.2 | 20.0 | -37.6 |
| MTG | Deckie not sure | 217 | 40.6 | 53.0 | 22.6 | 39.6 | 19.4 | -18.0 |
| GiantSteps Key | Deckie shows a key | 483 | 77.8 | 81.4 | 34.6 | 59.0 | 22.4 | -43.3 |
| GiantSteps Key | Deckie home note only | 31 | 58.1 | 64.5 | 29.0 | 54.8 | 30.8 | -29.0 |
| GiantSteps Key | Deckie not sure | 89 | 29.2 | 50.6 | 24.7 | 47.2 | 20.6 | -4.5 |
| GTZAN | Deckie shows a key | 605 | 84.8 | 86.8 | 42.5 | 61.2 | 20.7 | -42.3 |
| GTZAN | Deckie home note only | 68 | 60.3 | 76.5 | 41.2 | 66.2 | 29.6 | -19.1 |
| GTZAN | Deckie not sure | 163 | 47.2 | 55.8 | 16.6 | 36.2 | 10.5 | -30.7 |

### Question 4: the doubted clips whose home note Deckie has wrong, read a quarter at a time

For comparison (added after the first tables were seen): how often any one other note, neither the label's home note nor the whole clip's answer, is the likeliest in some quarter.

| Set | Not-sure clips with the home note wrong | The label's home note is the likeliest in some quarter, percent | in two quarters or more | Any one other note, in some quarter | The four quarters give one home note |
|---|---:|---:|---:|---:|---:|
| MTG | 129 | 50.4 | 26.4 | 9.4 | 3.9 |
| GiantSteps Key | 63 | 46.0 | 15.9 | 10.8 | 3.2 |
| GTZAN | 86 | 50.0 | 16.3 | 15.5 | 0.0 |

### Question 5: how close Deckie is, from its 24 probabilities

| Set | Group | Clips | The label's key is the likeliest | second | third | lower | likeliest or second | The likeliest two keys are: parallel | relatives | neighbouring scales | further |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG | Deckie shows a key | 928 | 69.9 | 20.8 | 3.9 | 5.4 | 90.7 | 60.7 | 11.3 | 26.5 | 1.5 |
| MTG | Deckie home note only | 125 | 43.2 | 29.6 | 6.4 | 20.8 | 72.8 | 63.2 | 2.4 | 25.6 | 8.8 |
| MTG | Deckie not sure | 217 | 33.2 | 25.3 | 12.4 | 29.0 | 58.5 | 9.7 | 15.2 | 53.5 | 21.7 |
| GiantSteps Key | Deckie shows a key | 483 | 73.1 | 10.4 | 6.0 | 10.6 | 83.4 | 42.4 | 15.9 | 41.2 | 0.4 |
| GiantSteps Key | Deckie home note only | 31 | 32.3 | 25.8 | 9.7 | 32.3 | 58.1 | 74.2 | 0.0 | 22.6 | 3.2 |
| GiantSteps Key | Deckie not sure | 89 | 23.6 | 22.5 | 11.2 | 42.7 | 46.1 | 9.0 | 18.0 | 52.8 | 20.2 |
| GTZAN | Deckie shows a key | 605 | 76.9 | 11.1 | 5.3 | 6.8 | 87.9 | 37.7 | 15.9 | 45.8 | 0.7 |
| GTZAN | Deckie home note only | 68 | 33.8 | 35.3 | 19.1 | 11.8 | 69.1 | 61.8 | 2.9 | 27.9 | 7.4 |
| GTZAN | Deckie not sure | 163 | 41.1 | 14.7 | 13.5 | 30.7 | 55.8 | 9.2 | 22.1 | 51.5 | 17.2 |

### Question 7: MTG by the shop's genre

Not sure on 17.1 percent of all MTG clips. Genres with 25 clips or more.

| Genre | Clips | Not sure, percent | Share of all not-sure clips | Deckie: home note right | Apple: home note right |
|---|---:|---:|---:|---:|---:|
| Electronica / Downtempo | 162 | 16.0 | 12.0 | 72.2 | 77.8 |
| Psy-Trance | 88 | 4.5 | 1.8 | 93.2 | 89.8 |
| Breaks | 87 | 13.8 | 5.5 | 80.5 | 81.6 |
| Hip-Hop / R&B | 86 | 24.4 | 9.7 | 66.3 | 65.1 |
| Trance | 86 | 5.8 | 2.3 | 81.4 | 74.4 |
| Progressive House | 83 | 4.8 | 1.8 | 89.2 | 80.7 |
| Electro House | 82 | 7.3 | 2.8 | 85.4 | 85.4 |
| Hard Dance | 80 | 15.0 | 5.5 | 73.8 | 85.0 |
| Dubstep | 80 | 21.2 | 7.8 | 72.5 | 76.2 |
| Tech House | 75 | 21.3 | 7.4 | 72.0 | 77.3 |
| Drum & Bass | 74 | 37.8 | 12.9 | 63.5 | 67.6 |
| Techno | 73 | 17.8 | 6.0 | 65.8 | 68.5 |
| Deep House | 70 | 27.1 | 8.8 | 70.0 | 65.7 |
| House | 69 | 23.2 | 7.4 | 63.8 | 72.5 |
| Minimal | 63 | 25.4 | 7.4 | 66.7 | 68.3 |

### The answers, by the rules written beforehand

1. **Less pitched sound, or more drums-only time?** Pitched share differs: no (chance higher: MTG 0.52, GiantSteps Key 0.43). Drums-only moments differ: no (MTG 0.49, GiantSteps Key 0.59).
2. **Do the notes fit a scale?** Notes in use differ: no (MTG 0.64, GiantSteps Key 0.56). The label's scale fits less or more often: no (not sure less shown, points: MTG -4.0, GiantSteps Key +4.5).
3. **Is the home note in the bass?** The bass reader against Deckie on the not-sure clips, points: MTG -18.0, GiantSteps Key -4.5, GTZAN -30.7: no better than Deckie on both club sets: the bass does not simply state the home note. Bass under 55 Hz differs: no (MTG 0.52, GiantSteps Key 0.50). Pitched sound above the bass differs: no (MTG 0.48, GiantSteps Key 0.41).
4. **Is the right answer in some moments?** Among not-sure clips with the home note wrong, the label's home note is the likeliest in some quarter on MTG 50.4 percent, GiantSteps Key 46.0 percent, GTZAN 50.0 percent: half or more on one club set only. The quarters agree less or more often: yes (MTG -71.0, GiantSteps Key -66.6).
5. **How close is Deckie?** On not-sure clips the label's key is the likeliest or second on MTG 58.5 percent, GiantSteps Key 46.1 percent, GTZAN 55.8 percent: half or more on one club set only. The likeliest two keys there (parallel, relatives, neighbouring scales, further), percent: MTG 10, 15, 53, 22; GiantSteps Key 9, 18, 53, 20; GTZAN 9, 22, 52, 17.
6. **Is the beat as strong and steady?** Beat strength differs: no (MTG 0.44, GiantSteps Key 0.54). Tempo steady differs: no (MTG -5.6, GiantSteps Key -4.0).
8. **Does the music change, or does the model waver?** (added after the first tables) Notes steady differs: no (MTG 0.41, GiantSteps Key 0.54): the notes are as steady as in shown clips: the music holds still and the model wavers on it.
7. **A few genres?** Genres with twice the overall share of not-sure clips hold 13.4 percent of them: under half: it is spread.


<!-- tables: end -->

## What this says about the trials now running

**Favoured**

- **Reading the song's moments in order (X23) and weighing the moments (X15).** The model's answer changes through a
  clip whose notes do not, and the right home note leads in some quarter of half the clips it gets wrong. A reader
  that settles on the steady moments has something to gain here. This is the clearest pointer in the tables. It is
  not proof: knowing that some quarter is right is not knowing which.
- **The bar grid (X21), mildly.** The beat is as strong and steady on doubted clips, so a grid can be found there. The
  doubt is mostly between keys a fifth apart, which is the confusion that "where the music comes to rest" settles.
  Nothing here shows that the grid does settle it.
- **More learning for the other half: labelled club music (X20) and learning from unlabelled audio (X24).** On 41 to
  54 percent of doubted clips the label's key is not among Deckie's two likeliest, and the model wavers on music that
  holds still. That is hearing that is not robust, and no cue mends it. If the labelling plan goes ahead, drum and
  bass, deep house, minimal, hip-hop and house are where the doubted clips are thickest.

**Not favoured**

- **Drums out of the input (X14).** The doubted clips have no less pitched sound and no more drums-only time.
- **A separate view of the bass (X22).** The bass sits no lower in doubted clips, so nothing is hidden below the
  model's input, and the strongest low note is the home note less often there than elsewhere. One caution: my bass
  measure cannot tell a kick drum from a bass line, and a learned view might.
- **The lean that follows the style (X25), for these clips.** It works on the mode, and parallel pairs are a tenth of
  the doubt here. Its gain, if any, is among the keys Deckie already shows.

**Not addressed:** weights shared across the twelve keys (X17).

## What could not be verified

- **Why the model wavers.** The tables show that it does, and that the notes hold still on the club sets. They do not
  show what in the sound sets it off. On MTG the notes are slightly less steady in doubted clips (0.41 against a rule
  of 0.40), so on that set part of the doubt may be the music.
- **The yardsticks are crude.** The bass reader takes the strongest low peak, kick drum included. "The seven
  strongest notes are the label's scale" holds for only a fifth to a third of the clips Deckie reads well, so it says
  little either way. "Notes in use" barely varies (about 10 of 12 for every group).
- **Quarters of a 30-second clip are 7.5 seconds.** The GTZAN quarter figures are not comparable with the club sets'.
- **The beat measure** is an autocorrelation of loudness changes, not a beat tracker; it often reports half the tempo,
  which the steadiness test allows for.
- **A ceiling, not a result.** "The right note leads in some quarter" says what is present, not what a model can use.
- **Apple's reader is closed.** Which cue it uses on the clips it gets is inferred from what those clips are like.
- **Fixed settings, chosen once.** The thresholds (one octave for the level of neighbouring bands, 220 Hz, 55 Hz, the
  lowest fifth of moments, 4 percent for tempo) were set before measuring and not varied to see if answers hold.
- **These sets have been looked at in many letters.** This is a description of them, not a fresh test.
