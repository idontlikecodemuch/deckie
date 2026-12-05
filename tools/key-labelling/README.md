# Key labelling page

A page for a person to name the key of songs by ear, one song at a time, on one computer. It is plain HTML and
JavaScript with no libraries and no network calls beyond its own server, which is `serve.py` (Python 3, standard
library only, listening on 127.0.0.1 only). The plan it serves is `docs/research/x20-labelling-plan.md`; the lists
and the comparison are made by `mixer/keytrial/kt_x20.py`.

## What the labeller needs

- A computer with Python 3 and a current browser (Chrome, Safari, Firefox or Edge), and good headphones.
- A folder of songs (MP3) and a list of them: a CSV with the columns `id,file` (`kt_x20.py fetch` writes both).
  Any other column in the list is ignored, so no reader's guess can reach the page.

## Run it

```bash
python3 serve.py --audio /path/to/songs --list /path/to/list.csv --labeller A --out /path/to/answers
```

Then open `http://127.0.0.1:8765/`. Use a short name or a letter for `--labeller`; the answers go to
`labels-<name>.csv` in the `--out` folder. To stop, close the page and press Ctrl-C. To carry on later, run the same
command: the page opens at the first song without an answer.

## What the page does

- **One song at a time**, called "Song 12 of 300"; no file name, title or artist is shown.
- **Playing**: Play or pause, Start, Middle, back or forward five seconds, and "Loop from here", which repeats the
  next 4, 8 or 15 seconds (8 seconds is about four bars of club music). Two position bars: the whole song, and a close-up of
  20 seconds that moves slowly and can be clicked or dragged to place the playhead exactly. A music volume control.
  Keys: Space, S, M, L, the left and right arrows, and Enter to save.
- **Checking by ear**: a one-octave keyboard. Clicking a note sounds it; "Major chord" and "Minor chord" sound that
  chord on the chosen note with its home note an octave below; "Hold the note" keeps the note sounding under the music
  until pressed again (clicking another note retunes it). Octave and volume can be set. Nothing here is saved.
- **The answer**:
  - *One key*: the home note and major or minor.
  - *The key changes*: the first key and the key it changes to.
  - *Another mode*: the home note, its third (major, minor, none heard, or both as in blues) and, if known, the mode's name.
  - *Cannot tell*: why (no pitched notes, too ambiguous, a sound problem, other).
  - How sure: sure, fairly sure, or a guess. Optional: the style heard and a short note.
- **Time**: each answer carries the seconds from opening the song to saving it, and the seconds of music played.
- **Saving**: every answer is written to the CSV the moment "Save and next" is pressed (one line appended; the file
  is flushed to disk). "Previous" goes back; saving again adds a new line, and the last line for a song is its answer.
  "Later" moves a song to the end of the list without saving.

The CSV's columns: `labeller, id, answer, home, mode, third, mode_name, home2, mode2, reason, confidence,
style_heard, note, seconds, listened_seconds, saved_at`. `answer` is `key`, `changes`, `other-mode` or `cannot-tell`;
`home` and `home2` are written C, C#, D, D#, E, F, F#, G, G#, A, A#, B (sharps for every black key).

## Comparing two labellers

Each labeller works alone on the same list (in their own order: `kt_x20.py fetch --seed` shuffles it). Then:

```bash
python3 mixer/keytrial/kt_x20.py compare labels-A.csv labels-B.csv --checks /path/to/data/x20_check.tsv --out agreed.csv
```

It prints, for the songs both labelled (check songs left out):

- the share where both gave the same kind of answer;
- the home note: agreement where both named one;
- the mode: agreement where the home notes agree;
- both at once, where both named a plain key, and how the disagreeing keys relate (same home note and other mode,
  relative major and minor, a fifth apart, other);
- with `--checks`, each labeller's score on the check songs (songs whose key is already known, mixed into the list).

It writes `agreed.csv` (the songs where the two agree: a plain key, the same other mode, both "key changes" or both
"cannot tell"; with the lower of the two confidences) and `agreed_third_listener.csv`, the songs where they do not,
as a list the page can open for a third person. What happens to those is in the plan, section 3.

## Checked on Dec 5, 2026

See the plan's appendix B for what was tested in a browser.
