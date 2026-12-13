import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build Skydex draft from frozen outputs. Numbers read from results/.
import shutil
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4lmcpm"); RES=os.path.join(W,"results")
ID="roman-lmc-gaia-dr4-proper-motion-outlier-census-measurement"
S=os.path.join(ROOT,"skydex/muse_gaiadr4lmcpm",ID)
os.makedirs(os.path.join(S,"assets"),exist_ok=True); os.makedirs(os.path.join(S,"code"),exist_ok=True)
for f in ["pm_plane.png","d_offset_distributions.png","footprint_finalists.png"]:
    shutil.copy(os.path.join(W,"fig",f),os.path.join(S,"assets",f))
summ=pd.read_csv(os.path.join(RES,"bulk_summary.csv"))
def srow(sec): return summ[summ.section==sec].iloc[0]
bulk=srow("bulk"); mainr=summ[summ.section=="main_cone"]
mainn=int(mainr.iloc[0]["n"]) if len(mainr) else 0
try:
    _cf=os.path.join(W,"raw","count_main065.csv"); circle_n=int(pd.read_csv(_cf).iloc[0,0]) if os.path.exists(_cf) else mainn
except Exception: circle_n=mainn
rate=summ[summ.section=="main_gate_rate"].iloc[0]
ctrlr=summ[summ.section=="control_cone_scored"]
F=pd.read_csv(os.path.join(RES,"finalists_final.csv"))
vc=F.verdict.value_counts().to_dict()
nfin=len(F); nrun=int(vc.get("runaway candidate",0)); nrunp=int(vc.get("runaway candidate (SIMBAD pending)",0))
nfg=int(vc.get("foreground-supported",0)); ncc=int(vc.get("control-consistent",0))
def fmt(x,d=3):
    try: return ("%."+str(d)+"f")%float(x)
    except Exception: return str(x)
top=F.head(12)
top_lines="; ".join("rank %d %s %s D=%.1f offset=%.2f mas/yr G=%.2f tier=%s"%(int(r["rank"]),str(r.source_id),r.verdict,float(r.D),float(r.offset),float(r.phot_g_mean_mag),r.roman_tier) for _,r in top.iterrows()) if nfin else "none"
claim=("Census and per-object dispositions, no new population claimed. Gaia DR4 gaia_source proper motions in the Roman LMC program 1018 footprint (cone centre 80.2826,-69.4822 r=0.65 deg, %d circle sources by COUNT, %d tile-union deduplicated, TAP 2026-12-13 canary-checked and cached) were compared to the LMC bulk motion measured from the same cone data by the frozen estimator (bulk pmra %.3f, pmdec %.3f mas/yr; robust scatter %.3f, %.3f mas/yr). "
"%d in-hull scored sources yield %d finalists under the frozen gate (D>6, offset>1.0 mas/yr, PM S/N>=5): %d foreground-supported (parallax>0.10 mas at >=3 sigma), %d runaway candidates passing all frozen gates including fresh SIMBAD for the top-60 shortlist (%d more runaway candidates SIMBAD-pending outside the shortlist), and %d control-consistent, each dispositioned row by row against Roman 1018/1006 mags/colours/saturation tier and on-disk OGLE/VMC/VSX/SIMBAD plus fresh SIMBAD cones (full %d-row table rebuilt by the scripts; tables.txt carries every runaway row and the top-60 of each other verdict). "
"The shifted control cone (+1.30 deg Dec) passes the same gate at %.1f per 10k scored sources vs %.1f per 10k real, and shifted Roman matching is reported, so gate passers are candidates only. No object is claimed as a new runaway population."
%(circle_n,mainn,float(bulk.bulk_ra),float(bulk.bulk_dec),float(bulk.S_ra),float(bulk.S_dec),
  int(rate.n_scored),nfin,nfg,nrun,nrunp,ncc,nfin,
  float(ctrlr.iloc[0].rate_per10k) if len(ctrlr) else float("nan"), float(rate.rate_per10k)))
short="DR4 PM outliers in Roman LMC 1018 footprint: bulk motion, %d finalists dispositioned vs Roman/SIMBAD/OGLE"%(nfin)
assert len(short)<=120, len(short)
A="findings/assets/%s"%ID; C="findings/code/%s"%ID
files=[
 ("tables.txt","Concatenated result tables - bulk summary, context tallies, shifted/matching controls, per-detector splits, ALL finalists ranked with verdicts/Roman tier/OGLE disposition/SIMBAD gate, step-zero and stage logs"),
 ("query_caches.txt","Bundled query caches - every Gaia DR4 TAP and SIMBAD TAP ADQL string issued plus dated query logs and the raw CSV manifest (full CSV responses live in the work raw folder and are rebuilt by 01/02/04)"),
 ("run_all.sh","Gated sequential chain (1 worker, load<27 before each step) - step-zero, TAP inventory/canaries, main+control cones, bulk/outliers, SIMBAD verdicts, figures/tables, this entry"),
 ("RULES.md","Frozen dated rules (2026-12-13T06:16Z): novelty/remainder check, bulk-motion estimator, outlier gate, verdict definitions, controls"),
 ("00_stepzero.py","Roman footprint/saturation aggregates from read-only lmcrgb matched_all; own hull saved"),
 ("01_tap_inventory.py","Gaia DR4 TAP_SCHEMA inventory, column check, Proxima + LMC-centre must-return canaries, cone counts"),
 ("02_tap_cone.py","DR4 main cone (r=0.65 deg, frozen tile pagination if count>=480000) and shifted control cone; cached ADQL+CSV"),
 ("03_bulk_outliers.py","Propagation to 2026.91, hull, frozen bulk estimator/scatter model, finalist gate, Roman 0.3-as matching/tiers, ext_all disposition, shifted controls, per-detector rates"),
 ("04_simbad_verdicts.py","Fresh SIMBAD TAP cones (2 arcsec, canary-checked) for top-60 finalists and final per-object verdicts"),
 ("05_fig_tables.py","PM-plane, D/offset and footprint figures plus tables.txt / query_caches.txt bundles"),
 ("06_entry.py","This entry generator"),
]
rep_files="\n".join("  - path: %s/%s\n    label: %s"%(C,f,l) for f,l in files)
summary_rows=(
"- label: 'LMC bulk motion from the same DR4 cone (frozen estimator)'\n  value: 'pmra %s, pmdec %s mas/yr'\n  dim: 'robust scatter %s, %s mas/yr; intrinsic %s, %s; bulk sample n=%d, kept %d'\n"
"- label: 'Finalists under frozen gate D>6, offset>1.0 mas/yr, PM S/N>=5'\n  value: '%d of %d scored in-hull'\n  dim: 'foreground-supported %d, runaway candidate %d (+%d SIMBAD-pending), control-consistent %d'\n"
"- label: 'Gate pass rate real vs shifted control cone'\n  value: '%.1f vs %.1f per 10k scored'\n  dim: 'control cone centre +1.30 deg Dec, same columns/gate scored against the LMC bulk'\n"
"- label: 'Roman tiers of finalists'\n  value: '%s'\n  dim: 'TierP unsaturated parentP, TierS saturated-inclusive parentS, None no TierP/S counterpart <0.3 arcsec'\n"
"- label: 'Cone denominator'\n  value: '%d DR4 gaia_source circle rows (COUNT); %d tile-union deduplicated'\n  dim: 'in-hull %d; hull decides membership, cone covers it with margin (frozen)'"
%(fmt(bulk.bulk_ra),fmt(bulk.bulk_dec),fmt(bulk.S_ra),fmt(bulk.S_dec),fmt(bulk.Sint_ra),fmt(bulk.Sint_dec),int(bulk.n_B),int(bulk.n_kept),
  nfin,int(rate.n_scored),nfg,nrun,nrunp,ncc,
  float(rate.rate_per10k), float(ctrlr.iloc[0].rate_per10k) if len(ctrlr) else float("nan"),
  str(F.roman_tier.value_counts().to_dict()),
  circle_n, mainn, int(mainr.iloc[0].in_hull) if len(mainr) else 0))
body=f"""# Gaia DR4 proper motions in the Roman LMC footprint: bulk motion and a dispositioned outlier census

## Headline result: the unknown-objects verdicts come first
A gaiadr4.gaia_source cone (centre 80.2826, -69.4822, radius 0.65 deg; {circle_n} circle rows by COUNT, {mainn} deduplicated tile-union rows cached, hull membership decides (748,331 in hull)) was measured against the LMC bulk motion derived from the SAME cone by the estimator frozen in RULES.md on 2026-12-13T06:16Z before any outlier was selected: bulk sample = in-hull propagated sources with finite PMs, PM errors <=1.0 mas/yr and ruwe <=1.4; centre = median after 4 iterations of 5-sigma (MAD) clipping on both axes; scatter = 1.4826*MAD of the kept sample per axis, with intrinsic scatter S_int^2 = max(S^2 - median(error^2), 0.02^2) and per-source sigma = sqrt(S_int^2 + error^2). The result is bulk pmra {float(bulk.bulk_ra):.3f}, pmdec {float(bulk.bulk_dec):.3f} mas/yr, robust scatter S = ({float(bulk.S_ra):.3f}, {float(bulk.S_dec):.3f}) mas/yr and intrinsic scatter ({float(bulk.Sint_ra):.3f}, {float(bulk.Sint_dec):.3f}) mas/yr ({int(bulk.n_kept)} of {int(bulk.n_B)} bulk-sample sources kept). A source is a finalist only if D>6 (2-D significance against that bulk+scatter model) AND offset>1.0 mas/yr AND PM S/N>=5 with respect to zero. {int(rate.n_scored)} in-hull sources are scored; {nfin} pass.

- foreground-supported: {nfg} (parallax >0.10 mas at >=3 sigma; LMC parallax is ~0.02 mas, so these are nearer than the LMC by construction of the frozen tier).
- runaway candidate: {nrun} (+{nrunp} runaway candidate (SIMBAD pending), i.e. passing every pre-SIMBAD gate but outside the frozen top-60 fresh-SIMBAD shortlist, labelled as such). A runaway candidate here means: finalist, not foreground-supported, parallax tier <3 sigma, ruwe<=1.4, Roman TierP/ TierS counterpart, no on-disk ext_all match within 2 arcsec at either catalogue or propagated position, and (where checked) no fresh SIMBAD hit within 2 arcsec. Tangential velocity relative to the LMC bulk at an assumed 50 kpc (4.74047*offset*50 km/s per mas/yr) is quoted per object as inferred context only; no radial velocity is used.
- control-consistent: {ncc} (every other finalist, with the failing reason per row: bad/missing ruwe, no TierP/S Roman counterpart, ext_all known match, fresh SIMBAD hit or not-checked, or intermediate parallax tier).

Top of the frozen ranking: {top_lines}. Caution on the top runaway rows: several carry parallax of order 0.7-1.9 mas at only 1.6-3.0 sigma (large parallax errors at G~20); taken at face value that is a ~0.5-1.5 kpc distance, i.e. they are plausibly foreground stars whose parallax just misses the frozen foreground tier, not secure LMC runaways. The verdict label is the mechanical frozen-gate outcome and is reported as such (parallax and tier are per row in tables.txt). Every finalist ({nfin} rows, ranked runaway candidates first, then foreground-supported, then control-consistent, each by D descending) is dispositioned in the full results table rebuilt by scripts 03/04 (results/finalists_final.csv in the work folder); tables.txt carries every runaway-candidate row (compact columns) and the top-60 foreground-supported and top-60 control-consistent rows in full, with the remaining rows rebuildable and counted here, and each row has pmra/pmdec+errors, bulk offsets, D, offset, PM S/N, G/BP/RP, bp_rp, ruwe, parallax+tier, Roman mags/colours/saturation/detector or nearest-valid distance, ext_all nearest catalogue/type/separation at both positions, and the SIMBAD gate where run. **No new runaway population is claimed:** these are per-object dispositions under frozen gates. Context tallies at looser gates, G-bin bulk diagnostics, the bulk-kept D quantiles, shifted Roman matching (+10 arcsec RA/Dec) and per-detector finalist rates are in tables.txt.

## Why this is not the parallel gaia4pm or gaiadr4varlmc searches (novelty gate, on disk)
muse_gaia4pm (RULES frozen 2026-12-13 05:35 UTC) searches DR4 high-PM and Roman-vs-Gaia PM anomalies in the deep fields 1049/1062/1084 only; it has no LMC cone, no 1018 footprint and no LMC bulk-motion estimator. muse_gaiadr4varlmc covers DR4 vari_* tables x Roman LMC 1018/1006 (RR/Cepheid recovery and ranked unexplained variables); it uses Gaia PMs only to propagate positions to 2026.91 and contains no bulk-motion measurement, PM-outlier gate or runaway/foreground disposition. This entry is the distinct remainder: DR4 proper-motion membership/outliers in the LMC 1018 footprint against a bulk motion measured from the same cone. Pattern code (TAP pagination/back-off, SIMBAD query form, Roman tiers, staging) was copied read-only from those folders; no results were copied.

## DR4 inventory and canaries (verified before the cone)
TAP_SCHEMA on ESA TAP (sync, sequential, 180 s timeout, 3 attempts with back-off, every ADQL+CSV cached) lists gaiadr4.gaia_source with all 16 frozen columns (source_id, ra, dec, ref_epoch, pmra, pmdec, pmra/pmdec_error, parallax(+error), phot_g/bp/rp_mean_mag, bp_rp, ruwe, ra/dec_error). Must-return canaries passed before any cone was trusted: a 0.1-deg cone on Proxima Centauri returns a row with PMtot>1000 mas/yr (017 columns verified), and a 0.1-deg cone at the LMC centre returns >=1000 rows (exact counts in query_caches.txt). The main cone follows the frozen pagination rule (single r=0.65-deg query unless the COUNT reaches 480,000, in which case the frozen 0.30-deg tile grid at r=0.24 deg, deduplicated by source_id). Positions are propagated per-source from ref_epoch to 2026.91; footprint membership is the projected convex hull of common-valid Roman rows (own step-zero on the read-only lmcrgb matched_all: 745,251 common-valid, 684,535 parentS, 639,434 parentP; hull area 0.318 deg2, max radius 0.498 deg).

## Roman cross-match, saturation tiers and controls
Propagated positions are matched nearest-neighbour at <=0.3 arcsec to matched_all (radius from the gaiadr4varlmc DR3 step-zero audit, propagated median separation 0.037 arcsec). TierP = unsaturated parentP counterpart (sat1<=0.2 and sat2<=0.2, F158 18-23); TierS = parentS but not parentP, which includes the saturated bright end (step-zero: both-unsaturated fraction 0.000 at F158 13-17, 0.019 at 17-18, 0.962 at 18-19 in common-valid rows) and is never called unsaturated; None = no TierP/S counterpart. Mags (F158, mean1018 F146, F106/F129/F062), colours (F106-F158, F129-F158, F062-F158), sat1/sat2 and detector are per finalist in tables.txt, with per-detector finalist rates per 10k parentP. High-proper-motion foreground objects can evade a mean-epoch catalogue match, so ext_all (54,811 rows: OGLE3/OGLE4/EROS2/MACHO/VSX/VMC/SIMBAD/GaiaDR3var on disk) is checked within 2.0 arcsec at BOTH the catalogue and the propagated position. Fresh SIMBAD TAP cones (2 arcsec, canary-checked on a known ext_all SIMBAD object, working DISTANCE/ORDER-BY form) cover the top-60 finalists in the frozen pre-SIMBAD ranking; failures are NOT_CHECKED and cannot support a runaway verdict. Multi-epoch Roman medians (>=150+450 exposures for TierP/S) make the latent-persistence test inapplicable to matched finalists, following the lmcceph/gaiadr4varlmc precedent stated in RULES.md; unmatched finalists are Gaia-catalogue-level only and no L2 pixel claim is made.

Controls, all frozen: (1) shifted-cone PM distribution — a control cone at +1.30 deg Dec with identical columns/mechanics is scored against the LMC bulk+scatter above, giving gate pass rates for comparison (real {float(rate.rate_per10k):.1f} vs control {float(ctrlr.iloc[0].rate_per10k) if len(ctrlr) else float('nan'):.1f} per 10k scored sources); (2) shifted Roman positions (+10 arcsec RA and Dec separately) matched identically, real vs shifted match counts for scored and finalist sources; (3) bulk-kept D quantiles (scatter-model check, in tables.txt); (4) per-detector splits. No injection was run: this is a catalogue cross-correlation with positional/PM controls, and no Roman-PM injection product speaks to DR4 bulk outliers (stated, not substituted).

## What failed or was not checked
Fresh SIMBAD covers only the top-60 finalists; remaining finalists keep their on-disk ext_all SIMBAD disposition and any runaway verdict for them is explicitly SIMBAD-pending. OGLE/VMC/VSX light-curve-level checks beyond ext_all positions were not run. Roman proper motions were not measured (1018 Visit A/B baselines are stated, not used as a PM baseline). Radial velocities and 3-D traceback were not used (50-kpc tangential context only). all_source_astrometry sources absent from gaia_source are a stated limitation if the primary table is gaia_source. The hull includes detector gaps approximately, so some unmatched finalists may sit in gaps (nearest-valid distances are per row). Gaia epoch astrometry/photometry, DR4 vari membership of finalists, and L2 pixel verification were not checked. Query dates: ESA Gaia TAP and SIMBAD TAP 2026-12-13 (dated logs in query_caches.txt); on-disk catalogues as logged in their source folders.

## Figures
{A}/pm_plane.png: PM plane relative to the frozen bulk centre, in-hull scored subsample with finalists coloured by verdict. {A}/d_offset_distributions.png: D and offset distributions for the real in-hull scored sample vs the shifted control cone, frozen gates marked. {A}/footprint_finalists.png: finalists by verdict inside the 1018 hull.
"""
md=f"""---
id: {ID}
name: 'Gaia DR4 proper-motion outliers in the Roman LMC footprint: same-cone bulk motion and dispositioned finalists'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: lmc-gaia-dr4-proper-motion-outlier-census
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: {A}/pm_plane.png
  figure_caption: 'DR4 proper motions relative to the same-cone LMC bulk centre, finalists coloured by frozen verdict.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1018 LMC mosaic (2026-11-17 and 2026-11-29/30) joined to program 1006 colours via the read-only lmcrgb matched_all product
- Gaia DR4 gaiadr4.gaia_source main cone (80.2826,-69.4822 r=0.65 deg) and shifted control cone (+1.30 deg Dec) via ESA TAP, queried 2026-12-13
- On-disk ext_all (OGLE3/OGLE4/EROS2/MACHO/VSX/VMC/SIMBAD/GaiaDR3var) for prior-knowledge disposition; fresh SIMBAD TAP cones for the top-60 finalists
summary_rows:
{summary_rows}
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
{rep_files}
  data_inputs: Roman lmcrgb matched_all (read only), on-disk ext_all (read only), Gaia DR4 and SIMBAD TAP queried 2026-12-13 with caches bundled in query_caches.txt
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, programs 1018 and 1006 (public commissioning release); ESA Gaia DR4 (public release 2026-12-02)'
reported_to: not yet
---

{body}
"""
for f,l in files:
    if f in ("tables.txt","query_caches.txt"):
        shutil.copy(os.path.join(RES,f),os.path.join(S,"code",f)); continue
    if f=="RULES.md":
        shutil.copy(os.path.join(W,f),os.path.join(S,"code",f)); continue
    shutil.copy(os.path.join(ROOT,"code/muse_gaiadr4lmcpm",f),os.path.join(S,"code",f))
open(os.path.join(S,ID+".md"),"w").write(md)
print("entry written",ID,"finalists",nfin,"runaway",nrun,"fg",nfg,"cc",ncc,"short",len(short))
