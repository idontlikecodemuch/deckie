import Foundation

/// The build number a tester reads out (D50, Dec 5, 2026): one small whole number, the same in the three Desks and the
/// iPad app built from one commit, shown as "Build 12". It comes from one file, `BUILD` at the top of the repository,
/// raised by one by hand as the first step of each hand-out. Desk for Windows carries it in `app/build-number.txt`
/// beside the engine (core/Tools/windows/package.sh copies it there), which the engine sends the window in `hello` as
/// `buildNumber`; Desk for Mac carries it in its Info.plist as `DeckieBuildNumber` (desk-app/project.yml's post-build
/// step, and desk-app/tools/release-mac.sh, write it); the iPad app as its CFBundleVersion. A Desk with none (run from
/// a checkout) says "Development build", never nothing and never 0. The commit's build mark (`DeskBuildMark`, D47)
/// stays beside it, as what ties a file to its commit.
public enum DeskBuildNumber {
    /// The file at the top of the repository, and the one beside the engine's program in the Windows zip.
    public static let sourceFile = "BUILD"
    public static let fileName = "build-number.txt"
    /// The Mac's Info.plist key.
    public static let infoKey = "DeckieBuildNumber"

    /// A build number from text: one whole number from 1 up, nothing else on its line (spaces and a line end aside).
    public static func parse(_ text: String?) -> Int? {
        guard let text else { return nil }
        let first = text.split(whereSeparator: { $0 == "\n" || $0 == "\r" || $0 == "\r\n" }).first.map(String.init) ?? ""
        let t = first.trimmingCharacters(in: .whitespaces)
        guard !t.isEmpty, t.count <= 6, t.allSatisfy({ $0.isASCII && $0.isNumber }), let n = Int(t), n > 0 else { return nil }
        return n
    }

    /// The number in `folder`'s `build-number.txt`; nil when it is missing or not a number.
    public static func read(in folder: URL?) -> Int? {
        guard let folder, let data = try? Data(contentsOf: folder.appendingPathComponent(fileName)) else { return nil }
        return parse(String(data: data, encoding: .utf8))
    }

    /// "Build 12", or "Development build" for a Desk with no number.
    public static func shown(_ n: Int?) -> String {
        n.map { DeskWords.text("build.number", ["n": "\($0)"]) } ?? DeskWords.text("build.development")
    }

    /// The window's title: "Deckie Desk · Build 12" ("Deckie Desk · Development build").
    public static func title(_ n: Int?) -> String {
        DeskWords.text("build.title", ["app": DeskWords.text("appName"), "build": shown(n)])
    }

    /// What clicking the build line copies, for a tester's email: "Deckie Desk for Mac, Build 12".
    /// `platform`: "Mac", "Windows" or "Linux" (`here`).
    public static func copyText(_ n: Int?, platform: String = here) -> String {
        DeskWords.text("build.copy", ["platform": platform, "build": shown(n)])
    }

    /// This computer's name in the copied line.
    public static var here: String {
        #if os(macOS)
        return "Mac"
        #elseif os(Windows)
        return "Windows"
        #else
        return "Linux"
        #endif
    }
}
