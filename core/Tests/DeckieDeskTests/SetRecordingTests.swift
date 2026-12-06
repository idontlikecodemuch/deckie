import Foundation
import Testing
import DeckieBooth
import DeckieCapture
import DeckieDecode
import DeckieTestSupport
@testable import DeckieDesk

/// Booth in Desk records each set (D49): the sound of the one input, the log of the songs shown and the tracklist, in
/// a folder of the test's own (never the user's Music folder). Generated songs, as BoothTests uses; no audio is added.
@Suite(.serialized, .timeLimit(.minutes(2))) struct SetRecordingTests {
    static func folder(_ name: String) throws -> URL { try scratch(name).appendingPathComponent("Sets", isDirectory: true) }

    /// Where AAC is recorded: the Mac (AVFoundation) and Windows (Media Foundation); Linux records WAV.
    static var aacHere: Bool {
        #if canImport(AVFoundation) || os(Windows)
        return true
        #else
        return false
        #endif
    }

    /// An AAC recording that fell back to WAV here is said loudly and fails: on Windows it means the encoder is missing
    /// on this machine, and AAC there is unverified.
    static func requireAAC(_ log: SetLog.Log, _ what: String) {
        guard !log.audioFile.hasSuffix(".aac") else { return }
        let why = (log.notes ?? []).map(\.text).first { $0.hasPrefix("AAC could not be used") } ?? "no reason noted"
        print("SET RECORDING AAC NOT MADE ON THIS MACHINE (\(what)): \(why). AAC recording is unverified here.")
        Issue.record("AAC was asked for and \(log.audioFile) was written instead: \(why)")
    }

    static func files(_ folder: URL) -> [String] { ((try? FileManager.default.contentsOfDirectory(atPath: folder.path)) ?? []).sorted() }

    static func log(_ folder: URL) throws -> SetLog.Log {
        let name = try #require(files(folder).first { $0.hasSuffix(" log.json") })
        return try JSONDecoder().decode(SetLog.Log.self, from: Data(contentsOf: folder.appendingPathComponent(name)))
    }

    static func audio(_ folder: URL) throws -> URL {
        let name = try #require(files(folder).first { $0.hasSuffix(".aac") || $0.hasSuffix(".wav") })
        return folder.appendingPathComponent(name)
    }

    /// Two songs and a blend between them, then a third: the audio is as long as the sound given and opens; the log
    /// has one entry per song shown, in order, at times inside the recording; the tracklist a line for each.
    @Test(arguments: [DeskSets.Audio.wav, .aac]) func aSetOfSongsWithABlendIsRecordedWithItsLog(_ audio: DeskSets.Audio) throws {
        if audio == .aac && !Self.aacHere { return }
        let (home, id, crate) = try BoothTests.home("rec-set-\(audio.rawValue)", songs: 5, scored: true)
        let sets = try Self.folder("rec-set-files-\(audio.rawValue)")
        let a = BoothTests.sound(song: 2, from: 5, seconds: 12), b = BoothTests.sound(song: 4, from: 3, seconds: 14)
        // A four-second blend: the end of one fading under the start of the other (stereo, 48 kHz).
        let blend = 4 * 48000 * 2
        var mixed = Array(a.dropLast(blend))
        for i in 0..<blend { let w = Float(i) / Float(blend); mixed.append(a[a.count - blend + i] * (1 - w) + b[i] * w) }
        mixed += b.dropFirst(blend)
        mixed += BoothTests.sound(song: 1, from: 6, seconds: 12)
        let source = SampleSource(samples: mixed, format: SoundFormat(rate: 48000, channels: 2))
        let events = BoothTests.Events()
        let booth = DeskBooth(crate: crate, indexAt: home.shelf.file(DeskBooth.indexFile, of: id), source: source, shuffle: 0,
                              recordInto: sets, recordAs: audio, out: events.add)
        booth.start()
        try #require(booth.waitUntilStarted(within: BoothTests.started) && source.waitUntilPlayed(within: BoothTests.started))
        booth.finishReading()
        booth.stop()

        let shown = events.all.compactMap { e -> String? in if case let .playing(p) = e, p.newSong { return p.song?.id }; return nil }
        #expect(shown.count >= 2, "\(shown)")
        let log = try Self.log(sets)
        #expect(log.entries.map(\.id) == shown, "one entry per song shown: \(log.entries.map(\.id)) against \(shown)")
        #expect(log.entries.first?.title == "Song 2" && log.entries.first?.artist == "Generated" && log.entries.first?.heardBy == "deckie")
        #expect(log.entries.first?.location == "in the crate")
        let seconds = Double(mixed.count / 2) / 48000
        let ats = log.entries.map(\.at)
        #expect(ats == ats.sorted() && ats.allSatisfy { $0 >= 0 && $0 <= seconds }, "\(ats)")
        #expect(log.recordedBy == "Deckie Desk" && log.hearing == "deckie")
        let summary = try #require(log.summary)
        #expect(abs(summary.seconds - seconds) < 0.11 && summary.buffersFailed == 0 && !summary.nothingRecorded, "\(summary)")
        if audio == .aac { Self.requireAAC(log, "the set with a blend") }
        #expect(log.audioFile.hasSuffix("." + audio.rawValue) && log.audioFile.hasPrefix("Deckie set "))

        // Read back with Desk's own reader (Core Audio on the Mac, Media Foundation on Windows).
        let file = try Self.audio(sets)
        let decoded = try AudioDecoder.decode(file)
        #expect(decoded.channelCount == 2 && decoded.sampleRate == 48000)
        let off = decoded.frames - mixed.count / 2
        let bytes = ((try? FileManager.default.attributesOfItem(atPath: file.path))?[.size] as? NSNumber)?.doubleValue ?? 0
        print("SET RECORDING \(audio.rawValue.uppercased()) read back: \(decoded.frames) frames for \(mixed.count / 2) recorded "
              + "(\(off) frames off), \(Int(bytes)) bytes for \(seconds) s = \(String(format: "%.1f", bytes / seconds * 3600 / 1e6)) MB per hour")
        // WAV exactly; AAC within three frames of 1,024 samples (the encoder's lead-in and the last frame's padding:
        // Windows' encoder came back 256 samples long on Dec 5, 2026, the Mac's 2,304, its lead-in being 2,112).
        #expect(abs(off) <= (audio == .wav ? 0 : 3 * 1024), "\(decoded.frames) frames against \(mixed.count / 2)")
        let list = try String(contentsOf: sets.appendingPathComponent(log.audioFile.replacingOccurrences(of: "." + audio.rawValue, with: " tracklist.txt")),
                              encoding: .utf8)
        #expect(list.hasPrefix("Deckie set recorded ") && list.contains("audio: \(log.audioFile)"))
        #expect(list.components(separatedBy: " · Song ").count - 1 == shown.count, "\(list)")
        #expect(list.contains("Song 2 – Generated") && list.contains("ended: 0:00:"))
        // The chip's last word: listening stopped, so not recording.
        let last = events.all.compactMap { e -> DeskBooth.Recording? in if case let .recording(r) = e { return r }; return nil }.last
        #expect(last?.state == "notRecording")
    }

    /// Paused blocks are counted and left out; resumed, the recording carries on in the same file.
    @Test func pauseAndResumeLeaveOutWhatCameBetween() throws {
        let sets = try Self.folder("rec-pause")
        let r = DeskSetRecorder(folder: sets, audio: .wav)
        let second = [Float](repeating: 0.1, count: 44100)
        let f = SoundFormat(rate: 44100, channels: 1)
        r.append(second, f)
        r.paused = true
        r.append(second, f); r.append(second, f)
        r.settle()
        #expect(r.current.state == "paused")
        r.paused = false
        r.append(second, f)
        r.settle()
        #expect(r.current.state == "recording")
        let t = try #require(r.finish())
        #expect(t.paused == 2 && abs(t.seconds - 2) < 1e-9)
        #expect(try AudioDecoder.decode(try Self.audio(sets)).frames == 2 * 44100)
        let notes = (try Self.log(sets).notes ?? []).map(\.text)
        #expect(notes.contains { $0.contains("paused") } && notes.contains { $0.contains("resumed") })
    }

    /// Recording switched off: listening goes on and nothing is written.
    @Test func recordingOffRecordsNothing() throws {
        let (home, id, crate) = try BoothTests.home("rec-off", songs: 3)
        let sets = try Self.folder("rec-off-files")
        let source = SampleSource(samples: BoothTests.sound(song: 1, from: 5, seconds: 6), format: SoundFormat(rate: 48000, channels: 2))
        let events = BoothTests.Events()
        let booth = DeskBooth(crate: crate, indexAt: home.shelf.file(DeskBooth.indexFile, of: id), source: source, recordInto: nil, out: events.add)
        booth.start()
        try #require(booth.waitUntilStarted(within: BoothTests.started) && source.waitUntilPlayed(within: BoothTests.started))
        booth.finishReading()
        #expect(booth.recording.state == "off")
        booth.stop()
        #expect(!events.heard.isEmpty)
        #expect(!FileManager.default.fileExists(atPath: sets.path))
    }

    /// A sudden stop (Desk quits, the power goes): nothing is closed, yet the audio opens with everything written and
    /// the log is valid JSON with the song in it.
    @Test(arguments: [DeskSets.Audio.wav, .aac]) func aSuddenStopLeavesAFileThatOpensAndAValidLog(_ audio: DeskSets.Audio) throws {
        if audio == .aac && !Self.aacHere { return }
        let sets = try Self.folder("rec-sudden-\(audio.rawValue)")
        let r = DeskSetRecorder(folder: sets, audio: audio)
        let f = SoundFormat(rate: 48000, channels: 2)
        let sound = BoothTests.sound(song: 1, from: 2, seconds: 3)
        for k in stride(from: 0, to: sound.count, by: 4800) { r.append(Array(sound[k..<min(sound.count, k + 4800)]), f) }
        r.song(id: "song1", title: "Song 1", artist: "Generated", location: "in the crate", song: "Song 1 – Generated", pitch: 0,
               pitchKind: "", confidence: 0.9, keyLock: nil, newSong: true)
        r.settle()
        // A copy of the files as they are on disk now, as if the program had stopped here.
        let copy = try Self.folder("rec-sudden-copy-\(audio.rawValue)")
        try FileManager.default.copyItem(at: sets, to: copy)
        let log = try Self.log(copy)
        if audio == .aac { Self.requireAAC(log, "the sudden stop") }
        #expect(log.entries.map(\.id) == ["song1"] && log.summary == nil)
        let decoded = try AudioDecoder.decode(try Self.audio(copy))
        #expect(decoded.duration > (audio == .wav ? 2.999 : 2.5), "\(decoded.duration)")
        r.finish()
    }

    /// The AAC encoder missing (switched off for the test, as on a Windows "N" edition): the set is recorded as WAV and
    /// the log says why, once; listening and the log are as before.
    @Test func noEncoderFallsBackToWAVAndSaysWhy() throws {
        let sets = try Self.folder("rec-no-encoder")
        DeskSets.encoderSwitchedOff = true
        defer { DeskSets.encoderSwitchedOff = false }
        let r = DeskSetRecorder(folder: sets, audio: .aac)
        let f = SoundFormat(rate: 48000, channels: 2)
        for _ in 0..<10 { r.append([Float](repeating: 0.1, count: 9600), f) }
        r.settle()
        #expect(r.current.state == "recording")
        r.finish()
        let log = try Self.log(sets)
        #expect(log.audioFile.hasSuffix(".wav"), "\(log.audioFile)")
        let notes = (log.notes ?? []).map(\.text).filter { $0.hasPrefix("AAC could not be used") }
        #expect(notes == ["AAC could not be used (the AAC encoder is switched off for a test (DECKIE_SETS_NO_ENCODER)); recorded as WAV"], "\(notes)")
        #expect(try AudioDecoder.decode(try Self.audio(sets)).frames == 48000)
    }

    /// Windows' encoder takes 44.1 and 48 kHz; another rate is WAV, said why. Off Windows the writer says Media
    /// Foundation is not there.
    @Test func windowsWriterSaysWhatItWillNotTake() throws {
        let folder = try Self.folder("rec-mf")
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        #expect(throws: DeskError.self) { try MFAACSetFile(folder.appendingPathComponent("a.aac"), rate: 22050, channels: 2) }
        #if os(Windows)
        for (rate, ch) in [(44100, 1), (44100, 2), (48000, 1), (48000, 2)] {
            let url = folder.appendingPathComponent("tone \(rate) \(ch).aac")
            let w: MFAACSetFile
            do { w = try MFAACSetFile(url, rate: rate, channels: ch) } catch {
                print("SET RECORDING AAC NOT MADE ON THIS MACHINE (\(rate) Hz, \(ch) ch): \(error). AAC recording is unverified here.")
                Issue.record("Windows' AAC encoder would not open at \(rate) Hz, \(ch) channels: \(error)")
                continue
            }
            let frames = rate * 2
            let tone = (0..<frames * ch).map { i in Float(0.3 * sin(Double(i / ch) * 2 * .pi * 440 / Double(rate))) }
            try w.write(tone, frames: frames)
            w.close()
            let back = try AudioDecoder.decode(url)
            print("SET RECORDING AAC \(rate) Hz \(ch) ch: \(back.frames) frames read back for \(frames) written, "
                  + "\(back.sampleRate) Hz, \(back.channelCount) ch")
            #expect(back.sampleRate == rate && back.channelCount == ch)
            #expect(abs(back.frames - frames) <= 2 * 1024 + 64, "\(back.frames) against \(frames)")
        }
        #else
        #expect(throws: DeskError.self) { try MFAACSetFile(folder.appendingPathComponent("b.aac"), rate: 48000, channels: 2) }
        #endif
    }

    /// A stretch with no sound is a gap in the log, with its length.
    @Test func aStretchWithNoSoundIsAGapInTheLog() throws {
        let sets = try Self.folder("rec-gap")
        let r = DeskSetRecorder(folder: sets, audio: .wav)
        let f = SoundFormat(rate: 44100, channels: 1)
        r.append([Float](repeating: 0.1, count: 4410), f)
        r.waiting(true, why: "the input gave no sound")
        r.settle()
        #expect(r.current.state == "waiting")
        Thread.sleep(forTimeInterval: 1.1)
        r.waiting(false)
        r.append([Float](repeating: 0.1, count: 4410), f)
        r.settle()
        #expect(r.current.state == "recording")
        let t = try #require(r.finish())
        #expect(t.gaps == 1 && t.gapSeconds >= 1)
        let notes = (try Self.log(sets).notes ?? []).map(\.text)
        #expect(notes.contains { $0.hasPrefix("gap of 1 s with no sound: the input gave no sound") }, "\(notes)")
    }

    /// The disk nearly full: the recording stops cleanly (its files closed, the log summed up), says why, and takes no
    /// more sound; at the start it makes no file at all.
    @Test func aNearlyFullDiskStopsTheRecordingCleanly() throws {
        let sets = try Self.folder("rec-full")
        final class Free: @unchecked Sendable { var bytes: Int64 = 10 << 30 }
        let free = Free()
        let told = BoothTests.Events()
        let r = DeskSetRecorder(folder: sets, audio: .wav, freeBytes: { _ in free.bytes }, stoppedItself: { s in told.add(.recording(.init(state: s.state, reason: s.reason))) })
        let f = SoundFormat(rate: 8000, channels: 1)
        r.append([Float](repeating: 0.1, count: 8000), f)
        r.settle()
        free.bytes = 1 << 20
        for _ in 0..<6 { r.append([Float](repeating: 0.1, count: 8000), f) }
        r.settle()
        #expect(r.current.state == "cannot" && r.current.reason == "diskFull")
        #expect(told.all.count == 1)
        let log = try Self.log(sets)
        #expect(log.summary != nil && (log.notes ?? []).contains { $0.text.contains("nearly full") })
        let frames = try AudioDecoder.decode(try Self.audio(sets)).frames
        #expect(frames == 5 * 8000, "written up to the check, then nothing")
        #expect(r.finish() != nil)

        let empty = try Self.folder("rec-full-start")
        let none = DeskSetRecorder(folder: empty, audio: .wav, freeBytes: { _ in 1 })
        none.append([Float](repeating: 0.1, count: 800), f)
        none.settle()
        #expect(none.current.state == "cannot" && Self.files(empty).isEmpty)
    }

    @Test func theSettingsAreKeptAndTheFolderIsMusicDeckieSets() throws {
        let home = DeskHome(root: try scratch("rec-settings"))
        #expect(DeskSets.settings(home) == DeskSets.Settings(recordEachSet: true, noticeSeen: false))
        DeskSets.save(DeskSets.Settings(recordEachSet: false, noticeSeen: true), home)
        #expect(DeskSets.settings(home) == DeskSets.Settings(recordEachSet: false, noticeSeen: true))
        #expect(DeskSets.folder(environment: ["DECKIE_SETS_FOLDER": "/tmp/x"]).path == "/tmp/x")
        #expect(DeskSets.folder(environment: ["DECKIE_DESK_HOME": "/tmp/desk"]).path == "/tmp/desk/Sets")
        let standard = DeskSets.folder(environment: [:]).path
        #expect(standard.hasSuffix("/Music/Deckie/Sets"), "\(standard)")
        #expect(DeskSets.leavesTheComputer("C:\\Users\\dj\\OneDrive\\Music", environment: [:]))
        #expect(DeskSets.leavesTheComputer("D:\\Sync\\Music", environment: ["OneDrive": "D:\\Sync"]))
        #expect(!DeskSets.leavesTheComputer("C:\\Users\\dj\\Music", environment: ["OneDrive": "C:\\Users\\dj\\OneDrive"]))
    }

    /// The protocol, by addition: a window that never asks about recording still listens as before (and the set is
    /// recorded, in the stand-in's folder in Desk's storage); the new requests read and change the setting, pause and
    /// resume, and give the folder; `booth.recording` says what the recording does.
    @Test func theProtocolAddsRecordingAndAnOlderWindowStillListens() throws {
        let (home, id, _) = try BoothTests.home("rec-protocol", songs: 4)
        let out = Lines()
        let p = DeskProtocol(home: home, output: out.add, makeRun: AddMusicTests.noRun, analysisCheck: {})
        let sound = BoothTests.sound(song: 1, from: 5, seconds: 7, rate: 44100, stereo: false)
        p.makeSoundSource = { name in SampleSource(name: name ?? "Stand-in", samples: sound, format: SoundFormat(rate: 44100, channels: 1)) }
        p.start()
        #expect(out.wait { ($0["event"] as? String) == "state" } != nil)
        let sets = home.root.appendingPathComponent("Sets")

        // An older window: listen, hear, stop; nothing else asked.
        p.handle(line: #"{"id": 1, "type": "booth.listen", "crate": "\#(id)"}"#)
        #expect(out.wait { ($0["re"] as? Int) == 1 }?["ok"] as? Bool == true)
        #expect(out.wait(seconds: 30) { ($0["event"] as? String) == "booth.playing" && $0["song"] is [String: Any] } != nil)
        #expect(out.wait(seconds: 10) { ($0["event"] as? String) == "booth.recording" && $0["state"] as? String == "recording" } != nil)
        p.handle(line: #"{"id": 2, "type": "booth.stop"}"#)
        #expect(out.wait { ($0["re"] as? Int) == 2 }?["ok"] as? Bool == true)
        #expect(try Self.log(sets).entries.map(\.id) == ["song1"])

        // The new requests.
        p.handle(line: #"{"id": 3, "type": "booth.recordSettings"}"#)
        let read = try #require(out.wait { ($0["re"] as? Int) == 3 })
        #expect(read["on"] as? Bool == true && read["noticeSeen"] as? Bool == false && read["folder"] as? String == sets.path)
        p.handle(line: #"{"id": 4, "type": "booth.recordSettings", "on": false, "noticeSeen": true}"#)
        let changed = try #require(out.wait { ($0["re"] as? Int) == 4 })
        #expect(changed["on"] as? Bool == false && changed["noticeSeen"] as? Bool == true)
        #expect((changed["recording"] as? [String: Any])?["state"] as? String == "off")
        #expect(DeskSets.settings(home) == DeskSets.Settings(recordEachSet: false, noticeSeen: true))
        p.handle(line: #"{"id": 5, "type": "booth.recordPause", "paused": true}"#)
        #expect(out.wait { ($0["re"] as? Int) == 5 }?["listening"] as? Bool == false)
        p.handle(line: #"{"id": 6, "type": "booth.recordPause"}"#)
        #expect(((out.wait { ($0["re"] as? Int) == 6 })?["error"] as? [String: Any])?["code"] as? String == "bad_request")
        p.handle(line: #"{"id": 7, "type": "booth.openSets"}"#)
        #expect(out.wait { ($0["re"] as? Int) == 7 }?["path"] as? String == sets.path)

        // Off: listening records nothing more.
        let before = Self.files(sets)
        p.handle(line: #"{"id": 8, "type": "booth.listen", "crate": "\#(id)"}"#)
        #expect(out.wait(seconds: 30) { ($0["event"] as? String) == "booth.picks" } != nil)
        p.handle(line: #"{"id": 9, "type": "booth.stop"}"#)
        #expect(out.wait { ($0["re"] as? Int) == 9 }?["ok"] as? Bool == true)
        #expect(Self.files(sets) == before)
    }
}
