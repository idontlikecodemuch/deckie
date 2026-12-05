# Key trial X20: songs for people to label

Dated Dec 5, 2026. On that day the owner decided to add more songs for the key reader: more for the model to learn
from, and a fresh set to test on that no trial has looked at. No human-labelled dance, hip-hop or pop exists under a
licence that allows training a shipped model (searched twice: `x4-key-complete.md`, `mixer/keytrial/x9_more_songs.md`).
So the songs have to be labelled by people, on audio whose licence allows it. This letter makes that ready to hand
to people: which songs, how they are picked, how they are labelled, who could do it and at what cost, and what the
labels are likely to be worth. Nobody was hired, contacted or asked anything, and nothing was posted.

Made here: the two lists (`mixer/keytrial/x20_test.tsv`, `x20_train.tsv`), the script that makes them and compares
two labellers (`mixer/keytrial/kt_x20.py`), and the labelling page (`tools/key-labelling/`). No audio is committed.
Not legal or hiring advice. A figure marked [unverified] could not be checked against its source today.

## The decision for the owner

Three choices, in the order they arise.

1. **Start with a pilot or go straight to the full batch.**
   - *Pilot (cheapest sound option):* the owner and one DJ he trusts each label the same 100 songs of the training
     list with the page, alone. About 5 hours each. It measures what nothing else can: how long a song takes, how
     often two people agree, and whether the netlabel songs sound like music DJs play. The full plan's cost range
     below rests on a time per song that only this measures.
   - *Full batch:* 2,500 songs (500 sealed test, 2,000 training), every song labelled by two people, the
     disagreements by a third. About 190 to 420 hours of listening in all.
2. **Who labels.** The owner and a DJ for a few hundred songs at no cost; or paid musicians with trained ears, about
   $3,000 to $21,000 for the full batch, at the rates in section 4. Section 4 sets out each kind of person.
3. **What the first labels are for.** If only a few hundred songs get labelled, label the **sealed test batch
   first**. A fresh test of club music answers a question every trial has had to leave open (is a change better on
   music not yet looked at?). A few hundred training labels will not move the model by more than one training differs
   from the next (section 5).

What not to expect: **R&B and older party music cannot be filled** from open audio (about 47 R&B songs exist in all;
older party music from the 1970s to the 1990s none), and the open club music is netlabel and indie music, not the
chart and store releases on a DJ's stick (section 1).

## 1. How many songs, and which

### What open audio exists, by style

Counted on Dec 5, 2026, from each source's own licence field, keeping only CC BY (any version), CC0 and public-domain
marks or dedications (`DEPENDENCIES.md`, section 13). `python kt_x20.py survey <data>` remakes the table. A song's
style comes from its source's genre field or tags, which uploaders chose and which are often loose; the labeller
also records the style heard.

| Style | Free Music Archive (all open / not tied to the shipped model) | Internet Archive netlabels (releases) | All open songs | Also found, not used: ccMixter | Also found, not used: Jamendo (MTG-Jamendo listing, CC BY) |
|---|---:|---:|---:|---:|---:|
| House | 194 / 12 | 97 | 291 | 116 | 177, deep house 44 |
| Techno (with minimal) | 240 / 10 | 314 | 554 | 157 | 188 |
| Drum and bass (with jungle, breaks, dubstep) | 87 / 16 | 152 | 239 | 91 | 39, dubstep 27, breakbeat 34 |
| Hip-hop | 744 / 66 | 95 | 839 | 427 | 247, rap 186 |
| R&B and soul | 29 / 2 | 18 | **47** | 26 | 44 r&b, 43 soul |
| Pop | 481 / 28 | 59 | 540 | 37 | 436 |
| Disco and funk | 59 / 3 | 85 | 144 | 273 | 57 disco, 40 funk |
| Reggae, latin, afro (the nearest open stand-in for older party music) | 67 / 6 | 91 | 158 | 78 | 19 reggae, 33 latin |
| Other club (dance, electro, trance, downtempo, trip-hop) | 285 / 13 | 579 | 864 | 568 | 133 dance, 133 trance |
| Netlabel releases with no style tag | | 3,318 | 3,318 | | |

"Not tied to the shipped model" leaves out the 2,371 Free Music Archive recordings the shipped model was trained on
and every other recording by their artists. Those artists cover most of the archive's open club and hip-hop music,
which is why the Free Music Archive gives the test batch so little.

Licences. Free Music Archive: of 8,352 open tracks, CC BY 6,960, CC0 1,014, public domain 378. Internet Archive
netlabels: 77,314 releases, of which 4,808 are open (CC BY 2,472, CC0 1,071, public-domain mark or Creative Commons'
old public-domain dedication 1,265); 94 percent are non-commercial, no-derivatives, share-alike or have no licence.

### The sources, how the audio is fetched, how the licence is shown

| Source | How the audio is fetched | How the licence is shown | Used |
|---|---|---|---|
| Free Music Archive research archive (`fma_metadata.zip`, `fma_full.zip`, `os.unil.cloud.switch.ch/fma/`) | each song whole, read out of `fma_full.zip` (943 GB) by HTTP range requests (`kt_remote_zip.py`), as letters X4 and X7 read `fma_large.zip` | the track's own `track.license` field in `tracks.csv` (the archive's 2017 record); the song's page names its author | **yes** |
| Internet Archive, `netlabels` collection | the release's metadata (`archive.org/metadata/<id>`), then one MP3 of 1.5 to 12 minutes from `archive.org/download/`, chosen by a fixed hash; the release list from the search API's scrape endpoint | the release's `licenseurl`, which covers every file of the release; the page names the label and artist | **yes** |
| ccMixter (`ccmixter.org`) | its query API lists uploads with their licence, but its `robots.txt` asks programs to keep out of `/api/`, and its file links answer a script with HTTP 403 | the upload's `license_url` | **no**: the site asks programs not to; the survey's one listing is not kept. By hand, through the site, it would add about 1,700 songs, mostly hip-hop, funk and downtempo, many of them remixes of shared vocals |
| Jamendo | through its API (needs an account) or Openverse's index | per track, on the track's page | **no**: the MTG-Jamendo listing's own terms say the collection is "solely for non-commercial research" unless Jamendo agrees ([repository README](https://github.com/MTG/mtg-jamendo-dataset)); 3,122 of its 55,701 tracks are CC BY. A question for the attorney, and an account the owner would have to open |
| Incompetech | one composer's library | CC BY 4.0, site-wide | **no**: 1,443 pieces by one person, written as library music in many styles; one composer would dominate whatever style it filled |
| Wikimedia Commons, Openverse at large | | mostly CC BY-SA (share-alike, excluded) | no |
| Pixabay, YouTube Audio Library, Bandcamp, SoundCloud | | not Creative Commons, or no download a program may use | no |

**What cannot be filled.** R&B and soul: 47 open songs in all, and the tag is loose. Older party music (1970s to
1990s soul, disco, boogie, freestyle, classic hip-hop, 1980s pop): none; those recordings are under copyright, and
the US public domain reaches only recordings published before 1926 (dance bands and early jazz, not party music)
[unverified for any other country]. Chart pop and current store club releases: none under these licences. The
open club music is netlabel music, mostly made by small labels between 2000 and 2015; how close it sounds to a DJ's
crate is the pilot's question.

### The two lists

`python kt_x20.py lists <data>` makes them from the catalogues saved by `survey`, with fixed seeds. The committed
files hold an id, the source, the licence and the style, and nothing else (no artist or title; an Internet Archive
id is a hash of the release's identifier, because identifiers often carry an artist's name).

**The sealed test batch: 500 songs** (`x20_test.tsv`, SHA-256 `13f023b0…691c`). Chosen first, at random within each
style, from catalogue fields only: no model output was read to choose it. Left out of it: every recording the
shipped model was trained on, every recording by those recordings' artists, every song with a human key already
(FMAK), and untagged releases. At most two songs per artist. Result:

| Style | Songs | Free Music Archive | Netlabels |
|---|---:|---:|---:|
| R&B and soul | 10 | 0 | 10 |
| Disco and funk | 40 | 2 | 38 |
| Reggae, latin, afro | 40 | 3 | 37 |
| Drum and bass | 60 | 6 | 54 |
| House | 60 | 6 | 54 |
| Techno | 80 | 2 | 78 |
| Hip-hop | 80 | 46 | 34 |
| Pop | 40 | 12 | 28 |
| Other club | 90 | 2 | 88 |
| **All** | **500** | **79** | **421** |

Licences: CC BY 294, CC0 147, public domain 59. 428 artists.

**The training batch: 2,000 songs** (`x20_train.tsv`, SHA-256 `71363bcb…5b21`). From what is left after every artist
of the test batch is taken out, at random within each style, at most eight songs per artist and up to three songs
of one netlabel release (733 rows are a release's second or third song). Styles that ran short were filled from
techno and other club music, in that order:

| Style | Songs (asked) | Free Music Archive | Netlabels |
|---|---:|---:|---:|
| R&B and soul | 26 (30) | 20 | 6 |
| Disco and funk | 58 (90) | 37 | 21 |
| Reggae, latin, afro | 84 (100) | 48 | 36 |
| Drum and bass | 160 (160) | 55 | 105 |
| House | 137 (220) | 89 | 48 |
| Techno | 514 (400) | 108 | 406 |
| Hip-hop | 345 (500) | 312 | 33 |
| Pop | 196 (250) | 154 | 42 |
| Other club | 480 (250) | 82 | 398 |
| **All** | **2,000** | **905** | **1,095** |

Licences: CC BY 1,382, CC0 463, public domain 155. 570 artists. About 11,000 more eligible songs stay in the pool
(`<data>/x20_pool.tsv`, not committed), most of them untagged netlabel music.

**Why these sizes.** 2,000 training songs roughly doubles the 1,129 human-labelled recordings the model has, and is
about twice the club clips that, in letter X2, gave a model of the same size a home note level with Apple's
(section 5). 500 test songs is what two people can label in a few weeks; it is **not** enough for small differences.
A paired comparison on 500 songs tells a lead of about 6 points from chance 80 times in 100; 1,000 songs about 4
points; 2,000 about 3 (`kt_x9.py need`'s formula with letter X5's 22 percent of songs where only one reader is
right). So the sealed test checks direction and large effects on club music; the pooled MTG, GiantSteps and GTZAN
comparison stays the place for small ones.

**Checked before this was written:** the test and training lists share no id and no artist; no shipped training
recording or its artist is in the test list; running `lists` again gives byte-identical files.

**What the test batch has already met.** Its netlabel songs may include clips that letters X10 and X11 used as
unlabelled teaching audio for trial models (3,649 netlabel excerpts; their list is not in the repository, so they
could not be left out). Those trial models were not shipped, and no label of these songs has ever existed. The
shipped model has never heard any song of the test list.

## 2. How songs are picked for the training batch

The committed training list is random within each style. There is a better use of labelling time, and it is offered
as `python kt_x20.py pick`:

- **Pick where the readers are least sure or disagree.** Run Deckie's reader (and, on a Mac, Apple's) on the pool;
  then fill half of each style's share with the songs where the two readers name different keys, then those where
  the top probability is lowest; fill the other half at random. A label on a song the reader already gets right
  teaches it little; a label where it is unsure, or where two readers split, teaches it where it is weak, which the
  trials found to be the home note on dance music and then the mode on minor songs. This is "active learning";
  studies report that it reaches a given accuracy with fewer labels, though how much fewer varies widely and it can
  fail to help [general finding; not measured here].
- **What it does to the batch.** It fills the batch with hard songs: unclear keys, modal and blues songs, key changes,
  drum-heavy tracks. Expect more "cannot tell", more disagreement between labellers, and longer times per song. The
  model then sees more hard cases than real crates hold, which can tilt it (for example toward minor, if the hard
  songs are mostly minor). The random half keeps the batch's mix close to the real one, and the lean and temperature
  are fitted afterwards on validation songs as every trial does.
- **Why the test batch must never be picked that way.** A test picked where today's reader is unsure would be a test
  of the reader's own weak spots, chosen by the reader. Any later reader would be scored on songs selected because
  the old one failed them, which flatters any change and makes old and new readers incomparable. The test batch is
  random within styles, chosen before any model reads it, and `pick` refuses a pool that holds a test song.

## 3. The method

### What a labeller records, per song

On the page (`tools/key-labelling/`):

1. **What they hear:** *one key*; *the key changes*; *another mode*; or *cannot tell*.
2. For *one key*: the **home note** (the note the music rests on) and **major or minor**.
3. For *the key changes*: the first key and the key it changes to (both home note and major or minor).
4. For *another mode*: the home note and its **third** (major third, minor third, none heard, or both as in blues),
   and the mode's name if known (dorian, phrygian, mixolydian and so on). A dorian or aeolian tune has a minor third
   and counts as minor for training; a mixolydian or lydian tune a major third and counts as major; this is how
   letters X4 and X9 read GiantSteps+'s modal labels "by their third".
5. For *cannot tell*: why (no pitched notes, too ambiguous, sound problem).
6. **How sure:** sure, fairly sure, or a guess.
7. Optional: the style heard, and a short note.

The page records the seconds from opening the song to saving it, and the seconds of music played.

### Why these fields: how the published key sets were made and what went wrong

- **GiantSteps Key (604 clips)** took its keys from a Beatport forum where users reported wrong keys, then checked
  by people ([Knees et al., ISMIR 2015](https://www.ismir2015.uma.es/articles/246_Paper.pdf)). One plain major or
  minor label per clip. A later paper notes that a set made from disputed labels holds many tracks that are
  especially hard ([ISMIR 2018](https://ismir2018.ismir.net/doc/pdfs/220_Paper.pdf)).
- **GiantSteps+ (600 of the same recordings)** was relabelled by people with a confidence and comments, and on 500
  tracks with key changes and modal labels ([Zenodo record 1095691](https://zenodo.org/records/1095691)). **The two
  labellings of the same recordings agree on the full key on 390 of 467 clips (83.5 percent)**; of the 77 that
  differ, 14 differ only in mode, 5 are relative keys, 15 a fifth apart and 43 further apart (counted here from
  `x9_gs_key.tsv` and `x9_gsplus.tsv`, modal labels read by their third). So a single plain label was wrong, or
  arguable, on about one clip in six; and a plain major/minor field has no place for a modal or changing piece.
- **GiantSteps-MTG-key (1,486 clips)**: one annotator, revised by a second, with a confidence of 0 to 2
  (`r-key-parity.md`; [Zenodo record 1101082](https://zenodo.org/record/1101082)). Its confidence field is what made
  a "high confidence" subset possible.
- **GTZAN's keys** have two independent labellings; they agree on the home note's family on 85.8 percent of 837
  clips, but on only 64 of 81 hip-hop clips (79 percent) and 67 of 98 blues clips (68 percent); the second labelling
  gives no mode on many clips (`x9_more_songs.md`).
- **FMAK** (the human labels the shipped model learned from): one expert, a sample cross-checked by two
  (`x3-key-training-data.md`).

What follows from them: two independent people on every song (one person is wrong or arguable on one song in six);
a way to say "modal", "changes" and "cannot tell" instead of forcing a key; a confidence on every answer; and
known-key songs mixed in to measure each labeller.

### Two people on every song, and what happens when they disagree

- Each song is labelled by **two people working alone**, in a different order each (`kt_x20.py fetch --seed`).
  Neither sees the other's answer or any reader's.
- `kt_x20.py compare` takes the two CSVs. **Agreed** (kept as a label): both name the same plain key; or the same
  home note and third under "another mode"; or both say the key changes, or both cannot tell (kept, but not used to
  teach a key).
- **Disagreed** (about 15 to 20 percent of songs, by the GiantSteps and GTZAN figures above): the songs go, as a list
  the page opens, to a **third person**, who labels them without seeing either answer. A label is kept where the
  third agrees with one of the two; otherwise the song is marked "disputed" and left out of training and of the test
  score (and counted, so the test's coverage is known).
- For training, a song agreed with "a guess" from either person may be kept at a lower weight or left out; that is
  decided before training, on the agreement figures alone.

### Checking the labellers

- **Check songs**: 40 songs whose key is already known (FMAK's human labels on open Free Music Archive songs, saved
  to `<data>/x20_check.tsv` and kept out of the repository so no labeller can look them up). One in about twenty
  songs on each list is a check song; the page does not mark them.
- `compare --checks` gives each labeller's score on them. A labeller below about 80 percent on the full key or 90 on
  the home note in the first 20 check songs is retrained or replaced [the thresholds are a proposal: FMAK's own
  labels are one expert's, so a check song is itself wrong now and then].
- Weekly: agreement between the two, and each person's share of "cannot tell" and of "a guess", so drift is seen.

### How long a song should take

About **2 to 4 minutes** for a song with a clear key (listen to the start, the middle and a loop; check the home
note against the held note; check major against minor with the chords), longer for an ambiguous one. This is an
estimate from letter X3 [unverified]; the page records each answer's time, and the pilot measures it. Above about 6
minutes a song should go to "cannot tell" with a note, not on and on.

## 4. Who could do it, and what it costs

Not hiring advice. Every rate here is a market range read on Dec 5, 2026, not a quote.

### Who can label keys by ear reliably

People who name keys every day: **musicians with ear training** (conservatory and university music students and
graduates, music-theory teachers, session players, especially keyboard players and producers); **DJs who mix in key
by ear** (they hear the home note and the clash of a wrong key, though often name keys on the Camelot wheel rather
than as note names); **music transcribers**. Untrained listeners are not reliable at the mode, and many not at the
home note; a crowd platform would need a qualifying test of check songs and would lose most applicants [inference].

Where such people are found: university music departments and conservatories (student job boards); music
transcription and music-production freelancers on general freelance marketplaces; local DJ and producer communities;
research-participant platforms with a qualifying test.

### The working

| Step | Listens |
|---|---:|
| 2,500 songs, two people each | 5,000 |
| Check songs, one in twenty | about 250 |
| Third listener on disagreements, 15 to 20 percent of 2,500 | 375 to 500 |
| **Total** | **about 5,600 to 5,750** |

At 2 to 4 minutes a listen: **190 to 385 hours**, plus about 10 percent for a pilot and training: **about 210 to
420 hours** of paid listening.

| Option | Rate | Full batch (210 to 420 hours) | Sources and doubt |
|---|---|---:|---|
| **The owner and a DJ he knows, a few hundred songs** | none | 0 | 300 songs, both labelling all: 600 listens, **about 20 to 40 hours, 10 to 20 each**; a third person for 50 or so disagreements, or the owner as tie-break if he did not label them. Labels: a 300-song test of club music (it tells a 7.5-point difference) or a pilot. The cheapest sound option |
| Music students or graduates, paid directly | $20 to $35 an hour | $4,200 to $14,700 | [unverified: typical student and early-career musician pay; no source read today] |
| Freelance musicians or transcribers on a marketplace | $15 to $50 an hour, plus the marketplace's fee | $3,200 to $21,000 | Upwork shows music transcribers in one country at $9 to $25 an hour, general transcription at $17 to $22, specialised transcription $30 to $90 ([music transcribers](https://www.upwork.com/hire/musical-transcription-freelancers/za/), [transcription jobs](https://www.upwork.com/en-gb/freelance-jobs/transcription/); read as search summaries, the US page refused to load); the fee [unverified] |
| A research-participant platform with a qualifying test | £9 or $12 an hour recommended, minimum £6 or $8, plus a fee of 33.3 percent (academic) or 42.8 percent (other customers) | about $3,600 to $7,200 if enough people pass | [Prolific: rates](https://researcher-help.prolific.com/en/article/2273bd), [pricing](https://www.prolific.com/pricing). Whether such a platform may be used to label data for a commercial model is a question for its terms [unverified]; how many people pass a key test is unknown |
| A data-labelling company | | | not priced: no published rate for music-key work was found |

**Time.** Two paid labellers at 10 hours a week each: about 10 to 20 weeks for the full batch. At 20 hours a week:
5 to 10 weeks. The sealed test batch alone (500 songs, about 1,150 listens, 40 to 80 hours): 2 to 4 weeks at 10
hours a week each.

What the labellers sign is for the attorney: that their labels are made for Deckie and may be published as Deckie's
own (the labels would then be under no one else's licence, as letter X3 noted).

## 5. What the labels are worth

My best estimate, with the reasons and the doubt. "Points" are every-song exact (home note and mode right) on club
music.

**What the trials have shown that bears on it.**

1. *In-domain human labels do move this model.* Letter X2 trained the same small model, for evaluation only, on
   about 870 to 1,050 human-labelled Beatport club clips. It scored 63.9 on unseen MTG artists, 67.7 on GiantSteps Key
   and 81.6 on GiantSteps+, against the shipped model's 60.9, 63.6 and 79.9: **3 to 4 points more on club music**
   from about a thousand club labels, and song for song level with Apple on MTG. That model cannot ship (share-alike
   labels on Beatport audio).
2. *More of the labels the model already has does not.* Letter X4: human labels and the untrained reader's labels
   were worth the same; adding 2,000 more reader-labelled clips changed nothing (61.5 to 61.7). Letters X10 and X11:
   the shipped model teaching itself on 7,000 open clips, a third of them netlabel club music, moved it 0.7 points
   toward Apple, within one training's wobble.
3. *One training differs from the next by 1.5 to 2.7 points* (X7, X11). A gain smaller than that is not seen
   without several trainings.
4. *Music that is not real recordings does not carry over.* Letter X8's made pieces taught the mode on made pieces
   (+3.3) and not on recordings (+0.9).

**The estimate.**

| Human labels of club and party music | Likely effect | Why, and the doubt |
|---|---|---|
| 500, all to the sealed test batch | **None on the reader; a fresh test.** It shows a difference of about 6 points or more on music no trial has looked at | The value is measurement: every decision since X4 has been made on sets already looked at |
| 1,000 (500 test, 500 training) | 0 to 2 points on club music | Half of X2's in-domain amount, and netlabel music is further from the test sets than Beatport clips were from each other; within wobble |
| 2,000 training (with 500 test) | **1 to 4 points on club music**, most of it in the home note; the mode on minor songs a point or two at most | X2's 3 to 4 points came from about 1,000 clips of the very kind it was tested on. Here there are twice as many labels but of netlabel music, judged on store music; the gap between the two is the main doubt, and the pilot is where it first shows. The model's size (235,598 numbers) may also cap it; X2's model was the same size |

On Apple: the shipped reader is level with Apple pooled (-1.5 points, interval -3.3 to +0.3). A gain of 1 to 4
points would put Deckie level or a little ahead on club music; it would not make it clearly ahead everywhere, and
the major half (where Deckie leads) could slip if the club labels are mostly minor. The fitted lean protects that.

**What would make me wrong.** If netlabel music turns out to sound like store club music, 2,000 labels could do
better than X2's 3 to 4 points. If the labellers agree on less than 80 percent of songs, the labels will be noisier
than MTG's and the gain smaller. If "cannot tell" is common on netlabel music (much of it is ambient or experimental
under its tags), the usable count falls.

## What I could not verify

- **The time per song.** 2 to 4 minutes is letter X3's inference; nobody has labelled a song with this page. The
  pilot settles it.
- **Every rate in section 4** beyond Prolific's published figures; the Upwork figures are search summaries, and its
  US page refused to load.
- **The licences.** Each Free Music Archive licence is the archive's 2017 record; each netlabel licence is the
  release's field, set by its uploader, and covers every file in the release; 1,265 netlabel releases rest on a
  public-domain mark or the old public-domain dedication. Whether Jamendo's CC BY tracks may be used despite the
  listing's non-commercial terms, and whether a crowd platform may be used for this, are for the attorney.
- **The style tags.** They are the uploaders' words, read by pattern; a "funk" or "house" tag on a netlabel release
  is a hint, not a fact. The labeller's own style field will show how often they are wrong.
- **Overlap with letter X11's netlabel excerpts.** Their list is not in the repository, so test songs among them
  could not be left out (section 1).
- **The netlabel songs as fetched.** 24 songs were fetched and played (appendix B); the rest were not, and some
  releases will have no MP3 of the right length or fewer songs than a list asks for (the fetch reports each).
- **The Internet Archive catalogue moves.** The lists are fixed; a release removed later will not fetch. The
  catalogue files' SHA-256 values on Dec 5, 2026 were: `ia_netlabels.json` `6e99eff1…3ae43`, `tracks.csv`
  `f73260fd…5d6b`, `genres.csv` `cbd1d1b8…71da2`, `fma_keys_metadata.csv` `7ec4bd22…190d`, the credit list
  `8769b179…87f5` (pinned).

## Appendix A: a brief for a labeller

> **Naming the key of songs by ear**
>
> You will hear about [number] songs, one at a time, on a page that runs on your computer. For each, tell us the
> key: the note the music rests on (the home note) and whether it is major or minor. Most songs are club music,
> hip-hop or pop, released under open licences by small labels.
>
> **For each song**
> 1. Listen to the start and the middle; loop a few bars where the harmony is clearest.
> 2. Find the home note: click notes on the keyboard, or hold one under the music, until one sounds like home.
> 3. Play the major and the minor chord on that note and choose the one that fits.
> 4. If the key changes, say so and give both keys. If it is in another mode (for example dorian or mixolydian), say
>    so and give its third. If there are no pitched notes, or you cannot tell, say that: an honest "cannot tell" is
>    worth more than a guess.
> 5. Say how sure you are.
>
> **Please**
> - Work alone, with headphones, in a quiet room. Do not look songs up or use key-finding software or apps.
> - Take about 2 to 4 minutes a song; if one takes more than 6, mark it "cannot tell" with a note.
> - Work in sittings of about an hour with a break; tired ears drift.
> - Some songs have a known key and are there to check the method; you will not know which.
> - Your answers save as you go; you can stop and carry on at any time.
>
> **Pay and terms:** [to be filled in by the owner].

## Appendix B: the page, as tested on Dec 5, 2026

On this Mac, in the app's browser pane (Chromium), with 24 songs fetched by `kt_x20.py fetch` from the training list
(14 Free Music Archive songs whole, 10 netlabel songs, 3 of them check songs; 280 MB, outside the repository) and
`serve.py` on 127.0.0.1. Checked:

- The page loads the list, shows "Song 1 of 24" and the song's length; no file name, title or reader's guess appears.
  `/session` returns only `id` and `file`; an audio path outside the list (`../`) gets 404.
- Play and pause (button and Space), Start, Middle (M), forward five seconds (right arrow): the playhead moved to the
  expected seconds. Loop from here (8 seconds): after 10 seconds of play the playhead was back inside the loop; the
  seconds-played counter did not count the jumps. A click on the close-up bar at three quarters of its width put the
  playhead at 75 seconds in a 60-to-80-second window.
- The keyboard: D, then major and minor chords, then "Hold the note"; clicking F while holding retuned it to
  349.2 Hz (F4); pressing again stopped it. No errors in the console.
- Answers of each kind: saving with no answer says what is missing; one key (A minor, sure, saved with Enter); key
  changes (D minor to F major, with a style and a note); another mode (E, minor third, phrygian, a guess); cannot
  tell (asks why; then saved). Each was a line in `labels-A.csv` with its seconds. "Later" moved a song to the end.
- Stop and resume: reloading the page opened at the first song without an answer ("4 of 24 answered"); "Previous"
  showed the saved answer selected.
- A second labeller's server (another port) saved four answers and refused an id not on the list (HTTP 400).
  `kt_x20.py compare` on the two files reported agreement on kind, home note, mode and key, how the disagreeing keys
  relate, each labeller's check-song score, and wrote the agreed labels and the third listener's list.
- `kt_x20.py pick` on made-up probabilities filled each style's share; given the test list as a pool it refused.

These answers were made to test the page; they are not labels and stay outside the repository. Not checked: Safari,
Firefox and Windows; a phone or tablet; a labeller who is not the author of the page.
