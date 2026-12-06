# Key labels made by people, for music that can be bought

Dated Dec 6, 2026. On that day it was decided that nobody will be paid to label songs by ear, and that the owner can
buy music. This letter answers one question: **which published sets of key labels made by people exist for
recordings that can be bought, and which albums or tracks would have to be bought to use them?**

Words used here. A song's **key** is its **home note** (the note the music settles on, such as A) and its **mode**
(major or minor; a few labels name an older mode such as dorian or mixolydian). A label made **by people** means
musicians or musicologists listened and decided. A **machine label** comes from a program's analysis; training on it
would teach Deckie another program's mistakes.

Nothing here was bought, and no audio was fetched. The label files counted below were read on Dec 6, 2026 into
`.scratch/key-labels/` (git-ignored), one folder per source. A fact marked **[unverified]** could not be checked
against its source today; a figure marked **[estimate]** is arithmetic on a price or count stated beside it.
Not legal advice.

## 1. The answer in short

**About 2,100 songs with key labels made by people can be had by buying music; about 1,000 of them are the
music DJs play.** Nearly all of the club music is in one list: the 1,000 tracks of the KeyFinder data set. The rest
is chart pop, soul and rock from 1958 to 2005. Buying all of it would cost roughly **$2,100 to $3,000** in single
tracks and a few CD sets [estimate]. No compilation, box set or harmonic-mixing album with keys checked by ear was
found, and no labelled set of current club, hip-hop or R&B releases exists apart from the KeyFinder list and the
three sets Deckie already scores on.

Ranked first by how close the music is to a DJ's, then by labelled songs per dollar:

| # | Buy | About | Labelled songs it yields | Styles | The catch |
|---|---|---|---:|---|---|
| 1 | **The KeyFinder data set's 1,000 tracks**, bought one track at a time | $1,000 to $1,500 [estimate: $1.00 to $1.49 a track; Beatport's general price is $1.49, lossless $0.75 more, per a third-party summary of its pricing, [cloudspress.com](https://www.cloudspress.com/beatport-pricing-subscriptions-and-track-purchase-faq-2026/)] | 1,000; about 980 after leaving out the songs also in Deckie's scoring sets | drum and bass, house, breaks, big beat, trip-hop, hip-hop, reggae, some pop and rock classics; mostly 1980s to 2014 | Artist and title only, no album or store id; 167 titles name a particular remix, edit or version that must be matched exactly; how the keys were made is not documented beyond the names of four people; no licence; whether every track is still on sale was not checked |
| 2 | **The McGill Billboard songs**, bought one track at a time | $740 to $950 [estimate: 739 songs at $0.99 to $1.29] | 739 (home note; mode only by reading the chords, see below) | US chart pop, soul, funk, disco, rock, 1958 to 1991 | No mode is given. The chart slots were sampled at random, so many songs are minor hits that may not be on sale. 67 songs change home note |
| 3 | **The Rock Corpus (RS 200) songs**, bought one track at a time | $200 to $260 [estimate] | 200 (about 188 if item 5 is bought, which holds 12 of them) | Rolling Stone's "500 greatest songs" list: rock, soul, Motown, some hip-hop, 1950s to 2000s | No mode is given; read from the analysis. Not dance music. The only labels here with a plain open licence (CC BY 4.0) |
| 4 | **Robbie Williams, five albums on used CD**: *Life Thru a Lens*, *I've Been Expecting You*, *Sing When You're Winning*, *Escapology*, *Intensive Care* | $10 to $40 for the five [one album seen at about $1.40 to $7.30 used on eBay today; the others not priced] | 66 | 1997 to 2005 British pop | Not dance music. Labels give modes such as dorian and mixolydian; some songs change key. No licence stated; the publisher's own download is gone (404), a copy is in ChoCo |
| 5 | **The Beatles, the 2009 stereo box** (13 albums, 17 discs) | $165 to $260 [seen today: $165 sold on eBay, $259.98 at Tower Records] | 179 | 1960s pop and rock | Not dance music. Labels made on the 1987 CDs; the publisher says to use the keys "with care". 21 songs change key; a few are labelled with older modes |
| 6 | **Queen, *Greatest Hits I, II & III: The Platinum Collection*** (3 CDs) | about $20 [seen today: $20.47 at Walmart, $22.99 at Tower Records] | 20 (14 from *Greatest Hits I*, 6 from *II*) | 1970s and 1980s rock | 12 of the 20 change key. The US *Greatest Hits* of 1992 has a different track list from the UK *Greatest Hits I* the labels were made on [unverified which list each edition of the Platinum Collection carries] |
| 7 | **Carole King, *Tapestry*** (1 CD) | about $10 [unverified] | 7 | 1971 singer-songwriter | 5 of the 7 change key; only 7 songs |

Left out of the list: Zweieck's *Zwielicht* (18 songs; German art-pop sold only through its publisher), and every set
whose labels give only the mode or are made by machines (sections 2 and 3).

**What the whole list would add.** Deckie's model was trained on 1,129 recordings labelled by people. The seven
purchases come to about 2,100 distinct songs (2,211 labels; the sources share roughly 80 to 90 titles between them, which gives those songs
two independent labels). Of these, about 1,000 are club and hip-hop music, and the rest is older pop, soul and rock.

**The biggest doubt.** Key trial X33's learning curve, measured on the lab's smallest models, gives about one point
for ten times the labels; the trials that added labels to the shipped model agreed with it. The case for buying is
that these labels are of a different kind of music, which no trial could test. A small first purchase answers that
before the rest is bought (see section 5).

**A question for the owner and his attorney, not answered here.** Every recording the shipped model has learned from
so far is under CC BY, CC0 or public-domain terms. These purchases would be commercial recordings. Three download
stores' terms read today say something explicit:

- Apple's Media Services terms (updated Sep 14, 2026) say content may not be used "to train, fine-tune, or improve
  any artificial intelligence model or other software" ([apple.com](https://www.apple.com/legal/internet-services/itunes/us/terms.html), section F).
- Qobuz's terms restrict use of its music files "in connection with artificial intelligent technologies" without the
  rights holders' authorisation ([qobuz.com](https://www.qobuz.com/us-en/legal/terms), article 7).
- Bandcamp's terms licence downloads "solely for personal, non-commercial use" ([bandcamp.com](https://bandcamp.com/terms_of_use)).
- Beatport's terms could not be read (the page refused an automated read, HTTP 403) [unverified].
- A CD bought new or used is not sold under a store's online terms. Whether that matters is the attorney's question.

## 2. Every source checked

"Overlap" means the same recordings as one of Deckie's three scoring sets: MTG's Beatport set (Zenodo 1101082),
GiantSteps Key (604 clips, with GiantSteps+) and GTZAN. Those songs cannot be trained on without shrinking the
yardstick. They are flagged, not removed. Overlap was checked by artist and title against MTG's spreadsheet, the
243 GiantSteps clips whose source sheet names the song, and GTZAN's artist and title index
([vbn.aau.dk, GTZANindex.txt](https://vbn.aau.dk/ws/portalfiles/portal/300255352/GTZANindex.txt), 2012). The other
361 GiantSteps clips are named only by a Beatport id and were not checked.

| Source | What it is | Who made the key labels | Songs, styles, years | Label form | How a recording is identified; risk of the wrong version | Label terms | Overlap with the scoring sets | Verdict |
|---|---|---|---|---|---|---|---|---|
| **KeyFinder data set, version 2** ([ibrahimshaath.co.uk/keyfinder](https://www.ibrahimshaath.co.uk/keyfinder/); `KeyFinderV2Dataset.ods`) | The test list of the open-source KeyFinder program | People: the sheet says "Keys determined by" four named people, one of them the musicologist behind the Isophonics Beatles chord annotations. How they worked (by ear, alone or together) is not documented on the page | 1,000 tracks by 646 artists. Most-listed: Chase & Status, Leftfield, Daft Punk, Prodigy, Chemical Brothers, Adam F. Drum and bass, house, techno, breaks, big beat, trip-hop, hip-hop (Dr Dre, Nas, Outkast, Missy Elliott), reggae, some pop and rock. 852 minor, 148 major | One key per track. Key changes and keyless tracks are not marked | Artist and title only. 167 titles name a remix, edit, dub or version, which must be bought exactly. Risk: **medium**. A different mix of the same title can be in another key | "© Ibrahim Sha'ath 2014"; no licence | 15 songs in GTZAN (21 clips: reggae, hip-hop, disco); 2 in MTG; 4 among the named GiantSteps clips (Bob Marley "Could You Be Loved", DJ Snake "Turn Down For What", EDX "Reckless Ardor", Chemical Brothers "Let Forever Be") | **Buy (item 1)**. The only club-music key list made by people outside the scoring sets |
| **McGill Billboard**, version 2.0 ([ddmal.ca](https://ddmal.ca/research/The_McGill_Billboard_Project_(Chord_Analysis_Dataset)/)) | Chord annotations of randomly sampled US Hot 100 chart slots | People ("annotators" funded by the project; how many per song is not said on the page) | 890 chart slots, 739 distinct songs. 1950s 27, 1960s 252, 1970s 316, 1980s 252, 1990s 43 (chart dates) | **Home note only** (`# tonic:`); key changes marked in time; no mode. Reading the annotators' own chords on the home note gives about 720 major, 144 minor and 26 unclear of the 890 slots [estimate: a simple rule run here, not a label] | Artist, title and chart date. Every chord has a time stamp, so a bought copy's length and chord timing can be checked against the annotated audio. Risk: **low to medium** (remasters and single versus album edits) | CC0 ("we have made them available legally under a CC0 license") | 14 songs in GTZAN (18 clips, mostly disco: "Disco Inferno", "Never Can Say Goodbye") | **Buy (item 2)**, knowing the mode must be read from the chords |
| **Rock Corpus, RS 200**, version 2.1 ([rockcorpus.midside.com](http://rockcorpus.midside.com/)) | Harmonic analyses of 200 songs from Rolling Stone's "500 Greatest Songs of All Time" (2004) | People: two music theorists analysed every song separately | 200 songs, 1950s to 2000s: rock, soul, Motown, a little hip-hop | Home note given as a letter in brackets (`[F]`); chords as Roman numerals, from which mode can be read (a small `i` is a minor home chord). The two analysts agree on the opening home note for 194 of 200 songs; 14 change key | Rank, title, artist and year; timing data is referenced to the recordings they used. Risk: **low to medium** | **CC BY 4.0** | 14 songs in GTZAN (15 clips) | **Buy (item 3)** |
| **Isophonics: the Beatles** ([isophonics.net](http://isophonics.net/content/reference-annotations)) | Key, chord, beat and section annotations | People; keys checked at the Centre for Digital Music, Queen Mary University of London | 179 songs, all 12 studio albums and *Magical Mystery Tour*, 1963 to 1970 | Keys in time; 21 songs change key; 4 mixolydian, 1 dorian, 1 aeolian, the rest major (152) or minor (20) | Album and track number on the named 1987 Parlophone CDs. Risk: **low** (the 2009 remasters are the same mixes [unverified]) | None stated; "use with care" for the keys | 5 songs in GTZAN (Beatles and Queen together) | **Buy (item 5)**; not dance music |
| **Isophonics: Queen** | As above | People; keys checked by one named researcher | 20 songs: 14 on *Greatest Hits I*, 6 on *Greatest Hits II* | 12 of 20 change key | Album and track number on named Parlophone CDs. Risk: **medium** (US and UK editions differ) | None stated; "use with moderate confidence" | see above | **Buy (item 6)** |
| **Isophonics: Carole King** | As above | People | 7 songs on *Tapestry* (1971) | 5 of 7 change key | Album and track number. Risk: low | None stated; chords "have not been carefully checked" | none found | **Buy only if cheap (item 7)** |
| **Isophonics: Zweieck** | As above | People | 18 songs on *Zwielicht* | 11 of 18 change key | Album and track. Sold through the publisher | None stated | none | **Not listed**: not DJ music, hard to buy |
| **Isophonics: Michael Jackson** | Section annotations | | | **No key files** (checked: the archive holds none) | | | | **No key labels** |
| **Robbie Williams set** (Politecnico di Milano; copy in ChoCo: [github.com/smashub/choco](https://github.com/smashub/choco), `partitions/robbie-williams/raw/keys`) | Key, chord and beat annotations of five albums | People ("community-reviewed", per the publisher's page) | 66 songs: 11, 15, 12, 16 and 12 from the five albums named in item 4, 1997 to 2005 | Keys in time; names modes such as dorian and mixolydian; some songs change key | Album and track number. Risk: low | None stated; the publisher's download link answers 404 | none found | **Buy (item 4)**; cheap, not dance music |
| **GiantSteps Key, GiantSteps+, MTG's Beatport set** | Deckie's scoring sets | Forum corrections and experts | 604 and 1,486 Beatport clips | | Beatport track id | CC BY-SA 4.0 (Zenodo records) | They are the yardstick | **Do not train on them** |
| **DJ TechTools key test, 2014** ([djtechtools.com](https://djtechtools.com/2014/01/14/key-detection-software-comparison-2014-edition/); its linked Google sheet) | 60 Beatport tracks keyed by a panel of seven listeners, majority vote | People | 60 tracks, three from each Beatport genre of the time | One key each | Beatport track links | None stated | **All 60 are in GiantSteps Key** (checked by Beatport id) | **Excluded: part of the yardstick** |
| **DJ TechTools key test, 2015** ([djtechtools.com](https://djtechtools.com/2015/11/16/key-detection-software-comparison-2015-edition)) | 66 Beatport chart tracks keyed by six listeners, majority vote | People | 66 tracks | One key each | The sheet needs a site account to download | Not read | Not checked | **Not used**: would need an account the owner would have to open; 66 songs |
| **MGPHot** ([Zenodo 15372063](https://zenodo.org/records/15372063)) | 58 musical traits of 21,299 Billboard Hot 100 songs, 1958 to 2022, rated by professional musicologists (SiriusXM's copyright) | People | 21,299 songs; 2000s 3,149, 2010s 4,233, 2020s 1,687: much hip-hop, R&B and pop | **Mode only**, as a score from minor (0) to major (1): 6,396 songs at 0.3 or below, 13,471 at 0.7 or above, 1,432 between. **No home note** | Artist, title, first chart year. Risk: medium | CC BY-NC-ND 4.0 | 149 songs in GTZAN (178 clips) | **Not a key label.** Noted because mode is where Deckie's misses cluster; the terms are non-commercial and no-derivatives |
| **Hooktheory (TheoryTab)** and its research copies | Song sections transcribed by site users | People (users) | Tens of thousands of sections, much pop and EDM [unverified count] | Key and mode per section | YouTube links | The site's terms forbid using it "to train, fine-tune, or evaluate models" ([hooktheory.com/terms](https://www.hooktheory.com/terms), section 4); the Hugging Face copy is CC BY-NC 4.0, academic only | Not checked | **Excluded by its terms** |
| **Chordonomicon** ([Hugging Face](https://huggingface.co/datasets/ailsntua/Chordonomicon)) | 666,000 chord sheets, mainly from Ultimate Guitar, with Spotify ids | People (site users), not checked | All popular styles | **No key field**; chords only. User chord sheets are often written for a capo or transposed | Spotify ids | CC BY-NC 4.0 on the card | Not checked | **Rejected**: no key, non-commercial |
| **Chordify Annotator Subjectivity set** (in ChoCo) | 50 Billboard songs, four annotators | People | 50 songs | Chords | As Billboard | CC BY-NC-SA 4.0 (ChoCo's licence page) | | **Rejected**: chords only, non-commercial, within Billboard |
| **USpop2002 and RWC-Pop chord sets** (in ChoCo) | Chord annotations | People | about 100 to 200 songs each | **Chords only, no key** | | not specified | | **Rejected** |
| **RWC Music Database, Popular** | 100 Japanese pop songs made for research | | | No key labels (letter X9) | | CC BY-NC 4.0 (letter X9) | | **Rejected** (no key; not bought anyway) |
| **Harmonix Set**, **Raveform**, **FaiSonic MMD** | Beat, section and chord sets of pop, EDM and DJ mixes | People | 912; 1,423; 500 songs | **No key labels** (Raveform's paper and FaiSonic's abstract list no key) | | | | **Rejected** |
| **Karaoke Version** ([karaoke-version.com](https://www.karaoke-version.com/custombackingtrack/dan-hartman/instant-replay.html)) | Backing tracks re-recorded by the shop's own musicians, about $2.99 each | People, by construction | A very large pop catalogue [unverified size] | **Home note only** ("In the same key as the original: A"), no mode | These are new recordings, not the originals | Terms reserve text and data mining for AI and limit downloads to "personal use" ([terms](https://www.karaoke-version.com/terms.html), section 3) | | **Rejected**: no mode, not the original recordings, terms |
| **Musicnotes and other sheet-music shops** | Per-song "original published key" | Arrangers | | One key | The printed key can differ from the record (for playability) | Shop terms; no data set | | **Rejected**: not a published set; printed key not always the record's |
| **Wikidata "tonality" (P826)** | Community-entered | People, sources vary | 260 singles, 109 songs, 91 tracks have one (query run today; most of the 7,231 works with a tonality are classical) | One key | Item ids | CC0 | Not checked | **Too small and unsourced** to be worth buying for |
| **Alan W. Pollack's "Notes on" the Beatles songs** | A musicologist's notes on every Beatles song, naming keys | People | 1960s | Prose [unverified format] | | [unverified] | | A second opinion for item 5, not a separate purchase |
| **"Harmonic Keys" magazine** (1980s printed song-key lists, mentioned in DJ articles) | | Said to be people [unverified] | | | | | | **Not found online** [unverified] |
| **Harmonic-mixing and DJ compilations with keys printed** | | | | | | | | **None found.** Keys printed on DJ releases or in record pools come from analysis programs (section 3) |
| **Classical and solo-instrument sets** (GuitarSet, Schubert Winterreise, MusicNet, KUSC, Tonality ClassicalDB, Haydn op. 20, JAAH jazz) | | People | | | | | | **Not wanted** (already found by the lab; not DJ music) |

## 3. Machine-labelled sources, listed apart

These give a key for millions of songs, but a program made it. Training on them would copy that program's
mistakes. None is recommended.

| Source | What it is | Why it counts as machine-made |
|---|---|---|
| Beatport's key field | The key shown on every Beatport track | A MusicBrainz forum thread reports Beatport's keys are determined automatically; Beatport documents nothing [unverified]. GiantSteps exists because users kept correcting these keys |
| Spotify's key and mode, and sites built on it (Tunebat, SongBPM, Musicstax, GetSongKey and similar) | Key for nearly every song on Spotify | Spotify's audio analysis (from the Echo Nest) [unverified for each site] |
| Million Song Dataset | Key and mode for a million songs | The Echo Nest's analysis |
| AcousticBrainz | Key for millions of recordings | Essentia's analysis |
| Mixed In Key, rekordbox, Serato, Traktor, record pools (DJcity, BPM Supreme and others) | Keys written into files and shown in pools | The programs' own analysis [unverified for each pool] |
| Lakh MIDI data set's key signatures | MIDI files matched to Million Song Dataset tracks | Typed by whoever made each MIDI file, often left at the default; not judged on the recording. Not machine-made in the strict sense, but not a trustworthy label either |
| POP909 | 909 Chinese pop songs as MIDI | Keys made by a program (letter X9) |

## 4. What could not be verified

- **How the KeyFinder keys were made.** The sheet names four people; the method, and whether each track was heard
  by more than one of them, is not stated on the page. The program's 2011 thesis was not found today.
- **Whether every KeyFinder track and every Billboard song is still on sale**, and at what price, in the exact
  version labelled. No track was looked up in a store. Prices per track are a third-party summary for Beatport and
  a common figure ($0.99 to $1.29) elsewhere [unverified for 2026].
- **The Billboard annotators**: how many people per song, and their training (the page does not say).
- **Mode for Billboard and the Rock Corpus.** Neither gives major or minor. The split above comes from a rule run
  here on the people's own chords; it is not a label and has not been checked.
- **Store terms beyond the three quoted**: Beatport (page refused an automated read), Amazon (its music terms were
  not found in full), 7digital, Juno Download, Traxsource.
- **Overlap with the 361 GiantSteps Key clips named only by a Beatport id.** The KeyFinder list's drum and bass and
  house tracks could include some of them.
- **Edition details**: whether the 2009 Beatles remasters and the current Queen Platinum Collection hold exactly the
  mixes and track lists the labels were made on.
- **The 2015 DJ TechTools sheet**, which needs an account.

## 5. If the owner buys

The cheapest test of the idea is item 1 alone, in part: a few hundred KeyFinder tracks, chosen at random before
anything is trained, kept as a **sealed test of club music by people's ears** first (letter X20 makes the same
argument for its own test batch). Only if Deckie's number on that set moves when the rest are added to training is
the remainder worth buying. Match each bought file to its label by artist, title and the exact mix name, and leave
out the songs flagged in section 2.

## Sources read today

[KeyFinder](https://www.ibrahimshaath.co.uk/keyfinder/) ·
[McGill Billboard](https://ddmal.ca/research/The_McGill_Billboard_Project_(Chord_Analysis_Dataset)/) ·
[Rock Corpus](http://rockcorpus.midside.com/) ·
[Isophonics reference annotations](http://isophonics.net/content/reference-annotations) ·
[ChoCo](https://github.com/smashub/choco) and its [licence page](https://smashub.github.io/docs/choco/metadata_license) ·
[Politecnico di Milano tools page](https://ispl.deib.polimi.it/tools/) ·
[MGPHot](https://zenodo.org/records/15372063) ·
[GiantSteps Key](https://github.com/GiantSteps/giantsteps-key-dataset) ·
[MTG Beatport set](https://zenodo.org/records/1101082) ·
[GiantSteps+](https://zenodo.org/records/4153506) ·
[GTZAN index](https://vbn.aau.dk/ws/portalfiles/portal/300255352/GTZANindex.txt) ·
[DJ TechTools 2014](https://djtechtools.com/2014/01/14/key-detection-software-comparison-2014-edition/) and
[2015](https://djtechtools.com/2015/11/16/key-detection-software-comparison-2015-edition) ·
[mirdata's data set list](https://mirdata.readthedocs.io/en/stable/source/quick_reference.html) ·
[Chordonomicon](https://huggingface.co/datasets/ailsntua/Chordonomicon) ·
[Hooktheory terms](https://www.hooktheory.com/terms) ·
[Karaoke Version terms](https://www.karaoke-version.com/terms.html) ·
[Apple](https://www.apple.com/legal/internet-services/itunes/us/terms.html),
[Qobuz](https://www.qobuz.com/us-en/legal/terms) and [Bandcamp](https://bandcamp.com/terms_of_use) terms ·
[Raveform](https://transactions.ismir.net/articles/10.5334/tismir.288) ·
[FaiSonic MMD](https://arxiv.org/abs/2611.13503).
