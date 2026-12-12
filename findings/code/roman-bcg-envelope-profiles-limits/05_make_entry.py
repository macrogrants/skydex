import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image

OUT = "work/muse_bcgenvelope/results"
FIN = pd.read_csv(f"{OUT}/final_clusters.csv")
INJ = pd.read_csv(f"{OUT}/injections_summary.csv")
POOL = pd.read_csv(f"{OUT}/pooled_profiles.csv")
VS = pd.read_csv(f"{OUT}/visit_splits.csv", dtype={"visit": str})
EID = "roman-bcg-envelope-profiles-limits"
outdir = f"skydex/muse_bcgenvelope/{EID}"
os.makedirs(outdir, exist_ok=True)
open(f"{OUT}/entry_id.txt", "w").write(EID + "\n")

for name in ("figs_profiles", "figs_pooled"):
    p = f"work/muse_bcgenvelope/{name}.png"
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

ndet = int(FIN.DETECTION_CRITERIA_MET.sum()) if "DETECTION_CRITERIA_MET" in FIN else 0
lines = []
for r in FIN.itertuples():
    lines.append(f"- {r.cid} (program {int(r.prog)}): F(12-230 arcsec) {r.F230_sig:.2f} sigma, "
                 f"h = {fmt(r.h_best, 4)} arcsec ({r.scale_label}), inner 95% SB limit {fmt(r.sb95_inner)} nJy/arcsec2 "
                 f"(mu {fmt(r.mu95_inner, 4)} mag/arcsec2), quadrants {int(r.n_quad_pos)}/4 positive, "
                 f"adequate visit tokens {int(r.n_adequate_visits)}")
cluster_txt = "\n".join(lines)
ab = FIN[FIN.is_abell].iloc[0]
tops = "; ".join(f"{r.cid} {r.F230_sig:.2f} sigma" for r in FIN.sort_values("F230_sig", ascending=False).head(3).itertuples())
inj_txt = "; ".join(f"{r.case}: median recovery {r["median"]:.2f} (n={int(r['count'])})" for _, r in INJ.iterrows()) if len(INJ) else "none"
pool_all = POOL[POOL["sample"] == "ALL7"]
pool_txt = "; ".join(f"{int(r.rlo)}-{int(r.rhi)} arcsec: {r.median_sb:.0f} +/- {r.sigma_scatter:.0f} nJy/arcsec2 (n={int(r.n_clusters)})" for r in pool_all.itertuples())

title = "Roman commissioning fields: BCG-centred envelope profiles and limits around known clusters"
short = "BCG-centred envelope SB profiles (12-230 arcsec) for Abell 3128 + 6 known clusters: limits stated"
claim = (f"BCG-centred surface-brightness profiles (12-230 arcsec, Abell 3128 to 420 arcsec) around Abell 3128 "
         f"and six other verified cluster centres from the wave-1 matched set (programs 1049, 1061, 1062, 1084), "
         f"with the central 12 arcsec core excluded, companions and stars masked, and a per-tile pedestal "
         f"background (the PR801 tile-stitching lesson applied) plus far offset controls, quadrant and "
         f"visit-token splits. {ndet} of 7 clusters meet the frozen detection criteria (integrated >3 sigma, "
         f"at least two inner bins >2 sigma, at least 3 of 4 quadrants positive, no adequate visit token "
         f"negative); this is a measurement/limits entry and no envelope scale is claimed where the frozen "
         f"fit label is SCALE_UNCONSTRAINED. Largest integrated excesses: {tops}. Per-bin 95% surface-brightness "
         f"limits and exponential-fit scales or unconstrained labels are stated per cluster. Distinct from "
         f"PR784 clustercentric intracluster light (all sources masked): here the BCG core is excluded "
         f"geometrically and its envelope beyond 12 arcsec is the signal.")
md = """---
id: __EID__
name: '__TITLE__'
short_description: '__SHORT__'
claim: '__CLAIM__'
claim_type: null-result
status: candidate
kind: bcg-envelope-profile-limits
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/__EID__/figs_profiles.webp
    label: 'BCG-centred F158 envelope excess surface brightness vs radius for the 7 frozen clusters (per-tile pedestal headline; errors from far offset-control scatter)'
  - src: findings/assets/__EID__/figs_pooled.webp
    label: 'Pooled envelope profiles (left) and integrated 12-230 arcsec envelope flux per cluster (right)'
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
  value: '7: Abell 3128 (1061) primary + 6 verified centres (4x1049 by published coverage, 1x1062, 1x1084 with Rvalid>=290 arcsec)'
  dim: centres frozen from the wave-1 matched set before any BCG profile; no re-centring on the brightest galaxy
- label: Per-cluster envelope results
  value: '__CLUSTERS__'
  dim: F230 is the masked-area-corrected integrated excess 12-230 arcsec; h/scale label from the frozen exponential-vs-flat fit (grid 5-400 arcsec); inner SB limit is the 12-20 arcsec bin excess + 1.64 sigma
- label: Pooled profile (median of 7)
  value: '__POOL__'
  dim: per-bin median excess SB across clusters with valid bins; sigma is cluster-to-cluster scatter/sqrt(N)
- label: Detection criteria met
  value: '__NDET__ of 7'
  dim: 'frozen: F230>3 sigma, >=2 bins (r_out<=90 arcsec) >2 sigma, >=3/4 quadrants positive, no adequate visit token with F230<0'
- label: Injection recovery (superpixel level)
  value: '__INJ__'
  dim: synthetic exponentials h=30/90 arcsec injected at far offset controls on real superpixels before pedestal subtraction; baseline-subtracted; native-pixel masking not tested
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cluster centres: wave-1 matched set (SIMBAD nearest galaxy-cluster names, via the muse_clusters and muse_icl searches).'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: BCG envelope profiles and 95% limits; per-tile pedestal headline method
  plot:
    mode: line
    x_label: Radius from BCG centre (arcsec)
    y_label: Pooled median excess SB (nJy/arcsec2)
    y_ref: 0.0
    series:
    - label: "Pooled median (7 clusters)"
      color: "#257de0"
      points:
__POOLPOINTS__
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the public bucket products.'
  data_inputs: 'Public Roman bucket L3 F158 coadd sky cells (range-fetched, binned to superpixels, frames not retained) and wave-1 merged/sample2 L4 catalogues for masks'
---

## What was measured

BCG-centred envelope surface-brightness profiles in Roman L3 F158 coadds
around seven verified cluster centres: Abell 3128 (program 1061,
52.7347, -52.4720) first, plus six centres from the wave-1 matched set
selected by a frozen algorithm on published coverage only (four program-1049
clusters with the largest published annulus coverage among Rvalid>=290 arcsec
clusters, the single 1062 cluster, and the single 1084 cluster with
Rvalid>=290 arcsec). The centre used is the verified cluster centre itself;
no brightest-galaxy re-centring was done (the brightest catalogue source
within 60 arcsec sits 30-55 arcsec from several centres and is often a
duplicated row, so it is not a verified BCG identification). For Abell 3128
a labelled sensitivity profile at the SIMBAD BCG position used by the
FA3128-1 strand follow-up (52.737216, -52.470283; the background
SPT-CL J0330-5228 BCG projected on Abell 3128) is tabulated separately.

This measurement is distinct from the parent intracluster-light search
(PR784), which measured clustercentric diffuse light with the BCG and all
catalogue sources masked. Here the central 12 arcsec is excluded
geometrically (sources inside it are not masked), companions and stars
outside it are masked with the same magnitude-grown radii, and the envelope
beyond 12 arcsec is the signal. Radial bins are 12-20, 20-30, 30-45, 45-65,
65-90, 90-125, 125-170, 170-230 arcsec (Abell 3128 additionally 230-310 and
310-420 arcsec).

Background is the headline systematics fix from the [KLI2012] 490 follow-up
(PR801), where a flat apparent excess was shown to be a tile-pedestal
stitching artefact: each tile's pedestal (weighted median usable SB in the
centre's far annulus, 280-400 arcsec, or 420-600 arcsec for Abell 3128, from
that tile's own assigned superpixels) is subtracted before binning. A global
mosaic-annulus background (the PR784 method) is tabulated per cluster for
comparison only. Eight far offset controls per cluster (500 arcsec ring,
700 arcsec for Abell 3128) with their own per-tile pedestals give the per-bin
errors (control scatter, including coadd/flat systematics empirically).
Quadrant profiles and per-visit-token splits (adequate = valid bins covering
at least 70% of the 12-230 arcsec annulus area) are reported per cluster.
Exponential fits SB = A exp(-r/h) (h grid 5-400 arcsec) are compared with a
flat model; scales at a grid edge or within dChi2<4 of flat are labelled
SCALE_UNCONSTRAINED and no scale is claimed. Per-bin absolute limits are
excess + 1.64 sigma. Where the integrated flux is below 3 sigma the
tabulated h is a fit to noise-level bins and is not a measured envelope
scale. For Abell 3128 every contributing tile's pedestal fell back to the
program-median annulus pedestal (flagged in the tables; pedestal range
zero), so its headline is effectively a median-pedestal subtraction,
unlike the other six clusters (contributing-tile pedestal ranges
569-2136 nJy/arcsec2, mostly measured per tile). Visit-token splits are
mostly single-token adequate or inadequate (tiles are deduplicated by
position across visits), as tabulated. Profiles rest on multi-exposure L3 coadds; no faint
point source from a single exposure is claimed, so the predecessor-exposure
latent-image test does not apply (bright-star halos are handled by masks,
quadrants and the nearest-bright-source distance in the tables). Diffraction
spikes are not modelled (stated limitation).

Synthetic exponential envelopes (h = 30 and 90 arcsec, integrated flux
1e7 and 1e8 nJy within 12-230 arcsec) were injected at the far offset
controls on the real superpixel maps, before pedestal subtraction, and
recovered with the identical machinery (superpixel level only; native-pixel
masking is not tested). Recovery is baseline-subtracted per centre.

## Frozen rules and provenance

Rules were written to a dated file before any BCG-centred profile was
measured (novelty: Skydex index bc40040 match at Abell 3128 returns the
cluster/arc/ICL/jellyfish entries and an LSB table row only; no BCG-envelope
entry exists; the arcs search describes FA3128-1 strands wrapping the BCG
but makes no envelope surface-brightness profile). Code copies the
muse_icl L3 range-request reader and WCS/superpixel/mask machinery
(post-fix) into its own folder. No new cluster, lens or strand claim is made.
"""
md = md.replace("__EID__", EID).replace("__TITLE__", title).replace("__SHORT__", short).replace("__CLAIM__", claim.replace("'", ""))
md = md.replace("__CLUSTERS__", cluster_txt.replace("\n", " | ")).replace("__POOL__", pool_txt).replace("__NDET__", str(ndet)).replace("__INJ__", inj_txt)
pool_points = "\n".join(f"      - [{r.rmid:.1f}, {r.median_sb:.1f}, {r.sigma_scatter:.1f}]" for r in pool_all.itertuples())
md = md.replace("__POOLPOINTS__", pool_points)
open(f"{outdir}/{EID}.md", "w").write(md)
print("entry written", outdir, "ndet", ndet, "short len", len(short))
