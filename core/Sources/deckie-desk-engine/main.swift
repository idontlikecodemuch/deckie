// deckie-desk-engine: Deckie Desk's engine on Windows and Linux (D32), a program with no window. The window
// (desk-shell) starts it and speaks to it in one JSON message a line over standard input and output
// (docs/architecture/desk-protocol.md); everything it does is DeckieDesk's (DeskProtocol, DeskSession, DeskRun).
// Its own log lines go to standard error. It exits when its input closes or on {"type":"quit"}, once a run going has
// stopped and saved.
//
// Desk's storage is DeskHome.standard (DECKIE_DESK_HOME moves it, for tests and trials); DJ libraries are looked for
// as DeskLocalFacts says (DECKIE_DJ_HOME). DECKIE_DESK_JOBS sets the run's jobs; else half the cores, at most 4,
// fewer when memory is short (DeskJobs). ONNX Runtime and the two models are
// found by the environment variables the core reads, else beside this program, else in the checkout.
import Foundation
import DeckieDesk
import DeckieEngine
import DeckieInference
import DeckieRecognition

// In the Windows zip the engine's files sit beside this program (onnxruntime.dll, models/), as they do beside
// deckie-make; they are looked for there before the checkout a developer runs from.
OnnxRuntime.programFolder = Bundle.main.executableURL?.deletingLastPathComponent()
    ?? URL(fileURLWithPath: CommandLine.arguments[0]).deletingLastPathComponent()

let stdout = FileHandle.standardOutput
let home = DeskHome.standard()
let device = Analysis.platform
let jobs = DeskJobs.current()

// When listening stops (or stops on an error), DeskBooth says how long the listener's readings took, in one log line
// ("listener: a, 142 readings, typical 61 ms, slowest 240 ms"), and DeskProtocol writes it to standard error.
let engine = DeskProtocol(home: home, output: { data in
    var line = data
    line.append(0x0A)
    stdout.write(line)
}, makeRun: { home, crateId, request in
    // No recognition signatures here: ShazamKit is Apple's only. The print that finds copies is the shared decoder's,
    // made from the audio the analysis decoded (the same samples), so each song is read once.
    DeskRun(home: home, crateId: crateId, request: request, jobs: jobs.count, device: device,
            signer: nil, printer: DeskRun.portablePrint, audioPrinter: DeskRun.portableAudioPrint, jobsBy: jobs.reason)
})

// Which hand-out file this is (app/build-mark.txt beside this program, written when the zip is made): shown in the
// window and written to the log, so a tester's report names the exact code.
engine.buildMark = DeskBuildMark.read(in: OnnxRuntime.programFolder)
// The build number a tester reads out (app/build-number.txt, from the repository's BUILD file: D50).
engine.buildNumber = DeskBuildNumber.read(in: OnnxRuntime.programFolder)
FileHandle.standardError.write(Data("deckie-desk-engine: \(DeskBuildNumber.shown(engine.buildNumber))\n".utf8))
FileHandle.standardError.write(Data("deckie-desk-engine: build \(engine.buildMark ?? "none (not a hand-out file)")\n".utf8))
FileHandle.standardError.write(Data("deckie-desk-engine: protocol \(DeskProtocol.version), storage \(home.root.path)\n".utf8))
FileHandle.standardError.write(Data("deckie-desk-engine: \(jobs.count) songs at once (by \(jobs.reason.rawValue))\n".utf8))
// Which key reader the runs use, for a tester's check log (the window passes these lines on): the learned one when its
// pinned file was found, else the untrained one and why.
FileHandle.standardError.write(Data("deckie-desk-engine: \(KeyModel.readerLine)\n".utf8))
engine.start()
while let line = readLine(strippingNewline: true) {
    if !engine.handle(line: line) { break }
}
// The window closed (or asked to quit): the microphone is let go of, and a run going is stopped as Stop stops it (the
// songs read so far kept, the crate saved) and waited for, so the engine never ends in the middle of a save. The window
// waits for this (EngineProcess.stop, desk-shell); a save stopped anyway (the window's wait ran out, the PC turned off)
// is finished or undone at the next open (CrateWriter.write).
let stopSeconds = engine.quit()
if stopSeconds > 0 {
    FileHandle.standardError.write(Data("deckie-desk-engine: the run stopped and the crate was saved in \(String(format: "%.1f", stopSeconds)) s\n".utf8))
}
exit(0)
