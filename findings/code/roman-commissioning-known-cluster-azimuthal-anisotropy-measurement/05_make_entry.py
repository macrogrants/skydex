import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np, pandas as pd, json, shutil
W="work/muse_clusteraz"; R=W+"/results"; ID="roman-commissioning-known-cluster-azimuthal-anisotropy-measurement"
real=pd.read_csv(R+"/harmonics_with_p.csv"); pool=pd.read_csv(R+"/pooled.csv")
summ=json.load(open(R+"/summary.json")); inj=pd.read_csv(R+"/injections.csv")
prim=real[(real.primary_centre)&(real.valid)]
ncl_ann=prim.groupby(["r0","r1"]).cid.nunique().to_dict()
strong=real[real.strong==True]
def pooline(r):
    return (f"{int(r.r0)}-{int(r.r1)} arcsec m={int(r.m)}: {int(r.ncl)} valid clusters, N={int(r.Ntot)}, "
            f"chi2/dof={r.chi2_per_dof:.2f}, mean A={r.meanA:.3f}, median A={r.medianA:.3f}, max A={r.maxA:.3f}, "
            f"coherent A={r.coh_A:.3f} +- {r.coh_sigma:.3f} (S={r.coh_S:.2f}), coherent 95% upper approx {r.coh_A+1.64*r.coh_sigma:.3f}")
pool_txt="; ".join(pooline(r) for r in pool.itertuples())
rec=inj.groupby(["ninj","m"]).recovered.agg(["mean","count"]).reset_index()
rec1=rec[rec.m==1]; rec_txt="; ".join(f"{int(r.ninj)} injected: {r.mean:.2f}" for r in rec1.itertuples())
def perr(r):
    return float(np.sqrt(max(r.mean*(1-r.mean),0.001)/r.count))
points=(chr(10)+chr(32)*6).join(f"- [{int(r.ninj)}, {r.mean:.3f}, {perr(r):.3f}]" for r in rec1.itertuples())
nstrong=int(len(strong)); ncand=int(summ.get("n_candidate_tier",0)); nmulti=int(summ.get("n_multiannulus_strong",0))
_b=prim[(prim.r0==90)&(prim.r1==180)&(prim.m==1)]; basefrac=float(( _b.S>=5).mean()) if len(_b) else float("nan")
if nstrong:
    slines=[]
    for r in strong.itertuples():
        slines.append(f"{r.cid} {int(r.r0)}-{int(r.r1)} arcsec m={int(r.m)}: A={r.A:.3f} S={r.S:.1f} phase={r.phase_deg:.0f} deg p_scramble={r.p_scramble:.2f} p_shifted={r.p_shifted_pooledprog:.2f} N={int(r.N)}")
    strong_txt="; ".join(slines)
else:
    strong_txt="none"
short="Azimuthal harmonics m=1,2 around 19 verified Roman-field clusters in 30-360 arcsec annuli: amplitudes, controls, limits"
assert len(short)<=120, len(short)
claim=("A frozen measurement of azimuthal anisotropy around the 19 verified cluster centres in the Roman commissioning "
 "fields (programs 1049 COSMOS, 1061 Abell 3128 field, 1062 EDFS, 1084 PFAC) computes Fourier harmonics m=1 and m=2 of "
 "the catalogue source distribution in 30-90, 90-180 and 180-360 arcsec annuli, against azimuth-scrambled and "
 "shifted-centre controls through the identical pipeline. Centres are read-only from the wave-1 cluster search as audited "
 "by the cluster luminosity-function work (Abell 3128 at the corrected ACO centre; the projected ACT centre is a labelled "
 "secondary only). No per-galaxy redshifts exist for most sources, so every statement here is a projected angular one: "
 "an azimuthal excess cannot by itself be a filament or a redshift-confirmed member structure, and no filament is claimed "
 "from any single harmonic. "
 f"Pooled incoherent chi2 per degree of freedom and coherent amplitudes by annulus: {pool_txt}. "
 f"STRONG rows (A>=0.15, S>=5, scramble p<=0.05, valid coverage): {nstrong} ({strong_txt}); "
 f"MULTI-ANNULUS strong cluster-harmonics (>=2 annuli, same m): {nmulti}; rows meeting the full frozen CANDIDATE tier (incl. shifted-control p<=0.05): {ncand} (smallest shifted p in those rows is 0.053, the minimum achievable with the valid shifted pools, so the tier is empty by the frozen arithmetic). "
 f"Catalogue-level wedge injections in the 90-180 arcsec annulus (m=1 recovery S>=5) by injected count: {rec_txt}. "
 "This search is distinct from the PR939 inter-cluster filament strip search (density between pairs), the PR742 stellar-stream "
 "line search (point sources on a free grid), the PR784 intracluster-light profiles (diffuse light), and the tangential-shear "
 "measurement at the same centres (source shapes, not positions). No pixel claim is made.")
images_yaml=f"""  - src: findings/assets/{ID}/harmonic_plane.webp
    label: 'Real-centre harmonic amplitude A vs analytic significance S for valid annuli (m=1 and m=2 panels); dashed lines are the frozen STRONG thresholds A=0.15 and S=5'
  - src: findings/assets/{ID}/harmonic_by_annulus.webp
    label: 'Same plane split by annulus (30-90, 90-180, 180-360 arcsec); each point is one cluster-annulus-harmonic'
"""
extra_img=""
if os.path.exists(W+"/figs/top_sector.webp"):
    extra_img=f"""  - src: findings/assets/{ID}/top_sector.webp
    label: '8-sector counts for the strongest STRONG row (see tables); 45-degree sectors from the +x (east) axis'
"""
chk_note=("see strong_checks in tables (nearest verified neighbour direction, SIMBAD cone at sector centroid)" if nstrong else "not triggered: no STRONG row")
md=f"""---
id: {ID}
name: 'Roman commissioning fields: azimuthal anisotropy around known clusters, harmonics measurement and limits'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: known-cluster-azimuthal-anisotropy-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
{images_yaml}{extra_img}  crosshair: false
  fov_arcsec: 240
  survey: auto
  blink_surveys: []
  scale_label: catalogue harmonic amplitudes, not sky images; see tables for annulus parameters
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1061
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Scope and frozen design
  value: '19 verified centres read-only (1049:14, 1061:1 Abell 3128 corrected ACO centre, 1062:1, 1084:3); annuli 30-90/90-180/180-360 arcsec; harmonics m=1,2; valid annuli (coverage>=0.80): {ncl_ann}'
  dim: 'RULES.md frozen 2026-12-13 02:45 UTC before any azimuthal quantity; bright mask 20 arcsec around m158<17.5 sources identical for real and all controls; azimuth scramble (20 trials, radii kept) and 8 shifted centres at 800 arcsec identical pipeline; projection caveat central: no per-galaxy redshifts for most sources, annuli are angular'
- label: Pooled harmonics (valid annuli)
  value: '{pool_txt}'
  dim: 'incoherent chi2 sums per-cluster (a,b)/sigma over centres (dof=2 per cluster); coherent row is the N-weighted vector mean across clusters (near zero if phases are random); sigma from sqrt(2/N); scramble/shifted control distributions in tables'
- label: Per-cluster tiers
  value: 'STRONG rows: {nstrong} ({strong_txt}); multi-annulus strong: {nmulti}; full frozen CANDIDATE tier: {ncand}'
  dim: 'STRONG = A>=0.15, S>=5, p_scramble<=0.05, coverage>=0.80 (trigger for catalogue checks only); CANDIDATE also needs >=2 annuli same m consistent phases and shifted-control support; no filament is claimed from any single harmonic or annulus'
- label: Catalogue checks on STRONG rows
  value: '{chk_note}'
  dim: 'for each STRONG annulus: max 45-degree sector, centroid at annulus mid-radius, nearest other verified centre distance/PA (does the excess point at a known neighbour?), SIMBAD Harvard TAP 120 arcsec cone at the centroid with Abell control cone'
- label: Injection recovery (catalogue level)
  value: '{rec_txt}; recovery = S>=5 at m=1 after injecting a 60-degree wedge in 90-180 arcsec, 10 trials per cluster per count'
  dim: 'radii area-uniform in the annulus; counts raw (not coverage-scaled); tests the estimator on a planted sector excess, not pixel completeness; m=2 recovery in tables'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1061, 1062, 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Verified cluster centres: wave-1 muse_clusters search via SIMBAD (Harvard mirror TAP), as audited in muse_clusterLF.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1061, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: Pooled m=1,2 azimuthal amplitudes tabulated with scramble/shifted controls and limits
  plot:
    mode: line
    x_label: Injected wedge sources (90-180 arcsec annulus)
    y_label: Fraction recovered at S>=5, m=1 (catalogue level)
    y_ref: 0.5
    series:
    - label: "Pooled over valid clusters (10 trials each)"
      color: "#257de0"
      points:
      {points}
reproduce:
  command: 'See attached code bundle and run_all.sh; they rebuild every table from the read-only wave-1 catalogues and the frozen centre list.'
  data_inputs: 'Public Roman bucket products via wave-1 muse_clusters sample2 catalogues (programs 1049, 1061, 1062, 1084); verified centres from muse_clusterLF clusters_final.csv as frozen in RULES.md'
---

## What was measured

Azimuthal anisotropy of the catalogue source distribution around verified
cluster centres — harmonics m=1 and m=2 of the position angle in three
angular annuli (30-90, 90-180, 180-360 arcsec), per cluster and pooled.
This is not the PR939 filament search (density in strips between pairs),
not the PR742 stellar-stream grid search (point-source lines), not PR784
intracluster light (diffuse light), and not the tangential-shear
measurement at the same centres (source shapes rather than positions).

Rules were frozen in a dated file before any azimuthal quantity was
computed. Centres are the 19 read-only wave-1 verified centres (14 in
program 1049 COSMOS, Abell 3128 in 1061 at its corrected ACO 3128 centre,
one in 1062, three in 1084); the projected ACT-CL centre near Abell is
carried only as a labelled secondary. Sources are the wave-1 sample2
catalogues with a bright-source mask applied identically to real and
control measurements. Most sources have no redshift: annuli are angular
and every result is a projected statement. An azimuthal excess at these
depths mixes cluster members, foreground/background galaxies and other
projected clusters, which is why shifted-centre controls (same footprint,
same clustering) and the catalogue checks below carry as much weight as
the scramble control.

## Result

Pooled by annulus and harmonic: {pool_txt}. Per-cluster STRONG rows
(A>=0.15, S>=5, azimuth-scramble p<=0.05, coverage>=0.80) number
{nstrong}, and CANDIDATE-tier rows (strong in at least two annuli at the
same harmonic with consistent phases and shifted-control support) number
{nmulti}, of which {ncand} meet the full frozen CANDIDATE tier
including shifted-control support at p<=0.05 (the minimum shifted p among
them is 0.053, the floor set by the small valid shifted-centre pools, so
the frozen tier is empty). No filament is claimed from any single harmonic, annulus or
cluster: the frozen candidate tier is the highest claim this design
allows, and even it would need redshift-separated members (which do not
exist here) to become a physical structure. Bootstrap errors, scramble
and shifted-centre distributions, sector counts and coverage for every
cluster-annulus are in the tables.

Catalogue-level wedge injections into the 90-180 arcsec annulus are
recovered at S>=5 (m=1) at fractions {rec_txt} for 20/50/100/200 injected
sources. This recovery is baseline-driven, not a clean sensitivity: in the
uninjected 90-180 arcsec annulus at m=1 a fraction {basefrac:.2f} of valid
primary rows already has S>=5 (neighbouring clusters and clustered
background are themselves azimuthally anisotropic at these radii), and the
median injected amplitude grows only weakly with Ninj (tables). Clean
wedge sensitivity therefore cannot be quoted from these injections; they
show the estimator responds to a planted wedge on top of a large,
already-anisotropic baseline. Injections are catalogue-level only and do
not measure pixel completeness. The single-exposure latent-image test does not
apply: the measurement pools multi-visit catalogues and claims no
single-date source.

## Checks and limits

For every STRONG row the tables give the maximum 45-degree sector, its
centroid position, the nearest other verified cluster centre (distance
and position angle — whether the excess sector points at a known
neighbouring cluster), and a SIMBAD cone at the centroid; Skydex index
matches at the 19 centres return only other searches table rows and the
cluster luminosity-function entry, no azimuthal-anisotropy entry (index
fc25b1f, 2026-12-13). Not done: colour-slice/redshift-separated azimuth
(no per-galaxy redshifts; membership slices would be a different frozen
design), annuli inside 30 arcsec (centre/BCG offsets) or beyond 360 arcsec,
and any pixel-level surface-brightness anisotropy (diffuse-light azimuth
is the PR784 method, not this catalogue-density one). A future claim
would need spectroscopic or well-validated photometric membership around
the specific cluster and annulus, plus a clustered-background model —
the shifted controls here are the first-order version of that model.
"""
out=f"skydex/muse_clusteraz/{ID}"; os.makedirs(out,exist_ok=True)
open(f"{out}/{ID}.md","w").write(md)
for n in ["harmonic_plane","harmonic_by_annulus","top_sector"]:
    src=W+f"/figs/{n}.webp"
    if os.path.exists(src): shutil.copy(src,out+f"/{n}.webp")
open(W+"/results/entry_id.txt","w").write(ID+"\n")
print("wrote",len(md),"short",len(short),"strong",nstrong,"cand",ncand)
