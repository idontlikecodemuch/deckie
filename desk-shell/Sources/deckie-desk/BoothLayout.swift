import Foundation

/// Booth's layout at small and large window sizes, part of `deckie-desk --check` (added Dec 6, 2026, after Build 5 by
/// hand on Windows found Booth's parts drawn over one another in a window of about 800 by 540).
///
/// After the check's first part has passed, the window is set to each size in `sizes` in turn, and at each the page
/// is put through Booth's states with a stand-in for the engine: listening with nothing heard, a song with a long
/// title and its picks, stopped, the REC menu open, Record each set switched off and on, and the first-time notice's
/// OK. In each state the page measures where Booth's parts are drawn and says what is wrong: two parts that overlap
/// (the head, the Now playing card, the picks, and each row of the foot; the parts inside the card; the controls in
/// the foot's row), a part cut off at the window's right edge or sideways scrolling, a Booth taller than the window
/// that does not scroll, the privacy line squeezed to a word a line, the REC menu outside the window or under
/// something, Escape or a click outside not closing it, the notice still shown with recording off, and an OK button
/// with something over it or that does not dismiss the notice.
///
/// The stand-in (`script`): once it starts, the page's requests are answered in the page and the engine's lines are
/// left out, so nothing reaches the engine: no microphone is opened and nothing is recorded or kept. The words are
/// the engine's own (its first message, before the stand-in starts). The songs and picks are made up, with names of
/// the openly licensed demo songs.
///
/// What it cannot see: the real engine's timing, a real microphone, the look (colours, spacing), and sizes larger
/// than the screen the check runs on (the window is then as large as the system allows, and the check says the size
/// it got).
enum BoothLayout {
    /// Page sizes asked for, in CSS pixels: the smallest the window can be (Desk.smallest), the Windows virtual
    /// machine's window of Dec 6, 2026 (about 800 by 540), a short window just wide enough for the song and its picks
    /// side by side (desk.css's narrow layout ends at 860), and three larger screens.
    static let sizes: [(Int, Int)] = [(Desk.smallest.width, Desk.smallest.height), (800, 540), (900, 560), (1024, 640), (1280, 800), (1600, 1000)]

    static let script = #"""
    (function () {
      "use strict";
      if (window.deckieBoothLayout) return;
      var CRATE = "booth-layout-check";
      var shell = window.deckieShell;
      var pass = shell.send, deliver = shell.receive;
      var rec = null;
      function tell(m) { deliver.call(shell, JSON.stringify(m)); }
      function toShell(m) { pass.call(shell, JSON.stringify(m)); }
      // From here the engine's lines are left out, and every request the page makes is answered here.
      shell.receive = function () {};
      shell.send = function (text) {
        var m;
        try { m = JSON.parse(text); } catch (e) { return; }
        if (m.id == null) { pass.call(shell, text); return; }
        var r = { re: m.id, ok: true };
        if (m.type === "booth.recordSettings") {
          if (typeof m.on === "boolean") rec.on = m.on;
          if (m.noticeSeen === true) rec.noticeSeen = true;
          r.on = rec.on; r.noticeSeen = rec.noticeSeen; r.folder = rec.folder;
        } else if (m.type === "booth.inputs") {
          r.inputs = [{ name: "Microphone (High Definition Audio Device)", default: true }, { name: "Line in (USB Audio Device)" }];
        } else if (m.type === "booth.listen") {
          r.songs = 7;
        }
        setTimeout(function () { tell(r); }, 0);
      };

      var wave = [];
      for (var i = 0; i < 48; i++) wave.push(-14 + 4 * Math.sin(i / 3) + (i % 8 === 0 ? 2 : 0));
      var SONG = { id: "layout-song", title: "Everything is groovy (How to move your body), the extended mix for the very late hours",
        artist: "Komiku", bpm: 120, camelot: "10B", seconds: 116, bars: 48, wave: wave };
      var pick = function (id, title, artist, bpmLine, moveLine, keys, tags, clash) {
        return { id: id, title: title, artist: artist, bpmLine: bpmLine, moveLine: moveLine, keys: keys, tags: tags, keysClash: clash };
      };
      var PICKS = [
        pick("p1", "Street of love", "Loyalty Freak Music", "120 BPM · pitch −0.4%", "blend / echo out · keys may clash", "10B → 8B", [], true),
        pick("p2", "Captain Glouglou contest", "Komiku", "120 BPM · pitch −0.5%", "short blend / echo out", "10B → 10B", ["tempo change", "deep cut"], false),
        pick("p3", "La montagne", "Komiku", "130 BPM", "no beat-match · brake / blend", "10B → 10B", ["tempo change", "deep cut"], false),
        pick("p4", "Roller Fever", "Loyalty Freak Music", "130 BPM · pitch +0.8%", "echo out / blend", "10B → 9B", ["tempo change"], false)];
      var MORE = [
        pick("m1", "Sweet They", "Loyalty Freak Music", "124 BPM", "blend", "10B → 11B", [], false),
        pick("m2", "Funky Tow", "Loyalty Freak Music", "118 BPM", "ramp blend", "10B → 10A", [], false)];

      var $ = function (s) { return document.querySelector(s); };
      var wait = function (ms) { return new Promise(function (go) { setTimeout(go, ms); }); };
      async function until(test, ms) {
        var end = Date.now() + (ms || 4000);
        while (!test()) { if (Date.now() > end) return false; await wait(25); }
        return true;
      }
      function shown(e) { return !!e && e.getClientRects().length > 0 && getComputedStyle(e).visibility !== "hidden"; }
      function box(e) { return e.getBoundingClientRect(); }
      function cross(a, b) {
        return Math.min(a.right, b.right) - Math.max(a.left, b.left) > 0.5 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 0.5;
      }
      function onTop(e) {
        var r = box(e), x = r.left + r.width / 2, y = r.top + r.height / 2;
        if (x < 0 || y < 0 || x > innerWidth || y > innerHeight) return false;
        var h = document.elementFromPoint(x, y);
        return !!h && (h === e || e.contains(h));
      }
      function lineHeight(e) {
        var cs = getComputedStyle(e);
        return parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.25;
      }
      function key(name) {
        var target = document.activeElement || document.body;
        target.dispatchEvent(new KeyboardEvent("keydown", { key: name, bubbles: true, cancelable: true }));
      }
      function press(e) { e.dispatchEvent(new MouseEvent("mousedown", { bubbles: true, cancelable: true, view: window })); }

      var PAGE = [[".booth-top", "the head"], ["#booth-card", "the Now playing card"], ["#booth-picks", "the picks"],
        [".booth-controls", "the Listen with row"], ["#booth-silent", "the input's note"], ["#booth-rec-trouble", "the recording's note"],
        ["#booth-rec-notice", "the first-time notice"], ["#booth-privacy", "the privacy line"]];
      var CARD = [["#booth-card > .booth-group", "Now playing"], ["#booth-song", "the title"], ["#booth-artist", "the artist"],
        ["#booth-facts", "tempo and key"], ["#booth-note", "the card's note"], ["#booth-wave", "the wave"],
        ["#booth-song-part .booth-times", "the times"], ["#booth-wait-title", "the waiting title"], ["#booth-state", "the state line"],
        ["#booth-progress", "the progress"], ["#booth-start", "Start listening"], ["#booth-again", "Try again"]];
      var ROWS = [
        ["the head", [[".booth-names", "the heading"], ["#booth-leave", "Back to songs"]]],
        ["the song's facts", [["#booth-tempo", "tempo"], ["#booth-key", "key"], ["#booth-pitch", "pitch"]]],
        ["the foot's row", [[".booth-input-row", "Listen with"], ["#booth-meter", "the level"], ["#booth-stop", "Stop listening"],
          ["#booth-rec-chip", "the REC chip"]]],
        ["the picks' head", [["#booth-picks-title", "Picks"], [".booth-dial", "Shuffle"]]]];
      function parts(list) {
        return list.map(function (p) { return { e: $(p[0]), name: p[1] }; }).filter(function (p) { return shown(p.e); });
      }
      function apart(list, where, out) {
        var ps = parts(list);
        for (var i = 0; i < ps.length; i++) for (var j = i + 1; j < ps.length; j++) {
          if (cross(box(ps[i].e), box(ps[j].e))) out.push(where + ": " + ps[i].name + " overlaps " + ps[j].name);
        }
        return ps;
      }
      function within(ps, r, where, what, out) {
        ps.forEach(function (p) {
          var b = box(p.e);
          if (b.left < r.left - 0.5 || b.right > r.right + 0.5 || b.top < r.top - 0.5 || b.bottom > r.bottom + 0.5) {
            out.push(where + ": " + p.name + " is outside " + what);
          }
        });
      }

      /// What is wrong with Booth as it is drawn now.
      function measure(scene) {
        var out = [], section = $("#booth");
        if (!shown(section)) return [scene + ": Booth is not showing"];
        var s = box(section), cs = getComputedStyle(section);
        var page = apart(PAGE, scene, out);
        within(page, { left: s.left, right: s.left + section.clientWidth, top: -1e9, bottom: 1e9 }, scene, "the window's width", out);
        if (section.scrollWidth > section.clientWidth + 1 && !/hidden|clip/.test(cs.overflowX)) {
          out.push(scene + ": Booth scrolls sideways (" + section.scrollWidth + " wide in " + section.clientWidth + ")");
        }
        if (section.scrollHeight > section.clientHeight + 1 && !/auto|scroll/.test(cs.overflowY)) out.push(scene + ": Booth is taller than the window and does not scroll");
        if (s.bottom > innerHeight + 0.5) out.push(scene + ": Booth runs past the window's foot");
        var card = $("#booth-card");
        if (shown(card)) within(apart(CARD, scene + ", in the card", out), box(card), scene + ", in the card", "the card", out);
        ROWS.forEach(function (row) { apart(row[1], scene + ", " + row[0], out); });
        Array.prototype.forEach.call(document.querySelectorAll("#booth .booth-pick"), function (li, k) {
          var main = li.querySelector(".booth-pick-main"), side = li.querySelector(".booth-pick-side");
          if (shown(main) && shown(side) && cross(box(main), box(side))) out.push(scene + ": pick " + (k + 1) + "'s name overlaps its keys");
        });
        var privacy = $("#booth-privacy");
        if (shown(privacy)) {
          var r = box(privacy), lines = Math.round(r.height / lineHeight(privacy));
          if (lines > 4 || r.width < Math.min(240, section.clientWidth - 1)) {
            out.push(scene + ": the privacy line is squeezed (" + Math.round(r.width) + " px wide, " + lines + " lines)");
          }
        }
        return out;
      }

      async function settle(asked) {
        // The window has just been sized: wait for the size asked for (a moment at most: the system may give another),
        // then until the page's size holds still.
        await until(function () { return innerWidth === asked[0] && innerHeight === asked[1]; }, 1500);
        var last = "", same = 0;
        return until(function () {
          var now = innerWidth + "x" + innerHeight;
          same = now === last ? same + 1 : 0; last = now;
          return same >= 8;
        }, 4000);
      }

      async function run(asked) {
        var out = [], seen = [];
        var look = function (scene) { seen.push(scene); measure(scene).forEach(function (p) { if (out.indexOf(p) < 0) out.push(p); }); };
        var done = function (extra) {
          var result = { type: "shell.boothLayout", asked: asked, got: [innerWidth, innerHeight], scenes: seen, problems: out.concat(extra || []) };
          toShell(result);
          return result;
        };
        await settle(asked);
        rec = { on: true, noticeSeen: false, folder: "D:/DJ music/Deckie/Sets" };
        var button = $("#booth-button");
        if (button && button.getAttribute("aria-pressed") === "true") $("#booth-leave").click();
        tell({ event: "state", current: { id: CRATE, name: "My crate", hasSongs: true, sources: [] }, undo: null, redo: null });
        tell({ event: "songs", crate: CRATE, songs: [], unsigned: 0, notIn: 0 });
        await wait(30);
        button = $("#booth-button");
        if (!shown(button)) return done(["the Booth switch is not in the bar"]);
        button.click();
        if (!(await until(function () { return shown($("#booth-stop")); }))) return done(["Booth did not start listening"]);
        var state = function (s) { tell({ event: "booth.state", crate: CRATE, state: s }); };

        state("nothingHeard");
        tell({ event: "booth.recording", crate: CRATE, state: "recording", seconds: 10 });
        await wait(80);
        look("listening, nothing heard yet, the first-time notice showing");
        var notice = $("#booth-rec-notice");
        if (!shown(notice)) out.push("the first-time notice is not shown the first time");
        else if ($("#booth-rec-notice-text").textContent.indexOf("D:\\DJ music\\Deckie\\Sets") < 0) out.push("the notice gives a Windows folder with forward slashes");

        state("listening");
        tell({ event: "booth.playing", crate: CRATE, song: SONG, place: 47, rate: 1, pitch: 0.4 });
        tell({ event: "booth.picks", crate: CRATE, for: SONG.id, shuffle: 0.5, picks: PICKS, morePicks: MORE, more: 9 });
        tell({ event: "booth.recording", crate: CRATE, state: "recording", seconds: 51 });
        await wait(80);
        look("a song with a long title, its picks");
        var title = $("#booth-song");
        if (shown(title)) seen.push("(the title takes " + Math.round(box(title).height / lineHeight(title)) + " lines)");

        $("#booth-stop").click();
        await wait(80);
        look("stopped");

        var chip = $("#booth-rec-chip"), menu = $(".booth-rec-menu"), details = $("#booth-rec");
        chip.scrollIntoView({ block: "nearest" });
        chip.click();
        await wait(80);
        look("the REC menu open");
        if (!details.open || !shown(menu)) out.push("the REC chip does not open its menu");
        else {
          var m = box(menu);
          if (m.left < -0.5 || m.top < -0.5 || m.right > innerWidth + 0.5 || m.bottom > innerHeight + 0.5) {
            out.push("the REC menu is cut off by the window (" + [m.left, m.top, m.right, m.bottom].map(Math.round).join(", ") + " in " + innerWidth + " by " + innerHeight + ")");
          }
          if (!onTop(menu)) out.push("something is drawn over the REC menu");
          key("Escape");
          await wait(60);
          if (details.open) { out.push("Escape does not close the REC menu"); details.open = false; await wait(30); }
          chip.click();
          await wait(60);
          press($("#booth-heading"));
          await wait(60);
          if (details.open) { out.push("a click outside does not close the REC menu"); details.open = false; await wait(30); }
        }

        chip.click();
        await wait(60);
        $("#booth-rec-each").click();
        await wait(80);
        look("Record each set switched off");
        if (shown(notice)) out.push("the first-time notice still shows with Record each set off");
        $("#booth-rec-each").click();
        await wait(80);
        if (!shown(notice)) out.push("the first-time notice does not come back with Record each set on again");
        key("Escape");
        await wait(60);

        var ok = $("#booth-rec-notice-ok");
        if (shown(ok)) {
          ok.scrollIntoView({ block: "nearest" });
          await wait(30);
          if (!onTop(ok)) out.push("the notice's OK cannot be clicked: something is drawn over it");
          ok.click();
          await wait(80);
          if (shown(notice)) out.push("OK does not dismiss the first-time notice");
          look("after OK");
        }
        $("#booth-leave").click();
        return done();
      }

      window.deckieBoothLayout = { run: run, measure: measure };
    })();
    """#
}
