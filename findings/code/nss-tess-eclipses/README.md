# nss-tess-eclipses: TESS eclipses among Gaia DR3 non-single-star binaries

Search for eclipsing binaries that no catalogue lists, among Gaia DR3 stars with spectroscopic or astrometric
orbits, using public TESS light curves. Produced with AI assistance (Claude Code) for Tim Lantin (@timlantin).
All data are public. Nothing here is confirmed: every object is a candidate.

## Steps

| Step | Script | What it does |
|---|---|---|
| 1 | `01_sample.py` | Gaia DR3 sample (ADQL below) |
| 2 | `02_products.py` | Gaia DR3 -> TIC, then the list of QLP / TESS-SPOC / SPOC light curves at MAST |
| 3 | `03_search.py` + `lc.py` | Per star: up to 6 QLP sectors, detrend, chunked BLS, fold near the Gaia period (x0.5, x1, x2); same on the sign-flipped flux |
| 4 | `04_select.py` | Detection rule on real and control runs; blind recovery of Prsa+ 2022 systems |
| 7 | `07a_vsx_local.py`, `07_known_bulk.py` | First known-object pass: VSX bulk file, Prsa+ 2022, Gaia DR3 |
| 6, 8 | `06_vet.py`, `08_funnel.py` | All QLP sectors: refined period, odd/even, split-half, per-epoch consistency; SPOC-family depth; TESSCut difference image |
| 9, 10 | `09a_gaia_dr4.py`, `09b_simbad.py`, `10_known2.py` | Second known-object pass: Gaia DR4, SIMBAD types and paper titles, Villanova live list, ASAS-SN, TOI/CTOI, Prizmic 2026 |
| 11 | `11_assemble.py` | V5/V6 cuts, blend rule, arXiv and live-VSX lookups, `catalog.csv`, `counts.json` |
| 12 | `12_make_finding.py` | Writes the finding page from `counts.json` and `catalog.csv` |

`run_funnel.sh <pmax>` runs steps 4 to 10 incrementally; `tap.py` and `inc.py` are helpers.

## Sample query (Gaia DR3, ESA archive, run 2026-12-09)

The archive timed out on the single query, so the same WHERE clause was run in period slices `[lo, hi)` that tile
1 to 100 d (slice edges are listed under the query). The union is the sample.

```sql
SELECT n.source_id, n.nss_solution_type, n.period, n.period_error,
 n.t_periastron, n.eccentricity, n.semi_amplitude_primary, n.semi_amplitude_secondary,
 n.significance, n.flags, n.goodness_of_fit,
 g.ra, g.dec, g.pmra, g.pmdec, g.parallax, g.phot_g_mean_mag, g.bp_rp, g.ruwe,
 g.phot_variable_flag
FROM gaiadr3.nss_two_body_orbit AS n
JOIN gaiadr3.gaia_source AS g ON n.source_id = g.source_id
WHERE n.nss_solution_type IN ('Orbital','SB1','SB1C','SB2','SB2C','AstroSpectroSB1')
 AND g.phot_g_mean_mag < 12 AND n.period >= <lo> AND n.period < <hi>

slices: [1, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20, 25, 30, 35, 40, 50, 60, 70, 80, 90, 100.0000001]
```

## Rules, and when each was fixed (all times 2026-12-09, US Eastern)

1. **Detection rule** (`04_select.py`), fixed about 20:10 after a 25-star smoke test and before any candidate was
   looked at: best box with >= 2 eclipse epochs has depth S/N >= 12 and >= 2 x the S/N of the same search on the
   sign-flipped light curve. The control count is the same rule with the signs swapped.
2. **Vetting criteria V1-V7** (`08_funnel.py`), fixed 20:18 after the vetting code had been tried on 12 known
   eclipsing binaries and before any uncatalogued star was vetted.
3. **Period-multiple test** (`06_vet.py`), added 20:15: if fewer than 80 per cent of epochs show the dip, try
   2x, 3x, 4x the period.
4. **Blend rule** (`11_assemble.py`), added 21:10 before any final candidate was examined: a star whose eclipse period
   is unrelated to the Gaia period is kept only if no Gaia DR3 source able to produce the depth lies within 21 arcsec.
5. **"Already known" rules** (the last clause, any other SIMBAD variable type or Gaia DR4 variability class, was added
   at 22:20 after an audit of the first final list found nine such stars; it removes stars and adds none): any VSX entry within 10 arcsec (any type); Prsa+ 2022; Gaia DR3 or DR4 eclipsing-binary
   table, ECL class, or Eclipsing* NSS solution; SIMBAD eclipsing/ellipsoidal type, planet-candidate entry, or any
   linked paper whose title contains "eclips", "ellipsoidal", "variab" or "transit" (other than the name of the TESS
   mission); any other SIMBAD variable-star type or Gaia DR4 variability class; ASAS-SN variable within 10 arcsec; TOI or CTOI; Villanova live list; Prizmic 2026; arXiv title/abstract hit on the TIC
   or Gaia DR3 identifier; live VSX entry.

6. **Final cut** (`13_final.py`, rules F1 to F5 fixed at 22:30 after review, before any fold was looked at):
   F1 TESS period equal to the Gaia period, or half or twice it, within 1 per cent; F2 difference image on target;
   F3 SPOC-family second reduction, or eclipses in two or more sectors; F4 box-like fold (duration at most 0.15 of
   the period; box depth at least 4 times the 5-95 per cent range of the binned out-of-eclipse fold); F5 not in
   Kostov+ 2025 tables 2, 3, 4 by TIC and no entry within 10 arcsec in the VizieR catalogues listed in the script,
   each of which must first return one of its own rows.
   Two changes were made at 22:58 after the first run of the final cut, and both are post hoc:
   (a) the F4 ratio was 2 at first; 6 control stars passed at 2 (largest ratio 3.05), so it was raised to 4. The
   control count of zero is therefore by construction and is not an independent estimate of contamination.
   (b) Green+ 2023 table 2 and IJspeert+ 2021 oba-cat turned out to list every star those authors analysed, not
   variables; the lookups were narrowed to Green table 3 (selected ellipsoidal candidates) and IJspeert eb-cat.
   `final_counts_first_run.json` keeps the counts of the first run.
7. **Inspection.** `14_sheets.py` draws the fold of every survivor. The sheets were inspected after the cut; what was
   seen and whether anything was removed is stated in the finding.

No light curve was inspected before step 7. The plotted star is chosen by rule.

## Things that went wrong on the day, and what was done

- ESA Gaia archive: the one-shot sample query timed out (sync 408, async aborted); it was run in period slices.
- CDS (VizieR TAP, XMatch, SIMBAD Strasbourg, cdsarc) was down. SIMBAD was queried on the Harvard mirror, which can
  lag Strasbourg. The Harvard VizieR mirror served two requests, then its database went down; it came back at
  about 22:25, and the Kostov+ 2025 tables and the other VizieR catalogues were checked then (step 6).
- TIC identifiers: MAST's TIC service timed out on Gaia-id lookups, so Gaia DR3 -> TIC used SIMBAD identifiers
  (82 per cent of the sample) and a MAST cone search for the rest.
- AAVSO VSX: the live API answered about 160 requests and then returned a bot-check page. The check was not worked
  around. The first pass uses the VSX bulk file (version 2026-10-18) from the Harvard mirror's file area; the final
  candidates were looked up live later in the evening at one request per five seconds, when the API answered again.
- The VSX bulk file first arrived truncated (5.16 of 10.31 million rows) with no error; it was resumed and verified
  against the row count in its ReadMe before use.
- Howard et al. 2022 and IJspeert et al. 2024 were not found as VizieR tables and were not checked directly.

## Files

- `catalog.csv`: one row per final candidate. Depths in parts per thousand; times in BTJD (BJD - 2457000).
- `before_final_cut.csv`: the stars that reached the final cut, with the rule that removed each.
- `final_control.csv`: the control stars put through the final cut.
- `inspection_drops.csv`: stars removed on inspection of the contact sheets.
- `simbad_ref_titles.csv`: SIMBAD reference titles of the final stars with five or more references (none reports
  eclipses or a photometric period, judged from titles).
- `counts.json`, `final_counts.json`, `final_counts_first_run.json`: every count on the finding page.
- `dropped_after_vetting.csv`: stars removed at the second-reduction, difference-image, blend and identifier steps.
