# FIT-COLOR-02 — Stage 3 independent acceptance
Candidate: 1.6.8, branch fit-color-02. Starting R1 commit 6329a6e71d1ac764f61929d1c015023d101e20b8 (1.6.7). Baseline main 1.6.5. No merge, no publication.
 
## Corrections
- SVG icon helper: the old implementation inserted a second class attribute into SVG elements that already had one. Now merges ico into the existing class attribute; 12 icon variants verified.
- About: explicitly records grouping of standard palette data, in addition to translation and preserved color values.
- Build and Service Worker bumped together to 1.6.8.
- Initial suspicion that empty measurements rendered null was disproved: the UI's scoped fmt already renders a dash. Redundant change reverted. No measurement logic changed.
 
## Independent evidence
- Actual main and candidate SIZE6 functions executed in JavaScript: 2,074 comparative calculations over 17 age cases (including null), both sexes, deterministic synthetic profiles including empty/missing fields; 162 edit cases. Zero differences. Calculation code byte-identical to main. This is a regression comparison, not revalidation of sizing standards.
- Actual candidate main script with instrumented accessors and simulated DOM/storage: 99 assertions; all passed. Navigation/three clothing layers, 13 palette previews without persistent mutation, assigned palette, reset on navigation, empty measurement dash, menu/subpanel artifacts, 12 SVG variants, export, legacy migration, corrupt record protection.
- Actual editor/transfer functions with simulated DOM/FormData/storage: 16 assertions passed. Save/reload, invalid age/category/measurement, conflict prevention, dirty cancel/discard, clear measurement, import unit conversion/preview/commit, conflicting values and unknown palette rejection.
- Independent raw source audit: 13 palettes, 348 original positions, 370 sample occurrences, exact source names/roles/values/notes and membership preserved; 0 errors; compiled families match registry. Four inline scripts parse.
- Final Color Fabric data/CSS/renderer unchanged from R1: FNV-1a d1e6b044 / 6b529758 / 374ecc2e. R1 130 Chromium component checks remain applicable; independent local recheck of isolated fixture 26/26 (13 palettes x light/dark), exact computed RGB and counts, no artifacts or horizontal overflow. No redesign. R1 before/after browser captures remain the visual reference; not full-app captures.
- Actual worker: Git blob 83a6e7f418e8082fa2091b0d36987dcc3de1d337; 10/10 Node scenarios with mocked CacheStorage/network: reject HTML mismatch, reject missing resource, reject offline install, complete nine-resource cache, cleanup limited to own scope, offline navigation at start/index, asset cache hits, exclude other scope/origin and POST, network fallback. All seven icon resources verified present in candidate branch, manifest present. No skipWaiting; claim after activation. Browser lifecycle and OS installability not demonstrated.
- Exact final index blob a1afb123e13be79ffa8912c2462b935b658b2c77. Outside icon helper, About attribution and version, byte-identical to R1. Main index 16da3e12f9b979e1a86a1c81fa6093195654a955 and main worker 247c9681ef7d0289c5137914f402541c75a2079d verified unchanged.
 
## Remaining gates
HOLD for publication. Full-app checkout could not be downloaded directly (GitHub DNS blocked); local Chromium HTTP navigation also blocked by environment (ERR_BLOCKED_BY_ADMINISTRATOR). No claim of real integrated browser acceptance, installed PWA upgrade, actual offline app or Safari/iOS. To close: run exact checkout in real browser from HTTP(S), verify profile editor and import/export interactions, all screens/menu, upgrade from 1.6.5 with existing profile while editor open, close/relaunch and confirm 1.6.8 + retained data, offline reload and color navigation; iOS/Safari standalone with light/dark, enlarged text, keyboard. Owner visual acceptance still required. No publication until explicit approval.
