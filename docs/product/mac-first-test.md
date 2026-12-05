# Deckie Desk for Mac, first test

Nov 25, 2026; brought up to date Nov 29, 2026. What a tester of Deckie Desk for Mac is told, written to
`docs/product/voice.md`. The Mac download carries no READ ME, so this page goes out with the Mac link (decided Nov 29,
2026, D47). Most of what the Windows zip's READ ME (`core/Tools/windows/READ ME FIRST.txt`) says about adding music,
the crate file and the iPad is true here too. How the disk image is made is in `desk-app/README.md`, "Releasing Desk
for Mac"; which file is which build is in `tester-builds.md`.

Words on this page that are ours, said once: a **crate file** is the one file Deckie writes about your songs (tempo,
bars, key, style, vocals; never the songs). **Deckie** is the iPad app that uses it beside the decks. **Deckie
Desk** is the program that makes it.

## What you need

- A Mac with Apple silicon (M1 or later). Macs with an Intel processor are not supported yet.
- macOS 14 Sonoma or later.

## How to start it

1. Double-click the zip you downloaded, `DeckieDesk_Mac_` and a code, such as `DeckieDesk_Mac_b77ea45.zip`. Deckie
   Desk appears beside it (your Mac may put it in Downloads).
2. Drag Deckie Desk into your Applications folder (in a Finder window, Go > Applications).
3. Open Deckie Desk from Applications. The first time, the Mac says it was downloaded from the internet and asks if
   you want to open it. Click Open.

To remove it, drag Deckie Desk from Applications to the Trash.

## The microphone question

Deckie Desk can listen to the song playing and name it from your crate. The first time you switch on Booth, the
Mac asks whether Deckie Desk may use the microphone. Say yes if you want to try listening; everything else works
without it. What it hears is never sent anywhere. While Booth listens, Desk records the set on this Mac: the sound,
and a list of the songs it named, in Music > Deckie > Sets. The recording stays on this Mac. To stop it, switch off
Record each set in the REC menu at the foot of Booth. Your music files are still never copied. You can change your
answer to the microphone question in System Settings > Privacy & Security > Microphone.

The Mac may also ask before Deckie Desk reads a folder such as Desktop or Documents, or a USB stick. That is the
Mac checking with you; say yes for the music you add.

## Your music stays on your Mac

Deckie Desk reads your songs where they are. Nothing is uploaded, nothing is copied, and no song is changed. It
needs no account and works with no internet. The one thing that uses the internet is "Look up songs via
MusicBrainz", and only when you ask for it.

## If something goes wrong

Please tell the person who gave you Deckie what you clicked and what the Mac or the window said (a screenshot
helps), which Mac and macOS you have (Apple menu > About This Mac), and which Deckie Desk you have (Deckie Desk menu >
About Deckie Desk: its version, and the test build under it). If the Mac says Deckie Desk "cannot be opened" or "is
damaged", say that word for word: it is the most useful thing this test can tell us.

## For whoever hands this to a tester

- Hand out only what the notarise stage of `desk-app/tools/release-mac.sh` made: it ends with the notarised,
  stapled app checked and Gatekeeper accepting it. A disk image from the default run (no notarisation) opens only
  after the tester overrides Gatekeeper, and should not be handed out. Which file is which build, and its checksum,
  is in `tester-builds.md`; hand it out with Desk for Windows from the same commit.
- The upload for notarisation goes through Xcode's signed-in account (decided Nov 25, 2026), which notarises the app
  only; the notarised app is then collected by stapling, with no sign-in needed. The disk image is signed with
  Developer ID but not itself notarised; the app inside it is the notarised part. On the build Mac, Gatekeeper
  rejects a copy of such an image marked as downloaded ("Unnotarized Developer ID"). Whether a tester's Mac then
  warns before opening the image is not known until it is tried on a second Mac. So the Mac link given to testers is
  the zip, `DeckieDesk_Mac_<commit>.zip`, until a second Mac has opened the disk image (decided Nov 29, 2026, D47;
  the name, Nov 30, 2026, D48: the commit of the build mark inside, as the Windows zip is
  `DeckieDesk_Windows_<commit>.zip`): double-click it, then drag Deckie Desk to Applications.
- Proven: on the build Mac, Nov 25, 2026, the Developer ID signature with the hardened runtime and its one
  entitlement, the app reading songs end to end under the hardened runtime (with a trial signature), the disk image
  mounting with the app inside verifying, and Xcode's Developer ID re-sign keeping the runtime and the entitlement;
  Apple's answer, Nov 26, 2026: the app was notarised, its ticket is stapled and validates, and Gatekeeper accepts it
  as "Notarized Developer ID" (checked again on the hand-out zip's app, Nov 29, 2026). Not proven: opening on a
  second Mac, the disk image there, and the microphone question under the release signature, which needs a person
  at the Mac.
- The files made before Nov 29, 2026 show only "Version 0.1 (1)" in their About box; from then on the About box also
  shows the test build ("Test build of Nov 29, 2026 (a1e8415)", say), which is how a report names its build.
