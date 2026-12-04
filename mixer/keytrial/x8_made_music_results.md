# Key trial X8: teaching the mode with music made by rule

Dated Dec 4, 2026. The third idea of the view on branch `key/x5-view` (`mixer/keytrial/x5_view.md`, "Third: teach
the mode with music made by rule"): write short club-style pieces in chosen keys, add them to the training of
Deckie's key model, and see whether the model hears the mode better and whether the keys it shows become right more
often than Apple's on the same songs. **Evaluation only: nothing that ships changed. No model file was published,
and no audio, data set or trained number is in the repository.**

Terms: the *home note* is the note a song rests on (the A of A minor); the *mode* is major or minor; a *shown key*
is one the reader is at least half sure of; *twins* are two made pieces that differ only in the notes that carry the
mode.

## What was done

1. **A generator** (`kt_x8_made.py`). Pieces of 34 to 46 seconds in the manner of house, techno, disco, hip-hop and
   drum and bass: drums, a bass line, chords or stabs, and often a lead. Every pitched note is written as a step of
   a seven-note scale, so each pair is rendered twice: once in a major scale (the major scale, or with a flat
   seventh) and once in a minor one (natural, dorian, phrygian or harmonic minor). Nothing else differs between the
   twins: the same tempo, home note, parts, rhythm, sounds, levels, effects and noise. A check over 30 pairs (11,108
   notes) found no note that differs between twins other than a mode note moved by one or two semitones. The
   textures where the mode is hard are drawn often: one-chord vamps, bass with no third, power chords, rootless
   chords, borrowed chords (flat six, flat three, flat seven as major chords, the same in both twins), intros and
   breakdowns. One rule keeps the label honest: some part always plays the home chord's third. The pool: 1,200
   pairs for training (pair seeds 1000 to 2199) and 200 pairs held out (100000 to 100199), never trained on.
2. **The rules, fixed first.** `kt_x8.py`'s top was written and committed (f91f751) before any training ran and
   before any test score of this trial was looked at.
3. **Trainings.** The shipped recipe (`kt_x4.py cnn mix`) retrained with its original seed (the check), then three
   times with seeds 1 to 3 (the baseline); the made pieces added at 20 and at 40 percent of the training mix with
   seed 1, the share chosen on the validation artists only; then the chosen share with seeds 2 and 3 (the trial).
4. **Every model read as shipped**: folded to 16-bit numbers, each clip read whole, the shipped minor lean, a
   temperature fitted on the validation artists' recordings only, a key shown at probability 0.5.

<!-- tables: written by kt_x8.py report; begin -->
<!-- tables: end -->

## What can be said

(written after the tables)

## Sources and licences of every sound in the made pieces

Every sound in the made pieces is synthesised by `kt_x8_made.py` from numbers: no sample, recording, preset,
impulse response or sound font of anyone else's is used, and nothing is downloaded. So the made pieces carry no
licence of anyone else's; the code is the repository's.

| Sound | How it is made |
|---|---|
| Saw, square, pulse | band-limited oscillators (a polynomial correction at each jump), written here |
| Triangle, organ, piano-like, pluck | sums of sine harmonics with drawn weights, inharmonicity and decays |
| Detuned stack | three to six saws a few cents apart |
| FM tone | one sine bending the phase of another (two operators) |
| Sub bass | a sine an octave below the bass |
| Kick | a sine falling in pitch, with a short burst of filtered noise |
| Snare, clap | a decaying sine and band-passed noise; a clap is three noise bursts and a tail |
| Hi-hats | high-passed noise, half the time with six square tones mixed in |
| Toms and congas | sines falling slightly in pitch, at pitches drawn without regard to the key |
| Reverb | the pieces convolved with decaying, low-passed random noise (drawn per piece) |
| Echo, side-chain pump, saturation, tilt EQ, hiss, crackle | arithmetic on the mixed signal |

Filters are second-order Butterworth filters from scipy; random numbers from numpy's default generator, seeded per
pair.

The training's other sources are unchanged from the shipped recipe (letter X4, `README.md` of this folder): 711
Freesound loops (CC0 1.0 or CC BY 3.0), 373 FMAK songs (CC BY, CC0 or public domain), the Open Well-Tempered Clavier
(CC0), and 2,000 Free Music Archive clips (CC BY, CC0 or public domain) labelled by the untrained reader.

## What I could not verify

(written after the tables)

## To remake

Data as in `README.md` ("Data", "Training on data that could ship", "Research X4"), then, from this folder:

```bash
venv/bin/python kt_ship.py feats --jobs 4
```

```bash
venv/bin/python kt_x4.py feats --jobs 4
```

```bash
venv/bin/python kt_x8.py feats --jobs 4
```

```bash
venv/bin/python kt_x8_made.py make --pairs 1200 --held 200 --jobs 4
```

```bash
venv/bin/python kt_x8.py train base 0 --threads 4
```

The same for `base 1`, `base 2`, `base 3`, `made20 1`, `made40 1`; then `kt_x8.py choose`; then the chosen arm with
seeds 2 and 3; then `kt_x8.py score <arm> <seed>` for each run, `kt_x8.py check` and `kt_x8.py report`.
