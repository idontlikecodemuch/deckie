import Foundation

/// Every word Deckie Desk shows, on every computer, in one list (D28, D32): the Mac's window reads it through
/// `desk-app/Desk/Sources/Words.swift`, and the Windows and Linux window's pages receive it from the engine program in
/// its first message (docs/architecture/desk-protocol.md). So the copy audit changes this table only.
///
/// The table is data: a name, then the words. `{name}` in the words is filled in by whoever shows them, with numbers
/// already written out (the Mac with Swift's formatting, the pages with JavaScript's). Words that change with a count
/// have one entry per form: `name.one` for 1, `name.other` for any other count, and `name.zero` where 0 reads
/// differently; `{n}` is the count. Words that depend on a code from the engine (where a key came from, why a file did
/// not go in) have one entry per code, `name.<code>`, and `name.other` for a code with no words of its own.
///
/// These are placeholders until the copy audit. Where `docs/product/desk.md` section 3 has a "Should be", it is used;
/// otherwise the wording Desk had before; words no one had written yet were marked "new" in Words.swift. D31 (a folder
/// is a source too) changed five: addMusicHelp, sourcesHelp, nothingReadYet, sourcesEmptyBody, chooseSourceMessage.
/// The rules: a crate is the songs, a crate file is the file (D21); a source is shown by its own name (D26); sentence
/// case, "songs" not "tracks", no "AI" (voice.md).
public enum DeskWords {
    /// The table's format; the pages check it.
    public static let version = 1

    static let baseTable: [String: String] = [
        // the app
        "appName": "Deckie Desk",
        // The computer Desk runs on, as words name it: `{thisComputer}` in any word is filled with the form for this
        // computer's kind (`DeskWords.computerKind`: "mac", or "other" for Windows and Linux). D32.
        "thisComputer.mac": "this Mac",
        "thisComputer.other": "this computer",
        "ok": "OK",
        "cancel": "Cancel",
        "done": "Done",
        "nameField": "Name",

        // the first screen
        // Set by the owner on Nov 20, 2026. Phrases are held together with no-break spaces (u+00A0), so the body
        // breaks between phrases at any width and leaves no word alone on a line.
        "firstTitle": "Your crate is the music Deckie knows.",
        "firstBody": "Add songs from your library. Deckie\u{00A0}Desk reads each\u{00A0}one’s tempo,\u{00A0}key\u{00A0}and\u{00A0}structure so Deckie can name what’s\u{00A0}playing and\u{00A0}what\u{00A0}might\u{00A0}come\u{00A0}next.",
        // The first screen's quiet line under the body (back, Nov 20, 2026).
        "firstNote": "Your music never leaves {thisComputer}.",
        "addMusic": "Add music",
        "addMusicTo": "Add music to {crate}",
        "addMusicMore": "Add music…",
        "withRekordbox": "With a rekordbox collection…",
        "withRekordboxMenu": "Add music with a rekordbox collection…",
        "importCrateFile": "Import crate file…",
        "exportCrateFile": "Export crate file…",
        "sendToIPad": "Send to iPad",

        // Add music
        "noDriveFound": "No CD or drive found. Put one in, or choose a folder.",
        "chooseFolder": "Choose a folder…",
        "addMusicHelp": "Read a CD, a USB stick, an SD card or a folder as it is: its name, its folders and the order of its songs",
        "chooseSourceMessage": "Choose the folder your music is in. It becomes a source, named after the folder.",
        "chooseSourcePrompt": "Add",
        "rekordboxMessage": "Choose the collection you exported from rekordbox (File > Export Collection in xml format). Deckie takes names, tempos, keys, cues and playlists from it; nothing is sent anywhere.",
        "rekordboxFolderMessage": "Choose the folder your music is in. It becomes a source, named after the folder.",
        "start": "Start",
        // new (D32): drag and drop onto the window.
        "dropHere": "Drop a folder here to add it",

        // new (research AE): the three ways to add music, the same everywhere music is added (DeskAddMusic.ways), the
        // crate's name, a big drive, counting first, and Stop. Placeholders until the copy audit.
        "addDrive": "Add drive",
        "addCD": "Add CD",
        "addFolder": "Add folder",
        "addDriveHelp": "A USB stick, an SD card or a drive plugged in",
        "addCDHelp": "A CD in a drive: a music CD or a data CD",
        "addFolderHelp": "Any folder on {thisComputer} or on a drive. It becomes a source, named after the folder.",
        "addMoreMusic": "Add more music",
        "addMoreMusicTo": "Add more music to {crate}",
        "chooseDriveTitle": "Add a drive",
        "chooseDriveBody": "The sticks, cards and drives plugged in now. Desk reads one as it is.",
        "noDriveIn": "No stick, card or drive is plugged in. Plug one in, or add a folder.",
        "driveSize": "{size}",
        "driveBigNote": "Big drive: you choose a folder in it",
        // new (Nov 20, 2026): at the end of each row of Add CD's and Add drive's lists, the row being the one way to
        // choose.
        "pickReadCD": "Read this CD",
        "pickReadDrive": "Read this drive",
        "chooseCDTitle": "Add a CD",
        "chooseCDBody": "Pick the CD to read. Desk reads it as it is, song by song, and keeps none of the music.",
        "noCDIn": "There's no CD in a drive. Put one in.",
        "dataCDItem": "{name}  ·  data CD",
        "sizeMB": "{n} MB",
        "sizeGB": "{n} GB",
        "sizeTB": "{n} TB",
        "bigDriveTitle": "{name} is a big drive",
        "bigDriveBody": "It holds {size}. Reading a whole drive can take hours, so choose the folder your music is in.",
        "bigDriveChooser": "Choose the folder your music is in on {name}. Desk reads only that folder.",
        "chooseFolderIn": "Choose a folder…",
        "readWholeDrive": "Read the whole drive",
        "counting": "Looking for songs…",
        "countingSoFar.one": "1 song so far",
        "countingSoFar.other": "{n} songs so far",
        "askReadTitle.one": "Read 1 song from {name}?",
        "askReadTitle.other": "Read {n} songs from {name}?",
        "askReadBody": "That's about {about} of reading on {thisComputer}. You can stop at any time, and songs already read stay in your crate.",
        "askReadStart.one": "Read 1 song",
        "askReadStart.other": "Read {n} songs",
        "aboutMinutes.one": "1 minute",
        "aboutMinutes.other": "{n} minutes",
        "aboutHours.one": "1 hour",
        "aboutHours.other": "{n} hours",
        "defaultCrateName": "My crate",
        "crateNameLabel": "Crate name",
        "intoNewCrate": "Into a new crate called",
        "intoCrate": "Into {crate}",
        "crateIcon": "Crate",
        "renameCrateHelp": "Rename this crate",
        "renameButton": "Rename",
        "stopRun": "Stop",
        "stopRunHelp": "Stop reading. Songs already read stay in your crate.",
        "stoppingRun": "Stopping once the songs being read are done…",
        "stoppedTitle.one": "Stopped: 1 song from {read} is in {crate}",
        "stoppedTitle.other": "Stopped: {n} songs from {read} are in {crate}",
        // The same, when the crate has the name of what was added: the name said once (see `sameName`).
        "stoppedTitle.same.one": "Stopped: 1 song from {read} is in the crate",
        "stoppedTitle.same.other": "Stopped: {n} songs from {read} are in the crate",
        "stoppedBody": "The rest isn't read yet. Carry on whenever you like: the songs already read are not read again.",
        // new (Nov 25, 2026): the finished screen when the drive was taken out part-way (songs not read, reason
        // `source_gone`), in place of a tick and "That's the lot". Adding the drive again reads only the rest.
        "goneTitle": "Stopped: the drive was taken out",
        "goneBody.one": "1 song was not read. Plug it back in and add it again to read the rest.",
        "goneBody.other": "{n} songs were not read. Plug it back in and add it again to read the rest.",
        // The same when what was read is a folder, not a drive.
        "goneTitle.folder": "Stopped: the folder was moved or removed",
        "goneBody.folder.one": "1 song was not read. Put the folder back and add it again to read the rest.",
        "goneBody.folder.other": "{n} songs were not read. Put the folder back and add it again to read the rest.",
        "takeBackOut": "Take this back out",

        // while it works
        // The reading screen's title names what is read (the owner's choice, Nov 21, 2026): "Reading Stick 3".
        "runTitle": "Reading {read}",
        "runReading": "Adding {read} to {crate}",
        "runReading.same": "Adding the songs in {read}",
        "songsOf.one": "{done} of {total} song",
        "songsOf.other": "{done} of {total} songs",
        // new (Nov 20, 2026): the run's count beside its bar, in words that cannot be read as the song card's number
        // ("1 of 6 done" above "Song 2 of 6: finding the beat").
        "doneOf.one": "{done} of {total} done",
        "doneOf.other": "{done} of {total} done",
        "timeLeftUnderMinute": "Less than a minute left",
        "timeLeft.one": "About 1 minute left",
        "timeLeft.other": "About {n} minutes left",
        "stageReading": "Reading tempo, key and bars",
        // The song card (Nov 20, 2026): the song being worked on, by name, and its step line. `nowStage.<stage>` by the
        // analysis stage the engine says (`RunNow.step`); `{stage}` in nowStageOf is one of them, so they start in
        // lower case. nowOpening is a song's step before its analysis, in a row of several.
        "nowReadingDisc": "Reading song {number} of {total} from the disc",
        "nowReading": "Reading this song",
        "nowOpening": "opening it",
        // Under the song card, quietly, only while the next song of a music CD comes off the disc.
        "nowAheadDisc": "Reading the next song from the disc",
        // The song card when a folder's songs are read several at once: this, then a row a song.
        "alsoWorkingOn.one": "Also working on 1 song",
        "alsoWorkingOn.other": "Also working on {n} songs",
        // On the song card when nothing is being worked on (songs read before, the finishing steps): the last song in.
        "nowStageOf": "Song {number} of {total}: {stage}",
        "nowStageAlone": "This song: {stage}",
        "nowStage.hash": "reading it through",
        "nowStage.decode": "opening up the sound",
        "nowStage.resample": "opening up the sound",
        "nowStage.beatthis": "finding the beat",
        "nowStage.key": "working out the key",
        "nowStage.spectral": "finding the bars",
        "nowStage.structure": "finding where the sections change",
        "nowStage.loudness": "measuring how loud each bar is",
        "nowStage.vocal": "listening for vocals",
        "nowStage.windows": "finding where to mix in and out",
        "nowStage.other": "working out tempo and key",
        "stageFinishing": "Making fingerprints and finding copies",
        "stageSaving": "Saving",
        "lineStarted.one": "{n} audio file found; {unchanged} unchanged since last time; {queued} to read.",
        "lineStarted.other": "{n} audio files found; {unchanged} unchanged since last time; {queued} to read.",
        "lineRead": "{rel}  ({seconds} s)",
        "lineReadBefore": "{rel}  (read before)",
        "lineNotRead": "{rel}  didn't go in: {reason}",

        // the finished screen
        "finishedTitle": "{read} is in {crate}",
        "finishedTitle.same": "{read} is in the crate",
        "wentIn.one": "1 song went in.",
        "wentIn.other": "{n} songs went in.",
        "everySongWentIn": "Every song went in.",
        // new (Nov 20, 2026): when more files went in than songs, because a song is in two places (D24: one song in
        // the crate, every place kept); `{n}` is the files more than songs, `{songs}` the songs ("8 songs").
        "wentInAsSongs.one": "{files} files went in as {songs}: 1 song is in two places.",
        "wentInAsSongs.other": "{files} files went in as {songs}: some songs are in more than one place.",
        // new (Nov 20, 2026): a stopped run, how far it got (the files reached of the files found, as the run's count).
        "stoppedRead.one": "{done} of 1 song read so far.",
        "stoppedRead.other": "{done} of {total} songs read so far.",
        "didntGoIn.one": "1 file didn't go in:",
        "didntGoIn.other": "{n} files didn't go in:",
        "foldersLeftOut.one": "1 folder was left out, as its name starts with _.",
        "foldersLeftOut.other": "{n} folders were left out, as their names start with _.",
        "took": "Took {duration}, {rate} songs a minute.",
        "nextStep": "Next, send the crate file to your iPad.",
        "seeSongs": "See the songs",
        "whatDidntGoIn": "What didn't go in",
        "keysLine": "Keys: {counts}.",
        "keysCount": "{n} {from}",
        "keysNone.one": "1 song has no key yet.",
        "keysNone.other": "{n} songs have no key yet.",
        // new (D33, D36): the finished screen's counts for Deckie's own reader. Placeholders until the copy audit.
        "keysNotSure.one": "On 1 song Deckie is not sure of the key, so it shows none.",
        "keysNotSure.other": "On {n} songs Deckie is not sure of the key, so it shows none.",
        "keysHomeNote.one": "1 song has a home note in place of a key.",
        "keysHomeNote.other": "{n} songs have a home note in place of a key.",
        "keysDisagree.one": "On 1 song your programs give different keys; the newest program's is shown.",
        "keysDisagree.other": "On {n} songs your programs give different keys; the newest program's is shown.",
        "needName.one": "1 song still needs a name.",
        "needName.other": "{n} songs still need a name.",
        "everySongHasAName": "Every song has a name.",
        "showThem": "Show them",
        "rekordboxLocked": "rekordbox keeps its own library locked. To bring its keys in, export your collection from rekordbox (File > Export Collection in xml format) and choose it with {chooseLibraryAt}",
        // Where "Choose a DJ library…" is, filled into rekordboxLocked by each window: the Mac's app has it in its File
        // menu, the Windows and Linux window in its ⋯ menu.
        "chooseLibraryAt.menu": "File > Choose a DJ library…",
        "chooseLibraryAt.more": "⋯ > Choose a DJ library…",
        "rekordboxExportNotRead": "This music has a rekordbox USB export, which Desk doesn't read yet.",
        "librariesRead": "Read from {names}.",
        "couldntReadLibrary": "Couldn't read a DJ library. {detail}",
        // new (D32): "Send to iPad" on Windows and Linux, until the booth takes a crate file another way.
        "exportedTo": "Saved “{file}” in {folder}.",
        "toIPadTitle": "To get it to your iPad",
        "toIPadStick": "A USB stick or SD card: copy the crate file onto it, plug it into the iPad and open it from the Files app.",
        "toIPadICloud": "iCloud Drive: with iCloud for Windows, export the crate file into your iCloud Drive folder; it shows in Files on the iPad.",
        "toIPadCable": "A cable: connect the iPad, open Apple Devices, choose the iPad, then Files, and drag the crate file onto Deckie.",
        // new (Nov 20, 2026): the same on a Mac (the window says "this Mac" there) and on Linux; the three above are
        // Windows' steps (toIPadStick is everyone's).
        "toIPadAirDropMac": "AirDrop: in the Finder, choose the crate file, then Share > AirDrop, and choose the iPad.",
        "toIPadICloudMac": "iCloud Drive: export the crate file into iCloud Drive; it shows in Files on the iPad.",
        "toIPadCableMac": "A cable: connect the iPad, choose it in the Finder's sidebar, then Files, and drag the crate file onto Deckie.",
        "toIPadICloudLinux": "iCloud Drive: open icloud.com in a browser and upload the crate file to iCloud Drive; it shows in Files on the iPad.",
        "openFolder": "Show the folder",
        // new (D46, research AG): the steps a screen left unsaid. Under the run's "you can leave this running", that
        // Stop keeps what was read (until now only in Stop's tooltip); on the finished screen, what happens in the
        // booth; and on the Mac's finished screen, which has no "To get it to your iPad" box, how the file gets there.
        "stopAnyTime": "You can stop at any time: songs already read stay in your crate.",
        "thenOpenInDeckie": "Then open it in Deckie on the iPad, and set the iPad beside the decks.",
        "sendToIPadHow": "Send to iPad opens the share sheet: AirDrop it, or save it to iCloud Drive and open it from Files on the iPad.",

        // new (D46): the quick start, a silent film of about a minute bundled with Desk. Offered on the first screen
        // as a card the DJ starts; afterwards in the Help menu (Mac) or the ⋯ menu (Windows, Linux). When the film
        // cannot play on a computer, the card shows its steps in words instead (quickStartStep.1 to .4), never an
        // error. Phrases are held together with no-break spaces so no word is left alone on a line.
        "quickStartOffer": "New to Desk?",
        "quickStartWatch": "Watch the quick\u{00A0}start (1\u{00A0}minute)",
        "quickStartPlay": "Play the quick start",
        "quickStartMenu": "Watch the quick start",
        // new (Nov 29, 2026): which hand-out file this Desk is, the day it was built and its code in brackets
        // ("Nov 28, 2026 (d9ccff9)", `DeskBuildMark`), so a tester can say which one they have. Windows and Linux:
        // the last line of the ⋯ menu. Mac: the About box, written there by desk-app/tools/release-mac.sh, which
        // reads this line, so keep it on one line of its own.
        "buildMark": "Test build of {mark}",
        // new (Dec 5, 2026, D50): the build number a tester reads out (`DeskBuildNumber`): in the window's title, and
        // first in the places above, with the build mark after it in smaller text. Clicking it copies `build.copy`.
        // A Desk with no number (run from a checkout) says `build.development`, never nothing and never 0.
        "build.number": "Build {n}",
        "build.development": "Development build",
        "build.title": "{app} · {build}",
        "build.copy": "Deckie Desk for {platform}, {build}",
        "build.copyHelp": "Click to copy which build this is, for a message to the person who gave you Desk",
        "build.copied": "Copied: {text}",
        "quickStartTitle": "Quick start",
        "quickStartClose": "Close",
        "quickStartHide": "Hide",
        "quickStartHideHelp": "The quick start stays in {quickStartAt}.",
        // Where the quick start is once the card is hidden, filled into quickStartHideHelp by each window.
        "quickStartAt.menu": "the Help menu",
        "quickStartAt.more": "the ⋯ menu",
        "quickStartInWords": "The quick start, in\u{00A0}four\u{00A0}steps",
        "quickStartNoPlayer": "The film doesn't play on {thisComputer}, so here are its steps.",
        // One step as the Mac lists them under each other: its number, then its words.
        "quickStartStepLine": "{n}. {step}",
        "quickStartStep.1": "Name your crate, then add a\u{00A0}stick, a\u{00A0}CD or a\u{00A0}folder.",
        "quickStartStep.2": "Desk reads every song: its tempo, key\u{00A0}and\u{00A0}bars. You can stop at any time; songs already read stay in\u{00A0}your\u{00A0}crate.",
        "quickStartStep.3": "Get the crate file to your\u{00A0}iPad. It's small: no\u{00A0}music\u{00A0}inside. Open it in Deckie and set the iPad beside\u{00A0}the\u{00A0}decks.",
        "quickStartStep.4": "No iPad? Switch Desk to\u{00A0}Booth. It listens through the microphone and names the\u{00A0}song\u{00A0}playing.",

        // a run that stopped
        "stoppedReading": "Desk stopped before it finished reading {read}. Songs already read are kept.",
        "carryOn": "Carry on",
        "putBack": "Put {read} back in to carry on.",

        // new (D37): the run screen, what Desk is doing and what it found. All placeholders until the copy audit.
        // Lists are numbered from 1 (`saying.reading.1`, `.2`, ...): a window takes them all (`DeskWords.list`), so the
        // copy audit adds, removes or rewrites lines here and nowhere else.
        "leaveRunning": "You can leave this running. If Desk is closed, you can carry on from here next time.",
        "stageTempo": "Tempo",
        "stageKey": "Key",
        "stageBars": "Bars",
        "stageLength": "Length",
        "stageWhere": "Where",
        "bpmValue": "{bpm} BPM",
        "keyValue": "{camelot}  ·  {note} {mode}",
        "mode.major": "major",
        "mode.minor": "minor",
        "homeNoteValue": "Home note {note}",
        "keyNotSureValue": "Not sure",
        "stageNoWave": "No beat grid, so no bars to draw",
        "stageWaveLabel": "The loudness of {title}, bar by bar",
        "figMusic": "Music read",
        "figHoursMinutes": "{h} h {m} min",
        "figMinutes": "{m} min",
        "figTempos": "Tempos",
        "figTemposText": "{songs}, from {low} to {high} BPM, most around {mode}",
        // new (Nov 20, 2026): the same when every song has one tempo, and when no tempo is shared (RunFigures.temposText).
        "figTemposOne": "{songs}, {bpm} BPM",
        "figTemposRange": "{songs}, from {low} to {high} BPM",
        "figTemposNone": "No tempos yet",
        "figKeys": "Keys",
        "figKeysText": "{n} of the 24 keys",
        "figHomeOnly.one": "1 with the home note only",
        "figHomeOnly.other": "{n} with the home note only",
        "figNoKey.one": "1 not sure",
        "figNoKey.other": "{n} not sure",
        "figNeedName": "Need a name",
        "figSameFile": "In two places",
        "figCopies": "Copies of one recording",
        "figCopiesLater": "when saving",
        "figNotIn": "Didn't go in",
        "wallTitle": "The crate so far",
        "wallTitleDone": "{read}, a row a song",
        "wallHelp": "A row a song, as they joined. Point at a row, or use the arrow keys, to see which song it is.",
        // A song's name on the walls, said with its tempo, key and length when its row is pointed at or chosen.
        "wallRowName": "{artist} – {title}",
        "wallEmpty": "Songs join here as they are read.",
        "runListTitle": "Every file, as it goes",
        "announceProgress": "{songs}. {left}",
        // The quiet line under the progress: lines for the step Desk is on, then lines that say something true
        // Desk just found (fact.<code>, filled from the songs) and the marks of real events (moment.<code>).
        "saying.reading.1": "Finding bar one of every song.",
        "saying.reading.2": "Counting the bars, one downbeat at a time.",
        "saying.reading.3": "Working out the tempo from the beat itself.",
        "saying.reading.4": "Listening for the home note under the chords.",
        "saying.reading.5": "A key goes on a song only when Desk is sure of it.",
        "saying.reading.6": "Marking where each song can be mixed in and out.",
        "saying.reading.7": "Splitting each song into its intro, main parts, breaks and outro.",
        "saying.reading.8": "What Desk works out is kept, so the next run is quicker.",
        // True of a folder's files only: a disc's read says its own (saying.disc).
        "saying.folder.1": "Your music stays on {thisComputer}. Only what Desk finds goes in the crate file.",
        "saying.folder.2": "Noting any part of a file that won't play.",
        "saying.finishing.1": "Looking for the same recording under two names.",
        "saying.finishing.2": "Comparing how the songs sound, not what they're called.",
        "saying.finishing.3": "A remix or an edit is its own song. Only the same recording counts as a copy.",
        "saying.finishing.4": "Copies of one recording keep every place they're in.",
        "saying.disc.1": "Reading the disc one song at a time. None of its sound is kept.",
        "saying.disc.2": "A part that won't read is tried a second time.",
        "saying.disc.3": "On a disc, the drive sets the pace.",
        "saying.disc.4": "The songs keep the order the disc has them in.",
        "saying.disc.5": "The disc is read here on {thisComputer}. Only what Desk finds goes in the crate file.",
        "saying.saving.1": "Writing the crate file: what Desk found, never the audio.",
        "saying.saving.2": "Putting back any names you fixed before.",
        "saying.saving.3": "Looking for keys and names your DJ programs already have on {thisComputer}.",
        "fact.slowest": "Slowest so far: {title}, at {bpm} BPM.",
        "fact.fastest": "Fastest so far: {title}, at {bpm} BPM.",
        "fact.tempoRun.other": "{n} in a row at {bpm} BPM.",
        "fact.commonTempo.other": "{n} of the {songs} so far sit at {bpm} BPM.",
        "fact.newKey": "First song in {key}, {note} {mode}: {title}.",
        "fact.keysFound.other": "{n} of the 24 keys so far.",
        "fact.homeNote": "{title}: the home note is {note}. Major or minor is left open.",
        "fact.notSure": "Not sure of the key on {title}, so it gets none rather than a guess.",
        "fact.longest": "Longest so far: {title}, {length}.",
        "fact.shortest": "Shortest so far: {title}, {length}.",
        "fact.longestIntro": "Longest intro so far: {bars} bars, on {title}.",
        "fact.twoPlaces": "{title} is in two places. It's one song in the crate file, with both places kept.",
        "fact.needName": "{title} came in without a full name. You can name it when this is done.",
        "fact.copies.other": "{n} songs turned out to be copies of one recording. Each keeps its own place.",
        "moment.songs.other": "{n} songs in.",
        "moment.hour.one": "An hour of music read.",
        "moment.hour.other": "{n} hours of music read.",
        "moment.wheel": "Every key on the wheel has turned up.",
        "moment.disc": "The whole disc is read.",
        "moment.finished.one": "That's the lot: 1 song, {duration} of music.",
        "moment.finished.other": "That's the lot: {n} songs, {duration} of music.",

        // the crate menu
        "crateMenuHelp": "The crate that is showing",
        "newCrate": "New crate",
        "renameCrate": "Rename crate…",
        "deleteCrate": "Delete crate…",
        "renameTitle": "Rename {name}",
        "deleteCrateTitle": "Delete {name}?",
        "deleteCrateBody": "The crate and your name fixes go to the Trash. Your music is not touched, and a crate file you sent is not touched.",
        // new (D32): where there is no Trash Desk can use, the crate is deleted for good.
        "deleteCrateBodyForGood": "The crate and your name fixes are deleted, and this can't be undone. Your music is not touched, and a crate file you sent is not touched.",
        "delete": "Delete",

        // the toolbar
        "sources": "Sources",
        "hideSources": "Hide sources",
        "showSourcesMenu": "Show sources",
        "sourcesHelp": "What was read from each CD, drive or folder, by its own name",
        "sendHelp": "Opens the share sheet, so AirDrop to your iPad is one click",
        // new (D32): the toolbar's menu of the rest.
        "moreMenu": "More",
        "undo": "Undo",
        "redo": "Redo",
        "undoNamed": "Undo {action}",
        "redoNamed": "Redo {action}",

        // the bottom line
        "songs.one": "1 song",
        "songs.other": "{n} songs",
        // {n} is the songs with neither a fingerprint (D35) nor a recognition signature (`CrateTrack.canBeRecognised`);
        // whoever shows the line leaves it out when that is 0, so it is gone once every song carries a fingerprint.
        "cantBeRecognised": "{n} can't be recognised yet",
        "filesDidntGoIn.one": "1 file didn't go in",
        "filesDidntGoIn.other": "{n} files didn't go in",
        "needNameCount.one": "1 needs a name",
        "needNameCount.other": "{n} need a name",
        "showAllSongs": "Show all songs",
        "onlyNeedName": "Showing the songs that need a name",

        // the table
        "colTitle": "Title",
        "colArtist": "Artist",
        "colTempo": "Tempo",
        "colKey": "Key",
        "colBars": "Bars",
        "colLength": "Length",
        "colVocals": "Vocals",
        "colWhere": "Where",
        "colNotes": "Notes",
        "colKeyFrom": "Key from",
        "notSureOfKey": "Not sure of the key",
        "needsNameNote": "needs a name",
        "topOfMusicFolder": "the top of the music folder",
        "damagedFrames.one": "1 damaged frame",
        "damagedFrames.other": "{n} damaged frames",
        "gridUnsure": "beat grid unsure",
        "vocalsNotRead": "vocals not read",
        "signed": "signed",
        "none": "–",

        // the inspector
        "names": "Names",
        "title": "Title",
        "artist": "Artist",
        "version": "Version",
        "tags": "Tags",
        "whereLabel": "Where",
        "whereWithPlaces": "Where ({n} places)",
        "alsoInYourCrateAs": "Also in your crate as",
        "whatDeskFound": "What Desk found",
        "rowFile": "File",
        "rowTempo": "Tempo",
        "tempoValue": "{bpm}, {bars} bars, bar 1 at {downbeat} s",
        "rowTempoChanges": "Tempo changes",
        "segments": "{n} segments",
        "rowKey": "Key",
        "keyNotSure": ", not sure",
        "rowNameFrom": "Name from",
        "keyNotRead": "Key not read on this computer yet",
        // new (D36): the home note, shown where a key shows; and a song Deckie read and is not sure of, as distinct
        // from one not read. Placeholders until the copy audit.
        "homeNote": "Home note {note}",
        "homeNoteHelp": "Deckie found this song's home note, not whether it is major or minor. It can fit {minor} or {major}.",
        "keyDeckieNotSure": "Deckie is not sure of this song's key",
        "keySays": "{program} says {camelot}",
        "keyFrom.rekordbox-xml": "from rekordbox",
        "keyFrom.traktor": "from Traktor",
        "keyFrom.engine-dj": "from Engine DJ",
        "keyFrom.serato": "from Serato",
        "keyFrom.virtualdj": "from VirtualDJ",
        "keyFrom.tag": "from the file's tag",
        "keyFrom.tag-comment": "from the file's comment",
        "keyFrom.tag-title": "from the file's title",
        "keyFrom.apple-mu": "read by Apple's Music Understanding",
        "keyFrom.deckie": "read by Deckie",
        "keyFrom.votes": "read by Deckie",
        "keyFrom.hpcp-whitened": "read by Deckie",
        "keyFrom.three-answer": "read by Deckie",
        "keyFrom.stft-edma": "read by Deckie",
        // new (Nov 25, 2026): Deckie's learned key reader (engine 0.7.0) was shown by its code.
        "keyFrom.learned-key": "read by Deckie",
        "keyFrom.other": "from {code}",
        "programName.rekordbox-xml": "rekordbox",
        "programName.traktor": "Traktor",
        "programName.engine-dj": "Engine DJ",
        "programName.serato": "Serato",
        "programName.virtualdj": "VirtualDJ",
        "programName.tag": "the file's tag",
        "programName.tag-comment": "the file's comment",
        "programName.tag-title": "the file's title",
        "programName.apple-mu": "Apple",
        "programName.deckie": "Deckie",
        "programName.votes": "Deckie",
        "programName.hpcp-whitened": "Deckie",
        "programName.three-answer": "Deckie",
        "programName.stft-edma": "Deckie",
        "programName.learned-key": "Deckie",
        "programName.other": "{code}",
        "nameFromPart.tag": "the file's tags",
        "nameFromPart.filename": "the file name",
        "nameFromPart.folder": "the folder",
        "nameFromPart.cue": "a cue sheet",
        "nameFromPart.m3u": "a playlist",
        "nameFromPart.tracklist": "a tracklist",
        "nameFromPart.copy": "a copy of the same recording",
        "nameFromPart.user": "you",
        "nameFromPart.lab": "the lab",
        "nameFromJoin": " and ",
        // Not shown for now (Nov 21, 2026): the Mac's song info hides its key changes, an older analysis that
        // contradicts the song's key on about a quarter of songs. Kept for when a key-change reading is trusted.
        "rowKeyChanges": "Key changes",
        "keyFromBar": "{camelot} from bar {bar}",
        "rowLoudness": "Loudness",
        "loudnessValue": "{lufs} LUFS, peak {peak} dB",
        "rowMixWindows": "Mix windows",
        "mixWindows": "in: bars {inFrom} to {inTo}; out: bars {outFrom} to {outTo}",
        "rowSections": "Sections",
        "rowVocals": "Vocals",
        "vocalsValue": "{percent} of bars",
        "vocalsHeavy": ", vocal-heavy",
        "rowEngine": "Engine",
        "engineOn": "{engine} on {device}",
        "rowSignatures": "Signatures",
        "noneYet": "none yet",
        "rowDamagedFrames": "Damaged frames",
        "selectSong": "Select a song to see and fix its names.",
        "songsSelected": "{n} songs selected.",
        "musicAt": "Music: {path}",
        "whereIsThisMusic": "Where is this music?",
        "musicFolderMessage": "Where the music for this crate is on {thisComputer} (needed to make recognition signatures).",

        // the Sources panel
        "sourcesTitle": "Sources",
        "sourcesCaption": "A source is a CD, a drive or a folder you added. Each keeps its own name.",
        "nothingReadYet": "Nothing read from a CD, a drive or a folder yet.",
        "sourcesEmptyBody": "Add music from a CD, a USB stick, an SD card or a folder, and its name, its folders and the order of its songs show here, as your player shows them.",
        "sourceLine.one": "{name}  ·  1 song",
        "sourceLine.other": "{name}  ·  {n} songs",
        "topFolder": "(top)",
        "alsoIn": "Also in {places}",
        "fixHint": "Desk shows what it read. Fix a name, or an order it read wrongly.",
        "moveUp": "Move up",
        "moveDown": "Move down",
        "rename": "Rename…",
        "renameFolderTitle": "Rename the folder {folder}",
        // new (Nov 20, 2026): under the title when a source or a folder is renamed.
        "renameNote": "Only the name in Desk changes. Your files and folders keep their names.",
        "removeFromCrate": "Remove from crate…",
        "removeTitle": "Remove {source} from {crate}?",
        "removeTitle.same": "Remove {source} from the crate?",
        "removeBody.zero": "No songs go: every song on it is somewhere else in the crate too. Your music files are not touched.",
        "removeBody.one": "1 song goes from the crate. Songs that are somewhere else too stay. Your music files are not touched.",
        "removeBody.other": "{n} songs go from the crate. Songs that are somewhere else too stay. Your music files are not touched.",
        "remove": "Remove",
        "musicFolderName": "The music folder",
        "removeMusicFolder": "Remove the music folder…",

        // what didn't go in
        // {date} and {time} as this computer writes them; which computer and the exact time are in the line's tooltip.
        "readOn": "Read on {date} at {time}: {seen} files seen, {songs} songs in the crate.",
        "readOnDetail": "{by}, {at}",
        "noRecord": "No record of what didn't go in.",
        "reasonCount": "{reason} ({n})",
        "reason.unsupported": "File type not supported",
        "reason.protected": "Protected, cannot be read",
        "reason.damaged_frames": "Damaged frames, played as silence",
        "reason.duplicate": "The same file as another",
        "reason.damaged": "Damaged or incomplete",
        "reason.decode_error": "Could not be decoded",
        // new (Nov 25, 2026): a file not read because its drive was taken out (or the folder read went away) part-way.
        "reason.source_gone": "The drive was taken out",
        // The same for a folder that is not a drive's top, moved or removed part-way.
        "reason.folder_gone": "The folder was moved or removed",
        "reason.analysis_error": "Analysis failed",
        "reason.skipped": "Folder left out",
        // new (Nov 20, 2026): the line under a file that didn't go in, in place of the decoder's own words (kept in the
        // line's tooltip for a bug report). A reason with none shows its heading only.
        "reasonDetail.damaged": "The file seems cut short or damaged.",
        "reasonDetail.unsupported": "Desk can't read this type of file. It reads {types}.",
        "reasonDetail.unsupportedPlain": "Desk can't read this type of file.",

        // keys and names from this computer (D30)
        "lookAgain": "Look again for keys and names",
        "chooseLibrary": "Choose a DJ library…",
        "chooseLibraryMessage": "Choose a library a DJ program keeps: a rekordbox collection export (XML), Traktor's collection.nml, Engine DJ's m.db, Serato's database V2 or VirtualDJ's database.xml. Desk only reads it, and reads it again on every run.",
        "libraryChosen": "Desk will read {program} for keys and names on every run. Look again to read it now.",
        "undoLookAgain": "Look again",

        // undo (shown after "Undo")
        "undoNameFix": "Name fix",
        "undoRename": "Rename",
        "undoMove": "Move",
        "undoRemove": "Remove",

        // messages and errors
        "couldntOpen": "Couldn't open that crate file. {detail}",
        // new (Nov 20, 2026): Import crate file failed, with what to do next.
        "couldntImport": "Couldn't open that crate file. {detail} Choose a .deckie file exported from Deckie Desk; one made by a newer Deckie Desk needs that version to open it.",
        "couldntSave": "Couldn't save the crate file. {detail}",
        "runStopped": "Desk stopped before it finished. {detail} Songs already read are kept.",
        "couldntExport": "Couldn't save the crate file. {detail} Choose another folder, or check that the drive isn't full or locked.",
        "couldntRename": "Couldn't rename the crate. {detail}",
        "couldntDelete": "Couldn't delete the crate. {detail}",
        "nothingToSendYet": "This crate has no songs yet, so there is no crate file to send. Add music first.",
        // new (Nov 21, 2026): Export ended with no file for a reason that is not the DJ's cancel. The chooser gave
        // no folder back; Desk was still busy reading or looking up.
        "exportNoFolder": "Couldn't save the crate file: the folder chooser didn't give Desk a folder. Try again, and choose a folder on this computer, such as Documents.",
        "exportBusy": "Couldn't save the crate file yet: Desk is still busy with the songs. Wait until it has finished, then export again.",
        "exportMessage": "Where the crate file goes. Desk keeps its own; this is a copy.",
        "importMessage": "Choose a crate file (a .deckie file; one made earlier may end in .deckiecrate). Desk keeps a copy; the file you choose is not changed.",
        // new (D32): the engine program could not be started or stopped answering.
        "engineGone": "Part of Desk stopped working. Close Desk and open it again; songs already read are kept.",        // new (D32): this computer has no beat tracker's runtime or model, so music cannot be read.
        "engineMissing": "Desk can't read music on {thisComputer}: part of Desk is missing.",

        // naming a song (research AA, route A; D30, D33). All new, placeholders until the copy audit.
        // new: a music CD in Add music, and while it is read.
        // A music CD in the list: its own title (CD-Text, or what Desk learned of it before), else "Music CD"; then
        // its songs and length, once.
        "musicCDRow.one": "{title}, 1 song, {length}",
        "musicCDRow.other": "{title}, {n} songs, {length}",
        "musicCDNoTitle": "Music CD",
        "musicCDPlaceholder.one": "Music CD, 1 song, {length}",
        "musicCDPlaceholder.other": "Music CD, {n} songs, {length}",
        "askDiscNameTitle": "What's written on the disc?",
        "askDiscNameBody": "Type what's handwritten or printed on its label, such as \"Friday night\". That names the disc, not its songs. Reading carries on meanwhile, and you can change it any time.",
        "lineDiscDamaged": "Song {number}: part of it couldn't be read off the disc and was read as silence",
        "putDiscBack": "Put {read} back in the drive to carry on.",
        // new: the finished screen (letter AA, 3.2).
        "needNameHelp": "They work in Deckie on your iPad as they are. A name makes them easier to find.",
        "discNoNames": "This disc has no names on it.",
        "discDriveNoNames": "The drive gave no names. The disc may have none, or this drive may not pass them on.",
        "discNamed.one": "1 song took its name from the disc.",
        "discNamed.other": "{n} songs took their names from the disc.",
        "discDamaged": "Some of the disc couldn't be read, even on a second try. Desk read those parts as silence.",
        "nameThem": "Name them",
        // new: the list of songs that need a name (letter AA, 3.3).
        "needsNameFilter": "Needs a name ({n})",
        "colWhy": "Why",
        "nameReason.noTitle": "No title",
        "nameReason.noArtist": "No artist",
        "nameReason.guess": "Desk's guess",
        "looksRight": "Looks right",
        "looksRightAll.one": "Looks right: 1 song",
        "looksRightAll.other": "Looks right: all {n}",
        "looksRightHelp": "Keeps Desk's guesses as they are, and takes the songs off this list",
        // new: one song's names (letter AA, 3.4).
        "release": "Release",
        "factNotFound": "not found",
        // new (Nov 20, 2026): under a field that is empty because the file has nothing there.
        "factEmpty": "not in the file",
        "factGuess": "Desk's guess, {from}.",
        "factChecked": "{from}, checked by you",
        "factFrom.tag": "from the file's tags",
        "factFrom.filename": "from the file name",
        "factFrom.folder": "from the folder",
        "factFrom.cue": "from a cue sheet beside the music",
        "factFrom.m3u": "from a playlist beside the music",
        "factFrom.tracklist": "from a tracklist beside the music",
        "factFrom.cdtext": "from the disc",
        "factFrom.disc": "the disc's own name",
        "factFrom.copy": "from a copy in your crate",
        "factFrom.user": "you typed this",
        "factFrom.pasted": "from your list",
        "factFrom.pattern": "from the file name, as you set it",
        "factFrom.playlist": "from a playlist you chose",
        "factFrom.rekordbox-xml": "from rekordbox",
        "factFrom.traktor": "from Traktor",
        "factFrom.engine-dj": "from Engine DJ",
        "factFrom.serato": "from Serato",
        "factFrom.virtualdj": "from VirtualDJ",
        "factFrom.lab": "from the lab",
        "factFrom.other": "from {code}",
        "fileLine": "File: {file}",
        "lengthLine": "Length: {length}",
        "splitOffer": "Split into artist, title and version?",
        "split": "Split",
        "keepAsTyped": "Keep as typed",
        // new (D34): a song's facts beside its names, all sent to the iPad. Placeholders until the copy audit.
        "year": "Year",
        "label": "Label",
        "genre": "Genre",
        "genreHint": "Separate genres with commas",
        "moreFacts": "More about this song",
        "fileTagsHeading": "Also in the file's tags",
        "leftOutLine": "Not sent to the iPad: {what}",
        "leftOut.picture": "pictures",
        "leftOut.binary": "data that isn't text",
        "leftOut.private": "your DJ software's own data",
        "leftOut.too_long": "values too long to send",
        "leftOut.too_many": "values past the first 16",
        "leftOut.over_total": "tags past the limit for one song",
        "leftOut.other": "{code}",
        "factName.release": "Release",
        "factName.release_artist": "Release artist",
        "factName.year": "Year",
        "factName.date": "Date",
        "factName.original_year": "First released",
        "factName.original_date": "First release date",
        "factName.label": "Label",
        "factName.catalog_number": "Catalog number",
        "factName.genre": "Genre",
        "factName.track_number": "Number on the release",
        "factName.track_count": "Songs on the release",
        "factName.disc_number": "Disc number",
        "factName.disc_count": "Discs in the set",
        "factName.composer": "Composer",
        "factName.lyricist": "Lyricist",
        "factName.remixer": "Remixer",
        "factName.producer": "Producer",
        "factName.original_artist": "Original artist",
        "factName.isrc": "ISRC",
        "factName.barcode": "Barcode",
        "factName.bpm_text": "Tempo in the file's tags",
        "factName.key_text": "Key in the file's tags",
        "factName.comment": "Comment",
        "factName.grouping": "Grouping",
        "factName.mood": "Mood",
        "factName.subtitle": "Subtitle",
        "factName.compilation": "Compilation",
        "factName.copyright": "Copyright",
        "factName.language": "Language",
        "factName.other": "{code}",
        // new: Listen (D33; letter AA, 3.7).
        "listen": "Listen",
        "listenTo": "Listen to {title}",
        "pauseSong": "Pause {title}",
        "pause": "Pause",
        "play": "Play",
        "back30": "Back 30 seconds",
        "forward30": "Forward 30 seconds",
        "stopListening": "Stop",
        "listenPosition": "Position in {title}",
        "listenTime": "{position} of {length}",
        "listenGettingReady": "Getting {title} ready…",
        "listenPutBack": "Put {source} back in to listen.",
        "listenCantPlay": "This window can't play {kind} files, and Desk can't turn this one into a kind it can. Listen to it in another program.",
        "listenCouldntPlay": "Couldn't play {title}. {detail}",
        // new (D36): a song's cover in the names panel. Both are read out, not shown: the picture's label, and the
        // label of the empty square a song without one gets. Placeholders until the copy audit.
        "cover": "Cover",
        "noCover": "No cover",
        // new: naming many songs at once, with a preview (letter AA, 3.6).
        "nameTools": "Name songs",
        "namesFromFileNames": "Names from the file names…",
        "pasteList": "Paste a list…",
        "namesFromPlaylist": "Names from a playlist…",
        "toolSongsFrom": "Songs from",
        "patternLabel": "Pattern",
        "patternHelp": "Use {artist}, {title}, {version} and {number} for the parts. Anything else must be in the file name as written.",
        "pasteHelp": "One line a song, in the songs' order: Artist - Title, with any version in brackets after it. A number at the start of a line is left out.",
        "choosePlaylistMessage": "Choose a playlist (.m3u or .m3u8) made from these songs, in the same order.",
        "choosePlaylist": "Choose a playlist…",
        "onlyEmpty": "Fill only what is empty",
        "previewTitle": "Before anything changes",
        "colSong": "Song",
        "colField": "Field",
        "colNow": "Now",
        "colBecomes": "Becomes",
        "colLine": "Line",
        "changeNote.filled": "has a name",
        "changeNote.yours": "yours, kept",
        "changeNote.lengthDiffers": "length differs",
        "countsDiffer": "{songs}, {lines}. Make them match; nothing changes until then.",
        "lines.one": "1 line",
        "lines.other": "{n} lines",
        "listEmpty": "Nothing to line up yet.",
        "patternFitsNone": "The pattern fits none of the file names.",
        "patternFits": "The pattern fits {fits} of {songs}.",
        "lengthsAllMatch": "Every length matches.",
        "lengthsDiffer.one": "1 song's length doesn't match its line. It is left unticked.",
        "lengthsDiffer.other": "{n} songs' lengths don't match their lines. They are left unticked.",
        "playlistNoLengths": "This playlist gives no lengths, so Desk can't check them.",
        "nothingToChange": "Nothing to change: every name here is already as the list has it.",
        "useNames.one": "Use 1 name",
        "useNames.other": "Use {n} names",
        "namesAdded.one": "Names added to 1 song.",
        "namesAdded.other": "Names added to {n} songs.",
        "namesChecked.one": "1 song checked.",
        "namesChecked.other": "{n} songs checked.",
        "undoNames": "Names",
        "undoCheck": "Looks right",

        // new (D36): "Look up songs via MusicBrainz", the one step that uses the internet. All new, placeholders until
        // the copy audit. It is named for its service every time, and its sheet says it is a different kind of step.
        "lookupOne": "Look up via MusicBrainz",
        "lookupMany": "Look up songs via MusicBrainz…",
        "lookupNeedsName.one": "Look up 1 song via MusicBrainz…",
        "lookupNeedsName.other": "Look up {n} songs via MusicBrainz…",
        "lookupDisc": "Look up this disc via MusicBrainz…",
        "lookupSongsFrom": "Songs to look up",
        "lookupChoice.needsName": "The songs that need a name",
        "lookupChoice.selection": "The songs selected",
        "lookupChoice.song": "This song",
        "lookupSheetTitle": "Look up via MusicBrainz",
        "lookupKindLine": "This step uses the internet. Everything else Desk does stays on {thisComputer}.",
        "lookupSendOne": "Desk will send this song's title, artist and release, as written here, to MusicBrainz, a public music encyclopedia.",
        "lookupSendExactly": "Exactly what goes: {what}.",
        "lookupSendOneIsrc": "Desk will send this song's ISRC (the recording's serial number, from its file) to MusicBrainz, a public music encyclopedia, and its title and artist if that finds nothing.",
        "lookupSendOneFileName": "This song has no title, so Desk will send the words of its file name, not where the file is, to MusicBrainz, a public music encyclopedia.",
        "lookupNothingToSendOne": "This song has no title and its file name says nothing, so there is nothing to look it up by. If it is on a music CD, look up the disc.",
        "lookupSendMany.one": "Desk will send the title, artist and release of 1 song to MusicBrainz, a public music encyclopedia. About {duration}.",
        "lookupSendMany.other": "Desk will send the titles, artists and releases of {n} songs to MusicBrainz, a public music encyclopedia, one request a second, so this takes about {duration}.",
        "lookupSendManyIsrc.one": "1 of them has an ISRC, the recording's serial number: that is sent first.",
        "lookupSendManyIsrc.other": "{n} of them have an ISRC, the recording's serial number: that is sent first.",
        "lookupSendManyFileName.one": "1 has no title: the words of its file name are sent instead.",
        "lookupSendManyFileName.other": "{n} have no title: the words of their file names are sent instead.",
        "lookupSendManyNothing.one": "1 has nothing to look it up by and is left out.",
        "lookupSendManyNothing.other": "{n} have nothing to look them up by and are left out.",
        "lookupSendDisc.one": "Desk will send the length of this disc's 1 song to MusicBrainz, a public music encyclopedia, to ask which disc it is.",
        "lookupSendDisc.other": "Desk will send the lengths of this disc's {n} songs to MusicBrainz, a public music encyclopedia, to ask which disc it is.",
        "lookupSendDiscNamed.one": "Desk will send the length of this disc's 1 song to MusicBrainz, a public music encyclopedia, to ask which disc it is; if that finds nothing, the disc's name, “{name}”, too.",
        "lookupSendDiscNamed.other": "Desk will send the lengths of this disc's {n} songs to MusicBrainz, a public music encyclopedia, to ask which disc it is; if that finds nothing, the disc's name, “{name}”, too.",
        "lookupSendLabel": "When a song fits, Desk also asks for the label of its release.",
        "lookupSendNotSent": "The songs themselves are not sent, and nothing else is: not where your files are, no other songs, nothing about {thisComputer}. Nothing changes until you have seen what comes back.",
        "lookupGo": "Look it up",
        "lookupNotNow": "Not now",
        "lookupUnder": "Sends {what} to MusicBrainz.",
        "lookupWhat.title": "the title “{value}”",
        "lookupWhat.artist": "the artist “{value}”",
        "lookupWhat.release": "the release “{value}”",
        "lookupWhat.isrc": "the ISRC {value}",
        "lookupWhat.words": "the words “{value}”",
        // new (Nov 20, 2026): a song's version, should a lookup ever send it (every field a lookup can send has its words).
        "lookupWhat.version": "the version “{value}”",
        "lookupProgressTitle": "Looking up via MusicBrainz",
        "lookupProgress.one": "{done} of {n} song",
        "lookupProgress.other": "{done} of {n} songs",
        "lookupProgressFound.one": "1 found so far",
        "lookupProgressFound.other": "{n} found so far",
        "lookupProgressHelp": "One request a second, as MusicBrainz asks. If you stop, what was found is kept.",
        "lookupStop": "Stop",
        "lookupReviewTitle": "What MusicBrainz says",
        "lookupReviewHelp": "Nothing is changed yet. Tick what to fill in; your own names and facts are never changed.",
        "lookupFound.one": "1 of {asked} found.",
        "lookupFound.other": "{n} of {asked} found.",
        "lookupFound.zero": "None of {asked} found.",
        "lookupNotFound.one": "1 not found: edits and bootlegs often aren't.",
        "lookupNotFound.other": "{n} not found: edits and bootlegs often aren't.",
        "lookupStoppedLine": "Stopped before the end; what was found is here.",
        "lookupNothingOne": "MusicBrainz doesn't know this one. That's usual for edits and bootlegs. The name is yours to give.",
        "lookupOutcome.nothing": "Not found",
        "lookupOutcome.notAsked": "Not looked up: stopped first",
        "lookupOutcome.nothingToSend": "Nothing to look it up by",
        "lookupOutcome.failed": "Couldn't look it up",
        "lookupFailure.noConnection": "Desk couldn't reach MusicBrainz. Check the internet connection, and that a firewall isn't stopping Deckie Desk. Everything else works without it.",
        "lookupFailure.busy": "MusicBrainz is busy right now and asked Desk to wait. Try again in a minute.",
        "lookupFailure.refused": "MusicBrainz didn't take the request.",
        "lookupFailure.badAnswer": "MusicBrainz's answer couldn't be read.",
        "lookupFailure.notOnThisComputer": "Looking up isn't built for {thisComputer} yet. Everything else works.",
        "lookupFailure.stopped": "Stopped.",
        "lookupSeveral": "Several fit: choose one, or none.",
        "lookupNoneFits": "None is the same length as your song: look closely before you use one.",
        "lookupUseThis": "Use this one",
        "lookupUsing": "Using this one",
        "lookupNoneOfThese": "None of these",
        "lookupYourSong": "Your song: {length}",
        "lookupLengthSame": "{length}, same as yours",
        "lookupLengthLonger": "{length}, {difference} longer",
        "lookupLengthShorter": "{length}, {difference} shorter",
        "lookupLengthUnknown": "length not known",
        "lookupNote.live": "live",
        "lookupNote.remix": "a remix",
        "lookupNote.edit": "an edit",
        "lookupNote.djMix": "part of a DJ mix",
        "lookupNote.video": "a music video",
        "lookupNote.versionDiffers": "another version",
        "lookupNote.lengthDiffers": "another length",
        "lookupNote.original": "the original: its year and label are the original's",
        "lookupNote.disc": "this disc",
        "lookupNote.fuzzy": "a disc like this one",
        "lookupNote.byName": "found by the disc's name",
        "lookupNote.other": "{code}",
        "changeNote.yourVersion": "your version stays",
        "changeNote.otherVersion": "another version's",
        "changeNote.original": "the original's",
        // new (D39): a song's name the way a DJ means it, and the lookup's notes for its rules. Placeholders until the
        // copy audit.
        "lookupNote.catalogueWord": "the same record under MusicBrainz's word for its version",
        "lookupNote.sameTake": "the same take, clean or dirty the other way: your song's word stays",
        "lookupNote.notInCatalogue": "no catalogue has this kind of edit: at most its original",
        "lookupNote.fromFolder": "artist from the folder",
        "lookupNote.askedAgain": "found when asked again with free words",
        "changeNote.catalogueWord": "MusicBrainz's word, not yours",
        "changeNote.firstRelease": "where it first came out; your copy's release stays",
        "changeNote.disagree": "the matches disagree",
        "lookupAskedAgain.one": "1 was asked again with free words.",
        "lookupAskedAgain.other": "{n} were asked again with free words.",
        "lyrics": "Clean or dirty",
        "lyrics.clean": "Clean",
        "lyrics.dirty": "Dirty",
        "lyrics.none": "Not said",
        "lyricsHelp": "Only you or the song's own name and tags say this. A lookup never does.",
        "factName.lyrics": "Clean or dirty",
        "factName.original_label": "First label",
        "factFrom.lookup:musicbrainz:original": "from MusicBrainz: the original's",
        "lookupOriginalLine": "Your version stays; these are the original's.",
        "lookupApply.one": "Fill in 1 field",
        "lookupApply.other": "Fill in {n} fields",
        "lookupApplied.one": "Names and facts from MusicBrainz added to 1 song.",
        "lookupApplied.other": "Names and facts from MusicBrainz added to {n} songs.",
        "lookupGenreNote": "Genre isn't taken from MusicBrainz: its genres are for non-commercial use only.",
        "lookupDiscMatch.exact": "MusicBrainz knows this disc.",
        "lookupDiscMatch.fuzzy": "MusicBrainz knows discs like this one: check each song before you use it.",
        "lookupDiscMatch.byName": "Found by the disc's name: check each song before you use it.",
        "lookupDiscMatch.none": "MusicBrainz doesn't know this disc. A burned disc usually isn't known; the names are yours to give.",
        "undoLookup": "Look up",
        "lookupSentLink": "What Desk has sent online",
        "lookupSentTitle": "What Desk has sent online",
        "lookupSentIntro": "Every request Desk has made, kept on {thisComputer}. MusicBrainz sees each request and your network address, as any site you visit does.",
        "lookupSentEmpty": "Desk hasn't sent anything. Nothing is sent unless you look something up.",
        "lookupSentClear": "Clear the list",
        "lookupSentLine": "{kind}: {fields}",
        "lookupSentAnswer": "{time} · {answer}",
        "sentKind.recordingSearch": "Song search",
        "sentKind.isrcSearch": "Search by ISRC",
        "sentKind.disc": "Disc",
        "sentKind.releaseSearch": "Release search",
        "sentKind.release": "Release",
        "sentKind.other": "{code}",
        "sentField.title": "title “{value}”",
        "sentField.artist": "artist “{value}”",
        "sentField.release": "release “{value}”",
        "sentField.words": "words “{value}”",
        "sentField.version": "version “{value}”",
        "sentField.isrc": "ISRC {value}",
        "sentField.discId": "disc id {value}",
        "sentField.toc": "song positions {value}",
        "sentField.releaseId": "id {value}",
        "sentField.tracks": "{value} songs",
        "sentField.other": "{value}",
        "sentAnswer.ok": "answered",
        "sentAnswer.nothing": "nothing found",
        "sentAnswer.busy": "busy, asked again later",
        "sentAnswer.noConnection": "no connection",
        "sentAnswer.refused": "refused",
        "sentAnswer.badAnswer": "answer unreadable",
        "sentAnswer.notOnThisComputer": "not on this computer",
        "sentAnswer.stopped": "stopped",
        "sentAnswer.other": "{code}",
        "factFrom.lookup:musicbrainz": "from MusicBrainz, when you looked it up",
        "colRelease": "Release",
        "colYear": "Year",

        // Words built from parts, and marks (D36, every value a variable): what used to be joined in a view, as one
        // template with named blanks, each spelled exactly as the window showed it. Where the Mac's window and the
        // pages spelled one join differently, each keeps its own entry ("...Mac" is the Mac's).
        "glyph.menu": "▾",
        "glyph.ellipsis": "…",
        "glyph.more": "⋯",
        "glyph.checked": "✓",
        "glyph.folder": "▸ ",
        "glyph.sortUp": " ▲",
        "glyph.sortDown": " ▼",
        "glyph.play": "▶",
        "glyph.notSure": "?",
        "glyph.moveUp": "↑",
        "glyph.moveDown": "↓",
        "back30Short": "−30",
        "forward30Short": "+30",
        "join.places": " · ",
        "join.keyHelp": "; ",
        "join.notes": ", ",
        "join.keysCounts": ", ",
        "join.libraries": ", ",
        "join.leftOut": ", ",
        "join.lookupWhat": ", ",
        "join.lookupNotes": ", ",
        "join.sentFields": ", ",
        "join.alsoIn": ", ",
        "join.wallSong": "  ·  ",
        "join.keysFigure": ", ",
        "join.lookedAgain": " ",
        "join.keyChanges": ", ",
        "join.sections": ", ",
        "join.signatures": ", ",
        "join.damagedFrames": ", ",
        "join.tags": ", ",  // the Mac's tags field splits at commas: keep one
        "keyHelpFirst": "{camelot} {from}",
        "pendingLine": "{stopped} {putBack}",
        "needNameLead": "{needName} ",
        "songsCaption": "{crate}, {songs}",
        "cellLabel": "{column}: {value}",
        "moreFactLine": "{name}: {value}",
        "fileTagLine": "{name}: {value}",
        "lookupUnderLead": "{under} ",
        "lookupScope.need": "{label} ({n})",
        "lookupScope.song": "{label}: {title}",
        "lookupScope.selection": "{label} ({n})",
        "lookupScope.disc": "{label}: {source}",
        "lookupScope.source": "{source} ({songs})",
        "lookupCountLine": "{progress} · {found}",
        "lookupOutcomeFailed": "{outcome}: {failure}",
        "lookupUseThisLabel": "{label}: {title}",
        "lookupCandidateTitle": "{title} ({version})",
        "lookupTickField": "{field}: ",
        "lookupTickBefore": "{before} → ",
        "lookupTickNote": "({note})",
        "lookupTickNoteMac": "  ({note})",
        "toolSongTitle": "{number}  {title}",
        "toolTickLabel": "{field}: {value}",
        "toolChangeNote": "  ({note})",
        "toolChangeNoteMac": "({note})",
        "sourceSongMore": "+{n}",
        "songActionLabel": "{action}: {title}",
        "wheelCell": "{note} {mode}: {songs}",
        "keyWithDoubt": "{key}{doubt}",
        "vocalsWithHeavy": "{vocals}{heavy}",
        "wallLabel": "{title}, {songs}",
        "figureLabel": "{figure}: {text}",
        "askDiscNameBodyAfterTitle": " {body}",
        "copyPlace": "  ({place})",
        "rowKeyText": "{camelot}{name}{doubt}\n{help}",
        "rowKeyName": " ({key} {scale})",
        "sectionAt": "{label} {bar}",
        "damagedAt": "{seconds} s",
        // The twelve home notes, C first, as the run screen's wheel and the engine's key names spell them.
        "noteName.1": "C", "noteName.2": "C#", "noteName.3": "D", "noteName.4": "D#", "noteName.5": "E",
        "noteName.6": "F", "noteName.7": "F#", "noteName.8": "G", "noteName.9": "G#", "noteName.10": "A",
        "noteName.11": "A#", "noteName.12": "B",

        // What the engine says went wrong, shown in the error message's {detail} (D36: the engine's own words).
        "error.noCrate": "no crate {id}",
        "error.noSong": "no song {id}",
        "error.noSongOnDisc": "no song {rel} on the disc",
        "error.noCrateShowing": "no crate with songs is showing",
        "error.noPlaylist": "no playlist given",
        "error.noTool": "no tool {tool}",
        "error.nothingToApply": "there is nothing to apply",
        "error.listDoesNotMatch": "the list does not match the songs yet",
        "error.noLookupToUse": "there is no lookup to use",
        "error.noSongsNoCrateFile": "the crate has no songs yet, so there is no crate file to write",
        // new (Nov 21, 2026): an export told no folder, or one that is not there; whole sentences, as they sit
        // inside couldntExport.
        "error.exportNoFolder": "No folder was chosen.",
        "error.exportFolderNotThere": "The folder {folder} isn't there.",
        "error.notAMusicCD": "{source} is not a music CD Desk has read",
        "error.thatSource": "that source",
        "error.notALibrary": "{file} is not a DJ library Desk reads (a rekordbox XML export, Traktor's collection.nml, Engine DJ's m.db, Serato's database V2 or VirtualDJ's database.xml)",
        "error.notInADrive": "{name} is not in a drive. Put {name} back in to carry on.",
        "error.sourceNameBreaks": "Songs can't be kept under the name {name}, so Desk read nothing. Add the drive or folder again and Desk gives it a name that works.",
        "error.couldNotRead": "{name} could not be read ({detail}). Put {name} back in to carry on.",
        "error.newerHome": "{path} was made by a newer Deckie Desk (format {found}); this one reads format {format}",

        // The file choosers of the Windows and Linux window (desk-shell; Linux's GTK, with its underlined letter).
        "shell.choose": "_Choose",
        "shell.open": "_Open",
        "shell.cancel": "_Cancel",

        // numbers in words
        "seconds.one": "1 second",
        "seconds.other": "{n} seconds",
        "minutes.one": "1 minute",
        "minutes.other": "{n} minutes",
        "durationJoin": "{minutes} {seconds}",

        // new (Nov 18, 2026): a first run on test folders. Placeholders until the copy audit.
        // A song whose title tag and file name name different songs (`name_disagrees`).
        "nameReason.disagree": "Tag and file name differ",
        // What Desk took out of a title as written (`name_notes`).
        "factName.name_notes": "Taken out of the title",
        // Why a file did not go in: decoded, but no steady beat, or too short to be a song.
        "reason.no_beat": "No beat found",
        "reason.too_short": "Too short",
        // Desk without the part that reads music (no ONNX Runtime or no beat model): said at once, on every screen.
        "engineMissingHelp": "Reinstall Desk to put it back. Your crates and crate files are safe.",

        // new (Nov 21, 2026): a crate whose crate file is there and does not read (a save stopped part-way by an
        // earlier Desk). Shown in place of the songs, never as an empty crate; the reader's own words go under
        // "Details". Placeholders until the copy audit.
        "crateUnreadable": "This crate's file could not be read.",
        "crateUnreadableHelp": "Desk still keeps what it worked out for every song, so it can rebuild the crate. Nothing is added to it until then.",
        "crateUnreadableNoRebuild": "Add its music again to bring the songs back: songs Desk has read before go in quickly.",
        "crateUnreadableDetails": "Details",
        "rebuildCrate": "Rebuild this crate",
        "rebuildCrateHelp": "Puts the crate's file right from what Desk kept for each song. A copy of the file as it was is kept.",
        "crateRebuilt.one": "Crate rebuilt: 1 song.",
        "crateRebuilt.other": "Crate rebuilt: {n} songs.",
        "crateRebuiltLeftOut.one": "1 song could not be put back. Add its music again to bring it back.",
        "crateRebuiltLeftOut.other": "{n} songs could not be put back. Add their music again to bring them back.",
        "crateCannotRebuild": "This crate could not be rebuilt. Add its music again to bring the songs back.",
    ]

    /// The words named `key` with `{name}` filled from `values`; the key itself when there are none, so a missing word
    /// shows as its name rather than as nothing.
    public static func text(_ key: String, _ values: [String: String] = [:]) -> String {
        let same = key + sameNameSuffix
        return fill(table[sameName(values) && table[same] != nil ? same : key] ?? key, withComputer(values))
    }

    /// Words that name the crate and what was added to it (`{crate}` with `{read}` or `{source}`) say the name once
    /// when the two are the same name, as when a crate is named after its first folder: "F1 - Names is in the
    /// crate", not "F1 - Names is in F1 - Names". Those words have a second form, `key.same` (for a count,
    /// `key.same.one` and so on), used then. The pages do the same (desk.js `sameName`).
    public static let sameNameSuffix = ".same"

    /// Whether `values` name the crate and what was added with the same name (spaces at the ends and capitals aside).
    public static func sameName(_ values: [String: String]) -> Bool {
        guard let crate = values["crate"], let added = values["read"] ?? values["source"] else { return false }
        func plain(_ s: String) -> String { s.trimmingCharacters(in: .whitespacesAndNewlines).lowercased() }
        return !plain(crate).isEmpty && plain(crate) == plain(added)
    }

    /// The kind of computer this is, for `{thisComputer}`: "mac" on a Mac, "other" on Windows and Linux. The engine
    /// sends it to the pages with the words.
    /// `DECKIE_DESK_COMPUTER=other` (or `mac`) says otherwise, for pictures of the Windows and Linux window made on a
    /// Mac, so they show the words a Windows or Linux DJ sees.
    public static var computerKind: String {
        if let kind = ProcessInfo.processInfo.environment[computerVariable], kind == "mac" || kind == "other" { return kind }
        #if os(macOS)
        return "mac"
        #else
        return "other"
        #endif
    }

    public static let computerVariable = "DECKIE_DESK_COMPUTER"

    /// `values` with `thisComputer` added for the computer of kind `kind`, unless it is given.
    public static func withComputer(_ values: [String: String], kind: String = computerKind) -> [String: String] {
        guard values["thisComputer"] == nil else { return values }
        var v = values
        v["thisComputer"] = table["thisComputer." + kind] ?? table["thisComputer.other"] ?? ""
        return v
    }

    /// The form of `key` for the count `n` (`key.zero` when n is 0 and there is one, `key.one` for 1, else
    /// `key.other`), with `{n}` and `values` filled in.
    public static func count(_ key: String, _ n: Int, _ values: [String: String] = [:]) -> String {
        let key = sameName(values) && table[key + sameNameSuffix + ".other"] != nil ? key + sameNameSuffix : key
        let form = n == 0 && table[key + ".zero"] != nil ? "zero" : (n == 1 ? "one" : "other")
        var v = values
        v["n"] = v["n"] ?? number(n)
        return fill(table[key + "." + form] ?? table[key + ".other"] ?? key, withComputer(v))
    }

    /// A count as this computer's language writes it, with its thousands grouped ("4,812" in English): every count
    /// a word is given goes through here on the Mac and in the engine (the pages do the same with toLocaleString).
    public static func number(_ n: Int) -> String {
        let f = NumberFormatter()
        f.numberStyle = .decimal
        f.locale = Locale.current
        f.usesGroupingSeparator = true
        return f.string(from: NSNumber(value: n)) ?? String(n)
    }

    /// The plain line under a file that didn't go in (`reasonDetail.<code>`), or nil where the heading says it all;
    /// the decoder's own words (`raw`) are for a tooltip. A type not read names the types that are, as the decoder
    /// listed them at the end of its words ("... (WAV, AIFF, MP3, FLAC, AAC)"). desk.js `reasonDetail` says the same.
    public static func reasonDetail(_ code: String, raw: String) -> String? {
        if code == "unsupported" {
            if raw.hasSuffix(")"), let open = raw.lastIndex(of: "(") {
                let types = raw[raw.index(after: open)..<raw.index(before: raw.endIndex)]
                if !types.isEmpty, types.allSatisfy({ $0.isUppercase || $0.isNumber || $0 == "," || $0 == " " }) {
                    return text("reasonDetail.unsupported", ["types": String(types)])
                }
            }
            return text("reasonDetail.unsupportedPlain")
        }
        return table["reasonDetail." + code] != nil ? text("reasonDetail." + code) : nil
    }

    /// A length of time in words, as the lookup's sentence says it: "40 seconds", "3 minutes" (rounded up).
    public static func duration(_ seconds: Int) -> String {
        seconds < 60 ? count("seconds", max(1, seconds)) : count("minutes", (seconds + 59) / 60)
    }

    /// The words of `key` for the engine's code `code` (`key.<code>`), else `key.other` with `{code}` filled in.
    public static func coded(_ key: String, _ code: String) -> String {
        if let t = table[key + "." + code] { return t }
        return fill(table[key + ".other"] ?? code, ["code": code])
    }

    /// A numbered list of words (`prefix.1`, `prefix.2`, ... up to the first gap), in order, with `{thisComputer}`
    /// filled: the run screen's sayings (D37).
    public static func list(_ prefix: String) -> [String] {
        var out: [String] = []
        var i = 1
        while let w = table["\(prefix).\(i)"] { out.append(fill(w, withComputer([:]))); i += 1 }
        return out
    }

    /// The words with their blanks filled. A `{detail}` (what went wrong, in the words of the part that failed) set
    /// between sentences or at the end is made a sentence of its own: a full stop is put after it when it ends with
    /// no mark of its own ("E:/ is not a folder Songs already read are kept." until Nov 25, 2026), and an empty one
    /// leaves no double space. One inside brackets is left as it is. desk.js `fill` does the same.
    public static func fill(_ template: String, _ values: [String: String]) -> String {
        guard template.contains("{"), !values.isEmpty else { return template }
        var out = ""
        var rest = Substring(template)
        while let open = rest.firstIndex(of: "{") {
            out += rest[..<open]
            let after = rest[rest.index(after: open)...]
            if let close = after.firstIndex(of: "}"), let v = values[String(after[..<close])] {
                let name = after[..<close]
                rest = after[after.index(after: close)...]
                if name == "detail", rest.isEmpty || rest.first == " " {
                    let d = sentence(v)
                    if d.isEmpty {
                        if rest.first == " " { rest = rest.dropFirst() } else if out.hasSuffix(" ") { out.removeLast() }
                    }
                    out += d
                } else {
                    out += v
                }
            } else {
                out += "{"
                rest = after
            }
        }
        return out + rest
    }

    /// `text` as a sentence of its own in a longer message: trimmed, with a full stop after it unless it already
    /// ends with one, a question or exclamation mark, or an ellipsis.
    public static func sentence(_ text: String) -> String {
        let t = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard let last = t.last else { return "" }
        return ".!?…".contains(last) ? t : t + "."
    }

    /// The table as JSON with its keys sorted, as the engine sends it to the pages.
    public static var json: Data {
        let e = JSONEncoder()
        e.outputFormatting = [.sortedKeys]
        return (try? e.encode(table)) ?? Data("{}".utf8)
    }
}
