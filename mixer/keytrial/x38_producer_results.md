# Key trial X38: results (written by kt_x38.py tables)

## Part 1: the producer's 265 tracks as a test (stated keys; no reader here trained on them)

| reader | tracks | n | exact key | its 95 % interval | home note |
|---|---|---:|---:|---|---:|
| S (published) | all | 265 | 71.3 | 65.6 to 76.4 | 78.9 |
| S (published) | electronic | 76 | 64.5 | 53.3 to 74.3 | 73.7 |
| S (published) | hip-hop | 67 | 76.1 | 64.7 to 84.7 | 79.1 |
| S (published) | other | 122 | 73.0 | 64.5 to 80.0 | 82.0 |
| EC (X34's round-1 students) | all | 265 | 72.1 | 66.4 to 77.1 | 78.9 |
| EC (X34's round-1 students) | electronic | 76 | 67.1 | 55.9 to 76.6 | 76.3 |
| EC (X34's round-1 students) | hip-hop | 67 | 74.6 | 63.1 to 83.5 | 77.6 |
| EC (X34's round-1 students) | other | 122 | 73.8 | 65.3 to 80.8 | 81.1 |
| EM (X37's made-song students) | all | 265 | 73.6 | 68.0 to 78.5 | 79.6 |
| EM (X37's made-song students) | electronic | 76 | 69.7 | 58.7 to 78.9 | 76.3 |
| EM (X37's made-song students) | hip-hop | 67 | 77.6 | 66.3 to 85.9 | 80.6 |
| EM (X37's made-song students) | other | 122 | 73.8 | 65.3 to 80.8 | 81.1 |

Labelled minor: 50.2 percent of the tracks.

## Part 2: the tracks as training (EP: the control's recipe with the tracks among its human-labelled recordings)

Leans on minor: control 0.0559, producer 0.0672; training mix 53.5 percent minor; human-labelled 1206 (265 the producer's).

| seed | control: validation exact, stopped at pass | producer: validation exact, stopped at pass |
|---|---|---|
| 400 | 69.7, 100 | 72.9, 112 |
| 1 | 71.3, 56 | 72.9, 68 |
| 2 | 71.8, 40 | 70.7, 72 |
| 3 | 72.9, 80 | 72.3, 100 |

| measure | clips | EC | EP | difference | 95 % interval |
|---|---:|---:|---:|---:|---|
| **home note, pooled (the measure)** | 2711 | 74.8 | 75.6 | +0.8 | +0.2 to +1.4 |
| exact key, pooled | 2711 | 64.6 | 65.0 | +0.4 | -0.3 to +1.2 |
| home note, MTG | 1270 | 76.5 | 76.5 | +0.0 | -0.9 to +0.8 |
| home note, GiantSteps Key | 604 | 69.4 | 70.2 | +0.8 | -0.3 to +2.2 |
| home note, GTZAN | 837 | 76.2 | 78.3 | +2.0 | +1.0 to +3.2 |
| exact key, GiantSteps+ | 468 | 79.7 | 80.1 | +0.4 | -1.1 to +1.9 |
| home note, F | 4659 | 67.2 | 67.0 | -0.2 | -0.7 to +0.3 |
| exact key, F | 4659 | 64.0 | 63.8 | -0.3 | -0.8 to +0.2 |
| home note, F electronic | 1232 | 68.0 | 68.1 | +0.1 | -0.9 to +1.1 |

**Verdict by the plan: HELPS** (home note pooled, EP minus EC +0.8, interval +0.2 to +1.4).
