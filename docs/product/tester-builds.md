# Tester builds: what each hand-out file was made from

Started Nov 29, 2026. One row per file a tester can get, so a tester's report can be tied to the code it came from,
and so the three programs are not handed out from different states of the code without anyone noticing. Update this
page every time a hand-out file is replaced. The tester pages are `mac-first-test.md`, `windows-first-test.md` and
`testflight/tester-notes.md`; how each file is made is in `desk-app/README.md` ("Releasing Desk for Mac"), the
`pc-package` check, and `testflight/README.md`.

All three programs are built from one shared core (`core/`), so the code itself cannot drift apart. What can drift
is which commit each hand-out file was built from. The rule from Nov 29, 2026: the two Desk files handed out together
are built from the same commit; if one is rebuilt for a fix, the other is rebuilt too, or the difference is written
here with what it means for a tester.

## The files in hand on Nov 29, 2026

None of the Desk files has gone to a tester yet. The iPad build is on TestFlight.

| Program | File | Built from | Made | SHA-256 |
|---|---|---|---|---|
| Deckie for iPad | TestFlight, 0.1.0 (4) | the icon branch merged as `8d1cf2c` (the exact commit of the archive was not written down) | Uploaded Nov 25, 2026 | (Apple's copy) |
| Deckie Desk for Mac | `Deckie Desk.zip` | `3d01b2c` | `release-mac.sh`, notarised Nov 26, 2026 | `1bf551c53f3668e1344ddd521b9519a94607fdbea937501d225604825d95fcb8` |
| Deckie Desk for Mac | `Deckie Desk.dmg` | `3d01b2c` | the same run; the image is signed, the app inside is notarised | `33f3d095488c8c0e004fa900c4ca29cb6f7ae35c56954a09633194b82e3e2def` |
| Deckie Desk for Windows | `Deckie-Desk-for-Windows-first-test.zip` | `d9ccff9` | `pc-package` run 46091431464, Nov 28, 2026 | `4e920df7af06e6c725295c90cddf66dd7373151476f8c6adfbf59afe69754e84` |

## Where they differ

**Desk for Mac is one merge behind Desk for Windows.** `d9ccff9` adds the naming fix of Nov 27, 2026 (72 lines in
six files of the core): a Windows drive with no label is named "Drive E"; a new source's name is made safe for its
songs' paths; a run whose name would still break stops before it reads anything. On a Mac this matters only for a
folder or drive whose name has a colon as its second character (a folder Finder shows as "A/B"): the Mac file in hand
would analyse its songs and then refuse them, as the Windows build did for an unlabelled stick. Everything else in
the two Desk files is the same code.

**The iPad build is older than both Desk files.** Since it was made, the crate file changed by addition only: two
new reasons a file was not read (`source_gone`, `folder_gone`), which a reader that does not know them shows as it
shows any other. A crate file written by either Desk file above has not yet been opened in build 4 by hand.

**Neither Desk file tells a tester which build it is.** Desk for Mac reads 0.1 (1); the Windows folder carries no
build mark. Until Desk shows its build, the file's checksum in the table above is the only way to tell.

## What was checked, and how

| | Machine checks | By hand |
|---|---|---|
| Desk for Mac, `3d01b2c` | All five checks green on `3d01b2c`; signature, hardened runtime, notarisation ticket and Gatekeeper's answer checked by the release script; the image opened as a download on the build Mac | Not yet opened on a second Mac; the window not yet used by a person in this build |
| Desk for Windows, `d9ccff9` | All five checks green on `d9ccff9` (core on Windows and Linux, the window, the package, the privacy check) | Windows 11 in a virtual machine, Nov 29, 2026: an unlabelled stick is listed as "Drive E" and its whole-drive read puts songs in (17 of 66 in, none refused, when first reported; the run was left to finish) |
| Desk for Windows, the build before (`3d01b2c`) | All five checks green | Nov 27, 2026, the same machine: one folder of a stick, 8 of 8 in; tags of M4A files read; "Key from" in plain words; a stick taken out mid-read stops the run plainly with the unread songs counted (10 not read, 2 kept); the whole-drive read of an unlabelled stick failed, which `d9ccff9` fixes |

Not yet tried by hand on any build: two sticks with one name; a labelled stick read whole on Windows; a stick put
back in after being taken out; a real DJ-program stick (rekordbox, Engine DJ, Serato).

## Known small faults in these files

Seen in the hand tests, not fixed in these files:

- When the stick is taken out while one of its folders is being read, the words say the folder was moved or removed,
  not that the drive was taken out.
- The stopped screen's "songs a minute" counts the songs that were not read.
- A run stopped after many refusals shows a box of raw check messages.
