# Key trial X61: results (written by kt_x61.py tables)

Dropout 0.0 against the control's 0.2; seeds 400 and 1 of each, read together. Validation exact and the pass each training stopped at: seed 400: the model without dropout 69.1, 40, the control 69.7, 100; seed 1: the model without dropout 69.1, 84, the control 71.3, 56. Leans on minor: the control 0.0559, the model without dropout 0.0559.

| clips | measure | control | without dropout | without dropout minus control |
|---|---|---:|---:|---|
| all four sets (7370) | exact key, every clip | 64.3 | 63.5 | -0.8 (-1.4 to -0.2) |
| all four sets (7370) | home note, every clip | 69.9 | 69.3 | -0.6 (-1.2 to -0.0) |
| all four sets (7370) | of the keys shown, as many as the control shows (77.0 percent) | 72.0 | 71.6 | -0.4 (-1.1 to +0.2) |
| MTG (1270) | exact key, every clip | 64.1 | 62.0 | -2.0 (-3.8 to -0.3) |
| MTG (1270) | home note, every clip | 76.5 | 75.7 | -0.8 (-2.3 to +0.7) |
| MTG (1270) | of the keys shown, as many as the control shows (74.5 percent) | 71.4 | 70.8 | -0.5 (-2.2 to +1.3) |
| GiantSteps Key (604) | exact key, every clip | 62.7 | 63.1 | +0.3 (-1.7 to +2.3) |
| GiantSteps Key (604) | home note, every clip | 69.2 | 69.0 | -0.2 (-2.0 to +1.5) |
| GiantSteps Key (604) | of the keys shown, as many as the control shows (81.0 percent) | 71.4 | 71.0 | -0.4 (-2.6 to +1.7) |
| GTZAN (837) | exact key, every clip | 68.0 | 67.3 | -0.7 (-2.5 to +1.2) |
| GTZAN (837) | home note, every clip | 76.3 | 75.6 | -0.7 (-2.5 to +1.2) |
| GTZAN (837) | of the keys shown, as many as the control shows (75.1 percent) | 76.9 | 77.9 | +1.0 (-1.0 to +2.9) |
| F (4659) | exact key, every clip | 63.9 | 63.3 | -0.6 (-1.3 to +0.1) |
| F (4659) | home note, every clip | 67.0 | 66.5 | -0.6 (-1.3 to +0.1) |
| F (4659) | of the keys shown, as many as the control shows (77.5 percent) | 71.4 | 70.5 | -0.9 (-1.7 to -0.1) |
| the club sets (MTG and GiantSteps Key) (1874) | exact key, every clip | 63.7 | 62.4 | -1.3 (-2.6 to +0.1) |
| the club sets (MTG and GiantSteps Key) (1874) | home note, every clip | 74.2 | 73.6 | -0.6 (-1.8 to +0.5) |
| the club sets (MTG and GiantSteps Key) (1874) | of the keys shown, as many as the control shows (76.6 percent) | 71.4 | 70.9 | -0.5 (-1.9 to +0.9) |

**Verdict by the plan: HARMS** (exact key, the 7370 clips, the model without dropout minus the control -0.8 (-1.4 to -0.2)).
