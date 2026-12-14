# MDS Profile Transition 1.0 — reference contract
## Scope
A one-time, installation-local decision when a family app moves from test profiles to production. It is not account migration, profile management, or a global reset. Reference implementation: Matthew FIT, Kit.createProfileTransition in index.html. Reuse the policy and native dialog; supply each application's own storage adapter, validation, and starter data. No changes to other apps until their storage layouts are inspected.
## Storage contract
- The existing profile record is authoritative; a missing record never triggers a dialog.
- The policy version is independent of the app build.
- KEEP writes only an app-scoped receipt. Original bytes (including unrecognized fields) remain untouched.
- REPLACE serializes the app-approved starter with the policy marker in the same authoritative record. A single setItem either succeeds or throws. Never clear localStorage, service-worker caches, installation flags, or unrelated keys.
- Normal profile saves include the marker. No starter is written merely by opening a clean install.
- Corrupt records are retained unless the user explicitly chooses replacement. A kept corrupt record remains available for recovery; do not display fabricated values as if recovered.
- Compare the original raw record and receipt before committing. Web Locks serialize competing transition decisions when supported. Without Web Locks, compare-before-write is best effort, not a true cross-context transaction. Legacy code and other writers that do not participate in the lock are outside its guarantee.
- For multi-record stores, require an atomic transaction or a single authoritative manifest; do not mechanically transplant the FIT adapter.
## UI contract
Existing Kit.sheet, action, status, native modal semantics; no technical labels. Explicit keep or replace, safe keep receives initial focus, no outside dismissal that silently resolves the question. A failed operation stays open and permits retry. Clean light/dark rendering and usable at 320 px. Keep the installation flow separate.
## Acceptance
Fresh install, preserve exact old raw value, replace exact starter, reopen, ordinary save, rejected writes, stale snapshot, corrupted record, offline. Regression of existing profile and measurement UI. Physical Safari/PWA and real upgrade from a previously installed release remain a separate verification, not implied by browser-context tests.
## Recommendation
Keep this reference in FIT until acceptance. Extract into a shared kit only when a second application needs it and its persistence adapter is validated. Do not introduce new infrastructure or proactively migrate other apps.
