# TEST (written before any spectrum was looked at)
Sample: all DR1 rows with LENS_PROBABILITY > 0.9 (713), so no sampling error; a random 150 of them (seed 20261223) also read by eye.
Spectra: DESI DR1 coadds and Redrock model through SPARCL (same survey/program row as the table). Redrock galaxy templates 2.6 (10 vectors).
Errors are rescaled per spectrum so that the published-pair fit has reduced chi2 = 1.

T(z) = 10 template vectors at z; E(z) = free non-negative emission lines at z ([OII] pair, [NeIII], Hg, Hb, [OIII] 1:3, [OI], Ha, [NII] 1:3, [SII]); line = [OII] doublet or single Gaussian at the claimed wavelength L0.
0. Line real? delta chi2 of the line on top of T(zf)+E(zf). Under 25: "line not confirmed" (reported apart, stays in d).
1. (c): L0/(1+zf) within 250 km/s of a known emission line redward of 3728 A. For a weak line (not Ha, [NII], Hb, [OIII], [SII]) a stronger line of the foreground object must also be seen (S/N > 4).
2. (a): chi2 of T(z)+E(z) at one redshift z, z within 300 km/s of L0/lam_L - 1 for lam_L in {[OII], Ha, [NII]6585, [OIII]5008, [OIII]4960, Hb} is not worse than the published pair T(zf)+E(zf)+line. D = chi2(pair) - chi2(single). D > 0: (a). -25 < D < 0: undecided, counted apart. |z - zf| < 0.003 is not (a).
3. (b): on the residual of the pair fit, sum of squared positive S/N of partner lines at z_L (maximum over +-150 km/s and over the five non-[OII] readings). p from 1,000 scrambles of the partner wavelengths of the same object (each line its own shift of 1 to 8 percent either way). (b) if p < 0.01, sum > 20, and the [OII] reading is not itself better supported (partners at z_b, or resolved doublet preferred by delta chi2 > 16 over one Gaussian).
4. (d): the rest.
Scrambled control: steps 1, 2, 3 repeated with scrambled wavelengths (for step 2 the scrambled reading keeps a free Gaussian at L0). 
Planted fakes: Ha emitters with ordinary line ratios at z_L (for b), galaxies at one redshift (for a): recovery rate, used to correct the fractions.
Range: Wilson 95 percent, plus the spread between strict and loose thresholds.
