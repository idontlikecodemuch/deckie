
<!-- validation: written by kt_x27.py validation; begin -->

### The validation recordings: the home note right, each recording read at 12 pitch positions

188 recordings by artists the shipped model did not learn from. The temperature fitted for M0 by the shipped recipe here is 1.352; the shipped reader's is 1.352.

| Rule | Home note right, percent | Less M0, points (interval) | Temperature fitted | |
|---|---:|---:|---:|---|
| M0, the plain mean (as shipped) | 78.9 | 0.0 (0.0 to 0.0) | 1.352 | **the chosen rule at no extra cost** |
| M1, mean of probabilities | 76.7 | -2.2 (-3.8 to -0.8) | 1.183 |  |
| M2, weighed by sureness | 78.5 | -0.5 (-0.9 to 0.0) | 1.398 |  |
| M3-25, surest three quarters | 78.2 | -0.7 (-1.5 to 0.0) | 1.446 |  |
| M3-50, surest half | 77.1 | -1.8 (-3.2 to -0.5) | 1.546 |  |
| M3-75, surest quarter | 75.9 | -3.1 (-5.1 to -1.2) | 1.768 |  |
| M4-25, most pitched three quarters | 78.3 | -0.6 (-1.6 to +0.3) | 1.352 |  |
| M4-50, most pitched half | 76.9 | -2.0 (-4.2 to -0.2) | 1.352 |  |
| M5, a vote of moments | 77.4 | -1.6 (-3.2 to -0.1) | 1.265 |  |
| M6-4, 4 stretches agree | 77.5 | -1.5 (-3.1 to 0.0) | 1.446 |  |
| M6-8, 8 stretches agree | 78.1 | -0.8 (-2.0 to +0.3) | 1.446 |  |
| M7-90, smoothing in order, stays 0.9 | 77.0 | -1.9 (-3.5 to -0.5) | 2.644 |  |
| M7-99, smoothing in order, stays 0.99 | 76.9 | -2.1 (-3.9 to -0.4) | 3.233 |  |
| M8, the median | 78.8 | -0.2 (-1.2 to +0.8) | 1.398 |  |
| S3, three pitch positions | 80.4 | +1.4 (+0.4 to +2.4) | 1.308 |  |
| S12, twelve pitch positions | 81.9 | +3.0 (+1.0 to +5.1) | 1.308 | **the chosen rule** |

Chosen before any test clip was scored: **S12, twelve pitch positions**; at no extra cost: **M0, the plain mean (as shipped)**.


<!-- validation: end -->
