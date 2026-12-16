// swift-tools-version: 6.0
// DeckieAudio: the in-memory audio type (`AudioBuffer`) shared by the decoder and the analysers; no Foundation.
// DeckieCore: Deckie's own ideas (beat grid fit, Camelot, pair scoring, loudness, key, structure), written
// once in plain Swift with no Apple-only framework, so the Apple apps and the Windows and Linux builder share them.
// DeckieLab: reads the lab's feature files (mixer/features/<id>.json, mixer/candidates.json) into DeckieCore types,
// for the parity tests and, later, the Mac benchmark; it also turns them into crate records.
// DeckieCrate: the crate file (docs/architecture/crate-format.md): its model, a canonical writer and a checking reader.
// It reads each song's fingerprint with DeckieRecognition's `Landmarks`, to check it.
// crate-from-lab: a command-line tool that writes a crate from the lab's feature files (core/Tools/make_crate_fixture.sh).
// DeckieDecode: audio files to float samples for the analysers: WAV and AIFF in plain Swift; MP3 through dr_mp3
// (CDrMp3) and FLAC through dr_flac (CDrFlac), vendored public-domain C files (DEPENDENCIES.md); AAC and Apple
// Lossless through the system's own decoder (Core Audio on Apple's, Media Foundation on Windows; not yet on Linux), a
// copy-protected MP4 reported as protected. It re-exports DeckieAudio.
// CDrMp3, CDrFlac: dr_mp3.h and dr_flac.h compiled as plain C, the same on Linux, Windows and macOS; nothing is
// downloaded at build time.
// CStbImage: stb_image and stb_image_write (vendored, public domain; DEPENDENCIES.md section 11) and the cover
// thumbnail made with them (deckie_cover.c): JPEG or PNG in, a small JPEG out, the same bytes on every system.
// DeckieCovers: a song's cover for the crate file (D36): a picture's bytes to one small JPEG, named by the hash of the
// picture; CStbImage on Linux and Windows, the system's image code on Apple's.
// CMediaFoundation: a small C shim over Windows' Media Foundation (the platform's own AAC and Apple Lossless decoder),
// opened at run time so nothing links it; elsewhere it only says it is not available. Being measured, not yet used.
// COnnxRuntime: ONNX Runtime's C API header (vendored, MIT; DEPENDENCIES.md) and a small C shim that opens the
// library at run time (dlopen, or LoadLibraryExW on Windows), so nothing links it and the package builds without it.
// DeckieInference: ONNX Runtime from Swift (`OnnxRuntime`, `OnnxSession`), the Beat This! beat tracker
// (`BeatTracker`) and the vocal tagger (`YAMNet`, `DeckieVocalTagger`) on it; the models' front ends, the tracker's
// chunking and peak picking, and the averaging of patches into bars are plain Swift in DeckieCore.
// DeckieEngine: the Windows and Linux analyser, mixer/analyze.py's pipeline in the lab's order on the ported pieces
// (decoder, Beat This! through ONNX Runtime, DeckieCore's DSP); its record serialises to the lab's feature JSON and
// converts to a crate track.
// DeckieBuild: the crate builder's logic (the folder walk, the resumable work folder, the parallel analysis, the import
// log, the rekordbox XML reader, the file tag reader, each song's cover (D36) and the yardstick bench); deckie-build:
// its command line.
// DeckieDesk: what a desk does that is not about windows (D28): where its crates are kept and the list of them, the
// store of what was worked out for each file (shared by every crate), the DJ's name fixes, where each place's file is,
// taking a source out of a crate, and the one run that reads, fingerprints, links copies and saves.
// CDiscDrive: the three system calls that read a music CD (research AA, 2.2), in C, each compiled only on its own
// system: SG_IO on Linux, the CD-ROM class driver's DeviceIoControl requests on Windows, DKIOCCDREADTOC on the Mac.
// DeckieDisc: a music CD as a source: the CD-Text decoder and the table of contents (the same on every computer), the
// drives behind one interface (CDiscDrive; the Mac's music CD read as the system's own files), a stand-in drive read
// from a folder, and reading each song's sound as the table cuts it (nothing of it is kept).
// DeckiePC: the run behind the PC program a DJ drags a music folder onto (D29): the builder with nothing changed
// inside, plus where things go, the plain words, the log and the crate file as one file. deckie-make: its console.
// deckie-e2e: the end-to-end check both workflows run: makes a small music folder (WAV, FLAC, MP3, a nested folder,
// awkward names, hidden files) and checks the crate file the builder makes from it. A development tool, not a product.
// DeckieRecognition: song recognition that Deckie owns (D35; docs/research/w2-own-recognition-trial.md): a landmark
// fingerprint after Wang 2003 (`Landmarks`), which the engine makes for every song and a crate file carries, and the
// index, the matcher that reads the deck's speed and the booth's listener. Plain Swift on DeckieCore; DeckieEngine and
// DeckieBuild depend on it for the fingerprint, DeckieCrate also to open the booth's index for a crate.
// deckie-recog-bench: the trial's measuring tool (core/Tools/recognition-bench).
// deckie-listen: plays a recording through the booth's recogniser as the booth would hear it, and prints what it
// would have shown second by second. A development tool.
// CMiniaudio: miniaudio (vendored unmodified, public domain or MIT-0; DEPENDENCIES.md section 15) compiled with only
// what capture needs, and a small C face on it (deckie_capture.h): the inputs listed, one opened, sound in, stopped.
// WASAPI on Windows, Core Audio on the Mac (frameworks linked), PulseAudio and ALSA on Linux (opened at run time, so
// nothing extra is needed to build). DeckieCapture: sound in from Swift: an input (`Microphone`), samples played as if
// captured for tests (`SampleSource`), and `LiveCapture` (samples counted, a level a few times a second).
// deckie-memprobe: measures the analyser's peak memory on audio files (and synthesises a test track), for tuning.
// DeckieTestSupport: synthesised test audio (drums, chords, the engine's test track), the beat fixture and an MP3 frame
// damaged on purpose (`MP3Damage`), shared by the test targets (not a product).
import PackageDescription

let package = Package(
    name: "DeckieCore",
    products: [
        .library(name: "DeckieCore", targets: ["DeckieCore"]),
        .library(name: "DeckieLab", targets: ["DeckieLab"]),
        .library(name: "DeckieAudio", targets: ["DeckieAudio"]),
        .library(name: "DeckieDecode", targets: ["DeckieDecode"]),
        .library(name: "DeckieInference", targets: ["DeckieInference"]),
        .library(name: "DeckieCrate", targets: ["DeckieCrate"]),
        .library(name: "DeckieRecognition", targets: ["DeckieRecognition"]),
        .library(name: "DeckieEngine", targets: ["DeckieEngine"]),
        .library(name: "DeckieBuild", targets: ["DeckieBuild"]),
        .library(name: "DeckieDesk", targets: ["DeckieDesk"]),
        .library(name: "DeckieDisc", targets: ["DeckieDisc"]),
        .library(name: "DeckieLookup", targets: ["DeckieLookup"]),
        .executable(name: "deckie-build", targets: ["deckie-build"]),
        .executable(name: "deckie-desk-engine", targets: ["deckie-desk-engine"]),
        .executable(name: "deckie-make", targets: ["deckie-make"]),
        .library(name: "DeckieChroma", targets: ["DeckieChroma"]),
        .library(name: "DeckieCapture", targets: ["DeckieCapture"]),
        .library(name: "DeckieBooth", targets: ["DeckieBooth"]),
    ],
    targets: [
        .target(name: "DeckieAudio"),
        .target(name: "DeckieCore", dependencies: ["DeckieAudio"]),
        .target(name: "DeckieLab", dependencies: ["DeckieCore", "DeckieCrate"]),
        .target(name: "DeckieCrate", dependencies: ["DeckieCore", "DeckieRecognition"]),
        .executableTarget(name: "crate-from-lab", dependencies: ["DeckieLab", "DeckieCrate"]),
        // The parity harness of the three-answer key reader: samples in on standard input, answers out
        // (mixer/keytrial/kt_three.py `parity`).
        .executableTarget(name: "deckie-keyparity", dependencies: ["DeckieCore"]),
        .target(name: "CDrMp3"),
        .target(name: "CDrFlac"),
        .target(name: "CMediaFoundation"),
        .target(name: "CStbImage"),
        .target(name: "DeckieCovers", dependencies: ["CStbImage", "DeckieCrate"]),
        .target(name: "DeckieDecode", dependencies: ["DeckieAudio", "CDrMp3", "CDrFlac", "CMediaFoundation"]),
        .target(name: "COnnxRuntime", linkerSettings: [.linkedLibrary("dl", .when(platforms: [.linux]))]),
        .target(name: "DeckieInference", dependencies: ["COnnxRuntime", "DeckieAudio", "DeckieCore"]),
        .target(name: "DeckieEngine",
                dependencies: ["DeckieDecode", "DeckieCore", "DeckieInference", "DeckieCrate", "DeckieAudio",
                               "DeckieRecognition"]),
        .target(name: "DeckieBuild",
                dependencies: ["DeckieEngine", "DeckieCrate", "DeckieDecode", "DeckieCore", "DeckieLab", "DeckieInference",
                               "DeckieAudio", "DeckieRecognition", "DeckieCovers"]),
        .executableTarget(name: "deckie-build", dependencies: ["DeckieBuild", "DeckieCrate"]),
        .target(name: "CDiscDrive"),
        .target(name: "DeckieDisc", dependencies: ["CDiscDrive", "DeckieCrate"]),
        // DeckieLookup: the only code that uses the network (D36): MusicBrainz's web service, when the DJ asks. Foundation
        // only; only DeckieDesk depends on it (NetworkIsolationTests checks no other source names a networking API).
        // CLookupNet: one HTTP GET by the system's own networking, opened at run time: WinHTTP on Windows, libsoup 3 on
        // Linux (DEPENDENCIES.md, section 12). It lives inside the lookup's folder: the lookup is still the only code
        // that names a networking API.
        .target(name: "CLookupNet", path: "Sources/DeckieLookup/CLookupNet",
                linkerSettings: [.linkedLibrary("dl", .when(platforms: [.linux]))]),
        .target(name: "DeckieLookup", dependencies: ["CLookupNet"], exclude: ["CLookupNet"]),
        .target(name: "DeckieDesk", dependencies: ["DeckieBuild", "DeckieEngine", "DeckieCrate", "DeckieCore", "DeckieDecode",
                                                   "DeckieDisc", "DeckieLookup", "DeckieCapture", "DeckieRecognition", "DeckieBooth",
                                                   "CMediaFoundation"]),
        // deckie-lookup-trial: the lookup measured on a folder of music with its tags hidden from it (a development tool,
        // run only with the owner's say-so on his own music).
        .executableTarget(name: "deckie-lookup-trial", dependencies: ["DeckieDesk", "DeckieLookup", "DeckieBuild", "DeckieDecode",
                                                                      "DeckieCrate"]),
        .testTarget(name: "DeckieLookupTests", dependencies: ["DeckieLookup"], exclude: ["Fixtures"]),
        // deckie-desk-engine: Desk's engine for the Windows and Linux window (D32), DeskProtocol over standard input
        // and output (docs/architecture/desk-protocol.md).
        .executableTarget(name: "deckie-desk-engine", dependencies: ["DeckieDesk", "DeckieEngine", "DeckieInference", "DeckieRecognition"]),
        .target(name: "DeckiePC", dependencies: ["DeckieBuild", "DeckieEngine", "DeckieCrate", "DeckieCore", "DeckieInference"]),
        .executableTarget(name: "deckie-make", dependencies: ["DeckiePC"]),
        .target(name: "DeckieRecognition", dependencies: ["DeckieCore"]),
        .executableTarget(name: "deckie-recog-bench", dependencies: ["DeckieRecognition", "DeckieDecode", "DeckieCore"]),
        .executableTarget(name: "deckie-listen", dependencies: ["DeckieRecognition", "DeckieDecode", "DeckieCapture", "DeckieCrate"]),
        // Every line here that differs by system, for CI to prove: the Mac links three frameworks and turns miniaudio's
        // run-time linking off; Linux links dl, pthread and m (PulseAudio and ALSA are opened at run time); Windows
        // links ole32 (miniaudio also loads it, and avrt, itself).
        .target(name: "CMiniaudio",
                exclude: ["vendor/LICENSE"],
                cSettings: [.define("MA_NO_RUNTIME_LINKING", .when(platforms: [.macOS]))],
                linkerSettings: [
                    .linkedFramework("CoreFoundation", .when(platforms: [.macOS])),
                    .linkedFramework("CoreAudio", .when(platforms: [.macOS])),
                    .linkedFramework("AudioToolbox", .when(platforms: [.macOS])),
                    .linkedLibrary("dl", .when(platforms: [.linux])),
                    .linkedLibrary("pthread", .when(platforms: [.linux])),
                    .linkedLibrary("m", .when(platforms: [.linux])),
                    .linkedLibrary("ole32", .when(platforms: [.windows])),
                ]),
        .target(name: "DeckieCapture", dependencies: ["CMiniaudio"]),
        .testTarget(name: "DeckieCaptureTests",
                    dependencies: ["DeckieCapture", "DeckieRecognition", "DeckieCrate", "DeckieCore", "DeckieTestSupport"]),
        .testTarget(name: "DeckieRecognitionTests", dependencies: ["DeckieRecognition", "DeckieCore"]),
        .target(name: "DeckieTestSupport", dependencies: ["DeckieAudio", "DeckieCore", "DeckieDecode"],
                path: "Tests/DeckieTestSupport"),
        .executableTarget(name: "deckie-e2e",
                          dependencies: ["DeckieCrate", "DeckieCore", "DeckieAudio", "DeckieCovers", "DeckieTestSupport"]),
        .testTarget(name: "DeckieCoreTests", dependencies: ["DeckieCore", "DeckieLab", "DeckieAudio", "DeckieTestSupport"],
                    exclude: ["Fixtures"]),
        .testTarget(name: "DeckieDecodeTests", dependencies: ["DeckieDecode", "DeckieCore", "DeckieTestSupport"],
                    exclude: ["Fixtures"]),
        .testTarget(name: "DeckieInferenceTests", dependencies: ["DeckieInference", "DeckieCore", "DeckieAudio", "DeckieTestSupport"],
                    exclude: ["Fixtures"]),
        .testTarget(name: "DeckieCrateTests",
                    dependencies: ["DeckieCrate", "DeckieLab", "DeckieCore", "DeckieRecognition", "DeckieTestSupport"]),
        .testTarget(name: "DeckieEngineTests",
                    dependencies: ["DeckieEngine", "DeckieDecode", "DeckieCore", "DeckieInference", "DeckieCrate",
                                   "DeckieLab", "DeckieAudio", "DeckieTestSupport"]),
        .testTarget(name: "DeckieBuildTests",
                    dependencies: ["DeckieBuild", "DeckieEngine", "DeckieCrate", "DeckieLab", "DeckieCore", "DeckieInference",
                                   "DeckieDecode", "DeckieAudio", "DeckieRecognition", "DeckieCovers", "DeckieTestSupport"],
                    exclude: ["Fixtures"]),
        .testTarget(name: "DeckieCoversTests", dependencies: ["DeckieCovers", "DeckieCrate", "DeckieTestSupport"]),
        .testTarget(name: "DeckiePCTests",
                    dependencies: ["DeckiePC", "DeckieBuild", "DeckieCrate", "DeckieAudio", "DeckieCovers", "DeckieCore", "DeckieEngine",
                                   "DeckieTestSupport"]),
        .testTarget(name: "DeckieDiscTests", dependencies: ["DeckieDisc", "DeckieCrate", "DeckieTestSupport"]),
        .testTarget(name: "DeckieDeskTests",
                    dependencies: ["DeckieDesk", "DeckieDisc", "DeckieBuild", "DeckieEngine", "DeckieCrate", "DeckieCore", "DeckieAudio",
                                   "DeckieDecode", "DeckieInference", "DeckieRecognition", "DeckieTestSupport",
                                   "deckie-desk-engine", "DeckieLookup", "DeckieCapture"]),
        // DeckieChroma: a sound fingerprint in the form AcoustID reads (Chromaprint's algorithm 2, ported from its MIT
        // files; LICENSE-chromaprint), for "Look up songs by sound" (the note on D30). No network: DeckieLookup sends it.
        .target(name: "DeckieChroma", dependencies: ["DeckieCore", "DeckieDecode"], exclude: ["LICENSE-chromaprint"]),
        // deckie-sound-trial: the lookup by sound measured on a folder of public recordings (a development tool).
        .executableTarget(name: "deckie-sound-trial", dependencies: ["DeckieChroma", "DeckieLookup", "DeckieBuild",
                                                                     "DeckieDecode", "DeckieDesk", "DeckieCrate"]),
        .testTarget(name: "DeckieChromaTests", dependencies: ["DeckieChroma", "DeckieDecode"]),
        // DeckieBooth: what decides Booth's behaviour, shared by the iPad app and Desk's Booth mode (D42): the switching
        // rule (which song is on screen and when it changes), the crate as Booth sees it (songs, copies, places), the
        // picks (the shortlist, the Shuffle dial, the tags, the join words) and their words. No screen, no platform.
        .target(name: "DeckieBooth", dependencies: ["DeckieCore", "DeckieCrate", "DeckieRecognition"]),
        // DeckieBoothTests: Booth's golden records (the switching rule and the picks as the iPad app had them before the
        // move into the core, Nov 21, 2026) and the shared code's checks against them.
        .testTarget(name: "DeckieBoothTests", dependencies: ["DeckieBooth", "DeckieCrate", "DeckieCore", "DeckieRecognition"],
                    exclude: ["Fixtures"]),
    ]
)

// deckie-memprobe reads peak memory from Linux's /proc and Mach's task_info; it has no Windows port yet, and the
// Windows build (the CI probe among them) must not fail for a tuning tool, so it is added everywhere else.
#if !os(Windows)
package.targets.append(.executableTarget(name: "deckie-memprobe", dependencies: ["DeckieEngine", "DeckieInference", "DeckieAudio"]))
#endif
