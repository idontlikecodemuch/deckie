# Key trial X51: results (written by kt_x51.py tables)

| group | seed | human-labelled | teacher-labelled | validation exact | stopped at pass |
|---|---|---:|---:|---:|---:|
| control | 400 | 941 | 6862 | 69.7 | 100 |
| control | 1 | 941 | 6862 | 71.3 | 56 |
| HH (half the human-labelled) | 400 | 470 | 6862 | 70.2 | 56 |
| HH (half the human-labelled) | 1 | 470 | 6862 | 69.1 | 52 |
| HT (half the teacher-labelled) | 400 | 941 | 3431 | 69.1 | 84 |
| HT (half the teacher-labelled) | 1 | 941 | 3431 | 72.3 | 56 |

## Exact key, every clip, percent right

| clips | n | EC2 | HH | EC2 minus HH | interval | HT | EC2 minus HT | interval |
|---|---:|---:|---:|---:|---|---:|---:|---|
| MTG, GiantSteps Key, GTZAN and F (the measure) | 7370 | 64.3 | 63.7 | +0.6 | +0.0 to +1.2 | 64.0 | +0.2 | -0.3 to +0.8 |
| club tracks, MTG and GiantSteps Key | 1874 | 63.7 | 62.5 | +1.2 | -0.1 to +2.5 | 62.4 | +1.2 | +0.1 to +2.3 |
| MTG | 1270 | 64.1 | 61.6 | +2.5 | +0.9 to +4.1 | 61.9 | +2.2 | +0.7 to +3.7 |
| GiantSteps Key | 604 | 62.7 | 64.4 | -1.7 | -3.8 to +0.5 | 63.6 | -0.8 | -2.5 to +0.8 |
| GiantSteps+ (checked labels) | 468 | 79.7 | 80.8 | -1.1 | -3.6 to +1.3 | 79.3 | +0.4 | -1.7 to +2.6 |
| GTZAN | 837 | 68.0 | 66.4 | +1.6 | -0.4 to +3.3 | 67.4 | +0.6 | -1.2 to +2.4 |
| F electronic | 1232 | 65.5 | 65.5 | +0.0 | -1.4 to +1.4 | 64.9 | +0.6 | -0.6 to +2.0 |
| the rest of F | 3427 | 63.3 | 63.1 | +0.2 | -0.6 to +1.1 | 63.8 | -0.5 | -1.2 to +0.2 |

## Home note, every clip, percent right

| clips | n | EC2 | HH | EC2 minus HH | interval | HT | EC2 minus HT | interval |
|---|---:|---:|---:|---:|---|---:|---:|---|
| MTG, GiantSteps Key, GTZAN and F (the measure) | 7370 | 69.9 | 69.7 | +0.2 | -0.4 to +0.7 | 69.9 | +0.0 | -0.5 to +0.5 |
| club tracks, MTG and GiantSteps Key | 1874 | 74.2 | 73.8 | +0.4 | -0.6 to +1.4 | 73.6 | +0.5 | -0.4 to +1.4 |
| MTG | 1270 | 76.5 | 75.2 | +1.3 | +0.1 to +2.6 | 75.6 | +0.9 | -0.2 to +2.0 |
| GiantSteps Key | 604 | 69.2 | 70.9 | -1.7 | -3.6 to +0.2 | 69.5 | -0.3 | -1.8 to +1.2 |
| GiantSteps+ (checked labels) | 468 | 83.3 | 84.8 | -1.5 | -3.8 to +0.6 | 82.9 | +0.4 | -1.3 to +2.1 |
| GTZAN | 837 | 76.3 | 76.1 | +0.2 | -1.6 to +1.9 | 75.9 | +0.5 | -1.2 to +2.0 |
| F electronic | 1232 | 67.9 | 67.9 | -0.1 | -1.5 to +1.3 | 67.5 | +0.3 | -0.9 to +1.6 |
| the rest of F | 3427 | 66.7 | 66.6 | +0.1 | -0.7 to +1.0 | 67.2 | -0.5 | -1.2 to +0.1 |

**Verdict by the plan, HH (half the human-labelled): NOT SHOWN** (exact key on the 7,370 clips, EC2 minus the cut group +0.6, interval +0.0 to +1.2).

**Verdict by the plan, HT (half the teacher-labelled): NOT SHOWN** (exact key on the 7,370 clips, EC2 minus the cut group +0.2, interval -0.3 to +0.8).

