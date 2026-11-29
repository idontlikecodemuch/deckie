import Foundation

/// Which hand-out file this Desk came from (Nov 29, 2026): the day it was built and the commit, "Nov 28, 2026
/// (d9ccff9)", so a tester's report can be tied to the exact code (docs/product/tester-builds.md). The mark is written
/// when the file is built, never by hand, by tools/build-mark.sh: Desk for Windows' package puts it in
/// `app/build-mark.txt` beside the engine (core/Tools/windows/package.sh); Desk for Mac carries it in its Info.plist
/// and its About box (desk-app/tools/release-mac.sh). A Desk run from a checkout has none.
public enum DeskBuildMark {
    /// The file beside the engine's program that holds the mark, one line.
    public static let fileName = "build-mark.txt"
    /// The longest mark read; anything longer is not a mark.
    static let longest = 80

    /// The mark in `folder`'s `build-mark.txt`: its first line, trimmed; nil when the file is missing, empty or not a
    /// mark (too long, not text).
    public static func read(in folder: URL?) -> String? {
        guard let folder, let data = try? Data(contentsOf: folder.appendingPathComponent(fileName)),
              let text = String(data: data, encoding: .utf8) else { return nil }
        let first = text.split(whereSeparator: { $0 == "\n" || $0 == "\r" || $0 == "\r\n" }).first.map(String.init) ?? ""
        let mark = first.trimmingCharacters(in: .whitespaces)
        guard !mark.isEmpty, mark.count <= longest else { return nil }
        return mark
    }
}
