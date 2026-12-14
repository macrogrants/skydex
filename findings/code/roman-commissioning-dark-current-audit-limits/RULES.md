# muse_darkcensus frozen rules - dated 2026-12-14 (before any pixel statistic, before audit counts for target programs)

Agent: muse_darkcensus, kurn only, 1 worker, gates: wait while 1-min load >=40, never start a worker at >=48, nice -n 19 ionice -c3, thread vars =1 before numpy import.
Topic: dark-current census audit + measurement for Roman commissioning programs 1049, 1062, 1084, 1087, 1054, 1055.
No git/PRs by agent. Own folders only: code/muse_darkcensus/, work/muse_darkcensus/, skydex/muse_darkcensus/.

## Dedup (done before freezing, filename/metadata grep only)
- grep dark/dark-census/dark_current on disk (code/work/skydex): no prior muse_darkcensus folder, no dark-current census entry. Hits are: romancal dark_current_step library code in work/transients2/inj, program 1026 title CAR-174 Dark Attenuation (a single F146 imaging exposure, not a dark exposure), movers code skipping token dark, transients visit-index code noting filt=dark headers exist somewhere in the release. None is a dark-current measurement for 1049/1062/1084/1087/1054/1055.

## Stage A - audit only (metadata/headers, no pixel statistics)
Question: do dedicated dark exposures exist in the public bucket for each of 1049/1062/1084/1087/1054/1055?
Sources, in order:
1. data/index/keys.tsv (full bucket listing, grep locally on kurn, do not re-list bucket): count keys per program per level L2/L3/L4 by filename token (4th underscore field of basename: the filter/optical-element token) and by product token.
2. Header confirmation: for each distinct exposure candidate classified dark (and for a positive-control imaging exposure in each program), fetch only the small _wcs.asdf (headers only, ~51KB) and read meta: program id/title, exposure start/end/effective time, instrument optical_element, exposure type/purpose fields if present, visit. Record verbatim absence of fields that are not present. Do not download _cal.asdf in Stage A.
Operational definition (frozen): an exposure is a dedicated dark candidate iff the filename token == dark OR header optical_element (lowercased) == dark OR any header exposure-type/purpose string contains DARK. All three indicators are tabulated separately; disagreements are reported, not resolved by eye.
Positive control: the same filename parsing must find imaging exposures (token != dark) in every program; if a program has zero keys at all in keys.tsv that is a listing failure, not a dark result, and is stated.
Deliverable Stage A: per-program table (keys by level x token class, distinct dark exposures, detector-file count, exposure times range from headers).
Decision branch:
- Branch DARK-EXISTS: >=1 distinct dark exposure in >=1 target program, confirmed at header level. Proceed to Stage B for those programs only; programs with zero darks get limits rows only.
- Branch DARK-ABSENT: zero distinct dark exposures in all six programs by both filename token in keys.tsv and header check of any candidate. Then scoped-stop limits draft: tabulate audit evidence per program, state that no dark-current level/dispersion/hot-pixel scalar can be measured from dedicated darks in these programs in this release, and make NO pixel dark measurement and NO fabricated value. Planted test then applies to the audit classifier and header parser (see Stage C), not to dark pixels.
- Mixed branch handled per-program as above; never pool a dark-exists program with a dark-absent program into a single dark level.

## Stage B - pixel measurement (only if Branch DARK-EXISTS; frozen before first pixel statistic)
Sample: all L2 _cal.asdf detector files of confirmed dark exposures in dark-exists programs. Download one at a time, compute scalars, delete image after use (keep only scalars). If sample > 400 detector files, cap at the first 400 in chronological/program order and state the cap (mechanics, not a threshold change).
Units: read units/bunit and exposure time from each file header before statistics; report levels in file units per second (divide by effective_exposure_time) and also as recorded. If units differ across files, do not pool raw values.
Per detector-exposure scalars (frozen): n finite science pixels, median, MAD-based sigma (1.4826*MAD), percentiles 1/5/50/95/99/99.9, mean, std. Reference/bad pixels excluded if a separate reference array or DQ flag identifies them unambiguously in header/structure; otherwise state inclusion. Non-finite pixels excluded and counted.
Hot-pixel scalars (frozen): counts and fractions above median + k*sigma_MAD for k = 5, 10, 15, 20, 30 (headline k=15), and above median + fixed multiples of the 99th percentile excess. No threshold is tuned after seeing counts; all k tabulated.
Dark level vs exposure time: per program x detector, scatter median (per second and total) vs effective_exposure_time; linear fit total = a + b*t per detector with >=3 distinct exposure times, and pooled slope with detector offsets stated. Report slope, intercept, correlation, n. No claim of proportionality if intercept is inconsistent with zero within stated errors.
Repeatability control: split dark exposures of same detector+exptime into halves; median-level difference vs MAD-sigma/sqrt(Npix) scaling stated. Pixel-shuffle control for hot counts: randomly permuting pixel values within a frame does not change order statistics, so the control instead is: hot-pixel positions must repeat across independent dark exposures of the same detector at above-chance rate - overlap of top-15sigma sets vs hypergeometric expectation from set sizes and pixel count. Report observed/expected.
Persistence/latent caveat: darks taken after bright imaging may carry latents; previous-exposure context from audit headers (time gaps) is tabulated, and first dark after a slew is flagged, not silently dropped.

## Stage C - planted recovery (frozen, in sigma units, applied to whichever branch runs)
- If Stage B runs: take 3 real dark frames (one per dark-exists program if available, else first 3), copy the science array, plant (a) a constant offset of +3*sigma_MAD to a random 200x200 block, (b) 500 single hot pixels at +20*sigma_MAD at random positions, (c) 200 hot pixels at +8*sigma_MAD. Run identical scalar code. Pass criteria frozen: block median recovered within 20 percent of planted offset; +20sigma planted pixels recovered (above 15sigma gate) fraction >=0.90; +8sigma fraction above 15sigma gate reported but not gated (expected low), fraction above 5sigma reported.
- If Branch DARK-ABSENT: plant synthetic exposure records (filename tokens + fake header dicts) - 20 imaging, 20 dark-token, 5 header-only-dark, 5 conflicting - through the audit classifier. Pass: dark/imaging classification accuracy 100 percent on non-conflicting planted records, conflicts flagged not silently classified. Also plant one fake keys.tsv line set and re-run counting code path.
Planted-bad-file staging test (separate, staging script): plant a file containing a leftover local path into scratch staging copies; stage script must exit non-zero; then remove and restage clean. Report both outcomes.

## Stage D - entry
Scoped-stop/limits or measurement entry in skydex/muse_darkcensus/ with claim:, reproduce: naming every staged file, images.figure, exact house credit (see generator), staging <=95 files <4MB <=500KB/file <=150KB/image, offline validator exit 0, figures viewed by agent. No candidate/object claim is made from darks; this is a detector-calibration measurement/limits entry.
Amendments: dated, state what had been seen. Threshold changes after unblinding pixel counts are forbidden; descriptive extra percentiles are allowed if labelled exploratory.
