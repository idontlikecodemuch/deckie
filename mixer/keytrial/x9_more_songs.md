# More songs to test the learned key reader on (key trial X9)

Dated Dec 4, 2026. Letter X5 found Deckie's shown keys and Apple's level on the 928 GiantSteps-MTG-key clips where
Deckie shows a key: 69.9 percent right against 71.2, with an interval six points wide. That set is two-thirds minor
and all club music. The owner decided the same day that more songs are needed. This sheet finds them, prepares
those that qualify, and runs Deckie's side. Apple's side is to be run later on a Mac (the last section says how).
**Evaluation only.** Nothing here was fitted or tuned, no reader, threshold or model was changed, and nothing found
here may be used to train or tune one. No audio is in the repository. Not legal advice: each source's stated terms
are recorded, and the questions are left for the attorney.

## How many clips are needed

The question for Apple's side is whether one reader is right more often on the clips where Deckie shows a key. That
is a paired comparison: only the clips where one reader is right and the other wrong (the discordant clips) carry
information. In letter X5 they were 202 of 928, or 21.8 percent.

With the usual formula for a paired comparison (McNemar's test, normal approximation), a two-sided test at 5
percent, 80 percent power, a 3-point lead and a discordant share of 21.8 percent:

    n = (1.96 x sqrt(0.218) + 0.84 x sqrt(0.218 - 0.03^2))^2 / 0.03^2 = 1,896 clips with a shown key

At letter X5's 73.1 percent shown, that is **about 2,600 clips in all** (2,595) that both readers have read. A
simulation with the exact sign test gives 79.3 percent power at 1,896, so the approximation holds. With a discordant
share of 20, 22 or 25 percent the number is 1,742, 1,916 or 2,178 shown clips (2,384, 2,622 or 2,981 in all). The
928 shown clips of letter X5 give 45 percent power for a 3-point lead. `python kt_x9.py need` prints all of this.

MTG already gives 1,270 clips with Apple's key (928 shown). So **about 1,330 more clips that Apple has read** are
needed, at MTG's shown rate; fewer if the new sets have a higher shown rate. Pooling sets assumes the discordant
share stays near 22 percent. The pooled figure answers "over all these songs", not "over a DJ's crate".

## Every candidate

The survey of Dec 4, 2026. Pages were read on that day. Where a fact is marked "(survey)", it comes from the
survey's reading of the publisher's page and was not checked again by a second reading. Everything else on the rows
that qualified was checked here, against the files.

| Set | Where it is published | Recordings | Who labelled the keys, and how reliable | Stated terms: labels / audio | How the audio is fetched, size | Overlap with Deckie's training data or the three sets | Verdict |
|---|---|---|---|---|---|---|---|
| GiantSteps Key | `github.com/GiantSteps/giantsteps-key-dataset` (commit `6bcd492`), ISMIR 2015 | 604 two-minute Beatport previews of electronic dance music (four shorter) | Taken from a forum where people corrected Beatport's keys (its README). One key each, all 604 plain major or minor | none stated / none stated; the previews are Beatport's and the record labels' | One file at a time from the publisher's backup, `www.cp.jku.at/datasets/giantsteps/backup/`, which its own script tries first; 834 MB; **all 604 matched the repository's MD5**. Its script falls back to Beatport's preview server, a shop (now 404); not used | Not training data. The same recordings as GiantSteps+. No clip shared with MTG; 36 artist or remixer names are (README of this folder) | **Qualifies; prepared, 604 clips.** Apple has not read it |
| GiantSteps+ | Zenodo record 1095691 | 600 recordings: 599 of GiantSteps Key's 604, and one (140603) found only in this record's `audio.zip` | Revised by people (survey: expert annotators, with confidence and comments). A label can be a mode name ("F minor dorian"), a key change, or none; 230 are plain major or minor, and 468 are one key, counting a key with a mode name by its third | CC BY-SA 4.0 (the record) / not stated for the audio | `GiantSteps+.xlsx` from Zenodo, MD5 `79ac74fe…` matched; the one clip not among the 604 read out of its `audio.zip` (856 MB) by range requests, CRC-32 matched | As GiantSteps Key | **Qualifies; prepared.** Adds one recording, and labels checked again for 230 (or 468) of them |
| GTZAN, with the key labels of `gtzan_key` | Labels `github.com/alexanderlerch/gtzan_key` (commit `c6dc7fe`), DAFx 2013. Audio: GTZAN, 2002; the labels' repository points to the copy `github.com/audiocontentanalysis/dataset-gtzan` (commit `0b8057e`) | 1,000 thirty-second clips, 100 in each of ten genres: blues, classical, country, disco, hip-hop, jazz, metal, pop, reggae, rock. 837 have a key label (classical has none) | Labelled by ear for a published key study (survey: "manually annotated"); the number of people and their agreement are not stated. A label is one major or minor key, or -1 for "modulation or unknown" (163) | MIT (the labels' repository) / **none stated** for the audio, which is thirty-second excerpts of commercial recordings from about 2000 | The copy as WAV, 1.3 GB, at a pinned commit (git checks each file). GTZAN's own address (`opihi.cs.uvic.ca`) does not answer and its page (`marsyas.info`) is gone; its publisher gives no checksum. **Checked here instead:** a second copy (Hugging Face `marsyas/gtzan`, not the publisher's) is identical to it sample for sample on 999 of 1,000 clips; the other, jazz.00054 (unlabelled), does not open in that copy | None: not Freesound, not the Free Music Archive, not Beatport. Known faults of GTZAN: some repeated clips, some mislabelled genres, some distortion | **Qualifies, with a question for the attorney** (the audio's terms are unstated; the copy is not the original publisher's). Prepared, 837 clips; the only set found with hip-hop, pop, disco and reggae |
| GTZAN, the CityU key labels | `visal.cs.cityu.edu.hk/static/downloads/GTZAN-keys.zip` (MD5 `05ef8b8a…`), MMM 2011 | The same 1,000 clips | One person, by ear with a keyboard (its README). Gives the home note of the relative major only; major or minor is marked for some clips only | none stated / as GTZAN | As GTZAN | As GTZAN | **Not used as labels** (no mode on every clip). Used only as a check: it agrees with `gtzan_key` on 718 of 837 clips (85.8 percent) at the level both give (country 99 of 99, pop 90 of 94, reggae 90 of 97, rock 85 of 98, disco 81 of 98, hip-hop 64 of 81, blues 67 of 98) |
| GiantSteps-MTG-key | Zenodo record 1101082 | 1,486 two-minute Beatport previews; among letter X5's 1,270: Hip-Hop / R&B 86, Drum & Bass 74, Dubstep 80, Breaks 87, Electronica / Downtempo 162 | One annotator, revised by a second (README of this folder; survey) | CC BY-SA 4.0 / not stated | Already fetched (`audio.zip`, MD5 checked, Nov 13) | One of the three sets | **Already read by Apple.** Its genres beyond house and techno are split out below (`x9_mtg_genres.tsv`) |
| Isophonics (Beatles, Queen, Carole King, Zweieck) | `isophonics.net` | 224 songs with key files (survey) | People; keys in time with key changes; the publisher says to use the Beatles keys "with care" (survey) | none stated / commercial CDs | Bought on CD | none | **Does not qualify:** the audio must be bought |
| McGill Billboard | McGill (page now 404); a mirror of the annotations (survey) | About 740 songs from the US charts, 1958 to 1991, soul, funk and disco among them | People; the tonic only, no mode (survey) | CC0 / not distributed | None | none | **Does not qualify:** no mode, no audio |
| RWC Music Database, Popular and Genre | Zenodo record 18656623 (re-released 2026) | 100 pop songs, 100 across genres (survey) | No key labels in the official annotations (survey) | CC BY-NC 4.0 (survey) | Zenodo, 4.1 and 3.9 GB, MD5 given (survey) | none | **Does not qualify:** no key labels. Its audio would be a lawful source if keys were labelled |
| Robbie Williams set | Politecnico di Milano (survey) | Five albums (survey) | People: keys, chords, beats | none stated / commercial CDs | Bought on CD | none | **Does not qualify:** the audio must be bought |
| Rock Corpus (RS200) | `rockcorpus.midside.com` (survey) | 200 rock songs (survey) | Two people; analyses relative to a tonic | not checked / commercial | Bought | none | **Does not qualify:** the audio must be bought |
| KeyFinder data set, version 2 | `ibrahimshaath.co.uk/keyfinder` (survey) | About 1,000 tracks, much of it DJ music: hip-hop, drum and bass, reggae, house (survey) | People; method documented only for an earlier 100-track list (survey) | "copyright 2014" / commercial | A list of titles only | not checked | **Does not qualify:** no audio |
| POP909 | GitHub (survey) | 909 Chinese pop songs as MIDI | Keys made by a program (survey) | not checked | MIDI only | none | **Does not qualify:** program-made keys, no recordings |
| Hooktheory (SheetSage) | (survey) | Many song sections | People on a website | CC BY-NC-SA 3.0 (survey) / YouTube | YouTube, a streaming service | none | **Does not qualify:** audio only from a streaming service |
| Harmonix Set | (survey) | 912 pop songs | No key labels | / YouTube | YouTube | none | **Does not qualify** |
| JAAH (jazz) | (survey) | 113 jazz recordings with a key field | People | / commercial | Bought | none | **Does not qualify:** the audio must be bought; also not DJ music |
| Lakh MIDI key sets | (survey) | MIDI files | Key signatures written in the MIDI | / shop previews | A shop | none | **Does not qualify** |
| Audio Commons key ground truth | Zenodo record 2546754 (survey) | Loops | People | / Freesound and others | Freesound | **Freesound: Deckie's training data** | **Does not qualify:** overlaps the training data |
| Ballroom, Extended Ballroom | (survey) | Ballroom dance excerpts | No key labels (survey) | | | none | **Does not qualify** |
| MTG-Jamendo | (survey) | Jamendo songs | Tags only, no keys (survey) | | | none | **Does not qualify** |
| Spotify-derived sets (Kaggle and others) | | | Keys made by a program | | | | **Does not qualify:** program-made keys |
| Schubert Winterreise | Zenodo record 10839767 (survey) | 48 freely licensed recordings of one song cycle (survey) | Three people, global and local keys (survey) | CC BY 3.0 (survey) | Zenodo, 517 MB, MD5 given (survey) | none | **Qualifies on its terms; not prepared:** classical song with piano, not music DJs play, and too small to move the count |
| GuitarSet | Zenodo record 3371780 (survey) | 360 solo guitar excerpts, funk among the styles | The key of each lead sheet (survey) | CC BY 4.0 (survey) | Zenodo | none | **Not prepared:** solo guitar, not music DJs play; the key comes from the sheet, not from listening |
| Freesound Loop Dataset, FMAK, Open Well-Tempered Clavier | | | | | | **Deckie's training data** | **Excluded** (DEPENDENCIES.md, section 13) |

So two sources qualify and were prepared: **GiantSteps Key with GiantSteps+** (605 recordings) and **GTZAN** (837
labelled clips). Together they add **1,442 recordings** for Apple to read. With MTG's 1,270 that is 2,712, above the
2,595 needed if about 73 percent are shown. Deckie in fact shows a key on 483 of GiantSteps Key's 604 and on 605 of
GTZAN's 837. With MTG's 928, that is **2,016 shown clips** once Apple has read them, above the 1,896 needed. No human-labelled key set of club music was found beyond the three already
in use. No qualifying set was found with R&B, funk or drum and bass beyond a handful of clips. MTG's own 86 hip-hop
and R&B and 74 drum and bass clips are split out below.

## How Deckie's side was run

- **The reader that ships.** The Swift `LearnedKey` with the published file `deckie-key-2b4fe8fa.f16`, fetched from
  the release `models-1`, SHA-256 `2b4fe8fa…7f7d` checked by the script. It was read through
  `deckie-keyparity --learned`, built from this branch with Swift 6.4.1 on Linux (Ubuntu 24.04), as letter X5 did.
- **Each recording whole.** It was decoded to mono at 44.1 kHz in the way `kt_x5.py` decodes, using soundfile and,
  for GTZAN's 22,050 Hz clips, soxr. Every recording here is about two minutes or shorter (the longest 120.1 seconds). A longer song would also be
  given whole: the reader itself reads a song in two-minute stretches and averages the stretches by their length.
  The engine (`Analyser`) passes it the whole song in the same way, so nothing is cut.
- **The sheets** (one row per recording with a plain label; for GiantSteps+, also the labels with a mode name):
  `x9_gs_key.tsv`, `x9_gsplus.tsv`, `x9_gtzan.tsv`. Their columns are `id`, `label`, `answer` (`key`, `home` for
  the home note only, `none` for not sure), `shown`, `top_key` (its likeliest key), `probability` (that key's,
  which the 0.5 threshold is applied to), `home_probability`, `seconds`, and the 24 probabilities, one column per
  key. GTZAN's ids are its file names (`hiphop.00012`). `x9_mtg_genres.tsv` gives Beatport's genre for each of
  letter X5's MTG clips, from the data set's spreadsheet.
- **Right** means the home note and the mode both match the label. The rules were fixed at the top of `kt_x9.py`
  and committed before any score was looked at.
- **To remake the tables** (no audio needed): `python kt_x9.py tables`.

## Deckie's figures

<!-- deckie: written by kt_x9.py tables; begin -->

### The check before the figures

| Sheet | Figure | Letter X4 | This run | Difference |
|---|---|---:|---:|---:|
| GiantSteps Key, 604 | a key shown, percent | 80.0 | 80.0 | -0.03 |
| GiantSteps Key, 604 | shown keys right | 73.1 | 73.1 | -0.02 |
| GiantSteps Key, 604 | every recording given a key: right | 63.6 | 63.6 | -0.02 |
| GiantSteps Key, 604 | the same, major-labelled | 41.9 | 41.9 | +0.04 |
| GiantSteps Key, 604 | the same, minor-labelled | 67.5 | 67.5 | +0.01 |
| GiantSteps+ by its third, 468 | a key shown, percent | 83.8 | 83.8 | -0.04 |
| GiantSteps+ by its third, 468 | shown keys right | 89.3 | 89.3 | -0.01 |
| GiantSteps+ by its third, 468 | every recording given a key: right | 79.9 | 79.9 | +0.01 |
| GiantSteps+ by its third, 468 | the same, major-labelled | 69.0 | 69.0 | -0.03 |
| GiantSteps+ by its third, 468 | the same, minor-labelled | 81.5 | 81.5 | -0.04 |

Every figure is within 0.2 of letter X4's.

### Deckie's figures, every set

| Set | Recordings | Major-labelled, percent | A key shown, percent | Shown keys right, percent (95 percent interval) | Shown keys' home note right | Home note only, percent | Those home notes right | Not sure, percent | Shown keys right, major-labelled | Shown keys right, minor-labelled | A key shown, major / minor-labelled | Every recording given a key: right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GiantSteps-MTG-key (letter X5's sheet; Apple has read it) | 1,270 | 30.4 | 73.1 | 69.9 (66.9 to 72.8) | 83.9 | 9.8 | 68.8 | 17.1 | 66.1 | 71.7 | 77.2 / 71.3 | 61.0 |
| GiantSteps Key, original labels | 604 | 15.4 | 80.0 | 73.1 (69.0 to 76.8) | 77.8 | 5.1 | 61.3 | 14.9 | 52.1 | 76.8 | 78.5 / 80.2 | 63.6 |
| GiantSteps+, plain labels | 230 | 14.8 | 81.3 | 87.7 (82.2 to 91.7) | 90.9 | 3.9 | 66.7 | 14.8 | 85.2 | 88.1 | 79.4 / 81.6 | 76.5 |
| GiantSteps+, with mode names read by their third (letter X4's 468) | 468 | 12.4 | 83.8 | 89.3 (85.8 to 92.0) | 91.3 | 3.2 | 73.3 | 13.0 | 82.6 | 90.2 | 79.3 / 84.4 | 79.9 |
| GTZAN, every genre with a label | 837 | 43.1 | 72.3 | 76.9 (73.3 to 80.0) | 84.8 | 8.2 | 65.2 | 19.5 | 82.7 | 72.0 | 76.7 / 68.9 | 66.4 |

### GTZAN by genre

| Genre | Recordings | Major-labelled, percent | A key shown, percent | Shown keys right, percent (95 percent interval) | Shown keys' home note right | Home note only, percent | Those home notes right | Not sure, percent | Shown keys right, major-labelled | Shown keys right, minor-labelled | A key shown, major / minor-labelled | Every recording given a key: right |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| blues | 98 | 3.1 | 75.5 | 44.6 (33.8 to 55.9) | 81.1 | 17.3 | 76.5 | 7.1 | 100.0 | 43.1 | 66.7 / 75.8 | 37.8 |
| country | 99 | 94.9 | 92.9 | 88.0 (79.8 to 93.2) | 90.2 | 2.0 | 50.0 | 5.1 | 87.5 | 100.0 | 93.6 / 80.0 | 85.9 |
| disco | 98 | 43.9 | 81.6 | 75.0 (64.5 to 83.2) | 78.8 | 3.1 | 66.7 | 15.3 | 71.1 | 78.6 | 88.4 / 76.4 | 71.4 |
| hiphop | 81 | 16.0 | 42.0 | 64.7 (47.9 to 78.5) | 73.5 | 17.3 | 71.4 | 40.7 | 0.0 | 71.0 | 23.1 / 45.6 | 44.4 |
| jazz | 79 | 65.8 | 45.6 | 63.9 (47.6 to 77.5) | 72.2 | 11.4 | 77.8 | 43.0 | 70.8 | 50.0 | 46.2 / 44.4 | 51.9 |
| metal | 93 | 4.3 | 69.9 | 83.1 (72.2 to 90.3) | 89.2 | 12.9 | 41.7 | 17.2 | 50.0 | 84.1 | 50.0 / 70.8 | 67.7 |
| pop | 94 | 46.8 | 81.9 | 89.6 (80.8 to 94.6) | 90.9 | 3.2 | 66.7 | 14.9 | 91.4 | 88.1 | 79.5 / 84.0 | 80.9 |
| reggae | 97 | 54.6 | 81.4 | 87.3 (78.2 to 93.0) | 87.3 | 0.0 |  | 18.6 | 93.0 | 80.6 | 81.1 / 81.8 | 75.3 |
| rock | 98 | 56.1 | 69.4 | 79.4 (68.4 to 87.3) | 86.8 | 9.2 | 55.6 | 21.4 | 78.6 | 80.8 | 76.4 / 60.5 | 76.5 |
| the five a DJ is likeliest to play together (disco, hiphop, pop, reggae, rock) | 468 | 44.4 | 72.2 | 81.1 (76.5 to 84.9) | 84.6 | 6.2 | 65.5 | 21.6 | 82.0 | 80.2 | 77.4 / 68.1 | 70.5 |

<!-- deckie: end -->

## Apple on the same songs

Apple read the GiantSteps recordings and GTZAN on Dec 4, 2026, in an iPad simulator (iOS 27.2, build 24B8117; Xcode
27.2 on macOS 26.6), the same way as MTG; 150 MTG clips re-read then gave the keys recorded in October, all 150
(`x6_apple_gs_results.md`). Over all 2,016 recordings where Deckie shows a key, Deckie is level with Apple, neither
ahead nor clearly behind: 72.8 against 74.3 percent right (-1.5 points, 95 percent interval -3.3 to +0.3, sign test
p = 0.13); with more than the 1,896 needed, a 3-point lead for Deckie would very likely have shown. It is
ahead on major-labelled recordings and behind on minor-labelled ones (`x6_apple_gs_results.md`, the last table).

<!-- apple: written by kt_x9.py compare; begin -->

| Recordings where Deckie shows a key | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GiantSteps-MTG-key (letter X5) | 928 | 69.9 | 71.2 | -1.3 | -4.3 to +1.7 | 95 | 107 | 0.439 |
| GiantSteps Key (603 with a plain label and an Apple key) | 483 | 73.1 | 77.4 | -4.3 | -7.5 to -1.2 | 20 | 41 | 0.0099 |
| GiantSteps+ (229 with a plain label and an Apple key) | 187 | 87.7 | 90.9 | -3.2 | -9.1 to +2.7 | 13 | 19 | 0.377 |
| GTZAN (836 with a plain label and an Apple key) | 605 | 76.9 | 76.4 | +0.5 | -2.8 to +3.6 | 51 | 48 | 0.841 |
| All of them together (GiantSteps Key's labels for the GiantSteps recordings) | 2,016 | 72.8 | 74.3 | -1.5 | -3.3 to +0.3 | 166 | 196 | 0.127 |

Shown recordings in the pooled row: 2,016; the number needed for 80 percent power on a 3-point lead is 1,896.

### MTG by Beatport genre (secondary)

| Genre (clips in all, shown percent) | Clips | Deckie right, percent | Apple right, percent | Deckie minus Apple, points | 95 percent interval | Only Deckie right | Only Apple right | Sign test, p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hip-Hop / R&B (86, 65) | 56 | 66.1 | 69.6 | -3.6 | -16.1 to +8.9 | 5 | 7 | 0.774 |
| Drum & Bass (74, 49) | 36 | 75.0 | 77.8 | -2.8 | -13.9 to +8.3 | 2 | 3 | 1.000 |
| Dubstep (80, 60) | 48 | 54.2 | 50.0 | +4.2 | -12.5 to +20.8 | 9 | 7 | 0.804 |
| Breaks (87, 74) | 64 | 75.0 | 79.7 | -4.7 | -15.6 to +6.2 | 5 | 8 | 0.581 |
| Electronica / Downtempo (162, 78) | 126 | 71.4 | 75.4 | -4.0 | -10.3 to +2.4 | 6 | 11 | 0.332 |
| Deep House (70, 64) | 45 | 68.9 | 68.9 | 0.0 | -15.6 to +15.6 | 7 | 7 | 1.000 |
| Electro House (82, 83) | 68 | 72.1 | 66.2 | +5.9 | -7.4 to +19.1 | 12 | 8 | 0.503 |
| Hard Dance (80, 79) | 63 | 77.8 | 77.8 | 0.0 | -11.1 to +11.1 | 6 | 6 | 1.000 |
| House (69, 71) | 49 | 65.3 | 71.4 | -6.1 | -18.4 to +6.1 | 3 | 6 | 0.508 |
| Minimal (63, 46) | 29 | 55.2 | 65.5 | -10.3 | -31.0 to +10.3 | 3 | 6 | 0.508 |
| Progressive House (83, 90) | 75 | 76.0 | 72.0 | +4.0 | -4.0 to +12.0 | 6 | 3 | 0.508 |
| Psy-Trance (88, 92) | 81 | 76.5 | 82.7 | -6.2 | -16.0 to +3.7 | 7 | 12 | 0.359 |
| Tech House (75, 67) | 50 | 66.0 | 66.0 | 0.0 | -12.0 to +12.0 | 5 | 5 | 1.000 |
| Techno (73, 71) | 52 | 51.9 | 57.7 | -5.8 | -19.2 to +5.8 | 4 | 7 | 0.549 |
| Trance (86, 88) | 76 | 75.0 | 69.7 | +5.3 | -7.9 to +17.1 | 14 | 10 | 0.541 |
| the five above together (489, 67) | 330 | 69.1 | 71.8 | -2.7 | -7.6 to +1.8 | 27 | 36 | 0.314 |
| every other genre (house, techno, trance and the rest) (781, 77) | 598 | 70.4 | 70.9 | -0.5 | -4.3 to +3.3 | 68 | 71 | 0.865 |

<!-- apple: end -->

## The Mac step: Apple's reader on the new sets

Apple's reader runs only on Apple systems. Run it as it was run on MTG (`docs/research/r-key-parity.md`, "Apple's
framework on the outside set"): Apple's Music Understanding in the iPad simulator, through `tools/mubench`, one
clip at a time, the key being the longest key range it reports. About 7 seconds a clip, so about 2 hours 50 minutes
for the 1,442 recordings.

1. **Fetch and check the audio** to a folder outside the repository (about 2.2 GB; ends with "every file is in place
   and checked"):

   ```bash
   mixer/keytrial/x9_fetch.sh /path/to/x9data
   ```

2. **Write the two lists mubench reads** (Python 3 with numpy, from `mixer/keytrial`):

   ```bash
   python3 kt_x9.py manifest giantsteps /path/to/x9data /path/to/x9data/giantsteps.json
   ```

   ```bash
   python3 kt_x9.py manifest gtzan /path/to/x9data /path/to/x9data/gtzan.json
   ```

   These are 605 and 837 entries. Each entry is `{"id": ..., "path": ...}`, with absolute paths, which the
   simulator can read.

3. **Run mubench** in the iPad simulator, on the same runtime as before (iOS 27) if it is still installed. Record the
   runtime and the macOS version either way. Build `tools/mubench` (`project.yml`, XcodeGen), install it on a booted
   iPad simulator, then:

   ```bash
   xcrun simctl launch --console <udid> io.deckie.mubench -manifest /path/to/x9data/giantsteps.json -outdir /path/to/x9data/mu/giantsteps
   ```

   ```bash
   xcrun simctl launch --console <udid> io.deckie.mubench -manifest /path/to/x9data/gtzan.json -outdir /path/to/x9data/mu/gtzan
   ```

   Each run writes `<id>.mu.json` per recording and `run.json` (the device and system). Keep both.

4. **Bring back the one column needed, and join:**

   ```bash
   python3 kt_x9.py apple giantsteps /path/to/x9data/mu/giantsteps
   ```

   ```bash
   python3 kt_x9.py apple gtzan /path/to/x9data/mu/gtzan
   ```

   ```bash
   python3 kt_x9.py compare
   ```

   `apple` writes `x9_giantsteps_apple.tsv` and `x9_gtzan_apple.tsv`. They hold two columns: `id`, and `apple`,
   which is Apple's key as "A minor", or empty when it gave none. The key is the longest range in the `key.ranges`
   of each `<id>.mu.json`, read as `mixer/key_outside_apple.py` read it for MTG. Commit the two sheets; the JSON
   files stay outside the repository. `compare` is then a join on `id`. It applies letter X5's paired measure,
   unchanged (`kt_x5.compare`: the clips where Deckie shows a key, both readers' rates, the clips only one has
   right, the exact sign test, and a paired bootstrap interval with X5's seed). It does this for each sheet and
   for all sets pooled with MTG, using GiantSteps Key's labels for the GiantSteps recordings, so that no recording
   counts twice. It writes the table into the "Apple on the same songs" section above.

Nothing on Deckie's side needs to run again on the Mac. The sheets committed here hold Deckie's answers.

## What can be said

1. **About 1,900 clips with a shown key, or about 2,600 clips in all, are needed** for a paired comparison to tell
   a 3-point lead from chance 80 times in 100. MTG has 928 of them. GiantSteps (605 recordings) and GTZAN (837)
   bring the total to 2,016 shown clips in 2,712 once Apple has read them (fewer by any clip Apple gives no key, as it gave none on
   5 of MTG's). That is enough, if the discordant share
   on the new sets stays near MTG's 22 percent; it is not known until Apple has read them.
2. **Deckie's run reproduces letter X4** on GiantSteps Key and GiantSteps+ (every figure within 0.04 of a point,
   the check fixed beforehand). The two fetches gave byte-identical sheets.
3. **On GTZAN, the only set found with pop, hip-hop, disco and reggae,** Deckie shows a key on 72.3 percent of the
   837 clips, about MTG's share, and its shown keys are right on 76.9 percent (73.3 to 80.0). On the five genres a
   party DJ is likeliest to play (disco, hip-hop, pop, reggae, rock; 468 clips) the shown keys are right on 81.1
   percent. Pop (89.6), reggae (87.3) and country (88.0) read best, and blues (44.6), jazz (63.9) and hip-hop
   (64.7) worst. These are each about 100 clips, with intervals 14 to 31 points wide.
4. **Hip-hop is where Deckie is least sure:** it shows a key on 42 percent of the hip-hop clips (23 percent of
   the major-labelled ones) and is not sure on 41 percent. The second labelling agrees with the first on only 64
   of 81 hip-hop clips, and its README calls hip-hop one of the two hardest genres to label. So some of this is
   the music and some the labels; the sheet cannot say how much of each.
5. **GTZAN is 43 percent major**, where MTG is 30 and GiantSteps 15. On GTZAN Deckie's shown keys are right more
   often on major-labelled clips (82.7) than on minor ones (72.0). Letter X5 found Apple weakest on major-labelled
   clips. So GTZAN is the set where the mode balance that made the two readers level on MTG is tested. Nothing about
   Apple on these sets can be said until the Mac step.
6. **Within MTG, the genres beyond house and techno** (hip-hop and R&B, drum and bass, dubstep, breaks,
   downtempo; 489 clips, 330 shown) give Deckie 69.1 and Apple 71.8 on the same shown clips, an interval from 7.6
   behind to 1.8 ahead: level, like the rest of MTG. Each genre alone is 29 to 126 shown clips. No genre's interval
   excludes zero, and these are 17 looks with no correction.
7. **Blues needs a caution.** 95 of its 98 labels are minor, and the two labellings agree on only 67 of 98. Blues
   mixes the major and minor third, so "right mode" means less there. That is the set's labelling and not a
   finding about the reader.

## What I could not verify

- **The GTZAN audio's terms.** GTZAN's publisher states none that could be found: its address
  (`opihi.cs.uvic.ca`) does not answer, and its page (`marsyas.info`) is gone. The labels' repository points to
  the copy used here, which states no licence either. The clips are thirty-second excerpts of commercial
  recordings. **For the attorney:** whether fetching that copy and reading it for an evaluation that is published
  as figures is allowed; and whether the MIT notice of `gtzan_key` must go with `x9_gtzan.tsv`, which repeats its
  labels (the notice is in that repository at the pinned commit). Likewise for GiantSteps+'s labels (CC BY-SA 4.0)
  in `x9_gsplus.tsv`, as for the sheets already in this folder.
- **That the GTZAN copy is the original.** The original archive could not be fetched, and its publisher gives no
  checksum. Two copies that are not the publisher's (GitHub, pinned here, and Hugging Face) agree sample for sample
  on 999 of 1,000 clips; the one left, jazz.00054, has no key label and is not used. A checksum published by a
  third party for the original archive exists, but there is nothing to apply it to.
- **Who labelled GTZAN's keys, and how many people.** The paper says only "manually annotated". The second
  labelling (CityU) gives no mode for many clips, so it checks the home note's family (85.8 percent agreement)
  and not the mode.
- **GTZAN's known faults** (some clips repeated or near-repeated, some genres wrong, some distortion) were not
  removed. A repeated clip counts twice.
- **GiantSteps Key's labels** come from people correcting Beatport's keys on a forum (its README); how many people,
  and how often they were right, is not stated. Its terms are not stated.
- **Rows marked "(survey)"** in the candidate table were read once, on Dec 4, 2026, and not again. Only the rows of
  the sets that qualified were checked against the files.
- **The decoder.** As in letter X5, the clips were decoded by the Python libraries the trial uses (soundfile, and
  soxr for GTZAN's 22,050 Hz), not by the engine's own decoder and resampler. The engine's command was not run.
- **Apple.** Not run: it runs only on Apple systems. The iOS 27 simulator runtime used on Oct 29 and 30 may no
  longer be installed; a newer framework may read differently from the one that read MTG, which would make the
  pooled comparison mix two versions of Apple's reader.
- **The pooled comparison** treats clips as independent. GiantSteps and MTG share 36 artist or remixer names (39
  MTG clips); GTZAN has repeats. The figure for the number needed takes MTG's discordant share; the new sets'
  share is not known.
- **No more club music.** No human-labelled key set of club music was found beyond the three already in use. R&B,
  funk and drum and bass appear only as small parts of the Beatport sets.
