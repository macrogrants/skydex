# TEST.md - r-false-lenses, frozen 2026-12-23 22:25 PST, before any of the 1,671 untouched DR1 spectra (or DESI's own quasar flags for any row) was opened

Question. How many of the 4,089 rows of the DESI single-fibre lens list (Karp et al. 2026, ApJ 999, 198; Zenodo 20616755) are not what the list says (a galaxy at Z with a second galaxy's [O II] behind it), object by object, in public spectra? And does DESI already say so in its own quasar tables?

Seen before: everything in the pilot (470 DR1 spectra, all digitised plots of a 300-row DR2 sample). NOT seen: 1,671 DR1 spectra, DESI's QuasarNet / Mg II afterburner tables, the AGN catalogue.

## Frozen rules (copied unchanged from the pilot: scripts lib.py, refit.py)
- FALSE-LINE: lib.classify returns FALSE-LINE (claimed line within 200 km/s of a foreground line that the authors did not mask, reference line >= 20 sigma and stronger, background not confirmed by two other lines).
- FALSE-REDSHIFT: refit.py dchi > 25 (one object at one other redshift fits better than the published pair).
- Blind number = share of the 1,671 untouched rows flagged by these two rules, by P > 0.9 and P <= 0.9. The 470 pilot rows are reported apart.

## Controls
1. Shuffled claims on the untouched rows (seeds 11, 12, 13): under 1% flagged by each rule, counted as in the pilot (targets not flagged themselves).
2. Literature lenses with independent imaging or a published second redshift among the untouched rows: 0 flagged, or each one explained by looking.
3. Rows confirmed by two other background lines: 0 flagged as FALSE-REDSHIFT.
4. The four rows used in Skydex entries survive.
5. Independent machine: DESI's own QuasarNet (qso_qn files, a neural network that never saw our rule). For flagged redshift rows, "agrees" = largest line confidence > 0.5 and |z_QN - z_ours| < 0.05 (1+z). Expected: at least half of flagged rows with corrected z > 0.4 agree; under 3% of unflagged rows have a confident QuasarNet redshift that differs from the published foreground redshift by more than 0.05 (1+z). Rows of that last kind are misses of our rule and get looked at.
6. WISE W1-W2 (Vega) > 0.6: at least 75% of FALSE-REDSHIFT flags, at most 20% of the rest.

## The sharpest objection, tested for every FALSE-REDSHIFT flag
A real foreground galaxy AND a quasar behind it would also be won by the "one redshift" model; that would be a lensed quasar candidate, the opposite of false. Test: chi2 gain from ADDING the galaxy templates at the published foreground redshift to the single object at the corrected redshift, against the same gain at 60 random foreground redshifts (0.1 to 1.0, at least 0.01 away from the published one). If the published redshift gains more than all 60 and more than 25 in chi2: class BOTH, not false, look at it with images. The published redshift was chosen by Redrock as the best galaxy redshift for this very spectrum, so some excess is expected by selection: only narrow stellar absorption lines (Ca H and K, G band, Mg b) visible in the residual count as proof.

## Eyes
Every FALSE flag of the untouched rows plus blind-mixed unflagged rows (half P > 0.9) plotted without the flag; classed quasar/active galaxy at the corrected redshift, foreground line, pair, star, artefact, not convinced. A row stays in the table only if the class by eye agrees with the rule, or DESI's own QuasarNet agrees.

## DR2-only rows (1,945, spectra not public)
Rule from the pilot: digitised-plot dchi > 25 AND W1-W2 > 0.8. First measured on all 2,144 DR1 rows; if it passes more than 3% of rows not flagged from real spectra, drop the DR2 part. Reported as "probable".

## The unexplained 6326 A streak (prediction fixed now)
The authors removed a streak of claims at foreground rest wavelength 6326 A "of unknown origin". Pilot's idea: active galaxies whose [Ne III] 3870 Redrock read as H-alpha; their real [O II] then sits at 6564.6 x 3728.5/3869.9 = 6325 A. Test on ALL DR1 dark-time luminous red galaxy targets with Redrock type GALAXY and a confident QuasarNet redshift that disagrees: histogram of R = 3728.5 (1+z_new)/(1+z_Redrock) in 5 A bins.
- Success: a peak at 6325 +- 5 A at least 5 sigma above the local level (bins 20 to 60 A away), standing out also against shuffled pairs (z_new permuted among the same objects).
- Other named peaks expected from the same table: 6345 ([Ne III] read as [N II] 6585), 6564 ([O II] read as H-alpha).
- Failure: no such peak, although at least 100 disagreeing objects exist. Then the explanation is withdrawn.

## Kill and stop rules
- The authors have published a correction: stop.
- Under 4% false in the untouched rows: publish only the individually proven rows, no list-wide fraction.
- DESI's own tables already carry the corrected redshift for most flagged rows: the quasar table becomes a footnote ("DESI's own afterburner says so"), the correction to the lens list stands, and is then stronger.

Any change after looking at the untouched data is listed below with time and reason.

## Changes

2026-12-24 01:25 PST. State: shares 0 and 1 of the untouched rows (921 rows) opened, classed by eye, used to build what follows. Shares 2 and 3 (750 untouched rows) computed or queued but NOT looked at. The pilot's rule v1 stays as it is and its number will be reported on all 1,671 rows. What v1 taught: it mixes two things (one quasar taken for two objects; a real galaxy pair) and misses a third (a real pair in which the claimed [O II] is H-alpha or [O III] of a galaxy at another redshift).
**Rule v2, frozen now, to be tested once on shares 2 and 3:**
- LINE: as v1.
- ONE (one object, usually a quasar, at another redshift): v1 dchi > 25 AND the published foreground galaxy is not proven. Proven = adding galaxy templates at the published redshift to the one-object fit gains more than at all 60 random redshifts, more than 25, and more than 1.5 times the best random one (both.py).
- PAIR (the emitter is another galaxy, at another redshift): pair.py, real pattern, at least one partner line at 4 sigma and a second at 3 sigma, and no partner line at 4 sigma for the published reading.
- A row is false if any of the three holds. Rows with v1 dchi > 25 but a proven foreground and no PAIR stay in the list ("galaxy plus something at the claimed redshift").
- Controls on shares 2+3: scrambled partner patterns pass PAIR in under 1.5% (measured on shares 0+1: 0.7% of all, 1.1% of P>0.9); literature lenses flagged: each one explained; rows with two confirmed background lines: at most 1 flagged.
- Prediction from shares 0+1: 20 to 28% false at P > 0.9 and 4 to 8% at P <= 0.9. Success = the shares 2+3 number at P > 0.9 is above 12% at 95% confidence.
- Independent check: for ONE rows with z above 0.6, at least 40% have a confident DESI QuasarNet redshift, and at least 90% of those agree with ours.
