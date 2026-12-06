import SwiftUI
import DeckieCrate
import DeckieDesk
import DeckieBuild
import DeckieDisc

struct ContentView: View {
    @EnvironmentObject var model: DeskModel
    @Environment(\.undoManager) private var undoManager
    @State private var renameText = ""

    var body: some View {
        Group {
            if model.running { RunView() }
            else if model.boothOn, let c = model.current, model.crate != nil { BoothView(booth: model.booth).id(c.id) }
            else if let r = model.finished { FinishedView(report: r) }
            else if model.crate != nil { CrateView() }
            else if let u = model.unreadable { UnreadableCrateView(unreadable: u) }
            else { EmptyCrateView() }
        }
        .safeAreaInset(edge: .top) { EngineMissingBanner() }
        .navigationTitle(model.shownName)
        // The build a tester reads out (D50), in the title bar under the crate's name: "Build 12".
        .navigationSubtitle(MacBuild.shown)
        .toolbar {
            // The crate's icon and name, always; a click renames it (research AE). The menu beside it switches crates.
            ToolbarItem(placement: .navigation) { HStack { CrateName(); CrateMenu() }.controlSize(Look.Toolbar.controlSize) }
            // The listening mode's switch (Booth.swift), for a crate with songs.
            // Lit while Booth shows (its ground's colour), as the pages' switch.
            ToolbarItem(placement: .navigation) {
                if model.crate != nil {
                    Toggle(isOn: $model.boothOn) { Label(Words.t("booth.mode"), systemImage: model.boothOn ? "dot.radiowaves.left.and.right" : "ear") }
                        .toggleStyle(.button).tint(BoothLook.ground.on).help(Words.t("booth.modeHelp")).controlSize(Look.Toolbar.controlSize)
                }
            }
            // The crate's editing buttons leave the toolbar while Booth shows, as on the pages.
            ToolbarItemGroup(placement: .primaryAction) {
                if !model.boothOn { AddMusicMenu().controlSize(Look.Toolbar.controlSize) }
                if model.crate != nil && !model.boothOn {
                    Menu {
                        Button(Words.t("pasteList")) { model.tool = "paste" }
                        Button(Words.t("namesFromFileNames")) { model.tool = "pattern" }
                        Button(Words.t("namesFromPlaylist")) { model.tool = "playlist" }
                        Divider()
                        Button(Words.t("looksRight")) { model.check(Array(model.selection)) }
                            .disabled(!model.selection.contains { id in model.crate?.tracks.first { $0.id == id }.map { model.reason($0) == "guess" } == true })
                        Divider()
                        // The lookup (D36), named for its service: the selection, or the songs that need a name.
                        Button { model.selection.isEmpty ? model.lookUp(scope: "songs") : model.lookUp(scope: model.selection.count == 1 ? "song" : "songs", ids: Array(model.selection)) }
                            label: { Label(Words.t("lookupMany"), systemImage: LookupStyle.icon) }
                        Button(Words.t("lookupSentLink")) { model.showSent = true }
                    } label: { Label(Words.t("nameTools"), systemImage: "character.cursor.ibeam") }
                    .disabled(model.running).controlSize(Look.Toolbar.controlSize)
                    Button { model.showSources.toggle() } label: {
                        Label(model.showSources ? Words.hideSources : Words.sources, systemImage: "list.bullet.indent")
                    }
                    .help(Words.sourcesHelp).disabled(model.running).controlSize(Look.Toolbar.controlSize)
                    Button { model.showImportLog = true } label: { Label(Words.whatDidntGoIn, systemImage: "list.bullet.rectangle") }
                        .disabled(model.running).controlSize(Look.Toolbar.controlSize)
                    Button { model.sendToIPad() } label: { Label(Words.sendToIPad, systemImage: "square.and.arrow.up") }
                        .help(Words.sendHelp).disabled(model.running).controlSize(Look.Toolbar.controlSize)
                }
            }
        }
        // Booth's ground reaches the toolbar too (the owner's, Nov 21, 2026: obvious which mode is showing).
        .toolbarBackground(model.boothOn ? BoothLook.ground.bar : Color.clear, for: .windowToolbar)
        .toolbarBackground(model.boothOn ? .visible : .automatic, for: .windowToolbar)
        .toolbarColorScheme(model.boothOn ? .dark : nil, for: .windowToolbar)
        .onAppear { model.undoManager = undoManager }
        .onChange(of: undoManager) { _, u in model.undoManager = u }
        .sheet(isPresented: $model.showImportLog) { ImportLogView() }
        .sheet(isPresented: $model.showFilm) { QuickStartPlayer().environmentObject(model) }
        .sheet(item: $model.addStep) { step in AddStepSheet(step: step).environmentObject(model) }
        // A folder, a drive or a disc dropped on the window is added as Add folder adds one.
        .onDrop(of: [.fileURL], isTargeted: nil) { providers in
            for p in providers {
                _ = p.loadObject(ofClass: URL.self) { url, _ in
                    guard let url else { return }
                    Task { @MainActor in model.dropped([url]) }
                }
            }
            return !providers.isEmpty
        }
        .alert(Words.appName, isPresented: Binding(get: { model.errorText != nil }, set: { if !$0 { model.errorText = nil } })) {
            Button(Words.ok) { model.errorText = nil }
        } message: { Text(model.errorText ?? "") }
        .alert(model.renaming.map { Words.renameTitle($0.name) } ?? "",
               isPresented: Binding(get: { model.renaming != nil }, set: { if !$0 { model.renaming = nil } })) {
            TextField(Words.nameField, text: $renameText)
            Button(Words.renameButton) { if let c = model.renaming { model.rename(c, to: renameText) }; model.renaming = nil }
            Button(Words.cancel, role: .cancel) { model.renaming = nil }
        }
        .onChange(of: model.renaming) { _, c in if let c { renameText = c.name } }
        .confirmationDialog(model.deleting.map { Words.deleteCrateTitle($0.name) } ?? "",
                            isPresented: Binding(get: { model.deleting != nil }, set: { if !$0 { model.deleting = nil } })) {
            Button(Words.delete, role: .destructive) { if let c = model.deleting { model.delete(c) }; model.deleting = nil }
            Button(Words.cancel, role: .cancel) { model.deleting = nil }
        } message: { Text(Words.deleteCrateBody) }
        .confirmationDialog(removeTitle, isPresented: Binding(get: { model.removing != nil }, set: { if !$0 { model.removing = nil } })) {
            Button(Words.remove, role: .destructive) {
                if let s = model.removing { model.removeSource(s); model.finished = nil }
                model.removing = nil
            }
            Button(Words.cancel, role: .cancel) { model.removing = nil }
        } message: { Text(Words.removeBody(model.crate?.entriesOnlyOn(source: model.removing ?? nil).count ?? 0)) }
    }

    private var removeTitle: String {
        guard let s = model.removing else { return "" }
        return Words.removeTitle(s ?? Words.musicFolderName, model.current?.name ?? "")
    }
}

/// The way to the other crates, beside the crate's name: each crate, then New crate, rename and delete.
struct CrateMenu: View {
    @EnvironmentObject var model: DeskModel
    var body: some View {
        Menu {
            ForEach(model.crates, id: \.id) { c in
                Button { model.show(c) } label: {
                    if c.id == model.current?.id { Label(c.name, systemImage: "checkmark") } else { Text(c.name) }
                }
            }
            if !model.crates.isEmpty { Divider() }
            Button(Words.newCrate) { model.newCrate() }
            if let c = model.current {
                Divider()
                Button(Words.renameCrate) { model.renaming = c }
                Button(Words.deleteCrate) { model.deleting = c }
            }
        } label: {
            Label(Words.crateMenuHelp, systemImage: "chevron.down").labelStyle(.iconOnly)
        }
        .help(Words.crateMenuHelp)
        .disabled(model.running)
    }
}

struct EmptyCrateView: View {
    // As it is while it fits; in a scroll view when it does not. In a small window, or with the quick start's steps in
    // words, the first screen is taller than the window: nothing is cut off or shortened (seen Nov 23, 2026 at the
    // smallest window: the body ended in "…" and the last line was below the window).
    var body: some View {
        ViewThatFits(in: .vertical) {
            FirstScreen()
            ScrollView(.vertical) { FirstScreen().frame(maxWidth: .infinity) }
        }
    }
}

/// The first screen's content (EmptyCrateView places it).
struct FirstScreen: View {
    @EnvironmentObject var model: DeskModel
    var body: some View {
        VStack(spacing: Look.Space.firstScreen) {
            // The quick start, offered at the top until the DJ hides it (D46).
            // It takes the place of the crate's big drawing while it is offered, as on the pages.
            if model.quickStart.offers { QuickStartCard() } else { CrateIcon(size: Look.First.crateIcon).foregroundStyle(.secondary) }
            Text(Words.firstTitle).font(Look.Fonts.screenTitle)
            Text(Words.firstBody)
                .multilineTextAlignment(.center).foregroundStyle(.secondary).frame(maxWidth: Look.Size.firstBodyWidth)
                .fixedSize(horizontal: false, vertical: true)
            // Quieter than the body: "Your music never leaves this Mac."
            Text(Words.firstNote).font(Look.Fonts.firstNote).foregroundStyle(.tertiary).multilineTextAlignment(.center)
            PendingBanner()
            // The crate's name, filled in; then the three ways in, the same as everywhere music is added (research AE).
            NewCrateNameField()
            AddWayButtons(prominent: true)
            HStack {
                Button(Words.withRekordbox) { model.askRekordbox() }
                Button(Words.importCrateFile) { model.askImport() }
            }
            .font(Look.First.importFont)
            Text(Words.dropHere).foregroundStyle(.tertiary)
        }.padding(Look.Space.firstScreenPadding)
    }
}

/// A crate whose crate file is there and could not be read (the review of Nov 21, 2026): the plain line in place of
/// the songs, never an empty crate, with Rebuild this crate when Desk can put it right (CrateRebuild), and the
/// reader's own words folded away under Details.
struct UnreadableCrateView: View {
    @EnvironmentObject var model: DeskModel
    let unreadable: CrateUnreadable
    @State private var showDetail = false
    var body: some View {
        VStack(spacing: Look.Space.firstScreen) {
            Image(systemName: "exclamationmark.triangle").font(Look.Fonts.screenTitle).foregroundStyle(Look.Colour.warning)
            Text(Words.t("crateUnreadable")).font(Look.Fonts.screenTitle)
            Text(Words.t(model.canRebuild ? "crateUnreadableHelp" : "crateUnreadableNoRebuild"))
                .multilineTextAlignment(.center).foregroundStyle(.secondary).frame(maxWidth: Look.Size.firstBodyWidth)
            if model.canRebuild {
                Button(Words.t("rebuildCrate")) { model.rebuild() }
                    .buttonStyle(.borderedProminent).help(Words.t("rebuildCrateHelp"))
            }
            DisclosureGroup(Words.t("crateUnreadableDetails"), isExpanded: $showDetail) {
                Text(unreadable.detail).font(Look.Fonts.unreadableDetail).foregroundStyle(.secondary).textSelection(.enabled)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            .frame(maxWidth: Look.Size.firstBodyWidth)
        }.padding(Look.Space.firstScreenPadding)
    }
}

/// A run of this crate that stopped before it finished, and the way to carry it on.
/// Desk without the part that reads music: said at once, at the top of every screen, with what to do. Add music is
/// off meanwhile (AddWayButtons, AddMusicMenu).
struct EngineMissingBanner: View {
    @EnvironmentObject var model: DeskModel
    var body: some View {
        if model.cannotRead {
            HStack(spacing: Look.Space.pendingBanner) {
                Image(systemName: "exclamationmark.triangle").foregroundStyle(Look.Colour.warning)
                VStack(alignment: .leading) {
                    Text(Words.engineMissing)
                    Text(Words.engineMissingHelp)
                }
            }
            .font(Look.Fonts.banner).padding(Look.Space.bannerPadding)
            .background(.quaternary, in: RoundedRectangle(cornerRadius: Look.Shape.banner))
            .padding(Look.Space.bannerPadding)
            .accessibilityElement(children: .combine)
        }
    }
}

struct PendingBanner: View {
    @EnvironmentObject var model: DeskModel
    var body: some View {
        if let p = model.pending {
            let here = DeskRun.canCarryOn(p, home: model.home)
            HStack(spacing: Look.Space.pendingBanner) {
                Image(systemName: "exclamationmark.circle").foregroundStyle(Look.Colour.warning)
                Text(Words.stoppedReading(p.name))
                if here { Button(Words.carryOn) { model.carryOn() } }
                else { Text(p.musicCD != nil ? Words.t("putDiscBack", ["read": p.name]) : Words.putBack(p.name)).foregroundStyle(.secondary) }
            }
            .font(Look.Fonts.banner).padding(Look.Space.bannerPadding).background(.quaternary, in: RoundedRectangle(cornerRadius: Look.Shape.banner))
        }
    }
}

/// The run (D37): the plain facts first (songs done, time left, what didn't go in, that it can be left), a quiet line
/// that changes, the song Desk just read with what it found, the figures so far, and the crate as a wall of waves
/// (RunScreen.swift). The run's list of files is kept, folded away.
struct RunView: View {
    @EnvironmentObject var model: DeskModel
    @Environment(\.accessibilityReduceMotion) private var reduce
    @State private var showList = false
    var body: some View {
        ScrollView {
            content.padding(Look.Space.runScreenPadding).frame(maxWidth: Look.Size.runScreenWidth)
                .frame(maxWidth: .infinity)
        }
        .onAppear { model.watch.reduceMotion = reduce }
        .onChange(of: reduce) { _, r in model.watch.reduceMotion = r }
        .onReceive(NotificationCenter.default.publisher(for: NSWindow.didChangeOcclusionStateNotification)) { n in
            // Drawing stops while the window is hidden; the songs keep arriving and show when it is back.
            if let w = n.object as? NSWindow, !w.isSheet { model.watch.visible = w.occlusionState.contains(.visible) }
        }
    }

    private var content: some View {
        VStack(alignment: .leading, spacing: RunLook.gap) {
            // The crate's name, to rename while it is read, and Stop (research AE).
            RunHeader()
            // The title names what is read; a long name is cut short on one line, and the whole title is its tooltip.
            Text(Words.runTitle(model.runRead)).font(Look.Fonts.screenTitle).lineLimit(1).truncationMode(.tail)
                .help(Words.runTitle(model.runRead))
            Text(Words.runReading(model.runRead, into: model.shownName)).foregroundStyle(.secondary)
            if model.discAsk != nil {
                // A music CD with no name of its own: asked once, in passing; the run never waits (letter AA, 2.5).
                VStack(alignment: .leading, spacing: Look.Space.discAsk) {
                    (Text(Words.t("askDiscNameTitle")).fontWeight(Look.Fonts.discAskTitleWeight) + Text(Words.askDiscNameBodyAfterTitle()).foregroundColor(.secondary))
                    HStack {
                        TextField(Words.nameField, text: $model.discAnswer).textFieldStyle(.roundedBorder).onSubmit { model.nameDisc() }
                        Button(Words.ok) { model.nameDisc() }.buttonStyle(.borderedProminent)
                    }
                }.padding(Look.Space.discAskPadding).background(.quaternary, in: RoundedRectangle(cornerRadius: Look.Shape.discAsk))
            }
            RunProgressLine(watch: model.watch)
            // What is happening, above the song card (the owner's note of Nov 21, 2026): the quiet line, then "you can
            // leave this running", close together as one small block.
            VStack(alignment: .leading, spacing: RunLook.sayingLeaveGap) {
                SayingLine(watch: model.watch)
                Text(DeskWords.text("leaveRunning")).font(Look.Fonts.leaveRunning).foregroundStyle(.tertiary)
                // That Stop keeps what was read (D46, research AG): said here, not only in Stop's tooltip.
                Text(DeskWords.text("stopAnyTime")).font(Look.Fonts.leaveRunning).foregroundStyle(.tertiary)
            }
            // The song card: the song (or songs) being worked on; when none is, the last song in.
            SongCardSlot(watch: model.watch)
            FiguresView(watch: model.watch)
            WallView(watch: model.watch, songs: model.watch.wallSongs, title: DeskWords.text("wallTitle"))
            DisclosureGroup(DeskWords.text("runListTitle"), isExpanded: $showList) {
                VStack(alignment: .leading, spacing: Look.Space.runList) {
                    ForEach(model.runLines.suffix(200).indices, id: \.self) { i in
                        Text(model.runLines.suffix(200)[i]).font(Look.Fonts.runListLine).lineLimit(1)
                    }
                }.frame(maxWidth: .infinity, alignment: .leading)
            }
            .font(Look.Fonts.runList).foregroundStyle(.secondary)
        }
    }
}

/// The song card's place: the song being worked on, its parts filling in; under it, the other songs worked on at
/// once, a row each with its step.
struct SongCardSlot: View {
    @EnvironmentObject var model: DeskModel
    @ObservedObject var watch: RunWatch
    var body: some View {
        VStack(alignment: .leading, spacing: RunLook.gap) {
            RunSongCard(watch: watch, total: model.runTotal, disc: model.runIsMusicCD)
            if !watch.rows.isEmpty {
                VStack(alignment: .leading, spacing: RunLook.nowRowsGap) {
                    Text(RunNow.alsoLine(watch.rows.count)).font(RunLook.nowAheadFont).foregroundStyle(.secondary)
                    ForEach(watch.rows, id: \.rel) { song in
                        HStack(alignment: .firstTextBaseline, spacing: RunLook.nowRowGap) {
                            HStack(spacing: RunLook.stageNameGap) {
                                Text(song.name).fontWeight(RunLook.stageValueWeight).lineLimit(1)
                                if let a = song.artist { Text(a).foregroundStyle(.secondary).lineLimit(1) }
                            }
                            Spacer(minLength: 0)
                            Text(song.stage).foregroundStyle(.secondary).lineLimit(1).layoutPriority(1)
                        }
                    }
                }
                .padding(.horizontal, RunLook.nowRowsInset)
            }
        }
    }
}

/// The plain facts, always in view: songs done of songs found, the step, what didn't go in, the time left.
struct RunProgressLine: View {
    @EnvironmentObject var model: DeskModel
    @ObservedObject var watch: RunWatch
    @Environment(\.accessibilityReduceMotion) private var reduce
    var body: some View {
        if model.runTotal > 0 {
            ProgressView(value: Double(model.runDone), total: Double(model.runTotal))
                .tint(RunLook.accent)
                .shadow(color: RunLook.accent.opacity(watch.moment == "songs" && !reduce ? RunLook.momentGlowOpacity : 0), radius: RunLook.momentGlowRadius)
                .animation(.easeOut(duration: RunLook.momentFlash), value: watch.moment)
            HStack {
                Text(Words.doneOf(model.runDone, model.runTotal))
                if watch.figures.notIn > 0 { Text(Words.filesDidntGoIn(watch.figures.notIn)).foregroundStyle(Look.Colour.warning) }
                Spacer()
                if let r = model.runRemaining { Text(Words.timeLeft(r)).foregroundStyle(.secondary) }
            }.font(Look.Fonts.runProgress)
        } else { ProgressView().controlSize(.small) }
    }
}

/// After a run: how many songs went in, how many did not and why, how long it took, and the next step.
struct FinishedView: View {
    @EnvironmentObject var model: DeskModel
    let report: RunReport
    /// Stopped by the DJ (Stop): the songs read are in, and the rest can be carried on.
    private var stopped: Bool { report.stopped == true }
    /// The drive was taken out part-way (songs `source_gone`): said in place of a tick and "That's the lot"; adding it
    /// again reads the rest (the pages say the same).
    private var gone: Int { report.notReadGone }

    var body: some View {
        ScrollView {
        VStack(spacing: Look.Space.finishedScreen) {
            Image(systemName: stopped || gone > 0 ? "pause.circle" : "checkmark.circle").font(Look.Fonts.finishedIcon).foregroundStyle(.secondary)
            Text(gone > 0 ? report.goneTitle
                 : stopped ? Words.stoppedTitle(report.songsRead ?? report.wentIn, report.read, report.crate) : Words.finishedTitle(report.read, report.crate))
                .font(Look.Fonts.screenTitle)
            if gone > 0 { Text(report.goneBody).foregroundStyle(.secondary) }
            else if stopped { Text(Words.stoppedBody).foregroundStyle(.secondary) }
            // The crate as sound (D37): the run's songs, one line each, as they joined, and the run's last moment.
            if !model.watch.songs.isEmpty {
                VStack(alignment: .leading, spacing: Look.Space.finishedWall) {
                    if let line = model.watch.finishedLine { Text(line).fontWeight(Look.Fonts.finishedMomentWeight) }
                    WallView(watch: model.watch, songs: model.watch.songs, title: DeskWords.text("wallTitleDone", ["read": report.read]))
                }
                .frame(maxWidth: Look.Size.finishedWallWidth)
            }
            VStack(alignment: .leading, spacing: Look.Space.finishedSummary) {
                // Songs as the crate counts them (a song in two places once), how far a stopped run got, and why
                // files and songs differ when they do (RunReport.summaryLines, the pages say the same).
                ForEach(report.summaryLines, id: \.self) { Text($0) }
                if report.notInCount > 0 {
                    Text(Words.didntGoIn(report.notInCount))
                    ForEach(report.notIn.keys.sorted(), id: \.self) { r in
                        Text(Words.reasonCount(r, report.notIn[r]!)).foregroundStyle(.secondary).padding(.leading, Look.Space.finishedIndent)
                    }
                }
                if report.foldersLeftOut > 0 { Text(Words.foldersLeftOut(report.foldersLeftOut)).foregroundStyle(.secondary) }
                if let local = report.local {
                    ForEach(LocalLines.keyLines(local), id: \.self) { Text($0) }
                    if let d = report.disc, d.text != "names" { Text(Words.t(d.text == "none" ? "discNoNames" : "discDriveNoNames")) }
                    if let d = report.disc, d.named > 0 { Text(Words.c("discNamed", d.named)) }
                    // The count is the list's (letter AA, 3.2): no title, no artist, or Desk's guess.
                    let need = model.needingNames.count
                    HStack {
                        Text(need == 0 ? Words.everySongHasAName : Words.needName(need))
                        if need > 0 {
                            Button(report.disc.map { $0.text != "names" } == true ? Words.t("nameThem") : Words.showThem) {
                                model.onlyNeedName = true; model.finished = nil
                            }.buttonStyle(.link)
                        }
                    }
                    if need > 0 { Text(Words.t("needNameHelp")).foregroundStyle(.secondary) }
                    if let d = report.disc, d.damagedSectors > 0 { Text(Words.t("discDamaged")).foregroundStyle(.secondary) }
                    ForEach(LocalLines.notes(local), id: \.self) { Text($0).foregroundStyle(.secondary) }
                }
                Text(Words.took(report.seconds, perMinute: report.songsPerMinute)).foregroundStyle(.secondary)
            }
            .frame(maxWidth: Look.Size.finishedSummaryWidth, alignment: .leading)
            Text(Words.nextStep).padding(.top, Look.Space.nextStepAbove)
            // How the file gets to the iPad, and what happens there (D46, research AG): the Mac's finished screen had
            // neither.
            Text(Words.t("sendToIPadHow")).foregroundStyle(.secondary).multilineTextAlignment(.center)
                .frame(maxWidth: Look.Size.finishedSummaryWidth)
            Text(Words.t("thenOpenInDeckie")).foregroundStyle(.secondary).multilineTextAlignment(.center)
                .frame(maxWidth: Look.Size.finishedSummaryWidth)
            HStack {
                if stopped, model.pending != nil { Button(Words.carryOn) { model.carryOn() }.buttonStyle(.borderedProminent) }
                Button(Words.sendToIPad) { model.sendToIPad() }.buttonStyle(.borderedProminent)
                // A way back to add more (research AE, finding 1), and to take back out what should not have gone in.
                AddMusicMenu(label: Words.addMoreMusic).fixedSize()
                if model.crate?.discPlan.contains(where: { $0.name == report.read }) == true {
                    Button(Words.takeBackOut) { model.removing = .some(report.read) }
                }
                if report.notInCount > 0 || report.damaged > 0 { Button(Words.whatDidntGoIn) { model.showImportLog = true } }
                Button(Words.seeSongs) { model.finished = nil }
            }
        }
        .padding(Look.Space.finishedScreenPadding)
        .frame(maxWidth: .infinity)
        }
    }
}

/// The quiet line under the progress: a line for the step Desk is on, or something true it just found, or a moment.
/// It changes every several seconds and never jumps: a fade, or under reduced motion a plain change. The old line and
/// the new one cross in the same place, and the line keeps its height when empty, so the song card under it never moves.
struct SayingLine: View {
    @ObservedObject var watch: RunWatch
    @Environment(\.accessibilityReduceMotion) private var reduce
    var body: some View {
        ZStack(alignment: .leading) {
            Text(watch.saying)
                .fontWeight(watch.sayingIsMoment ? Look.Fonts.sayingMomentWeight : Look.Fonts.sayingWeight)
                .foregroundStyle(watch.sayingIsMoment ? .primary : .secondary)
                .lineLimit(1)
                .id(watch.saying)
                .transition(.opacity)
        }
        .frame(maxWidth: .infinity, minHeight: Look.Size.sayingMinHeight, alignment: .leading)
        .animation(reduce ? nil : .easeInOut(duration: RunLook.fade), value: watch.saying)
    }
}

struct CrateView: View {
    @EnvironmentObject var model: DeskModel
    var body: some View {
        VStack(spacing: 0) {
            if model.pending != nil { PendingBanner().padding(Look.Space.crateBanner) }
            HSplitView {
                TrackTable().frame(minWidth: Look.Size.tableMinWidth)
                if model.showSources { SourcesPanel().frame(minWidth: Look.Size.sourcesMinWidth, idealWidth: Look.Size.sourcesIdealWidth, maxWidth: Look.Size.sourcesMaxWidth) }
                Inspector().frame(minWidth: Look.Size.inspectorMinWidth, idealWidth: Look.Size.inspectorIdealWidth, maxWidth: Look.Size.inspectorMaxWidth)
            }
        }
        .safeAreaInset(edge: .bottom) {
            VStack(spacing: 0) {
                if model.listener.song != nil { PlayerBar(listener: model.listener) }
                Divider()
                CrateAddRow()
                StatusBar()
            }
        }
        .sheet(isPresented: Binding(get: { model.tool != nil }, set: { if !$0 { model.tool = nil } })) {
            if let kind = model.tool { ToolSheet(kind: kind).environmentObject(model) }
        }
        .sheet(isPresented: Binding(get: { model.lookup != nil }, set: { if !$0 { model.stopLookup(); model.lookup = nil } })) {
            LookupSheet().environmentObject(model)
                .sheet(isPresented: $model.showSent) { SentSheet().environmentObject(model) }
        }
        .sheet(isPresented: Binding(get: { model.showSent && model.lookup == nil }, set: { if !$0 { model.showSent = false } })) {
            SentSheet().environmentObject(model)
        }
    }
}

struct StatusBar: View {
    @EnvironmentObject var model: DeskModel
    var body: some View {
        HStack(spacing: Look.Space.statusBar) {
            if let c = model.crate {
                Text(Words.songs(c.tracks.count)).fontWeight(Look.Fonts.statusSongsWeight)
                // Neither a fingerprint (D35) nor a signature: the booth cannot name the song from its sound.
                let unsigned = c.tracks.filter { !$0.canBeRecognised }.count
                if unsigned > 0 { Text(Words.cantBeRecognised(unsigned)).foregroundStyle(.secondary) }
                let unnamed = model.needingNames.count
                if unnamed > 0 || model.onlyNeedName {
                    Button(model.onlyNeedName ? Words.showAllSongs : Words.needNameCount(unnamed)) { model.onlyNeedName.toggle() }
                        .buttonStyle(.link)
                }
                if model.onlyNeedName { Text(Words.onlyNeedName).foregroundStyle(.secondary) }
                if model.onlyNeedName && unnamed > 0 {
                    Button { model.lookUp(scope: "songs") } label: { Label(Words.c("lookupNeedsName", unnamed), systemImage: LookupStyle.icon) }
                        .buttonStyle(.bordered).tint(LookupStyle.net).controlSize(.small)
                }
                if let log = c.manifest.importLog {
                    let out = log.entries.filter { $0.reason != CrateManifest.ImportLog.Reason.damagedFrames }.count
                    if out > 0 {
                        Button(Words.filesDidntGoIn(out)) { model.showImportLog = true }.buttonStyle(.link)
                    }
                }
            }
            Spacer()
            if let u = model.undoLine, model.undoManager?.canUndo == true {
                Text(u)
                Button(Words.t("undo")) { model.undoLine = nil; model.undoManager?.undo() }.buttonStyle(.link)
            }
        }
        .font(Look.Fonts.statusBar).padding(.horizontal, Look.Space.statusBarH).padding(.vertical, Look.Space.statusBarV).background(.bar)
    }
}

/// The finished screen's and Look again's sentences about keys and names (D30).
enum LocalLines {
    /// "Keys: 212 from rekordbox, 40 from the file's tag.", the songs with no key, and where programs disagree.
    static func keyLines(_ s: LocalFactsSummary) -> [String] {
        var out: [String] = []
        let counts = s.report.keysFrom.sorted { $0.value != $1.value ? $0.value > $1.value : $0.key < $1.key }
            .map { (origin: $0.key, n: $0.value) }
        if !counts.isEmpty { out.append(Words.keysLine(counts)) }
        if s.report.keysNotRead > 0 { out.append(Words.keysNone(s.report.keysNotRead)) }
        // Deckie's own reader (D33, D36), as the pages say it: of the songs with no key, those it is not sure of; and
        // the songs with a home note, which are not counted in the line above.
        if s.report.keysNotSure > 0 { out.append(Words.keysNotSure(s.report.keysNotSure)) }
        if s.report.keysHomeNote > 0 { out.append(Words.keysHomeNote(s.report.keysHomeNote)) }
        if s.report.keysDisagree > 0 { out.append(Words.keysDisagree(s.report.keysDisagree)) }
        return out
    }

    /// The libraries read, the ones that could not be, and rekordbox's locked library.
    static func notes(_ s: LocalFactsSummary) -> [String] {
        var out: [String] = []
        if !s.libraries.isEmpty { out.append(Words.librariesRead(s.libraries.map { Words.programName($0.program.rawValue) })) }
        out += s.failed.map(Words.couldntReadLibrary)
        if s.rekordboxLocked { out.append(Words.rekordboxLocked) }
        if s.rekordboxExport { out.append(Words.rekordboxExportNotRead) }
        return out
    }

    static func lines(_ s: LocalFactsSummary) -> [String] {
        keyLines(s) + [s.report.needName == 0 ? Words.everySongHasAName : Words.needName(s.report.needName)] + notes(s)
    }
}
