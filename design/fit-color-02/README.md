# FIT-COLOR-02 — implementation gates
Baseline: 1.6.5, adbede19e9a72523fc64ecf6fb3c802cb906b14f. Main remains unchanged.
 
## Stage 1 — data and semantic classification
Deliverable: palette-families.json. Source entries retain original names, sample strings and original roles. Derived samples normalize HEX letter case only, deduplicate identical values within each family. All original source positions have exactly one family reference. Functional roles in the standard palettes are editorial proposals, not source claims or validated color-type rules. The original neutral classification remains traceable. The personal palette preserves its roles and preferences, except the exact duplicate white is shown once, in its original base role. Pastel note remains text because no reference samples were supplied. No new unsuitable colors inferred.

Independent read-back against main: 13 palettes, 348 source positions (326 standard + 22 personal), 370 source sample occurrences including duplicates; 0 differences in source entries or notes, 0 missing or repeated source references, 0 derived sample mismatches. Standard families 147 (11–13 per palette), personal families 21 (13 recommended and 8 less preferred).
 
OKLab diagnostic: max pairwise Euclidean distance within each family; >0.25 is a project review flag, not a scientific pass/fail threshold. 16 families flagged, mostly gray/brown/black lightness ranges; cool summer blue also flagged. Broad value ranges are meaningful within neutral families, but stage 2 must show distinct samples (not interpolated ranges), ordered within family. Review cool summer blue and other broad chromatic groups, plus cool winter icy pink/blue (shared lightness/temperature, different hue) in visual proof. Do not split or merge solely to hit a numeric quota.
 
Stage 1 gate: PASS for source integrity and coverage; editorial grouping is a candidate, not independently validated personal styling advice. Stage 2 may proceed. No runtime code changed.
 
## Stage 2 — interface candidate
Use only the branch. Consume derived families, keeping source traceability at build time; no runtime clustering or new dependencies. All palettes use the same renderer. Compact, discrete adjoining swatches of equal width, text outside, no arbitrary tile sizes, no gradients or opacity changes. Preserve functional sections, group order, existing profile value keys, independent preview, and personal notes. Less-preferred samples remain visible with lower visual weight; no invented negative section in standards. Test long names, light/dark, 320–768 CSS px, increased text, overflow, contrasting whites/blacks, 1–5 samples per family, no clipped content under navigation. Render actual screenshots for all 13 palettes. Do not publish.
 
## Stage 3 — independent acceptance
Compare candidate against baseline; verify all source membership and colors, profile and preview, measurements and SIZE6 regression, menu artifacts, offline installation/update/cache coherence, light/dark layouts, mobile/large text. Produce before/after screenshots and release decision. Merge/publish only after owner's visual acceptance. No changes to unrelated app functionality. If browser testing unavailable, report blocked visual gate, not PASS.
