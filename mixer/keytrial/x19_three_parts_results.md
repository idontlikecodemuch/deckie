# Key trial X19: how the key reader's job divides into parts

Dec 5, 2026. Evaluation only: nothing was trained, and nothing found here was used to tune a reader. The three
experiments, their measures and what each result would mean were written at the top of `kt_x19.py` and pushed before
any was run. Tables are written by `kt_x19.py e1`, `e2` and `e3`.

Words used: a key is a **home note** and a **mode** (major or minor). A key's **scale** is its seven notes; C major
and A minor share one scale and are called **relatives** (the same Camelot number, B and A). C major and C minor share
a home note and are called **parallel**. A **neighbouring scale** differs by one note (one step on the Camelot wheel).
"Every clip given a key" means the reader's likeliest key, shown to the user or not. Deckie means the shipped reader.

## The owner's three questions, in plain words

**1. Do we need three models: one for the home note, one for major, one for minor?** No.

- A key is one answer with two parts, and the model already gives a number to all 24 keys. Reading those numbers home
  note first, scale first or mode first gives the same share of right keys to within 0.3 points (experiment 3a).
  Splitting the decision does nothing by itself.
- "One model for major songs and one for minor" needs a third thing in front to say which to use. That gate has to
  judge major or minor before the home note is known, which is the hard direction: read that way today's model is
  right 77 percent of the time and Apple 80.5. A perfect gate would be worth a great deal (78.6 percent of keys right
  against today's 63.2), but a specialist cannot repair a wrong gate, and nothing here says a gate can be near perfect.
- A separate part only pays if it knows something the one model does not: other training music, another view of the
  sound, or knowledge of the style. The ceilings (experiment 3b) say where that would pay most: the first step. Hand
  the model the right home note and 85 percent of keys are right; hand it the right scale and 90 percent are. Hand it
  a perfect major-or-minor judge after its own home note and 74 percent are.
- So: one model. Work on what it hears for the first step, and give the mode an assumption that fits the style of
  music. Models trained apart are being tried elsewhere (letters X13, X16); this says what they could gain at most.

**2. How is each part measured, and what are the figures today?** Over all 2,709 clips Apple has read:

| Part | Measure | Deckie | Apple |
|---|---|---:|---:|
| Home note | home note right, every clip given a key | 73.9 | 77.4 |
| Mode | mode right when the home note is right: major songs | 82.2 | 77.1 |
| | minor songs | 87.2 | 92.2 |
| | mean of the two (major and minor songs counting the same) | 84.7 | 84.6 |
| | as it falls (minor songs are 69 percent of the clips) | 85.6 | 87.6 |
| The key | keys right, every clip given a key | 63.3 | 67.8 |
| What the user sees | keys right among the keys Deckie shows (2,016 clips, letter X9) | 72.8 | 74.3 |

Two more measures are worth keeping beside these: the **kind of each mistake** (parallel 10.7 percent of Deckie's
answers, relative 5.5, a neighbouring scale 11.4, further away 9.1), and the **share of answers that are minor**
beside the share of labels that are (63.3 against 69.0; Apple 71.5).

**3. How do the parts relate?**

- **They multiply.** Keys right is home note right times mode right given the home note (73.9 x 85.6 = 63.3). The
  other session's table and its reading are right; experiment 1 remakes it from the sheets.
- **The mode trades against itself, not against the home note.** Leaning further toward minor moves right answers
  from major songs to minor songs (82/87 at the shipped lean, 79/90 at the club lean) and leaves the home note where
  it was (it moves 0.3 points across four leans, experiment 3c).
- **One mistake belongs to both parts.** Answering C major for an A minor song is a wrong home note and a wrong mode
  at once. On GiantSteps Key over half of Apple's home-note lead is this kind (3.5 of 6.3 points). No lean mends it,
  not even one set from the test set's own labels: Deckie is confidently wrong about which of the two is home.
- **Teaching moved one part only.** The student trainings of letters X10 and X11 lifted the mode (mean of major and
  minor songs 85.3 to 85.6, against 83.5 to 84.7 for the shipped recipe) and left the home note alone (73.8 to 74.6
  against 73.6 to 74.3). A teacher can only teach what it is already sure of.

**Where the points against Apple are, part by part** (every clip given a key; Apple is 4.5 points ahead):

- **Home note: 3.4 points.** Two thirds of it is neighbouring scales (2.3), a quarter relatives (0.8). These are
  mistakes about which note the music rests on, with the notes themselves nearly right. On GiantSteps Key (6.3 points)
  it is not the labels, not the tuning and not one unlucky training; it sits in the clips Deckie itself doubts. Where
  Deckie is not sure, its home note is right 29 percent of the time and Apple's 51.
- **Mode: about 2 points as it falls, none once major and minor songs count the same.** Apple's gain is that it leans
  with each set's style: minor on dance music, major on GTZAN. Deckie has one lean. Knowing each set's share of minor
  music would be worth 1.5 points of keys right (a ceiling); the club lean, which was not chosen on test clips, 0.7.
- **Among the keys Deckie shows**, the home note is close to Apple's (about a point behind over the three sets; level
  on MTG, 3.5 behind on GiantSteps Key) and the larger gap is the mode on minor songs, as the earlier letters said.
  The home-note weakness shows mostly as keys Deckie does not show (it shows 72 to 80 percent of clips a key).

## Experiment 1. Which part loses to Apple, and by what kind of mistake?

Verdict by the rule written beforehand: over all clips Apple's home-note lead is mostly neighbouring scales (66
percent of it); on GiantSteps Key mostly relative mistakes (55 percent). The lead is not in mishearing the notes
(further away: 0.3 points of 3.4).

<!-- e1: written by kt_x19.py e1; begin -->

### Experiment 1 (a): the two parts of each order, every clip given a key

| Set | Reader | Keys right | A: home note right | A: mode right given the home note | (major songs) | (minor songs) | B: scale right | B: relative right given the scale | C: mode right | C: home note right given the mode | Answers minor (labels minor) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| MTG, 1,270 | Deckie | 61.0 | 75.0 | 81.4 | 76.2 | 83.8 | 65.9 | 92.6 | 73.8 | 82.7 | 62.4 (69.6) |
| MTG, 1,270 | Apple | 65.2 | 76.4 | 85.4 | 58.6 | 95.8 | 70.4 | 92.6 | 78.0 | 83.6 | 79.0 |
| GiantSteps Key, 603 | Deckie | 63.7 | 69.7 | 91.4 | 68.4 | 95.0 | 72.3 | 88.1 | 78.6 | 81.0 | 77.4 (84.6) |
| GiantSteps Key, 603 | Apple | 71.5 | 76.0 | 94.1 | 60.3 | 99.0 | 76.0 | 94.1 | 86.4 | 82.7 | 88.6 |
| GTZAN, 836 | Deckie | 66.4 | 75.5 | 88.0 | 91.3 | 85.2 | 70.7 | 93.9 | 81.6 | 81.4 | 54.4 (56.8) |
| GTZAN, 836 | Apple | 69.1 | 79.9 | 86.5 | 97.0 | 77.9 | 72.6 | 95.2 | 80.1 | 86.3 | 47.7 |
| All, 2,709 | Deckie | 63.3 | 73.9 | 85.6 | 82.2 | 87.2 | 68.8 | 92.0 | 77.3 | 81.9 | 63.3 (69.0) |
| All, 2,709 | Apple | 67.8 | 77.4 | 87.6 | 77.1 | 92.2 | 72.3 | 93.8 | 80.5 | 84.2 | 71.5 |

### Experiment 1 (b): every answer by kind, percent of clips

| Set | Reader | Right | Parallel | Relative | A neighbouring scale | Further away |
|---|---|---:|---:|---:|---:|---:|
| MTG, 1,270 | Deckie | 61.0 | 13.9 | 4.9 | 12.8 | 7.3 |
| MTG, 1,270 | Apple | 65.2 | 11.2 | 5.2 | 10.7 | 7.7 |
| GiantSteps Key, 603 | Deckie | 63.7 | 6.0 | 8.6 | 10.3 | 11.4 |
| GiantSteps Key, 603 | Apple | 71.5 | 4.5 | 4.5 | 10.1 | 9.5 |
| GTZAN, 836 | Deckie | 66.4 | 9.1 | 4.3 | 10.2 | 10.0 |
| GTZAN, 836 | Apple | 69.1 | 10.8 | 3.5 | 8.7 | 7.9 |
| All, 2,709 | Deckie | 63.3 | 10.7 | 5.5 | 11.4 | 9.1 |
| All, 2,709 | Apple | 67.8 | 9.6 | 4.5 | 10.0 | 8.2 |

### Experiment 1 (c): Apple's lead on the home note, split by the kind of mistake

Points of all clips in the set. A clip counts when one reader has the home note and the other has not, under the kind of the wrong reader's mistake; Apple's clips less Deckie's. The three kinds add up to the lead.

| Set | Apple's lead on the home note, points (interval) | Relative mistakes (interval) | share of the lead | A neighbouring scale (interval) | share | Further away (interval) | share | Verdict by the rule written beforehand |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| MTG, 1,270 | +1.4 (-0.9 to +3.6) | -0.4 (-1.6 to +0.8) | -28 % | +2.4 (+0.9 to +4.0) | 172 % | -0.6 (-1.7 to +0.4) | -44 % | mostly neighbouring scales: which note is home |
| GiantSteps Key, 603 | +6.3 (+3.3 to +9.3) | +3.5 (+1.8 to +5.3) | 55 % | +1.3 (-0.8 to +3.5) | 21 % | +1.5 (+0.3 to +2.8) | 24 % | mostly relative mistakes: the mode question again |
| GTZAN, 836 | +4.4 (+1.6 to +7.3) | +0.8 (-0.5 to +2.3) | 19 % | +2.6 (+0.5 to +4.8) | 59 % | +1.0 (-0.5 to +2.4) | 22 % | mostly neighbouring scales: which note is home |
| All, 2,709 | +3.4 (+1.9 to +4.9) | +0.8 (0.0 to +1.7) | 25 % | +2.3 (+1.1 to +3.4) | 66 % | +0.3 (-0.4 to +1.1) | 10 % | mostly neighbouring scales: which note is home |


<!-- e1: end -->

## Experiment 2. Why the home note on GiantSteps Key?

Verdicts: (a) not the labels: Apple's lead is 6.2 points on the 389 clips whose key the later revision kept, against
6.3 on all. (b) not the tuning: neither reader gets worse as recordings sit further from concert pitch. (c) not one
training: all six are 4.6 to 7.6 points behind. (d) it is in the clips Deckie doubts: where Deckie is not sure, Apple's
home note is 21 points better. On the keys Deckie shows the lead is 3.5 points on this set and none on MTG.

One thing seen and not explained: for both readers the most in-tune third is the worst. The tuning estimate may read
zero when a recording has little pitched sound; that was not checked.

<!-- e2: written by kt_x19.py e2; begin -->

### Experiment 2 (a): GiantSteps Key by what the GiantSteps+ revision did with the label

Home note against GiantSteps Key's original label.

| Clips | Number | Deckie: home note right | Apple: home note right | Apple's lead, points (interval) |
|---|---:|---:|---:|---:|
| All | 603 | 69.7 | 76.0 | +6.3 (+3.3 to +9.3) |
| The revision kept the key | 389 | 84.8 | 91.0 | +6.2 (+2.6 to +9.8) |
| The revision changed the key | 77 | 22.1 | 28.6 | +6.5 (0.0 to +14.3) |
| The revision left the clip out | 137 | 53.3 | 59.9 | +6.6 (0.0 to +13.1) |

On the 77 clips whose key the revision changed, against the revised label instead: Deckie's home note right 76.6, Apple's 79.2.
- **Verdict (a).** Apple's lead on the kept clips is +6.2 points against +6.3 on all: not under half: the gap is in the music, not in the labels.

### Experiment 2 (b): by how far the recording sits from concert pitch

Three equal-sized groups of each set; hundredths of a semitone (cents).

**GiantSteps Key**

| Group | Clips | Cents from concert pitch | Deckie: home note right | mean of the six trainings | Apple: home note right | Apple's lead, points |
|---|---:|---:|---:|---:|---:|---:|
| most in tune | 201 | 0 to 2 | 64.2 | 64.9 | 71.6 | +7.5 |
| middle | 201 | 2 to 6 | 75.1 | 75.0 | 81.6 | +6.5 |
| least in tune | 201 | 6 to 50 | 69.7 | 69.3 | 74.6 | +5.0 |

From the most in-tune third to the least, Deckie's share changes by +5.5 points and Apple's by +3.0. **Verdict (b):** Deckie does not fall 5 points further than Apple: tuning is not the cause.

**MTG**

| Group | Clips | Cents from concert pitch | Deckie: home note right | mean of the six trainings | Apple: home note right | Apple's lead, points |
|---|---:|---:|---:|---:|---:|---:|
| most in tune | 424 | 0 to 3 | 71.0 | 71.5 | 73.1 | +2.1 |
| middle | 423 | 3 to 7 | 77.8 | 78.1 | 79.4 | +1.7 |
| least in tune | 423 | 7 to 49 | 76.1 | 76.4 | 76.6 | +0.5 |

From the most in-tune third to the least, Deckie's share changes by +5.1 points and Apple's by +3.5. (Second look only.)

### Experiment 2 (c): the home note right for each training, every clip given a key

| Reader | MTG | GiantSteps Key | GTZAN | All |
|---|---:|---:|---:|---:|
| the shipped file | 75.0 | 69.7 | 75.5 | 73.9 |
| its recipe trained again, seed 1 | 75.0 | 68.3 | 75.4 | 73.6 |
| its recipe trained again, seed 2 | 75.3 | 71.3 | 75.1 | 74.3 |
| student 1 | 76.1 | 70.1 | 75.4 | 74.6 |
| student 2 | 74.8 | 69.7 | 75.4 | 73.8 |
| student 3 | 75.7 | 69.5 | 76.6 | 74.6 |
| Apple | 76.4 | 76.0 | 79.9 | 77.4 |

- **Verdict (c).** On GiantSteps Key the six trainings are 6.3, 7.6, 4.6, 5.8, 6.3, 6.5 points behind Apple: all 3 points or more: the gap belongs to the design or its data, not to one training.

### Experiment 2 (d): GiantSteps Key by Deckie's own answer

| Clips | Number | Deckie: home note right | Apple: home note right | Apple's lead, points (interval) |
|---|---:|---:|---:|---:|
| Deckie shows a key | 483 | 77.8 | 81.4 | +3.5 (+0.6 to +6.4) |
| Deckie shows the home note only | 31 | 58.1 | 64.5 | +6.5 (-6.5 to +19.4) |
| Deckie is not sure | 89 | 29.2 | 50.6 | +21.3 (+10.1 to +32.6) |

- **Verdict (d).** Where Deckie is not sure, Apple's home note is right +21.3 points against Deckie's: 15 points or more: the home note is in those recordings and Deckie does not read it.

The same split on the other sets:

| Set | Clips | Number | Deckie: home note right | Apple: home note right |
|---|---|---:|---:|---:|
| MTG | Deckie shows a key | 928 | 83.9 | 83.2 |
| MTG | Deckie shows the home note only | 125 | 68.0 | 66.4 |
| MTG | Deckie is not sure | 217 | 40.6 | 53.0 |
| GTZAN | Deckie shows a key | 605 | 84.8 | 86.8 |
| GTZAN | Deckie shows the home note only | 68 | 60.3 | 76.5 |
| GTZAN | Deckie is not sure | 163 | 47.2 | 55.8 |


<!-- e2: end -->

## Experiment 3. One model, two or three?

Verdicts: (a) the order of the decisions does not matter (0.3 points). (b) The first step holds the most points: a
perfect scale model 90.3, a perfect home-note model 85.0, a perfect gate 78.6, a perfect major-or-minor judge 74.3,
a perfect A-or-B judge after the model's own scale 68.9; Apple is at 67.8. By the rule written beforehand a perfect
gate is worth more than a perfect judge, because it would also mend relative mistakes; whether a gate can be good
enough is not something a ceiling shows. (c) The lean moves the mode and not the home note; each set's own share of
minor, which no reader can know, reaches 64.7 against Apple's 67.8, so knowing the style is not enough. (d) Neither
part is clearly the less settled one between trainings (0.7 to 0.8 points for the home note, 0.3 to 1.1 for the mode).

"The shipped file as it is" reads 63.2 here and 63.3 in experiment 1: the Python copy and the Swift core differ on one
clip of 2,709, a near tie.

<!-- e3: written by kt_x19.py e3; begin -->

### Experiment 3 (a): the same probabilities read in four orders, keys right

| Reader and order | MTG, 1,270 | GiantSteps Key, 603 | GTZAN, 836 | All, 2,709 |
|---|---:|---:|---:|---:|
| The shipped file, the likeliest key (as shipped) | 60.9 | 63.7 | 66.4 | 63.2 |
| The shipped file, A: home note, then mode | 61.0 | 63.5 | 66.6 | 63.3 |
| The shipped file, B: scale, then relative | 60.7 | 64.3 | 65.9 | 63.1 |
| The shipped file, C: mode, then home note | 61.6 | 64.7 | 65.3 | 63.4 |
| Mean of the six trainings, the likeliest key (as shipped) | 61.2 | 63.7 | 66.6 | 63.4 |
| Mean of the six trainings, A: home note, then mode | 61.1 | 63.7 | 66.5 | 63.3 |
| Mean of the six trainings, B: scale, then relative | 61.0 | 63.5 | 66.2 | 63.2 |
| Mean of the six trainings, C: mode, then home note | 61.4 | 64.2 | 66.3 | 63.5 |
| Apple | 65.2 | 71.5 | 69.1 | 67.8 |

- **Verdict (a).** Over all clips the four orders of the shipped file span 0.3 points: within half a point: splitting the decision does nothing by itself.

### Experiment 3 (b): ceilings, keys right when one part is handed the truth

| Reader and what is handed over | MTG, 1,270 | GiantSteps Key, 603 | GTZAN, 836 | All, 2,709 |
|---|---:|---:|---:|---:|
| The shipped file, order A, a perfect major-or-minor judge after the model's home note | 75.4 | 69.5 | 76.1 | 74.3 |
| The shipped file, order A, a perfect home-note model, the model picks the mode | 82.0 | 88.6 | 87.0 | 85.0 |
| The shipped file, order C, a perfect gate, the model picks the home note within the mode | 79.9 | 76.0 | 78.5 | 78.6 |
| The shipped file, order B, a perfect scale model, the model picks the relative | 91.7 | 84.7 | 92.1 | 90.3 |
| The shipped file, order B, a perfect A-or-B judge after the model's scale | 65.7 | 73.1 | 70.6 | 68.9 |
| Mean of the six trainings, order A, a perfect major-or-minor judge after the model's home note | 75.2 | 69.8 | 75.7 | 74.2 |
| Mean of the six trainings, order A, a perfect home-note model, the model picks the mode | 82.2 | 88.7 | 87.2 | 85.2 |
| Mean of the six trainings, order C, a perfect gate, the model picks the home note within the mode | 79.8 | 76.0 | 78.9 | 78.7 |
| Mean of the six trainings, order B, a perfect scale model, the model picks the relative | 91.5 | 85.1 | 91.4 | 90.0 |
| Mean of the six trainings, order B, a perfect A-or-B judge after the model's scale | 66.0 | 71.8 | 70.9 | 68.8 |
| The shipped file as it is | 60.9 | 63.7 | 66.4 | 63.2 |
| Apple as it is | 65.2 | 71.5 | 69.1 | 67.8 |

- **Verdict (b).** Over all clips the highest ceiling is order B, a perfect scale model, the model picks the relative (90.3; Apple 67.8). The gate ceiling (order C) is 78.6 and the judge ceiling (order A) 74.3: the gate is higher, so a perfect gate before two specialists would be worth more than a perfect judge after the home note.

### Experiment 3 (c): the shipped file read at four leans toward minor

| Set | Lean (share of minor it assumes) | Keys right | Home note right | Mode right given the home note: major songs | minor songs | Answers minor (labels minor) | Apple: keys right |
|---|---|---:|---:|---:|---:|---:|---:|
| MTG, 1,270 | none (the training mix) (52.4) | 60.7 | 75.1 | 76.3 | 82.9 | 61.7 (69.6) | 65.2 |
| MTG, 1,270 | shipped (55.2) | 60.9 | 75.0 | 76.2 | 83.7 | 62.4 (69.6) | 65.2 |
| MTG, 1,270 | club (65.6) | 62.0 | 74.9 | 70.5 | 88.4 | 68.3 (69.6) | 65.2 |
| MTG, 1,270 | the set's own share, a ceiling only (69.6) | 62.4 | 74.7 | 69.6 | 89.6 | 69.7 (69.6) | 65.2 |
| GiantSteps Key, 603 | none (the training mix) (52.4) | 63.7 | 69.7 | 68.4 | 95.0 | 76.9 (84.6) | 71.5 |
| GiantSteps Key, 603 | shipped (55.2) | 63.7 | 69.7 | 68.4 | 95.0 | 77.4 (84.6) | 71.5 |
| GiantSteps Key, 603 | club (65.6) | 64.8 | 70.5 | 67.2 | 95.9 | 79.6 (84.6) | 71.5 |
| GiantSteps Key, 603 | the set's own share, a ceiling only (84.6) | 67.2 | 70.6 | 65.5 | 99.5 | 85.6 (84.6) | 71.5 |
| GTZAN, 836 | none (the training mix) (52.4) | 65.9 | 75.0 | 92.0 | 84.5 | 52.9 (56.8) | 69.1 |
| GTZAN, 836 | shipped (55.2) | 66.4 | 75.5 | 91.3 | 85.2 | 54.4 (56.8) | 69.1 |
| GTZAN, 836 | club (65.6) | 66.1 | 74.5 | 89.9 | 87.8 | 57.9 (56.8) | 69.1 |
| GTZAN, 836 | the set's own share, a ceiling only (56.8) | 66.4 | 75.5 | 91.3 | 85.2 | 54.7 (56.8) | 69.1 |
| All, 2,709 | none (the training mix) (52.4) | 63.0 | 73.9 | 82.5 | 86.6 | 62.3 (69.0) | 67.8 |
| All, 2,709 | shipped (55.2) | 63.2 | 73.9 | 82.2 | 87.1 | 63.3 (69.0) | 67.8 |
| All, 2,709 | club (65.6) | 63.9 | 73.8 | 78.8 | 90.3 | 67.6 (69.0) | 67.8 |
| All, 2,709 | the set's own share, a ceiling only (69.0) | 64.7 | 74.0 | 79.1 | 91.2 | 68.6 (69.0) | 67.8 |

- **Verdict (c).** Over all clips the home note right moves 0.3 points between the four leans: under a point: the lean moves the mode and leaves the home note nearly alone.

### Experiment 3 (d): lowest to highest among three trainings, points, every clip given a key

| Trainings | Part | MTG, 1,270 | GiantSteps Key, 603 | GTZAN, 836 | All, 2,709 |
|---|---|---:|---:|---:|---:|
| the shipped recipe (the shipped file and two more) | home note right | 0.3 (75.0 to 75.3) | 3.0 (68.3 to 71.3) | 0.4 (75.1 to 75.5) | 0.7 (73.6 to 74.3) |
| the shipped recipe (the shipped file and two more) | mode right given the home note, mean of major and minor songs | 2.0 (78.0 to 80.0) | 0.9 (81.0 to 81.9) | 0.4 (88.1 to 88.5) | 1.1 (83.5 to 84.7) |
| the shipped recipe (the shipped file and two more) | keys right | 2.4 (58.6 to 60.9) | 3.0 (61.5 to 64.5) | 0.4 (66.0 to 66.4) | 1.7 (61.5 to 63.2) |
| the three students | home note right | 1.3 (74.8 to 76.1) | 0.7 (69.5 to 70.1) | 1.2 (75.4 to 76.6) | 0.8 (73.8 to 74.6) |
| the three students | mode right given the home note, mean of major and minor songs | 0.6 (80.9 to 81.5) | 1.8 (82.2 to 84.0) | 0.4 (88.6 to 89.0) | 0.3 (85.3 to 85.6) |
| the three students | keys right | 1.2 (61.9 to 63.1) | 0.3 (64.0 to 64.3) | 1.1 (66.5 to 67.6) | 0.7 (64.0 to 64.7) |


<!-- e3: end -->

## Recommendation

**Build next: the same single model, with the work put into its first step, and a lean that follows the style.**

1. **Keep one model and the 24-key answer.** No separate major and minor models, and no split for its own sake.
2. **Keep the student training.** It is the only change so far that repeats, and its gain is in the mode.
3. **Make the home note the target of the next model work.** The points are in the clips Deckie doubts, and the
   mistakes are "right notes, wrong home". So the change to look for is one that tells the model which note the music
   rests on: the bass, where phrases end, which moments carry pitched sound. Of the trials now running, the ones that
   change what the model hears or which moments it weighs (X12, X14, X15) are the right kind; experiment 3 predicts
   little from splitting or sharing alone (X13, X16, X17), and those trials will confirm or refute that.
4. **Before choosing among them, describe the doubted clips.** I do not know what they have in common. A cheap
   measurement on training-side clips (how much pitched sound, how low the bass sits, whether the key holds for the
   whole clip) would say which change to back. I have not run it; it would be a fourth experiment.
5. **Set the lean by style.** For club music, the club share (65.6 percent minor, measured in letter X4's retraining
   on club excerpts and not on test clips). This is the owner's open decision; it is worth about 0.7 points of keys
   right here and at most 1.5.

**Measure it by:**

- The main measure stays: among the keys shown, Deckie's share right minus Apple's, pooled over the three sets.
- For the first step: home note right on every clip (Apple: 77.4 pooled, 76.0 on GiantSteps Key), home note right on
  the clips the shipped reader is not sure of (GiantSteps Key 29 against Apple's 51; MTG 41 against 53), and relative
  plus neighbouring-scale mistakes (16.9 percent of answers against Apple's 14.5).
- For the mode: mode right given the home note for major and for minor songs, their mean, and the share of answers
  that are minor beside the share of labels.
- The share of clips shown a key, so a gain is not bought by showing fewer.
- Each on three trainings or more, since one training moves these by about a point.

## What could not be verified

- **Models trained apart.** Nothing here trains a separate part. A ceiling says what a perfect part would be worth,
  not that it can be built.
- **Why Deckie doubts the clips it doubts.** Located, not explained.
- **Apple's reader is closed.** That it "leans with the style" is read from its answers, not known.
- **The tuning estimate** is the one cached with the features; its accuracy was not checked.
- **The club share (65.6)** is quoted from letter X4's retraining; it comes from the reader's own answers on club
  excerpts, not from human labels.
- **The revision's labels** that name a church mode ("F minor aeolian") are counted by their third.
- **One model shape, six trainings.** The spreads are rough.
- **MTG and GiantSteps have been looked at in many letters.** These are descriptions of them, not fresh tests.
