# Key trial X58: results (written by kt_x58.py tables)

F songs Apple gave a key: 3974; half A (heard, no person's label read) 2161, half B (the test) 1813, no artist in both. On half A Apple's key is the person's label on 67.2 percent and the control's on 64.9 (counted after training, for the record). Leans on minor: EC 0.0559, AP 0.1352, SF 0.1151.

| seed | control: validation exact, stopped at pass | AP | SF |
|---|---|---|---|
| 400 | 69.7, 100 | 71.8, 104 | 71.8, 48 |
| 1 | 71.3, 56 | 70.2, 84 | 70.7, 120 |

## Half B of F, by the people's labels

| songs | measure | control | AP | SF | Apple | AP minus control | SF minus control | AP minus SF |
|---|---|---:|---:|---:|---:|---|---|---|
| all of half B (1813) | exact key, every song | 62.5 | 63.5 | 63.4 | 66.6 | +1.0 (+0.1 to +2.0) | +0.9 (-0.1 to +1.9) | +0.1 (-0.7 to +0.9) |
| all of half B (1813) | home note, every song | 65.8 | 66.9 | 66.5 | 69.4 | +1.0 (+0.1 to +2.0) | +0.7 (-0.2 to +1.7) | +0.3 (-0.5 to +1.2) |
| all of half B (1813) | of the keys shown, as many as the control shows (76.7 percent) | 70.3 | 71.3 | 69.9 | 73.6 on the control's | +1.0 (+0.0 to +2.0) | -0.4 (-1.4 to +0.7) | |
| electronic (504) | exact key, every song | 66.1 | 67.5 | 68.1 | 71.2 | +1.4 (-0.6 to +3.4) | +2.0 (+0.0 to +4.2) | -0.6 (-2.2 to +1.2) |
| electronic (504) | home note, every song | 68.3 | 69.8 | 70.2 | 73.0 | +1.6 (-0.4 to +3.6) | +2.0 (+0.0 to +4.2) | -0.4 (-2.2 to +1.4) |
| electronic (504) | of the keys shown, as many as the control shows (80.2 percent) | 72.5 | 73.8 | 73.3 | 76.7 on the control's | +1.2 (-0.7 to +3.2) | +0.7 (-1.1 to +2.7) | |
| the rest (1309) | exact key, every song | 61.1 | 62.0 | 61.7 | 64.9 | +0.9 (-0.2 to +2.0) | +0.5 (-0.5 to +1.6) | +0.4 (-0.6 to +1.3) |
| the rest (1309) | home note, every song | 64.9 | 65.7 | 65.1 | 68.0 | +0.8 (-0.2 to +1.9) | +0.2 (-0.8 to +1.3) | +0.6 (-0.3 to +1.5) |
| the rest (1309) | of the keys shown, as many as the control shows (75.4 percent) | 69.4 | 70.2 | 68.8 | 72.3 on the control's | +0.8 (-0.4 to +2.0) | -0.6 (-1.9 to +0.7) | |
| all of half B | the reader's key is Apple's | 77.2 | 79.0 | 77.2 | | | | |

## Sets no arm heard: exact keys by the first labels, each reader as read

| set | n | control | AP | SF | AP minus control | SF minus control |
|---|---:|---:|---:|---:|---|---|
| MTG | 1270 | 64.1 | 63.8 | 63.1 | -0.3 (-1.7 to +0.9) | -0.9 (-2.3 to +0.4) |
| GiantSteps Key | 604 | 62.7 | 64.7 | 64.2 | +2.0 (+0.5 to +3.5) | +1.5 (-0.2 to +3.1) |
| GTZAN | 837 | 68.0 | 69.3 | 67.3 | +1.3 (-0.2 to +2.9) | -0.7 (-2.3 to +0.8) |

**Verdict by the plan: HELPS** (half B, exact key, every song, AP minus the control +1.0, interval +0.1 to +2.0).
