import Foundation
import Testing
@testable import DeckieDesk

/// The build number a tester reads out (D50): one whole number in the repository's BUILD file, read by every build,
/// shown as "Build 12" in each product's words; a Desk with none says "Development build", never nothing and never 0.
@Suite struct BuildNumberTests {
    /// The file's text with Windows' line ends taken out: a checkout on Windows may give CRLF, and these tests look for
    /// text that runs over a line end.
    static func read(_ path: String) -> String { BuildMarkTests.read(path).replacingOccurrences(of: "\r\n", with: "\n") }
    static var file: Int? { DeskBuildNumber.parse(read(DeskBuildNumber.sourceFile)) }

    @Test func theBuildFileHoldsOneWholeNumber() throws {
        let text = Self.read("BUILD")
        let n = try #require(Self.file, "BUILD holds \(text)")
        #expect(text.trimmingCharacters(in: .whitespacesAndNewlines) == "\(n)", "nothing but the number")
        #expect(n >= 5, "the iPad's CFBundleVersion only goes up; the newest uploaded was 4")
    }

    @Test func aNumberIsAWholeNumberFromOneAndNothingElse() throws {
        #expect(DeskBuildNumber.parse("5\n") == 5 && DeskBuildNumber.parse(" 12 \r\n") == 12)
        for bad in ["", "0", "-3", "5a", "1.2", "v5", "1234567", "١٢"] as [String] { #expect(DeskBuildNumber.parse(bad) == nil, "\(bad)") }
        #expect(DeskBuildNumber.parse(nil) == nil)
        let folder = try scratch("build-number")
        #expect(DeskBuildNumber.read(in: folder) == nil && DeskBuildNumber.read(in: nil) == nil)
        try Data("\(Self.file ?? 5)\r\n".utf8).write(to: folder.appendingPathComponent(DeskBuildNumber.fileName))
        #expect(DeskBuildNumber.read(in: folder) == Self.file)
    }

    /// The words: "Build 5", the window's "Deckie Desk · Build 5", the copied "Deckie Desk for Windows, Build 5"; with
    /// no number, "Development build" (never empty, never 0).
    @Test func theNumberShownIsTheFilesInDesksWords() throws {
        let n = try #require(Self.file)
        #expect(DeskBuildNumber.shown(n) == "Build \(n)")
        #expect(DeskBuildNumber.title(n) == "Deckie Desk · Build \(n)")
        #expect(DeskBuildNumber.copyText(n, platform: "Windows") == "Deckie Desk for Windows, Build \(n)")
        #expect(DeskBuildNumber.copyText(n, platform: "Mac") == "Deckie Desk for Mac, Build \(n)")
        #expect(DeskBuildNumber.shown(nil) == "Development build")
        #expect(DeskBuildNumber.title(nil) == "Deckie Desk · Development build")
        #expect(!DeskBuildNumber.shown(nil).contains("0"))
    }

    @Test func helloCarriesTheNumberOrNull() throws {
        for number in [nil, Self.file] as [Int?] {
            let out = Lines()
            let p = DeskProtocol(home: DeskHome(root: try scratch("build-number-hello")), output: out.add, makeRun: AddMusicTests.noRun,
                                 analysisCheck: {})
            p.buildNumber = number
            p.start()
            let hello = try #require(out.all.first { $0["event"] as? String == "hello" })
            #expect(hello.keys.contains("buildNumber") && hello["buildPlatform"] as? String == DeskBuildNumber.here)
            if let number { #expect((hello["buildNumber"] as? NSNumber)?.intValue == number) } else { #expect(hello["buildNumber"] is NSNull) }
        }
    }

    /// Every build reads BUILD: the Mac's build step and release script, the Windows package and its check, and the
    /// iPad's build step, whose project also carries the same number as its CFBundleVersion.
    @Test func everyBuildReadsTheOneFile() throws {
        let n = try #require(Self.file)
        let mac = Self.read("desk-app/project.yml"), release = Self.read("desk-app/tools/release-mac.sh")
        let package = Self.read("core/Tools/windows/package.sh"), workflow = Self.read(".github/workflows/pc-package.yml")
        let ipad = Self.read("deck-app/project.yml"), plist = Self.read("deck-app/Deck/Info.plist")
        let pbx = Self.read("deck-app/Deck.xcodeproj/project.pbxproj")
        #expect(mac.contains("$SRCROOT/../BUILD") && mac.contains("DeckieBuildNumber"))
        #expect(release.contains("$repo/BUILD") && release.contains("DeckieBuildNumber") && release.contains("\"build.number\": "))
        #expect(package.contains("$repo/BUILD") && package.contains("build-number.txt") && package.contains("{number}"))
        #expect(workflow.contains("Get-Content BUILD") && workflow.contains("- BUILD"))
        #expect(ipad.contains("$SRCROOT/../BUILD") && pbx.contains("The build number from BUILD"))
        #expect(ipad.contains("CFBundleVersion: \"\(n)\""), "deck-app/project.yml's CFBundleVersion is BUILD's \(n)")
        #expect(plist.contains("<key>CFBundleVersion</key>\n\t<string>\(n)</string>"), "deck-app/Deck/Info.plist's CFBundleVersion is BUILD's \(n)")
        // The release script reads the word from its own line, as it reads buildMark.
        let words = Self.read("core/Sources/DeckieDesk/DeskWords.swift").split(whereSeparator: \.isNewline)
            .map { $0.trimmingCharacters(in: .whitespaces) }
        #expect(words.filter { $0.hasPrefix("\"build.number\": ") } == ["\"build.number\": \"Build {n}\","])
        let readMe = Self.read("core/Tools/windows/READ ME FIRST.txt")
        #expect(readMe.components(separatedBy: "{number}").count == 2, "READ ME FIRST.txt holds {number} exactly once")
    }

    /// Each product says it in the same words: the pages from DeskWords, the Mac's app from DeskBuildNumber, the iPad's
    /// from its own Words, which match Desk's.
    @Test func eachProductSaysItTheSameWay() {
        let page = Self.read("desk-web/desk.js"), ipad = Self.read("deck-app/Deck/Sources/Words.swift")
        let macApp = Self.read("desk-app/Desk/Sources/DeskApp.swift"), macView = Self.read("desk-app/Desk/Sources/ContentView.swift")
        #expect(page.contains("t(\"build.number\", { n })") && page.contains("t(\"build.development\")") && page.contains("\"shell.setTitle\""))
        #expect(macApp.contains("DeskBuildNumber.shown(number)") && macView.contains(".navigationSubtitle(MacBuild.shown)"))
        #expect(ipad.contains("n.map { \"Build \\($0)\" } ?? \"\(DeskWords.text("build.development"))\""))
        #expect(ipad.contains("\"Deckie for iPad, \" + build(n)"))
        #expect(DeskWords.text("build.number", ["n": "7"]) == "Build 7")
    }
}
