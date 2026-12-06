# Deckie Desk's pages (Windows and Linux)

Plain HTML, CSS and JavaScript, no framework, no build step, nothing fetched from the network. Shown by the window in
`../desk-shell/` (D32).

- `index.html`: every screen: the first screen, the run, the finished screen, the songs, the sources panel, the
  crate menu, and the dialogs.
- `desk.js`: draws what the engine says and sends what the DJ does (`../docs/architecture/desk-protocol.md`). No
  Deckie logic and no words: the words arrive in the engine's first message, from `DeskWords` in the core, the list
  the Mac's Desk uses too. Elements with `data-w` get the word of that name.
- `run.js`: the run screen (D37): the song Desk just read on stage with its wave and what Desk found, the figures
  counted so far (music read, a tempo histogram, a wheel of keys), the crate as a wall of waves, the quiet line and
  the moments, from the engine's `run.songs`. Throttled, still while the window is hidden, and still under reduced
  motion; its colours, sizes and times are `desk.css`'s run-screen variables.
- `booth.js` and `booth.css`: the listening mode (research booth-in-desk, step 1): the Booth switch in the top bar
  for a crate with songs, an input chooser, a level, a state line and the song heard, from the engine's `booth.*`
  messages. Leaving the mode or closing the window stops the microphone; while music is read, listening waits. Its
  values are the `--booth-*` variables at the top of desk.css's `:root`. The engine records each set while it listens
  (D49): the REC chip beside the listening controls says what the recording is doing (`booth.recording`), and its menu
  pauses it, switches Record each set off or on, and opens the Sets folder (`Music/Deckie/Sets` on this computer, made
  on first use); the recording never leaves the computer, and the music files are still never copied. On Windows the
  sound is AAC (`.aac`, about 58 MB an hour) through Windows' own encoder, WAV where it is missing; on Linux, WAV.
  In a small window nothing is drawn over anything else (Dec 6, 2026): the song's row is as tall as its card, the
  picks scroll beside it, and a window too short for the head, that row and the foot scrolls the whole screen; the
  first-time notice is a box at the top of the foot, shown only while Record each set is on; the REC menu stays in
  the window and closes on Escape or a click outside. The window's `--check` measures this at six sizes
  (`../desk-shell/Sources/deckie-desk/BoothLayout.swift`).
- `quickstart.js` and `quick-start/`: the quick start (D46): the film (`deckie-desk-quick-start.mp4`, 720p, silent, about
  a minute) and its poster, shown from beside the pages (nothing fetched; the CSP allows `media-src 'self'`). A card at
  the top of the first screen offers it until the DJ hides it (the engine remembers that, `quickStart.dismiss`); the
  "⋯" menu's last item plays it any time. Where the web view cannot play it (WebKitGTK may have no H.264 decoder), it
  is said once in plain words and the card and the player show the poster and the film's four steps instead: the
  web view is asked first (`canPlayType`), the film's first bytes are loaded quietly, and the player gives up when the
  film errs or has not started within `--qs-start-wait`. The film is made in `../desk-quickstart/`.
- `desk.css`: the look of the site and the booth (`../site/site.css`'s tokens: flat dark page, rounded surfaces, one
  lavender accent), laid out as a desktop window; every value is a variable in its `:root` block.

## Words and design values (D36)

- **Words**: every word the pages show comes from one list, `DeskWords` in `../core/Sources/DeckieDesk/DeskWords.swift`
  (the Mac's Desk shows the same list), sent by the engine in its first message. Elements with `data-w` get the word of
  that name; desk.js and run.js ask for words by name with `t("name", { blank: value })`. Words built from parts are
  templates there with named blanks (`"songsCaption": "{crate}, {songs}"`); the separators between items are words
  too (`join.*`), and so are the marks desk.css draws with `content` (`glyph.*`, handed in as `--glyph-*`). The only
  words the pages hold are `PAGE_WORDS` at the top of desk.js, shown when the engine's are not there.
- **Design values**: every colour, size, space, type value, corner, shadow, opacity and time is a custom property in
  the one `:root` block at the top of `desk.css`, named by what it is for. The rules below it, and run.js's drawing,
  read them (`var(--name)`; `css()`, `num()`, `time()` in run.js); they hold none of their own.
- **To change one**: a word, in DeskWords' table (then rebuild the engine); a design value, in `desk.css`'s `:root`.
- **The rule**: the pages' scripts, index.html and desk.css's rules hold neither words nor design values. The core's
  `VariablesTests` fail when one creeps back in.

Keyboard: every action is a button; menus open with the arrow keys and close with Escape; a title or artist is fixed
in place with Enter or F2 (Escape leaves it); Ctrl+Z and Ctrl+Shift+Z (or Ctrl+Y) undo and redo. The run's progress is
a progress bar with its count read out, and the progress is said politely every tenth of the run or every minute. The wall of waves takes the focus: the arrow keys, Home and End move along its songs and say each one.

Opened in an ordinary browser the pages say they belong in Desk's window: they need the shell for the engine.
