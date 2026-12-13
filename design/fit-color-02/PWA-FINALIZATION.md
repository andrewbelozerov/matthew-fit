# FIT PWA finalization — candidate 1.6.10
No merge or deployment. Main remains 1.6.5.
 
## Evidence from 1.6.9
Run 49160493412: WebKit 6/6 full interface + real disconnected-origin offline reload PASS. Chromium 0/6 at Service Worker control acquisition after the test origin switched to no-store, despite all interface/online persistence steps completing. Earlier run 49160473033: Chromium 6/6 including offline reload with ordinary HTTP headers. The no-store failure logs show only the first three asset requests of nine. Root cause not conclusively isolated; possible transport/connection pool effects. Do not interpret it as a verified browser defect.
 
## Changes
1.6.10 worker downloads nine resources sequentially instead of one parallel burst; one retry for a rejected network fetch, strict release marker validation and failure cleanup preserved. No skipWaiting. Old cache remains until activation of complete new cache. Test HTTP server now has a 64-request backlog, retains no-store. Added explicit nine-resource cache count and diagnostic state on registration timeout. Six worker install/activation assertions passed in mocked network/cache execution: clean, wrong version, missing resource, transient network error and activation cleanup.
 
Final index blob 905d23208bf154a1abaa3392596f35aeee260173, worker d4c2c49fe6f5004f77cb7e3e6dcfe37550c3748d. Exact index equals final 1.6.9 with version string substitution only. No changes to Color Fabric, profile or SIZE6. Main index unchanged.
 
## Real browser verification
Run 49166153755: 12 full browser cases on final HTML/worker. Run 49166251997: additionally two real upgrade tests from pinned baseline commit adbede19e9a72523fc64ecf6fb3c802cb906b14f, waiting worker while editor open, save, close old clients, new version and preserved profile, cleanup old cache. Screens retained as CI artifact. Results must be read from completed workflow; queued/running is not PASS. No native iPhone install or OS keyboard validation. HOLD until evidence and owner acceptance.

Run 49166153755 completed SUCCESS: all 12 full-browser cases PASS, including Chromium offline mode and WebKit disconnected-origin reload with no-store HTTP headers, all nine cache entries verified. This confirms the combined worker/test-origin hardening, but does not uniquely isolate the original failure cause. Upgrade run 49166251997 remains separate; no release authorization.

## Upgrade follow-up — 14 December 2026
Run 49166251997 completed FAILURE: 13/14 PASS (12/12 full-browser cases and WebKit upgrade PASS). Chromium baseline installation timed out before the update: origin logged one sw.js request and only three of nine cache assets. No evidence of candidate upgrade failure; exact transport cause remains unproven. The pinned 1.6.5 worker uses parallel downloads, unlike 1.6.10.

Test-only commits ceeb91f2edc0c1d73d29c3747accbbf8d0a91604 and 997d908d98440a6c36c8b74387b341e7d967da46 seed the unmodified installed baseline using ordinary HTTP headers, assert all nine baseline entries, then switch the same origin to no-store for the candidate, verify both caches while the editor is open, verify exact profile preservation and offline restart after activation, and label failures by phase. This separates baseline provisioning from upgrade verification; it does not prove the cause of the baseline timeout. Final verification run 49166805738 initiated; no PASS claimed until completed. Candidate product files unchanged; HOLD remains.
