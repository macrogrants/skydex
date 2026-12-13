import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import warnings, glob
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from PIL import Image
import io

ID="roman-deep-field-f158-pixel-injection-eddington-bias"
S=pd.read_csv("work/muse_eddington/results/summary_recovery_bias.csv",dtype={"prog":str})
C=pd.read_csv("work/muse_eddington/results/summary_control.csv",dtype={"prog":str})
O=pd.read_csv("work/muse_eddington/results/summary_bias_obs_mag.csv",dtype={"prog":str})
mans=[]
for f in sorted(glob.glob("work/muse_eddington/results/manifest_*.csv")):
    mans.append(pd.read_csv(f,dtype={"prog":str}))
M=pd.concat(mans,ignore_index=True) if mans else pd.DataFrame()
print("summary rows",len(S),"control rows",len(C),"manifest rows",len(M))
assert len(S)>=100, len(S)

def fmt(x,d=2):
    return "nan" if not np.isfinite(x) else f"{float(x):.{d}f}"
def crossing(tier,prog,prof):
    h=S[(S.tier==tier)&(S.prog==prog)&(S.profile==prof)].sort_values("mag_true").reset_index(drop=True)
    faintest=h.iloc[-1]
    for i in range(1,len(h)):
        if h.frac.iloc[i-1]>=0.5 and h.frac.iloc[i]<0.5:
            f0,f1=float(h.frac.iloc[i-1]),float(h.frac.iloc[i]); m0,m1=float(h.mag_true.iloc[i-1]),float(h.mag_true.iloc[i])
            m50=m0+(0.5-f0)*(m1-m0)/(f1-f0) if f1!=f0 else m0
            idx=i-1 if abs(f0-0.5)<=abs(f1-0.5) else i
            return dict(bracketed=True,m50=float(m50),bin=h.iloc[idx],faint_mag=float(faintest.mag_true),faint_frac=float(faintest.frac))
    return dict(bracketed=False,m50=np.nan,bin=faintest,faint_mag=float(faintest.mag_true),faint_frac=float(faintest.frac))
bright_rows=S[S.frac>=0.95]
bright_t=float(np.nanmedian(bright_rows.dmag_t_med_rec)); bright_a=float(np.nanmedian(bright_rows.dmag_a_med_rec))
print("bright-end offsets: template",bright_t,"aperture",bright_a,"n bins>=0.95:",len(bright_rows))

lines=[]
for tier in ["L3","L2"]:
    for prog in ["1049","1062","1084"]:
        for prof in ["point","mid","large"]:
            c=crossing(tier,prog,prof); b=c["bin"]
            if c["bracketed"]:
                lines.append(f"{tier} {prog} {prof}: 50% recovery at {c['m50']:.2f} mag (interpolated; nearest bin {b.mag_true:.1f} frac {b.frac:.2f} {int(b.n_rec)}/{int(b.n_inj)}); median bias at that bin aperture {b.dmag_a_med_rec:+.3f} mag, template {b.dmag_t_med_rec:+.3f} mag (bright-end template offset {bright_t:+.3f})")
            else:
                lines.append(f"{tier} {prog} {prof}: 50% NOT bracketed by grid (recovery {c['faint_frac']:.2f} at faintest grid mag {c['faint_mag']:.1f}); grid too bright to bracket")
print("\n".join(lines))

# headline bias: bracketed L3 mid/large crossings (aperture = unbiased bright-end estimator)
hb=[]
for prog in ["1049","1062","1084"]:
    for prof in ["mid","large"]:
        c=crossing("L3",prog,prof); b=c["bin"]
        if c["bracketed"]:
            hb.append(f"L3 {prog} {prof} 50% at {c['m50']:.2f} mag, aperture bias at crossing bin {b.dmag_a_med_rec:+.3f} mag")
        else:
            hb.append(f"L3 {prog} {prof} not bracketed (recovery {c['faint_frac']:.2f} at {c['faint_mag']:.1f})")
ctrl_max_t=float(C.ctrl_false_templ.max()); ctrl_max_p=float(C.ctrl_false_peak.max())
cb_a=[]; cb_t=[]
for tier in ["L3","L2"]:
    for prog in ["1049","1062","1084"]:
        for prof in ["point","mid","large"]:
            c=crossing(tier,prog,prof)
            if c["bracketed"]:
                cb_a.append(float(c["bin"].dmag_a_med_rec)); cb_t.append(float(c["bin"].dmag_t_med_rec))
print("crossing-bin biases: aperture range",min(cb_a),max(cb_a),"template range",min(cb_t),max(cb_t),"n bracketed",len(cb_a))
print("\n".join(hb)); print("control max false templ",ctrl_max_t,"peak",ctrl_max_p)

# webp figures <150KB
os.makedirs(f"skydex/muse_eddington/{ID}",exist_ok=True)
def to_webp(png,outname):
    im=Image.open(png).convert("RGB")
    if im.width>1150: im=im.resize((1150,int(im.height*1150/im.width)))
    buf=f"skydex/muse_eddington/{ID}/{outname}"
    im.save(buf,"WEBP",quality=78,method=4)
    sz=os.path.getsize(buf); print(outname,sz); assert sz<=150000, sz
to_webp("work/muse_eddington/figs/recovery.png","recovery.webp")
to_webp("work/muse_eddington/figs/bias.png","bias.webp")
to_webp("work/muse_eddington/figs/bias_obsmag.png","bias_obsmag.webp")

# tables bundle
parts=[]
for name,df in [("summary_recovery_bias.csv",S),("summary_bias_obs_mag.csv",O),("summary_control.csv",C),("manifests.csv",M)]:
    parts.append(f"### {name}\n"+df.to_csv(index=False))
open(f"skydex/muse_eddington/{ID}/tables.txt","w").write("\n".join(parts))

def pts(tier,prog,prof):
    h=S[(S.tier==tier)&(S.prog==prog)&(S.profile==prof)].sort_values("mag_true")
    return "".join(f"      - [{r.mag_true:.2f}, {r.frac:.3f}, {r.frac_err:.3f}]\n" for r in h.itertuples())
plot_pts=""
for prog,lab,col in [("1049","COSMOS 1049 L3 point","#257de0"),("1062","EDFS 1062 L3 point","#f47230"),("1084","PFAC 1084 L3 point","#2aa56b")]:
    plot_pts+=f'    - label: "{lab}"\n      color: "{col}"\n      points:\n'+pts("L3",prog,"point")

claim=("Pixel-level injection completeness and Eddington flux bias in the Roman deep fields (programs 1049 COSMOS, "
"1062 EDFS, 1084 PFAC) in F158. Synthetic Moffat sources (point FWHM 0.15 arcsec; extended 0.40 and 0.70 arcsec) "
"were injected into real stamps - single-exposure L2 _cal detector stamps (60/307/601 s) and deepest-visit L3 "
"coadd stamps (~170/613/942 s median) - and measured with a frozen Gaussian-template forced fit at the known "
"position plus a profile-class aperture flux. This is stamp-level forced measurement, NOT a blind full-frame "
"detection rerun: blind detection, deblending and catalogue-flag losses are not included. "
+f"Bright-end median bias (recovery>=0.95 bins) is {bright_t:+.3f} mag for the Gaussian-template flux (a constant profile-mismatch offset for Moffat sources) and {bright_a:+.3f} mag for the aperture flux; near bracketed 50% crossings the recovered-only template bias drops well below that plateau (crossing-bin range {min(cb_t):+.2f}..{max(cb_t):+.2f} mag over {len(cb_t)} bracketed tier/program/profile combinations) and aperture crossing-bin medians range {min(cb_a):+.2f}..{max(cb_a):+.2f} mag, i.e. a brightward selection shift for most combinations with neighbour contamination in real stamps scattering individual crossing bins: {'; '.join(hb)}. Some point-profile grids in the deep tiers are not bracketed (recovery stays above 0.5 at the faintest grid magnitude) and are stated as such. "
f"Zero-injection controls on the same positions give template false-detection rates up to {ctrl_max_t:.3f} and "
f"peak false rates up to {ctrl_max_p:.3f} (SNR>=5). No individual object is claimed; this is a completeness/bias "
"measurement entry that supersedes the catalogue-level completeness model of the faint-counts entry for these fields.")
short="Pixel injections in 1049/1062/1084 F158 L2/L3 stamps: recovery curves and Eddington bias (forced measurement)"
assert len(short)<=120, len(short)

body=f"""---
id: {ID}
name: "Roman deep fields F158: pixel-level injection completeness and Eddington bias (stamp forced measurement)"
short_description: "{short}"
claim: "{claim}"
claim_type: null-result
status: candidate
kind: pixel-injection-completeness-bias
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/recovery.webp
    label: "Forced recovery (template SNR>=5) vs injected AB mag, per tier (L2 single-exposure / L3 deepest-visit coadd), program and profile (point/mid/large FWHM 0.15/0.40/0.70 arcsec)"
  - src: findings/assets/{ID}/bias.webp
    label: "Median (m_obs-m_true) vs injected mag: solid = primary-recovered only (selection/Eddington view), dashed = all injected with flux>0 (unconditional)"
  - src: findings/assets/{ID}/bias_obsmag.webp
    label: "Point-profile bias binned by observed magnitude, aperture estimator (recovered only), L2 vs L3 per program"
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1062
- Roman WFI program 1084
summary_rows:
- label: Headline L3 mid/large 50% crossings and aperture bias there
  value: "{'; '.join(hb)}"
  dim: interpolated 50% mag; median aperture (m_obs-m_true) at nearest bin, recovered only; point grids in deep tiers not all bracketed (see body)
- label: Scope limit (plain)
  value: "Stamp-level forced measurement at known positions; no blind full-frame detection rerun"
  dim: blind detection/deblending/catalogue-flag losses NOT included
- label: Zero-injection false-detection rate (max over tier/prog/profile)
  value: "template {ctrl_max_t:.3f}, peak {ctrl_max_p:.3f} at SNR>=5"
  dim: same positions measured uninjected; see tables
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: F158 pixel-injection recovery (L3 point profile); stamp forced measurement only, not blind detection
  plot:
    mode: line
    x_label: Injected F158 AB magnitude (pixel injections into real stamps)
    y_label: Fraction recovered at template SNR>=5 (forced, known position)
    y_ref: 0.5
    series:
{plot_pts}reproduce:
  command: "See attached code bundle and run_all.sh; they rebuild every table from the public L2 _cal and L3 coadd products."
  data_inputs: "Public Roman bucket L2 _cal.asdf and L3 _coadd.asdf F158 products for programs 1049, 1062, 1084 (anonymous read-only range requests); L3 flux scales calibrated against the public L4 sky-cell catalogues in the project tree"
---

## What was measured

Pixel-level injection completeness and the Eddington (flux-boost) bias for the
deep-field F158 measurements in programs 1049 (COSMOS), 1062 (EDFS) and 1084
(PFAC). Synthetic sources were injected into real pixels and measured; this
supersedes, for these fields, the catalogue-level completeness model used by
the faint-galaxy-counts entry (which dimmed catalogue fluxes/templates without
touching pixels and stated pixel-level injections were not done).

**Scope limit, plainly:** this is stamp-level forced measurement at known
injected positions on real L2 `_cal` stamps and deepest-visit L3 coadd stamps.
It is NOT a blind full-frame detection rerun: no mosaic/coadd rebuild, no
source detection or deblending, and no Roman catalogue pipeline or flag cuts
were rerun. Recovery means a Gaussian-template forced fit (and, secondarily, a
smoothed peak within 0.25 arcsec) at the true position. Blind-detection and
deblending losses in the real catalogues are therefore additional to the
losses measured here, especially for the extended profiles and near neighbours.

## Method (frozen before injections in the dated rules file)

Profiles: Moffat beta=2.5 with FWHM 0.15 (point), 0.40 (mid) and 0.70 arcsec
(large), on a 0.5-mag grid per tier/program (18 combinations per
program/tier, dealt cyclically shuffled to random stamp positions, seed
20261212-based). Stamps are 8x8 arcsec cut from real data: L2 tier uses
detectors wfi01-wfi06 of the first quality-OK F158 exposure per program
(60.09 s in 1049, 306.76 s in 1062, 600.87 s in 1084; flux scale from each
file header, nJy/pixel = conversion_megajanskys x pixel_area x 1e15); L3 tier
uses 8 sky cells per program whose deepest-visit F158 exptime is closest to
the program median (~170/613/942 s), with the per-image nJy scale calibrated
empirically against bright isolated catalogue stars in that visit. Every
position was first measured uninjected (control), then injected and measured
with the identical code: template amplitude fit (Gaussian template, a
deliberate mismatch to the Moffat injection), profile-class aperture flux,
and smoothed-peak statistic. No position was excluded from the headline
recovery denominator because of its control value (only a pre-injection
finite-pixel rule, frozen in the rules, excluded stamps).

## Recovery vs magnitude

{chr(10).join(lines)}

Full per-bin numbers (all positions, clean-subset and peak-based recovery
included) are in the attached tables; the recovery figure shows the same.
Recovery falls with magnitude and is lower for the larger profiles at fixed
magnitude, as expected for a surface-brightness-limited forced fit. L2
(single exposure) thresholds are brighter than L3 (deepest-visit coadd)
thresholds in the same program, by roughly the exposure-time ratio; the tiers
are never pooled. Absolute threshold magnitudes should be read from the
attached tables/figure, not from this paragraph alone.

## Eddington bias near threshold

Two estimators must be read differently. The Gaussian-template flux has a
constant bright-end offset of {bright_t:+.3f} mag (median over bins with
recovery>=0.95): fitting a unit-sum Gaussian template to unit-sum Moffat
(beta=2.5) sources of the same FWHM recovers only about 0.68-0.69 of the flux
because the Moffat peak is ~30% lower at fixed FWHM. The aperture flux
(profile-class radius with analytic Moffat enclosed-energy correction) has
bright-end offset {bright_a:+.3f} mag, i.e. it is unbiased at the bright end
in these tables. The bias figure therefore plots the template estimator
(solid = primary-recovered only, dashed = all injected with positive flux)
and the Eddington selection effect is the DROP of the solid curve from the
+0.41 mag bright-end plateau toward zero and below through the 50% crossing
bins, while the dashed unconditional curve stays near the plateau. In
aperture terms the bright-end offset is ~0.00 mag and crossing-bin medians
over the {len(cb_a)} bracketed combinations range {min(cb_a):+.2f}..{max(cb_a):+.2f} mag:
mostly brightward (negative, measured brighter than true) as expected from
selection, with individual large-aperture bins scattered by real neighbours
inside the aperture in the real stamps. Sources are recovered preferentially
when noise boosts their measured flux; that selection, not estimator bias,
produces the shift.
The observed-magnitude-binned table (both estimators) and the aperture
observed-magnitude figure give the classic view near threshold; the
faintest observed-aperture bins in that figure are grid-edge bins (small n,
at/beyond the faintest injected magnitude for that tier) and rise positive
there, which is a grid-boundary effect, not the threshold selection effect
quantified in the true-magnitude tables. No
correction to any published catalogue flux is made here; the tables are the
correction input for a reader who wants one, and a reader using a
PSF-template flux should first remove the profile-dependent constant offset
measured here for Moffat-like sources.

Headline L3 crossings (aperture bias at the bin nearest 50% recovery):
{'; '.join(hb)}.

## Controls (zero injection)

The same positions measured without injection give template false-detection
rates (SNR>=5) up to {ctrl_max_t:.3f} and smoothed-peak false rates up to
{ctrl_max_p:.3f} over tier/program/profile combinations (per-combination
values, median control fluxes and SNRs in the attached control table). Real
faint sources and background structure in the stamps are part of these
controls. The clean subset (control SNR<3) recovery is tabulated alongside
the headline all-positions recovery; the two agree within their binomial
errors except where noted in the tables.

## What was not checked

- Blind full-frame detection/deblending/catalogue pipeline rerun: NOT done
  (scope limit above). Absolute catalogue completeness is therefore lower
  than the forced recovery measured here, by an unmeasured amount.
- L2 tier is single-exposure (one exposure per program, six detectors):
  it verifies the pixel path on detector data but is not the multi-visit
  pooled catalogue depth. L3 tier is the deepest single visit per selected
  cell, not a stack of all visits; the multi-visit pooled catalogue is deeper.
- Injection profiles are axisymmetric Moffat models (beta=2.5): no ellipticity,
  no Sersic variety, no colours (F158 only), no clustering/neighbours placed
  by hand (real neighbours occur naturally in the stamps).
- The Gaussian measurement template is a deliberate mismatch to the Moffat
  injection; a real PSF-template fit to real sources will differ in detail.
- No latent-image test applies: no individual object is claimed.
- Literature comparison of completeness/bias values: not checked (no numeric
  table consulted); comparisons are qualitative only.

## Reproduce

The attached bundle contains the injection/measurement script, summary and
figure script, this entry generator, the dated frozen rules, run_all.sh and
the output tables (recovery/bias per tier/program/profile/magnitude,
observed-magnitude bias, zero-injection controls, and the image manifest
with exposure times and flux scales). run_all.sh lists the commands in
order; all inputs are the public bucket L2/L3 F158 products named in the
manifest, fetched read-only by range request (arrays are not bundled).
"""
open(f"skydex/muse_eddington/{ID}/{ID}.md","w").write(body)
print("entry written", len(body))
print("\n".join(lines))
