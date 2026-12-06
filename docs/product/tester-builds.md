# Tester builds: what each hand-out file was made from

Started Nov 29, 2026; checked against the files themselves the same day; the rebuilt files added Nov 30, 2026; the
names of the files decided the same day (D48). This page is the one record of every file a
tester can get: one row per file, so a tester's report can be tied to the code it came from, and so the programs are
not handed out from different states of the code without anyone noticing. Other pages point here rather than repeat
it. Update it every time a hand-out file is replaced.

- What testers are told: `windows-first-test.md` (whose words are the zip's READ ME), `mac-first-test.md` and
  `testflight/tester-notes.md`.
- How each file is made: Desk for Mac by `desk-app/tools/release-mac.sh` (`desk-app/README.md`, "Releasing Desk for
  Mac"); Desk for Windows by the `pc-package` check (`.github/workflows/pc-package.yml`); the iPad app as
  `testflight/README.md` says.

## The rule, and how it is kept

All three programs are built from one shared core (`core/`), so the code cannot drift apart inside one commit. What
can drift is which commit each hand-out file was built from. The rule, decided Nov 29, 2026 (D47 in
`00-decisions.md`): the two Desk files handed out together are built from the same commit; if one is rebuilt for a
fix, the other is rebuilt too, or the difference is written on this page with what it means for a tester.

Decided the same day (D47):

- **The files made before the build mark are not handed out.** Both Desk files were rebuilt from one commit,
  `b77ea45`, on Nov 29 and 30, 2026 (the first table below).
- **The Mac link is the zip,** `DeckieDesk_Mac_<commit>.zip` since D48, until a second Mac has opened the disk image.
- **`mac-first-test.md` goes out with the Mac link,** since the Mac download has no READ ME.
- **The invitation asks** which computer and which Desk build a tester has.
- **The build mark is the build's name** during the test period; version numbers stay as they are.

Since Dec 5, 2026 (D50), every hand-out also carries a **build number** a tester reads out: one small whole number in
the repository's `BUILD` file, the same in the three Desks and the iPad app built from one commit, shown as "Build 5".
**The first step of every hand-out is to raise `BUILD` by one** and commit it, before anything is built. Desk shows it
in its window's title (on the Mac, in the title bar under the crate's name) and first in the places the build mark is
shown, with the mark after it in smaller text; the iPad app at the foot of its first screen and beside the Crate tab's
Credits button. Clicking or tapping it copies "Deckie Desk for Windows, Build 5" (or Mac, Linux; "Deckie for iPad,
Build 5") for a tester's message. The mark stays, as what ties a file to its commit.

Since Nov 29, 2026, every Desk file built carries a **build mark**: the day it was built and the commit, such as
"Nov 28, 2026 (d9ccff9)", made by `tools/build-mark.sh`, which refuses a checkout with changes not committed. It is
set when the file is built, never by hand:

- Desk for Windows: in `app/build-mark.txt`, in the READ ME ("If something goes wrong"), as the last line of the
  window's More menu ("Test build of ..."), and in the engine's log. The `pc-package` check fails if any of these is
  missing or names another commit.
- Desk for Mac: in the app's Info.plist (`DeckieBuild`) and in its About box (Deckie Desk > About Deckie Desk). The
  release script checks it on the notarised app and ends by printing the mark and both files' SHA-256 for this page.

**The files' names** (D48, decided Nov 30, 2026) follow one pattern, the build mark's commit after the computer:
`DeckieDesk_Mac_<commit>.zip` (the link testers get), `DeckieDesk_Mac_<commit>.dmg` and
`DeckieDesk_Windows_<commit>.zip`, whose folder is "Deckie Desk for Windows". No date in the name. The scripts take the
commit from the mark inside the file, and the release script and the `pc-package` check each fail if a name and its
mark disagree. The pattern replaces `Deckie Desk.zip`, `Deckie Desk.dmg` and `Deckie-Desk-for-Windows-first-test.zip`.

So two Desk files go out together only when their marks name the same commit (the days may differ), which their names
now show too. The files of the
second table below were made before the mark existed: for them, the checksum is the only way to tell one from another.

Where a tester finds the mark: on a Mac, Deckie Desk menu > About Deckie Desk (`mac-first-test.md`, "If something
goes wrong"); on a PC, the READ ME's "If something goes wrong" and the bottom of the window's More menu (⋯); both are
in `testflight/tester-notes.md`, "Telling us what you found".

## The files to hand out, made Nov 29 and 30, 2026

Both Desk files are built from one commit, `b77ea45` (D47), and both carry the mark "Nov 29, 2026 (b77ea45)". Neither
has gone to a tester yet. The iPad build is the one on TestFlight (the row in the next table).

| Program | File | Built from | Made | SHA-256 |
|---|---|---|---|---|
| Deckie Desk for Mac | `Deckie Desk.zip`, 104,305,034 bytes | `b77ea45`, by its build mark (Info.plist `DeckieBuild`) | Built and signed Nov 29, 2026 by `release-mac.sh` from a checkout with nothing uncommitted; sent to Apple and notarised Nov 30, 2026 (submission 2B4289E2-3EE7-4981-B268-26929D5169FE); stapled and zipped the same day | `ed75dbcea599095ea290a15a3dc19ef0ceed1b0a26a9582b70c16aaa01d63736` |
| Deckie Desk for Mac | `Deckie Desk.dmg`, 106,334,667 bytes (not the link given out: D47) | the same app as the zip | The same run; the image is signed, the app inside is notarised | `e25d9d10db3651faffd02bf132f6d47574ce4f79b76a6818d3ad9f5f23b76c01` |
| Deckie Desk for Windows | `Deckie-Desk-for-Windows-first-test.zip`, 139,259,742 bytes | `b77ea45`, by its build mark (`app/build-mark.txt`, the READ ME) and the run's log | `pc-package` run 46316595281, Nov 29, 2026 (UTC); the zip inside the run's artifact | `82235380ca3512edbd904c3faf6969095bf3ea5727d3374580ef255e7899ee96` |

What was checked on these two files:

- *By machine.* All five checks are green on `b77ea45`. The window check (`desk-window`, run 46316595399) passed on
  its second run: on the first, one Windows test of exporting a crate file to a folder failed once
  (`anExportThatCannotBeWrittenIsAPlainRefusal`); the same code had passed it on the branch 26 minutes before, and the
  check on its eleven runs before that. Not looked into further; if it comes back it is a fault to find. For the Mac
  file, the release script checked the signature, the hardened runtime, the build mark, the stapled ticket and
  Gatekeeper's answer ("Notarized Developer ID"), and a copy of the zip's app was checked again after unzipping. No
  check builds or tests Desk for Mac's window (roadmap Risk-19).
- *By hand.* Nothing yet: neither file has been opened by a person, and the Mac's About box line ("Test build of
  Nov 29, 2026 (b77ea45)") has not been seen on screen.

**Their names.** Both were made before D48 and named by the old pattern, as the table says. They are renamed by hand
to the new one, `DeckieDesk_Mac_b77ea45.zip`, `DeckieDesk_Mac_b77ea45.dmg` and `DeckieDesk_Windows_b77ea45.zip`; their
contents and checksums do not change. Inside, they keep what they were made with: the mark "Nov 29, 2026 (b77ea45)",
and the folder inside the Windows zip is still "Deckie Desk for Windows (first test)", with the READ ME's title of
then. The first files made after D48 are named, and their Windows folder called, by the new pattern.

Against the files before: these add the naming fix of Nov 27, 2026 to the Mac file (so the two Desks no longer
differ), the build mark, the READ ME's words about the lookup buttons, and Make Crate File's own name in its greeting.

## The files before, not handed out

None of these Desk files went to a tester (D47): they are kept here as the record of what was checked. The iPad build
is on TestFlight.

| Program | File | Built from | Made | SHA-256 |
|---|---|---|---|---|
| Deckie for iPad | TestFlight, 0.1.0 (4) | the icon merge `8d1cf2c` or the docs commit after it, `00844e5` (the same app code); the archive's commit was not written down | Archived Nov 25, 2026; uploaded Nov 25, 2026 | (Apple's copy) |
| Deckie Desk for Mac | `Deckie Desk.zip` | very likely `3d01b2c`; not provable from the file (below) | Built Nov 25, 2026; sent to Apple Nov 26, 2026 and notarised; zipped Nov 27, 2026 | `1bf551c53f3668e1344ddd521b9519a94607fdbea937501d225604825d95fcb8` |
| Deckie Desk for Mac | `Deckie Desk.dmg` | the same app as the zip, byte for byte | Made and signed Nov 27, 2026; the image is signed, the app inside is notarised | `33f3d095488c8c0e004fa900c4ca29cb6f7ae35c56954a09633194b82e3e2def` |
| Deckie Desk for Windows | `Deckie-Desk-for-Windows-first-test.zip` | `d9ccff9`, proven (below) | `pc-package` run 46091431464, Nov 28, 2026 (UTC); the zip inside the run's artifact | `4e920df7af06e6c725295c90cddf66dd7373151476f8c6adfbf59afe69754e84` |

**How each was tied to its commit.**

- *Desk for Windows, proven.* The run's own log prints the zip's size and SHA-256 (the "Assemble the zip" step,
  `package-report.md`): 139,252,112 bytes and the checksum above, on commit `d9ccff9`. The run on the branch with the
  same code, a few hours earlier, made a zip with another checksum. The file itself names no commit. The artifact
  expires on Dec 28, 2026, and the run's log after GitHub's log retention; this page is then the only record.
- *Desk for Mac, very likely, not proven.* `release-mac.sh` built the app from the main checkout's working folder,
  starting 14 seconds after the merge `3d01b2c` was made there (its build log), so any change not yet committed would
  be in it unseen. Its program holds the words added on Nov 25, 2026 (the drive taken out part-way) and not the one
  added in `d9ccff9`, which fits `3d01b2c` and nothing later. Its version is 0.1 (1), as every Desk for Mac build so
  far has been. The app in the zip and the one in the disk image are the same files; Gatekeeper accepts it as
  "Notarized Developer ID" and its stapled ticket validates (checked Nov 29, 2026 on a copy).
- *iPad.* Apple holds the build; version 0.1.0, build 4.

## Where the files before differ

**Desk for Mac is one merge behind Desk for Windows.** `d9ccff9` adds the naming fix of Nov 27, 2026 (72 lines in six
files of the core): a Windows drive with no label is named "Drive E"; every new source's name is made safe for its
songs' paths (a slash, a backslash, a colon as the second character, an empty name or dots only); a run whose name
would still break stops before it reads anything. On a Mac this touches only those unusual names: a folder or drive
named "A:B" (Finder shows it as "A/B"), or a music CD whose title has a slash in it. The one case seen to fail is the
colon, where the songs are read and then all refused, as the Windows build did with an unlabelled stick; the others
were not tried on the Mac file. Everything else in the two Desk files is the same code.

**The iPad build is older than both Desk files.** Since it was made, the crate file changed by addition only: two
new reasons a file was not read (`source_gone`, `folder_gone`) in the crate's import log, which a reader that does
not know a reason treats as any other. A crate file written by either Desk file above has not yet been opened in
build 4 by hand.

**Neither Desk file in hand tells a tester which build it is.** Desk for Mac reads 0.1 (1); the Windows folder
carries no build mark. The files made from now on carry one (above).

## What was checked, and how

| | Machine checks | By hand |
|---|---|---|
| Desk for Mac, the file in hand | The five GitHub checks were green on `3d01b2c`, but none of them builds or tests Desk for Mac's window (no check does; roadmap Risk-19): they test the shared core on Windows and Linux, the Windows window, the Windows package and the privacy check. The release script checked the signature, the hardened runtime, the ticket and Gatekeeper's answer, and made the image | Not yet opened on a second Mac; the window not yet used by a person in this build. The Mac hand tests of Nov 25, 2026 were on an earlier build (`00844e5`) |
| Desk for Windows, the file in hand (`d9ccff9`) | All five checks green on `d9ccff9` | Windows 11 in a virtual machine on Nov 29, 2026, reported in that day's session (not yet in the test notes): an unlabelled stick is listed as "Drive E" and its whole-drive read puts songs in |
| Desk for Windows, the build before (`3d01b2c`, run 45739106972) | All five checks green | Nov 27, 2026, the same machine: one folder of a stick, 8 of 8 in; tags of M4A files read; "Key from" in plain words; a stick taken out mid-read stops the run plainly with the unread songs counted (10 not read, 2 kept); the whole-drive read of an unlabelled stick failed, which `d9ccff9` fixes |

Not yet tried by hand on any build: two sticks with one name; a labelled stick read whole on Windows; a stick put
back in after being taken out; a real DJ-program stick (rekordbox, Engine DJ, Serato); a crate file from either Desk
opened in iPad build 4.

## Known small faults, in the files to hand out too

Seen in the hand tests of Nov 25, 2026 (a Mac build from before these, `00844e5`) and Nov 27, 2026, and not fixed in
any commit since:

- When the stick is taken out while one of its folders is being read, the words say the folder was moved or removed,
  not that the drive was taken out.
- The stopped screen's "songs a minute" counts the songs that were not read.
- A run stopped after many refusals shows a box of raw check messages.
- Early in a read, "time left" is far too low (about 2 minutes at 2 songs of 42).
- Boxes do not close on a click outside them, on the Mac or on Windows (Escape closes the Windows one).
- Plugging a stick back in does nothing by itself; adding it again reads only the songs not yet read.
- On the Mac, the text-size button is read out by VoiceOver as "Insert Text", and the line "Your music never leaves
  this Mac." on the first screen is very low in contrast.
- On Windows, the "Look up via MusicBrainz" buttons show, and say looking up is not built for this computer yet.
