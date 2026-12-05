import Foundation
import DeckieBooth

extension DeskWords {
    /// The one list: Desk's words (`baseTable`, DeskWords.swift) with the listening mode's beside them, and the words
    /// Booth says about what it hears and picks, shared with the iPad app (`BoothWords`, DeckieBooth, D42). A name in
    /// two keeps Desk's.
    public static let table: [String: String] = baseTable.merging(boothTable) { desk, _ in desk }
        .merging(BoothWords.table) { desk, _ in desk }

    /// The listening mode's words (research booth-in-desk, step 1), kept apart so the two lists change without
    /// meeting. The mode's name, "Booth", is decided (D43, Nov 21, 2026); the rest is provisional until the owner decides
    /// (the input's label, the nothing-heard line and the microphone sentence especially). Sentence case, "songs" not
    /// "tracks", no "AI".
    /// The REC chip's words for a recording state (D49; `DeskBooth.Recording.state`): "REC 0:12:34", "REC paused",
    /// "REC waiting", "cannot record", "not recording", "REC off". The pages' booth.js says the same from the same keys.
    public static func recordingChip(_ state: String, seconds: Double) -> String {
        switch state {
        case "recording": return text("booth.rec.recording", ["time": SetLog.clock(seconds)])
        case "paused", "waiting", "cannot", "notRecording", "off": return text("booth.rec." + state)
        default: return text("booth.rec.waiting")
        }
    }

    static let boothTable: [String: String] = [
        // The switch in the top bar into the mode and out of it. The name is decided: "Booth" (D43).
        "booth.mode": "Booth",
        "booth.modeHelp": "Listen to the music playing and name each song from this crate",
        "booth.leave": "Back to songs",
        "booth.title": "Listening with {crate}",
        // The input chooser (provisional label), and its default input.
        "booth.input": "Listen with",
        "booth.inputDefault": "{name} (the usual one)",
        "booth.noInputs": "No microphone or other input found",
        "booth.level": "Level",
        "booth.tryAgain": "Try again",
        // The state line.
        "booth.state.starting": "Getting ready…",
        "booth.state.index": "Getting {crate} ready to listen: {percent}%",
        "booth.state.listening": "Listening",
        // The nothing-heard line (provisional).
        "booth.state.nothingHeard": "Listening. Nothing heard yet from {crate}.",
        // new (Nov 21, 2026): the same, once a song from the crate has been named in this listening ("yet" no longer
        // fits).
        "booth.state.nothingNow": "Listening. Nothing from {crate} is playing right now.",
        // new (Nov 21, 2026): the input is on but gives no sound, or almost none, for several seconds (DeskBooth's
        // noSound): said in place of the nothing-heard line, so the DJ checks the input, not the crate.
        "booth.state.noSound": "No sound is coming from this input. Check that the microphone is on and allowed, or pick another input.",
        "booth.state.stopped": "Not listening",
        "booth.waits": "Listening waits while Desk reads music.",
        "booth.silent": "No sound is reaching Desk. Check the input is plugged in, and that {thisComputer} lets Desk use the microphone.",
        // Why listening stopped, by code (DeckieCapture's CaptureError and DeskBooth's).
        "booth.error.noInput": "No microphone or other input found. Plug one in, or choose another.",
        "booth.error.notAllowed": "Desk isn’t allowed to use the microphone on {thisComputer}. Allow it in the privacy settings, then try again.",
        "booth.error.busy": "Another program is using this input. Close it, or choose another.",
        "booth.error.gone": "The input stopped. It may have been unplugged.",
        "booth.error.noSystem": "Desk can’t reach the sound on {thisComputer}.",
        "booth.error.noPrints": "No song in this crate can be named from its sound yet. Add the music again to fix that.",
        "booth.error.index": "Desk couldn’t get this crate ready to listen.",
        "booth.error.other": "Listening stopped.",
        // The song card: its tempo, key and place, from the crate.
        "booth.tempo": "{bpm} BPM",
        "booth.key": "Key {camelot}",
        "booth.place": "{place} of {length}",
        // new (Nov 21, 2026, step 2): the song on screen is the iPad's (the shared switching rule), so it can stay while
        // nothing is heard for a moment, and another song can be heard under it. Provisional, as the iPad's are.
        "booth.notHeard": "Not heard just now",
        "booth.paused": "Paused",
        "booth.alsoHearing": "Also hearing: {song}",
        // new (Nov 21, 2026, step 2): the picks for the song on screen.
        // The picks' group, as the iPad names it (step 3, Nov 21, 2026; was "Picks for this song (a first look)").
        "booth.picksTitle": "Picks",
        "booth.picksNone": "No picks for this song in this crate yet.",
        "booth.picksMore": "{n} more in the crate",
        // new (Nov 21, 2026, step 3): the designed Booth screen. Provisional, as the rest of the mode's words.
        // The screen's heading is the mode's name, with the crate under it ("Listening with {crate}", above).
        "booth.heading": "Booth",
        "booth.nowPlaying": "Now playing",
        // Said to a screen reader when a new song comes up (once, not each second).
        "booth.announce": "Now playing: {song}",
        // The song card before a song is named (the iPad's "Listening…" and its help line).
        "booth.waitingTitle": "Listening…",
        "booth.waitingHelp": "A song shows up after a few seconds of music.",
        // Stopped by the DJ, still in the mode: the microphone is off until Start listening.
        "booth.stopListening": "Stop listening",
        "booth.startListening": "Start listening",
        "booth.stoppedHelp": "The microphone is off. Start listening when the music is playing.",
        // The song's pitch as the deck shows it ("Pitch +3.2%"), and the time left in it.
        "booth.pitch": "Pitch {pitch}%",
        "booth.left": "{time} left",
        // The iPad's More group (the rest of the shortlist), and the picks' place before a song is on screen.
        "booth.moreTitle": "More",
        "booth.picksWait": "Picks for the song playing show up here.",
        // The Shuffle dial (the iPad's): its name, its value, and what it does.
        "booth.shuffle": "Shuffle",
        "booth.percent": "{n}%",
        "booth.shuffleHelp": "At 0% the best matches come in order; at 100% the shortlist is shuffled. Moving it rolls the picks again.",
        // First use: a crate with no songs, and one with only a few.
        "booth.emptyCrate": "There are no songs in {crate} yet. Add music to it, and Booth can name what is playing.",
        "booth.fewSongs": "{crate} has only {n} songs, so there are few picks. Add more music for more to choose from.",
        // Between the parts of one line (a pick's facts, the song's notes): "120 BPM · 10B · blend".
        "booth.join": " · ",
        // The microphone permission sentence (provisional): the Mac shows it when it asks (NSMicrophoneUsageDescription
        // in desk-app/project.yml and desk-shell's Info.plist carry these words; BoothTests checks they agree).
        // Changed Dec 5, 2026 (D49): Booth records each set on this computer unless the DJ switches that off.
        "booth.micPermission": "Deckie Desk listens through the microphone to name the song playing from your crate, and records each set on this computer unless you switch that off. Nothing it hears is sent anywhere.",
        // new (Dec 5, 2026, D49): the set recording. The REC chip beside the listening controls says what the recording
        // is doing now (the iPad's words), and is read out as "Set recording".
        "booth.rec.label": "Set recording",
        "booth.rec.recording": "REC {time}",
        "booth.rec.paused": "REC paused",
        "booth.rec.waiting": "REC waiting",
        "booth.rec.cannot": "cannot record",
        "booth.rec.notRecording": "not recording",
        "booth.rec.off": "REC off",
        // Its menu.
        "booth.rec.pause": "Pause recording, keep listening",
        "booth.rec.resume": "Resume recording",
        "booth.rec.each": "Record each set",
        "booth.rec.open": "Open the Sets folder",
        "booth.rec.where": "Each set is saved on this computer only, in {folder}.",
        // Why the set is not being recorded, said under the controls while it lasts. Listening goes on.
        "booth.rec.why.diskFull": "The set is not being recorded: the disk is nearly full. Listening goes on.",
        "booth.rec.why.writeFailed": "The set is not being recorded: Desk could not write to the file. Listening goes on.",
        "booth.rec.why.cannotBegin": "The set is not being recorded: Desk could not make its file in the Sets folder. Listening goes on.",
        // The line the first time Booth is switched on, and its button.
        "booth.rec.notice": "Desk records the set while it listens: the sound, and a list of the songs it named. The recording stays on this computer, in {folder}. To stop recording, switch off Record each set in the REC menu.",
        "booth.rec.noticeOk": "OK",
    ]
}
