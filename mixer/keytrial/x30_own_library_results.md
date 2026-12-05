# Key trial X30: the owner's own library as fresh test songs

Dated Dec 5, 2026. On that day the owner approved using his own music library as test songs: published lists give
keys worked out by people for well-known commercial recordings, with no audio, and he owns many of them. Matched to
his library, those songs become a private test set of the kind no public set with audio has (hip-hop, pop, R&B,
older hits). **The songs are for testing only, never for training or tuning anything.**

Nothing in this page or in the repository comes from the library except totals and percentages: no title, artist,
album, file name, folder, path, audio or per-song row. Everything with a song in it is in a git-ignored folder on the
owner's Mac. Nothing from the library was sent to any outside service: the lists were downloaded whole and matched on
the Mac. The library was only read.

Words used: the **home note** is the note a song rests on; the **mode** is major or minor; a **full key** is both; a
**shown key** is one the reader is at least half sure of. The **candidates** are key trial X29's
(`x29_candidates.md`); X30 supplies fresh songs for them and changes nothing X29 fixed.

## Where it stands

- **Part 1 is done:** the lists are gathered, matched to the library through its crate files, and the rest is one
  command, `python kt_x30.py all` (below).
- **Part 2 has run, once.** With the drive connected on Dec 5, 2026, all 256 scored songs (the 261 strict matches
  less the 5 the lists disagree on) were found on it with the crate's SHA-256. The shipped reader read all 256 and
  the sorting into club, other and unclear was done for all 256, in about four minutes together. Apple read all 256
  and gave a key on 255: the first 40 through copies on the Mac's own disk (10 at a time, each batch deleted once
  read, about 8 minutes), the other 216 in place once the owner had let the simulator use the external drive (about
  41 minutes, some 11 seconds a song). Free disk stayed at 31 to 32 GB, above the 30 GB floor. The tables are at
  the end of the comparison.

## The lists

Only lists whose labels were made by people are used; keys made by a program or taken from a shop are not. None of
these lists comes with audio. Not legal advice: each list's stated terms are recorded as found.

| List | Where it is published | Songs | Who labelled, and how | What a label can be | Stated terms |
|---|---|---:|---|---|---|
| KeyFinder data set, version 2 | the KeyFinder site (`ibrahimshaath.co.uk/keyfinder`), a spreadsheet and a PDF | 1,000 | four people named in the sheet; how they worked is not described for this version (an earlier 100-song list's method is) | one of 24 keys (note, and "m" for minor) | a copyright notice by the author, 2014; no licence stated |
| McGill Billboard, 2.0 | the DDMAL lab at McGill (`ddmal.music.mcgill.ca`), index and annotations as archives | 890 chart slots, 740 distinct songs, US Hot 100, 1958 to 1991 | the lab's trained annotators, chord by chord, each song's tonic in its header | the home note only (no mode); it can change within a song | CC0 (the lab waived all rights); users are asked to cite the project's ISMIR 2011 paper |
| Isophonics key files | the Centre for Digital Music, Queen Mary University of London (`isophonics.net`), one archive per artist | 224 with key files: The Beatles 179, Queen 20, Carole King 7, Zweieck 18 (the Michael Jackson archive has no keys) | people, as timed key regions; the Beatles keys are marked "use with care" (the main key is always there, changes may be missing), the others "moderate confidence" | a home note, with minor or a modal name where given (major otherwise); a song may have several regions | none stated on the pages read; the labels follow particular CD issues |
| Rock Corpus, RS 200, version 2.1 | the Rock Corpus site (`rockcorpus.midside.com`), one archive | 200 songs from Rolling Stone's 500 greatest | two people analysed every song separately | the home note only; the site says major and minor are not told apart; key changes are marked | CC BY 4.0 (credit the Rock Corpus); nothing of it is redistributed here |
| Hooktheory, the Sheet Sage data | the Sheet Sage project's data repository on GitHub (`sheetsage-data`, `Hooktheory.json.gz`) | 26,175 song sections, 15,213 distinct artist and song names | users of the Hooktheory website, transcribing sections of songs (aligned to the recording) | per section: a home note and a scale (major, natural minor, or another mode); key changes within a section are listed | CC BY-NC-SA 3.0 (attribution, non-commercial, share-alike) |

Looked at and not used: **FMAK** (Free Music Archive songs, not commercial recordings, and the source of the shares
key trial X25 counted, so not independent of the candidates); the **Robbie Williams** set (offered only through a
page that needs a sign-in, licence not stated); **GiantSteps, GiantSteps+, the MTG set and GTZAN** (already used by
every trial); keys from shops, streaming services or programs, and key tags inside files.

How each list's label is read (`kt_x30.py`, `read_keyfinder` and the readers after it): KeyFinder, the key as given. Billboard, the
header's tonic, and a song whose tonic changes is left out. Isophonics, a song with one key region is used (a plain
or minor label is a full key, a modal label a home note); a song with several regions is left out. Rock Corpus, the
home note only when both analysts start in the same key and neither marks a change. Hooktheory, a song's sections
grouped by artist and song name: a full key when every section has the same home note and every section is major,
or every section natural minor; a home note when the home notes agree but a mode is another one or mixed; left out
when sections differ.

Parsed (no library involved): KeyFinder 1,000 full keys; Billboard 808 home notes, 82 left out (the tonic changes);
Isophonics 168 full keys, 7 home notes, 49 left out (mostly key changes); Rock Corpus 160 home notes, 42 left out
(35 key changes, 6 without both analyses, 1 where the analysts differ); Hooktheory 11,680 full keys, 1,743 home notes,
1,790 left out.

## How the matching was done

The library's songs were read from Deckie Desk's crate files on the Mac, without changing them: a crate file holds
each song's title, artist, file name, length and SHA-256, and what Deckie learned about it, but no audio. There are
two crate files. The larger holds 2,327 songs; every one of the 238 songs of the smaller is the same file (same
SHA-256) as a song in the larger, so the library here is 2,327 distinct files.

**Strict (the songs to be scored).** The same main artist and the same title, after setting aside case, accents,
punctuation, "&" against "and", a leading "The" and a featured-artist clause. Not a remix, edit, live take, cover,
mashup, instrumental, intro edit or other version (a fixed list of version words, in the crate's title, or in its
file name beyond the list's own words), unless the list names that same version. Words naming the same recording
(remastered, album version, original mix, mono) are ignored. Where the list gives a length (Billboard and Isophonics,
from their annotations' end), the crate's must agree within 5 percent or 10 seconds, whichever is larger.

**Loose (counted only, never scored).** The list's main artist found inside the crate's artist or the reverse, the
title equal once every bracketed part and every " - " ending is removed, a clean, explicit, radio or single version
allowed, any length. A true remix, live take, cover or mashup is still not a match.

**One label per song.** A song matched by several lists is kept only if their labels agree (a full key and a home note
agree when the home notes are equal); otherwise it is left out. Any full key makes it a full-key song.

The rules were tested on made-up names (`python kt_x30.py selftest`, 16 cases) before they were run on the crate.

## The totals

By list. A song is counted once per list; "loose adds" are songs matched only under the looser rule.

| List | Entries | Strict: songs | with a full key | home note only | label not usable | Loose adds | Why loose |
|---|---:|---:|---:|---:|---:|---:|---|
| KeyFinder v2 | 1,000 | 66 | 66 | 0 | 0 | 5 | artist written differently 4, version words 1 |
| McGill Billboard | 890 | 3 | 0 | 3 | 0 | 3 | length disagrees 3 |
| Isophonics | 224 | 0 | 0 | 0 | 0 | 0 | |
| Rock Corpus RS 200 | 202 lines | 6 | 0 | 6 | 0 | 2 | artist written differently 2 |
| Hooktheory | 15,213 | 230 | 188 | 27 | 17 | 42 | artist written differently 36, version words 7, file name 1 |

Pooled, one label per song:

| Rule | Songs | Full key | Home note only | Left out, the lists disagree | On more than one list |
|---|---:|---:|---:|---:|---:|
| Strict | 261 | 229 | 27 | 5 | 25 |
| Strict and loose together | 305 | 259 | 37 | 9 | 30 |

- Of the 229 strict full-key songs, 127 (55.5 percent) are labelled minor.
- Where two lists label the same song with a full key (KeyFinder and Hooktheory, 22 songs under the strict rule),
  they agree on 18 and disagree on 4. That is a rough sign of how far people's labels differ, and it is why a song
  the lists disagree on is left out.
- By source of the label: 164 full-key songs from Hooktheory alone, 44 from KeyFinder alone, 21 from two or three
  lists that agree; 23 home-note songs from Hooktheory alone, 3 from Rock Corpus, 1 from Billboard.
- If the owner leaves Hooktheory out (its terms say non-commercial; see "What I could not verify"), 73 songs remain:
  66 with a full key, 7 with a home note only.
- The older lists match few songs: the library is mostly 1990s and 2000s music, and Billboard ends in 1991,
  Isophonics is four artists, and the Rock Corpus is 200 rock songs.

## What the crate already holds for the matched songs

All 261 strict-matched songs are in the larger crate file. For each it holds:

- **A key, from Deckie's earlier reader, not the shipped one.** Every record's key came from `hpcp-whitened`, the
  pitch-profile reader of engine 0.4.0, analysed on Oct 29 and 30, 2026; 115 of the 261 are marked key uncertain.
  The shipped learned reader (engine 0.7.0, Nov 14, 2026) has not read these songs, and a stored key is not a fresh
  reading of either candidate. X30 does not use the stored keys.
- **No key from Apple.** A crate record has no place for one, and none of the files carries a key tag (the build's
  file list records title, artist and tempo tags only). Apple has to read every song.
- **No style class scores.** The crate's `style` block is YAMNet's mean embedding, which names no kind of music (key
  trial X25, "What Deckie's style reading is"), so the club, other or unclear sorting needs the audio again.
- The file's size and SHA-256, which is how `kt_x30.py` finds each song on the drive and makes sure it is the same
  file.

## Once the drive is connected: one command

```bash
python kt_x30.py check
```

```bash
python kt_x30.py all
```

`check` lists what is still missing without reading anything. `all` keeps the Mac awake for as long as it runs,
works at the lowest priority, and does, in order (each step skips what it has already done, so it can be run again):

1. **locate**: each scored song's file under the drive's folders, by its place in the crate and then by size, kept
   only if its SHA-256 is the crate's. Read-only.
2. **deckie**: builds `deckie-keyparity` from this checkout (release, two jobs) and runs the shipped reader with the
   published file on every located song, whole, in place, as `kt_x9.py` does; the 24 probabilities are kept.
3. **style**: YAMNet's mean class scores over each whole song at 16 kHz (key trial X25's code and its published
   weights), for X25's rule.
4. **apple**: boots the simulator `deckie-mubench` (and no other), builds and installs `tools/mubench`, and reads one
   song in place, waiting at most five minutes; if the simulator cannot open the drive, the songs are copied to the
   private folder in batches of 10, never below 30 GB free, and each batch is deleted once read. Setting
   `"apple_in_place": false` in `config.json` goes straight to copies, as the drive needs. Apple's key is its longest key range. The simulator is
   shut down at the end.
5. **tables**: the comparison below, written between the marks at the end of this page, totals only.

The private folder holds a `config.json` with the crate files, the drive's folders, YAMNet and a Python with
TensorFlow for it; these were set up on Dec 5, 2026 and the steps were run end to end on made-up tones (not on any
song of the library): the shipped reader, the YAMNet step, and Apple's step in the simulator `deckie-mubench` (iOS
27.2, build 24B8117, as on Dec 4), both reading in place and through copies, gave an answer for each tone and shut
the simulator down after.

## The comparison, fixed before any score

On the strict full-key songs Apple gives a key, three readers: **the shipped file** as shipped; **candidate B** of
X29, the shipped file with the "dance only" lean (78.3 percent minor for songs sorted club, the shipped 55.2 for every
other song, applied as `kt_x29.py` applies it); and **Apple**. Candidate A needs three new trainings and is not part
of X30. X29's measures:

1. Among the keys a reader shows: its share right minus Apple's on the same songs, with the paired interval and sign
   test of `kt_x5.py`. Ahead means above zero with an interval that excludes zero.
2. Every song given a key: key right, for all three.
3. Candidate B against the shipped file: better means key right on every song is higher with a paired interval that
   excludes zero, and the songs not sorted club are not worse by more than half a point.
4. Beside them: home note right; mode right given the home note, for major- and minor-labelled songs; share shown a
   key; share sorted club.

And on the home-note songs Apple gives a key: the home note right, for each of the three.

Added on Dec 5, 2026, after part 1 and before any song was read: every table is given twice, (A) on all the strict
songs, the main result, and (B) without the songs whose only label is from Hooktheory, the list whose terms say
non-commercial. The owner has been told of those terms and has not ruled on them. Nothing else changes.

<!-- tables: written by kt_x30.py tables; begin -->

### A. All the strict songs (the main result)

Songs with a label: full key 229, home note only 27. Read by all three and sorted: full key 228, home note only 27. Full-key songs sorted club 12.3 percent, other 59.2, unclear 28.5.

#### 1. The keys each reader shows, against Apple on the same songs

| Reader | Songs shown a key | Reader right | Apple right | Reader minus Apple, points | 95 percent interval | Only the reader right | Only Apple right | Sign test, p | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| the shipped file, as shipped | 195 | 75.4 | 80.5 | -5.1 | -10.3 to 0.0 | 8 | 18 | 0.076 | level |
| candidate B (the shipped file, dance only) | 193 | 75.6 | 80.8 | -5.2 | -10.4 to 0.0 | 8 | 18 | 0.076 | level |

#### 2 and 4. Every full-key song given a key

| Reader | Songs | Key right | Home note right | Mode right given the home note, major-labelled | minor-labelled | Shown a key |
|---|---:|---:|---:|---:|---:|---:|
| the shipped file, as shipped | 228 | 68.9 | 71.5 | 93.4 | 98.9 | 85.5 |
| candidate B (the shipped file, dance only) | 228 | 69.7 | 71.9 | 93.4 | 100.0 | 84.6 |
| Apple | 228 | 79.8 | 80.7 | 97.5 | 100.0 |  |

#### 3. Candidate B against the shipped file, every full-key song

Key right 69.7 against 68.9: +0.9 points (interval 0.0 to +2.2; B alone right on 2, the shipped file alone on 0; sign test p 0.500). On the 200 songs not sorted club: 0.0 points. By X29's rule B is not shown better.

#### The home-note songs

| Reader | Songs | Home note right |
|---|---:|---:|
| the shipped file, as shipped | 27 | 81.5 |
| candidate B (the shipped file, dance only) | 27 | 81.5 |
| Apple | 27 | 81.5 |

### B. Without the songs whose only label is from Hooktheory (non-commercial terms)

Songs with a label: full key 65, home note only 4. Read by all three and sorted: full key 64, home note only 4. Full-key songs sorted club 17.2 percent, other 51.6, unclear 31.2.

#### 1. The keys each reader shows, against Apple on the same songs

| Reader | Songs shown a key | Reader right | Apple right | Reader minus Apple, points | 95 percent interval | Only the reader right | Only Apple right | Sign test, p | Verdict |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| the shipped file, as shipped | 49 | 81.6 | 79.6 | +2.0 | -4.1 to +10.2 | 2 | 1 | 1.000 | level |
| candidate B (the shipped file, dance only) | 48 | 83.3 | 81.2 | +2.1 | -4.2 to +10.4 | 2 | 1 | 1.000 | level |

#### 2 and 4. Every full-key song given a key

| Reader | Songs | Key right | Home note right | Mode right given the home note, major-labelled | minor-labelled | Shown a key |
|---|---:|---:|---:|---:|---:|---:|
| the shipped file, as shipped | 64 | 68.8 | 68.8 | 100.0 | 100.0 | 76.6 |
| candidate B (the shipped file, dance only) | 64 | 68.8 | 68.8 | 100.0 | 100.0 | 75.0 |
| Apple | 64 | 73.4 | 73.4 | 100.0 | 100.0 |  |

#### 3. Candidate B against the shipped file, every full-key song

Key right 68.8 against 68.8: 0.0 points (interval 0.0 to 0.0; B alone right on 0, the shipped file alone on 0; sign test p 1.000). On the 53 songs not sorted club: 0.0 points. By X29's rule B is not shown better.

#### The home-note songs

| Reader | Songs | Home note right |
|---|---:|---:|
| the shipped file, as shipped | 4 | 100.0 |
| candidate B (the shipped file, dance only) | 4 | 100.0 |
| Apple | 4 | 100.0 |

<!-- tables: end -->

## What can be said

- **On these songs Apple reads keys better than Deckie.** On all 228 full-key songs Apple gave a key, Apple has the key
  right on 79.8 percent, the shipped file on 68.9 and candidate B on 69.7. Most of the gap is the home note (80.7
  against 71.5), not the mode: once the home note is right, all three nearly always have the mode right.
- **On the keys Deckie shows, it is behind, but the set is too small to say by how much.** The shipped file shows a
  key on 85.5 percent of the songs and has 75.4 percent of those right, against Apple's 80.5 on the same songs: 5.1
  points behind, with an interval from 10.3 behind to level, so by X29's rule it is level. Candidate B is the same
  (5.2 behind, 10.4 behind to level).
- **Candidate B changes almost nothing here.** Only 12.3 percent of the full-key songs are sorted club, so its lean
  touches few songs: it gains two songs (+0.9 points, interval 0.0 to +2.2) and loses none, and is not shown better
  by X29's rule.
- **Without the Hooktheory-only songs** (64 full-key songs with an Apple key), the picture is level and small: on the
  keys shown the shipped file is 2.0 points ahead of Apple (interval 4.1 behind to 10.2 ahead), and on every song it
  is 68.8 against Apple's 73.4. The two halves are too small to say whether they differ.
- **The home-note songs** (27) are 81.5 percent right for all three readers.
- **This is one look at a fresh set,** of the music DJs play at parties, and it disagrees with the earlier trials'
  near-level result on club music: on pop, hip-hop and R&B, Deckie's weakness is finding the home note. It is the
  first such reading and has now been seen; a second fresh set would be needed to test anything chosen because of it.

## What I could not verify

- **Hooktheory's terms say non-commercial.** Using its labels to test a product before release may or may not fit;
  that is the owner's decision, not a legal finding. `config.json` can name lists to leave out ("exclude_lists");
  without Hooktheory, 73 songs remain.
- **Hooktheory labels song sections, not whole songs.** A song counts as having one key only when all its labelled
  sections agree, and a song with only one section labelled rests on that one section.
- **How the KeyFinder labels were made** is not described for version 2; four people are credited.
- **The Isophonics and Billboard labels follow particular CD issues**; a different master of the same song can sit a
  little sharp or flat. The length check guards against a different version, not against a different tuning.
- **Whether a strict match is always the same recording.** The name rules exclude remixes, live takes, covers and
  edits by their words, but a recording re-made under the same title, or a file whose tags are wrong, would pass. On
  the 22 songs two lists share, the labels disagree on 4.
- **Whether any earlier key work read these songs.** No key trial from X2 to X29 scored a reader on the owner's
  library as far as their pages say, but earlier key-reader work in October 2026 did look at the library with older
  readers.
- **Why the simulator first could not open the external drive.** It stalled in the system's file-open call, and no
  permission request showed in the privacy log; after the owner allowed the simulator to use the drive, it read in
  place. Nothing was approved by this run.
- **The sorting** uses the published YAMNet in Python, as X25 did, not the engine's own copy of it.
