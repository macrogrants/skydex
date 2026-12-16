# Could these pairs ever have met slowly?

**Directed by @mnida. OpenAI Codex identified the discrepancy and performed the analysis.** The first public catalog and selection belong to [Yan, Miller, Zhao, Guo & Li (2026)](https://doi.org/10.3847/1538-4365/ae8a45). This audit addresses the dynamical interpretation of a published selection. It assigns no birthplace, membership probability or high-speed ejection.

## Reproduce offline

Use Python 3.12 and an isolated environment. From this directory run

    python -m pip install -r requirements.txt
    python replay.py --out replay
    python replay.py --full --out full

The first replay recomputes the mathematical test on all 476 rows, cross-checks two potentials, integrates 154 example orbits, makes substitutions and regenerates the figure. The full replay adds the statistical and orbital checks, reconstructs catalog.csv and compares it with the supplied version. Allow several minutes for the full run. For a minimal check with only NumPy, pandas, Astropy and SciPy, run **python conservation.py**. This writes reconstructed.csv. All analysis inputs are included. Optional network access is confined to memberfetch.py and rebuilding the public data inputs. Use 64-bit integers or strings for Gaia identifiers. Spreadsheet conversions to floating point can corrupt them.

## Scope and decisions

The population is exactly Table 2 in its published order. It has 476 pairs, 462 distinct Gaia IDs and 175 distinct hosts. The 109 rows with label 2 represent 105 stars whose single-star ages were judged compatible. Hosts can repeat and a star can have multiple proposed hosts. We retain the 24 unlabeled rows and five tabulated selection fractions 0.296 or 0.298 close to the stated 0.30 cutoff. Rounding could explain the latter. We do not claim a threshold error. The paper reports an estimated 87.6 ± 4.3% contamination in the broad selection and explicitly proposes follow-up. We cannot transfer that estimate to the age-selected subset.

This is an exploratory reanalysis. The initial linear and curved screens preceded protocol.md. That document set the fixed-velocity extension, error and control checks. The 24-pair calculation preceded bound-plan.md, which recorded the combined test before computing its count. The later members-plan.md followed the nominal results. The local times and plan hashes are provided for transparency. They have no external timestamp authority. The focus on row 365, individual object interpretations, variations of the thresholds and extra diagnostic comparisons followed inspection of results.

## Inputs and units

- Download the machine-readable [Table 1](https://content.cld.iop.org/journals/0067-0049/286/1/5/revision1/apjsae8a45t1_mrt.txt) as yan1 and [Table 2](https://content.cld.iop.org/journals/0067-0049/286/1/5/revision1/apjsae8a45t2_mrt.txt) as yan2. Use the ages from Table 1. Table 2 bytes 37–41 explicitly refer to speed at closest approach. The published procedure uses constant relative velocity. The present and encounter speeds are equal in that approximation.
- Retrieve [Hunt & Reffert (2024)](https://doi.org/10.26093/cds/vizier.36860042) via [VizieR](https://vizier.cfa.harvard.edu/viz-bin/asu-tsv?-source=J/A%2BA/686/A42/clusters&-out.all&-out.max=unlimited) and gzip the TSV as hr24.tsv.gz. Join the stripped Name field exactly. Use RA_ICRS, DE_ICRS, Plx, pmRA, pmDE, RV and their catalog standard errors for the last four quantities. The separate distance check uses dist50. The centers are catalog density peaks.
- Use [ESA Gaia Archive TAP](https://gea.esac.esa.int/tap-server/tap/sync) with a VOTable named list containing one 64-bit column id of the unique Table 2 GaiaDR3 values. Run dr3.sql and dr4.sql, saving CSV as yan3.csv and yan4.csv. The data come from ESA's Gaia mission, processed by the Gaia Data Processing and Analysis Consortium (DPAC), with funding from participating national institutions, in particular those in the Gaia Multilateral Agreement. See the [Gaia acknowledgements](https://www.cosmos.esa.int/web/gaia/credits). This analysis also used the CDS VizieR and SIMBAD services. Yan et al. tables are adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Put these five files in a folder named raw and run **python extract.py raw rebuilt**. The script reconstructs inputs.csv and alternate.csv and compares every selected column. raw.sha256 covers the original downloads. Archive timestamps, row order and compression can change raw hashes.
- In inputs.csv, row is the one-based data row. Host quantities use prefixes c and ec for value and error. pe and pn mean east and north proper motion. Angles are ICRS degrees, east includes cos δ, parallaxes are mas and proper motions mas/yr. Use inverse parallaxes for nominal distances. Radial velocities are heliocentric in km/s, positive away from the Sun. Times are Myr and separations pc. tesc is the published signed time. pesc is the fraction of 500 trials passing the paper's screen.

## Reconstruct the straight-line fit

Let n be the star's unit sightline. Let r and w be its heliocentric Cartesian position and velocity relative to the moving cluster when its own radial velocity is zero. Project into the plane perpendicular to n to obtain x and y. For positive lookback time, minimize |r − (w + s n)τ| over τ and stellar radial velocity s. The solution is

    τ = (x · y) / |y|²
    s = (r · n)/τ − w · n
    t = τ / 1.022712165

All 476 rows have positive t inside their cluster age and satisfy both original thresholds. Median absolute differences from Table 2 are 0.000226 pc, 0.000263 km/s and 0.00118 Myr, with maxima 0.000500 pc, 0.000499 km/s and 0.00662 Myr rounded upward. The s values are our reconstructions. No white dwarf spectroscopic velocity enters the exclusion.

## A necessary condition for every stellar radial velocity

Take the cluster and star as test particles in the same smooth, time-independent, axisymmetric potential Φ. Use specific energy E and specific angular momentum about the Galactic axis L. Both are constants of motion. See [Bovy, Dynamics and Astrophysics of Galaxies, chapter 9](https://galaxiesbook.org/chapters/II-03.-Orbits-in-Disks.html). Let D = 15 pc and U = 5 km/s. The test is deliberately generous. At any time, even beyond the cluster age, could both separation ≤ D and relative speed ≤ U hold?

### 1. Bound the cluster's path

The potential is minimized at z = 0 for each cylindrical radius R and increases with R on the plane in both models. At a possible radius,

    Φ(R,0) + Lc²/(2R²) ≤ Ec.

Find two forbidden cylinders l and h bracketing the observed radius by expanding outward and inward, then bisecting. Move each one pc farther into the forbidden region and verify the strict reverse inequality. A continuous trajectory cannot cross either wall. This gives a speed ceiling V = √[2(Ec − Φ(l,0))]. On any putative encounter segment, R ≥ l − D. Let η be a ceiling on |∇Φ| there. Then |ΔΦ| ≤ Dη by integration along the segment.

For MWPotential2014 sum the following upper bounds in natural units with r = (l − D)/R₀. For the bulge use total normalized mass divided by r². For the Miyamoto–Nagai disk use amplitude divided by r²+(a+b)². The vertical force numerator is bounded by replacing |z|/√(z²+b²) by one. The NFW acceleration decreases with radius, so evaluate it at r. This follows from log(1+y) − y/(1+y) ≥ y²/[2(1+y)²] for y ≥ 0. In the flattened logarithmic potential the bound is 1.0016/(q r), since q ≤ 1. Convert accelerations with V₀²/R₀.

### 2. Restrict the unknown stellar radial velocity

Write x,v for cluster position and velocity, δx,δv for star minus cluster at the encounter. The cross product expansion gives

    |ΔL| ≤ J = (h + D) U + D V.

In the present Galactocentric frame the stellar velocity is w₀ + s n, with n rotated to that frame. Therefore ΔL = d + α s is affine in s. The two endpoints defined by ±J give a finite interval I for every row here. No prior on s is needed. Energy alone gives |ΔE| ≤ UV + U²/2 + Dη. The minimum of ΔE on the full real line already excludes 19 common pairs. Restricting the quadratic energy range to I excludes 24 common pairs.

### 3. Use the same velocity in both invariants

For any constant Ω, Q = E − ΩL is also conserved. Let k be the unit vector along z. Expand at the proposed encounter.

    ΔQ = (v − Ω k × x) · δv + |δv|²/2 + ΔΦ − Ω [δx × (v + δv)]z
    |ΔQ| ≤ BΩ = U W + U²/2 + D [η + |Ω|(V + U)]

Here W² is the larger endpoint value on [l,h] of

    F(R) = 2[Ec − Φ(R,0)] − 2 Ω Lc + Ω² R².

This bounds the square of the speed in the rotating frame. The midplane potential is concave in R². For a decreasing spherical density its derivative GM(<R)/(2R³) is nonincreasing. For the midplane disk and the logarithmic model, concavity follows directly from −1/√(R²+C) and log(R²+C). Thus F is convex in R², and its maximum is at an endpoint. Test Ω = 0 and one fixed value per cluster chosen to equalize F at the walls,

    Ω = sign(Lc) √{ 2[Φ(h,0) − Φ(l,0)] / (h² − l²) }.

The present ΔQ(s) is a convex quadratic with leading coefficient 1/2. Its minimum on I is at the vertex clipped to I. Its maximum is at an endpoint. For each Ω compute

    gap = max( min_I ΔQ − BΩ, −max_I ΔQ − BΩ ).

The margin is the larger gap over the two Ω values. Exclude only for margin > 0.00001 (km/s)². This is a sufficient contradiction, evaluated in double precision, without a stellar velocity grid or a finite time horizon. Failure to exclude is inconclusive. The two model margins need not arise from the same Ω. Across the 63 common exclusions the smallest positive margins are 29.14 and 4.97 (km/s)². There may be additional forbidden pairs.

### 4. Parameters and an example

Use Astropy Galactocentric axes, cylindrical Solar radius 8.178 kpc, height 20.8 pc and Solar velocity (11.1, 244.24, 7.25) km/s. Scale galpy 1.12.2 MWPotential2014 by R₀ = 8.178 kpc and V₀ = 232 km/s. Use the same scale for LogarithmicHaloPotential(q=0.9, core=0.04, normalize=1). The latter is a stress test. The two models share assumptions and errors. Potential zero points cancel. The default galpy x axis differs in sign from Astropy's, so the signs of L and Ω reverse together.

For row 365, the nominal MW model requires s between −105.27 and −61.82 km/s from angular momentum. The rotating combination alone requires −40.25 to +28.81 km/s. The ranges are disjoint by 21.57 km/s. On the first interval ΔQ is at least 1,308.54 (km/s)² against an allowed magnitude of at most 331.20. The inferred linear value is −24.26 km/s. Table 2 lists 0.374 pc and 4.501 km/s at 231.740 Myr lookback. Its 1.000 is the frequency of passing the original selection, never a 100% probability of origin.

For row 105, WD 1547+057 and HSC 2720, even the smallest MW energy difference over all s is 5,963.79 (km/s)², above the 1,399.56 limit. The logarithmic values are 5,907.48 and 1,352.89. The cluster radial velocity is poorly known at −11.02 ± 11.31 km/s. This example is weaker observationally than row 365.

## Checks and sensitivity

### Static model calculations

| Common exclusions at the same inputs | All pairs | Age-compatible |
|---|---:|---:|
| Energy alone | 19 | 6 |
| Energy restricted by angular momentum | 24 | 8 |
| Including the combined invariant | 63 | 16 |

MWPotential2014 excludes 65 rows and the logarithmic potential 70. Their intersection includes 61 distinct white dwarfs and 57 hosts. The 16 age-compatible rows involve 15 distinct stars. The other 413 rows cannot be counted as confirmations. Even modest asymmetries, changes in the potential, star–cluster forces, interactions with other bodies or molecular clouds, and changes to the observational inputs can matter.

**Numerical checks.** The implemented potentials agree with galpy up to an additive constant to within 4 × 10⁻¹⁵ in dimensionless units at 4,000 random positions per model. The force ceilings cover all sampled accelerations. A separately implemented Cartesian RK4 velocity search supplied witnesses.csv, containing example current stellar velocities and lookback times. Its grid used ±100 km/s about the minimum present relative speed, spacing 0.25 km/s with local refinement. The archive includes these as test fixtures. checks.py separately verifies the encounters directly with galpy, with 0.0625 Myr sampling. It accepts 58 MW and 96 logarithmic examples, including 54 shared rows, possibly at different stellar velocities. Zero model-specific examples violate the corresponding necessary bound. The finite search contributes no exclusions.

**Substitutions.** Each nominal test below replaces the stated input and leaves all others fixed. DR4 uses the same 64-bit ID and requires agreement to 0.5 arcsec after propagating DR3 proper motions by 1.5 yr. This is a small epoch approximation, with no correction for perspective acceleration. For the sensitivity calculation DR4 coordinates are used as supplied. Seven pairs lack usable matches. The releases overlap observationally.

| Variation | Pairs tested | Excluded in both | Of original 63 retained |
|---|---:|---:|---:|
| HR24 dist50 for clusters | 476 | 62 | 62 |
| DR4 stellar astrometry, raw | 469 | 65 | 63 |
| Subtract tentative_parallax_bias from DR4 | 469 | 64 | 63 |
| Same correction with dist50 for clusters | 469 | 62 | 61 |
| Corrected DR4, reliable, unblended, RUWE below 1.4 | 464 | 64 | 63 |
| R₀ = 8.0 kpc, V₀ = 220 km/s | 476 | 61 | 61 |
| R₀ = 8.3 kpc, V₀ = 245 km/s | 476 | 68 | 63 |
| Allow 20 pc and 7 km/s | 476 | 35 | 35 |
| Allow 30 pc and 10 km/s | 476 | 14 | 14 |

**Measurement noise.** Seed 8114216. Use Gaussian DR3 stellar parallax and proper-motion errors including all three correlations. Independently vary the cluster parallax, proper motions and systemic radial velocity using reported standard errors. Repeated stars and clusters share draws. Keep directions and ages fixed. No draw had nonpositive parallax. Across 1,024 realizations the median common exclusion count is 63 and the central 95% range is 59–67. Of the original 63, 51 recur in at least 95% of draws and 45 in at least 99%, including 13 of the 16 age-compatible rows. These are descriptive stability fractions conditional on selected rows and the working noise model. They omit cluster correlations, membership mistakes, parallax systematics, orbital perturbations and binary motion. They are neither calibrated significance levels nor posterior probabilities.

Repeating the straight-line screen on these perturbed inputs reselects only 193,681 of 487,424 pair-draws. Of those reselected, 15,035 also fail both conservation tests. Row 365 passes all 1,024 linear trials varying only stellar astrometry. Varying the cluster too leaves 263 linear passes, yet all 1,024 violate both dynamical bounds. Row 105 gives 326 stellar-only linear passes, 16 with cluster errors added and 1,019 dynamical exclusions. Our trial design is explicit and need not be identical to the authors' unpublished implementation.

### Direct orbit checks

Use galpy DOP853 with the inferred present stellar velocity. Sample at 0.5 Myr intervals and restrict segments to the cluster age. Interpolate the relative position and velocity vectors, solve the subinterval of each segment with speed below 5 km/s, then minimize distance within that subinterval. Count a pass at any simultaneous slow approach inside 15 pc. This is slightly more permissive than requiring slow motion at the global distance minimum.

| Potential | Within 15 pc | Also slow at minimum | Any simultaneous pass | Of these, label 2 |
|---|---:|---:|---:|---:|
| MWPotential2014 | 47 | 33 | 35 | 6 |
| Flattened logarithmic | 73 | 61 | 61 | 9 |
| McMillan 2017, own galpy scaling | 51 | 37 | 39 | 6 |

The first two models share 34 simultaneous passes including six with label 2. Quartering the sampling interval preserves every pass flag for those models. Looking forward instead yields two common passes, neither with label 2. The catalog was selected for past approaches. This time reversal cannot establish significance. A fixed-velocity miss does not exclude an association at another radial velocity. McMillan 2017 is a direct orbit comparison only.

In a separate 128-draw run, 24,272 of 60,928 perturbed pairs survive the linear screen. A median of 190.5 rows per draw are reselected. Median simultaneous pass counts are 23, 37.5 and 22 in MW, logarithmic and both. No contradiction is found between any of the 2,900 MW or 4,773 logarithmic numerical passes and its own conservation test on identical inputs. The 128 and 1,024 runs share a seed, with differently sized random arrays. They do not represent independent replication.

**Synthetic checks.** Seed 31122026. In MWPotential2014, integrate the actual cluster centers back, launch eight coincident stars per eligible cluster per epoch with isotropic speeds uniform on 1–4.9 km/s, evolve forward and hide the radial velocities. The known velocities reverse to all 6,824 encounters, with zero false exclusions by the MW inequality. Straight-line inference alone recovers 1,396 of 1,400 at 10 Myr and only 6 of 544 at 350 Myr. A matched control rotates the present relative velocity at fixed speed and location. Of 6,824 rotations, 697 have an actual slow passage at the rotated velocity, and the bound rejects 344, none among those 697. Many rotations can still approach. This demonstrates a conservative filter with limited power, and supplies no empirical contamination rate.

### Re-estimating cluster motion

For the 16 flagged age-compatible rows only, memberfetch.py obtains Hunt & Reffert members and matches the DR4 archive on ID and propagated position. The query returned 1,984 of 2,009 member IDs. members.csv contains 1,644 sources after the documented cuts at membership probability at least 0.6, with 652 usable radial velocities. Run **python memberfetch.py query** to rebuild that optional input online. See members-plan.md for all cuts, including the primary threshold of 0.8 and velocity quality filters.

clusters.py takes componentwise medians using bias-subtracted DR4 parallaxes. It resamples the astrometric rows and velocity subset separately 2,000 times for each eligible cluster and threshold, with a common resample for repeated hosts. The DR4 white dwarf inputs are held fixed. Thirteen of fourteen eligible rows remain excluded at the revised centers at either threshold. HSC 455 no longer does. HSC 2720 and UPK 23 have only two and one usable velocity, respectively, so both lack a comparison. For Theia 3740, 46 members and 16 velocities yield a median +36.56 km/s versus HR24 +36.30 ± 1.89 km/s. Row 365 remains excluded in 2,000 of 2,000 bootstrap samples. This exploratory update inherits the published membership selection.

### Optional rotating-bar test

The analytic result cannot be applied directly to a rotating, asymmetric Milky Way. Run **python bar.py clusters.csv bar-replay.csv** for a separate finite test of the lead case. In addition to an axisymmetric control, add a fully grown galpy [DehnenBarPotential](https://docs.galpy.org/en/stable/reference/potentialdehnenbar.html) to MWPotential2014. Use a 4.5 kpc bar, 25° angle at present, 1% radial force perturbation on its major axis at R₀, and three pattern speeds of 35, 40 and 45 km/s/kpc. For each pattern and each of the two input sets, integrate 722 current stellar velocities from −180 to +180 km/s in steps of 0.5 plus the nominal linear prediction. Follow each for the cluster's 692 Myr age, sampling every 0.25 Myr.

No sampled joint passage occurred. Across the six rotating cases the closest sampled slow separations range from 819.8 to 869.6 pc. bar.csv also reports the minimum regardless of speed. Neither a velocity grid nor a few illustrative bars can exclude every possible real trajectory. This additional check followed inspection of the science results. The local plan is bar-plan.md.

### Reading the output

- catalog.csv has one row per published pair. **excluded_both** is the nominal common test. Model margins are in (km/s)². Fixed passes use only the inferred linear_rv. Counts n_excluded_1024 and n_linear_1024 refer to the respective tests. n_both_1024 counts simultaneous linear selection and dynamical exclusion. DR4 flags are blank if the check was unavailable or outside the restricted subset. boot_excluded counts out of 2,000.
- limits.csv gives l, h, V, η, energy and angular momentum caps, the energy-minimizing s, smallest ΔE, angular momentum interval, margins, Ω, W and BΩ in pc and km/s units. Multiply or divide units according to each expression above. In particular angular momentum is in pc km/s and Ω is in km/s/pc.
- nominal.csv and m17.csv give distances d, lookback times t and speeds v at minimum, with dslow and tslow for the joint evaluation. Infinity for dslow means no sampled interval with admissible speed. errors_1024.csv gives row-wise counts and marginal first percentiles. counts_128.csv gives draw-wise totals, including joint as a count of exclusions in both models and overlap as a count of numerical passes. Extra raw trial tables are generated locally by the full replay.

## Literature and priority

The limits follow established mechanics. Earlier examples of related traceback techniques include [Heyl et al.](https://arxiv.org/abs/2110.04296) and [Miller et al.](https://arxiv.org/abs/2310.03204). We checked Skydex listings, title and citation records, arXiv, Zenodo, SIMBAD and VizieR on 16 December 2026. The white dwarfs and proposed associations were known. We found no prior report of this particular 476-pair comparison. This is not a claim of priority. OpenAlex's DOI record was available but supplementary text searches were rate-limited. New work can lag the indexes.

The lead is [UCAC4 324-077146](https://simbad.harvard.edu/simbad/sim-id?Ident=Gaia+DR3+6238670310767125760), also APASS J152827.83−251503.0 and TIC 185053274. [Sahu et al., Table A1](https://arxiv.org/html/2410.10358v1#A1.T5) list −29.30 ± 1.79 km/s for interstellar silicon and −25.58 ± 0.50 km/s for a local gas model. Neither measures the star. A useful observation would be repeated high-resolution photospheric spectroscopy with an independently constrained gravitational redshift. It can test the linear velocity and possible binary motion. Only changed inputs or changed dynamics can overcome an all-velocity exclusion.
