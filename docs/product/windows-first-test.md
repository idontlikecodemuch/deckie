# Deckie Desk for Windows, first test

Nov 14, 2026 (the first version of this page, Nov 13, was for the program without a window); made one source on
Nov 29, 2026. The page that goes with the first Windows program (decisions D29 and D32).

**What a tester is told is the zip's READ ME, and only there:** `core/Tools/windows/READ ME FIRST.txt`, which ships
in the zip as `READ ME FIRST.txt`. Until Nov 29, 2026 this page repeated it word for word, with a note to change both
together; nothing kept the two in step, so the copy here is gone. Change the READ ME itself, written to
`docs/product/voice.md`: plain, short, sentence case, "songs", and no words we do not use. Its one blank, `{build}`,
is filled with the build mark when the zip is made (`core/Tools/windows/package.sh`; `tester-builds.md`).

What it covers, in order: what Deckie and Deckie Desk are; how to start it (unzip first, then "Deckie Desk"); the
blue "Windows protected your PC" box ("More info", then "Run anyway"); the WebView2 Runtime, if a PC lacks it;
adding music; getting the crate file to the iPad; how long a first read takes; what does not work yet (recognition
from a PC untried on an iPad, key on some songs, lookups untried from a real PC, few PCs tried); the file types; "Make Crate
File", the program without a window; what to say when something goes wrong, the test build and Desk's log ("Deckie Desk log.txt") among it; how to remove
Desk; what is in the folder.

Words used below, said once: a **crate file** is the one file Deckie writes about a DJ's songs (tempo, bars, key,
style, vocals; never the songs). **Deckie** is the iPad app that uses it beside the decks (until Nov 20, 2026 called
Deckie Booth). **Deckie Desk** is the program that makes the crate file. The **WebView2 Runtime** is a part of
Windows, from Microsoft, that draws a web page inside a program's own window; Deckie Desk's window is drawn by it.

## For whoever hands this to a tester

- **Which file.** The zip is `DeckieDesk_Windows_<commit>.zip`, named by the commit of the build mark inside it (D48;
  `DeckieDesk_Windows_b77ea45.zip`, say), and holds the folder "Deckie Desk for Windows". It is the artifact of the
  same name of a run of the `pc-package` check (the artifact is itself a zip holding the zip: unzip it once). It is not a release, and it expires 30 days after
  its run. Which run, which commit and which checksum each hand-out zip is, is in `tester-builds.md`, and only there.
  From Nov 29, 2026 each zip also says its build mark in its READ ME and in the window's More menu.
- **Hand it out with Desk for Mac from the same commit** (`tester-builds.md`, "The rule").
- **What is proven by machine, on every run,** on GitHub's Windows machine (Windows Server, not a DJ's Windows 10 or
  11), from the unzipped folder with nothing on the path but Windows: Deckie Desk starts, its window is made, the
  page shows the engine's words, a small generated music folder is added through the page, the run finishes, and the
  exported crate file is one file that the core's validator reads. No person sees that window: the machine has no
  screen.
- **Tried by hand,** in Windows 11 in a virtual machine on a Mac (Windows on Arm, running the x64 build emulated):
  folders, sticks read whole and by folder, a stick taken out mid-read, M4A tags (Nov 19 to Nov 29, 2026; the
  results by build are in `tester-builds.md`).
- **Not proven anywhere yet**, each to be tried on a real PC: the blue box and "Run anyway"; antivirus; a real double
  click and that no console window shows; the icon in Explorer and on the taskbar; a PC without the WebView2 Runtime
  (the message box and Microsoft's page); an account without administrator rights; Windows 10; dragging a folder onto
  the window; a music CD; the times in the READ ME's table (`docs/research/p-machine-estimates.md`; none of those
  machines has been measured).
- **Recognition.** Deckie's own fingerprint (D35) is written into the crate file on every computer, Windows included
  (`Analysis.swift`), so the READ ME says it is written but untried: no crate file made on a PC has yet been opened
  on a real iPad and listened to.
- **Lookups.** From Dec 15, 2026 the engine on Windows looks songs up through WinHTTP, part of Windows, opened when
  it is first needed (on Linux, libsoup 3; `DEPENDENCIES.md`, section 12; `docs/architecture/desk-protocol.md`, "Look
  up songs via MusicBrainz"). Before then it said looking up was not built for this computer. Proven by machine: the
  transport's own tests, against a small server on GitHub's Windows and Linux machines (the headers sent, no
  cookies, the time limit, an untrusted certificate refused), and the zip's check, where the lookup shows what it
  would send and is then stopped with "Not now". No workflow sends anything to MusicBrainz, so a real lookup from a
  real PC is not proven until a person does one. When it fails, the reason is in Desk's log ("Deckie Desk log.txt" in
  `%LOCALAPPDATA%\Deckie Desk`). A lookup by sound (AcoustID) is not in Desk's window on any computer.
- **The iPad.** Deckie on the iPad opens both forms of a crate file, the Mac's package and the one file a PC writes
  (`docs/architecture/crate-format.md`, "The single-file form").
