# TermKB — custom Android keyboard design (2026-12-18, v0.3)

Owner concept: standard QWERTY with long-press symbols; the number row REPLACED by a
control rail (ESC / back / CTL + TAB + NUM- + NAV); `NUM-` calls up a numpad; a NAV
key whose long-press gives directional flick control. Full spec + build plan:
**`/root/termkb/DESIGN.md`** (project home, v0.2 — TAB added per owner same day).

## Design in one block (v0.2)

```
R1: ESC │ ⌫ │ CTL │ TAB │ NUM- │ NAV     (6 × 1.67u ≈ 75 dp/key — control rail)
R2: Q W E R T Y U I O P                  (long-press = shell punctuation popup)
R3: ⇧ A S D F G H J K L
R4: ?123 Z X C V B N M ⏎
R5: , │ SPACE (swipe = cursor flick) │ .
```
States: QWERTY ⇄ ?123 (2 pages: symbols / F-keys) · NUM- toggles a 4×4 numpad ·
NAV tap = D-pad arrows, NAV hold = whole-surface flick trackpad (←→ char, ↑↓ line,
with CTL = word) · CTL sticky-arms Ctrl for terminal combos (C/D/Z/L/W/A/E/R) ·
TAB hold repeats = completion cycling · long-press CTL = caps.

## Device findings from the design probe (VERIFIED 2026-12-18, one batched adb call)

- **DEFAULT IME DRIFT**: `settings get secure default_input_method` =
  `io.github.gplaider.keliboard/helium314.keyboard.latin.LatinIME` (KeliBoard-family,
  AOSP LatinIME lineage) — **not** HoneyBoard. F-041 (2026-11-29) recorded
  `com.samsung.android.honeyboard`; the owner has installed/switched keyboards since.
- `ime list -s` roster (5 enabled): KeliBoard (active), HoneyBoard,
  **`lu.knaff.alain.son_of_hacker` (Hacker's Keyboard lineage — already ships an
  ESC/CTRL row, arrows and a numpad overlay: the closest existing approximation of
  this spec, but fixed layout — no custom long-press map, no flick-nav)**,
  `com.snooptiger9.bkey` (BlackBerry-style), `com.gazlaws.codeboard` (CodeBoard).
- `de.viatorus.neo2externalkeyboard` installed but NOT an IME (physical-keyboard layout).
- `com.android.adbkeyboard` absent from `ime list -s` — consistent with the 2026-12-05
  freeze (41e), i.e. disabled, not uninstalled (absence explained).

## Routes (detail in DESIGN.md §5)

- **A (recommended)**: standalone IME — `InputMethodService` + classic Keyboard XML
  (`popupCharacters` for long-press symbols, custom touch layer for flick). Lab-proven
  toolchain; precedents: camview/PureShell/usbcopy APKs. ~600–900 LOC.
- **B**: trial Son of Hacker first (installed; 30 s via Settings) to validate workflow.
- **C — PROBED 2026-12-18: SUPPORTED.** KeliBoard 4.0.6 (versionCode 4060) has native
  custom layouts: "Add custom layout" UI string + `getCustomLayoutFile`/`customLayoutMap`/
  `isCustomLayout` code strings; format is **JSON** (rows → keys with `label`, `width`,
  `type`, long-press `popup` {relevant slide-list | main}, `labelFlags`, `$` context/
  state selectors); built-in families include **dpad.json** (arrows + word_left/word_right
  + select_word + undo/redo + cut/copy/paste + page_start/end) and **numpad.json**.
  WALL: no escape/tab/ctrl/caps label vocabulary in the dex → the TermKB rail needs
  Route A code; sticky/flick are code regardless. Hybrid viable: KeliBoard JSON now
  (~60% of the spec, zero app code), Route A later for 100%. (Guard: two long
  "custom layout" strings are Compose measurement warnings — false positives.)

## Decisions (as of v0.3)

RESOLVED: D0 NAV = tap → arrow D-pad (hold+flick demoted to variant; hold-arrow =
repeat movement) · D3 rail composition (TAB added) · D6 vehicle = **Route A parked as
the implementation route** ("leave as A to implement" — build on owner's word); Route C
probed positive. OPEN (draft defaults hold): D1 NUM toggle vs momentary · D2 "back" = ⌫
vs Android BACK · D4 digits only via NUM/?123 · D5 arrows auto-exit.

## Verification tags

- VERIFIED: keyboard inventory + default-IME drift + ime roster (2026-12-18 probe).
- RECORDED: lab build toolchain (F-030/F-032), adbkeyboard freeze (41e).
- VERIFIED 2026-12-18 (local RE of pulled APK at /tmp/opencode/kb/, 23,310,244 B):
  KeliBoard 4.0.6 custom-layout support + JSON schema + built-in dpad/numpad families +
  label vocabulary; no escape/tab/ctrl vocabulary (the Route-A wall).
- INCONCLUSIVE: custom-layout file ingest path; numpad/dpad switch-key mechanism;
  ToolbarKeysCustomizer selectable codes; `ime set` from shell without a Settings tap;
  PureShell Ctrl-code handling (the IME's end-to-end target).