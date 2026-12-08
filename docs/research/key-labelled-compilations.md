# Compilations and albums that hold songs whose key was set by people

Research, Dec 7, 2026. Reading only: nothing was bought and no audio was fetched. The songs found here would be bought to **test** Deckie's key reader, not to train it. Facts that bear on a later choice between training and testing are recorded below, with a sorting of the songs by those facts; the page states no legal conclusion.

Prices are as seen on Dec 7, 2026, for delivery to the United States. Second-hand prices are the lowest Discogs total ("about $", including shipping to the US) from a seller who ships there. Download prices are store prices before tax. Buying a song singly is taken as $1.29, the usual US download price; that figure is an estimate, not a quote for each song.

## Headline

- **Songs whose key was set by people, across the six lists: 16,931.** Of these, 12,628 have one full key (home note and major or minor), 2,352 have only the home note, and 1,951 change key or have sections that disagree.
- **Already owned: 279 songs**. Of these, 8 are also in a scoring set; the other 271 are 230 full key, 26 home note only and 15 changing. A further 49 are possible but unsure matches and were left in. These are matched by artist and title only, from the earlier own-library match sheet. Only these totals are given here.
- **Left out because a scoring set already uses them: 137.**
- **Left to find: 16,523** (12,298 full key, 2,299 home note only, 1,926 changing).
- **On at least one release, matched with the right version: 10,022.** Another 47 are matched only with doubt and are not counted. **6,454 are on no release found** and would have to be bought as singles, or not at all.

What the releases add, counting full-key songs apart from home-note-only ones:

| Best releases | Before checking whether they can be bought: songs added (full key / home note) | Only releases seen for sale today: songs added (full key / home note) | Cost of those releases | Same songs bought singly |
|---|---|---|---|---|
| 10 | 624 (469 / 77) | 456 (324 / 76) | about $1,004 | about $588 |
| 25 | 1,037 (793 / 137) | 710 (514 / 115) | about $1,457 | about $916 |
| 50 | 1,511 (1,146 / 204) | 829 (621 / 123), all 44 releases found for sale | about $2,585 | about $1,069 |
| 100 | 2,145 (1,617 / 307) | not reached: only 44 releases were checked and found for sale | | |

**Where the returns run out.** Taken together, the releases seen for sale cost more per song than buying the same songs singly ($3.12 against $1.29). The cost comes from a few large second-hand boxes: the Beatles CD box ($299), the Sony Music 100 Years box ($215), the Greatest Switch Box ($190), the Pink Floyd box ($104) and the Tommy Boy 12-CD box ($543). Thirteen releases cost no more per song than singles. In the cover order they add **220 songs for about $178, about $0.81 a song**. Bought by themselves, without the dearer boxes above them, the same thirteen hold **231 songs** (190 full key, 19 home note only, 22 that change key; 72 of them from the KeyFinder list), about $0.77 a song:

- 100x Zomer 2015
- Now That's What I Call Running
- Toolroom Ten
- Masterpiece: Created by David Rodigan
- The Pete Tong Collection
- Silent Film: Light Collection
- Madeon: Adventure (Deluxe)
- Jack Johnson: In Between Dreams
- 101 Driving Songs
- Love Is Dead
- Disco Ultralounge
- Fifteen Years of Hospital
- Essential: One for the Lads

After those, each further release adds fewer than about 20 songs, mostly at $1.50 to $10 a song. Beyond the cheap thirteen, buying singly, or buying an artist's albums as downloads, is cheaper than the remaining compilations.

Most of the 16,931 are Hooktheory songs: pop, rock, film, television and game music. Few big compilations of that music are sold in the US today. The large releases the cover found first are mostly digital collections from the UK and Europe, Dutch and Belgian radio boxes, and artist box sets. The table "Could not be found for sale" lists them.

## How the search was done

1. **Song lists.**
   - The lists are KeyFinder v2, McGill Billboard, the Rock Corpus, Isophonics (Beatles, Queen, Carole King, Zweieck), the Robbie Williams set, and Hooktheory (read through the Sheet Sage data).
   - They were loaded with the loaders and the one-key rule of key trial X30 (`mixer/keytrial/kt_x30.py`). A song with two lists' labels keeps both.
   - Songs already used by a scoring set (GTZAN, the MTG key set, GiantSteps, and the KeyFinder songs marked to skip) are left out.
2. **One search per song.**
   - One MusicBrainz recording search per song, artist and title only, 100 results.
   - The KeyFinder songs got a second, looser search when the first found nothing. Each answer is kept on disk, so the run can stop and resume.
   - **Why this design:** one search returns each recording together with every release it is on, so no second lookup is needed per song. Caching makes the run safe to stop.
   - **Pace:** MusicBrainz asks for at most one request a second. It turned many requests away as busy on Dec 7. One request every 2 seconds ran with few refusals, about 28 songs a minute. The whole pass of 16,523 songs ended at 20:45 the same day.
3. **Version check (the traps).** A song counts on a release only when the recording there is the right version:
   - When the list names a mix, every word of that mix must appear on the recording.
   - When no mix is named, a recording carrying another mix's name (remix, dub, VIP, edit, live, acoustic, demo, reprise, part and the like) does not count.
   - Recordings described as live, remixed, re-recorded, karaoke, cover versions or DJ mixes are refused. A radio edit of the same recording counts.
   - Doubtful matches are marked and not counted.
4. **Release check.**
   - Only official releases on CD or as downloads count.
   - DJ-mix releases, live albums, mixtapes, interviews and spoken word are refused, as are titles that say mixed, continuous, non-stop or megamix.
5. **Cover.**
   - Releases are chosen greedily, one at a time: each time the release that adds the most not-yet-covered full-key songs, then home-note songs, then any.
   - The first cover used every release. The second used only releases seen for sale today; that one gives the recommended list.
6. **Availability (US, Dec 7, 2026).**
   - Second-hand CDs: each release's Discogs sale page was read one at a time, through its Discogs link on MusicBrainz or a barcode search, along with its format line.
   - Downloads: the iTunes Store (US) through Apple's public search, and Beatport release pages, where every listed song and mix name was read.
   - eBay and Bandcamp showed bot challenges and were not used. Traxsource returned an error. Discogs refused pages for a time when they were read too fast.

How the traps were ruled out on the recommended releases:

- **Mixed discs.**
  - Every Discogs format line was read. A release whose format says "Mixed" is refused: Ministry of Sound: Rapper's Delight is "3 x CD, Compilation, Mixed".
  - Where a series has mixed and unmixed editions, the unmixed one is named. The Pete Tong Collection has a "Partially Mixed" version: buy release 6972301, not that one.
  - The Mastermix and Music Factory DJ series are left out, because their versions are edited for DJs. This includes the No.1 DJ Collection and Classic Cuts.
- **Wrong version.**
  - Beyond the mix-word check, the downloads' song lists were read on the store page.
  - Toolroom Ten on Beatport holds all 17 KeyFinder songs in the named mixes.
  - Fifteen Years of Hospital on Beatport is a 48-song edition. It counts only for the 7 songs it holds in the original mix; its "If We Ever" is a VIP mix or a 2018 remaster, so it is not counted.
  - No More Idols on Beatport is the standard edition. It lacks the Loadstar remix the list names, so it counts for 4 songs, not 5.
- **Re-recordings and sound-alikes.**
  - Every recommended compilation is from a major label (Sony, Universal, Warner, EMI), an established dance label (Ministry of Sound, Toolroom, Hospital, Ninja Tune), or the artist's own label.
  - No budget, karaoke or "re-recorded by" label is on the list.
  - Recordings whose MusicBrainz notes say re-recorded, karaoke or cover were refused.
  - Remastered boxes (Beatles 1988, Madonna 2012, Pink Floyd 2007) hold the original recordings, remastered, not edited.

## Recommended releases (seen for sale today), in cover order

"Adds" counts songs not already covered by the releases above it. The KeyFinder count says how many of those are DJ music from the KeyFinder list. Every Discogs entry is a second-hand CD. Where a release is a download, a second-hand CD of it may also exist; that was not checked except where noted.

| # | Release | Label, year | Adds: full key / home note / changes key | Of them KeyFinder | How to get it, price seen Dec 7, 2026 | Per song added | Kinds of music |
|---|---|---|---|---|---|---|---|
| 1 | The Beatles: The Beatles | Parlophone, 1988 | 142: 110 / 11 / 21 | 0 | second-hand 16-CD box (1988): Discogs, from Australia, about $299.34 (discogs.com/sell/release/4672819) | $2.11 | pop, rock and other songs |
| 2 | L’Anthologie des InRocKs : 25 ans de musique | not listed, 2011 | 40: 31 / 7 / 2 | 8 | second-hand 10-CD box: Discogs, from Germany, about $65.22 (discogs.com/sell/release/3189458) | $1.63 | some DJ music, mostly pop and rock |
| 3 | Sony Music 100 Years: Soundtrack for a Century | Columbia and CBS, 1999 | 58: 30 / 19 / 9 | 4 | second-hand numbered box: Discogs, from Germany, about $215.22 (discogs.com/sell/release/5674165) | $3.71 | some DJ music, mostly pop and rock |
| 4 | 100x zomer 2015 | Universal Music, 2015 | 32: 30 / 2 / 0 | 1 | second-hand 5-CD set: Discogs, from the Netherlands, about $25.54 (discogs.com/sell/release/7225508) | $0.80 | some DJ music, mostly pop and rock |
| 5 | Revolutions in Sound: Warner Bros. Records: The First Fifty Years | Warner Bros. Records, 2008 | 46: 26 / 11 / 9 | 2 | second-hand 10-CD box: Discogs, from Canada, about $63.38 (discogs.com/sell/release/5220974) | $1.38 | some DJ music, mostly pop and rock |
| 6 | Now That’s What I Call Running | not listed, 2012 | 32: 23 / 2 / 7 | 6 | second-hand 3-CD set: Discogs, from Ireland, about $19.12 (discogs.com/sell/release/3457690) | $0.60 | some DJ music, mostly pop and rock |
| 7 | Back to Black | not listed, 2001 | 42: 22 / 15 / 5 | 12 | second-hand 10-CD box: Discogs, from the UK, about $69.48 (discogs.com/sell/release/9484899) | $1.65 | some DJ music, mostly pop and rock |
| 8 | Toolroom Ten | Toolroom, 2013 | 18: 18 / 0 / 0 | 17 | download, 100 songs: Beatport, about $9.99 (beatport.com/release/toolroom-ten/1119232) | $0.56 | mostly DJ music |
| 9 | Madonna: The Complete Studio Albums (1983-2008) | Warner Bros., Sire and Maverick, 2012 | 25: 17 / 7 / 1 | 0 | second-hand CD box: Discogs, from Germany, about $46.63 (discogs.com/sell/release/3498444) | $1.87 | pop, rock and other songs |
| 10 | The Greatest Switch Box | not listed, 2014 | 21: 17 / 2 / 2 | 17 | second-hand 12-CD box: Discogs, from Belgium, about $190.22 (discogs.com/sell/release/6799213) | $9.06 | mostly DJ music |
| 11 | David Rodigan: Masterpiece: Created by David Rodigan | not listed, 2014 | 18: 17 / 0 / 1 | 17 | second-hand 3-CD set: Discogs, from the UK, about $12.99 (discogs.com/sell/release/5374455) | $0.72 | mostly DJ music |
| 12 | Motown: The Complete No. 1’s | not listed, 2019 | 33: 16 / 15 / 2 | 5 | download, 208 songs: iTunes Store, US, about $99.99 (music.apple.com/us/album/1464880940) | $3.03 | some DJ music, mostly pop and rock |
| 13 | Daft Punk: Discovery / Human After All | EMI, 2011 | 17: 16 / 0 / 1 | 1 | second-hand 2-album set: Discogs, from Australia, about $31.91 (discogs.com/sell/release/3884984) | $1.88 | some DJ music, mostly pop and rock |
| 14 | Pink Floyd: Oh by the Way | EMI, ? | 20: 15 / 2 / 3 | 0 | second-hand CD box: Discogs, from the UK, about $103.90 (discogs.com/sell/release/1570546) | $5.20 | pop, rock and other songs |
| 15 | 101 Party Hits | not listed, 2017 | 19: 14 / 2 / 3 | 8 | second-hand 5-CD set: Discogs, from the UK, about $35.56 (discogs.com/sell/release/11813804) | $1.87 | some DJ music, mostly pop and rock |
| 16 | The Pete Tong Collection | not listed, 2013 | 16: 14 / 0 / 2 | 11 | second-hand 3-CD set: Discogs, from the UK, about $12.92 (discogs.com/sell/release/6972301) | $0.81 | mostly DJ music |
| 17 | Kevin MacLeod: Silent Film: Light Collection | not listed, ? | 17: 13 / 0 / 4 | 0 | download: iTunes Store, US, about $10.99 (music.apple.com/us/album/1887662058) | $0.65 | pop, rock and other songs |
| 18 | Electronic 80s: The Collection | not listed, 2017 | 17: 12 / 3 / 2 | 5 | second-hand 4-CD set: Discogs, from Spain, about $26.63 (discogs.com/sell/release/11731389) | $1.57 | some DJ music, mostly pop and rock |
| 19 | Madeon: Adventure | Columbia, 2015 | 13: 12 / 0 / 1 | 0 | download: iTunes Store, US (Deluxe), about $13.99 (music.apple.com/us/album/955824966) | $1.08 | pop, rock and other songs |
| 20 | Anthems: Hip-Hop | not listed, 2011 | 14: 11 / 3 / 0 | 11 | second-hand 3-CD set: Discogs, from the UK, about $19.14 (discogs.com/sell/release/3090427) | $1.37 | mostly DJ music |
| 21 | Jack Johnson: In Between Dreams | Brushfire Records, 2005 | 12: 11 / 0 / 1 | 0 | download: iTunes Store, US, about $9.99 (music.apple.com/us/album/1440857781) | $0.83 | pop, rock and other songs |
| 22 | 101 Driving Songs | not listed, 2008 | 20: 10 / 7 / 3 | 4 | second-hand 5-CD set: Discogs, from the UK, about $20.26 (discogs.com/sell/release/2852348) | $1.01 | some DJ music, mostly pop and rock |
| 23 | NOW Live Forever: The Anthems | not listed, 2021 | 14: 10 / 3 / 1 | 5 | second-hand 4-CD set: Discogs, from Germany, about $35.21 (discogs.com/sell/release/18962122) | $2.52 | some DJ music, mostly pop and rock |
| 24 | CHVRCHES: Love Is Dead | Hostess Entertainment Unlimited, 2018 | 10: 10 / 0 / 0 | 0 | download: iTunes Store, US, about $7.99 (music.apple.com/us/album/1641549440) | $0.80 | pop, rock and other songs |
| 25 | Kevin MacLeod: Disco Ultralounge | not listed, ? | 14: 9 / 4 / 1 | 0 | download: iTunes Store, US, about $10.99 (music.apple.com/us/album/1887654732) | $0.79 | pop, rock and other songs |
| 26 | Anthems: Hip-Hop II | not listed, 2012 | 10: 9 / 0 / 1 | 9 | second-hand 3-CD set: Discogs, from Canada, about $23.58 (discogs.com/sell/release/3543408) | $2.36 | mostly DJ music |
| 27 | The R&B Throwback Album | not listed, 2022 | 9: 8 / 1 / 0 | 4 | second-hand 3-CD set: Discogs, from the UK, about $40.13 (discogs.com/sell/release/24886526) | $4.46 | some DJ music, mostly pop and rock |
| 28 | Pete Tong: Pete Tong Classics | not listed, 2014 | 9: 7 / 2 / 0 | 7 | second-hand 3-CD set: Discogs, from the UK, about $33.12 (discogs.com/sell/release/6450818) | $3.68 | mostly DJ music |
| 29 | Fifteen Years of Hospital | not listed, 2011 | 7: 7 / 0 / 0 | 7 | download, 48-song edition: Beatport, about $8.99 (beatport.com/release/fifteen-years-of-hospital/4129860) | $1.28 | mostly DJ music |
| 30 | Essential: One for the Lads | not listed, 2010 | 11: 6 / 3 / 2 | 3 | second-hand 3-CD set: Discogs, from the UK, about $14.22 (discogs.com/sell/release/4115884) | $1.29 | some DJ music, mostly pop and rock |
| 31 | Tommy Boy Presents: Hip Hop Essentials 1979-1991 Volume One - Volume Twelve | not listed, 2006 | 7: 6 / 1 / 0 | 5 | second-hand 12-CD box: Discogs, from Italy, about $543.48 (discogs.com/sell/release/9708080) | $77.64 | mostly DJ music |
| 32 | The No.1 Drum & Bass Album | not listed, 2008 | 6: 6 / 0 / 0 | 6 | second-hand 4-CD set: Discogs, from the Netherlands, about $20.65 (discogs.com/sell/release/1236431) | $3.44 | mostly DJ music |
| 33 | De Maxx Long Player 26: Drum 'n' Bass Edition | not listed, 2013 | 6: 6 / 0 / 0 | 6 | second-hand 2-CD set: Discogs, from Belgium, about $25.00 (discogs.com/sell/release/4489379) | $4.17 | mostly DJ music |
| 34 | Eminem: The Album Collection | not listed, 2005 | 6: 6 / 0 / 0 | 4 | second-hand CD set (one listing): Discogs, from the Netherlands, about $154.35 (discogs.com/sell/release/2907711) | $25.72 | mostly DJ music |
| 35 | Insomnia | not listed, 2008 | 6: 5 / 0 / 1 | 5 | second-hand 2-CD set: Discogs, from the UK, about $21.62 (discogs.com/sell/release/4432495) | $3.60 | mostly DJ music |
| 36 | Wild Gold, Volume 5 | not listed, 2007 | 5: 5 / 0 / 0 | 4 | second-hand 3-CD set: Discogs, from Australia, about $41.38 (discogs.com/sell/release/1197045) | $8.28 | mostly DJ music |
| 37 | Sick Music 2 | not listed, 2010 | 5: 5 / 0 / 0 | 4 | second-hand 2-CD set: Discogs, from the UK, about $28.57 (discogs.com/sell/release/2260179) | $5.71 | mostly DJ music |
| 38 | Xen Cuts | not listed, 2000 | 5: 5 / 0 / 0 | 5 | second-hand 3-CD set: Discogs, from Canada, about $20.60 (discogs.com/sell/release/49133) | $4.12 | mostly DJ music |
| 39 | Crash! Indie Anthems 1982-2004 | not listed, 2004 | 5: 5 / 0 / 0 | 4 | second-hand 2-CD set: Discogs, from the UK, about $16.17 (discogs.com/sell/release/1171217) | $3.23 | mostly DJ music |
| 40 | High Contrast: Confidential | not listed, 2009 | 5: 5 / 0 / 0 | 5 | second-hand 2-CD set: Discogs, from Denmark, about $43.48 (discogs.com/sell/release/1759343) | $8.70 | mostly DJ music |
| 41 | Groove Is In The Heart (57 Old Skool Club Classics) | not listed, 2016 | 5: 4 / 1 / 0 | 4 | second-hand 3-CD set: Discogs, from the UK, about $16.23 (discogs.com/sell/release/9469101) | $3.25 | mostly DJ music |
| 42 | Ultimate Drum and Bass Album | not listed, 2004 | 4: 4 / 0 / 0 | 4 | second-hand 6-CD box: Discogs, from Ireland, about $33.68 (discogs.com/sell/release/442547) | $8.42 | mostly DJ music |
| 43 | Straight Outta Old Skool | not listed, 2015 | 4: 4 / 0 / 0 | 2 | second-hand 2-CD set: Discogs, from the UK, about $21.06 (discogs.com/sell/release/9155948) | $5.26 | mostly DJ music |
| 44 | Chase & Status: No More Idols | not listed, 2011 | 4: 4 / 0 / 0 | 4 | download: Beatport (standard edition), about $22.35 (beatport.com/release/no-more-idols/5815285) | $5.59 | mostly DJ music |

Notes:
- **Beatles box.** It is the 1988 US 16-CD box, sold second-hand at $299. The same songs are also sold as the remastered albums on the iTunes Store (US). Prices there were not checked one by one.
- **Downloads standing in for discs.** Adventure, In Between Dreams and Love Is Dead are found on MusicBrainz as CDs from Australia, South Africa and Japan. The iTunes Store (US) sells them as downloads holding all the listed songs, so they are priced as downloads.
- **Kevin MacLeod's two albums need not be bought.** He offers his music free under a Creative Commons licence, with credit, on his own site (incompetech.com/music/royalty-free/licenses, seen Dec 7, 2026). Which songs of the two albums are there was not checked one by one.
- **Not worth buying for the price.** The Tommy Boy 12-CD box (one listing, from Italy, $543) and Eminem's The Album Collection (one listing, $154) are on the list only because they were found for sale.

## Could not be found for sale, or not checked

These ranked high in the first cover, which used every release, but no live way to buy them in the US was seen today, or they were left out for a trap. Their songs fall to later releases or to singles.

| Release | Would have added (full key) | Why it is not recommended |
|---|---|---|
| The No.1 DJ Collection: 2010s / 2000s / 90s (Music Factory, digital, UK) | 96 (76), 49 (40), 35 (29) | Music Factory's DJ series: versions doubtful; not found in the iTunes Store (US) |
| Classic Cuts Presents: 80's Night and 90's Night (Music Factory, CD, UK) | 55 (32), 18 (15) | the same DJ-series doubt; not checked for sale |
| Het beste uit 20 jaar Top 2000 (Universal, NL, 2019) | 74 (48) | the Discogs entry linked from MusicBrainz is a 2-CD set at $165 that cannot hold the 74 songs MusicBrainz lists; edition unclear |
| Ultimate Love Songs Collection (Time-Life) | 53 (39) | no Discogs link; not checked |
| The Best 2000s Album in the World…Ever! (digital, 2021) | 36 (33) | not found in the iTunes Store (US) |
| UNDERTALE: Collector's Edition Soundtrack (CD, US) | 45 (32) | Discogs: no copies listed |
| Taylor Swift: Complete Album Collection (CD box, DE) | 29 (29) | not checked; the songs are on her albums, sold as downloads |
| 70s 80s 90s Summer Roadtrip; Rock Now; 10s Hits; Happiness Forever; Back to School 2021 (digital playlist albums) | 34 (26), 37 (25), 23 (21), 24 (19), 20 (18) | not found in the iTunes Store (US); the albums found under the same names hold none of the songs |
| Triple J: Hottest 100 of 2009 (digital, AU) | 30 (24) | not found in the iTunes Store (US) |
| Classic Rock: Les Classiques de Marc Ysaye (10-CD, BE) | 33 (21) | Discogs: no copies listed |
| Het Beste Uit de Top 500 van de Zomer; Q-Top 1000: 2018; Qmusic: Het Beste Uit De Top 1000 (NL and BE boxes) | 22 (20), 19 (17), 20 (16) | not checked |
| Beatlemania (CD, CZ) | 19 (18) | not checked |
| Coldplay 4 CD Catalogue Set (AU) | 22 (16) | Discogs: one copy, which does not ship to the US |
| Ultimate Rock 'n' Roll Jukebox Collection (10-CD, UK) | 32 (14) | Discogs: no copies listed |
| Ministry of Sound: Rapper's Delight (CD, UK 2015) | 13 (KeyFinder) | a mixed CD (Discogs: "3 x CD, Compilation, Mixed") |
| Mastermix Professional: Decades; Mastermix 100 Collection: Soul & Motown | 8, 5 (KeyFinder) | DJ edits; versions doubtful |
| Top of the Pops: Year by Year 1964–2006 (43 CDs) | 6 (KeyFinder) | no copy found for sale |
| Ministry of Sound: House Party (digital); Featurecast: Remastered & Reissued (digital) | 5, 5 (KeyFinder) | not found in the iTunes Store (US) or on Beatport; no Discogs copies |
| Ray Foley & JP's Essential Rock Anthems (IE); Bass in Yer Face (2010) | 6, 5 (KeyFinder) | barcode not on Discogs; edition not confirmed |

## DJ music alone (the KeyFinder list)

Of the KeyFinder songs:

- **909 are left to find:** 882 with a full key, 27 that change key. The rest are owned, in a scoring set, or marked to skip.
- **The general list above already holds 226 of them**, because it contains the same DJ releases. The DJ-only order below finds 228, so buying for the general list gives the DJ music almost free.
- **For the first-200 batch:** 144 of the 200 are on some release with the right version, and 11 more only with doubt. The releases found for sale hold 38 of them. The rest are songs to buy singly, mostly club singles that were never compiled or are compiled only in DJ-mixed form.

The DJ-only cover, releases seen for sale only:

| # | Release | Label, year | Adds: full key / home note / changes key | Of them KeyFinder | How to get it, price seen Dec 7, 2026 | Per song added | Kinds of music |
|---|---|---|---|---|---|---|---|
| 1 | The Greatest Switch Box | not listed, 2014 | 20: 18 / 0 / 2 | 20 | second-hand 12-CD box: Discogs, from Belgium, about $190.22 (discogs.com/sell/release/6799213) | $9.51 | mostly DJ music |
| 2 | David Rodigan: Masterpiece: Created by David Rodigan | not listed, 2014 | 17: 17 / 0 / 0 | 17 | second-hand 3-CD set: Discogs, from the UK, about $12.99 (discogs.com/sell/release/5374455) | $0.76 | mostly DJ music |
| 3 | Toolroom Ten | Toolroom, 2013 | 17: 17 / 0 / 0 | 17 | download, 100 songs: Beatport, about $9.99 (beatport.com/release/toolroom-ten/1119232) | $0.59 | mostly DJ music |
| 4 | 101 Party Hits | not listed, 2017 | 12: 12 / 0 / 0 | 12 | second-hand 5-CD set: Discogs, from the UK, about $35.56 (discogs.com/sell/release/11813804) | $2.96 | mostly DJ music |
| 5 | Anthems: Hip-Hop | not listed, 2011 | 12: 12 / 0 / 0 | 12 | second-hand 3-CD set: Discogs, from the UK, about $19.14 (discogs.com/sell/release/3090427) | $1.59 | mostly DJ music |
| 6 | The Pete Tong Collection | not listed, 2013 | 11: 9 / 0 / 2 | 11 | second-hand 3-CD set: Discogs, from the UK, about $12.92 (discogs.com/sell/release/6972301) | $1.17 | mostly DJ music |
| 7 | Back to Black | not listed, 2001 | 10: 9 / 0 / 1 | 10 | second-hand 10-CD box: Discogs, from the UK, about $69.48 (discogs.com/sell/release/9484899) | $6.95 | mostly DJ music |
| 8 | Anthems: Hip-Hop II | not listed, 2012 | 9: 8 / 0 / 1 | 9 | second-hand 3-CD set: Discogs, from Canada, about $23.58 (discogs.com/sell/release/3543408) | $2.62 | mostly DJ music |
| 9 | Groove Is In The Heart (57 Old Skool Club Classics) | not listed, 2016 | 7: 7 / 0 / 0 | 7 | second-hand 3-CD set: Discogs, from the UK, about $16.23 (discogs.com/sell/release/9469101) | $2.32 | mostly DJ music |
| 10 | Fifteen Years of Hospital | not listed, 2011 | 7: 7 / 0 / 0 | 7 | download, 48-song edition: Beatport, about $8.99 (beatport.com/release/fifteen-years-of-hospital/4129860) | $1.28 | mostly DJ music |
| 11 | Insomnia | not listed, 2008 | 7: 6 / 0 / 1 | 7 | second-hand 2-CD set: Discogs, from the UK, about $21.62 (discogs.com/sell/release/4432495) | $3.09 | mostly DJ music |
| 12 | Crash! Indie Anthems 1982-2004 | not listed, 2004 | 7: 6 / 0 / 1 | 7 | second-hand 2-CD set: Discogs, from the UK, about $16.17 (discogs.com/sell/release/1171217) | $2.31 | mostly DJ music |
| 13 | Pete Tong: Pete Tong Classics | not listed, 2014 | 6: 6 / 0 / 0 | 6 | second-hand 3-CD set: Discogs, from the UK, about $33.12 (discogs.com/sell/release/6450818) | $5.52 | mostly DJ music |
| 14 | The No.1 Drum & Bass Album | not listed, 2008 | 6: 6 / 0 / 0 | 6 | second-hand 4-CD set: Discogs, from the Netherlands, about $20.65 (discogs.com/sell/release/1236431) | $3.44 | mostly DJ music |
| 15 | De Maxx Long Player 26: Drum 'n' Bass Edition | not listed, 2013 | 6: 6 / 0 / 0 | 6 | second-hand 2-CD set: Discogs, from Belgium, about $25.00 (discogs.com/sell/release/4489379) | $4.17 | mostly DJ music |
| 16 | 101 Driving Songs | not listed, 2008 | 6: 5 / 0 / 1 | 6 | second-hand 5-CD set: Discogs, from the UK, about $20.26 (discogs.com/sell/release/2852348) | $3.38 | mostly DJ music |
| 17 | Xen Cuts | not listed, 2000 | 5: 5 / 0 / 0 | 5 | second-hand 3-CD set: Discogs, from Canada, about $20.60 (discogs.com/sell/release/49133) | $4.12 | mostly DJ music |
| 18 | Tommy Boy Presents: Hip Hop Essentials 1979-1991 Volume One - Volume Twelve | not listed, 2006 | 5: 5 / 0 / 0 | 5 | second-hand 12-CD box: Discogs, from Italy, about $543.48 (discogs.com/sell/release/9708080) | $108.70 | mostly DJ music |
| 19 | High Contrast: Confidential | not listed, 2009 | 5: 5 / 0 / 0 | 5 | second-hand 2-CD set: Discogs, from Denmark, about $43.48 (discogs.com/sell/release/1759343) | $8.70 | mostly DJ music |
| 20 | Motown: The Complete No. 1’s | not listed, 2019 | 5: 5 / 0 / 0 | 5 | download, 208 songs: iTunes Store, US, about $99.99 (music.apple.com/us/album/1464880940) | $20.00 | mostly DJ music |
| 21 | Wild Gold, Volume 5 | not listed, 2007 | 4: 4 / 0 / 0 | 4 | second-hand 3-CD set: Discogs, from Australia, about $41.38 (discogs.com/sell/release/1197045) | $10.35 | mostly DJ music |
| 22 | Sick Music 2 | not listed, 2010 | 4: 4 / 0 / 0 | 4 | second-hand 2-CD set: Discogs, from the UK, about $28.57 (discogs.com/sell/release/2260179) | $7.14 | mostly DJ music |
| 23 | Ultimate Drum and Bass Album | not listed, 2004 | 4: 4 / 0 / 0 | 4 | second-hand 6-CD box: Discogs, from Ireland, about $33.68 (discogs.com/sell/release/442547) | $8.42 | mostly DJ music |
| 24 | Now That’s What I Call Running | not listed, 2012 | 4: 4 / 0 / 0 | 4 | second-hand 3-CD set: Discogs, from Ireland, about $19.12 (discogs.com/sell/release/3457690) | $4.78 | mostly DJ music |
| 25 | The R&B Throwback Album | not listed, 2022 | 4: 4 / 0 / 0 | 4 | second-hand 3-CD set: Discogs, from the UK, about $40.13 (discogs.com/sell/release/24886526) | $10.03 | mostly DJ music |
| 26 | Eminem: The Album Collection | not listed, 2005 | 4: 4 / 0 / 0 | 4 | second-hand CD set (one listing): Discogs, from the Netherlands, about $154.35 (discogs.com/sell/release/2907711) | $38.59 | mostly DJ music |
| 27 | Essential: One for the Lads | not listed, 2010 | 4: 4 / 0 / 0 | 4 | second-hand 3-CD set: Discogs, from the UK, about $14.22 (discogs.com/sell/release/4115884) | $3.56 | mostly DJ music |
| 28 | Chase & Status: No More Idols | not listed, 2011 | 4: 4 / 0 / 0 | 4 | download: Beatport (standard edition), about $22.35 (beatport.com/release/no-more-idols/5815285) | $5.59 | mostly DJ music |
| 29 | Electronic 80s: The Collection | not listed, 2017 | 4: 3 / 0 / 1 | 4 | second-hand 4-CD set: Discogs, from Spain, about $26.63 (discogs.com/sell/release/11731389) | $6.66 | mostly DJ music |
| 30 | L’Anthologie des InRocKs : 25 ans de musique | not listed, 2011 | 3: 3 / 0 / 0 | 3 | second-hand 10-CD box: Discogs, from Germany, about $65.22 (discogs.com/sell/release/3189458) | $21.74 | mostly DJ music |
| 31 | Het beste uit 20 jaar top 2000 | Universal Music, 2019 | 2: 2 / 0 / 0 | 2 | second-hand CD: Discogs, from the Netherlands, about $165.22 (discogs.com/sell/release/14467987) | $82.61 | mostly DJ music |
| 32 | Straight Outta Old Skool | not listed, 2015 | 2: 2 / 0 / 0 | 2 | second-hand 2-CD set: Discogs, from the UK, about $21.06 (discogs.com/sell/release/9155948) | $10.53 | mostly DJ music |
| 33 | Sony Music 100 Years: Soundtrack for a Century | Columbia and CBS, 1999 | 3: 1 / 0 / 2 | 3 | second-hand numbered box: Discogs, from Germany, about $215.22 (discogs.com/sell/release/5674165) | $71.74 | mostly DJ music |
| 34 | NOW Live Forever: The Anthems | not listed, 2021 | 1: 1 / 0 / 0 | 1 | second-hand 4-CD set: Discogs, from Germany, about $35.21 (discogs.com/sell/release/18962122) | $35.21 | mostly DJ music |
| 35 | 100x zomer 2015 | Universal Music, 2015 | 1: 1 / 0 / 0 | 1 | second-hand 5-CD set: Discogs, from the Netherlands, about $25.54 (discogs.com/sell/release/7225508) | $25.54 | mostly DJ music |

**Worth buying for DJ music alone:** Masterpiece (Rodigan), Toolroom Ten, The Pete Tong Collection and Fifteen Years of Hospital. They add 52 KeyFinder songs for about $45, under $1 a song. Every other DJ release costs more per song than buying the songs singly, so for the rest of the KeyFinder list singles are cheaper.

## The labels' own terms

These are facts for a later decision on which songs could be trained on and which only tested on. The sorting by these facts follows the tables; no legal conclusion is stated. "Training terms" means a clause on the list's own site about using it to train models.

| List | What the label files say about use | Commercial use | Training terms on the list's site |
|---|---|---|---|
| KeyFinder v2 (Ibrahim Sha'ath, 2014) | A copyright line only ("© Ibrahim Sha'ath 2014" in the spreadsheet); no licence stated | not stated | none found |
| McGill Billboard (Burgoyne, Wild and Fujinaga, 2011) | CC0 (public-domain dedication) on the data download | allowed by CC0 | none found |
| Rock Corpus (de Clercq and Temperley) | CC BY 4.0 on the data files | allowed with credit | none found |
| Isophonics (Queen Mary, University of London) | No licence stated on the key annotation downloads | not stated | none found |
| Robbie Williams (Di Giorgi, Zanoni, Sarti and Tubaro, 2013) | Not specified: the ChoCo collection, from which the files were read, marks this set's licence as unspecified; the original download link is dead (404), so its own terms were not read | not stated | not read (site gone) |
| Hooktheory, through the Sheet Sage data (Donahue, Thickstun and Liang, 2022) | CC BY-NC-SA 3.0: the Sheet Sage README says the Hooktheory annotations are released "under a CC BY-NC-SA 3.0 license" | non-commercial only | Hooktheory's site terms (hooktheory.com/terms, section 4) forbid using its content "to train, fine-tune, or evaluate models". The word "evaluate" bears on testing too, and is a question for the attorney |

The download stores' own terms were read for the earlier page (key-labelled-music.md): Apple's (updated Sep 14, 2026) bar using purchases to train, fine-tune or improve any AI model; Qobuz article 7 restricts AI use; Bandcamp allows "personal, non-commercial use"; Beatport's terms page returned an error (403) and was not read. A second-hand CD is bought without a download store's terms; whether that matters is for the attorney. The tables say for each release whether it was seen as a second-hand CD.

### Songs by label terms and label kind

Counted over all 16,931 songs. A song labelled by two lists is counted under the more open of their terms.

| Label terms | Full key | Home note only | Changes key or sections disagree |
|---|---|---|---|
| open (CC0 or CC BY 4.0: Billboard, Rock Corpus) | 140 | 677 | 109 |
| no licence stated (KeyFinder, Isophonics, Robbie Williams) | 1,127 | 12 | 112 |
| non-commercial, and the site's terms forbid training (Hooktheory) | 11,361 | 1,663 | 1,730 |

### Sorting: what can be tested on, and what could be trained on

Added in review, Dec 7, 2026. This sorts the songs by the terms as they are written. It is not legal advice; each open question is named so the attorney can answer it. A song can be used one way only: a song the reader has trained on can no longer test it.

**Testing.** By the decision of Dec 7, 2026, music bought from these lists is for testing.

| Pile | Songs (left to find) | Full key | From the KeyFinder list (DJ music) | What stands in the way |
|---|---|---|---|---|
| Testable once bought: the label is open (Billboard, Rock Corpus) | 926 (894) | 140; another 677 have the home note only | 18 | nothing on the label |
| Testable once bought: the label list states no licence (KeyFinder, Isophonics, Robbie Williams) | 1,251 (1,158) | 1,127 | 980 | no clause against testing was found; the list carries a copyright line or nothing |
| Testing itself is in question: Hooktheory only | 14,754 (14,471) | 11,361 | 0 | the site's terms forbid using its content to evaluate models, and the licence is non-commercial; the attorney's question |

Already owned, so testable today with nothing bought: 279 songs (11 open, 64 with no licence stated, 204 Hooktheory only; 66 of them from the KeyFinder list).

**Training.**

- **Trainable now: none of the 16,931.** Every recording is a commercial release, and bought music is for testing by the Dec 7 decision.
- **Trainable if the attorney agrees, one question:** the 926 songs with open labels. The question is whether a bought recording may train a model that ships, and whether a second-hand CD differs from a download bought under a store's terms. Only 140 of these have a full key, and they are chart pop, rock and soul of 1958 to 2005, not DJ music.
- **Trainable if the attorney agrees, two questions:** the 1,251 songs whose label list states no licence. The same recording question, and whether a list with only a copyright line may be used to train. This is the pile that matters for DJ music: 980 of the songs are from the KeyFinder list.
- **Not trainable as the terms are written:** the 14,754 Hooktheory-only songs. The site's terms forbid training outright.

**What this does to the buying order.** Counting only songs whose labels carry no clause against testing (the first two piles), five releases cost no more than singles: Toolroom Ten, Masterpiece: Created by David Rodigan, The Pete Tong Collection, Anthems: Hip-Hop and Fifteen Years of Hospital. Together they hold 71 such songs for about $64 (67 from the KeyFinder list, 65 with a full key). Of the 829 songs on all 44 recommended releases, 451 are in the first two piles and 378 are Hooktheory only. Of the other nine cheap releases, eight hold mostly or only Hooktheory songs (100x Zomer 2015: 30 of 32; Now That's What I Call Running: 27 of 35; 101 Driving Songs: 12 of 22; Adventure, In Between Dreams, Love Is Dead and Kevin MacLeod's two albums: all of them), so their worth depends on the attorney's answer about evaluating.

**Holding DJ music back.** The KeyFinder list is the only DJ music here labelled by people. Whatever the attorney answers, a part of it should stay a sealed test: the first-200 batch and the 66 songs already owned would do. The rest become training candidates only on a yes to both questions. The earlier page (`key-labelled-music.md`, section 5) makes the same suggestion.

### How each recommended release can be had

The column "How to get it" in the tables above gives this for each release:

- **Second-hand CD (Discogs):** every release with a Discogs link.
- **Download, iTunes Store (US):** Motown: The Complete No. 1's, Silent Film: Light Collection, Adventure (Deluxe), In Between Dreams, Love Is Dead, Disco Ultralounge.
- **Download, Beatport:** Toolroom Ten, Fifteen Years of Hospital, No More Idols.

Not checked: whether the second-hand-CD releases are also sold as downloads, whether the downloads also exist as second-hand CDs, and other download stores (Amazon, Qobuz, 7digital).

## What could not be verified

- **Discogs and other sale sites.**
  - The Discogs data API now needs a sign-in, so sale pages were read one by one.
  - Discogs refused pages for a time when read too fast. Some high-ranking releases were therefore not checked and are marked so above.
  - eBay and Bandcamp were not used: both showed a bot challenge, which was not bypassed. Traxsource returned an error.
- **Discogs totals.** They are the site's own estimate including shipping to the US. They may change, and some sellers add costs at checkout.
- **Song lists of the second-hand boxes.** These were taken from MusicBrainz, matched to Discogs through MusicBrainz's link. Where a Discogs entry and a MusicBrainz entry disagree (the Dutch Top 2000 set), the release was not recommended.
- **Mixed status.** It was read from the Discogs format line, which describes the edition as a whole. A single mixed disc inside an otherwise unmixed set would only show in the disc's own notes, which were not read for every release.
- **Hooktheory song names.** They come from web-address slugs, so apostrophes and some punctuation are lost. A few of those songs may have been missed on MusicBrainz.
- **Owned songs.** They are matched by artist and title only. 49 unsure matches were left in.
- **Stores' terms.** Whether the stores' terms allow testing a key reader on purchases is a question for the attorney. The Hooktheory site's clause covers evaluating models, which may bear on testing too.

## Files (local, not committed)

- `.scratch/key-labels/compilations/coverage.csv`: one row per song. It gives the list(s), label kind, label terms, whether owned, whether in the first-200 batch, and the recommended release that covers it, or "single". When a single is also on a release not on the recommended list, that release is named. Each row also says whether the match is sure or doubtful.
- `.scratch/key-labels/compilations/wide/` and `wide_avail/`: the two covers. `kf_avail/`: the DJ-only cover.
- `.scratch/key-labels/compilations/scripts/`: the scripts; `run_wide.sh` resumes the lookup.
