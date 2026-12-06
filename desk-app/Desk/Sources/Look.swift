import SwiftUI
import AppKit

// Every design value of Deckie Desk's Mac window, named, in one place (D36: "tag all values as variables so we can
// change them later"): colours, type, spacing, sizes, corners and times. The views and the drawing routines hold none
// of their own; the design pass changes this file. Each name says what the value is for, not what it is: two places
// that happen to share a value have two names. Left in the views, as the system's own named roles: the system's
// foreground and fill styles (.primary, .secondary, .tertiary, .quaternary, .bar, .tint), control styles
// (.borderedProminent, .small) and SF Symbol names; and the drawings' own arithmetic (64 points a wave, a mark every
// 8 bars, twelve keys round the wheel). The run screen's values are RunLook and the lookup's LookupStyle, below.
enum Look {
    enum Colour {
        /// A run that stopped, and what didn't go in.
        static let warning = Color.orange
        /// A name that is Desk's guess, under its field.
        static let guess = Color.orange
        /// A song's notes when it needs a name.
        static let needsName = Color.orange
        /// new (D36): the empty square of a song with no cover (or whose cover is still being read) in the names
        /// panel, as the pages' --cover-empty. A placeholder until the design pass.
        static let coverEmpty = Color.primary.opacity(0.07)
    }

    /// Type: each the font of one kind of text.
    enum Fonts {
        static let firstIcon = Font.system(size: 56)
        static let finishedIcon = Font.system(size: 48)
        /// The first screen's, the run's and the finished screen's titles.
        static let screenTitle = Font.title2
        static let sheetTitle = Font.title2
        static let banner = Font.callout
        static let leaveRunning = Font.caption
        /// The first screen's quiet line under the body.
        static let firstNote = Font.caption
        static let runListLine = Font.system(.caption, design: .monospaced)
        static let runList = Font.callout
        static let runProgress = Font.callout
        static let statusBar = Font.callout
        static let discAskTitleWeight = Font.Weight.bold
        static let finishedMomentWeight = Font.Weight.semibold
        static let sayingMomentWeight = Font.Weight.semibold
        static let sayingWeight = Font.Weight.regular
        static let statusSongsWeight = Font.Weight.bold
        static let importLogFile = Font.system(.body, design: .monospaced)
        static let importLogMessage = Font.caption
        /// The reader's own words under Details, for a crate file that could not be read.
        static let unreadableDetail = Font.caption
        static let toolPaste = Font.system(.body, design: .monospaced)
        static let toolHelp = Font.caption
        static let toolPreviewTitle = Font.headline
        static let toolNote = Font.caption
        static let panelTitle = Font.headline
        static let sourcesCaption = Font.caption
        static let sourcesEmptyBody = Font.callout
        static let sourceName = Font.body.bold()
        static let sourcesSongNumber = Font.callout.monospacedDigit()
        static let sourcesSongMore = Font.caption.monospacedDigit()
        static let sourcesHint = Font.caption
        static let inspectorHeading = Font.headline
        /// The small label above each of the inspector's fields and lists.
        static let inspectorLabel = Font.caption
        /// The line under a field (where the name came from), and the file's left-out tags.
        static let inspectorSmallPrint = Font.caption2
        static let splitOffer = Font.callout
        static let fileTag = Font.callout
        static let lookupUnder = Font.caption
        /// "What Desk found": the rows.
        static let found = Font.callout
        static let musicAt = Font.caption
        static let lookupTitle = Font.title2.bold()
        static let lookupSentenceFirst = Font.title3
        static let lookupSentence = Font.body
        static let lookupCount = Font.headline
        static let lookupSummary = Font.headline
        static let lookupGenreNote = Font.caption
        static let lookupSongTitle = Font.headline
        static let lookupHeader = Font.caption
        static let lookupNotes = Font.caption
        static let lookupGrid = Font.callout
        static let sentAnswer = Font.caption
        static let sentAddress = Font.caption2
    }

    /// Spacing: gaps between things (stacks), padding inside them, and indents, in points.
    enum Space {
        static let firstScreen: CGFloat = 14
        static let firstScreenPadding: CGFloat = 40
        static let pendingBanner: CGFloat = 10
        static let bannerPadding: CGFloat = 8
        static let crateBanner: CGFloat = 8
        static let runScreenPadding: CGFloat = 20
        static let discAsk: CGFloat = 6
        static let discAskPadding: CGFloat = 10
        static let runList: CGFloat = 2
        static let finishedScreen: CGFloat = 14
        static let finishedScreenPadding: CGFloat = 40
        static let finishedWall: CGFloat = 8
        static let finishedSummary: CGFloat = 6
        static let finishedIndent: CGFloat = 12
        static let nextStepAbove: CGFloat = 6
        static let statusBar: CGFloat = 12
        static let statusBarH: CGFloat = 12, statusBarV: CGFloat = 6
        static let sheetPadding: CGFloat = 20
        static let importLog: CGFloat = 10
        /// "Every song went in" in the import log: the system's own space above it.
        static let importLogEmptyAbove: CGFloat? = nil
        static let player: CGFloat = 10
        static let playerH: CGFloat = 12, playerV: CGFloat = 6
        static let toolSheet: CGFloat = 10
        static let sourcesHead: CGFloat = 2
        static let sourcesHeadH: CGFloat = 12, sourcesHeadV: CGFloat = 8
        static let sourcesEmpty: CGFloat = 8
        static let sourcesEmptyPadding: CGFloat = 16
        static let sourcesFolderIndent: CGFloat = 14
        static let sourcesSong: CGFloat = 6
        static let sourcesSongIndent: CGFloat = 30
        static let sourcesActions: CGFloat = 10
        static let sourcesActionsStack: CGFloat = 8
        static let titleCell: CGFloat = 6
        static let keyCell: CGFloat = 4
        static let inspector: CGFloat = 12
        static let inspectorPadding: CGFloat = 14
        static let inspectorEmpty: CGFloat = 8
        static let inspectorGroup: CGFloat = 2
        static let field: CGFloat = 2
        static let splitOffer: CGFloat = 6
        static let splitOfferPadding: CGFloat = 8
        static let lookupUnder: CGFloat = 4
        static let foundRows: CGFloat = 4
        static let lookupSheet: CGFloat = 12
        static let lookupBand: CGFloat = 8
        static let lookupSentence: CGFloat = 8
        static let lookupSentenceAbove: CGFloat = 4
        static let lookupSongs: CGFloat = 10
        static let lookupSong: CGFloat = 6
        static let lookupSongPadding: CGFloat = 12
        static let lookupGridH: CGFloat = 10, lookupGridV: CGFloat = 4
        static let lookupCandidate: CGFloat = 1
        static let lookupTicks: CGFloat = 2
        static let lookupTicksAbove: CGFloat = 4
        static let sentSheet: CGFloat = 10
        static let sentItem: CGFloat = 2
    }

    /// Sizes: widths and heights, in points.
    enum Size {
        static let windowMinWidth: CGFloat = 900, windowMinHeight: CGFloat = 560
        static let firstBodyWidth: CGFloat = 520
        static let runScreenWidth: CGFloat = 1000
        static let sayingMinHeight: CGFloat = 20
        static let finishedWallWidth: CGFloat = 760
        static let finishedSummaryWidth: CGFloat = 420
        static let tableMinWidth: CGFloat = 560
        static let sourcesMinWidth: CGFloat = 260, sourcesIdealWidth: CGFloat = 300, sourcesMaxWidth: CGFloat = 420
        static let inspectorMinWidth: CGFloat = 260, inspectorIdealWidth: CGFloat = 300, inspectorMaxWidth: CGFloat = 380
        static let colTitleMin: CGFloat = 140, colTitleIdeal: CGFloat = 220
        static let colArtistMin: CGFloat = 100, colArtistIdeal: CGFloat = 160
        static let colTempo: CGFloat = 60
        static let colKey: CGFloat = 60
        /// new (D36): the Key column's ideal width, so "Home note A" fits where a code is short. A placeholder.
        static let colKeyIdeal: CGFloat = 96
        /// new (D36): a song's cover in the names panel, as the pages' --cover-size (a crate file's covers are at most
        /// 128 pixels, so this is sharp). A placeholder until the design pass.
        static let cover: CGFloat = 80
        static let colKeyFromMin: CGFloat = 60, colKeyFromIdeal: CGFloat = 90
        static let colBars: CGFloat = 50
        static let colLength: CGFloat = 60
        static let colVocals: CGFloat = 56
        static let colWhereMin: CGFloat = 80, colWhereIdeal: CGFloat = 180
        static let playButton: CGFloat = 14
        static let importLogMinWidth: CGFloat = 640, importLogMinHeight: CGFloat = 420
        static let playerTitleWidth: CGFloat = 220
        static let toolSheetWidth: CGFloat = 760, toolSheetHeight: CGFloat = 600
        static let toolSourcePickerWidth: CGFloat = 320
        static let toolPasteHeight: CGFloat = 120
        static let toolPatternMenuWidth: CGFloat = 30
        static let toolSongColumn: CGFloat = 180, toolFieldColumn: CGFloat = 70, toolBeforeColumn: CGFloat = 150
        static let toolPreviewMinHeight: CGFloat = 200
        static let sentSheetWidth: CGFloat = 760, sentSheetHeight: CGFloat = 560
    }

    /// new (research AE): adding music, the crate's name and its icon. Placeholders until the design pass.
    enum Add {
        /// The gap between the three ways' buttons, and between a picker's rows.
        static let waysGap: CGFloat = 10
        static let rowsGap: CGFloat = 8
        static let sheetGap: CGFloat = 12
        static let rowGap: CGFloat = 10
        static let rowPaddingV: CGFloat = 10, rowPaddingH: CGFloat = 12
        /// A picker's row, the one way to choose: its fill (brighter pointed at), outline, corners (desk.css .pick-row).
        static let rowFill = 0.06, rowFillHover = 0.11, rowLineOpacity = 0.16
        static let rowLine: CGFloat = 1, rowCorner: CGFloat = 8
        static let rowSymbol = Font.title3
        static let rowGo = Font.body.weight(.semibold)
        /// The pickers' and the question's width, a row's icon, the crate name field's width.
        static let sheetWidth: CGFloat = 460
        static let rowIcon: CGFloat = 24
        static let nameFieldWidth: CGFloat = 280
        /// The crate's icon: beside its name in the window's header and on the run screen, and on the first screen.
        static let crateIconHeader: CGFloat = 18
        static let headerGap: CGFloat = 6
        static let renameWidth: CGFloat = 280
        static let renamePadding: CGFloat = 14
        /// The crate screen's row of ways, under the songs.
        static let crateRowH: CGFloat = 12, crateRowV: CGFloat = 6
        /// Seconds a count runs before Desk shows it (a stick is counted before the eye sees a sheet).
        static let showCountAfter = 0.4
        static let rowName = Font.body.weight(.semibold)
        static let rowDetail = Font.caption
        static let count = Font.title3.monospacedDigit()
        static let headerName = Font.headline
        static let crateRow = Font.callout
    }

    /// The first screen's crate icon and its three ways as tiles: the symbol is the main thing, the word small under it.
    /// Quiet at rest, the full accent with dark symbol and word when pointed at, focused or pressed (a short colour fade).
    /// Two looks, as the pages' desk.css: (a) a soft tint of the accent, (b) an outline with no fill; `look` picks one.
    /// Import crate file stays secondary.
    /// The quick start (D46, QuickStart.swift): the first screen's card and the film's player. As the pages'
    /// --qs-* values in desk.css.
    enum QuickStart {
        static let cardWidth: CGFloat = 640, cardGap: CGFloat = 18, cardPadding: CGFloat = 14
        static let cardCorner: CGFloat = 16, cardLine: CGFloat = 1.5
        static var cardFill: Color { RunLook.accent.opacity(0.10) }
        static var cardEdge: Color { RunLook.accent.opacity(0.45) }
        static let posterWidth: CGFloat = 176, posterCorner: CGFloat = 12
        static let ratio: CGFloat = 16.0 / 9.0
        static let playSize: CGFloat = 46
        static let playFont = Font.system(size: 18, weight: .bold)
        static let playMark = Color.white
        static let playGround = Color.black.opacity(0.72)
        static let filmGround = Color.black
        static let newFont = Font.system(size: 19, weight: .bold)
        static let offerFont = Font.system(size: 16, weight: .semibold)
        static let wordsGap: CGFloat = 6, wordsWidth: CGFloat = 420
        static let wordsHeading = Font.headline
        static let wordsNote = Font.caption
        static let stepFont = Font.callout
        static let playerGap: CGFloat = 14, playerPadding: CGFloat = 20, playerMinWidth: CGFloat = 800
    }

    enum First {
        enum TileLook { case a, b }
        static let look: TileLook = .a
        static let crateIcon: CGFloat = 150
        static let wayIconFont = Font.system(size: 96, weight: .light)
        static let wayIconHeight: CGFloat = 112
        static let wayFont = Font.system(size: 13, weight: .medium)
        static let wayPadH: CGFloat = 22, wayPadTop: CGFloat = 20, wayPadBottom: CGFloat = 16
        static let wayGap: CGFloat = 8, waysGap: CGFloat = 16
        static let tileMinWidth: CGFloat = 176, tileCorner: CGFloat = 16, tileLine: CGFloat = 1.5
        static var tileFill: Color { look == .a ? RunLook.accent.opacity(0.12) : .clear }
        static var tileEdge: Color { look == .a ? .clear : RunLook.accent.opacity(0.55) }
        static let wordAtRest = Color.secondary
        static let drawingAtRest = RunLook.accent
        static let on = RunLook.accent
        static let onInk = Color(red: 0.086, green: 0.059, blue: 0.133)        // #160f22, the pages' --ink
        static let fade = 0.12
        static let importFont = Font.callout
        static let disabledOpacity = 0.5
    }

    /// The window's toolbar: a step bigger than the system's usual (about 1.15 times).
    enum Toolbar {
        static let controlSize = ControlSize.large
    }

    /// Corners, in points.
    enum Shape {
        static let banner: CGFloat = 6
        static let discAsk: CGFloat = 8
        static let splitOffer: CGFloat = 6
        static let toolPaste: CGFloat = 4
        /// new (D36): a song's cover's corners, as the pages' --r-cover. A placeholder until the design pass.
        static let cover: CGFloat = 10
    }
}

/// The run screen's look (D37): every colour, size and time it uses, named, for the design pass to change in one place
/// (desk-web/desk.css's run-screen variables are the pages' own; where the two differ is listed for the design pass).
enum RunLook {
    // colour
    static let accent = Color(red: 0.706, green: 0.565, blue: 1.0)          // #b490ff: the site's and the booth's lavender
    static let amber = Color(red: 1.0, green: 0.753, blue: 0.251)           // #ffc040: a tempo reading, as the booth's pitch line
    static let wave = NSColor(red: 0.706, green: 0.565, blue: 1.0, alpha: 0.82)
    static let waveQuiet = NSColor(red: 0.706, green: 0.565, blue: 1.0, alpha: 0.28)
    static let waveNew = NSColor(red: 0.925, green: 0.894, blue: 1.0, alpha: 1)
    static let wavePick = NSColor(red: 1.0, green: 0.753, blue: 0.251, alpha: 1)
    static let waveNone = NSColor(white: 0.5, alpha: 0.25)
    static let tick = Color.primary.opacity(0.22), tickStrong = Color.primary.opacity(0.45)
    static let wheelEmpty = Color.primary.opacity(0.07)
    static let wheelHome = Color.secondary
    static let card = Color.primary.opacity(0.045)
    /// A moment: the glow round the progress bar, and the ring round a card.
    // the song card: the song being worked on (a turning disc for a music CD's), its step line and a thin bar within
    // the song; or several songs, a row each; and, quietly, a disc's next song while it is read ahead (desk.css --now-*)
    static let nowGap: CGFloat = 18, nowBarGap: CGFloat = 6, nowLineGap: CGFloat = 6
    static let nowRowsGap: CGFloat = 2, nowRowGap: CGFloat = 14
    static let nowDiscSymbol = "opticaldisc"
    static let nowDiscFont = Font.system(size: 48)
    static let nowAheadFont = Font.caption
    /// The song card: between its head (name, step, bar) and its parts; a part not worked out yet, a quiet bar in its
    /// place; how long a song done stays complete on it; the rows of the other songs, in from its edge (desk.css
    /// --song-card-gap, --card-pending-*, --t-card-done, --now-rows-pad).
    static let songCardGap: CGFloat = 14
    static let cardPending = Color.primary.opacity(0.07)
    static let cardPendingWidth: CGFloat = 40, cardPendingHeight: CGFloat = 9
    static let cardDone = 1.0
    static let nowRowsInset: CGFloat = 20
    static let nowDiscTurn = 2.4                                            // seconds a turn
    static let wholeTurn = 360.0
    static let nowFont = Font.system(size: 14, weight: .semibold)
    static let momentGlowOpacity = 0.9
    static let momentGlowRadius: CGFloat = 6
    static let momentRingOpacity = 0.6
    static let momentRingWidth: CGFloat = 2

    // type
    static let bigFont = Font.system(size: 26, weight: .bold).monospacedDigit()
    static let stageFont = Font.system(size: 17, weight: .semibold)
    static let labelFont = Font.caption2
    static let stageNoteFont = Font.caption
    static let stageValueWeight = Font.Weight.semibold
    static let figureTextFont = Font.caption
    static let figureLabelFont = Font.caption.weight(.semibold)
    static let figureValueWeight = Font.Weight.bold
    static let figureListFont = Font.callout
    static let wallTitleFont = Font.headline
    /// The song's name in the row pointed at, and its weight (desk.css --fs-note, --fw-wall-name).
    static let wallNameFont = Font.callout
    static let wallNameWeight = Font.Weight.medium
    /// The tempo, key and length after that name, on the gold highlight: a lighter weight than the name, and a colour
    /// that reads on the gold and the faded wave (desk.css --wall-pick-facts, --fw-wall-facts). Warm light in dark
    /// mode, warm dark in light mode; the grey secondary colour was about 2:1 where a bar is behind it.
    static let wallFactsWeight = Font.Weight.regular
    static let wallPickFacts = Color(nsColor: NSColor(name: nil) { look in
        look.bestMatch(from: [.darkAqua, .aqua]) == .darkAqua
            ? NSColor(red: 0.910, green: 0.875, blue: 0.816, alpha: 1)    // #e8dfd0
            : NSColor(red: 0.302, green: 0.231, blue: 0.090, alpha: 1)    // #4d3b17
    })
    static let wallHelpFont = Font.caption

    // space and shape
    static let cardRadius: CGFloat = 16
    static let gap: CGFloat = 14
    /// The quiet line and "you can leave this running" under it, close together (desk.css --leave-pull).
    static let sayingLeaveGap: CGFloat = 2
    static let cardPadding: CGFloat = 14
    static let stageGap: CGFloat = 20
    static let stageFactsGap: CGFloat = 8
    static let stageNameGap: CGFloat = 6
    static let stageFactsRowGap: CGFloat = 22
    static let stageFactGap: CGFloat = 1
    static let figuresGap: CGFloat = 10
    static let figureGap: CGFloat = 6
    static let figureListGap: CGFloat = 4
    static let wallCardGap: CGFloat = 8
    static let wallHeadGap: CGFloat = 12

    // size
    static let stageHeight: CGFloat = 160
    static let figureHeight: CGFloat = 70
    static let musicFigureWidth: CGFloat = 180
    /// The song on stage: the share of its height under the wave for the bar marks; half the wave's height at full
    /// loudness, as a share; the thinnest half-wave; the middle line; a bar mark's width, the cut every 32 bars, the
    /// gap between the wave and its marks (points); the mark every 8 bars as a share of the one every 32.
    static let stageMarkShare: CGFloat = 0.12
    static let stageWaveRoom: CGFloat = 0.94
    static let stageWaveMin: CGFloat = 1
    static let stageLine: CGFloat = 1
    static let stageTickWidth: CGFloat = 1, stageTickStrongWidth: CGFloat = 2, stageTickGap: CGFloat = 2
    static let stageTickShort: CGFloat = 0.5
    /// The tempo picture: its baseline, the gap between bars, the narrowest and the shortest bar, the room kept above.
    static let histBaseline: CGFloat = 1, histBarGap: CGFloat = 1, histBarMinWidth: CGFloat = 1, histBarMin: CGFloat = 2, histTop: CGFloat = 2
    /// The wheel, drawn in a box of this many units: its rings (major outside, minor inside), where the home-note dots
    /// sit, the degrees trimmed from each side of a key's cell, a cell's opacity with one song plus this much at the
    /// most, a dot's radius plus the square root of its songs up to this, and its turn at a moment.
    static let wheelBox: CGFloat = 120
    static let wheelMajorIn: CGFloat = 43, wheelMajorOut: CGFloat = 58
    static let wheelMinorIn: CGFloat = 27, wheelMinorOut: CGFloat = 41
    static let wheelHomeR: CGFloat = 18
    static let wheelCellGap = 1.7
    static let wheelFillMin = 0.35, wheelFillRange = 0.65
    static let wheelDotBase = 1.8, wheelDotMax = 5.0
    static let wheelTurn = 360.0
    /// A song's wave, wherever it is drawn: separate bars standing on a line (RunSong.barHeights), each song stretched to
    /// its own range: its quietest at `waveBarFloor` of the room, its loudest at the top; values within `waveRangeMin`
    /// (of the 0 to 99 scale) count as that range below the loudest. The share of each bar's slot left empty, and the
    /// share of the room above the floor under which a bar takes `waveQuiet` (desk.css --wave-*).
    static let waveBarFloor = 0.12, waveRangeMin = 8.0
    static let waveBarGapShare: CGFloat = 0.3
    static let waveQuietShare = 0.35
    /// The walls: a row a song, its wave across the whole row; the rows scroll in the card past `wallMaxHeight`; the
    /// row pointed at lit and ringed (desk.css --wall-*).
    static let wallRowHeight: CGFloat = 44, wallRowGap: CGFloat = 6, wallRowPad: CGFloat = 6
    /// Twelve rows: a wall of ten songs never scrolls on its own (desk.css --wall-max-h).
    static let wallMaxHeight: CGFloat = 594
    static let wallPickRing: CGFloat = 2
    /// The row pointed at: its wave's strength behind the song's name, and the least room between that name and the
    /// row's ends (desk.css --wall-pick-wave-fade, --wall-name-pad).
    static let wallPickWaveFade = 0.4
    static let wallNamePad: CGFloat = 12
    /// A row lit as its song goes to the wall, this long (desk.css --t-wall-new).
    static let wallNew = 1.6
    static let wallRowFill = Color.primary.opacity(0.025)
    static let wallRowPick = Color(red: 1.0, green: 0.753, blue: 0.251).opacity(0.14)

    // motion
    /// Seconds: a wave sweeping in; the card's wave's time for its motion; a fade; each quiet line; a moment; the
    /// wall's quickest redraw.
    static let draw = 0.9, hold = 3.2, fade = 0.42, saying = 7.0, moment = 1.6, wallEvery = 0.25
    /// A moment's glow and ring come and go in this.
    static let momentFlash = moment / 2
    static let frame = 1.0 / 30

    // the song on stage, moving (letter AD): built from its tempo, bars and wave; still under reduced motion
    /// Seconds between pulses, at the quickest and the slowest: a song faster than the quickest pulses every other beat,
    /// one slower than the slowest twice a beat (so nothing pulses more than two and a half times a second).
    static let beatFastest = 0.4, beatSlowest = 1.0
    /// Beats in a bar, for the stronger pulse on each bar's first beat and the slow breath.
    static let beatsInBar = 4.0
    /// The swell on a beat and on a bar's first beat, as a share of the wave's height, and how quickly it falls away
    /// within the beat (larger is quicker).
    static let pulse = 0.14, pulseDownbeat = 0.24, pulseFall = 5.0
    /// The slow breath: its swell as a share of the height, over this many bars; a song with no tempo breathes only,
    /// once every this many seconds.
    static let breath = 0.08, breathBars = 4.0, breathNoTempoSeconds = 2.4
    /// The change of song: the share of the sweep the start moves along the wave (the rest is each stretch's own
    /// move), and the overshoot of each stretch's move (0 is none).
    static let sweepStagger = 0.6, morphOvershoot = 1.2
    /// The playhead's glow: it crosses the wave once every this many bars of the song's tempo (or seconds with no
    /// tempo), its half width as a share of the wave's width, how much it lifts the wave, and its colour.
    static let playheadBars = 2.0, playheadNoTempoSeconds = 4.0, playheadWidth = 0.08, playheadLift = 0.08
    static let playheadGlow = Color(nsColor: waveNew).opacity(0.55)
}

/// The lookup's look (D36): the step that uses the internet, marked everywhere by its own colour and the globe.
enum LookupStyle {
    static let net = Color(red: 0.435, green: 0.839, blue: 0.788)
    static let band = net.opacity(0.14)
    static let fits = Color(red: 0.56, green: 0.89, blue: 0.64)
    static let off = Color.orange
    static let icon = "globe"
    static let bandFont = Font.callout.weight(.medium)
    static let bandPaddingH: CGFloat = 12, bandPaddingV: CGFloat = 8
    static let bandRadius: CGFloat = 10
    static let scopePickerWidth: CGFloat = 520
    static let songCardOpacity = 0.5
    static let songCardRadius: CGFloat = 12
    static let sheetWidth: CGFloat = 860
    static let sheetHeight: CGFloat = 640
}


/// Booth's look (the designed screen, step 3, D44; Booth.swift), as the pages' --booth-* variables in desk.css.
/// While Booth shows, the window takes Booth's ground, the toolbar included (the owner's, Nov 21, 2026: a background
/// change between the two modes, obvious at a glance); the heading saying Booth and the lit switch say it too. Three
/// grounds, for the owner to choose (desk.css's -a, -b and -c): `ground` names the one shown.
enum BoothLook {
    /// One ground: the window's colours top to bottom, the toolbar's, the song's card and its edge, a pick's row, the
    /// switch lit and its ink, the live dot, the quiet and dimmest text, the wave played, ahead and quiet, the playhead.
    struct Ground {
        let top: Color, bottom: Color, bar: Color, line: Color
        let card: Color, cardEdge: Color, surface: Color, glow: Color
        let on: Color, onInk: Color, live: Color, mut: Color, dim: Color
        let wavePlayed: Color, waveAhead: Color, waveQuiet: Color, playhead: Color
        var background: LinearGradient { LinearGradient(colors: [top, bottom], startPoint: .top, endPoint: .bottom) }
    }
    private static func rgb(_ hex: UInt32, _ alpha: Double = 1) -> Color {
        Color(red: Double((hex >> 16) & 0xff) / 255, green: Double((hex >> 8) & 0xff) / 255, blue: Double(hex & 0xff) / 255, opacity: alpha)
    }
    /// a, violet (the one recommended): the window floods with a deep violet, the accent's own colour.
    static let violet = Ground(top: rgb(0x2c1762), bottom: rgb(0x1d0f45), bar: rgb(0x3a2180), line: rgb(0xb490ff, 0.5),
                               card: .white.opacity(0.09), cardEdge: rgb(0xc4a8ff, 0.35), surface: .white.opacity(0.07), glow: rgb(0xb490ff, 0.55),
                               on: rgb(0xb490ff), onInk: rgb(0x160f22), live: rgb(0x8fe3a2), mut: rgb(0xc8bce4), dim: rgb(0xa89cc8),
                               wavePlayed: rgb(0xddd0ff), waveAhead: rgb(0xb490ff, 0.55), waveQuiet: rgb(0xb490ff, 0.25), playhead: .white)
    /// b, on air: a deep warm red, like a studio's ON AIR light, the switch lit coral.
    static let onAir = Ground(top: rgb(0x3a0f14), bottom: rgb(0x24080b), bar: rgb(0x4a1219), line: rgb(0xff6b5a, 0.55),
                              card: .white.opacity(0.08), cardEdge: rgb(0xff8a78, 0.4), surface: .white.opacity(0.06), glow: rgb(0xff5a46, 0.5),
                              on: rgb(0xff6b5a), onInk: rgb(0x250607), live: rgb(0xffd0c8), mut: rgb(0xe0c2c0), dim: rgb(0xc4a2a0),
                              wavePlayed: rgb(0xffd8cf), waveAhead: rgb(0xff8a78, 0.55), waveQuiet: rgb(0xff8a78, 0.25), playhead: .white)
    /// c, stage: darker than the crate side, nearly black, the song's card lit.
    static let stage = Ground(top: rgb(0x0d0a16), bottom: rgb(0x050307), bar: rgb(0x000000), line: .white.opacity(0.14),
                              card: rgb(0x2a2244), cardEdge: rgb(0xece4ff, 0.5), surface: .white.opacity(0.045), glow: rgb(0xece4ff, 0.32),
                              on: rgb(0xf2edf9), onInk: rgb(0x0f0a17), live: rgb(0x8fe3a2), mut: rgb(0xb3a8c8), dim: rgb(0x978bb0),
                              wavePlayed: rgb(0xece4ff), waveAhead: rgb(0xb490ff, 0.6), waveQuiet: rgb(0xb490ff, 0.25), playhead: rgb(0xffc040))
    /// The ground shown.
    static let ground = violet
    /// Colours the grounds share: the text, the tempo (the iPad's amber), keys that may clash, an input with no sound.
    static let text = rgb(0xf2edf9)
    static let tempo = RunLook.amber
    static let clash = Color.orange
    static let warn = Color.orange
    static let error = rgb(0xffb4c4)
    static let liveFill = Color.white.opacity(0.08)
    static let meterTrack = Color.white.opacity(0.1)
    static let meterClip = Color.orange
    /// The REC chip's dot while sound goes into the set's file (D49), as the iPad's.
    static let recLive = Color.red.opacity(0.85)
    static let field = Color.white.opacity(0.08)

    // the layout
    static let pad: CGFloat = 24, padTop: CGFloat = 16
    static let gap: CGFloat = 16
    static let maxWidth: CGFloat = 1320
    static let columnGap: CGFloat = 28
    static let headGap: CGFloat = 14, headingGap: CGFloat = 4
    static let heading = Font.system(size: 34, weight: .bold)
    static let sub = Font.system(size: 15)
    static let liveFont = Font.system(size: 13, weight: .semibold)
    static let liveDot: CGFloat = 10, liveGap: CGFloat = 8, livePadH: CGFloat = 12, livePadV: CGFloat = 4
    static let leaveFont = Font.system(size: 16, weight: .medium)
    // now playing
    static let cardPad: CGFloat = 28, cardRadius: CGFloat = 24, cardLine: CGFloat = 1, cardGap: CGFloat = 10
    static let cardMinHeight: CGFloat = 360
    static let group = Font.system(size: 12, weight: .semibold)
    static let groupKerning: CGFloat = 1
    static let song = Font.system(size: 46, weight: .bold)
    static let songLines = 3
    static let artist = Font.system(size: 22)
    static let factGap: CGFloat = 26
    static let tempoFont = Font.system(size: 30, weight: .bold).monospacedDigit()
    static let keyFont = Font.system(size: 24, weight: .semibold)
    static let pitchFont = Font.system(size: 18, weight: .semibold).monospacedDigit()
    static let note = Font.system(size: 16)
    static let quietOpacity = 0.55
    static let waveHeight: CGFloat = 96, waveRoom: CGFloat = 0.92, waveGapShare: CGFloat = 0.3, playheadWidth: CGFloat = 2
    static let flatLine: CGFloat = 1
    static let times = Font.system(size: 14).monospacedDigit()
    static let waitFont = Font.system(size: 30, weight: .bold)
    static let stateFont = Font.system(size: 17)
    static let waitWidth: CGFloat = 520
    static let tick = 0.25
    static let pitchShown = 0.25
    static let glowBlur: CGFloat = 60, glowFloor = 0.35, glowRange = 0.65, glowSpread: CGFloat = 40
    // the picks
    static let listGap: CGFloat = 8, moreAbove: CGFloat = 10
    static let pickPadH: CGFloat = 16, pickPadV: CGFloat = 12, pickRadius: CGFloat = 16, pickLines: CGFloat = 2, pickGap: CGFloat = 14
    static let pickTitle = Font.system(size: 16, weight: .semibold)
    static let pickTitleSmall = Font.system(size: 14, weight: .semibold)
    static let pickLine = Font.system(size: 13.5).monospacedDigit()
    static let pickKeys = Font.system(size: 14, weight: .semibold).monospacedDigit()
    static let tagFont = Font.system(size: 11.5, weight: .semibold)
    static let tagPadH: CGFloat = 9, tagPadV: CGFloat = 1, tagGap: CGFloat = 4, lineGap: CGFloat = 14
    static let quiet = Font.system(size: 14)
    static let dialFont = Font.system(size: 13)
    static let dialWidth: CGFloat = 180, dialValueWidth: CGFloat = 42, dialGap: CGFloat = 10
    static let shuffleStart = 0.5, shuffleStep = 0.05
    static let fewSongs = 10
    // the foot
    static let footGap: CGFloat = 18, footPadTop: CGFloat = 12
    static let inputWidth: CGFloat = 300
    static let meterWidth: CGFloat = 220, meterHeight: CGFloat = 8
    static let privacy = Font.system(size: 12.5)
    // motion (none under reduced motion)
    static let arrive = 0.6, rise: CGFloat = 10, pickFade = 0.36
}
