# Key trial X23: the song's moments read in order

Dec 5, 2026. Evaluation only: no audio, data set or trained number is committed, and no model file is published. The
design, the one candidate (O1), the measures and the rules were fixed at the top of `kt_x23.py` and committed
(`c56be5c`) before any model was trained or any test score was looked at.

## What was built, and why

**What one unit of the shipped model sees.** Measured on the model (`python kt_x23.py reach`: one input frame is
changed and the outputs that move are found): one unit at the end of the convolutions sees 70 frames, **14 seconds**,
and there is one unit every 8 frames, 1.6 seconds. The model scores each 14-second window on its own and averages the
windows' scores over the song. The mean is the same in any order, so nothing longer than 14 seconds, such as which
chord an eight- or sixteen-bar phrase returns to, can count except as how often each window's answer comes up.

**The change.** One layer between the per-moment features and the answer: a gated recurrent unit (GRU) with 24 numbers
of memory reads the 48 numbers of each 1.6-second step forward through the song, a second reads them backward, and the
two give 48 numbers per step. They are added to the step's own 48 numbers; the shipped 1x1 layer turns the sum into 24
scores, averaged over the song as before. Everything else is the shipped recipe (`kt_x4.py cnn mix`), threshold 0.5.

- *Recurrent, not attention.* Attention with no sense of position treats the song as a set, the same in any order;
  giving it positions means choosing a scale of distance tied to a length, and the model is taught on 30-second
  snippets and read on two-minute stretches. A recurrent layer reads order by construction, runs at any length with
  the same numbers and costs the same per step.
- *Both directions,* because a chord is heard as home by what leads to it and by what follows it.
- *Added to the step's own numbers,* so the shipped evidence stays and the layer can only add to it.

**A long song.** As shipped, a song is read in stretches of 600 frames (two minutes) and the stretches' scores are
averaged by length. Each stretch is read as one sequence of up to 75 steps, the memory starting empty at the stretch's
start in each direction: order counts inside a stretch, not across stretches. Every test clip is two minutes or
shorter, so each is one stretch. The model is taught on 30-second snippets (18 steps).

**Size and time** (`python kt_x23.py cost`):

| | Shipped | In order | Added |
|---|---:|---:|---:|
| Numbers in the file | 235,598 | 246,254 | 10,656 (+4.5 percent) |
| Bytes as 16-bit numbers | 471,196 | 492,508 | 21,312 |
| Multiply-adds, one two-minute stretch | 557.5 million | 558.3 million | 0.78 million (+0.14 percent) |
| CPU time, one two-minute stretch, one thread (PyTorch, read from the 16-bit numbers) | 35.7 ms | 43.6 ms | 7.9 ms |

The extra time in PyTorch is mostly the GRU's per-step overhead; the arithmetic it adds is a seventh of a percent. Its
steps must run one after another, but each is one 72 x 48 and one 72 x 24 matrix-times-vector per direction, a
logistic and a tanh: about forty lines of plain Swift, not written in this trial. Read from the 16-bit numbers, the
model's scores match PyTorch's to within 1e-4 (rounding).

<!-- tables: written by kt_x23.py tables; begin -->
<!-- tables: end -->
