import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image

R = pd.read_csv("work/muse_intragroupstars/results/summary_tiers.csv")
try:
    I = pd.read_csv("work/muse_intragroupstars/results/injections.csv")
except Exception:
    I = pd.DataFrame()

def tier_claim(t):
    sub = R[R.tier == t]
    npass = int(sub.PASS.sum())
    ab = sub[sub.is_abell.astype(str).str.lower().isin(["true", "1"])]
    ab_pass = bool(len(ab) and ab.PASS.iloc[0])
    return npass, ab_pass, bool(npass >= 2 or ab_pass)

claims = {t: tier_claim(t) for t in ["all", "blue", "mid", "red"]}
claim_any = any(v[2] for v in claims.values())
EID = ("roman-commissioning-intragroup-star-measurements" if claim_any
       else "roman-commissioning-intragroup-star-search-limits")
CT = "measurement" if claim_any else "null-result"
outdir = f"skydex/muse_intragroupstars/{EID}"
os.makedirs(outdir, exist_ok=True)
for name in ("aperture_excess", "radial_profiles", "injection_recovery"):
    p = f"work/muse_intragroupstars/figs/{name}.png"
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        for q in (82, 65, 50, 35):
            im.save(f"{outdir}/{name}.webp", "WEBP", quality=q)
            if os.path.getsize(f"{outdir}/{name}.webp") <= 145000:
                break

def fmt(x):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    return f"{x:.3g}"

def tier_lines(t, col):
    sub = R[R.tier == t]
    sel = sub[sub.PASS] if col == "frac_exc" else sub[~sub.PASS]
    if not len(sel):
        return "- (none)"
    def one(r):
        inv = "" if r.real_valid else " [COVERAGE-INVALID real centre: limit not valid, reported for provenance only]"
        return (f"- {r.name} (program {int(r.prog)}, tier {t}): excess {r.E_real:.0f} counts, "
                f"{r.z_scatter:.2f} sigma (offset scatter), {col} {fmt(getattr(r, col))}, "
                f"aperture {r.ap_lo:.0f}-{r.ap_hi:.0f} arcsec, coverage {r.cov_ap:.2f}{inv}")
    return "\n".join(one(r) for r in sel.itertuples())

pass_txt = "; ".join(f"tier {t}: {v[0]} PASS" + (" (primary passes)" if v[1] else "") +
                     (" — fractions claimed" if v[2] else " — not claimed (fewer than 2, primary does not pass)")
                     for t, v in claims.items())
inj_txt = ""
if len(I):
    g = I.groupby(["tier", "n_inj"]).recovery.median()
    inj_txt = "; ".join(f"tier {t}, N={n}: median recovery {v:.2f}" for (t, n), v in g.items())

allR = R[R.tier == "all"]
tops = "; ".join(f"{r.name} {r.z_scatter:.2f} sigma" for r in allR[allR.real_valid].sort_values("z_scatter", ascending=False).head(3).itertuples()) + " (valid real centres only)"
ab = allR[allR.is_abell.astype(str).str.lower().isin(["true", "1"])]
ab_txt = f"{ab.z_scatter.iloc[0]:.2f} sigma, f95 {ab.f95.iloc[0]:.3f}" if len(ab) else "n/a"

if claim_any:
    title = "Roman commissioning fields: resolved intragroup-star excess measurements around known clusters"
    short = "Resolved point-source counts between galaxies in 19 clusters: frozen-criteria excesses claimed per colour tier"
    claim = (f"Point-like source counts outside masked galaxy bodies around Abell 3128 and 18 known clusters "
             f"(programs 1049, 1061, 1062, 1084), measured against same-field annulus backgrounds and eight offset "
             f"controls per cluster, give a resolved intragroup-star excess passing the frozen criteria "
             f"(>3 sigma against offset scatter, at least two inner radial bins >2 sigma, at least 3 of 4 quadrants "
             f"positive, and >2 sigma above the offset mean) in: {pass_txt}. "
             f"Excess fractions (excess counts over aperture counts) are claimed only in tiers meeting the frozen "
             f"rule (>=2 passing clusters or the primary Abell 3128 passing in that tier): "
             + "; ".join(f"tier {t}: " + "; ".join(f"{r.name} {r.frac_exc:.3f}" for r in R[(R.tier==t)&(R.PASS)].itertuples())
                         for t, v in claims.items() if v[2]) +
             f". Largest all-tier significances: {tops}. Abell 3128 (all tier): {ab_txt}. "
             f"Errors are from offset-control scatter.")
else:
    title = "Roman commissioning fields: resolved intragroup-star search around known clusters and its limits"
    short = "Resolved point-source counts between galaxies in 19 clusters vs annulus/offset controls: limits by colour tier"
    claim = (f"Point-like source counts outside masked galaxy bodies around Abell 3128 and 18 known clusters "
             f"(programs 1049, 1061, 1062, 1084), measured against same-field annulus backgrounds and eight offset "
             f"controls per cluster with offset-scatter errors, show no resolved intragroup-star excess claimed "
             f"under the frozen rule (a fraction is claimed only for a tier with at least two passing clusters, or "
             f"the primary Abell 3128 passing in that tier). Pass counts by tier: {pass_txt}. "
             f"Largest all-tier significances: {tops}. Abell 3128 (all tier): {ab_txt}. "
             f"Per-cluster, per-tier 95% limits on the excess fraction of aperture point-source counts are stated "
             f"in the summary and tables. Catalogue-level clump injections give the recovery floor reported below.")

sum_rows = []
for t in ["all", "blue", "mid", "red"]:
    sub = R[R.tier == t]
    sum_rows.append(
        f"""- label: Tier {t} — passing clusters
  value: '{int(sub.PASS.sum())} of 19 passing'
  dim: 'pass needs >3 sigma vs offset scatter, >=2 inner bins >2 sigma, >=3/4 quadrants positive, >2 sigma above offset mean; fractions claimed only where >=2 pass or Abell 3128 passes in that tier'
- label: Tier {t} — excess fractions (passing, claimed only under frozen rule)
  value: '{tier_lines(t, "frac_exc")}'
  dim: excess counts over primary-aperture point-source counts (usable area only)
- label: Tier {t} — 95% limits (non-passing)
  value: '{tier_lines(t, "f95")}'
  dim: E95 = max(excess,0) + 1.64 x offset-scatter sigma, over aperture counts""")

md = f"""---
id: {EID}
name: '{title}'
short_description: '{short}'
claim: '{claim}'
claim_type: {CT}
status: candidate
kind: intragroup-star-search
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{EID}/aperture_excess.webp
    label: 'Primary-aperture excess counts (all tier) per cluster with offset-scatter errors; red rings mark frozen-criteria passes'
  - src: findings/assets/{EID}/radial_profiles.webp
    label: 'Radial excess point-source density profiles (all tier), annulus-subtracted, with offset-scatter errors'
  - src: findings/assets/{EID}/injection_recovery.webp
    label: 'Recovery of injected catalogue clumps at offset centres vs injected number, by colour tier'
  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: 240 arcsec across
  figure: null
  figure_caption: null
coords:
  ra_deg: 52.7347
  dec_deg: -52.4720
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
- Abell 3128 (ACT-CL J0330.9-5228)
summary_rows:
{chr(10).join(sum_rows)}
- label: Injection recovery
  value: '{inj_txt}'
  dim: exponential catalogue clumps (scale 60 arcsec, Abell 150) injected at valid offset centres; recovery = effective (usable, in-aperture) injected counts over total injected
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-cluster positions: SIMBAD via the wave-1 muse_clusters search, as frozen by the ICL search (PR 784).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084 (L3/L4 catalogues)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Resolved intragroup-star counts vs annulus/offset controls; fractions only where frozen criteria pass
  plot:
    mode: line
    x_label: Injected clump size (sources)
    y_label: Median recovered fraction
    y_ref: 1.0
    series:
    - label: "All-tier injections"
      color: "#257de0"
      points:
{chr(10).join(f"      - [{n}, {v:.3f}, 0.0]" for (t, n), v in (I.groupby(['tier','n_inj']).recovery.median().items() if len(I) else []) if t == 'all')}
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the cached public catalogues listed in RULES.md.'
  data_inputs: 'Wave-1 sample2/merged L4 catalogues (work/muse_clusters/cat), cached L3 morphology (work/highz/cat and work/muse_clusters/catraw/1061), ICL frozen cluster centres; all read-only reuse, locations in RULES.md.'
---

## What was measured

Resolved point-like sources BETWEEN galaxies around 19 known clusters:
Abell 3128 (program 1061, centre RA 52.7347, Dec -52.4720, z=0.060) as the
primary, plus the wave-1 matched set frozen by the intracluster-light search
(PR 784): 14 in program 1049 (COSMOS), 1 in 1062, 3 in 1084. This is distinct
from that search (diffuse light) and from the outer globular-cluster search
around nearby galaxies (PR 853, GC-box counts): here the signal is individual
catalogue point sources outside galaxy bodies. The rules were written to a
dated file before any cluster count was computed (calibration of morphology
match rates, point-cut pass fractions and colour loci only).

Sample: wave-1 deduped sample2 sources (sn158>=5, snshort>=3, 17<=m158<=26.5,
psf_flags=0), joined within 0.5 arcsec to cached F158 L3 morphology and cut to
point-like (is_extended False, fluxfrac_radius_50<=0.22 arcsec,
|sharpness|<=2, ellipticity<=0.5, nn_distance>=0.8 arcsec), then
sn158>=8, snshort>=5, 20<=m158<=26.5. Galaxy bodies are masked: every
is_extended source masks a disc of radius clamp(4*semimajor, 1.5, 12) arcsec
(catalogue semimajor in arcsec) and point sources inside any such disc are
excluded (masked-out fractions per program are in the tables; faint small
galaxies are masked only at their cores, a stated limitation bounded by the
controls). Colour tiers use C1 = m_short - m158 (F062 for 1049/1061/1062:
blue <0.7, mid 0.7-1.8, red >1.8; F106 for 1084: blue <0.25, mid 0.25-0.60,
red >0.60), edges frozen from the pre-count bright/faint point-like loci.

Counts are compared, per cluster and tier, with a same-centre annulus
background (320-450 arcsec; Abell 550-700) scaled by usable (covered and
unmasked) area from a 4-arcsec grid (covered = a merged-catalogue source
within 20 arcsec), and with eight offset control centres (360 arcsec, every
45 degrees; Abell 560). The primary aperture is 30-180 arcsec (Abell
60-360), i.e. between galaxies and outside the core. Errors are the scatter
of the valid offset excesses (at least 4 required), as in the ICL search —
field systematics, not photon noise alone; Poisson errors are tabulated
secondarily. Counts rest on L3 coadd catalogues aggregated over visits, so
no single-exposure source is claimed and the latent-image predecessor test
does not apply; diffraction spikes are not modelled (stated limitation).
Individual sources are not claimed and no pixel check is performed.

## Result per cluster and tier

Frozen pass: excess >3 sigma against offset scatter; at least two inner
bins (r_out<=180 arcsec, Abell <=360) >2 sigma; positive excess in at least
3 of 4 quadrants (at least 3 valid); excess >2 sigma above the offset mean.
Pass counts: {pass_txt}. Largest all-tier significances: {tops}.
Abell 3128 (all tier): {ab_txt}.

Passing clusters, excess fractions (claimed only in tiers meeting the frozen
>=2-or-primary rule; elsewhere a passer is a candidate excess, not a claimed
fraction):
{chr(10).join(tier_lines(t, 'frac_exc') for t in ['all','blue','mid','red'])}

Non-passing clusters, 95% excess-fraction limits within the primary aperture:
{chr(10).join(tier_lines(t, 'f95') for t in ['all','blue','mid','red'])}

Cautions stated plainly. (i) The offset scatter is large in the dense COSMOS
field (offsets can land on neighbouring structure), so several 95% limits
exceed 1 and are uninformative as fractions; the Poisson significances, which
ignore that clustering, are far larger in both directions and are NOT used
for any pass. (ii) The largest all-tier excess, [KLI2012] 123 at 2.5 sigma
(offset scatter) with five inner bins above 2 sigma and 3 of 4 quadrants
positive, fails criterion 1 (3 sigma); its density excess is broad (roughly
flat to 140 arcsec, still positive in counts to 290 arcsec), and the offset
excesses for this cluster range from -426 to +364 counts, so neighbouring
large-scale structure cannot be excluded and it is not claimed. In the tables bundle,
rows marked COVERAGE-INVALID have a real centre failing the frozen coverage
cuts (annulus or aperture coverage <0.5, or fewer than 4 valid offsets) and
their limits are provenance only.

The aperture-excess and radial-profile figures and the tables bundle give,
per cluster/tier/bin: counts, usable areas, coverage fractions, annulus
densities, offset excess lists, quadrant excesses and nearest-extended-source
distances. Clusters failing coverage or offset validity are recorded as such
in the tables (real_valid, n_valid_off) and cannot pass.

## Injections and sensitivity floor

Exponential catalogue clumps (scale 60 arcsec; Abell 150) of 20, 50 and 150
sources, magnitudes/colours resampled from each program's real primary
sample, were injected at valid offset centres and passed through the identical
usable-area/aperture counting: {inj_txt}. Recovery here measures the fraction
of an injected clump landing in usable (covered, unmasked) aperture area
(per-tier values are denominated by the total injected, so they also reflect
each tier's share of the resampled colours; the all-tier recovery, about
0.70-0.74 median, is the acceptance); it
does not test catalogue completeness or point-cut losses for real faint stars,
which make the true sensitivity to a physical intragroup stellar population
worse by the unknown faint-end point-cut completeness (stated sensitivity
limit). The offset scatter is the effective error floor. Limits are scoped to
the primary aperture and usable area only; no total-cluster stellar fraction
is inferred (cluster redshifts are not measured here, except Abell 3128
z=0.060 from the literature via wave 1).

## Known-object, index and latent checks

Cluster identities/centres are the published wave-1 SIMBAD matches (repeats,
not new objects). The Skydex index (commit 718a119b, 2026-12-13) was queried
at all 19 centres within 60 arcsec (match.py --csv): matches are the prior
BCG-envelope, arc, ICL, jellyfish and cluster-limits entries at the same
known clusters; no prior resolved intragroup-star entry exists at these
centres. Measurements rest on multi-visit L3 coadd catalogues, not a single
exposure; the predecessor-exposure latent test is not applicable.

## What was not checked

- Pixel-level verification and pixel injections (catalogue-level only; no
  individual source is claimed).
- Point-cut completeness for real faint stars (m158>24); only the bright-star
  morphology calibration was measured. The point cuts use F158 morphology
  only (no short-filter morphology cut).
- Faint/small galaxy outskirts beyond the clamp(4*semimajor,1.5,12) arcsec
  masks (leakage bounded empirically by annulus/offset controls only).
- Diffraction spikes and bright-star halos (no spike model; m158>=20 cut).
- Redshifts/physical radii for the matched clusters (angular measurement;
  the 1084 clusters' centres are wave-1 peaks within ~160 arcsec of their
  SIMBAD names — see ICL rules).
- NED/redMaPPer/SPT/ACT re-queries (known centres by construction).

## Reproduce

`run_all.sh` in the attached code bundle lists the commands in order:
calibration, sample build (morphology join, point cuts, galaxy masking),
counts vs annulus/offset controls per colour tier with radial profiles,
catalogue-clump injections, figures/tables, and this entry. Inputs are the
cached public catalogues named in RULES.md (read-only reuse); nothing is
downloaded by these scripts.
"""
with open(f"{outdir}/{EID}.md", "w") as f:
    f.write(md)
with open("work/muse_intragroupstars/results/entry_id.txt", "w") as f:
    f.write(EID)
print("wrote", EID, "claim_any", claim_any, "claims", claims)
print("short len", len(short))
