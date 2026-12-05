#!/usr/bin/env python3
"""Key trial X18: both key readers together. Would the keys the app shows be better than Apple's alone if it used
Apple's key reader and Deckie's learned reader together?

  python kt_x18.py tables
        every table, from sheets already in this folder (no audio, no model, no training)
        -> x18_both_readers_results.md between its two "tables" marks

EVALUATION ONLY. Nothing that ships is changed, nothing is fitted or tuned, no threshold of the shipped reader moves.
This does not make Deckie's reader better; it asks what the app could gain by combining the two readers it has.

FIXED BEFORE ANY SCORE WAS LOOKED AT (Dec 4, 2026); committed alone, before any rule was run. Not to be altered after
a score is seen.

CAUTION, written now. These rules were written knowing how the two readers differ on these same test sets (Deckie
stronger on major-labelled clips, Apple on minor-labelled ones; letters X5, X6 and X9). A gain here is a lead to
confirm on songs neither reader has been compared on, not a confirmation. Seven rules are seven looks, with no
correction for the number of looks.

THE CLIPS. Letter X9's pooled set, assembled as kt_x9.py compare and kt_x6b.py x9_lines assemble it: every clip with a
plain major or minor label (kt.key_of, which matches flats and sharps: "Bb minor" is "A# minor") and a key from
Apple.
  MTG: x5_same_songs.tsv (1,270 clips; label and Apple's key), Deckie's 24 probabilities from x6_probs_mtg.tsv,
    joined by id; the two sheets' answers must agree.
  GiantSteps Key, original labels: x9_gs_key.tsv with Apple's key from x9_giantsteps_apple.tsv (603 clips).
  GTZAN: x9_gtzan.tsv with Apple's key from x9_gtzan_apple.tsv (836 clips).
  GiantSteps+ is not used: it is the same recordings as GiantSteps Key with other labels, and no recording counts twice.
Right means the home note and the mode both match the label.

DECKIE'S ANSWER, as shipped and read from the sheets. Its likeliest key is the largest of its 24 probabilities. It
SHOWS A KEY when that key's probability is at least 0.5; otherwise it shows the HOME NOTE ONLY when the largest
home-note probability (major and minor on the same note added) is at least 0.5; otherwise it is NOT SURE. Before the
comparison, the answer recomputed from the probabilities must equal the sheet's answer on every clip.
  DECKIE NAMES A KEY only when it shows one. DECKIE NAMES A HOME NOTE when it shows a key (that key's home note) or
  shows the home note only (that note); when not sure it names neither.
  SURE means Deckie's likeliest key has a probability of at least SURE (0.8), a number fixed here as "very likely",
  not tuned. A sure key is always a shown key.
APPLE names one key on every clip used (it gives no probability).

THE RULES. Each gives, per clip, a key, a home note only, or not sure.
  A0  Apple alone: Apple's key.
  D0  Deckie alone, as shipped: its key when it shows one, else its home note when it shows one, else not sure.
  C1  Agreement only: Deckie's key when Deckie shows a key and Apple names the same key. Otherwise, when both name the
      same home note, that home note only. Otherwise not sure.
  C2  Deckie where it answers, Apple elsewhere: Deckie's key when Deckie shows one; Apple's key otherwise.
  C3  Apple unless Deckie is sure: Apple's key, replaced by Deckie's likeliest key when Deckie is sure.
  C4  The mode from the surer side: Apple's key, except when Deckie names the same home note as Apple (h) and
      Deckie's likelier mode on h (the larger of its probabilities for h major and h minor) differs from Apple's
      mode. Then the key is h in Deckie's mode if Deckie's probability for that key is at least twice its
      probability for h in Apple's mode, and Apple's key otherwise. The home note is always Apple's.
  C5  Agreement first, then Deckie if sure, then the home note: the key both name when they agree (Deckie shows a
      key and Apple names the same key). Where they do not agree: Deckie's key if Deckie is sure; otherwise the home
      note only, when both name the same home note; otherwise Apple's key marked as unsure. A key marked as unsure
      counts as a shown key, and is also reported on its own (how many, how many right).

THE MEASURES, on every clip above: pooled; each set alone; and split by the label's mode (pooled, and each set).
  For each rule: the share of clips shown a key; the share of shown keys right; the share of all clips given a right
    key (a home note only or not sure counts as not given one); the share given a home note only.
  Against Apple alone, on the clips where the rule shows a key: the rule's share right minus Apple's on those same
    clips, with kt_x5.compare unchanged (paired bootstrap, 10,000 draws, seed 20261204, 2.5th and 97.5th
    percentiles; exact two-sided sign test on the clips only one has right). For C2, C3 and C4, which show a key on
    every clip, this is also the comparison over all clips.
  The harmful error, the right home note with the wrong mode, per 100 shown keys, for the rule and for Apple on the
    same clips.
  The ceiling, for reference: the share of clips where at least one of the two readers has the right key, with
    Deckie's likeliest key (whatever its answer), and with Deckie's shown key only.
  BETTER THAN APPLE ALONE means the difference is above zero and its 95 percent interval excludes zero (lies wholly
    above zero). Every rule is judged on the pooled set; the single sets and the mode split are read as secondary.
  THE CHECK BEFORE THE COMPARISON. D0 on the pooled set must reproduce letter X9's pooled row within 0.2: 2,016 clips
    where Deckie shows a key, Deckie right on 72.8 percent, Apple 74.3. Otherwise nothing is to be read."""

SURE = 0.8                           # "very likely", fixed here, not tuned
THRESHOLD = 0.5                      # LearnedKey.keyThreshold, as shipped; read here, never changed
TWICE = 2.0                          # C4: Deckie's mode must be at least twice as likely as Apple's on the same home note
X9_POOLED = (2016, 72.8, 74.3)       # the check: kt_x9.py compare's pooled row
TOLERANCE = 0.2
RULES = ("A0", "D0", "C1", "C2", "C3", "C4", "C5")
