# Key trial X33, stage 1: why the home note stays flat

Dated Dec 6, 2026. A diagnosis only: nothing was trained, fitted, tuned or chosen. It reads the per-clip sheets already
in this folder, the two label spreadsheets the test sets publish, and the literature. Script: `kt_x33.py`
(standard library only); per-clip sheet: `x33_clips.tsv` (clip id, set, label, Apple's key, the kind of music key trial
X25 gave it, how many Deckie readers have the home note and the exact key, the readers' commonest answer and its kind).
The test clips were read to understand the mistakes, as the brief allows; nothing seen here sets any number in any
reader.

Words used: the **home note** is the note a song rests on (the A of A minor); the **mode** is major or minor; a key is
**exact** when both match the label. **Every clip given a key** means each reader's likeliest key, shown or not. The
**clips** are letter X9's pooled set: MTG 1,270, GiantSteps Key 603 (its original labels), GTZAN 836; 2,709 that have
a plain major or minor label and a key from Apple. A **Deckie reader** is any of the 87 trained models whose answer for
every clip is in a sheet here: the shipped file and every training of key trials X7, X8, X10, X12 to X17, X21 to X24,
X28 and X31 (the shipped recipe retrained, and each trial's candidates). X31's no-label models read alone are left out:
they are not key readers. The check table at the end gives each reader's score; they match the trial pages (the
shipped file 63.2 exact, 73.9 home note; Apple 67.8 and 77.4).

## In plain words

1. **Deckie's readers are one reader, repeated.** Across nine designs, the clips they get wrong are the same clips. Of
   the 706 clips where the shipped file has the home note wrong, any other of the 87 readers has the home note wrong
   on 83 to 98 percent (median 88). Apple, trained on other music, is wrong on 61 percent of them. On 340 clips (12.6
   percent) every one of the 87 readers has the home note wrong, and on those they agree with one another: the
   commonest wrong key is given by a median of 97 percent of them. Changing the model, its input or its training
   method has barely changed which clips fail. Every trial kept the same 1,129 human-labelled recordings. **The flat
   home note is the training music, not the design.**
2. **About half the clips every reader misses look like label problems, not reading problems.** On 174 of the 340
   (6.4 percent of all clips) Apple gives exactly the key the Deckie readers give. Two unrelated readers agreeing on
   one wrong key is what a doubtful label looks like, and where a second annotation exists it confirms this: on the
   72 such GiantSteps Key clips, the revised labels (GiantSteps+) keep the original key as the one key on only 8.
   They change it to exactly the readers' key on 35, and list several keys or none on 26 (on 12 of those the
   first key listed is the original).
3. **The answer key is noisy, most of all on GiantSteps Key.** A second expert annotation of the same GiantSteps
   recordings agrees with GiantSteps Key's label on only 77.8 percent of clips. MTG's own annotator marked 150 of
   its 1,270 clips (11.8 percent) as open to another reading. GTZAN publishes no confidence mark and no agreement
   figure. **Estimated ceiling for an honest reader, pooled: about 88 percent (an estimate), and no lower than about
   78.** GiantSteps Key alone is capped near 78 to 80. So the goal of 80 is probably under the ceiling, but not by a
   margin anyone can prove. The best published systems sit below 80 on these sets: 72 percent exact on GiantSteps
   Key, the best known.
4. **The reader is not short of labelled music by count. It is short of the right kind.** The learning curve is flat:
   it predicts +0.3 to +0.6 points on MTG exact for twice the human labels, +0.6 to +1.1 for five times, +0.7 to
   +1.3 for ten times, and 0.0 to 0.3 on GiantSteps Key. Earlier trials agree: 2,000 machine labels (X4) and about
   6,900 teacher labels (X10, X11) moved little. Labels from the test music's own kind did move it. In letter X2, about 870
   human-labelled MTG clips gave the same model 63.9 exact on MTG (the shipped file gets 60.9) and 68.7 on GiantSteps
   Key (63.7). Even that is about +3 to +5 points, not +17.

**What this means for the goal.** Deckie is at 63.2 percent exact over every clip. Apple is at 67.8. The best
published systems are near 72 on GiantSteps Key. The estimated ceiling of the labels is about 88. Reaching 80 means
beating every published key reader on these sets by a wide margin. The one route the evidence points to is human key
labels on club and pop music. No such labels exist under CC BY, CC0 or public-domain terms (section 5), and even
licensed in-domain labels bought about 4 points in letter X2. **80 is not within reach of any design or any open data
the lab can get. Stage 2 therefore trains nothing; section 6 gives the reasoning and what would be needed.**

## 1. The clips every reader gets wrong on the home note

Of the 2,709 clips, 1,428 (52.7 percent) have the home note right for all 87 readers. 340 (12.6 percent) have it
wrong for all 87. The 941 in between are where the readers differ. That is where design changes act, and it is the
smaller part of the gap.

**What kind of mistake.** Taken by the readers' commonest answer on each of the 340 clips:

| kind of mistake | clips | share of the 340 |
|---|---:|---:|
| the relative key (same seven notes, other home note) | 72 | 21.2 |
| a fifth up (same mode) | 58 | 17.1 |
| a fifth down (same mode) | 37 | 10.9 |
| the relative of a fifth (one step round the wheel, other mode) | 40 | 11.8 |
| a fifth, other mode | 24 | 7.1 |
| a whole tone (two fifths) | 15 | 4.4 |
| a semitone | 41 | 12.1 |
| further away | 53 | 15.6 |

Two-thirds (231) are near the label on the Camelot wheel: a relative, a fifth, or one step with a mode change. These
are the mistakes a reader makes when it hears the right notes and picks the wrong one as home. The semitone
mistakes (41) are different. Apple gives the same semitone-off key on 30 of them. A label one semitone away from two
unrelated readers is a sign of a tuning offset in the recording or a slip in the label. The mistake also has no
musical reason. Semitone mistakes are commonest on GTZAN (17, mostly blues and hip-hop) and GiantSteps Key (16).

**By set, mode and style.** Every reader misses the home note on 10.8 percent of MTG and GTZAN clips and 18.7 percent
of GiantSteps Key. Minor-labelled clips are missed more often (13.9 against 9.6 percent). By key trial X25's kinds
the share is level: club 12.6, other 11.4, unclear 13.9. No style holds the problem. By genre it runs from 2 percent
(GTZAN pop) and 4 (GTZAN country, psy-trance) to 17 to 24 (house, GTZAN jazz, GTZAN hip-hop), with no MTG or GTZAN genre
holding more than 19 of the 340 (GiantSteps Key's genres are not in the lab's sheets).

## 2. Where Apple is right on them, and what those clips share

Apple has the home note on 65 of the 340 (19.1 percent): 22 MTG, 15 GiantSteps Key, 28 GTZAN. That is 65 of its net
lead of 93 clips over the shipped file on the home note. Apple is right on 274 clips the shipped file misses, and wrong
on 181 it gets. So two-thirds of Apple's net home-note lead is on clips no Deckie design has ever got.

What those 65 share, against the 275 always-missed clips Apple also misses (medians, key trial X26's measurements):

- **Less time with drums only** (12.8 against 19.6 percent of the clip) and a little more pitched sound above 220 Hz
  (29.6 against 26.3). There is more melody and chord to hear.
- **The bass does not point to the home note.** The strongest low note is the label's home note on 15 percent of them
  (38 percent on clips some reader gets). On the clips Apple also misses, the strongest low note is the readers'
  wrong home note on 30 percent. This suggests Deckie leans on the bass: where the bass sits on another note (often the
  fifth or the relative), Deckie goes there with it.
- **Mostly minor-labelled** (81.5 percent) and **less often club** (32 against 44 percent).
- **Mostly relative-key and fifth mistakes** by the Deckie readers: Apple fixes 26 of 72 relative mistakes, 21 of 95
  fifths, and almost none of the semitone (1 of 41) or far-off (5 of 53) ones.

So Apple's edge on these clips is hearing the home note from the upper parts when the bass and drums mislead. Its
training music, not a trick of design, is the likely source: no change of model shape in nine trials reproduced it.

## 3. How good the answer key is

**What each set publishes** (from the sources in section 7):

| Set | How labelled | Confidence or agreement published | Known corrections |
|---|---|---|---|
| MTG (GiantSteps-MTG-key) | one annotator listening, then revised by the data set's author; Beatport's own tags ignored | a mark per clip: 2 "other expert analysts would likely provide the same label", 1 "could be interpreted differently", 0 insecure; 1,182 / 208 / 96 over the whole set (here 1,120 / 135 / 15 of the 1,270 with an Apple key); no agreement figure | none published |
| GiantSteps Key | 388 labels mined from user corrections on a Beatport forum, the rest from three listening tests; 29 tracks in two sources all agreed; a spot check of 15 percent found them correct | no confidence mark | GiantSteps+ (same recordings): 500 re-analysed by a second analyst with the author resolving conflicts; 63 global keys corrected, 106 re-labelled, about 88 ambiguous; confidence 428 / 63 / 9 on those 500. The original repository was never changed |
| GTZAN key | "manually annotated" (number of annotators not stated) | none; classical left out, and 63 clips dropped as modulating or "particularly difficult" | none published |

No study was found that reports exact agreement between several experts on the global key of pop, dance or classical
recordings. Nearby figures: two experts agree on chord roots 93 to 94 percent of the time (pop). Four experts agree
on major-or-minor chord labels 73 percent of the time. The Freesound loop annotators agreed on the key of 68 percent
of loops.

**What the sheets show.**

- **MTG's mark works.** Every reader misses the home note on 8.7 percent of confidence-2 clips and on 25.9 percent
  of confidence-1 clips. On confidence-1 clips Apple and the shipped file are both right 40 percent of the time,
  against 69 and 64 on confidence-2 clips.
- **GiantSteps Key against GiantSteps+.** Read as a reader of GiantSteps Key's labels, GiantSteps+'s first key is
  exactly right on 465 of 598 clips. That is **77.8 percent; the home note 80.6**, counting a modal name by its third
  ("F minor aeolian" is F minor). A stricter reading of the names gives 70.1, by the research count. The labels
  differ most on the clips the readers miss. Of the 113 GiantSteps clips every reader misses, GiantSteps+ keeps the
  original label as the one key on 21 and changes it to exactly the readers' key on 39. Of the 319 every reader gets,
  it moves only 1 to one key on another home note. Scored against GiantSteps+'s key, Apple rises from 73.3
  to 81.1 and the shipped file from 65.3 to 75.4.
- **On the better-supported labels** (MTG confidence 2; GiantSteps Key where GiantSteps+ gives the same one key;
  GTZAN all), Apple is right on 72.4 percent and the shipped file on 67.8. On GiantSteps alone, the figures are 89.5
  and 82.0.

**The ceiling, estimated.** A reader as good as a careful second expert would score against each set about what a
second expert annotation scores.

- **GiantSteps Key: about 78** (77.8 measured, 79.9 if any key GiantSteps+ lists counts). This is a measurement,
  with the second annotation taken as the better one.
- **MTG and GTZAN: about 90 and 91, estimated.** No second annotation exists. I used the share of clips where all 87
  readers and Apple agree on one key against the label (MTG 5.0 percent, GTZAN 4.5, GiantSteps Key 11.9). On
  GiantSteps Key that share goes with 22.2 percent disagreement between annotations, a ratio of 1.9. The same ratio
  gives MTG about 9.4 percent and GTZAN about 8.5 percent disagreement. MTG's own marks agree: 11.8 percent of its
  clips are marked open to another reading.
- **Pooled: about 88 (estimate).** The pessimistic bound, with every set as noisy as GiantSteps Key, is about 78.

**Plainly:** the honest ceiling is probably above 80, by about 8 points, but it cannot be shown to be above 80, and on
GiantSteps Key it is at or below 80. The goal is not ruled out by the labels. Note also how far everyone is from that
ceiling: Apple is 20 points under it, and the best published GiantSteps Key figure (72.0 exact) is 6 under that set's
own ceiling.

## 4. Is the reader short of labelled music?

The curve in `kt_curve.py` fits the lab's smallest trained readers (49 and 169 numbers) on N human-labelled MTG clips
and scores them on clips and artists they never saw. Fitted here with accuracy = a − b·N^(−c) and read at two, five
and ten times the 1,129 human labels (`python3 kt_x33.py curve`):

| reader (kt_curve.py) | measure | at 1,020 (measured) | fitted top (a) | at 1,129 | x2 (2,258) | x5 (5,645) | x10 (11,290) |
|---|---|---:|---:|---:|---:|---:|---:|
| 49 numbers | MTG exact | 62.7 | 63.8 | 62.9 | 63.2 | 63.5 | 63.6 |
| 49 numbers | MTG home note | 74.5 | 75.2 | 74.7 | 74.9 | 75.0 | 75.1 |
| 49 numbers | GiantSteps Key exact | 66.2 | 66.4 | 66.4 | 66.4 | 66.4 | 66.4 |
| 169 numbers | MTG exact | 62.2 | 63.8 | 62.2 | 62.8 | 63.3 | 63.5 |
| 169 numbers | MTG home note | 73.7 | 75.3 | 73.8 | 74.3 | 74.7 | 74.9 |
| 169 numbers | GiantSteps Key exact | 67.5 | 67.4 | 67.1 | 67.3 | 67.3 | 67.4 |

The curve flattens by about 400 songs. Ten times the labels is worth about one point on MTG and at most 0.3 on GiantSteps
Key. It was never run for the convolutional model, which has 235,598 numbers and might use more. The trials that
added labels to the convolutional model agree with the curve:

| Trial | Labels added to the shipped recipe's | Result |
|---|---|---|
| X4 | 2,000 machine labels (the untrained reader's) | flat: MTG exact 61.5 to 61.7 |
| X10, X11 | about 6,900 soft labels from the shipped model at twelve pitch shifts | MTG +2.1 exact; GiantSteps level; home note flat |
| X24, X31 | 160 to 508 hours of unlabelled music, taught without labels first | home note flat |
| X2 (letter), for comparison | about 870 human-labelled MTG clips, the test music's own kind, in place of the open recordings | MTG 63.9 exact (shipped file 60.9); GiantSteps Key 68.7 (63.7) |

So the reader is short of labelled music of the test sets' kind, not of labelled music. Five to ten times the
present open labels, of the present kinds (loops, Free Music Archive songs, Bach), would add about a point. The same
model taught on in-domain labels gained 3 to 5 points. Even that leaves it near Apple, not near 80.

## 5. What open labelled music exists (searched Dec 6, 2026)

Human key labels where both the audio and the labels are CC BY, CC0 or public domain. Nothing from 2023 to 2026 adds
pop or dance music. The candidates found:

| Source | Usable | Kind | How the key is known | Terms |
|---|---:|---|---|---|
| GuitarSet v1.1.0 (Zenodo 3371780) | 360 | solo guitar: rock, funk, songwriter, jazz, bossa nova | set in advance for each lead sheet (240 major, 120 minor) | CC BY 4.0 (v1.1.0; v1.0 was NC) |
| MusicNet (Zenodo 5120004) | about 90 to 275 | classical recordings | the work's key in the title; first movements only are safe (89) | labels CC BY 4.0; audio per recording, some possibly NC-ND, so each needs checking |
| Musopen on archive.org (DVD, Chopin) | about 140 | classical | title | public-domain mark or CC0; some folders mislabelled |
| Beethoven Piano Sonata Dataset (Zenodo 12783403) | 128 | piano, recordings from 1935 to 1964 | from the score | labels CC BY 3.0; audio public domain in the EU and Switzerland, perhaps not elsewhere |
| Freesound, tags beyond FSL10K | unknown | loops, much of it electronic | the uploader's tag | per sound; tags are inconsistent |
| AAM, Artificial Audio Multitracks (Zenodo 5794629) | 3,000 | made pop-style songs from real instrument samples | set by construction | CC BY 4.0; about 210 GB |

Rejected for terms or for machine-made labels: Dagstuhl ChoirSet and the Choral Singing Dataset (NC), MTG-Jamendo (no
key), POP909 (machine keys), ChoCo, Isophonics, Harmonix and the Weimar Jazz Database (audio not open), and others
(the research notes list them). Keys from openly licensed chord annotations exist only for commercial recordings.

All together this is about 700 to 900 more human-keyed recordings, almost none of them club or pop. It would double
the human labels, and the curve gives that +0.3 to +0.6. AAM is made music. Key trial X8 found made music at 20 to 40
percent of training flat, and the X3 letter found it harmful at 100 percent.

## 6. Stage 2: why nothing was trained

The brief offered three untried directions. The evidence on each:

- **Human key labels from open sources the lab has not used.** This is the direction stage 1 points to, since the
  readers' shared mistakes come from their shared training music. But the open sources are guitar and classical, not
  the club and pop music of the test sets. Their size is a doubling, which the curve prices at under a point, less
  than one training's wobble (the shipped recipe's trainings spread about 1.5 points). A trial would cost about ten
  hours of fetching and six trainings, and could not tell its result from luck.
- **Key trial X31's smaller pitch-turning model.** It gained on major-or-minor, not on the home note (74.0 to 74.3
  against 74.0 to 74.2). Its three trainings are among the 87 readers, so they miss all 340 always-missed clips too, and
  they share the shipped file's mistakes as the other designs do. It is a design change, and stage 1 says design
  does not move these clips.
- **Reading a song at several pitch shifts and combining.** Already measured: key trial X27 read every clip at three
  and at twelve shifts. Twelve shifts gained 3.0 points on validation recordings and 0.0 on the test clips (interval
  −0.7 to +0.7). X7 averaged twelve shifts and five trainings and stayed level with Apple. The shifts are read by the
  same reader, so they share its mistakes.

None of the three aims at what stage 1 found with a predicted effect larger than the noise, so by the brief's own
rule stage 2 stops here.

## Verdict

- **80 percent was not reached, and nothing in reach of this lab will reach it.** Deckie is at 63.2 percent exact over
  every clip (best training of any trial 65.4); Apple is at 67.8.
- **The ceiling.** An honest reader could reach about 88 pooled (an estimate; no lower than about 78). GiantSteps
  Key's labels alone allow about 78. The goal sits under the ceiling but above every published system on these sets.
- **Why the home note is flat.** Nine designs trained on the same 1,129 human-labelled recordings make the same
  mistakes: 88 percent shared, 340 clips missed by all 87 readers. About half of those 340 are probably label problems
  that no reader should "fix". The other half are mostly relatives and fifths where the bass misleads. Apple, taught
  on other music, gets a fifth of them.
- **What would be needed next, in order of value:**
  1. **Human key labels on club and pop music Deckie may train on.** This is key trial X20's plan
     (`docs/research/x20-labelling-plan.md`): people labelling open songs. Letter X2 measured what in-domain labels
     buy: about +3 to +5 points exact. That reaches Apple, not 80. The labels must carry a confidence mark, and a
     second labeller on a share of them, so their own ceiling is known.
  2. **Scoring on cleaner labels.** Report against GiantSteps+ rather than GiantSteps Key, and keep MTG's confidence
     mark. On the better-supported labels the gap to Apple is 4.6 points (67.8 against 72.4) and GiantSteps is 82.0
     against 89.5. The yardstick would then measure reading rather than label noise. Changing the yardstick is the
     owner's decision, not this trial's.
  3. **A goal stated against Apple and the ceiling,** for example "level with Apple on the better-supported labels",
     rather than 80 on these labels. 80 here asks for 8 points more than any published reader on GiantSteps Key.
  4. Whether to use Apple's answers, or non-commercial label sets, as training material stays the owner's decision.
     Stage 1 only shows that a reader taught on other music fails on other clips.

## 7. Sources

- GiantSteps-MTG-key: Zenodo record 1101082 (`Beatport-EDM-Key-Dataset.xlsx`, MD5
  `fbd16ee3ff89b07db48267b8fe61554c`, read here for its confidence column). The confidence scale and label counts are
  from the PhD thesis *Tonality Estimation in Electronic Dance Music* (Universitat Pompeu Fabra, 2017), section
  5.2.1, https://zenodo.org/records/1154586.
- GiantSteps Key: *Two data sets for tempo estimation and key detection in electronic dance music annotated from user
  corrections* (ISMIR 2015), https://mtg.upf.edu/system/files/publications/246_Paper.pdf.
- GiantSteps+: Zenodo record 1095691 (`GiantSteps+.xlsx`, MD5 `79ac74fe9d192514da1ffd686226c77b`). How it was made:
  the same thesis, section 5.2.2.
- GTZAN key: *The Tonalness Spectrum: Feature-Based Estimation of Tonal Components* (DAFx 2013). Labels from
  `github.com/alexanderlerch/gtzan_key`, as letter X9 fetched them.
- Agreement elsewhere: *Annotator subjectivity in harmony annotations of popular music* (Journal of New Music Research
  48(3), 2019); the Freesound Loop Dataset paper (ISMIR 2020, arXiv 2008.11507).
- Published accuracy on GiantSteps Key: arXiv 2604.10021 (2026, 72.0 exact); the ISMIR 2015 paper above (a commercial
  reader, 71.9); *Genre-agnostic key classification with convolutional neural networks* (ISMIR 2018, arXiv
  1808.05340, 67.9). On GTZAN: S-KEY (ICASSP 2025, arXiv 2501.12907) and arXiv 1903.10839 (SMC 2019).
- Open data: the records named in section 5 (Zenodo 3371780, 5120004, 12783403 and 5794629; archive.org `musopen-dvd`
  and `musopen-chopin`).

Neither spreadsheet is in the repository. `python3 kt_x33.py labels <MTG xlsx> <GiantSteps+ xlsx>` reads them by path
and prints counts only. The GiantSteps+ comparison reads a modal name by its third; the research count, reading names
strictly, puts GiantSteps+'s first key level with GiantSteps Key on 70.1 percent of clips rather than 77.8.

## The tables

Written by `python3 kt_x33.py diagnose` (which also writes `x33_clips.tsv`) and `python3 kt_x33.py labels`.

### How many of the 87 readers have the home note, per clip

| readers with the home note | MTG | GiantSteps Key | GTZAN | pooled |
|---|---:|---:|---:|---:|
| none | 137 (10.8); Apple 16.1 | 113 (18.7); Apple 13.3 | 90 (10.8); Apple 31.1 | 340 (12.6); Apple 19.1 |
| 1 to 21 | 133 (10.5); Apple 45.1 | 51 (8.5); Apple 64.7 | 70 (8.4); Apple 42.9 | 254 (9.4); Apple 48.4 |
| 22 to 43 | 43 (3.4); Apple 60.5 | 13 (2.2); Apple 76.9 | 43 (5.1); Apple 69.8 | 99 (3.7); Apple 66.7 |
| 44 to 65 | 53 (4.2); Apple 69.8 | 22 (3.6); Apple 77.3 | 40 (4.8); Apple 72.5 | 115 (4.2); Apple 72.2 |
| 66 to 86 | 207 (16.3); Apple 74.9 | 85 (14.1); Apple 85.9 | 181 (21.7); Apple 83.4 | 473 (17.5); Apple 80.1 |
| all | 697 (54.9); Apple 96.1 | 319 (52.9); Apple 97.2 | 412 (49.3); Apple 97.1 | 1428 (52.7); Apple 96.6 |

### The same for the exact key

| readers with the exact key | MTG | GiantSteps Key | GTZAN | pooled |
|---|---:|---:|---:|---:|
| none | 186 (14.6); Apple 19.4 | 130 (21.6); Apple 12.3 | 125 (15.0); Apple 21.6 | 441 (16.3); Apple 17.9 |
| 1 to 21 | 226 (17.8); Apple 44.7 | 64 (10.6); Apple 57.8 | 103 (12.3); Apple 39.8 | 393 (14.5); Apple 45.5 |
| 22 to 43 | 83 (6.5); Apple 60.2 | 20 (3.3); Apple 75.0 | 48 (5.7); Apple 62.5 | 151 (5.6); Apple 62.9 |
| 44 to 65 | 111 (8.7); Apple 71.2 | 31 (5.1); Apple 83.9 | 53 (6.3); Apple 67.9 | 195 (7.2); Apple 72.3 |
| 66 to 86 | 399 (31.4); Apple 82.0 | 148 (24.5); Apple 93.2 | 214 (25.6); Apple 77.1 | 761 (28.1); Apple 82.8 |
| all | 265 (20.9); Apple 88.7 | 210 (34.8); Apple 94.8 | 293 (35.0); Apple 95.2 | 768 (28.3); Apple 92.8 |

### Q1. The 340 clips every reader has wrong on the home note: the kind of mistake

The kind is that of the readers' commonest answer on the clip.

| kind of mistake | MTG | GiantSteps Key | GTZAN | pooled |
|---|---:|---:|---:|---:|
| a fifth up | 26 (19.0) | 15 (13.3) | 17 (18.9) | 58 (17.1) |
| a fifth down | 21 (15.3) | 7 (6.2) | 9 (10.0) | 37 (10.9) |
| relative key | 28 (20.4) | 29 (25.7) | 15 (16.7) | 72 (21.2) |
| relative of a fifth | 21 (15.3) | 11 (9.7) | 8 (8.9) | 40 (11.8) |
| parallel of a fifth | 17 (12.4) | 6 (5.3) | 1 (1.1) | 24 (7.1) |
| two fifths (a whole tone) | 5 (3.6) | 5 (4.4) | 5 (5.6) | 15 (4.4) |
| a semitone | 8 (5.8) | 16 (14.2) | 17 (18.9) | 41 (12.1) |
| further away | 11 (8.0) | 24 (21.2) | 18 (20.0) | 53 (15.6) |
| all | 137 of 1270 | 113 of 603 | 90 of 836 | 340 of 2709 |

Readers giving the commonest answer on these clips: median 97 percent, all 87 on 110 clips, at least 90 percent on 216.

### Always wrong on the home note, by the mode of the label

|  | MTG | GiantSteps Key | GTZAN | pooled |
|---|---:|---:|---:|---:|
| labelled major | 34 of 386 (8.8) | 20 of 93 (21.5) | 27 of 361 (7.5) | 81 of 840 (9.6) |
| labelled minor | 103 of 884 (11.7) | 93 of 510 (18.2) | 63 of 475 (13.3) | 259 of 1869 (13.9) |

### Always wrong on the home note, by key trial X25's kind of music

| X25 kind | MTG | GiantSteps Key | GTZAN | pooled |
|---|---:|---:|---:|---:|
| club | 75 of 787 (9.5) | 67 of 338 (19.8) | 0 of 4 (0.0) | 142 of 1129 (12.6) |
| other | 17 of 155 (11.0) | 4 of 44 (9.1) | 79 of 675 (11.7) | 100 of 874 (11.4) |
| unclear | 45 of 328 (13.7) | 42 of 221 (19.0) | 11 of 157 (7.0) | 98 of 706 (13.9) |

### By genre (MTG's Beatport genre; GTZAN's folder), genres with 25 clips or more

| genre | clips | always wrong on the home note | of which Apple has the home note | commonest kinds |
|---|---:|---:|---:|---:|
| Electronica / Downtempo | 162 | 23 (14.2) | 3 | a fifth down 7, relative of a fifth 5, a fifth up 3 |
| GTZAN country | 99 | 4 (4.0) | 3 | relative key 3, relative of a fifth 1 |
| GTZAN blues | 98 | 13 (13.3) | 1 | a semitone 7, further away 3, two fifths (a whole tone) 2 |
| GTZAN disco | 98 | 12 (12.2) | 2 | further away 5, relative of a fifth 3, a fifth up 3 |
| GTZAN rock | 98 | 8 (8.2) | 4 | a fifth down 3, relative of a fifth 2, a fifth up 1 |
| GTZAN reggae | 97 | 7 (7.2) | 1 | a fifth up 4, further away 3 |
| GTZAN pop | 94 | 2 (2.1) | 1 | a fifth up 1, relative key 1 |
| GTZAN metal | 93 | 10 (10.8) | 5 | relative key 3, a semitone 3, a fifth down 2 |
| Psy-Trance | 88 | 4 (4.5) | 1 | relative key 2, a fifth up 1, two fifths (a whole tone) 1 |
| Breaks | 87 | 7 (8.0) | 1 | relative key 4, a fifth down 1, parallel of a fifth 1 |
| Trance | 86 | 7 (8.1) | 2 | a fifth up 3, relative of a fifth 2, two fifths (a whole tone) 1 |
| Hip-Hop / R&B | 86 | 13 (15.1) | 3 | relative of a fifth 5, a fifth down 3, relative key 2 |
| Progressive House | 83 | 6 (7.2) | 0 | relative key 4, a fifth up 1, a fifth down 1 |
| Electro House | 82 | 5 (6.1) | 0 | parallel of a fifth 1, a fifth up 1, relative of a fifth 1 |
| Hard Dance | 80 | 9 (11.2) | 2 | relative of a fifth 3, relative key 2, a semitone 1 |
| Dubstep | 80 | 10 (12.5) | 2 | a fifth up 4, relative key 3, parallel of a fifth 2 |
| GTZAN hiphop | 80 | 19 (23.8) | 7 | further away 6, a semitone 5, relative key 3 |
| GTZAN jazz | 79 | 15 (19.0) | 4 | a fifth up 6, relative key 4, a semitone 2 |
| Tech House | 75 | 9 (12.0) | 2 | parallel of a fifth 3, a fifth up 2, relative of a fifth 2 |
| Drum & Bass | 74 | 8 (10.8) | 1 | a fifth up 2, further away 2, a semitone 2 |
| Techno | 73 | 10 (13.7) | 0 | a fifth down 2, a fifth up 2, further away 2 |
| Deep House | 70 | 6 (8.6) | 1 | relative key 3, a fifth up 2, a fifth down 1 |
| House | 69 | 12 (17.4) | 3 | a fifth down 4, relative key 2, a fifth up 2 |
| Minimal | 63 | 8 (12.7) | 1 | parallel of a fifth 3, further away 2, a semitone 2 |

### Q2. Apple on the always-wrong clips

| set | always wrong | Apple: home note right | Apple: exact key right | Apple gives the readers' commonest key | Apple gives its home note |
|---|---:|---:|---:|---:|---:|
| MTG | 137 | 22 (16.1) | 21 (15.3) | 64 (46.7) | 78 (56.9) |
| GiantSteps Key | 113 | 15 (13.3) | 15 (13.3) | 72 (63.7) | 75 (66.4) |
| GTZAN | 90 | 28 (31.1) | 26 (28.9) | 38 (42.2) | 43 (47.8) |
| pooled | 340 | 65 (19.1) | 62 (18.2) | 174 (51.2) | 196 (57.6) |

| readers' kind of mistake | clips | Apple has the home note | Apple agrees with the readers |
|---|---:|---:|---:|
| a fifth up | 58 | 12 (20.7) | 39 (67.2) |
| a fifth down | 37 | 9 (24.3) | 16 (43.2) |
| relative key | 72 | 26 (36.1) | 33 (45.8) |
| relative of a fifth | 40 | 10 (25.0) | 20 (50.0) |
| parallel of a fifth | 24 | 1 (4.2) | 8 (33.3) |
| two fifths (a whole tone) | 15 | 1 (6.7) | 9 (60.0) |
| a semitone | 41 | 1 (2.4) | 30 (73.2) |
| further away | 53 | 5 (9.4) | 19 (35.8) |

Apple's own answer on the always-wrong clips, against the label: right 62; a fifth up 54; a semitone 45; further away 43; relative key 42; relative of a fifth 30; a fifth down 27; two fifths (a whole tone) 19; parallel of a fifth 15; parallel key 3

### What the always-wrong clips Apple gets have in common (medians; x26 measurements)

| measure | always wrong, Apple has the home note | always wrong, Apple has not | some reader right |
|---|---:|---:|---:|
| pitched share | 33.02 | 30.71 | 32.08 |
| drums-only moments | 12.81 | 19.63 | 14.98 |
| notes in use | 10.76 | 10.32 | 10.27 |
| pitched above 220 Hz | 29.61 | 26.31 | 26.72 |
| notes steady quarter to quarter | 0.75 | 0.83 | 0.86 |
| strongest low note is the label's home note, percent | 15.4 | 10.5 | 38.3 |
| strongest low note is the readers' (wrong) home note, percent | 21.5 | 30.2 |  |
| labelled minor, percent | 81.5 | 74.9 | 68.0 |
| club (X25), percent | 32.3 | 44.0 | 41.7 |
| clips | 65 | 275 | 2369 |

### Apple's lead on the home note: where it comes from

| set | Apple right, shipped file wrong | shipped file right, Apple wrong | net | Apple right, every reader wrong |
|---|---:|---:|---:|---:|
| MTG | 115 | 97 | 18 | 22 |
| GiantSteps Key | 63 | 25 | 38 | 15 |
| GTZAN | 96 | 59 | 37 | 28 |
| pooled | 274 | 181 | 93 | 65 |

### How far the readers already reach (oracles, not readers)

| set | clips | exact: most readers right | exact: some reader right | exact: some reader or Apple right | home note: some reader right |
|---|---:|---:|---:|---:|---:|
| MTG | 1270 | 61.0 | 85.4 | 88.2 | 89.2 |
| GiantSteps Key | 603 | 64.5 | 78.4 | 81.1 | 81.3 |
| GTZAN | 836 | 67.0 | 85.0 | 88.3 | 89.2 |
| pooled | 2709 | 63.6 | 83.7 | 86.6 | 87.4 |

### MTG: the label's confidence mark

| confidence | clips | every reader wrong on the home note | ... and Apple gives the readers' key | shipped file: exact | Apple: exact | some reader exact |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 1120 | 97 (8.7) | 49 (4.4) | 63.8 | 68.8 | 87.9 |
| 1 | 135 | 35 (25.9) | 14 (10.4) | 40.0 | 40.0 | 66.7 |
| 0 | 15 | 5 (33.3) | 1 (6.7) | 33.3 | 20.0 | 60.0 |

### GiantSteps Key against GiantSteps+, the second annotation of the same recordings

Modal names are read by their third ('F minor aeolian' is F minor).

| GiantSteps+ says | all | every reader wrong on the home note | ... and Apple gives the readers' key | every reader right on the home note |
|---|---:|---:|---:|---:|
| one key, the same | 389 | 21 | 8 | 260 |
| several keys, the first is GiantSteps Key's | 76 | 19 | 12 | 33 |
| several keys, GiantSteps Key's among them | 13 | 5 | 4 | 3 |
| one key, the same home note, other mode | 14 | 0 | 0 | 7 |
| one key, another: the readers' commonest | 45 | 39 | 35 | 0 |
| one key, another | 18 | 10 | 2 | 1 |
| several keys, GiantSteps Key's not among them | 10 | 8 | 5 | 2 |
| no key given (atonal or 'other') | 33 | 10 | 5 | 12 |
| not in GiantSteps+ | 5 | 1 | 1 | 1 |
| clips | 603 | 113 | 72 | 319 |

GiantSteps+'s first key, read as a reader of GiantSteps Key's labels: exact 465 of 598 (77.8 percent), home note 482 (80.6).

On the 565 GiantSteps clips where GiantSteps+ gives a key:

| reader | exact against GiantSteps Key | exact against GiantSteps+'s first key |
|---|---:|---:|
| Apple | 73.3 | 81.1 |
| shipped file | 65.3 | 75.4 |
| x8 candidate (best exact of the trials) | 67.3 | 77.2 |

### The readers on the better-supported labels

Better supported: MTG confidence 2; GiantSteps Key where GiantSteps+ gives the same single key; GTZAN all (it publishes no mark).

| set | clips | better supported | shipped file: all | shipped file: better supported | Apple: all | Apple: better supported | some reader exact: better supported |
|---|---:|---:|---:|---:|---:|---:|---:|
| MTG | 1270 | 1120 | 60.9 | 63.8 | 65.2 | 68.8 | 87.9 |
| GiantSteps Key | 603 | 389 | 63.7 | 82.0 | 71.5 | 89.5 | 94.1 |
| GTZAN | 836 | 836 | 66.4 | 66.4 | 69.1 | 69.1 | 85.0 |
| pooled | 2709 | 2345 | 63.2 | 67.8 | 67.8 | 72.4 | 87.9 |

### Check: each reader, every clip given a key

| reader | exact key, percent | home note, percent |
|---|---:|---:|
| shipped file | 63.2 | 73.9 |
| x10 C0 | 64.6 | 74.1 |
| x10 C1 | 63.7 | 73.6 |
| x10 C2 | 64.4 | 74.3 |
| x10 R0 | 63.3 | 74.0 |
| x10 R1 | 62.0 | 73.7 |
| x10 R2 | 62.8 | 74.3 |
| x12 B1 | 63.2 | 74.2 |
| x12 B2 | 63.2 | 73.9 |
| x12 B3 | 63.6 | 73.5 |
| x12 B4 | 60.5 | 73.5 |
| x12 H1 | 62.3 | 72.9 |
| x12 H2 | 62.3 | 73.4 |
| x12 H3 | 63.8 | 73.4 |
| x12 H4 | 63.8 | 73.5 |
| x13 A0 | 63.9 | 73.9 |
| x13 A1 | 64.3 | 74.2 |
| x13 A2 | 64.4 | 74.3 |
| x13 AX | 62.2 | 73.8 |
| x13 B0 | 58.5 | 72.7 |
| x13 B1 | 59.1 | 73.2 |
| x13 B2 | 58.3 | 73.0 |
| x13 BL0 | 49.2 | 70.9 |
| x13 BL1 | 49.9 | 70.2 |
| x13 BL2 | 48.3 | 70.5 |
| x13 R0 | 63.4 | 74.5 |
| x13 R1 | 62.0 | 74.0 |
| x13 R2 | 62.5 | 74.2 |
| x14 D0 | 62.9 | 73.9 |
| x14 D1 | 61.9 | 73.4 |
| x14 D2 | 63.0 | 73.0 |
| x14 R0 | 64.4 | 74.5 |
| x14 R1 | 62.0 | 74.0 |
| x14 R2 | 62.5 | 74.2 |
| x15 candidate | 63.0 | 72.9 |
| x16 N0 | 63.2 | 74.4 |
| x16 N1 | 63.0 | 74.0 |
| x16 N2 | 63.9 | 73.9 |
| x16 R0 | 64.2 | 74.0 |
| x16 R1 | 62.0 | 74.0 |
| x16 R2 | 62.5 | 74.2 |
| x17 E0 | 63.2 | 74.0 |
| x17 E1 | 62.8 | 73.6 |
| x17 E2 | 59.4 | 72.5 |
| x17 R0 | 62.8 | 74.0 |
| x17 R1 | 62.0 | 74.0 |
| x17 R2 | 62.5 | 74.2 |
| x21 B0 | 63.1 | 74.9 |
| x21 B1 | 63.0 | 73.9 |
| x21 B2 | 63.8 | 74.5 |
| x21 R0 | 63.5 | 74.0 |
| x21 R1 | 62.0 | 74.0 |
| x21 R2 | 62.5 | 74.2 |
| x22 B0 | 63.6 | 74.1 |
| x22 B1 | 63.5 | 74.0 |
| x22 B2 | 62.5 | 73.2 |
| x22 R0 | 63.6 | 74.3 |
| x22 R1 | 62.0 | 74.0 |
| x22 R2 | 62.5 | 74.2 |
| x23 O1 | 63.6 | 74.1 |
| x23 O1 in 30-second stretches | 63.8 | 74.0 |
| x23 O2 | 64.1 | 74.0 |
| x23 O3 | 63.5 | 73.9 |
| x23 R1 | 62.0 | 74.0 |
| x23 R2 | 62.5 | 74.2 |
| x23 R3 | 63.8 | 74.0 |
| x24 R0 | 63.6 | 74.4 |
| x24 R1 | 62.0 | 74.0 |
| x24 R2 | 62.5 | 74.2 |
| x24 U0 | 64.0 | 74.6 |
| x24 U1 | 62.6 | 73.3 |
| x24 U2 | 63.3 | 73.9 |
| x28 K0 | 63.5 | 74.2 |
| x28 K1 | 63.7 | 73.9 |
| x28 K2 | 63.5 | 73.9 |
| x28 U0 | 63.9 | 74.5 |
| x28 U1 | 63.7 | 74.3 |
| x28 U2 | 63.0 | 73.8 |
| x31 R0 | 63.5 | 74.2 |
| x31 R1 | 62.0 | 74.0 |
| x31 R2 | 62.5 | 74.2 |
| x31 UL0 | 64.4 | 74.2 |
| x31 UL1 | 65.2 | 74.3 |
| x31 UL2 | 64.8 | 74.0 |
| x7 E5 | 63.6 | 74.5 |
| x7 E5s | 63.9 | 74.6 |
| x8 candidate | 65.4 | 75.0 |
| Apple | 67.8 | 77.4 |
