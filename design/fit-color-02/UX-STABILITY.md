# FIT UX STABILITY — 1.6.9
Scope: interface and control stability across the full application; no color-system redesign. Branch only, no merge or deployment. Baseline candidate 1.6.8 (stage 3).
 
## Fixed
- Viewport-aware menu bounds with dynamic visualViewport resize/scroll, compact editor hysteresis, focused field visibility. Normal margins retained, narrow viewport fallback.
- Import text is a session-only draft; retained through back/dismiss/review cancellation, cleared only on successful import. Review cancel restores paste panel rather than unrelated settings.
- Editor confirmation makes form inert; Continue and Escape restore editing. Dialog semantics, focus scope, validation focuses invalid category/color. Footer focus no longer scrolls the unrelated form.
- Async share/clipboard requests serialized per panel and guarded by panel epoch; stale responses cannot mutate replacement panels.
- Underlying screen actions ignored while modal UI active; repeated selection of current view no-op; size detail close/Escape restores scroll and focus.
- WebKit real-browser overflow: 361 CSS px at 320 viewport and 702 CSS px at 390/200% due to native palette select content escaping its box. Constrained native select wrapper, native semantics retained, shorter visible personal label (storage key unchanged). Header/main widths bounded; not a page-wide overflow mask. Profile color select uses valid label/span semantics.
 
## Evidence
- Final index blob 41c5c868761aa68aa9e8bea108d1d253e423ebae; SW a30e17dccfb4ac35d0bba2ed2d48888518a56100. All four scripts parse; core byte-identical to main; source palette/profile data, compiled Fabric data and rendering component, and figure assets byte-identical to 1.6.8. Main index 16da3e12f9b979e1a86a1c81fa6093195654a955 and SW 247c9681ef7d0289c5137914f402541c75a2079d unchanged.
- 2,304 geometry combinations, 0 violations on final panelBounds. 47 modeled UX checks passed before final focus/layout refinements.
- Full real-browser CI on branch: ubuntu-24.04, Playwright 1.56.0, Chromium/WebKit. No deployment permissions. Script design/fit-color-02/ux-browser-smoke.py.
- Runs 49159721992 / 49159900500 discovered WebKit overflow. Run 49160151168 diagnosed its exact extent and 200% behavior. Run 49160473033 (final HTML) all six Chromium width/theme cases PASS, all six WebKit cases completed interface and online storage checks, then failed only at Playwright context-offline reload with WebKit internal error. Interface coverage includes six menu screens, editor, validation/cancel, all 13 palettes, three clothing layers/details, import/review/cancel/save, shortened viewport, 200% text at 390px, persistence and cache registration.
- Run 49160493412 uses real origin shutdown instead of WebKit offline emulation, no-store HTTP response headers; result not yet available at initial report creation. Chromium uses browser offline emulation. Do not infer a pass from queued/running status.
 
## Gate
Native iPhone/iOS standalone installation, OS keyboard, actual system share sheet and upgrade of installed PWA are not covered by Linux browser tests. Test bootstrap screen not included in smoke (seen key seeded), install guide included. Do not claim exhaustive absence of UX errors. No publication without owner acceptance; branch remains isolated.
