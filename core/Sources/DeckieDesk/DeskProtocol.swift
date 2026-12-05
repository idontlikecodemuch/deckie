import Foundation
import DeckieCrate
import DeckieBuild
import DeckieEngine
import DeckieDecode
import DeckieDisc
import DeckieLookup
import DeckieCapture

/// The engine side of Desk's messages (docs/architecture/desk-protocol.md): requests in, one per line, replies and
/// events out, one per line. `deckie-desk-engine` is this with standard input and output; a test can drive it in the
/// same process or, as the protocol's tests do, as a child program.
///
/// Requests are handled one at a time on the caller's thread; a run goes on a thread of its own and sends its events
/// from there, so every output line goes through one lock.
public final class DeskProtocol: @unchecked Sendable {
    public static let version = 2

    /// Writes one message (a JSON object, no line feed).
    public typealias Output = @Sendable (Data) -> Void
    /// Makes the run for a crate and a request; the engine program's makes one with no signer (there is no
    /// recognition signature maker on Windows and Linux) and the portable print.
    public typealias RunMaker = @Sendable (DeskHome, String, RunRequest) -> DeskRun

    let session: DeskSession
    let output: Output
    let makeRun: RunMaker
    let environment: [String: String]
    let analysis: (ready: Bool, detail: String?)
    private let lock = NSLock()
    private let outLock = NSLock()
    private var running = false
    private var runThreadDone: DispatchSemaphore?
    /// The source a music CD's run is adding, while it goes (for the name the DJ gives it meanwhile).
    private var runningDisc: String?
    /// The run going, for Stop; and whether Stop was asked.
    private var currentRun: DeskRun?
    private var stopping = false
    /// The count going before a large read (`add.count`), for Cancel.
    private var counting: DeskAddMusic.CountStop?
    /// Opens a music CD by its location; a test gives a stand-in.
    public var openMusicCD: @Sendable (String) throws -> MusicCD = { try MusicCDs.open($0) }
    /// The drives holding a music CD now (the environment's stand-ins, when it names some).
    var listMusicCDs: () -> [MusicCDs.Found] { { [environment] in MusicCDs.list(environment: environment) } }
    /// Listening (DeskProtocol+Booth.swift): the mode's listener while it goes, and the source for an input by name
    /// (nil: the system's input or `DECKIE_BOOTH_SOUND`'s stand-in; a test gives its own).
    var booth: DeskBooth?
    public var makeSoundSource: (@Sendable (String?) throws -> SoundSource)?
    /// The system's inputs as `booth.inputs` lists them (a test gives a stand-in), and the seconds the system's sound is
    /// given to answer it or to open an input (`SoundInputs.answerWithin`; a test gives less).
    public var listSoundInputs: @Sendable () throws -> SoundInputs.Listed = { try SoundInputs.systemList() }
    public var soundWait: Double = SoundInputs.answerWithin
    /// Which hand-out file this engine came from (`DeskBuildMark`), sent in `hello` as `build`; nil from a checkout.
    public var buildMark: String?
    /// The build number a tester reads out (`DeskBuildNumber`, D50), sent in `hello` as `buildNumber`; nil from a checkout.
    public var buildNumber: Int?

    public init(home: DeskHome, output: @escaping Output, makeRun: @escaping RunMaker,
                analysisCheck: () throws -> Void = { try Builder.checkEngine() },
                environment: [String: String] = ProcessInfo.processInfo.environment) {
        self.session = DeskSession(home: home)
        self.output = output
        self.makeRun = makeRun
        self.environment = environment
        do { try analysisCheck(); analysis = (true, nil) } catch { analysis = (false, "\(error)") }
    }

    /// The jobs a run uses: half the cores, at most 4, fewer when memory is short, or `DECKIE_DESK_JOBS` (`DeskJobs`).
    public static func jobs(environment: [String: String] = ProcessInfo.processInfo.environment) -> Int {
        DeskJobs.current(environment: environment).count
    }

    // MARK: out

    func send(_ object: [String: Any]) {
        guard let data = try? JSONSerialization.data(withJSONObject: object, options: [.sortedKeys]) else { return }
        outLock.lock(); defer { outLock.unlock() }
        output(data)
    }

    /// A Codable value as JSON's plain values, for putting inside a message.
    static func plain<T: Encodable>(_ value: T) -> Any {
        guard let data = try? JSONEncoder().encode(value), let any = try? JSONSerialization.jsonObject(with: data, options: [.fragmentsAllowed])
        else { return NSNull() }
        return any
    }

    /// As `plain`, with dates as ISO 8601 text ("2026-11-14T06:54:39Z").
    static func plainDated<T: Encodable>(_ value: T) -> Any {
        let e = JSONEncoder()
        e.dateEncodingStrategy = .iso8601
        guard let data = try? e.encode(value), let any = try? JSONSerialization.jsonObject(with: data, options: [.fragmentsAllowed])
        else { return NSNull() }
        return any
    }

    // MARK: Look up songs via MusicBrainz (D36)

    /// The lookup's client: the system's way out, or recorded answers (`DECKIE_LOOKUP_RECORDED`).
    lazy var lookupClient: MusicBrainz = DeskLookup.client(environment: environment)
    /// The plan last shown, which `lookup.start` runs.
    var lookupPlan: DeskLookup.Plan?
    /// The lookup going, if one is.
    var lookupRun: DeskLookupRun?
    private var lookingUp = false
    private var lookupThreadDone: DispatchSemaphore?

    /// Called with the lock held. The lookup runs on a thread of its own, at one request a second, and sends
    /// `lookup.progress` as each song is done, then `lookup.finished` with the review (nothing is changed until
    /// `lookup.apply`). Every request goes into "What Desk has sent" as it is made.
    func startLookup(_ plan: DeskLookup.Plan, _ id: Any?) throws {
        let s = session
        if plan.scope == "song" { s.markExplained() }
        s.setReview(nil)
        let home = s.home
        let sentLock = s.sentLock
        let run = DeskLookupRun(plan: plan, client: lookupClient, sent: { r in LookupLog.record(r, home: home, lock: sentLock) })
        lookupRun = run
        lookingUp = true
        reply(id, ["songs": plan.summary.songs, "requests": plan.summary.requests, "seconds": plan.summary.seconds])
        send(["event": "lookup.started", "scope": plan.scope, "songs": plan.songs.count])
        sendState()
        let done = DispatchSemaphore(value: 0)
        lookupThreadDone = done
        let thread = Thread { [self] in
            let review = run.run { p in
                self.send(["event": "lookup.progress", "done": p.done, "total": p.total, "found": p.found])
            }
            self.lock.lock()
            self.lookingUp = false
            self.lookupRun = nil
            self.session.setReview(review)
            self.send(["event": "lookup.finished", "review": Self.plain(review), "summary": DeskLookup.summaryLine(review)])
            self.sendState()
            self.lock.unlock()
            done.signal()
        }
        thread.start()
    }

    /// Waits for a lookup in progress to end (tests).
    public func waitForLookup() {
        lock.lock(); let d = lookupThreadDone; lock.unlock()
        d?.wait()
        if let d { d.signal() }
    }

    /// The first message, then what is showing.
    public func start() {
        let words = (try? JSONSerialization.jsonObject(with: DeskWords.json)) ?? [:]
        send(["event": "hello", "protocol": Self.version, "engine": "deckie-desk-engine", "platform": Analysis.platform,
              "analysis": ["ready": analysis.ready, "detail": analysis.detail ?? NSNull()] as [String: Any],
              "deletesForGood": true, "wordsVersion": DeskWords.version, "words": words,
              "computer": DeskWords.computerKind,
              // The three ways to add music, the same as the Mac's (DeskAddMusic.ways): each one's word, help and icon.
              "addWays": DeskAddMusic.ways.map { ["id": $0.id, "word": $0.word, "help": $0.help, "icon": $0.pageIcon] },
              "lookup": ["service": "MusicBrainz", "available": lookupClient.available] as [String: Any],
              // The quick start (D46, an addition to protocol 2): the bundled film beside the pages, its length, and
              // whether the first screen offers it and whether it starts by itself (DeskQuickStart).
              "quickStart": DeskQuickStart.hello(session.home),
              // Which hand-out file this is (an addition to protocol 2, Nov 29, 2026): the page shows it at the foot
              // of the crate menu, so a tester can say which build they have; null from a checkout.
              "build": buildMark ?? NSNull(),
              // The build number (an addition to protocol 2, Dec 5, 2026, D50): "Build 12" in the window's title and
              // first at the foot of the More menu; null from a checkout ("Development build").
              "buildNumber": buildNumber.map { $0 as Any } ?? NSNull(),
              "buildPlatform": DeskBuildNumber.here])
        lock.lock(); defer { lock.unlock() }
        sendState(); sendSongs()
    }

    /// Called with the lock held.
    func sendState() {
        let crates = session.crates.map { ["id": $0.id, "name": $0.name] }
        var current: Any = NSNull()
        if let c = session.current {
            current = ["id": c.id, "name": session.shownName ?? c.name, "hasSongs": session.crate != nil, "songs": session.crate?.tracks.count ?? 0,
                       "sources": session.crate?.discPlan.map(\.name) ?? [],
                       // An addition (protocol 2 still): the crate file is there and does not read. The page shows the
                       // plain line in place of the songs, the reader's words under Details, and Rebuild this crate
                       // when it can be.
                       "unreadable": session.unreadable.map { u in
                           ["line": u.description, "detail": u.detail, "canRebuild": session.canRebuild] as [String: Any]
                       } ?? NSNull()] as [String: Any]
        }
        var pending: Any = NSNull()
        if let p = session.pending {
            pending = ["name": p.name, "folder": p.folder,
                       "here": DeskRun.canCarryOn(p, home: session.home, open: openMusicCD, musicCDs: listMusicCDs),
                       "musicCD": p.musicCD != nil] as [String: Any]
        }
        send(["event": "state", "crates": crates, "current": current, "pending": pending, "running": running,
              "stopping": stopping, "newName": session.newCrateName,
              "lookingUp": lookingUp, "discs": session.current.map { Array($0.discs.keys).sorted() } ?? [],
              "undo": session.undoName ?? NSNull(), "redo": session.redoName ?? NSNull()])
    }

    /// Called with the lock held.
    func sendSongs() {
        guard let info = session.current, let crate = session.crate else { return }
        let log = DeskImportLog(crate)
        send(["event": "songs", "crate": info.id,
              "songs": Self.plain(session.rows),
              "sources": Self.plain(DeskSourceRow.outline(crate)),
              "musicFolderSongs": crate.tracks.contains { $0.ident.allPlaces.contains { $0.disc == nil } },
              "importLog": log.map { Self.plain($0) } ?? NSNull(),
              "notIn": log?.notInCount ?? 0,
              // Songs the booth cannot name from their sound: neither a fingerprint (D35) nor a signature.
              "unsigned": crate.tracks.filter { !$0.canBeRecognised }.count])
    }

    func reply(_ id: Any?, _ fields: [String: Any] = [:]) {
        var m = fields
        m["re"] = id ?? NSNull(); m["ok"] = true
        send(m)
    }

    func fail(_ id: Any?, _ code: String, _ detail: String? = nil) {
        send(["re": id ?? NSNull(), "ok": false, "error": ["code": code, "detail": detail ?? NSNull()] as [String: Any]])
    }

    // MARK: in

    /// Handles one line. Returns false when the line asked the engine to quit.
    @discardableResult
    public func handle(line: String) -> Bool {
        let trimmed = line.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return true }
        guard let obj = try? JSONSerialization.jsonObject(with: Data(trimmed.utf8)) as? [String: Any],
              let type = obj["type"] as? String else {
            fail(nil, "bad_request", "each line must be a JSON object with a type")
            return true
        }
        let id = obj["id"]
        if type == "quit" { reply(id); return false }
        lock.lock(); defer { lock.unlock() }
        let readOnly: Set<String> = ["state", "drives.list", "crate.songs", "source.removeCount", "run.nameDisc", "name.split",
                                     "song.audio", "song.cover", "lookup.sent", "run.stop", "crate.rename", "add.countStop",
                                     "booth.inputs", "booth.stop", "booth.shuffle", "booth.recordSettings", "booth.recordPause", "booth.openSets",
                                     "quickStart.dismiss", "quickStart.played"]
        if running && !readOnly.contains(type) { fail(id, "busy", "a run is going"); return true }
        if lookingUp && !readOnly.contains(type) && type != "lookup.stop" { fail(id, "busy", "a lookup is going"); return true }
        do {
            try dispatch(type, obj, id)
        } catch let e as RequestError {
            fail(id, e.code, e.detail)
        } catch let e as CrateUnreadable {
            // Add music on a crate whose file does not read: the plain line, never the reader's words.
            fail(id, "crate_unreadable", e.description)
            sendState()
        } catch {
            fail(id, "failed", (error as? LocalizedError)?.errorDescription ?? "\(error)")
            sendState(); sendSongs()
        }
        return true
    }

    struct RequestError: Error { let code: String; let detail: String? }

    /// The folder `crate.export` writes into, checked first so an export never ends somewhere no one chose: an empty
    /// path would be the engine's own working folder, and a folder that is not there would be made anew. Each is said
    /// in plain words, which the page puts in its "Couldn't save the crate file" line.
    static func exportFolder(_ given: String) throws -> URL {
        let path = given.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !path.isEmpty else { throw DeskError(DeskWords.text("error.exportNoFolder")) }
        guard Folders.isFolder(path) else { throw DeskError(DeskWords.text("error.exportFolderNotThere", ["folder": path])) }
        return Folders.folderURL(path)
    }

    static func string(_ obj: [String: Any], _ key: String) throws -> String {
        guard let s = obj[key] as? String else { throw RequestError(code: "bad_request", detail: "\(key) missing") }
        return s
    }

    /// Called with the lock held.
    func dispatch(_ type: String, _ obj: [String: Any], _ id: Any?) throws {
        let s = session
        func changed() { reply(id); sendState(); sendSongs() }
        func needCrate() throws { if s.crate == nil { throw RequestError(code: "no_crate", detail: nil) } }
        switch type {
        case "state":
            reply(id); sendState(); sendSongs()
        case "booth.inputs", "booth.listen", "booth.stop", "booth.shuffle", "booth.recordSettings", "booth.recordPause", "booth.openSets":
            try boothRequest(type, obj, id)
        case "crate.show":
            stopBooth()
            guard s.show(try Self.string(obj, "crate")) else { throw RequestError(code: "bad_request", detail: "no such crate") }
            changed()
        case "crate.new":
            stopBooth()
            s.newCrate(); reply(id); sendState()
        case "crate.rename":
            let crateId = try Self.string(obj, "crate")
            let name = try Self.string(obj, "name")
            if lookingUp { throw RequestError(code: "busy", detail: "a lookup is going") }
            if running {
                // While a run reads it, only the crate being read can be renamed; the name is applied when it ends.
                guard crateId == s.current?.id else { throw RequestError(code: "busy", detail: "a run is going") }
                s.renameDuringRun(name)
                reply(id, ["name": s.shownName ?? NSNull()]); sendState()
            } else {
                try s.rename(crateId, to: name)
                reply(id, ["name": s.shelf.info(crateId)?.name ?? NSNull()]); sendState(); sendSongs()
            }
        case "crate.newName":
            s.setNewCrateName(try Self.string(obj, "name"))
            reply(id, ["name": s.newCrateName]); sendState()
        case "crate.rebuild":
            // An addition (protocol 2 still): Rebuild this crate, for the crate showing whose file does not read.
            guard s.current != nil else { throw RequestError(code: "no_crate", detail: nil) }
            do {
                let r = try s.rebuild()
                var lines = [DeskWords.count("crateRebuilt", r.kept + r.putRight)]
                if r.leftOut > 0 { lines.append(DeskWords.count("crateRebuiltLeftOut", r.leftOut)) }
                reply(id, ["kept": r.kept, "putRight": r.putRight, "leftOut": r.leftOut, "lines": lines])
                sendState(); sendSongs()
            } catch let e as CrateRebuild.CannotRebuild {
                fail(id, "cannot_rebuild", e.description)
                sendState()
            }
        case "run.stop":
            guard running, let run = currentRun else { reply(id); return }
            run.stop()
            stopping = true
            reply(id); sendState()
        case "add.count":
            // Nothing is counted for a read that cannot finish: the part that reads music is missing.
            guard analysis.ready else { throw RequestError(code: "engine_missing", detail: analysis.detail) }
            let path = try Self.string(obj, "path")
            // `Folders`: right for a drive's top on Windows too.
            guard Folders.isFolder(path) else { throw RequestError(code: "bad_request", detail: "\(path) is not a folder.") }
            startCount(Folders.folderURL(path), given: path, name: obj["name"] as? String, id)
        case "add.countStop":
            counting?.set(); reply(id)
        case "crate.delete":
            stopBooth()
            try s.delete(try Self.string(obj, "crate")); changed()
        case "crate.import":
            try s.importCrate(URL(fileURLWithPath: try Self.string(obj, "path"))); changed()
        case "crate.songs":
            reply(id); sendSongs()
        case "crate.export":
            try needCrate()
            let path = try s.export(into: try Self.exportFolder(try Self.string(obj, "folder")))
            // As the system writes paths (backslashes on Windows), so the page's folder and Open folder find it.
            reply(id, ["path": path.withUnsafeFileSystemRepresentation { $0.map { String(cString: $0) } } ?? path.path])
        case "drives.list":
            reply(id, ["drives": Self.plain(DeskDrives.list()), "musicCDs": Self.plain(MusicCDs.list(environment: environment))])
        case "run.addMusicCD":
            let location = try Self.string(obj, "location")
            let (request, ask) = try s.addMusicCDRequest(location, open: openMusicCD)
            try startRun(request, id, askName: ask)
        case "run.nameDisc":
            let name = try Self.string(obj, "name")
            let source = (obj["source"] as? String) ?? runningDisc
            guard let source else { throw RequestError(code: "bad_request", detail: "no music CD is being read") }
            if running && source == runningDisc {
                try s.nameDisc(source: source, to: name, running: true); reply(id)
            } else {
                try needCrate(); try s.nameDisc(source: source, to: name, running: false); changed()
            }
        case "name.split":
            if let r = DeskNaming.split(try Self.string(obj, "text")) {
                reply(id, ["split": true, "artist": r.artist ?? NSNull(), "title": r.title, "version": r.version ?? NSNull()])
            } else { reply(id, ["split": false]) }
        case "names.preview":
            try needCrate()
            let p = try s.makePreview(tool: try Self.string(obj, "tool"), source: obj["source"] as? String,
                                      ids: obj["songs"] as? [String], text: obj["text"] as? String,
                                      pattern: obj["pattern"] as? String,
                                      playlist: (obj["path"] as? String).map { URL(fileURLWithPath: $0) },
                                      onlyEmpty: (obj["onlyEmpty"] as? Bool) ?? true)
            reply(id, ["preview": Self.plain(p), "patterns": DeskNaming.patterns])
        case "names.apply":
            try needCrate()
            let ticks = (obj["ticks"] as? [NSNumber]).map { Set($0.map(\.intValue)) }
            let n = try s.applyPreview(ticks: ticks)
            reply(id, ["songs": n]); sendState(); sendSongs()
        case "song.check":
            try needCrate()
            let ids = try (obj["songs"] as? [String]) ?? [Self.string(obj, "song")]
            let n = try s.check(ids, field: obj["field"] as? String)
            reply(id, ["songs": n]); sendState(); sendSongs()
        case "song.audio":
            try needCrate()
            try sendAudio(try Self.string(obj, "song"), decoded: (obj["decoded"] as? Bool) ?? false, id)
        case "song.cover":
            // A cover (D36) travels as Listen's sound does, inside a message on standard output: no path, no port.
            // It is at most 24 KB, so the reply itself carries it. No cover, for whatever reason, is a plain answer.
            if let data = s.cover(try Self.string(obj, "song")) {
                reply(id, ["cover": true, "type": "image/jpeg", "bytes": data.count, "data": data.base64EncodedString()])
            } else { reply(id, ["cover": false]) }
        case "run.add":
            let path = try Self.string(obj, "path")
            // `Folders`: right for a drive's top on Windows too.
            guard Folders.isFolder(path) else { throw RequestError(code: "bad_request", detail: "\(path) is not a folder.") }
            // A new crate's name, as the first screen or the question before a large read has it (research AE).
            if s.current == nil, let crateName = obj["crateName"] as? String { s.setNewCrateName(crateName) }
            try startRun(s.addRequest(Folders.folderURL(path), name: obj["name"] as? String), id)
        case "run.carryOn":
            guard let p = s.pending else { throw RequestError(code: "bad_request", detail: "no run to carry on") }
            try startRun(p, id)
        case "song.fix":
            try needCrate()
            let song = try Self.string(obj, "song")
            let names = obj["title"] != nil || obj["artist"] != nil || obj["version"] != nil || obj["tags"] != nil
            if names {
                try s.fixName(song, title: obj["title"] as? String, artist: obj["artist"] as? String,
                              version: obj["version"] as? String, tags: obj["tags"] as? [String])
            }
            // A song's facts (D34): `facts` is an object of fact name to text, "" to clear one.
            if let given = obj["facts"] {
                guard let facts = given as? [String: String] else {
                    throw RequestError(code: "bad_request", detail: "facts must be an object of names to text")
                }
                try s.fixFacts(song, facts)
            }
            changed()
        case "source.rename":
            try needCrate()
            try s.renameSource(try Self.string(obj, "source"), to: try Self.string(obj, "name")); changed()
        case "folder.rename":
            try needCrate()
            try s.renameFolder(try Self.string(obj, "folder"), inSource: try Self.string(obj, "source"),
                               to: try Self.string(obj, "name"))
            changed()
        case "song.move":
            try needCrate()
            let by = (obj["by"] as? NSNumber)?.intValue ?? 0
            try s.move(try Self.string(obj, "song"), inSource: try Self.string(obj, "source"),
                       folder: try Self.string(obj, "folder"), by: by < 0 ? -1 : 1)
            changed()
        case "source.removeCount":
            reply(id, ["songs": s.songsOnlyOn(obj["source"] as? String)])
        case "source.remove":
            try needCrate()
            try s.removeSource(obj["source"] as? String); changed()
        case "edit.undo":
            try s.undo(); changed()
        case "edit.redo":
            try s.redo(); changed()
        case "lookAgain":
            try needCrate()
            let summary = try s.lookAgain(environment: environment)
            reply(id, ["summary": Self.plain(summary)]); sendState(); sendSongs()
        case "library.choose":
            let program = try s.chooseLibrary(URL(fileURLWithPath: try Self.string(obj, "path")))
            reply(id, ["program": program.rawValue])
        case "lookup.plan":
            try needCrate()
            let scope = (obj["scope"] as? String) ?? "songs"
            let ids = (obj["songs"] as? [String]) ?? (obj["song"] as? String).map { [$0] }
            let plan = try s.lookupPlan(scope: scope, ids: ids, source: obj["source"] as? String)
            lookupPlan = plan
            reply(id, ["plan": Self.plain(plan.summary), "explained": s.lookupLog.explained, "available": lookupClient.available])
        case "lookup.start":
            try needCrate()
            guard let plan = lookupPlan else { throw RequestError(code: "bad_request", detail: "no lookup was planned") }
            try startLookup(plan, id)
        case "lookup.stop":
            lookupRun?.stop()
            reply(id)
        case "lookup.review":
            reply(id, ["review": s.review.map { Self.plain($0) } ?? NSNull(),
                       "summary": s.review.map { DeskLookup.summaryLine($0) } ?? NSNull()])
        case "lookup.apply":
            try needCrate()
            var choices: [DeskLookup.Choice]? = nil
            if let given = obj["choices"] {
                guard let data = try? JSONSerialization.data(withJSONObject: given),
                      let c = try? JSONDecoder().decode([DeskLookup.Choice].self, from: data) else {
                    throw RequestError(code: "bad_request", detail: "choices must be a list of {song, candidate, fields}")
                }
                choices = c
            }
            let n = try s.applyLookup(choices)
            reply(id, ["songs": n]); sendState(); sendSongs()
        case "lookup.close":
            s.setReview(nil); lookupPlan = nil; reply(id)
        case "lookup.sent":
            reply(id, ["sent": Self.plainDated(s.lookupLog.sent), "service": "MusicBrainz"])
        case "lookup.clearSent":
            try s.clearSent(); reply(id)
        case "quickStart.dismiss":
            // The first screen's quick-start card closed (D46): remembered in Desk's storage; the film stays in the
            // "…" menu. The reply carries the quick start as the hello does, now.
            try DeskQuickStart.dismiss(s.home); reply(id, ["quickStart": DeskQuickStart.hello(s.home)])
        case "quickStart.played":
            // The film started (by the DJ, or by itself on the very first open when that is switched on).
            try DeskQuickStart.markPlayed(s.home); reply(id, ["quickStart": DeskQuickStart.hello(s.home)])
        default:
            throw RequestError(code: "unknown_type", detail: type)
        }
    }

    // MARK: counting before a large read (research AE, finding 3)

    /// Called with the lock held. Counts the songs below `folder` on a thread of its own, sending `add.counting` as
    /// the count rises and `add.counted` at the end: the count, the estimate in words, and whether to ask first.
    /// `given` is the path exactly as the page sent it, and the events carry it back unchanged: the page matches them
    /// to its question by that string. (`folder.path` is not the same string on Windows, where a chooser gives
    /// backslashes and Foundation gives forward slashes back, so the page never heard its count end.)
    func startCount(_ folder: URL, given: String, name: String?, _ id: Any?) {
        counting?.set()
        let stop = DeskAddMusic.CountStop()
        counting = stop
        let home = session.home, env = environment, path = given
        let shown = name ?? DeskDrives.sourceName(of: folder)
        reply(id, ["path": path])
        let thread = Thread { [self] in
            let last = LastSent()
            let c = DeskAddMusic.check(folder, home: home, environment: env, stop: stop) { n in
                if last.due(every: 0.2) { self.send(["event": "add.counting", "path": path, "songs": n]) }
            }
            self.send(["event": "add.counted", "path": path, "name": shown, "songs": c.songs, "bytes": c.bytes,
                       "seconds": c.seconds, "about": DeskAddMusic.aboutWords(c.seconds), "ask": c.ask, "stopped": c.stopped])
            self.lock.lock()
            if self.counting === stop { self.counting = nil }
            self.lock.unlock()
        }
        thread.start()
    }

    // MARK: the run

    /// Called with the lock held.
    func startRun(_ request: RunRequest, _ id: Any?, askName: String? = nil) throws {
        guard analysis.ready else { throw RequestError(code: "engine_missing", detail: analysis.detail) }
        stopBooth()   // listening waits while music is read
        let info = try session.crateForRun(request)
        let carriedOn = session.pending == request
        running = true
        runningDisc = request.musicCD != nil ? request.source : nil
        reply(id, ["source": request.source ?? NSNull(), "crate": info.id, "askName": askName ?? NSNull()])
        send(["event": "run.started", "crate": info.id, "crateName": info.name, "read": request.name, "carriedOn": carriedOn,
              "musicCD": request.musicCD != nil, "askName": askName ?? NSNull()])
        sendState()
        let run = makeRun(session.home, info.id, request)
        currentRun = run
        stopping = false
        run.openMusicCD = openMusicCD
        let env = environment
        run.findMusicCDs = { MusicCDs.list(environment: env) }
        let done = DispatchSemaphore(value: 0)
        runThreadDone = done
        let thread = Thread { [self] in
            let last = LastSent()
            let screen = RunScreenOut { [weak self] m in self?.send(m) }
            do {
                let (saved, report) = try run.run { p in
                    // The run screen's songs, notes and totals (D37), in batches at most four times a second.
                    screen.offer(p)
                    // A song that joined, or a line about a song read: the songs waiting go out first, so the window
                    // never names a song (the run's list, the song card letting it go) before the song itself has come.
                    if p.song != nil || p.landed != nil { screen.sendSongs() }
                    if case .file? = p.line { screen.sendSongs() }
                    // Every line goes out, and every change of the songs worked on, their steps and names, and of the
                    // song read ahead starting or ending; bare progress (a read's share) at most ten times a second.
                    let stepChanged = last.changed(Self.workingKey(p))
                    if p.line == nil && !stepChanged && p.done < p.total && !last.due(every: 0.1) { return }
                    var m: [String: Any] = ["event": "run.progress", "stage": p.stage.rawValue, "done": p.done,
                                            "total": p.total, "remaining": p.remaining ?? NSNull()]
                    if let line = p.line { m["line"] = Self.line(line) }
                    // An addition (protocol 2 still): the song being read now and its step, for the waiting line.
                    if let now = p.now { m["now"] = Self.now(now) }
                    // Additions (protocol 2 still): every song worked on now, several when a folder's jobs read at
                    // once, and the next song of a disc while it is read ahead.
                    if !p.working.isEmpty { m["working"] = p.working.map(Self.now) }
                    if let ahead = p.ahead { m["ahead"] = Self.now(ahead) }
                    self.send(m)
                }
                screen.flush()
                self.lock.lock()
                self.running = false
                self.runningDisc = nil
                self.currentRun = nil
                self.stopping = false
                self.session.runEnded(info.id, saved: saved)
                // The crate's name as it is now: a name given while the run went is applied as it ends.
                var shown = report
                if let n = self.session.current?.name { shown.crate = n }
                // The crate as saved goes out before the run is said to have finished: a window shows its finished
                // screen on run.finished, and what that screen offers (Export crate file, and the rest that needs
                // songs) asks the last state and songs whether the crate has any. Sent after, a click between the
                // messages was told the crate had no songs yet (a slow PC, Windows).
                self.sendState(); self.sendSongs()
                self.send(["event": "run.finished", "report": Self.plain(shown)])
                self.lock.unlock()
            } catch {
                screen.flush()
                self.lock.lock()
                self.running = false
                self.runningDisc = nil
                self.currentRun = nil
                self.stopping = false
                self.session.runEnded(info.id)
                self.sendState(); self.sendSongs()
                self.send(["event": "run.failed", "detail": (error as? LocalizedError)?.errorDescription ?? "\(error)"])
                self.lock.unlock()
            }
            done.signal()
        }
        thread.stackSize = 8 << 20
        thread.start()
    }

    /// When bare progress was last sent, and the song step last seen; the run calls from more than one thread.
    final class LastSent: @unchecked Sendable {
        private let lock = NSLock()
        private var at = Date.distantPast
        private var lastStep: String?
        /// Whether `step` differs from the one seen last (and remembers it).
        func changed(_ step: String?) -> Bool {
            lock.lock(); defer { lock.unlock() }
            guard step != lastStep else { return false }
            lastStep = step
            return true
        }
        func due(every seconds: Double) -> Bool {
            lock.lock(); defer { lock.unlock() }
            let now = Date()
            guard now.timeIntervalSince(at) >= seconds else { return false }
            at = now
            return true
        }
    }

    static func now(_ n: RunNow) -> [String: Any] {
        var m: [String: Any] = ["rel": n.rel, "step": n.step]
        if let number = n.number { m["number"] = number }
        if let read = n.read { m["read"] = (read * 1000).rounded() / 1000 }
        if let title = n.title { m["title"] = title }
        if let artist = n.artist { m["artist"] = artist }
        // Additions (Nov 20, 2026, protocol still 2): what is worked out of the song so far, each as the finished
        // song's `run.songs` entry will say it (absent until known).
        if let v = n.place { m["place"] = v }
        if let v = n.folder { m["folder"] = v }
        if let v = n.seconds { m["seconds"] = v }
        if let v = n.bpm { m["bpm"] = v }
        if let v = n.bars { m["bars"] = v }
        if let v = n.key { m["key"] = plain(v) }
        if let v = n.wave { m["wave"] = v }
        // An addition (Nov 21, 2026, protocol still 2): how far through its step, 0 to 1, from the work the step has
        // done (the beat model's chunks); absent when the step does not say. A page before it shows the step's place.
        if let v = n.within { m["within"] = (v * 1000).rounded() / 1000 }
        return m
    }

    /// What, changed, is sent at once: the songs worked on, each one's step and name, and which song is read ahead
    /// (not how much of a song is read: that rides with bare progress). Nil when nothing is worked on.
    static func workingKey(_ p: RunProgress) -> String? {
        guard !p.working.isEmpty || p.ahead != nil else { return nil }
        // A part worked out is a change too, sent at once; so is a piece of a step's work done (a chunk of the beat
        // model: a few a song, so never a flood).
        let songs = p.working.map { n -> String in
            let parts = [n.place != nil, n.seconds != nil, n.bpm != nil, n.bars != nil, n.key != nil, n.wave != nil].map { $0 ? "1" : "0" }.joined()
            return [n.rel, n.step, n.title ?? "", n.artist ?? "", parts, n.within.map { String($0) } ?? ""].joined(separator: "\u{1}")
        }
        return (songs + ["ahead", p.ahead?.rel ?? ""]).joined(separator: "\u{0}")
    }

    static func line(_ l: RunLine) -> [String: Any] {
        switch l {
        case let .started(files, unchanged, queued):
            return ["kind": "started", "files": files, "unchanged": unchanged, "queued": queued]
        case let .file(rel, outcome):
            switch outcome {
            case let .analysed(s): return ["kind": "read", "rel": rel, "seconds": s]
            case .reused: return ["kind": "reused", "rel": rel]
            case let .failed(f): return ["kind": "notRead", "rel": rel, "reason": f.reason]
            }
        case let .discDamaged(number, sectors):
            return ["kind": "discDamaged", "number": number, "sectors": sectors]
        }
    }

    // MARK: Listen (D33)

    /// Bytes of audio a chunk carries before base64 (768 KB, about 1 MB of text a line).
    static let audioChunk = 768 * 1024

    /// The media types the window's web view is told, by file ending.
    public static func mediaType(_ ext: String) -> String {
        switch ext.lowercased() {
        case "mp3": return "audio/mpeg"
        case "wav", "wave": return "audio/wav"
        case "flac": return "audio/flac"
        case "m4a", "aac", "mp4", "alac": return "audio/mp4"
        case "aif", "aiff", "aifc": return "audio/aiff"
        case "ogg", "oga": return "audio/ogg"
        case "opus": return "audio/ogg; codecs=opus"
        default: return "application/octet-stream"
        }
    }

    /// A song's sound for the window to play (docs/architecture/desk-protocol.md, "Listen"): the reply says its media
    /// type, size and where listening starts (a third of the way in, letter AA 3.7), then `audio.chunk` events carry
    /// it in order, base64, over the same standard output as every other message. With `decoded`, the shared decoder
    /// turns it into 16-bit WAV first, for a file type the web view cannot play. A song on a music CD is read off the
    /// disc now, as WAV, held only while it is sent (nothing is written). The page is never told a path. Called with
    /// the lock held.
    func sendAudio(_ song: String, decoded: Bool, _ id: Any?) throws {
        // The disc is let go of before a byte is sent: whoever has the last chunk may take the disc out at once, and
        // on Windows a folder (a stand-in drive) or a drive cannot be moved or ejected while it is held open.
        let url: URL
        switch try heard(song) {
        case let .wav(data):
            try sendChunks(song, data: data, type: "audio/wav", kind: "WAV", id)
            return
        case let .file(u): url = u
        }
        var data: Data
        var type = Self.mediaType(url.pathExtension)
        if decoded {
            do {
                let b = try AudioDecoder.decode(url)
                data = Self.wav(b.samples, channels: b.channelCount, rate: b.sampleRate)
                type = "audio/wav"
            } catch { throw RequestError(code: "cannot_decode", detail: url.pathExtension.uppercased()) }
        } else {
            data = try Data(contentsOf: url, options: [.mappedIfSafe])
        }
        try sendChunks(song, data: data, type: type, kind: url.pathExtension.uppercased(), id)
    }

    enum Heard { case wav(Data), file(URL) }

    /// Where a song's sound is: its file, or (on a music CD) the sound itself, read off the disc as WAV. The disc is
    /// closed when this returns, so nothing holds it while the sound is sent.
    func heard(_ song: String) throws -> Heard {
        let sound: DeskAudio.Sound
        do { sound = try session.audio(song, open: openMusicCD, musicCDs: listMusicCDs) }
        catch let e as DeskAudio.NotHere { throw RequestError(code: "not_here", detail: e.source) }
        switch sound {
        case let .file(u): return .file(u)
        case let .disc(cd, s):
            do { return .wav(try DeskAudio.read(cd, s)) }
            catch { throw RequestError(code: "not_here", detail: session.crate?.tracks.first { $0.id == song }?.ident.disc ?? "") }
        }
    }

    /// The reply for `song.audio`, then the sound in `audio.chunk` events.
    func sendChunks(_ song: String, data: Data, type: String, kind: String, _ id: Any?) throws {
        let seconds = session.crate?.tracks.first { $0.id == song }?.file.durationS ?? 0
        let chunks = max(1, (data.count + Self.audioChunk - 1) / Self.audioChunk)
        let token = UUID().uuidString.lowercased()
        reply(id, ["type": type, "bytes": data.count, "chunks": chunks, "token": token, "seconds": seconds,
                   "start": DeskListen.start(seconds), "kind": kind])
        for i in 0..<chunks {
            let part = data.subdata(in: (i * Self.audioChunk)..<min(data.count, (i + 1) * Self.audioChunk))
            send(["event": "audio.chunk", "token": token, "song": song, "index": i, "of": chunks, "data": part.base64EncodedString()])
        }
    }

    /// Interleaved float samples as a 16-bit PCM WAV file.
    static func wav(_ samples: [Float], channels: Int, rate: Int) -> Data {
        var d = Data(capacity: 44 + samples.count * 2)
        func u32(_ v: UInt32) { withUnsafeBytes(of: v.littleEndian) { d.append(contentsOf: $0) } }
        func u16(_ v: UInt16) { withUnsafeBytes(of: v.littleEndian) { d.append(contentsOf: $0) } }
        let bytes = UInt32(samples.count * 2)
        d.append(contentsOf: Array("RIFF".utf8)); u32(36 + bytes); d.append(contentsOf: Array("WAVE".utf8))
        d.append(contentsOf: Array("fmt ".utf8)); u32(16); u16(1); u16(UInt16(channels)); u32(UInt32(rate))
        u32(UInt32(rate * channels * 2)); u16(UInt16(channels * 2)); u16(16)
        d.append(contentsOf: Array("data".utf8)); u32(bytes)
        var pcm = [Int16](repeating: 0, count: samples.count)
        for i in samples.indices { pcm[i] = Int16(max(-1, min(1, samples[i])) * 32767) }
        pcm.withUnsafeBufferPointer { d.append(Data(buffer: $0)) }
        return d
    }

    /// The engine is leaving (its input closed, or `quit`): the microphone is let go of, a count or a lookup going is
    /// stopped, and a run going is stopped the way the Stop button stops it (the songs already read are kept and the
    /// crate saved), except that a song being analysed ends at its next stage rather than at its end (read again on
    /// Carry on), and waited for, so the engine never ends in the
    /// middle of a save. Returns the seconds the run took to stop (0 when none was going), for the engine's log.
    @discardableResult
    public func quit() -> Double {
        stopBooth()
        lock.lock()
        counting?.set()
        lookupRun?.stop()
        let run = running ? currentRun : nil
        if let run {
            run.stop(now: true)
            stopping = true
            sendState()
        }
        lock.unlock()
        guard run != nil else { return 0 }
        let t0 = Date()
        waitForRun()
        return Date().timeIntervalSince(t0)
    }

    /// Waits for a run in progress to end (tests, and the engine's quit).
    public func waitForRun() {
        lock.lock(); let d = runThreadDone; lock.unlock()
        d?.wait()
        if let d { d.signal() }
    }
}
