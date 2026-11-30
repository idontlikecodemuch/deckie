import Foundation
import Testing
@testable import DeckieDesk

/// The build mark (Nov 29, 2026): which hand-out file a Desk is, read from beside the engine, sent in `hello`, and
/// written the same way by the Mac's release script and the Windows package, which read their words and their blank
/// from the files checked here (docs/product/tester-builds.md).
@Suite struct BuildMarkTests {
    static let repo = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
        .deletingLastPathComponent().deletingLastPathComponent()
    static func read(_ path: String) -> String {
        (try? String(contentsOf: repo.appendingPathComponent(path), encoding: .utf8)) ?? ""
    }

    @Test func theMarkIsTheFilesFirstLineAndNothingWhenThereIsNone() throws {
        let folder = try scratch("build-mark")
        #expect(DeskBuildMark.read(in: folder) == nil)
        #expect(DeskBuildMark.read(in: nil) == nil)
        let file = folder.appendingPathComponent(DeskBuildMark.fileName)
        try Data("Nov 28, 2026 (d9ccff9)\r\n".utf8).write(to: file)
        #expect(DeskBuildMark.read(in: folder) == "Nov 28, 2026 (d9ccff9)")
        try Data("  Nov 28, 2026 (d9ccff9)  \nsomething else\n".utf8).write(to: file)
        #expect(DeskBuildMark.read(in: folder) == "Nov 28, 2026 (d9ccff9)")
        try Data("\n".utf8).write(to: file)
        #expect(DeskBuildMark.read(in: folder) == nil)
        try Data(String(repeating: "x", count: 200).utf8).write(to: file)
        #expect(DeskBuildMark.read(in: folder) == nil)
    }

    @Test func helloCarriesTheMarkOrNull() throws {
        for mark in [nil, "Nov 28, 2026 (d9ccff9)"] as [String?] {
            let out = Lines()
            let p = DeskProtocol(home: DeskHome(root: try scratch("build-hello")), output: out.add, makeRun: AddMusicTests.noRun,
                                 analysisCheck: {})
            p.buildMark = mark
            p.start()
            let hello = try #require(out.all.first { $0["event"] as? String == "hello" })
            #expect(hello.keys.contains("build"))
            if let mark { #expect(hello["build"] as? String == mark) } else { #expect(hello["build"] is NSNull) }
        }
        #expect(DeskWords.text("buildMark", ["mark": "Nov 28, 2026 (d9ccff9)"]) == "Test build of Nov 28, 2026 (d9ccff9)")
    }

    /// desk-app/tools/release-mac.sh writes the Mac's About box from the word's own line, read with sed: the line must
    /// keep the shape the script reads, or the Mac's words and the pages' would drift apart.
    @Test func theMacReleaseScriptCanReadTheWord() {
        let words = Self.read("core/Sources/DeckieDesk/DeskWords.swift")
        #expect(!words.isEmpty)
        // Any line ending: a Windows checkout has CRLF, which Swift reads as one Character, never "\n"; both are tried.
        let lf = words.replacingOccurrences(of: "\r\n", with: "\n")
        for text in [lf, lf.replacingOccurrences(of: "\n", with: "\r\n")] {
            let lines = text.split(whereSeparator: \.isNewline).filter { $0.trimmingCharacters(in: .whitespaces).hasPrefix("\"buildMark\": ") }
            #expect(lines.count == 1)
            #expect(lines.first.map { $0.trimmingCharacters(in: .whitespaces) } == "\"buildMark\": \"Test build of {mark}\",")
        }
        let script = Self.read("desk-app/tools/release-mac.sh")
        #expect(script.contains("\"buildMark\": "), "release-mac.sh reads the word buildMark from DeskWords.swift")
    }

    /// The Windows READ ME has the one blank the package fills with the mark (core/Tools/windows/package.sh).
    @Test func theWindowsReadMeHasTheBlankThePackageFills() {
        let readMe = Self.read("core/Tools/windows/READ ME FIRST.txt")
        #expect(readMe.components(separatedBy: "{build}").count == 2, "READ ME FIRST.txt holds {build} exactly once")
        #expect(Self.read("core/Tools/windows/package.sh").contains("{build}"))
    }

    /// The download names (D48, Nov 30, 2026): DeckieDesk_Mac_<commit> and DeckieDesk_Windows_<commit>, the commit
    /// taken from the build mark inside; the Windows zip holds the folder "Deckie Desk for Windows". Every script that
    /// names them says the same, and none keeps the names from before.
    @Test func theDownloadsAreNamedOneWayEverywhere() {
        let package = Self.read("core/Tools/windows/package.sh"), workflow = Self.read(".github/workflows/pc-package.yml")
        let tryDesk = Self.read("core/Tools/windows/try-desk.ps1"), mac = Self.read("desk-app/tools/release-mac.sh")
        let readMe = Self.read("core/Tools/windows/READ ME FIRST.txt")
        for text in [package, workflow, tryDesk, mac, readMe] { #expect(!text.isEmpty) }
        let folder = "Deckie Desk for Windows"
        #expect(package.contains("name=\"\(folder)\""))
        #expect(tryDesk.contains("A DJ's PC\\\(folder)\""))
        #expect(workflow.contains("A DJ's PC\\\(folder)\\"))
        #expect(readMe.split(whereSeparator: \.isNewline).first.map(String.init) == folder)
        #expect(package.contains("zip=\"$out/DeckieDesk_Windows_$commit.zip\""))
        #expect(workflow.contains("DeckieDesk_Windows_${{ env.DECKIE_BUILD_COMMIT }}.zip"))
        #expect(mac.contains("printf 'DeckieDesk_Mac_%s'"))
        for text in [package, workflow, tryDesk, mac] {
            for old in ["(first test)\"", "first-test.zip\"", "first-test.zip\")", "$app_name.dmg\"", "$app_name.zip\""] {
                #expect(!text.contains(old), "an old name is still used: \(old)")
            }
        }
    }
}
