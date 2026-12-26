#!/usr/bin/env python3
# iOS 15 fallbacks for upstream code merged into this fork.
#
# Run by sync-upstream.sh after the mechanical merge resolutions and
# before the still-conflicted check. Each edit is an exact-string
# replacement: if upstream changes the surrounding code so a pattern no
# longer matches (and the replacement is not already present), this
# exits non-zero so the sync stops for a human instead of guessing.
# Edits already applied (pattern absent, replacement present) are
# skipped, so re-running is safe.
import re
import subprocess
import sys

changed = []


def edit(path, old, new, count=1):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if new in text:
        return
    if old not in text:
        # The conflict-end marker carries the merged tag name, which
        # changes every sync; match it as a wildcard line.
        pattern = re.escape(old).replace(re.escape(">>>>>>> refs/upstream/v3.4.1"), r">>>>>>> .*")
        match = re.search(pattern, text)
        if match:
            text = text[: match.start()] + new + text[match.end():]
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            if path not in changed:
                changed.append(path)
            return
        sys.exit(f"ios15-patches: pattern not found in {path}:\n{old[:200]}")
    text = text.replace(old, new, count) if count else text.replace(old, new)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    if path not in changed:
        changed.append(path)


def replace_all(path, old, new):
    edit(path, old, new, count=0)

def resolve_conflict(path, expect, replacement):
    """Replace the first merge-conflict block in path with replacement.

    Used for the v3.5.1 content conflicts, resolved by hand keeping the
    iOS 15 fallbacks. `expect` substrings must all appear inside the
    conflict block, so a future upstream change to the same code stops
    the sync for a human instead of applying a stale resolution. When
    there is no conflict block (already merged), this is a no-op if the
    replacement is present.
    """
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    match = re.search(r"^<<<<<<< [^\n]*\n.*?^>>>>>>> [^\n]*\n", text, re.S | re.M)
    if not match:
        if replacement in text:
            return
        sys.exit(f"ios15-patches: no conflict block and resolution absent in {path}")
    block = match.group(0)
    missing = [e for e in expect if e not in block]
    if missing:
        sys.exit(f"ios15-patches: conflict in {path} changed shape, missing {missing}")
    text = text[: match.start()] + replacement + text[match.end():]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    if path not in changed:
        changed.append(path)


def remove_line(path, line):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if line not in text:
        return
    text = text.replace(line, "", 1)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    if path not in changed:
        changed.append(path)




# --- v3.5.1 content-conflict resolutions (iOS 15 fallbacks kept) ----
resolve_conflict('ios/TwinDesk/UI/FilesView.swift', ['PhotosPicker(selection:'], '                            Button { picking = true } label: { ActionCard(symbol: "folder.fill.badge.plus", color: Page.files.color, title: tr("Files"), sign: "plus") }\n                                .buttonStyle(PressScale()).hoverLift().keyboardShortcut("o", modifiers: .command)\n                            // PhotosPicker is iOS 16; the PHPicker sheet below is the iOS 15 path.\n                            Button { pickingPhotos = true } label: {\n                                ActionCard(symbol: "photo.on.rectangle", color: Page.photos.color, title: tr("Photos"), sign: "plus")\n')
resolve_conflict('ios/TwinDesk/UI/Glass.swift', ['branded', 'PageNavigationBar'], '        .navigationTitle(title)\n    }\n}\n\n// A small compatibility wrapper for modal editors that need a navigation bar but no typed path.\nstruct NavigationHost<Content: View>: View {\n    let content: Content\n    init(@ViewBuilder content: () -> Content) { self.content = content() }\n\n    @ViewBuilder\n    var body: some View {\n        if #available(iOS 16.0, *) {\n            NavigationStack { content }\n        } else {\n            NavigationView { content }\n                .navigationViewStyle(StackNavigationViewStyle())\n        }\n')
resolve_conflict('ios/TwinDesk/UI/Home.swift', ['DeckRow(spans: spans(row))', 'deckCardWidth'], '                if #available(iOS 16.0, *) {\n                    DeckRow(spans: spans(row)) {\n                        ForEach(row, id: \\.id) { s in cardFrame(s, index: visible.firstIndex(of: s) ?? 0) }\n                    }\n                } else {\n                    HStack(alignment: .top, spacing: 12) {\n                        ForEach(Array(row.enumerated()), id: \\.element.id) { i, s in\n                            cardFrame(s, index: visible.firstIndex(of: s) ?? 0)\n                                .frame(width: deckCardWidth(spans(row)[i]))\n                        }\n                    }\n')
resolve_conflict('ios/TwinDesk/UI/HomeView.swift', ['sendPhotos', 'struct ControlsCard'], '}\n\n// The computer\'s own controls (shared/devctl.js there): on the page itself, no card around them. In lines that fill the\n// width: all beside each other where each has room for its words, else two by two (an iPhone, an iPad\'s narrow page).\nstruct ControlsCard: View {\n    @EnvironmentObject var core: Core\n    @Environment(\\.homeCompact) private var compact\n    @Environment(\\.horizontalSizeClass) private var size\n    private struct Item: Identifiable { let id: String; let symbol: String; let title: String; let state: String; var on = false; let go: () -> Void }\n\n    var body: some View {\n        let _ = core.tick\n        let list = items\n        VStack(alignment: .leading, spacing: 12) {\n            if size == .regular && !compact && list.count > 2 {\n                CompatibleViewThatFits(first: {\n                    lines(list, across: list.count)\n                }, second: {\n                    lines(list, across: 2)\n                })\n            } else { lines(list, across: 2) }\n            if core.dev.can.contains(.volume) {\n                LevelBar(symbol: "speaker.wave.2.fill", label: tr("Volume"), value: core.dev.volume ?? 0.5) { core.dev.setVolume($0) }\n            }\n        }\n    }\n\n    // Each asks for 160 points, whatever its words: that is what decides if they fit beside each other.\n    private func lines(_ list: [Item], across: Int) -> some View {\n        VStack(alignment: .leading, spacing: 12) {\n            ForEach(Array(stride(from: 0, to: list.count, by: across)), id: \\.self) { i in\n                HStack(spacing: 12) {\n                    ForEach(Array(list[i..<min(i + across, list.count)])) { c in\n                        RoundControl(symbol: c.symbol, title: c.title, state: c.state, on: c.on, go: c.go)\n                            .frame(minWidth: across > 2 ? 160 : 0, idealWidth: 160, maxWidth: .infinity)\n                    }\n                }\n            }\n        }\n    }\n\n    private var items: [Item] {\n        let name = core.host?.name ?? tr("Computer")\n        let can = core.dev.can\n        let dnd = core.dev.dnd == true\n        var out: [Item] = []\n        if can.contains(.dnd) { out.append(Item(id: "dnd", symbol: dnd ? "moon.fill" : "moon", title: tr("Focus"), state: dnd ? tr("On") : tr("Off"), on: dnd) { core.dev.act("dnd", ["on": !dnd]) }) }\n        if can.contains(.lock) { out.append(Item(id: "lock", symbol: "lock.fill", title: tr("Lock"), state: name) { core.dev.act("lock") }) }\n        if can.contains(.sleep) { out.append(Item(id: "sleep", symbol: "moon.zzz.fill", title: tr("Sleep"), state: name) { core.dev.act("sleep") }) }\n        if can.contains(.ring) { out.append(Item(id: "ring", symbol: "bell.and.waves.left.and.right.fill", title: tr("Ring"), state: name) { core.dev.act("ring") }) }\n        return out\n    }\n}\n')
resolve_conflict('ios/TwinDesk/UI/Pages.swift', ['inukaasith.com', 'mshimamura/TwinDesk'], '    private static let portfolio = URL(string: "https://inukaasith.com")!\n    private static let github = URL(string: "https://github.com/mshimamura/TwinDesk")!\n    private static let releases = URL(string: "https://github.com/mshimamura/TwinDesk/releases")!\n    private static let issues = URL(string: "https://github.com/mshimamura/TwinDesk/issues")!\n    private static let licence = URL(string: "https://github.com/mshimamura/TwinDesk/blob/main/LICENSE")!\n')
resolve_conflict('ios/TwinDesk/UI/RootView.swift', ['LegacyPathLink(tab: .page(p)'], '        if #available(iOS 16.0, *) {\n            NavigationStack(path: ui.path(.page(p))) {\n                PageView(page: p)\n                    .navigationDestination(for: Page.self) { q in PageView(page: q) }\n            }\n        } else {\n            NavigationView {\n                PageView(page: p)\n                    .background { LegacyPathLink(tab: .page(p), depth: 0) }\n            }\n            .navigationViewStyle(StackNavigationViewStyle())\n')
resolve_conflict('ios/TwinDesk/UI/RootView.swift', ['SidebarLook(pad: selection != nil)', 'CompatibleListBackground'], "        .modifier(SidebarLook(pad: selection != nil))\n        // iPhone's More: a large title. iPad: TwinDesk's own header (the mark, the name, the state), over the device's card.\n")
remove_line("ios/TwinDesk/UI/RootView.swift", "            .environment(\\.branded, false)\n")

# --- CompatibleViewThatFits (ViewThatFits is iOS 16) -------------------
edit(
    "ios/TwinDesk/UI/IOS15ViewCompat.swift",
    "struct MultilineTextInput: View {",
    """// ViewThatFits is iOS 16; before that the second (narrow) candidate is
// used, which is the layout that always fits.
struct CompatibleViewThatFits<First: View, Second: View>: View {
    let first: First
    let second: Second

    init(@ViewBuilder first: () -> First, @ViewBuilder second: () -> Second) {
        self.first = first()
        self.second = second()
    }

    @ViewBuilder
    var body: some View {
        if #available(iOS 16.0, *) {
            ViewThatFits(in: .horizontal) { first; second }
        } else {
            second
        }
    }
}

struct MultilineTextInput: View {""",
)

# --- ShortcutActions: send to a peer phone when no computer is up -----
# (upstream's SendFilesIntent change, ported to the SiriKit handler;
# Intents.swift itself stays the fork's SiriKit version)
edit(
    "ios/TwinDesk/Core/ShortcutActions.swift",
    """        case .sendFiles:
            guard await ready(core) else { return fail("Not connected to a computer.") }
            let urls = copyFiles(files)
            guard !urls.isEmpty, core.files.send(urls) else { return fail("Nothing to send.") }
            let name = core.link.host?.name ?? tr("the computer")""",
    """        case .sendFiles:
            // No computer, but a phone in session: it gets them.
            let toPhone = !core.connected && core.peer.connected
            if !toPhone { guard await ready(core) else { return fail("Not connected.") } }
            let urls = copyFiles(files)
            guard !urls.isEmpty, toPhone ? core.peer.sendFiles(urls) : core.files.send(urls) else { return fail("Nothing to send.") }
            let name = toPhone ? core.peer.peerName : core.link.host?.name ?? tr("the computer")""",
)

# --- HomeView: ControlsCard/Hero ViewThatFits is iOS 16 ---------------
# (upstream replaced the fork's controls card with ControlsCard and
# dropped sendPhotos/PhotosPicker in the v3.5.1 merge resolution)
edit(
    "ios/TwinDesk/UI/HomeView.swift",
    """                ViewThatFits(in: .horizontal) {
                    lines(list, across: list.count)
                    lines(list, across: 2)
                }""",
    """                CompatibleViewThatFits(first: {
                    lines(list, across: list.count)
                }, second: {
                    lines(list, across: 2)
                })""",
)
edit(
    "ios/TwinDesk/UI/HomeView.swift",
    """                ViewThatFits(in: .horizontal) {
                    card(h, phone: phone, up: up, name: name, beside: true)
                    card(h, phone: phone, up: up, name: name, beside: false)
                }""",
    """                CompatibleViewThatFits(first: {
                    card(h, phone: phone, up: up, name: name, beside: true)
                }, second: {
                    card(h, phone: phone, up: up, name: name, beside: false)
                })""",
)

# --- Home: DeckRow/Layout, ViewThatFits, NavigationStack, detents -----
edit(
    "ios/TwinDesk/UI/Home.swift",
    "// A row of cards by their spans of 12 columns, all as tall as the tallest.\nprivate struct DeckRow: Layout {",
    "// A row of cards by their spans of 12 columns, all as tall as the tallest.\n// Layout is iOS 16; CardDeck falls back to fixed-width frames before that.\n@available(iOS 16.0, *)\nprivate struct DeckRow: Layout {",
)
edit(
    "ios/TwinDesk/UI/Home.swift",
    """            ForEach(Array(rows.enumerated()), id: \\.offset) { _, row in
                DeckRow(spans: spans(row)) {
                    ForEach(row, id: \\.id) { s in cardFrame(s, index: visible.firstIndex(of: s) ?? 0) }
                }
            }""",
    """            ForEach(Array(rows.enumerated()), id: \\.offset) { _, row in
                if #available(iOS 16.0, *) {
                    DeckRow(spans: spans(row)) {
                        ForEach(row, id: \\.id) { s in cardFrame(s, index: visible.firstIndex(of: s) ?? 0) }
                    }
                } else {
                    HStack(alignment: .top, spacing: 12) {
                        ForEach(Array(row.enumerated()), id: \\.element.id) { i, s in
                            cardFrame(s, index: visible.firstIndex(of: s) ?? 0)
                                .frame(width: deckCardWidth(spans(row)[i]))
                        }
                    }
                }
            }""",
)
edit(
    "ios/TwinDesk/UI/Home.swift",
    "    private struct IdBox: Identifiable { let id: String }",
    """    private struct IdBox: Identifiable { let id: String }

    // DeckRow's column math, for the iOS 15 fixed-width fallback above.
    private func deckCardWidth(_ span: Int) -> CGFloat {
        let col = (deckWidth - 12 * 11) / 12
        return col * CGFloat(span) + 12 * CGFloat(span - 1)
    }""",
)
edit(
    "ios/TwinDesk/UI/Home.swift",
    """        ViewThatFits(in: .horizontal) {
            HStack(spacing: 10) {
                Text(tr("Customize Home")).font(.headline).lineLimit(1)
                Spacer()
                editButtons
            }
            VStack(alignment: .leading, spacing: 10) {
                Text(tr("Customize Home")).font(.headline)
                ButtonRow { editButtons }
            }
        }""",
    """        CompatibleViewThatFits(first: {
            HStack(spacing: 10) {
                Text(tr("Customize Home")).font(.headline).lineLimit(1)
                Spacer()
                editButtons
            }
        }, second: {
            VStack(alignment: .leading, spacing: 10) {
                Text(tr("Customize Home")).font(.headline)
                ButtonRow { editButtons }
            }
        })""",
)
replace_all("ios/TwinDesk/UI/Home.swift", "NavigationStack {", "NavigationHost {")
replace_all(
    "ios/TwinDesk/UI/Home.swift",
    ".presentationDetents([.medium, .large])",
    ".modifier(CompatibleSheet(size: .medium))",
)

# --- Glass: WrapLayout is iOS 16 Layout -------------------------------
edit(
    "ios/TwinDesk/UI/Glass.swift",
    """    var body: some View {
        WrapLayout(gap: spacing) { content() }.lineLimit(1).minimumScaleFactor(0.6)
    }""",
    """    @ViewBuilder
    var body: some View {
        if #available(iOS 16.0, *) {
            WrapLayout(gap: spacing) { content() }.lineLimit(1).minimumScaleFactor(0.6)
        } else {
            // No Layout before iOS 16: one line, labels shrink to fit.
            HStack(spacing: spacing) { content() }.lineLimit(1).minimumScaleFactor(0.6)
        }
    }""",
)
edit(
    "ios/TwinDesk/UI/Glass.swift",
    "private struct WrapLayout: Layout {",
    "@available(iOS 16.0, *)\nprivate struct WrapLayout: Layout {",
)

# --- Intro: kerning and NavigationStack are iOS 16 --------------------
edit("ios/TwinDesk/UI/Intro.swift", ".kerning(-0.9)", "")
replace_all("ios/TwinDesk/UI/Intro.swift", "NavigationStack {", "NavigationHost {")

# --- PeerViews: message field, NavigationStack, detents ---------------
edit(
    "ios/TwinDesk/UI/PeerViews.swift",
    """<<<<<<< HEAD
            HStack {
                MultilineTextInput(title: tr("Message"), text: $text)
                Button { send() } label: { Image(systemName: "arrow.up.circle.fill").font(.title2) }.disabled(text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || to.isEmpty)
=======
            // As Messages has it: the field a pill, the send button round in the accent once there's text.
            let ready = !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && !to.isEmpty
            HStack(alignment: .bottom, spacing: 8) {
                TextField(tr("Message"), text: $text, axis: .vertical)
                    .lineLimit(1...6)
                    .padding(.horizontal, 14).padding(.vertical, 9)
                    .background(TDColor.control.opacity(0.8), in: RoundedRectangle(cornerRadius: 20, style: .continuous))
                    .overlay(RoundedRectangle(cornerRadius: 20, style: .continuous).strokeBorder(TDColor.line))
                Button { send() } label: {
                    Image(systemName: "arrow.up").font(.system(size: 16, weight: .bold)).foregroundStyle(.white)
                        .frame(width: 36, height: 36).background(ready ? TDColor.accent : TDColor.muted.opacity(0.4), in: Circle())
                }
                .disabled(!ready).animation(.easeInOut(duration: 0.15), value: ready)
>>>>>>> refs/upstream/v3.4.1
""",
    """            // The send button round in the accent once there's text, as
            // upstream's pill field has it; the field itself is the
            // iOS 15 multiline input (axis: is iOS 16).
            let ready = !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && !to.isEmpty
            HStack(alignment: .bottom, spacing: 8) {
                MultilineTextInput(title: tr("Message"), text: $text)
                Button { send() } label: {
                    Image(systemName: "arrow.up").font(.system(size: 16, weight: .bold)).foregroundStyle(.white)
                        .frame(width: 36, height: 36).background(ready ? TDColor.accent : TDColor.muted.opacity(0.4), in: Circle())
                }
                .disabled(!ready).animation(.easeInOut(duration: 0.15), value: ready)
""",
)
replace_all("ios/TwinDesk/UI/PeerViews.swift", "NavigationStack {", "NavigationHost {")
replace_all(
    "ios/TwinDesk/UI/PeerViews.swift",
    ".presentationDetents([.medium])",
    ".modifier(CompatibleSheet(size: .medium))",
)

# --- DriveCards: axis: TextField is iOS 16 ----------------------------
edit(
    "ios/TwinDesk/UI/DriveCards.swift",
    'TextField("*.mp4", text: $ignore, axis: .vertical).lineLimit(2...6).font(.body.monospaced())',
    'MultilineTextInput(title: "*.mp4", text: $ignore).font(.body.monospaced())',
)

# --- SearchView: upstream's draft logic, fork's Done label ------------
edit(
    "ios/TwinDesk/UI/SearchView.swift",
    """<<<<<<< HEAD
                ToolbarItem(placement: .confirmationAction) {
                    Button { NavOrder.save(pages, bar: bar); NavOrder.setSearchButton(search); dismiss() } label: {
                        Text(tr("Done")).font(.body.weight(.semibold))
                    }
                }
                ToolbarItem(placement: .bottomBar) { Button(tr("Reset"), role: .destructive) { NavOrder.reset(); dismiss() } }
=======
                ToolbarItem(placement: .confirmationAction) { Button(tr("Done")) { done() }.bold() }
                ToolbarItem(placement: .bottomBar) { Button(tr("Reset"), role: .destructive) {
                    var d = ArrangeDraft(kind, search: search, byDefault: true)
                    d.reset = true
                    drafts[kind] = d
                } }
>>>>>>> refs/upstream/v3.4.1
""",
    """                ToolbarItem(placement: .confirmationAction) {
                    Button { done() } label: { Text(tr("Done")).font(.body.weight(.semibold)) }
                }
                ToolbarItem(placement: .bottomBar) { Button(tr("Reset"), role: .destructive) {
                    var d = ArrangeDraft(kind, search: search, byDefault: true)
                    d.reset = true
                    drafts[kind] = d
                } }
""",
)

# --- FilesView: PhotosPicker is iOS 16, PHPicker sheet is not --------
edit(
    "ios/TwinDesk/UI/FilesView.swift",
    """                            PhotosPicker(selection: $photos, maxSelectionCount: 50, matching: .any(of: [.images, .videos])) {
                                ActionCard(symbol: "photo.on.rectangle", color: Page.photos.color, title: tr("Photos"), sign: "plus")""",
    """                            // PhotosPicker is iOS 16; the PHPicker sheet below is the iOS 15 path.
                            Button { pickingPhotos = true } label: {
                                ActionCard(symbol: "photo.on.rectangle", color: Page.photos.color, title: tr("Photos"), sign: "plus")""",
)

# --- RootView: SidebarLook scrollContentBackground is iOS 16 ---------
edit(
    "ios/TwinDesk/UI/RootView.swift",
    """        if !pad { content.listStyle(.insetGrouped).scrollContentBackground(.hidden).background(Backdrop()) }
        else if #available(iOS 26.0, *) { content.listStyle(.sidebar).scrollContentBackground(.hidden) }
        else { content.listStyle(.sidebar).scrollContentBackground(.hidden).background(Backdrop()) }""",
    """        // scrollContentBackground is iOS 16; CompatibleListBackground covers iOS 15.
        if !pad { content.listStyle(.insetGrouped).modifier(CompatibleListBackground()).background(Backdrop()) }
        else if #available(iOS 26.0, *) { content.listStyle(.sidebar).modifier(CompatibleListBackground()) }
        else { content.listStyle(.sidebar).modifier(CompatibleListBackground()).background(Backdrop()) }""",
)

# --- ActivityView: ShareLink is iOS 16, activity sheet is not -------
edit(
    "ios/TwinDesk/UI/DropView.swift",
    "// ShareLink is iOS 16; the activity sheet it wraps is not.\nprivate struct ShareSheet: UIViewControllerRepresentable {",
    "// ShareLink is iOS 16; the activity sheet it wraps is not (shared with ActivityView).\nstruct ShareSheet: UIViewControllerRepresentable {",
)
edit(
    "ios/TwinDesk/UI/ActivityView.swift",
    '    @State private var picked: String? // iPad: the one shown beside the list',
    '    @State private var picked: String? // iPad: the one shown beside the list\n    @State private var shareText: String? // ShareLink is iOS 16; the activity sheet below is the iOS 15 path',
)
edit(
    "ios/TwinDesk/UI/ActivityView.swift",
    '                ShareLink(item: body) { Text(tr("Share")).frame(maxWidth: .infinity) }.secondaryButton()',
    '                Button { shareText = body } label: { Text(tr("Share")).frame(maxWidth: .infinity) }.secondaryButton()',
)
edit(
    "ios/TwinDesk/UI/ActivityView.swift",
    """        .controlSize(.large)
        .glassCard(28)""",
    """        .controlSize(.large)
        .glassCard(28)
        .sheet(item: Binding(get: { shareText.map { ShareText(text: $0) } }, set: { shareText = $0?.text })) { ShareSheet(items: [$0.text]) }""",
)
edit(
    "ios/TwinDesk/UI/ActivityView.swift",
    "    private struct Day: Identifiable { let id: String; let title: String; var items: [Act] }",
    "    private struct Day: Identifiable { let id: String; let title: String; var items: [Act] }\n    private struct ShareText: Identifiable { let text: String; var id: String { text } }",
)

# --- Pages: ToolbarContentBuilder buildIf is iOS 16 ------------------
edit(
    "ios/TwinDesk/UI/Pages.swift",
    """        .toolbar {
            if !settings {
                ToolbarItem(placement: .topBarTrailing) {
                    Button { withAnimation(.easeInOut(duration: 0.2)) { settings = true } } label: { Image(systemName: "gearshape") }.accessibilityLabel(tr("Settings"))
                }
            }
        }""",
    """        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                // ToolbarContentBuilder's buildIf is iOS 16; the condition goes inside the item.
                if !settings {
                    Button { withAnimation(.easeInOut(duration: 0.2)) { settings = true } } label: { Image(systemName: "gearshape") }.accessibilityLabel(tr("Settings"))
                }
            }
        }""",
)

# --- PeerViews: ToolbarContentBuilder buildIf is iOS 16 --------------
edit(
    "ios/TwinDesk/UI/PeerViews.swift",
    """        .toolbar {
            if !picked.isEmpty {
                Button(tr("Save {count}", ["count": picked.count])) {
                    core.peer.ask("media.save", ["ids": Array(picked)]) { _ in }
                    picked.removeAll()
                }
            }
        }""",
    """        .toolbar {
            ToolbarItem(placement: .navigationBarTrailing) {
                // ToolbarContentBuilder's buildIf is iOS 16; the condition goes inside the item.
                if !picked.isEmpty {
                    Button(tr("Save {count}", ["count": picked.count])) {
                        core.peer.ask("media.save", ["ids": Array(picked)]) { _ in }
                        picked.removeAll()
                    }
                }
            }
        }""",
)

# --- RootView: View.fontWeight is iOS 16, Text.fontWeight is not -----
edit(
    "ios/TwinDesk/UI/RootView.swift",
    "            Text(p.title).foregroundStyle(TDColor.text).fontWeight(selection?.wrappedValue == p ? .semibold : .regular)",
    """            // fontWeight on Text is iOS 13; on a general View it is iOS 16, so it goes before foregroundStyle.
            Text(p.title).fontWeight(selection?.wrappedValue == p ? .semibold : .regular).foregroundStyle(TDColor.text)""",
)

if changed:
    subprocess.check_call(["git", "add", "--"] + changed)
    print("ios15-patches: applied to " + ", ".join(changed))
else:
    print("ios15-patches: nothing to do")
