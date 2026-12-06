import Foundation

// A set recording's log, shared by the iPad app's recorder (deck-app SetRecorder.swift) and Desk's (DeckieDesk
// DeskSetRecorder.swift), so a reader of one reads the other (D49, Dec 5, 2026). Plain Swift, no audio: the audio file
// is each recorder's own. Fields are only ever added, never renamed; a new one is optional and left out when unknown.
//
//   "<name> log.json"        `SetLog.Log`, rewritten whole after every change (always valid JSON)
//   "<name> tracklist.txt"   a header, one line appended per song (`SetLog.trackLine`), a last line when it ends
//
// `<name>` is "Deckie set <yyyy-MM-dd HH-mm-ss>" (`SetLog.baseName`).

public enum SetLog {
    /// One song in the set, logged when it is shown.
    public struct Entry: Codable, Sendable, Equatable {
        public var time: String          // wall clock, ISO 8601
        public var at: Double            // seconds into the recording
        public var id: String
        public var title: String
        public var artist: String
        public var location: String      // "CD1 Singalongs / 6 - 125-129 / 08", or "in House" for a song with no source
        public var pitch: Double         // detected deck pitch %
        public var pitchKind: String     // "", "vinyl", "master tempo"
        public var confidence: Double
        // new (D35), left out when not known; a reader that does not know them ignores them
        public var keyLock: Bool?        // whether the deck seemed to hold the key (Deckie's reading)
        public var heardBy: String?      // "deckie" or "apple": the recogniser whose reading this is

        public init(time: String, at: Double, id: String, title: String, artist: String, location: String, pitch: Double,
                    pitchKind: String, confidence: Double, keyLock: Bool? = nil, heardBy: String? = nil) {
            self.time = time; self.at = at; self.id = id; self.title = title; self.artist = artist; self.location = location
            self.pitch = pitch; self.pitchKind = pitchKind; self.confidence = confidence; self.keyLock = keyLock; self.heardBy = heardBy
        }
    }

    /// A line in the set's log about the recording itself.
    public struct Note: Codable, Sendable, Equatable {
        public var time: String; public var at: Double; public var text: String
        public init(time: String, at: Double, text: String) { self.time = time; self.at = at; self.text = text }
    }

    /// How the recording went, written into the log when it ends.
    public struct Summary: Codable, Sendable, Equatable {
        public var seconds: Double; public var buffersWritten: Int; public var buffersSkipped: Int; public var buffersFailed: Int
        public var buffersPaused: Int
        public var gaps: Int; public var gapSeconds: Double; public var nothingRecorded: Bool
        public init(_ t: RecordingTally) {
            seconds = (t.seconds * 10).rounded() / 10; buffersWritten = t.written; buffersSkipped = t.skipped
            buffersFailed = t.failed; buffersPaused = t.paused; gaps = t.gaps; gapSeconds = t.gapSeconds.rounded()
            nothingRecorded = t.nothingRecorded
        }
    }

    /// Desk's log (the iPad's has the same fields and, in compare mode, its `compare`; each reads the other).
    public struct Log: Codable, Sendable {
        public var started: String; public var audioFile: String; public var entries: [Entry]
        public var hearing: String?
        public var notes: [Note]?
        public var summary: Summary?
        /// new (D49, Desk): which program recorded it ("Deckie Desk"), and the further audio files when a long set was
        /// continued in a second (a WAV file stops at 4 GB); nil on the iPad and for one file.
        public var recordedBy: String?
        public var moreAudioFiles: [String]?
        public init(started: String, audioFile: String, entries: [Entry] = [], hearing: String? = nil) {
            self.started = started; self.audioFile = audioFile; self.entries = entries; self.hearing = hearing
        }
    }

    /// "Deckie set 2026-12-05 21-30-00": a set's name, from when it began (local time).
    public static func baseName(_ date: Date = Date()) -> String {
        let f = DateFormatter(); f.locale = Locale(identifier: "en_US_POSIX"); f.dateFormat = "yyyy-MM-dd HH-mm-ss"
        return "Deckie set \(f.string(from: date))"
    }

    /// "1:02:03": hours, minutes, seconds.
    public static func clock(_ s: Double) -> String { let t = Int(max(0, s)); return String(format: "%d:%02d:%02d", t / 3600, t / 60 % 60, t % 60) }

    /// The tracklist's first lines.
    public static func header(started: String, audioFile: String) -> String { "Deckie set recorded \(started)\naudio: \(audioFile)\n\n" }

    /// One song's tracklist line: "00:12:34  9:41 PM  CD1 / House / 08 · Song – Artist  (pitch +1.2% vinyl)".
    /// `song` is the song as one line says it (its name and artist, or its place and "no name yet").
    public static func trackLine(at seconds: Double, clock wall: String, location: String, song: String, pitch: Double, pitchKind: String) -> String {
        let t = Int(max(0, seconds))
        let p = abs(pitch) < 0.25 ? "pitch ±0" : String(format: "pitch %+.1f%%", pitch) + (pitchKind.isEmpty ? "" : " " + pitchKind)
        return String(format: "%02d:%02d:%02d", t / 3600, t / 60 % 60, t % 60) + "  \(wall)  \(location) · \(song)  (\(p))\n"
    }

    /// The tracklist's last line.
    public static func endedLine(_ t: RecordingTally) -> String {
        "\n" + (t.nothingRecorded ? "ended: nothing was recorded (the audio file is empty)" : "ended: \(clock(t.seconds)) recorded") + "\n"
    }

    /// "in House" for a song with no source (its folder; "the crate" when it has none), else
    /// "Stick 3 / House / 04".
    public static func location(source: String?, folder: String, number: Int?) -> String {
        guard let s = source else { return "in " + (folder.isEmpty ? "the crate" : folder) }
        return s + (folder.isEmpty ? "" : " / " + folder) + (number.map { String(format: " / %02d", $0) } ?? "")
    }

    /// A note's text for the end of a stretch with no sound.
    public static func gapText(seconds: Double, why: String) -> String {
        String(format: "gap of %.0f s with no sound: %@; the recording carries on", seconds, why)
    }

    /// Appends text to a file (the tracklist); nothing when it cannot.
    public static func append(_ text: String, to url: URL) {
        guard let h = try? FileHandle(forWritingTo: url) else { return }
        _ = try? h.seekToEnd()
        try? h.write(contentsOf: Data(text.utf8))
        try? h.close()
    }
}

/// A set recording's counts, and what they say: how long was recorded, whether anything was, and the problem now if
/// there is one. Plain numbers, so it is tested without a file (DeckTests/AudioInputTests, DeckieDeskTests).
public struct RecordingTally: Equatable, Sendable {
    public var sampleRate: Double
    /// Samples written to the file (one channel's count).
    public private(set) var frames: Int64 = 0
    public private(set) var written = 0, skipped = 0, failed = 0
    /// Buffers left out while the DJ paused the recording (not a problem).
    public var paused = 0
    /// Stretches with no sound (a call, an input changing), and their length.
    public var gaps = 0, gapSeconds = 0.0
    /// The problem now: set by a buffer skipped or failed, cleared by the next one written.
    public private(set) var trouble: String?

    public init(sampleRate: Double) { self.sampleRate = sampleRate }

    /// Seconds recorded (pauses and gaps excluded).
    public var seconds: Double { sampleRate > 0 ? Double(frames) / sampleRate : 0 }
    /// Nothing at all reached the file.
    public var nothingRecorded: Bool { frames == 0 }

    /// A buffer written; true when this ends a problem.
    public mutating func wrote(_ n: Int) -> Bool {
        written += 1; frames += Int64(n)
        defer { trouble = nil }
        return trouble != nil
    }
    /// A buffer that could not be made to fit; the problem's words when this starts one (nil if one is going on).
    public mutating func skip(_ why: String) -> String? { skipped += 1; return begin(why) }
    /// A buffer the file would not take; the same.
    public mutating func fail(_ why: String) -> String? { failed += 1; return begin(why) }
    private mutating func begin(_ why: String) -> String? {
        guard trouble == nil else { return nil }
        trouble = why
        return why
    }
}
