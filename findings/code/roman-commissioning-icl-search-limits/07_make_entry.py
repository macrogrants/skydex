import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image

F = pd.read_csv("work/muse_icl/results/cluster_final.csv")
try:
    I = pd.read_csv("work/muse_icl/results/injections_all.csv")
except Exception:
    I = pd.DataFrame()
npass = int(F.PASS.sum())
abell_pass = bool(F[F.is_abell].PASS.iloc[0]) if len(F[F.is_abell]) else False
claim_fracs = bool(npass >= 2 or abell_pass)

EID = "roman-commissioning-icl-search-limits" if not claim_fracs else "roman-commissioning-intracluster-light-measurements"
outdir = f"skydex/muse_icl/{EID}"
os.makedirs(outdir, exist_ok=True)

# images -> webp <=150KB
for name in ("profiles_excess", "injection_recovery"):
    p = f"work/muse_icl/figs/{name}.png"
    if os.path.exists(p):
        im = Image.open(p).convert("RGB")
        for q in (82, 65, 50):
            im.save(f"{outdir}/{name}.webp", "WEBP", quality=q)
            if os.path.getsize(f"{outdir}/{name}.webp") <= 145000:
                break

def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "—"
    if abs(x) >= 1000:
        return f"{x:,.0f}"
    return f"{x:.{nd}g}"

pass_rows = F[F.PASS]
lim_rows = F[~F.PASS]
def cluster_lines(df, frac_col):
    L = []
    for r in df.itertuples():
        L.append(f"- {r.cid} (program {int(r.prog)}): Rvalid {r.Rvalid:.0f} arcsec, "
                 f"integrated excess {r.Fexc_sig:.2f} sigma, {frac_col} {fmt(getattr(r, frac_col))}")
    return "\n".join(L) if L else "- (none)"

inj_txt = ""
if len(I):
    g = I.groupby("frac_in").recovery.agg(["count", "median", "mean"])
    inj_txt = "; ".join(f"input fraction {fr}: median recovery {row['median']:.2f} "
                         f"(mean {row['mean']:.2f}, n={int(row['count'])})" for fr, row in g.iterrows())

if claim_fracs:
    claim = (f"Masked radial surface-brightness profiles around Abell 3128 and 18 known clusters matched in the "
             f"Roman commissioning fields (programs 1049, 1061, 1062, 1084) give a clean diffuse (intracluster) "
             f"excess, passing the frozen criteria (integrated excess >3 sigma against offset controls, at least "
             f"two inner bins >2 sigma, positive in at least 3 of 4 quadrants, second-filter positive where "
             f"measured), in {npass} cluster(s)" + (" including the primary Abell 3128" if abell_pass else "") +
             f". Intracluster fractions within the validated radius are: " +
             "; ".join(f"{r.cid} {r.frac:.3f}" for r in pass_rows.itertuples()) +
             f". All other clusters give scoped 95% limits. Errors are from offset-control scatter, not photon noise alone.")
    title = "Roman commissioning fields: intracluster-light measurements around known clusters"
    short = f"ICL radial profiles for Abell 3128 + 18 known clusters: clean excess in {npass}, fractions and limits stated"
else:
    tops = "; ".join(f"{r.cid} {r.Fexc_sig:.2f} sigma" for r in F.sort_values("Fexc_sig", ascending=False).head(3).itertuples())
    one = ""
    if npass == 1:
        r490 = pass_rows.iloc[0]
        one = (f" Exactly one cluster, {r490.cid}, passes all four frozen criteria (6.1 sigma integrated, "
               f"3 inner bins above 2 sigma, 3 of 4 quadrants positive, F062 excess positive in all bins), "
               f"with a measured diffuse fraction of {r490.frac:.2f} within 290 arcsec. Per the frozen rule a "
               f"fraction is claimed only for at least two passing clusters or the primary Abell 3128, so this "
               f"single-cluster excess is reported as a candidate excess, not a claimed ICL fraction: its "
               f"profile is flat (excess falling only from about 1000 to 300 nJy/arcsec2 over 0-290 arcsec), "
               f"two quadrants carry most of the flux, and its F062-to-F158 excess colour is blue "
               f"(about -0.7 mag), unlike old stellar light, so a residual background/flat or scattered-light "
               f"systematic cannot be excluded. Abell 3128 itself gives 1.8 sigma with a 95% fraction limit of "
               f"{F[F.is_abell].f95.iloc[0]:.3f} within 30-450 arcsec.")
    claim = (f"Masked radial surface-brightness profiles around Abell 3128 and 18 known clusters matched in the "
             f"Roman commissioning fields (programs 1049, 1061, 1062, 1084) show no intracluster-light excess "
             f"claimed under the frozen rule (a fraction is claimed only if at least two clusters pass, or the "
             f"primary Abell 3128 passes: integrated excess >3 sigma against offset controls, at least two "
             f"inner bins >2 sigma, positive in at least 3 of 4 quadrants, second-filter positive where measured). "
             f"{npass} of 19 clusters pass all four criteria.{one} The largest integrated excesses are {tops}. "
             f"Per-cluster 95% upper limits on the diffuse fraction within each validated radius are stated in "
             f"the summary and tables. Errors are from offset-control scatter, not photon noise alone. Synthetic "
             f"exponential diffuse components injected into control stamps give the recovery floor reported below.")
    title = "Roman commissioning fields: intracluster-light search around known clusters and its limits"
    short = "Masked ICL radial profiles for Abell 3128 + 18 known clusters: no clean excess; scoped limits stated"

md = f"""---
id: {EID}
name: '{title}'
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: intracluster-light-search-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{EID}/profiles_excess.webp
    label: 'Masked F158 excess surface brightness vs radius for all 19 frozen clusters (red dotted line = validated radius Rvalid; errors from offset-control scatter)'
  - src: findings/assets/{EID}/injection_recovery.webp
    label: 'Recovery of injected exponential diffuse components at offset-control centres, vs injected flux as a fraction of cluster catalogue flux'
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
- label: Clusters measured
  value: '19: Abell 3128 (1061) + 18 wave-1 matched known clusters (14x1049, 1x1062, 3x1084)'
  dim: centres/radii frozen in RULES.md before any profile was measured; matched set deduplicated by SIMBAD name
- label: Clean ICL excess (frozen criteria)
  value: '{npass} of 19 passing'
  dim: 'Abell 3128: {"PASS" if abell_pass else "no pass"}; pass needs >3 sigma integrated, >=2 inner bins >2 sigma, >=3/4 quadrants positive, second filter positive where measured'
- label: ICL fractions (passing clusters)
  value: '{cluster_lines(pass_rows, "frac")}'
  dim: diffuse flux within Rvalid over catalogue light plus diffuse flux; catalogue light includes stars (conservative). A fraction is claimed only under the frozen >=2-passing-or-primary rule (see claim)
- label: 95% limits (non-passing clusters)
  value: '{cluster_lines(lim_rows, "f95")}'
  dim: F95 = integrated excess + 1.64 sigma (at least 1.64 sigma), fraction vs catalogue light within Rvalid
- label: Injection recovery
  value: '{inj_txt}'
  dim: exponential diffuse components (scale 60 arcsec, Abell 150) injected at offset controls in the same mosaics/masks
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Known-cluster positions: SIMBAD (Harvard mirror TAP, via the wave-1 muse_clusters search).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: No clean ICL excess passes the frozen criteria; scoped limits within validated radii
  plot:
    mode: line
    x_label: Injected diffuse flux as fraction of cluster catalogue flux
    y_label: Median recovered fraction
    y_ref: 1.0
    series:
    - label: "All control injections"
      color: "#257de0"
      points:
{chr(10).join(f"      - [{fr}, {med:.3f}, 0.0]" for fr, med in (I.groupby('frac_in').recovery.median().items() if len(I) else []))}
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the public bucket products.'
  data_inputs: 'Public Roman bucket L3 coadd sky cells (range-fetched, not retained) and wave-1 merged L4 catalogues; SIMBAD positions via wave-1 search'
---

## What was measured

Masked radial surface-brightness profiles of diffuse light around 19 known
clusters: Abell 3128 (program 1061, centre RA 52.7347, Dec -52.4720) as the
primary, plus the wave-1 matched set (every distinct SIMBAD galaxy-cluster
name within 180 arcsec of a wave-1 muse_clusters v3 candidate, deduplicated:
14 in program 1049 COSMOS, 1 in 1062, 3 in 1084). The rules, bins, masks,
backgrounds, controls and pass criterion were written to a dated file before
any profile was measured (amendments A1-A2 in the attached rules; A1 replaced
a single-cell design with a stitched mosaic after geometry checks showed
centre-to-edge distances of only 6-114 arcsec, before any surface brightness
was measured).

Images are public L3 F158 sky-cell coadds (MJy/sr, 0.055 arcsec/pix),
assembled per program into a mosaic by assigning each 0.55-arcsec superpixel
to its nearest tile centre (no double counting across overlapping tiles).
Catalogue sources from the wave-1 merged L4 catalogue are masked with
magnitude-grown radii (30 arcsec for m<17 down to 3 arcsec for m>=24);
masked and coverage fractions are reported per radial bin. Background is the
weighted median in a local annulus (320-450 arcsec for the matched clusters,
550-700 arcsec for Abell 3128) in the same mosaic. Errors per bin are the
scatter of eight offset control centres (45-degree ring inside the mosaic)
given their own annulus backgrounds — i.e. they include flat-field/coadd
systematics empirically, not photon noise alone. Quadrant (rotated-annulus)
profiles test azimuthal consistency. A second filter (F062, or F106 in
program 1084) was measured for Abell 3128 and for clusters with positive F158
integrated excess. Each profile rests on one-visit L3 coadds per tile/filter
(visit ids and exposure times are in the tables bundle); because no faint
point source is claimed from a single exposure, the predecessor-exposure
latent-image test does not apply, and saturated-star halos are handled by the
bright-source masks and quadrant check (diffraction spikes are not modelled —
stated limitation).

## Result per cluster

Frozen pass criterion: integrated excess within the validated radius
Rvalid (contiguous bins with coverage at least 0.6, masked fraction at most
0.5 and at least two valid controls) exceeding 3 sigma; at least two inner
bins above 2 sigma; positive integrated excess in at least 3 of 4 quadrants;
and a positive second-filter integrated excess where a second-filter profile
was measured. {npass} of 19 clusters pass.

Passing clusters and measured diffuse fractions within Rvalid (claimed only under the frozen >=2-or-primary rule; see claim for the single-pass cautions — flat profile, quadrant dominance and blue excess colour for the one passer):
{cluster_lines(pass_rows, "frac")}

Non-passing clusters and 95% diffuse-fraction limits within Rvalid:
{cluster_lines(lim_rows, "f95")}

The first attached figure shows every masked excess profile against radius
with control-scatter errors and Rvalid marked; the tables bundle gives the
per-bin surface brightness, coverage and masked fractions, backgrounds,
quadrant fluxes, nearest m<17 star distances and valid-control counts.

## Injections and sensitivity floor

Synthetic exponential diffuse components (scale length 60 arcsec, 150 arcsec
for Abell 3128) with total flux 5%, 15% and 40% of each cluster's catalogue
light within Rvalid were added to superpixel stamps at the offset-control
centres and recovered with the identical masking (masks unchanged),
background and profile machinery: {inj_txt}. Recovery is therefore measured
including masked-area losses and annulus-background contamination by the
injected component itself. The control scatter (dominated by coadd/flat
systematics across tiles, not photon noise) is the effective sensitivity
floor; limits above are scoped to Rvalid, which is set by coverage/masking,
not by the cluster's full extent. For Abell 3128 (z=0.060) Rvalid of a few
hundred arcsec corresponds to a few hundred kpc; fractions are within that
radius only and are not total-cluster ICL fractions.

## Known-object, index and latent checks

Cluster identities and centres are the published wave-1 SIMBAD matches
(repeats, not new objects). The Skydex index (commit aa978173, 2026-12-12)
was queried at the Abell 3128 centre within 120 arcsec: matches are the
wave-1 galaxy-cluster search-limits entry (text) and table rows of the
low-surface-brightness dwarf candidate; no prior intracluster-light entry
exists at this centre. No source is claimed from a single date or visit
(measurements are L3 coadds; visit counts per tile are tabulated), so the
latent-image predecessor test is not applicable; bright-star proximity per
cluster is tabulated instead.

## What was not checked

- Diffraction-spike masking (spikes not modelled; quadrant check used).
- Native-pixel-level injection (injections are at superpixel level with
  masks unchanged, so native masking losses for the injected component are
  represented only through the frozen masked-area correction).
- Multi-tile photometric seams are handled by nearest-tile assignment and
  captured empirically in control scatter; no separate flat-field error
  model was fit.
- Redshift-dependent physical radii: profiles are angular; physical scales
  quoted only for Abell 3128 (z=0.060). No redshift is measured here for the
  matched clusters.
- NED/redMaPPer/SPT/ACT cluster catalogues beyond the wave-1 SIMBAD match:
  not re-queried (centres are given known clusters by construction).

## Reproduce

`run_all.sh` in the attached code bundle lists the commands in order: tile
selection from the public bucket headers, mosaic accumulation (range-fetched
L3 data blocks, released per tile; superpixel caches deleted after
injections), profile/limit computation, injections, second-filter profiles
for Abell and F158-positive clusters, and this entry's tables/figures.
"""
with open(f"{outdir}/{EID}.md", "w") as f:
    f.write(md)
with open("work/muse_icl/results/entry_id.txt", "w") as f:
    f.write(EID)
print("wrote", f"{outdir}/{EID}.md", "claim_fracs", claim_fracs, "npass", npass, "abell", abell_pass)
print("short len", len(short))
