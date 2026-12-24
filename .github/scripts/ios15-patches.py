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
        if new in text:
            return
        sys.exit(f"ios15-patches: pattern not found in {path}:\n{old[:200]}")
    text = text.replace(old, new, count) if count else text.replace(old, new)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    if path not in changed:
        changed.append(path)


def replace_all(path, old, new):
    edit(path, old, new, count=0)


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

# --- HomeView: keep upstream's controlButtons, drop PhotosPicker ------
edit(
    "ios/TwinDesk/UI/HomeView.swift",
    """<<<<<<< HEAD
=======
    @ViewBuilder
    private var controlButtons: some View {
        if core.dev.can.contains(.lock) { Button { core.dev.act("lock") } label: { Label(tr("Lock"), systemImage: "lock.fill") }.secondaryButton() }
        if core.dev.can.contains(.sleep) { Button { core.dev.act("sleep") } label: { Label(tr("Sleep"), systemImage: "moon.fill") }.secondaryButton() }
        if core.dev.can.contains(.dnd) {
            Button { core.dev.act("dnd", ["on": !(core.dev.dnd ?? false)]) } label: {
                Label(tr("Focus"), systemImage: core.dev.dnd == true ? "moon.circle.fill" : "moon.circle")
            }.secondaryButton()
        }
    }

    private func sendPhotos(_ items: [PhotosPickerItem]) {
        guard !items.isEmpty else { return }
        photos = []
        Task {
            for it in items {
                if let f = try? await it.loadTransferable(type: PickedFile.self) { await MainActor.run { core.files.adopt(f.url) } }
            }
            await MainActor.run { core.files.flushShares() }
        }
    }
>>>>>>> refs/upstream/v3.4.1
""",
    """    @ViewBuilder
    private var controlButtons: some View {
        if core.dev.can.contains(.lock) { Button { core.dev.act("lock") } label: { Label(tr("Lock"), systemImage: "lock.fill") }.secondaryButton() }
        if core.dev.can.contains(.sleep) { Button { core.dev.act("sleep") } label: { Label(tr("Sleep"), systemImage: "moon.fill") }.secondaryButton() }
        if core.dev.can.contains(.dnd) {
            Button { core.dev.act("dnd", ["on": !(core.dev.dnd ?? false)]) } label: {
                Label(tr("Focus"), systemImage: core.dev.dnd == true ? "moon.circle.fill" : "moon.circle")
            }.secondaryButton()
        }
    }
""",
)
edit(
    "ios/TwinDesk/UI/HomeView.swift",
    """            ViewThatFits(in: .horizontal) {
                HStack(spacing: 10) { controlButtons }.lineLimit(1)
                ButtonRow { controlButtons }.labelStyle(.iconOnly)
            }""",
    """            CompatibleViewThatFits(first: {
                HStack(spacing: 10) { controlButtons }.lineLimit(1)
            }, second: {
                ButtonRow { controlButtons }.labelStyle(.iconOnly)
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
                DeckRow(spans: row.map(shownSpan)) {
                    ForEach(row, id: \\.id) { s in cardFrame(s, index: visible.firstIndex(of: s) ?? 0) }
                }
            }""",
    """            ForEach(Array(rows.enumerated()), id: \\.offset) { _, row in
                if #available(iOS 16.0, *) {
                    DeckRow(spans: row.map(shownSpan)) {
                        ForEach(row, id: \\.id) { s in cardFrame(s, index: visible.firstIndex(of: s) ?? 0) }
                    }
                } else {
                    HStack(alignment: .top, spacing: 12) {
                        ForEach(row, id: \\.id) { s in
                            cardFrame(s, index: visible.firstIndex(of: s) ?? 0)
                                .frame(width: deckCardWidth(shownSpan(s)))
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

if changed:
    subprocess.check_call(["git", "add", "--"] + changed)
    print("ios15-patches: applied to " + ", ".join(changed))
else:
    print("ios15-patches: nothing to do")
