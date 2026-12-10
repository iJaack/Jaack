---
published: false
---

# Pattern 26: Il pezzo di serie

## Context and scope

Builder owns the compact `nav.site-nav` on Jekyll pages. No repository `AGENTS.md` or scoped guidance applies. Giacomo approved the native-popover spec on December 10, 2026 at 10:44 Rome time (Portfolio OS decision `432b9044-7cf8-8101-99eb-e042b9601a11`). Reuse the approved Forma layout and controls. The fade is the only customization. Moxie, existing JavaScript outside the old menu, content, other navigation, dependencies, and publication are out of scope. No accounts, migrations, or service contracts are involved.

## Stories and verification

| ID | Given | When | Then | Verification / recovery |
| --- | --- | --- | --- | --- |
| US-1 | A visitor at 466×678 or at a 233 CSS px effective width with 200% zoom | They tap or press Enter on Menu and then press Esc, tap outside, or activate a link | The sheet opens directly below the bar. Native dismissal closes it and Esc restores focus to Menu. A link should take the visitor to its original destination and close the sheet. | Chrome input and geometry at both widths, then Builder tests iPhone Duo at real zoom. Same-document anchor dismissal and the inherited bar overflow at 233 CSS px need separate checks. Keep Esc, outside dismissal and the toggle available wherever the approved geometry permits. |
| US-2 | A visitor at 669×951 | They use Menu | The same compact sheet, controls and dismissal are available. | Verify breakpoint and sheet in Chrome, then Builder on Duo open. |
| US-3 | A visitor above the measured breakpoint | They arrive or resize from an open compact menu | The mark, links, language and theme switches match the old inline bar. Menu is hidden and the sheet must not interrupt desktop navigation. | Compare `getBoundingClientRect()` before/after at 1440, 1024 and 980; verify widen and shrink with an opened sheet. CSS can mitigate layout but cannot command the browser to close a popover. |
| US-4 | A screen-reader user in compact mode | They reach and activate Menu | The control is a button with browser-exposed collapsed/expanded state without authored ARIA or menu scripting. | Source regressions, Chrome AX state, and Builder VoiceOver check. |
| US-5 | A visitor with normal or reduced motion | They open or dismiss the menu | Opacity fades for 200 ms normally and changes immediately with reduced motion. | Source regressions and Chrome computed transitions. |
| US-6 | A visitor whose browser does not support `:popover-open` | They open the page at desktop or phone width | Links remain inline and wrap into the existing fallback rows. There is no Menu control or hidden navigation. | Check fallback selectors, bar clearance and touch targets. Verify fallback layout with feature-query substitution in Chrome and hand off real browser coverage. |
| US-7 | A visitor changes language or theme or views the existing page content | They use the site as before | Native menu replaces the original script only. Existing labels, booking destination, switches, `jk-glass`, and Dove sono remain. | Source/integration checks, pinned JS syntax checks, and Jekyll build plus Ruby tests. |

## Interface and states

- Before: loaded the pristine Jekyll homepage with local assets and fonts settled in headless Chrome 158. At integer CSS viewport widths, EN measured 966 compact / 967 inline; IT measured 972 compact / 973 inline. The theme switch measured 140 px at these boundaries and at 1179, 180 px at 1180 and 1440. Use a single `979.98px` boundary: 7 px above the first IT inline width at integer desktop widths (980). Both 466 and 669 are compact.
- Desktop and unsupported states retain inline links, the short Italian booking label and hidden Menu. Unsupported bars retain the two-row allowance (104 px), and the 480px phone step uses 192 px clearance and wraps whole labels. Preserve the existing 880px bar positioning rule.
- Compact supported state uses the existing glass bar and 57/61 px height tokens (56/60 px measured). Native Menu toggles the sheet. The sheet uses the existing page inset, 8 px gap, surface/hairline, 14 px radius, 6 px padding, 44 px controls, vertical links and `calc(100dvh - 90px)` scroll cap. The longer Italian booking label is visible only in this state. Links keep their destinations and the language and theme controls keep their existing behavior. There is no focus trap.
- Use the existing compact spacing at normal widths. The pristine 233 px layout already places Menu off-screen because the wordmark, 140 px theme switch and 44 px minimum targets do not fit the approved single row. Do not silently hide controls, shrink touch targets or change bar height. Builder/Designer owns a narrower arrangement if baseline-compatible CSS cannot satisfy this check.
- Default compact state is closed. Esc, outside click, or the invoker close it; ordinary cross-document links unload the open state. A same-document anchor does not inherently dismiss an auto popover. Do not change original links or add scripting to force dismissal without approval. Loading, error, permission, and authenticated states are not applicable.

## Local gates and release

Use the supplied Node, Python and Jekyll toolchains. Save the red source-regression run, then verify the green source tests, full package Node test list, JS syntax, Jekyll/Ruby, Git scope and whitespace. The three Playwright suites have a known dependency blocker on this host. Chrome measurements use a disposable profile and loopback fixtures, no personal session. Builder owns final captures and device/browser/VoiceOver checks. Local commits only. Rollback is a local revert of the candidate commits. No push, pull request, merge, or deploy is authorized.
