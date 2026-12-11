# Key trial X49: results (written by kt_x49.py tables)

| reader | seed | validation exact | stopped at pass |
|---|---|---:|---:|
| EL (bass only) | 400 | 40.4 | 68 |
| EL (bass only) | 1 | 42.0 | 92 |
| EH (nothing under 403 Hz) | 400 | 59.6 | 56 |
| EH (nothing under 403 Hz) | 1 | 59.0 | 84 |

## Each reader alone

| clips | n | reader | home note right | exact key right | of EC's wrong home notes: also wrong | names the same wrong note | of EC's right home notes: right | EC or it right (home note) |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| club tracks, MTG and GiantSteps Key (the measure) | 1874 | EC | 74.2 | 63.1 | | | | |
| club tracks, MTG and GiantSteps Key (the measure) | 1874 | EC2 (the control's seeds 400 and 1) | 74.2 | 63.7 | 96.5 | 93.8 | 98.8 | 75.1 |
| club tracks, MTG and GiantSteps Key (the measure) | 1874 | EL (bass only) | 64.7 | 53.3 | 80.2 | 48.6 | 80.4 | 79.3 |
| club tracks, MTG and GiantSteps Key (the measure) | 1874 | EH (nothing under 403 Hz) | 65.8 | 57.7 | 86.6 | 64.7 | 84.1 | 77.6 |
| MTG | 1270 | EC | 76.5 | 63.3 | | | | |
| MTG | 1270 | EC2 (the control's seeds 400 and 1) | 76.5 | 64.1 | 95.3 | 92.6 | 98.7 | 77.6 |
| MTG | 1270 | EL (bass only) | 65.4 | 51.6 | 77.9 | 44.5 | 78.7 | 81.7 |
| MTG | 1270 | EH (nothing under 403 Hz) | 66.6 | 56.7 | 86.0 | 61.9 | 82.8 | 79.8 |
| GiantSteps Key | 604 | EC | 69.4 | 62.7 | | | | |
| GiantSteps Key | 604 | EC2 (the control's seeds 400 and 1) | 69.2 | 62.7 | 98.4 | 95.7 | 99.0 | 69.9 |
| GiantSteps Key | 604 | EL (bass only) | 63.4 | 56.8 | 83.8 | 55.1 | 84.2 | 74.3 |
| GiantSteps Key | 604 | EH (nothing under 403 Hz) | 64.2 | 59.8 | 87.6 | 69.2 | 87.1 | 73.2 |
| GiantSteps+ (checked labels) | 468 | EC | 83.3 | 79.7 | | | | |
| GiantSteps+ (checked labels) | 468 | EC2 (the control's seeds 400 and 1) | 83.3 | 79.7 | 96.2 | 93.6 | 99.2 | 84.0 |
| GiantSteps+ (checked labels) | 468 | EL (bass only) | 76.5 | 70.5 | 69.2 | 38.5 | 85.6 | 88.5 |
| GiantSteps+ (checked labels) | 468 | EH (nothing under 403 Hz) | 77.6 | 75.2 | 76.9 | 59.0 | 88.5 | 87.2 |
| GTZAN | 837 | EC | 76.2 | 67.9 | | | | |
| GTZAN | 837 | EC2 (the control's seeds 400 and 1) | 76.3 | 68.0 | 94.5 | 90.5 | 98.4 | 77.5 |
| GTZAN | 837 | EL (bass only) | 64.2 | 54.5 | 75.4 | 47.7 | 76.5 | 82.1 |
| GTZAN | 837 | EH (nothing under 403 Hz) | 68.8 | 60.7 | 78.9 | 54.8 | 83.7 | 81.2 |

## EC with EL

The power w, by exact key on the 188 validation recordings: 0: 71.3, 0.25: 70.7, 0.5: 72.9, 1: 72.3, 1.5: 69.7, 2: 69.7, 3: 62.8. Chosen: **0.5**.

| clips | n | EC shows | EC right on them | joined, as many keys, right | joined minus EC | interval | every clip, exact: EC | joined | minus EC | interval | every clip, home: EC | joined | minus EC | interval |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|---:|---:|---|
| club tracks, MTG and GiantSteps Key (the measure) | 1874 | 76.8 | 72.2 | 73.2 | +1.0 | -0.2 to +2.3 | 63.1 | 64.7 | +1.5 | +0.4 to +2.6 | 74.2 | 74.0 | -0.2 | -1.1 to +0.7 |
| MTG | 1270 | 74.7 | 72.2 | 73.4 | +1.3 | -0.4 to +2.9 | 63.3 | 64.8 | +1.5 | +0.2 to +2.9 | 76.5 | 76.1 | -0.3 | -1.5 to +0.9 |
| GiantSteps Key | 604 | 81.3 | 72.1 | 72.7 | +0.6 | -1.2 to +2.5 | 62.7 | 64.4 | +1.7 | -0.2 to +3.5 | 69.4 | 69.5 | +0.2 | -1.3 to +1.7 |
| GiantSteps+ (checked labels) | 468 | 85.9 | 88.6 | 89.1 | +0.5 | -1.5 to +2.5 | 79.7 | 80.8 | +1.1 | -1.1 to +3.2 | 83.3 | 84.0 | +0.6 | -1.1 to +2.6 |
| GTZAN | 837 | 76.3 | 77.6 | 77.8 | +0.2 | -1.5 to +1.8 | 67.9 | 68.6 | +0.7 | -1.1 to +2.5 | 76.2 | 76.2 | +0.0 | -1.6 to +1.6 |

**Verdict by the plan, EC with EL: NOT SHOWN** (club tracks, of the keys shown the percent right, joined minus EC +1.0, interval -0.2 to +2.3).

## EC with EH

The power w, by exact key on the 188 validation recordings: 0: 71.3, 0.25: 69.7, 0.5: 69.7, 1: 68.6, 1.5: 66.0, 2: 64.4, 3: 63.8. Chosen: **0**.

| clips | n | EC shows | EC right on them | joined, as many keys, right | joined minus EC | interval | every clip, exact: EC | joined | minus EC | interval | every clip, home: EC | joined | minus EC | interval |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---|---:|---:|---:|---|
| club tracks, MTG and GiantSteps Key (the measure) | 1874 | 76.8 | 72.2 | 72.2 | +0.0 | +0.0 to +0.0 | 63.1 | 63.1 | +0.0 | +0.0 to +0.0 | 74.2 | 74.2 | +0.0 | +0.0 to +0.0 |
| MTG | 1270 | 74.7 | 72.2 | 72.2 | +0.0 | +0.0 to +0.0 | 63.3 | 63.3 | +0.0 | +0.0 to +0.0 | 76.5 | 76.5 | +0.0 | +0.0 to +0.0 |
| GiantSteps Key | 604 | 81.3 | 72.1 | 72.1 | +0.0 | +0.0 to +0.0 | 62.7 | 62.7 | +0.0 | +0.0 to +0.0 | 69.4 | 69.4 | +0.0 | +0.0 to +0.0 |
| GiantSteps+ (checked labels) | 468 | 85.9 | 88.6 | 88.6 | +0.0 | +0.0 to +0.0 | 79.7 | 79.7 | +0.0 | +0.0 to +0.0 | 83.3 | 83.3 | +0.0 | +0.0 to +0.0 |
| GTZAN | 837 | 76.3 | 77.6 | 77.6 | +0.0 | +0.0 to +0.0 | 67.9 | 67.9 | +0.0 | +0.0 to +0.0 | 76.2 | 76.2 | +0.0 | +0.0 to +0.0 |

**Verdict by the plan, EC with EH: NOT SHOWN** (club tracks, of the keys shown the percent right, joined minus EC +0.0, interval +0.0 to +0.0).

## Added after the plan and after the look: agreement on the home note as the rule for showing a key

The look showed EC's home note right far more often where the loudest low note is the same note. As in X45: EC's key is shown (the shipped rule) only where the second reader names the same home note; against EC alone showing as many keys, its surest. A lead, not a verdict.

| clips | second reader | EC shows | of them right | the gate shows | of them right | EC alone, as many keys, right | gate minus that | interval |
|---|---|---:|---:|---:|---:|---:|---:|---|
| club tracks, MTG and GiantSteps Key (the measure) | EL (bass only) | 76.8 | 72.2 | 60.8 | 75.7 | 76.9 | -1.2 | -3.0 to +0.5 |
| club tracks, MTG and GiantSteps Key (the measure) | EH (nothing under 403 Hz) | 76.8 | 72.2 | 67.0 | 72.9 | 75.5 | -2.5 | -3.9 to -1.3 |
| club tracks, MTG and GiantSteps Key (the measure) | the loudest low note (the look) | 76.8 | 72.2 | 37.4 | 77.1 | 83.3 | -6.1 | -9.5 to -2.9 |
| MTG | EL (bass only) | 74.7 | 72.2 | 58.0 | 76.1 | 77.2 | -1.1 | -3.4 to +1.2 |
| MTG | EH (nothing under 403 Hz) | 74.7 | 72.2 | 64.5 | 72.9 | 75.1 | -2.2 | -3.9 to -0.5 |
| MTG | the loudest low note (the look) | 74.7 | 72.2 | 37.6 | 75.9 | 82.8 | -6.9 | -10.9 to -3.0 |
| GiantSteps Key | EL (bass only) | 81.3 | 72.1 | 66.9 | 75.0 | 76.7 | -1.7 | -4.4 to +0.9 |
| GiantSteps Key | EH (nothing under 403 Hz) | 81.3 | 72.1 | 72.2 | 72.9 | 75.9 | -3.0 | -5.1 to -0.9 |
| GiantSteps Key | the loudest low note (the look) | 81.3 | 72.1 | 36.8 | 79.7 | 82.9 | -3.2 | -9.3 to +2.9 |

## The surest 70 percent of clips, percent right

| clips | n | EC | EC2 (the control's seeds 400 and 1) | EL (bass only) | EH (nothing under 403 Hz) | EC with EL | EC with EH |
|---|---:|---:|---:|---:|---:|---:|---:|
| club tracks, MTG and GiantSteps Key (the measure) | 1874 | 74.3 | 74.0 | 60.8 | 67.8 | 75.0 | 74.3 |
| MTG | 1270 | 73.5 | 73.0 | 59.5 | 67.9 | 74.0 | 73.5 |
| GiantSteps Key | 604 | 76.8 | 75.4 | 64.5 | 68.7 | 76.1 | 76.8 |
| GiantSteps+ (checked labels) | 468 | 94.2 | 93.9 | 80.1 | 88.1 | 95.4 | 94.2 |
| GTZAN | 837 | 78.8 | 78.6 | 64.8 | 72.0 | 79.3 | 78.8 |
