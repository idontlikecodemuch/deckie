# Research: how people find home, and what that suggests for the key reader

Dated Dec 22, 2026. Asked for by the owner: how analysts, musicians and software settle which of two keys a fifth
apart is home, the pictures they use, and what is still open. Read from web search results and abstracts; the full
articles were not read, so check a source before leaning on it. Numbers about Deckie are ours and say so.

## In plain words

A song's **home note** is the note it feels finished on. Its **fifth** is the neighbor seven semitones up, and the two
keys share six of their seven notes, so a reader that counts notes sees almost the same picture twice. The people who
do this well mostly do not count notes. They ask where the music **rests**.

**The insight.** The singer and the band can live in different houses. Analysts call it a divorce. Every clue we have
tried was taken from the blended mix, so we have been asking the whole party where home is and never the singer alone.

## How each group decides

| who | how | picture |
|---|---|---|
| Musicians and DJs, by ear | hum along until a note feels finished, then find it on an instrument; do it section by section [1, 2] | sitting down |
| Chant scholars | the note a melody ends on (the final) names the mode; the note it spends its time on (the reciting tone) is usually a fifth above [3] | the office and the house |
| Turkish makam research | the last note of the performance is the home note (karar) [4] | where the walk ends |
| Indian art music research | the drone keeps sounding home; tools that listen for several pitches at once reach about 90 percent [5] | the porch light |
| Pop analysts | sometimes refuse to choose: home can be fragile (there but weakened), absent, or emergent (arrives late) [6]; one counts five plausible keys for "Get Lucky" [7] | a house with the lights off |
| Listening research | two camps: matching the balance of notes to a learned profile [8], or noticing a rare interval and the order it comes in [9] | the crowd, or the one telling guest |
| Producers | declare it: Ableton Live stores a scale on each clip [10], and Splice can filter sounds to the project's | a label on the box |
| DJ software | names one key; a miss by a fifth was scored "harmonically forgivable" in a 2014 comparison [11] | next door is close enough |

No maker's own account of how its software chooses between fifths turned up in these few searches, and no study that reads
keys from a voice separated from its backing.

## The pictures they use

Gravity, magnetism and inertia (Larson) [12]. Center and edge [13]. Wandering or vagrant chords (Schoenberg) [14].
Divorce between melody and harmony, or between melody and a loop [15, 16]. All of them describe **behavior**: pulling,
resting, roaming, leaving. Deckie measures **ingredients**: which notes, how loud.

## What we checked at once

"The last note is home", on the full mix, on 3,480 free songs whose stated key is Deckie's pick or its likelier fifth
(the pick is right on 88.5 percent; 88.8 refitted):

| clue | alone | added to Deckie |
|---|---:|---:|
| the last two seconds, all notes | 66.8 | +0.0 (-0.2 to +0.2) |
| the last two seconds, bass | 64.9 | +0.0 (-0.3 to +0.3) |
| both, the 1,534 songs that end hard | 67.9 | +0.1 (-0.2 to +0.5) |
| the moments just before the sound drops away | 68.8 | +0.0 (-0.2 to +0.2) |
| all of these | 69.4 | +0.1 (-0.2 to +0.4) |

The strongest note of the final sound is the home note in 40 percent of songs that end hard. So the trick that works
for a single voice does not carry to a full mix. Either pop does not end at home, or a mix hides who is resting.

## Ideas, in order

1. **Ask the singer.** Separate the voice, follow only the tune, and ask it alone. Cannot help instrumentals.
2. **The office or the house.** In that tune, compare the note it works on (most time) with the note it rests on (held
   before a breath, at the end of a line). If they are a fifth apart, the resting one should be home.
3. **Swap the furniture.** Songs that share one vocal over different chords: whatever stays put is home. New training
   signal that may need no key labels. "Call Me Maybe" keeps its tune over other chords in two remixes [16].
4. **Show the street, then the house.** When unsure, show both neighbors. On the free songs Deckie's pick is right on
   66.1 percent, and its pick or the likelier fifth on 74.7.

Ideas 1, 2 and 4 are key trial X78 (`mixer/keytrial/kt_x78.py`). Voice-separation weights have unsettled license terms
[17], so X78 may judge the idea but nothing in it can ship as it stands.

## What happened when we tried them

| idea | what we saw | word |
|---|---|---|
| 1. Ask the singer | on 432 sung close calls the singer alone is right on 57.6 percent, the band on 66.4, Deckie on 68.8; adding the singer does not beat Deckie's own pick | not shown |
| 2. The office or the house | the note the tune rests on is home in 22 percent and the fifth in 29; the note it works on, 20 and 28 | no better than counting |
| 3. Swap the furniture | the premise failed (X82): two mixes of one voice share a key 27 percent of the time, 46 where Deckie is sure of both, because remixers move the voice and put a new home under it | closed for remixes; the voices go into X83 |
| 4. Show the street | an answer on 75 percent of songs instead of 52, holding the right key on 82 percent instead of 84; on the owner's library 83 instead of 61, holding it on 84 instead of 81 | a win by its plan |

**Do singer and band agree?** On these close calls they differ on half the songs, and the stated key then follows the
band about two times in three. So the divorce is real and common here, but the label mostly belongs to the band. Part of
that may be the separator, which leaks and smears the voice.

**Does a clean voice know home?** A look, not a trial: 69 voice-only recordings by 16 singers from the same site, each with
one home note stated by the uploader, nothing separated. The throwaway script is not kept.

| the home note, percent named right | all 69 | the one singer with most (37) | the other 15 singers (32) |
|---|---:|---:|---:|
| Deckie, reading the voice | 80 (69 to 88) | 95 | 62 (45 to 77) |
| the note the tune works on | 43 | 51 | 34 |
| the note it rests on | 46 | 65 | 25 |

Chance is 8. So a voice with no band often gives its home away, though half the evidence is one singer, and
counting working or resting notes finds far less than Deckie does. These songs were not picked for being hard and X78's were, so
the gap does not say how much the separator loses. It does make idea 3 more plausible: the voice carries home by itself.

## Open questions

- Where could this song stop?
- Does every song have one home? On our fifth mistakes with an Apple reading, Apple names the same "wrong" key 49 percent of
  the time and the stated key 36 percent. Some labels may be wrong, or have two fair answers. Only ears can say.

## Sources

1. https://www.lalal.ai/blog/how-to-find-the-key-of-a-song/
2. https://musicradar.com/how-to/5-ways-for-producers-remixers-and-djs-to-find-the-key-of-a-song
3. https://en.wikipedia.org/wiki/Gregorian_mode
4. https://research.hub.ku.edu.tr/entities/publication/1a255d85-3d03-4920-a818-bb7ed080d289/full
5. https://repositori.upf.edu/handle/10230/25675
6. https://viva.pressbooks.pub/openmusictheory/chapter/fragile-absent-and-emergent-tonics/
7. https://slate.com/culture/2014/03/daft-punks-get-lucky-explained-using-music-theory.html
8. https://scilit.com/publications/1cf3a3fef17e4bbd01fd640f78e158da
9. https://scilit.com/publications/bc0a74af03de5415062a6fa8b78e1ecb
10. https://help.ableton.com/hc/articles/11425083250972
11. https://djtechtools.com/2014/01/14/key-detection-software-comparison-2014-edition/
12. https://mtosmt.org/issues/mto.12.18.4/mto.12.18.2.cox.php
13. https://link.springer.com/10.1038/s41598-021-01393-1
14. https://www.ex-tempore.org/cratty/cratty.htm
15. https://mtosmt.org/ojs/index.php/mto/article/view/876/194
16. https://www.ethanhein.com/wp/2024/call-me-maybe/
17. https://huggingface.co/adefossez/HTDemucs/discussions/1
