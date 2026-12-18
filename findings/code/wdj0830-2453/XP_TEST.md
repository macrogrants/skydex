# Hydrogen emission in Gaia's low-resolution spectra of WDJ0830-2453: the test, written before the comparison stars were looked at

Written 2026-12-18 12:50 PST, after seeing the stacked red-prism spectrum of WDJ0830-2453 and of three known cataclysmic variables
(WZ Sge, GW Lib, AM Her), and before downloading any comparison white dwarf.

What was seen: the median stack of 52 per-visit red (RP) spectra of WDJ0830-2453 has a bump at samples 14 to 17, the same samples
where WZ Sge and GW Lib show their H-alpha emission. WDJ0152-2326, of the same colour and brightness, shows none.

Statistic, fixed now: S = (mean stacked RP flux in samples 15, 16, 17) / (mean stacked RP flux in samples 20 to 35), on the per-sample
median over visits, after dropping visits whose median error is outside 0.5 to 3 times the star's median. Already measured: WDJ0830 1.39,
WDJ0152 0.93, WZ Sge 1.17, GW Lib 1.08.

Comparison sample, fixed now: from data/dr4/sample_*.parquet, white dwarf candidates with Gaia DR4 G between 20.1 and 20.9, BP-RP between
0.25 and 0.65 and probability above 0.75; 40 drawn at random with numpy seed 20261218 (after sorting by source_id). Stars whose download
fails or that have fewer than 20 usable visits are dropped, not replaced. Ten bright ones (G 16 to 17.5, same colour, same seed) give the
value of S for a line-free star of this colour.

Reading, fixed now: the bump counts as detected only if WDJ0830's S is higher than every one of the comparison stars AND at least
3 bootstrap sigma (resampling its visits) above the bright stars' median S. Otherwise the entry says Gaia's spectra show no usable line.
