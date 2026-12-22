# Key trial X76: the chords, read in order (written by kt_x76.py tables)

H, the chord reader, names the chord on 95.5 percent of the held-out made songs' time. O reads the chords in order; C is the same network with the order destroyed. 1178 chord sheets, 190 held out.

| held-out sheets | O: right key | O: a fifth away | C: right key | C: a fifth away |
|---|---:|---:|---:|---:|
| 30 s, 0 percent misheard | 75.1 | 11.1 | 74.2 | 11.7 |
| 30 s, 30 percent misheard | 68.8 | 13.8 | 63.8 | 18.2 |
| 120 s, 0 percent misheard | 80.7 | 7.1 | 78.6 | 8.6 |
| 120 s, 30 percent misheard | 77.6 | 10.5 | 76.7 | 10.3 |

Alone on recordings (right key, percent; X67's counting reader had 52.1 on GTZAN and 53.8 on F):

| set | shipped file | O | O, a fifth away | C |
|---|---:|---:|---:|---:|
| gtzan | 66.4 | 56.0 | 9.6 | 53.4 |
| gs | 63.6 | 46.4 | 10.4 | 42.7 |
| mtg | 61.0 | 45.0 | 12.5 | 42.2 |
| F | 66.1 | 61.4 | 10.8 | 59.3 |

The test: choosing among the shipped file's three on F, 4659 songs:

| rule | weights | right on every song | minus the shipped file's order | verdict | on songs under 0.71 | a fifth away |
|---|---|---:|---|---|---|---:|
| the shipped file's order | | 66.1 | | | 46.7 | 9.7 |
| with O (the measure) | 0.82, -0.01 | 65.9 | -0.2 (-0.4 to -0.0) | HARMS | 46.3, -0.4 (-0.8 to -0.0) | 9.8 |
| with C (the control) | 0.85, -0.05 | 65.7 | -0.5 (-0.8 to -0.2) | HARMS | 45.7, -1.0 (-1.6 to -0.4) | 10.0 |
