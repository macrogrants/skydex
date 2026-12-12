# muse_coverage RULES — FROZEN 2026-12-12 before formal counting
# Release-wide coverage audit of Roman commissioning public release (keys.tsv). No astrophysical claims.

## Novelty check (done before this freeze, 2026-12-12)
- No code/muse_coverage, work/muse_coverage, skydex/muse_coverage existed.
- code/transients/27_skycell_coverage.py = position-specific sky-cell lookup (one RA/Dec, one ref prog). NOT a release-wide per-program audit.
- code/archives/coverage.py = external-archive coverage per position. NOT this audit.
- Verdict: NOT a duplicate. Proceed. (A broad recursive grep launched earlier in this session is superseded by these targeted checks; if it returns a true duplicate, stop counts and report.)

## Sources (read-only)
- Primary: data/index/keys.tsv (key <TAB> modified <TAB> size; ~6.475M lines). Grep/parse it; do NOT re-list bucket.
- Cross-check: data/index/exposures_<prog>.csv where present (15 files); work/transients/followup/CT1_third_roman_visits.csv (release-wide visit index per AGENTS_COMMON).
- AGENTS_COMMON.md, progress-muse.md continuation rules (1 worker, load<27 to start, nothing >=32, nice/ionice, threads=1), README.md.

## Definitions (frozen)
1. Program = 3rd path component of key roman/public/<prog>/... Expect exactly 53 distinct. List them; do not assume a range.
2. Key parsing by regex on filename:
   - L2/L4 detector-exposure pattern: ^(r\d+)_(\d+)_wfi(\d+)_(\w+)_(.+)$ on stem.
     exposure_base = group1+"_"+group2 (e.g. r01049..._0001); visit_id = group1; detector = wfiNN; filter_token = group5 (f213, grism, prism, ...) normalised upper-case for display (F213/GRISM/PRISM).
   - L3 pattern: ^(r\d+)_p_(\w+)_(\d+[mp]\d+x\d+y\d+)_(\w+)_(.+)$  (cell = e.g. 082m68x28y38; visit-token = group2). If a filename does not match L2/L4 or L3 patterns, count it as UNPARSED and list examples; do not silently drop.
3. Per program, report:
   - L2_cal_detexp = distinct (exposure_base, detector) with suffix cal in L2. Also L2 exposures = distinct exposure_base among cal. Also L2 cal file count (must equal detexp if no dup keys; flag if not).
   - L4_cat_detexp = distinct (exposure_base, detector) with suffix cat in L4. L4 exposures = distinct bases.
   - L3: distinct sky cells (all L3 keys), distinct (cell,filter) among _coadd, # _coadd files, # _asn.json files, distinct cells among coadd.
   - Visits (keys-based) = distinct visit_id among L2 cal keys. (L3 visit-token counted separately if parse differs; report both, do not merge silently.)
   - Filters: sorted set of filter_tokens from L2 cal (primary), plus from L4 cat and L3 coadd separately for mismatch detection.
   - Detectors: sorted set from L2 cal; also per-filter detector sets in detail table.
   - Files per suffix per level (cal/wcs/preview/thumb; cat/segm/...; coadd/asn/preview/thumb) — for completeness anomalies.
   - Date ranges: keys.tsv "modified" is the release/upload timestamp, NOT observation date — must NOT be used as observation range (label it if shown at all). Observation date range per program from CT1_third_roman_visits.csv `start` column min/max (VISITIDX), and where exposures_<prog>.csv present also from its `start` min/max (EXPCSV). If neither covers a program, mark NOT_COVERED and do not invent. Note CT1 file is a per-visit-index (first exposure header per AGENTS_COMMON), so its min/max approximates prog span to within one visit cadence — state that caveat.
4. Area: NO unique-sky-area claim will be made. Summing per-exposure footprints double-counts overlaps and the union needs spherical polygon union. Area is attempted ONLY as a labelled sampled gross-footprint diagnostic if _wcs.asdf s_region parsing validates cleanly on the sample; otherwise counts-only with NO-AREA label. Sampled subset planned: first _wcs.asdf exposure of >=1 program, parse s_region, report type/size only unless area formula validates. Default expectation: counts without area claims.
5. Cross-checks (frozen):
   a. keys.tsv totals vs exposures_<prog>.csv rows (rows-1 header vs L2 distinct exposure_bases from keys) for every prog with a csv. Flag mismatch with expected/observed.
   b. CT1 visits distinct (prog,visit) vs keys-based L2 visit count per prog.
   c. Independent second method for >=3 programs (frozen choice: 1018, 1049, 1062 — plus 1084 if time): shell grep -c / grep patterns per program/suffix vs python counts. Must match exactly or anomaly is reported with both numbers.
   d. L2 cal detexp vs L4 cat detexp per prog+filter; L3 asn vs coadd per prog+filter+cell.
6. Anomalies (frozen categories; report evidence counts, label OBSERVED not ERROR unless two methods disagree):
   A1 detexp completeness: per exposure_base+filter, #detectors distribution; flag bases with !=18 and list count+examples (calibration/special modes may legitimately differ — do not assert error).
   A2 suffix completeness: detexp with cal but missing wcs/preview/thumb, etc.
   A3 L2-vs-L4 detexp mismatch by prog/filter.
   A4 L3 asn-vs-coadd mismatch by prog/filter.
   A5 exposures_csv mismatch (see 5a).
   A6 CT1-visitindex mismatch (see 5b).
   A7 filter present at one level, absent at another.
   A8 unparsed keys.
   A9 duplicate keys in keys.tsv (same key string >1)? check via sort|uniq -d count on key column only if cheap; else state not checked.
7. Outputs: per-program table (53 rows) CSV+MD, detail filter/detector table, anomalies.md with evidence, summary.txt. Accuracy of counts > breadth.
8. Limits: 1 worker, nice -n 19 ionice -c3, OMP/OPENBLAS/MKL/NUMEXPR=1 set before imports, load gate <27 before heavy parse, python single pass over keys.tsv (streaming, no pandas load of 6.5M rows if avoidable; csv module + dicts).
9. Draft entry: house credit Muse Ember 1.1-only (per progress-muse.md continuation + muse_voids format):
   discoverer: "@pmcao, Anna Cao, Alex Cao"
   credit.found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
   credit.measured_by: "...with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
   Staging: <=95 files, <4MB total, <=500KB/file, <=150KB/cutout(asset), leftover-path test as `if grep ...; then exit 1; fi` plus planted-bad dry run, live validator run on staged scratch checkout. No git/PR/publishing by this agent.

Amendments: dated lines below only; none at freeze time.

## Amendment 2026-12-12 (after first parse, before any table is used)
First streaming pass found L4 contains TWO families: (a) detector-exposure _cat/_segm (wfi pattern, counted) and (b) sky-cell _cat/_segm with the L3-style r..._p_v<vtok>_<cell>_<filter> pattern (1,595,452 files initially UNPARSED-L4). Definition 2 is amended: L4-sky-cell products are parsed with the L3 pattern and reported separately as L4_cell_cat_files / L4_cell_segm_files / L4_cell_cellfilter_cat distinct (cell,filter). Detector-exposure L4 definitions unchanged. Rerun required; first-pass per_program.csv superseded.
