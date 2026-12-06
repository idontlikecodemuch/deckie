import Foundation
import DeckieBooth
import DeckieCapture
import DeckieCrate
import CMediaFoundation
#if canImport(AVFoundation)
import AVFoundation
#endif

// Booth in Desk records each set (D49, Dec 5, 2026), as Deckie on the iPad does: the sound from the one input that
// feeds recognition goes to an audio file, with the set's log and tracklist beside it (DeckieBooth's `SetLog`, shared
// with the iPad's recorder, so a reader of one reads the other).
//
// The audio: on the Mac, AAC at 128 kbps in an ADTS stream (".aac"), as on the iPad: it plays in ordinary players and
// keeps everything up to the last buffer if Desk quits or the computer loses power. On Windows the same, through
// Windows' own AAC encoder (Media Foundation, opened at run time by CMediaFoundation, beside the reader; decided Dec 5,
// 2026), at 44.1 or 48 kHz. Where that encoder is missing (an "N" edition, a server without the media features) or
// will not take the input, and on Linux, 16-bit WAV (".wav"), its sizes written after every buffer so a sudden stop
// leaves a file that opens; the reason is noted once in the set's log. No library is added, and none with a GPL or
// LGPL licence. A WAV file stops at 4 GB, so a set longer than
// that (about six hours of 48 kHz stereo) carries on in "<name> 2.wav", said in the log.
//
// Recording never holds recognition up: each block of sound is handed to the recorder's own queue and written there.
// If the queue falls far behind (a very slow disk), blocks are counted as skipped rather than kept waiting in memory.

/// Where Booth's set recordings go, and the DJ's two settings about them.
public enum DeskSets {
    /// Overrides the folder (tests and manual runs; nothing is then written to the user's Music folder).
    public static let folderVariable = "DECKIE_SETS_FOLDER"
    /// Overrides the audio format: "wav" or "aac" (tests run both writers on a Mac).
    public static let audioVariable = "DECKIE_SETS_AUDIO"
    /// A test switch: the AAC encoder counts as missing, so the recording falls back to WAV as on a PC without it.
    public static let noEncoderVariable = "DECKIE_SETS_NO_ENCODER"

    private static let switchLock = NSLock()
    nonisolated(unsafe) private static var switchedOff = false
    /// The encoder counts as missing: `DECKIE_SETS_NO_ENCODER` in the environment, or set by a test.
    static var encoderSwitchedOff: Bool {
        get {
            switchLock.lock(); defer { switchLock.unlock() }
            return switchedOff || ProcessInfo.processInfo.environment[noEncoderVariable] != nil
        }
        set { switchLock.lock(); switchedOff = newValue; switchLock.unlock() }
    }

    /// `DECKIE_SETS_FOLDER` when set, else Music/Deckie/Sets in the user's own Music folder (the system's Music
    /// folder: ~/Music on the Mac, the Music folder Windows names, XDG_MUSIC_DIR or ~/Music on Linux). On Windows, a
    /// Music folder that OneDrive keeps (its contents leave the computer) is not used: the Music folder in the user's
    /// own profile is used instead. Not made here: the recorder makes it on first use.
    ///
    /// A desk run in a storage of its own (`DECKIE_DESK_HOME`: tests, pictures, manual checks) records into "Sets" there
    /// unless `DECKIE_SETS_FOLDER` says otherwise, so such a run never writes to the user's Music folder.
    public static func folder(environment: [String: String] = ProcessInfo.processInfo.environment) -> URL {
        if let p = environment[folderVariable], !p.isEmpty {
            return URL(fileURLWithPath: (p as NSString).expandingTildeInPath, isDirectory: true)
        }
        if let p = environment[DeskHome.environmentVariable], !p.isEmpty {
            return URL(fileURLWithPath: (p as NSString).expandingTildeInPath, isDirectory: true).appendingPathComponent("Sets", isDirectory: true)
        }
        let home = FileManager.default.homeDirectoryForCurrentUser
        let found = FileManager.default.urls(for: .musicDirectory, in: .userDomainMask).first ?? home.appendingPathComponent("Music")
        #if os(Windows)
        let music = leavesTheComputer(found.path, environment: environment) ? home.appendingPathComponent("Music", isDirectory: true) : found
        #else
        let music = found
        #endif
        return music.appendingPathComponent("Deckie", isDirectory: true).appendingPathComponent("Sets", isDirectory: true)
    }

    /// A folder OneDrive keeps: under one of the folders OneDrive says it syncs, or with a "OneDrive" part in its path.
    static func leavesTheComputer(_ path: String, environment: [String: String]) -> Bool {
        let p = path.replacingOccurrences(of: "\\", with: "/").lowercased()
        for k in ["OneDrive", "OneDriveConsumer", "OneDriveCommercial"] {
            if let r = environment[k], !r.isEmpty, p.hasPrefix(r.replacingOccurrences(of: "\\", with: "/").lowercased()) { return true }
        }
        return p.split(separator: "/").contains { $0.hasPrefix("onedrive") }
    }

    /// The DJ's settings, kept in Desk's storage (`booth-sets.json`): whether each set is recorded (on until switched
    /// off), and whether the first-use line about it has been seen.
    public struct Settings: Codable, Sendable, Equatable {
        public var recordEachSet: Bool
        public var noticeSeen: Bool
        public init(recordEachSet: Bool = true, noticeSeen: Bool = false) { self.recordEachSet = recordEachSet; self.noticeSeen = noticeSeen }
    }
    public static let settingsFile = "booth-sets.json"

    public static func settings(_ home: DeskHome) -> Settings {
        JSONFile.read(Settings.self, from: home.root.appendingPathComponent(settingsFile)) ?? Settings()
    }
    public static func save(_ s: Settings, _ home: DeskHome) {
        try? DeckieFiles.createDirectory(home.root)
        try? JSONFile.write(s, to: home.root.appendingPathComponent(settingsFile))
    }

    /// The audio format this computer records in.
    public enum Audio: String, Sendable { case aac, wav }
    public static func audio(environment: [String: String] = ProcessInfo.processInfo.environment) -> Audio {
        if let v = environment[audioVariable], let a = Audio(rawValue: v.lowercased()) { return a }
        #if canImport(AVFoundation) || os(Windows)
        return .aac
        #else
        return .wav
        #endif
    }

    /// Bytes free where `folder` is (nil when the system will not say).
    public static func freeBytes(_ folder: URL) -> Int64? {
        #if os(macOS)
        if let v = try? folder.resourceValues(forKeys: [.volumeAvailableCapacityForImportantUsageKey]).volumeAvailableCapacityForImportantUsage { return v }
        #endif
        let a = try? FileManager.default.attributesOfFileSystem(forPath: folder.path)
        return (a?[.systemFreeSize] as? NSNumber)?.int64Value
    }
}

/// One set's recording: the audio file, its log and its tracklist. Every call returns at once; the work is done on the
/// recorder's own queue, in the order called.
public final class DeskSetRecorder: @unchecked Sendable {
    /// What the recording is doing: `waiting` (for sound: none has come yet, or the input gives none just now),
    /// `recording`, `paused` (by the DJ; listening goes on), `cannot` (it stopped: `reason` says why, `diskFull`,
    /// `writeFailed` or `cannotBegin`), `ended`.
    public struct State: Sendable, Equatable {
        public var state: String
        public var seconds: Double
        /// The audio file's name, once made.
        public var file: String?
        public var reason: String?
    }

    /// Stop recording below this many bytes free (half a gigabyte: an hour of WAV is about 0.6 GB, so the DJ's
    /// computer is never filled by a set).
    public static let defaultMinimumFree: Int64 = 512 << 20
    /// Blocks of sound waiting to be written before more are skipped (about 10 s of sound in typical blocks).
    static let mostWaiting = 1000
    /// The biggest a WAV file's sound may grow before the set carries on in the next file (under 4 GB).
    static let wavLimit: UInt64 = 0xFFFF_FFFF - (64 << 20)

    public let folder: URL
    public let baseName: String
    private let audio: DeskSets.Audio
    private let minimumFree: Int64
    private let freeBytes: @Sendable (URL) -> Int64?
    private let started = Date()
    private let q = DispatchQueue(label: "deckie.desk.recorder")
    /// Called on the recorder's queue when the recording stops by itself (`cannot`).
    private let stoppedItself: @Sendable (State) -> Void

    // On the queue:
    private var file: SetAudioFile?
    private var parts: [String] = []
    private var format: SoundFormat?
    private var tally = RecordingTally(sampleRate: 44100)
    private var log: SetLog.Log?
    private var notes: [SetLog.Note] = []
    private var state = "waiting"
    private var reason: String?
    private var waitingSince: Date?
    private var waitingWhy = ""
    private var sinceCheck = 0.0
    private var lastEntryId: String?
    private var done = false

    // Under `lock`, read on the audio thread.
    private let lock = NSLock()
    private var waitingBlocks = 0
    private var pausedFlag = false

    /// `folder`: where the set goes (`DeskSets.folder()`), made when the first sound comes. Nothing is written until
    /// then; a recording that never hears sound leaves no file.
    public init(folder: URL, audio: DeskSets.Audio = DeskSets.audio(), minimumFree: Int64 = DeskSetRecorder.defaultMinimumFree,
                freeBytes: @escaping @Sendable (URL) -> Int64? = DeskSets.freeBytes, date: Date = Date(),
                stoppedItself: @escaping @Sendable (State) -> Void = { _ in }) {
        self.folder = folder; self.audio = audio; self.minimumFree = minimumFree; self.freeBytes = freeBytes
        self.stoppedItself = stoppedItself
        baseName = SetLog.baseName(date)
    }

    public var current: State {
        q.sync { State(state: state, seconds: tally.seconds, file: parts.first, reason: reason) }
    }
    /// Waits until everything handed over so far is written (tests).
    public func settle() { q.sync {} }
    public var counts: RecordingTally { q.sync { tally } }

    public var paused: Bool {
        get { lock.lock(); defer { lock.unlock() }; return pausedFlag }
        set {
            lock.lock(); pausedFlag = newValue; lock.unlock()
            q.async { [self] in
                guard !done, state != "cannot" else { return }
                if newValue { state = "paused" } else if state == "paused" { state = waitingSince != nil || file == nil ? "waiting" : "recording" }
                addNote(newValue ? "recording paused by the DJ; listening goes on" : "recording resumed")
                writeLog()
            }
        }
    }

    /// A block of sound, interleaved, from the audio thread: handed to the queue and written there.
    public func append(_ samples: [Float], _ f: SoundFormat) {
        lock.lock()
        let isPaused = pausedFlag
        let full = waitingBlocks >= Self.mostWaiting
        if !full { waitingBlocks += 1 }
        lock.unlock()
        q.async { [self] in
            if !full { lock.lock(); waitingBlocks -= 1; lock.unlock() }
            guard !done, state != "cannot" else { return }
            if file == nil { begin(f); guard file != nil else { return } }
            if isPaused { tally.paused += 1; return }
            if full { problem(tally.skip("the disk could not keep up")); return }
            write(samples, f)
        }
    }

    /// The input gives no sound just now (`true`), or gives sound again (`false`): a gap, noted in the log with its
    /// length when it ends (the file has the silence the input gave, if any).
    public func waiting(_ on: Bool, why: String = "the input gave no sound") {
        let now = Date()
        q.async { [self] in
            guard !done else { return }
            if on {
                guard waitingSince == nil else { return }
                waitingSince = now; waitingWhy = why
                if state == "recording" { state = "waiting" }
            } else {
                endGap(at: now)
                if state == "waiting", file != nil { state = "recording" }
            }
        }
    }

    private func endGap(at now: Date) {
        guard let since = waitingSince else { return }
        waitingSince = nil
        let s = now.timeIntervalSince(since)
        tally.gaps += 1; tally.gapSeconds += s
        guard log != nil else { return }
        addNote(SetLog.gapText(seconds: s, why: waitingWhy))
        writeLog()
    }

    /// A line about the recording itself in the set's log.
    public func note(_ text: String) {
        q.async { [self] in guard log != nil, !done else { return }; addNote(text); writeLog() }
    }

    /// The song Booth shows: a new song adds an entry and a tracklist line; the same song again refreshes its pitch and
    /// confidence. `song` is the song in one line for the tracklist ("Title – Artist").
    public func song(id: String, title: String, artist: String, location: String, song line: String, pitch: Double, pitchKind: String,
                     confidence: Double, keyLock: Bool?, newSong: Bool) {
        let now = Date()
        q.async { [self] in
            guard !done, log != nil else { return }
            let at = tally.seconds
            let e = SetLog.Entry(time: ISO8601DateFormatter().string(from: now), at: (at * 10).rounded() / 10, id: id, title: title,
                                 artist: artist, location: location, pitch: (pitch * 10).rounded() / 10, pitchKind: pitchKind,
                                 confidence: (confidence * 100).rounded() / 100, keyLock: keyLock, heardBy: "deckie")
            if !newSong, lastEntryId == id, var u = log?.entries.last {
                u.pitch = e.pitch; u.pitchKind = e.pitchKind; u.confidence = max(u.confidence, e.confidence)
                if keyLock != nil { u.keyLock = keyLock }
                let n = log?.entries.count ?? 1; log?.entries[n - 1] = u
            } else if lastEntryId != id {
                log?.entries.append(e)
                lastEntryId = id
                let clock = DateFormatter.localizedString(from: now, dateStyle: .none, timeStyle: .short)
                SetLog.append(SetLog.trackLine(at: at, clock: clock, location: location, song: line, pitch: pitch, pitchKind: pitchKind),
                              to: url(" tracklist.txt"))
            }
            writeLog()
        }
    }

    /// Ends the recording: its summary into the log, a last line into the tracklist, and the file closed (every block
    /// handed over before is written first). How it went; nil when no file was ever made.
    @discardableResult
    public func finish() -> RecordingTally? {
        q.sync {
            guard !done else { return nil }
            endGap(at: Date())
            let made = log != nil
            close()
            done = true
            if state != "cannot" { state = "ended" }
            return made ? tally : nil
        }
    }

    // MARK: on the queue

    private func url(_ suffix: String) -> URL { folder.appendingPathComponent(baseName + suffix) }

    /// The first sound: the folder, the audio file, the log and the tracklist made.
    private func begin(_ f: SoundFormat) {
        let kept = min(2, max(1, f.channels))
        do {
            try DeckieFiles.createDirectory(folder)
            if let free = freeBytes(folder), free < minimumFree { stop("diskFull", "the disk is nearly full"); return }
            file = try openAudio(part: 1, rate: f.rate, channels: kept)
        } catch {
            stop("cannotBegin", "\(error)"); return
        }
        format = f
        tally = RecordingTally(sampleRate: Double(f.rate))
        let iso = ISO8601DateFormatter().string(from: started)
        var l = SetLog.Log(started: iso, audioFile: parts[0], hearing: "deckie")
        l.recordedBy = "Deckie Desk"
        log = l
        if f.channels > 2 { addNote("the input has \(f.channels) channels; inputs 1–2 are recorded, 3–\(f.channels) are left out") }
        if pausedFlagNow { state = "paused" } else { state = waitingSince != nil ? "waiting" : "recording" }
        try? Data(SetLog.header(started: iso, audioFile: parts[0]).utf8).write(to: url(" tracklist.txt"), options: .atomic)
        writeLog()
    }

    private var pausedFlagNow: Bool { lock.lock(); defer { lock.unlock() }; return pausedFlag }

    private func openAudio(part: Int, rate: Int, channels: Int) throws -> SetAudioFile {
        let stem = part == 1 ? baseName : "\(baseName) \(part)"
        if audio == .aac {
            do {
                if DeskSets.encoderSwitchedOff {
                    throw DeskError("the AAC encoder is switched off for a test (\(DeskSets.noEncoderVariable))")
                }
                #if canImport(AVFoundation)
                let a: SetAudioFile = try AACSetFile(folder.appendingPathComponent(stem + ".aac"), rate: rate, channels: channels)
                #else
                let a: SetAudioFile = try MFAACSetFile(folder.appendingPathComponent(stem + ".aac"), rate: rate, channels: channels)
                #endif
                parts.append(stem + ".aac")
                return a
            } catch {
                // No encoder, or one that will not take this input: WAV, said in the log once it exists.
                notes.append(SetLog.Note(time: ISO8601DateFormatter().string(from: Date()), at: 0, text: "AAC could not be used (\(error)); recorded as WAV"))
            }
        }
        let w = try WAVSetFile(folder.appendingPathComponent(stem + ".wav"), rate: rate, channels: channels)
        parts.append(stem + ".wav")
        return w
    }

    private func write(_ samples: [Float], _ f: SoundFormat) {
        guard let file, let first = format else { return }
        guard f == first else { problem(tally.skip("the input changed its format")); return }
        let ch = max(1, f.channels), keep = file.channels, frames = samples.count / ch
        guard frames > 0 else { return }
        var out = [Float](repeating: 0, count: frames * keep)
        if ch == keep { out = Array(samples.prefix(frames * ch)) }
        else { for i in 0..<frames { for c in 0..<keep { out[i * keep + c] = samples[i * ch + min(c, ch - 1)] } } }
        do {
            if file.full(adding: frames) {
                file.close()
                let next = try openAudio(part: parts.count + 1, rate: f.rate, channels: keep)
                self.file = next
                log?.moreAudioFiles = Array(parts.dropFirst())
                addNote("the set carries on in \(parts.last ?? "")")
                writeLog()
            }
            try self.file?.write(out, frames: frames)
            if tally.wrote(frames) { addNote("recording writes again"); writeLog() }
        } catch {
            _ = tally.fail("\(error)")
            stop("writeFailed", "\(error)")
            return
        }
        sinceCheck += Double(frames) / Double(f.rate)
        if sinceCheck >= 5 {
            sinceCheck = 0
            if let free = freeBytes(folder), free < minimumFree { stop("diskFull", "the disk is nearly full") }
        }
    }

    private func problem(_ began: String?) {
        guard let began else { return }
        addNote("recording problem: " + began)
        writeLog()
    }

    /// The recording stops by itself (disk nearly full, the file will not take the sound, or it could not begin):
    /// what was recorded is closed properly and listening goes on.
    private func stop(_ code: String, _ detail: String) {
        guard state != "cannot" else { return }
        if log != nil { addNote("recording stopped: \(detail); listening goes on") }
        close()
        state = "cannot"; reason = code
        stoppedItself(State(state: state, seconds: tally.seconds, file: parts.first, reason: code))
    }

    private func close() {
        if log != nil {
            log?.notes = notes
            log?.summary = SetLog.Summary(tally)
            writeLog()
            SetLog.append(SetLog.endedLine(tally), to: url(" tracklist.txt"))
        }
        file?.close()
        file = nil
    }

    private func addNote(_ text: String) {
        notes.append(SetLog.Note(time: ISO8601DateFormatter().string(from: Date()), at: (tally.seconds * 10).rounded() / 10, text: text))
        log?.notes = notes
    }

    private func writeLog() {
        guard var l = log else { return }
        l.notes = notes.isEmpty ? nil : notes
        let enc = JSONEncoder(); enc.outputFormatting = [.prettyPrinted, .sortedKeys]
        if let d = try? enc.encode(l) { try? DeckieFiles.write(d, to: url(" log.json")) }
    }
}

/// The audio file a set is written to.
protocol SetAudioFile: AnyObject {
    var channels: Int { get }
    /// True when `frames` more would not fit in this file.
    func full(adding frames: Int) -> Bool
    func write(_ interleaved: [Float], frames: Int) throws
    func close()
}

/// 16-bit PCM WAV, its two sizes written after every block, so a sudden stop leaves a file that opens with everything
/// written up to then.
final class WAVSetFile: SetAudioFile {
    let channels: Int
    private let handle: FileHandle
    private var dataBytes: UInt64 = 0
    private var closed = false

    init(_ url: URL, rate: Int, channels: Int) throws {
        self.channels = channels
        guard FileManager.default.createFile(atPath: url.path, contents: Self.header(rate: rate, channels: channels, dataBytes: 0)) else {
            throw DeskError("could not make \(url.lastPathComponent)")
        }
        handle = try FileHandle(forWritingTo: url)
        _ = try handle.seekToEnd()
    }

    static func header(rate: Int, channels: Int, dataBytes: UInt32) -> Data {
        var d = Data()
        func u32(_ v: UInt32) { withUnsafeBytes(of: v.littleEndian) { d.append(contentsOf: $0) } }
        func u16(_ v: UInt16) { withUnsafeBytes(of: v.littleEndian) { d.append(contentsOf: $0) } }
        d.append(contentsOf: Array("RIFF".utf8)); u32(36 &+ dataBytes); d.append(contentsOf: Array("WAVE".utf8))
        d.append(contentsOf: Array("fmt ".utf8)); u32(16); u16(1); u16(UInt16(channels)); u32(UInt32(rate))
        u32(UInt32(rate * channels * 2)); u16(UInt16(channels * 2)); u16(16)
        d.append(contentsOf: Array("data".utf8)); u32(dataBytes)
        return d
    }

    func full(adding frames: Int) -> Bool { dataBytes + UInt64(frames * channels * 2) > DeskSetRecorder.wavLimit }

    func write(_ interleaved: [Float], frames: Int) throws {
        var pcm = [Int16](repeating: 0, count: frames * channels)
        for i in 0..<pcm.count {
            let s = max(-1, min(1, interleaved[i]))
            pcm[i] = Int16((s * 32767).rounded()).littleEndian
        }
        try pcm.withUnsafeBytes { try handle.write(contentsOf: Data($0)) }
        dataBytes += UInt64(pcm.count * 2)
        // The sizes, so the file is whole as it stands.
        let size = UInt32(dataBytes)
        try handle.seek(toOffset: 4)
        try handle.write(contentsOf: withUnsafeBytes(of: (36 &+ size).littleEndian) { Data($0) })
        try handle.seek(toOffset: 40)
        try handle.write(contentsOf: withUnsafeBytes(of: size.littleEndian) { Data($0) })
        _ = try handle.seekToEnd()
    }

    func close() {
        guard !closed else { return }
        closed = true
        try? handle.synchronize()
        try? handle.close()
    }
}

#if canImport(AVFoundation)
/// AAC at 128 kbps in an ADTS stream, as the iPad records: it plays in ordinary players, and a stream keeps every
/// buffer written up to a sudden stop (an .m4a would be unreadable until closed).
final class AACSetFile: SetAudioFile {
    let channels: Int
    private var file: AVAudioFile?
    private let format: AVAudioFormat

    init(_ url: URL, rate: Int, channels: Int) throws {
        self.channels = channels
        let settings: [String: Any] = [AVFormatIDKey: kAudioFormatMPEG4AAC, AVSampleRateKey: Double(rate),
                                       AVNumberOfChannelsKey: channels, AVEncoderBitRateKey: 128_000]
        let f = try AVAudioFile(forWriting: url, settings: settings, commonFormat: .pcmFormatFloat32, interleaved: false)
        file = f
        format = f.processingFormat
    }

    func full(adding frames: Int) -> Bool { false }

    func write(_ interleaved: [Float], frames: Int) throws {
        guard let file, let b = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(frames)),
              let data = b.floatChannelData else { throw DeskError("no buffer") }
        b.frameLength = AVAudioFrameCount(frames)
        for c in 0..<channels { let p = data[c]; for i in 0..<frames { p[i] = interleaved[i * channels + c] } }
        try file.write(from: b)
    }

    func close() {
        if #available(macOS 15.0, *) { file?.close() }
        file = nil
    }
}
#endif

/// AAC-LC at 128 kbps in an ADTS stream through Windows' own AAC encoder (Media Foundation, through CMediaFoundation,
/// opened at run time; decided Dec 5, 2026): the shape the Mac and the iPad write. Each block's frames are written as
/// soon as the encoder gives them, so a sudden stop keeps all but the frame or two it holds. The encoder takes 44.1 and
/// 48 kHz, mono or stereo; anything else, or no encoder at all, throws, and the recorder writes WAV. Compiled
/// everywhere (the shim says "not available" off Windows), used on Windows.
final class MFAACSetFile: SetAudioFile {
    let channels: Int
    private var encoder: OpaquePointer?
    private let handle: FileHandle
    private var closed = false

    /// The rates Windows' AAC encoder takes.
    static let rates: Set<Int> = [44100, 48000]

    init(_ url: URL, rate: Int, channels: Int) throws {
        self.channels = channels
        guard Self.rates.contains(rate) else { throw DeskError("Windows' AAC encoder takes 44.1 or 48 kHz sound, not \(rate) Hz") }
        var e: OpaquePointer?
        var message = [CChar](repeating: 0, count: 256)
        let code = deckie_mf_aac_open(UInt32(rate), UInt32(channels), 16_000, &e, &message, message.count)
        guard code == 0, let e else { throw DeskError(Self.text(message)) }
        guard FileManager.default.createFile(atPath: url.path, contents: nil), let h = try? FileHandle(forWritingTo: url) else {
            deckie_mf_aac_close(e)
            throw DeskError("could not make \(url.lastPathComponent)")
        }
        encoder = e
        handle = h
    }

    static func text(_ message: [CChar]) -> String {
        String(decoding: message.prefix { $0 != 0 }.map { UInt8(bitPattern: $0) }, as: UTF8.self)
    }

    func full(adding frames: Int) -> Bool { false }

    func write(_ interleaved: [Float], frames: Int) throws {
        guard let encoder else { throw DeskError("the encoder is closed") }
        var pcm = [Int16](repeating: 0, count: frames * channels)
        for i in 0..<pcm.count { pcm[i] = Int16((max(-1, min(1, interleaved[i])) * 32767).rounded()) }
        var out = deckie_mf_bytes()
        var message = [CChar](repeating: 0, count: 256)
        let code = pcm.withUnsafeBufferPointer { deckie_mf_aac_encode(encoder, $0.baseAddress, UInt32(frames), &out, &message, message.count) }
        defer { deckie_mf_bytes_free(&out) }
        guard code == 0 else { throw DeskError(Self.text(message)) }
        try emit(out)
    }

    private func emit(_ out: deckie_mf_bytes) throws {
        guard out.count > 0, let bytes = out.bytes else { return }
        try handle.write(contentsOf: Data(bytes: bytes, count: out.count))
    }

    func close() {
        guard !closed else { return }
        closed = true
        if let encoder {
            var out = deckie_mf_bytes()
            var message = [CChar](repeating: 0, count: 256)
            if deckie_mf_aac_finish(encoder, &out, &message, message.count) == 0 { try? emit(out) }
            deckie_mf_bytes_free(&out)
            deckie_mf_aac_close(encoder)
        }
        encoder = nil
        try? handle.synchronize()
        try? handle.close()
    }
}
