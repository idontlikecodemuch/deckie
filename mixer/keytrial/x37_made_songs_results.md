# Key trial X37: results (written by kt_x37.py tables)

Readers: S the published file; C0 to C3 the control (X34's round-1 students) and EC those four together; M0 to M3 the same recipe with made songs in each batch and EM those four together.

Leans on minor: S 0.1097, control 0.0559, made -0.0033. Made group's batch: 10 human-labelled, 6 made, 16 teacher-labelled; training mix 55.2 percent minor (control 53.8).

| seed | control: validation exact, stopped at pass | made: validation exact, stopped at pass |
|---|---|---|
| 400 | 69.7, 100 | 71.8, 88 |
| 1 | 71.3, 56 | 70.7, 80 |
| 2 | 71.8, 40 | 69.7, 88 |
| 3 | 72.9, 80 | 71.8, 68 |

## Every clip given its likeliest key, percent right

| reader | home: MTG | home: GiantSteps Key | home: GTZAN | **home: pooled 2,711** | exact: pooled | exact: GiantSteps+ | home: F | exact: F | home: F electronic |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| S | 75.0 | 69.5 | 75.5 | **74.0** | 63.3 | 79.9 | 66.2 | 63.0 | 66.8 |
| C0 | 76.7 | 70.4 | 75.4 | **74.9** | 64.4 | 80.6 | 67.1 | 63.8 | 67.3 |
| C1 | 74.9 | 68.2 | 75.6 | **73.6** | 64.0 | 77.4 | 66.1 | 62.8 | 67.5 |
| C2 | 75.4 | 70.5 | 75.4 | **74.3** | 64.3 | 80.6 | 66.2 | 62.9 | 66.1 |
| C3 | 76.5 | 70.5 | 75.7 | **74.9** | 64.5 | 80.8 | 67.2 | 63.9 | 67.9 |
| EC | 76.5 | 69.4 | 76.2 | **74.8** | 64.6 | 79.7 | 67.2 | 64.0 | 68.0 |
| M0 | 75.0 | 69.5 | 77.2 | **74.5** | 64.4 | 79.7 | 66.8 | 63.3 | 66.7 |
| M1 | 74.9 | 70.2 | 76.8 | **74.4** | 63.4 | 79.3 | 66.8 | 63.8 | 68.7 |
| M2 | 75.4 | 70.0 | 76.1 | **74.4** | 64.4 | 80.6 | 66.9 | 63.5 | 67.7 |
| M3 | 75.4 | 69.5 | 75.5 | **74.1** | 64.8 | 79.7 | 66.5 | 63.1 | 66.8 |
| EM | 75.4 | 69.7 | 77.2 | **74.7** | 64.8 | 80.3 | 67.5 | 64.3 | 68.7 |

F holds 4659 songs, 1232 of them electronic.

## EM minus EC, points, with the 95 percent interval of a paired bootstrap over clips (10,000 draws)

| measure | clips | EC | EM | difference | interval |
|---|---:|---:|---:|---:|---|
| **home note, pooled (the measure)** | 2711 | 74.8 | 74.7 | -0.1 | -0.8 to +0.6 |
| exact key, pooled | 2711 | 64.6 | 64.8 | +0.3 | -0.6 to +1.1 |
| home note, MTG | 1270 | 76.5 | 75.4 | -1.0 | -2.0 to -0.1 |
| home note, GiantSteps Key | 604 | 69.4 | 69.7 | +0.3 | -0.8 to +1.5 |
| home note, GTZAN | 837 | 76.2 | 77.2 | +1.0 | -0.4 to +2.4 |
| exact key, GiantSteps+ | 468 | 79.7 | 80.3 | +0.6 | -1.3 to +2.6 |
| home note, F | 4659 | 67.2 | 67.5 | +0.2 | -0.3 to +0.8 |
| exact key, F | 4659 | 64.0 | 64.3 | +0.3 | -0.3 to +0.9 |
| home note, F electronic | 1232 | 68.0 | 68.7 | +0.6 | -0.5 to +1.8 |

**Verdict by the plan: NOT SHOWN** (home note pooled, EM minus EC -0.1, interval -0.8 to +0.6).

Single models, home note pooled: the four made-group models average 74.4, the four controls 74.4 (-0.1).

## The 200 held-out made songs (not a test of Deckie): home note right, percent; in brackets, how often the answer is the family's other song's home

| songs | n | S | EC | EM |
|---|---:|---:|---:|---:|
| all | 200 | 65.0 (7.0) | 69.5 (7.0) | 79.5 (4.5) |
| home chord opens the loop | 134 | 66.4 (6.0) | 68.7 (7.5) | 79.9 (3.0) |
| home chord does not open the loop | 66 | 62.1 (9.1) | 71.2 (6.1) | 78.8 (7.6) |
| aeolian | 69 | 68.1 (11.6) | 75.4 (10.1) | 82.6 (5.8) |
| ionian | 54 | 79.6 (3.7) | 81.5 (3.7) | 77.8 (7.4) |
| dorian | 32 | 50.0 (6.2) | 59.4 (9.4) | 87.5 (3.1) |
| mixolydian | 25 | 56.0 (0.0) | 48.0 (4.0) | 68.0 (0.0) |
| phrygian | 14 | 42.9 (14.3) | 50.0 (7.1) | 71.4 (0.0) |
| harmonic | 6 | 66.7 (0.0) | 83.3 (0.0) | 83.3 (0.0) |
| bass on the chords | 144 | 58.3 (8.3) | 64.6 (7.6) | 77.8 (4.9) |
| bass on the home | 38 | 100.0 (0.0) | 97.4 (2.6) | 100.0 (0.0) |
| bass on the fifth | 18 | 44.4 (11.1) | 50.0 (11.1) | 50.0 (11.1) |
| tune rests on the home chord | 134 | 66.4 (6.0) | 69.4 (6.0) | 80.6 (3.0) |
| tune follows the chords | 66 | 62.1 (9.1) | 69.7 (9.1) | 77.3 (7.6) |

Exact key on the held-out made songs: S 64.0, EC 67.5, EM 79.0.
