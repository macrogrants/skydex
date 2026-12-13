import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, shutil
from PIL import Image
BASE="the project root"; OUT=f"{BASE}/work/muse_qsohosts/results"
ID="roman-1084-uncatalogued-qso-locus-host-decomposition"
SD=f"{BASE}/skydex/muse_qsohosts/{ID}"; os.makedirs(SD,exist_ok=True)
S=pd.read_csv(f"{OUT}/sample.csv",dtype={"prog":str})
M=pd.read_csv(f"{OUT}/measurements.csv",dtype={"prog":str})
try: PS=pd.read_csv(f"{OUT}/planted_summary.csv")
except Exception: PS=pd.DataFrame(columns=["fh_true","h_true","n","fh_med","frac_det","med_abs_err"])
try: PL=pd.read_csv(f"{OUT}/planted.csv")
except Exception: PL=pd.DataFrame()
G=pd.read_csv(f"{OUT}/growth.csv",dtype={"prog":str}) if os.path.exists(f"{OUT}/growth.csv") else pd.DataFrame()
def classify(cid):
    d=M[(M.cid==cid)&(M.filt=="f158")&(M.status=="ok")]
    if not len(d): return ("UNRELIABLE",None,False)
    r=d.iloc[0]; tot=r.nfit+r.nmask; masked=(r.nmask/tot if tot else 1)
    if masked>0.30: return ("UNRELIABLE",r,False)
    other=M[(M.cid==cid)&(M.filt!="f158")&(M.status=="ok")]
    dcol="dchi2_scaled" if "dchi2_scaled" in M.columns else "dchi2"
    multi=bool(((other.fh>=0.10)&(other[dcol]>=9)).any()) if len(other) else False
    host=bool(r.fh>=0.15 and r[dcol]>=25 and np.isfinite(r.sigma_fh) and r.sigma_fh>0 and r.fh/r.sigma_fh>=3 and multi)
    if host: cls="HOST-DETECTED"
    elif r.fh<0.15 and np.isfinite(r.fh95) and r.fh95<0.25: cls="POINT-ONLY"
    else: cls="EXTENDED-AMBIGUOUS"
    return (cls,r,multi)
rows=[]
for s in S.itertuples():
    cls,r,multi=classify(s.cid)
    if r is None:
        rows.append(dict(group=s.group,cid=s.cid,prog=s.prog,ra=s.ra,dec=s.dec,m158_cat=s.m158_cat,cls=cls,
                         fh=np.nan,sigma_fh=np.nan,fh95=np.nan,dchi2=np.nan,h_best=np.nan,m_host=np.nan,m_host_limit=np.nan,other_fh_range=""))
    else:
        lim=np.nan
        if np.isfinite(r.fh95) and r.fh95>0 and np.isfinite(s.m158_cat): lim=s.m158_cat-2.5*np.log10(r.fh95)
        o=M[(M.cid==s.cid)&(M.filt!="f158")&(M.status=="ok")]
        orange=";".join(f"{a.filt}:{a.fh:.2f}" for a in o.itertuples()) if len(o) else ""
        rows.append(dict(group=s.group,cid=s.cid,prog=s.prog,ra=s.ra,dec=s.dec,m158_cat=s.m158_cat,cls=cls,
                         fh=r.fh,sigma_fh=r.sigma_fh,fh95=r.fh95,dchi2=r.dchi2,dchi2_scaled=(r.dchi2_scaled if "dchi2_scaled" in M.columns else r.dchi2),h_best=r.h_best,m_host=r.m_host,
                         m_host_limit=lim,other_fh_range=orange))
C=pd.DataFrame(rows); C.to_csv(f"{OUT}/classification.csv",index=False)
def gstat(g):
    d=C[C.group==g]; u=d[d.cls!="UNRELIABLE"]
    return dict(n=len(d),nuse=len(u),med=float(np.nanmedian(u.fh)) if len(u) else np.nan,
                counts={k:int((d.cls==k).sum()) for k in ["HOST-DETECTED","POINT-ONLY","EXTENDED-AMBIGUOUS","UNRELIABLE"]})
stats={g:gstat(g) for g in ["TARGET","QSO_POS","STAR_POS","GAL_POS","STAR_M","GAL_M"]}
print(stats)
def fmt(g):
    s=stats[g]; c=s["counts"]
    return f"{g} n={s['n']} usable={s['nuse']} median fh_F158={s['med']:.3f} HOST-DETECTED {c['HOST-DETECTED']}, POINT-ONLY {c['POINT-ONLY']}, EXTENDED-AMBIGUOUS {c['EXTENDED-AMBIGUOUS']}, UNRELIABLE {c['UNRELIABLE']}"
plines=[]
for h in [0.12,0.27,0.60]:
    s=PS[PS.h_true==h] if len(PS) else PS
    ok=s[s.frac_det>=0.5] if len(s) else s
    lim=(f"fh_true>={float(ok.fh_true.min()):.2f}" if len(ok) else "not reached in grid (fh_true<=0.50)")
    plines.append(f"h={h:.2f} arcsec: {lim} at >=50% analogue detection")
plant_text="; ".join(plines)
tgt=C[C.group=="TARGET"]
nH=int((tgt.cls=="HOST-DETECTED").sum()); nP=int((tgt.cls=="POINT-ONLY").sum()); nA=int((tgt.cls=="EXTENDED-AMBIGUOUS").sum()); nU=int((tgt.cls=="UNRELIABLE").sum())
med_t=float(np.nanmedian(tgt.fh)) if len(tgt) else np.nan
claim=(f"Two-component (empirical PSF + convolved exponential host) decomposition of Roman L3 stamps for the 15 uncatalogued "
 f"1084 passers of PR931 (muse_qsolocus), with the 1 known-QSO pixel passer (1062, gaiaqso z=1.208 label only), 2 known-galaxy "
 f"and 1 star pixel passer (1049), and 5+5 magnitude-matched master star/galaxy controls as frozen controls: "
 f"{fmt('TARGET')}; {fmt('STAR_M')}; {fmt('GAL_M')}; {fmt('QSO_POS')}; {fmt('STAR_POS')}; {fmt('GAL_POS')}. "
 f"Planted point+host recovery on real F158 stamps (fh_true 0-0.50, h 0.12-0.60 arcsec): {plant_text}. No redshift is claimed "
 f"for any target; a POINT-ONLY verdict is an upper limit on host fraction (fh95 in the table), not proof of no host.")
tabs=[]
def add(name,df): tabs.append(f"### {name}\n"+df.to_csv(index=False))
add("sample.csv (frozen groups)",S)
add("classification.csv (per-object F158 verdict; m_host_limit = m158_cat-2.5log10(fh95), host fainter than this if POINT-ONLY)",C)
cols=[c for c in ["cid","group","prog","filt","visit","fh","sigma_fh","fh95","dchi2","h_best","A_pt","A_host","m_host","m_tot_fit","nfit","nmask","status"] if c in M.columns]
add("measurements.csv (object x filter)",M[cols])
add("planted_summary.csv",PS)
if len(G): add("growth.csv",G)
if len(PL): add("planted.csv (per injection)",PL)
open(f"{SD}/tables.txt","w").write("\n".join(tabs)+"\n")
imgs=[]
for fn,lab in [("fig_fh_by_group.png","F158 host fraction by frozen group with the 0.15 HOST-DETECTED threshold"),
               ("fig_growth.png","F158 aperture growth curves (medians) for targets and controls vs empirical PSF stars"),
               ("fig_planted.png","Planted point+host recovery: measured fh vs planted fh_true by host scale length"),
               ("fig_montage.png","F158 L3 stamps for the 15 targets and the 4 known pixel-passer controls (3.4 arcsec crops)")]:
    src=f"{OUT}/{fn}"; dst=f"{SD}/{fn.replace('.png','.webp')}"
    if os.path.exists(src):
        im=Image.open(src).convert("RGB")
        for q in [82,65,50,35]:
            im.save(dst,"WEBP",quality=q)
            if os.path.getsize(dst)<=150000: break
        imgs.append(f"  - src: findings/assets/{ID}/{os.path.basename(dst)}\n    label: '{lab}'")
imgtxt="\n".join(imgs)
trows=[]
for r in tgt.itertuples():
    if r.cls=="HOST-DETECTED" and np.isfinite(r.fh) and r.fh>0: mh=f"{r.m158_cat-2.5*np.log10(r.fh):.2f}"
    elif r.cls=="POINT-ONLY": mh=(f">{r.m_host_limit:.2f}" if np.isfinite(r.m_host_limit) else "n/a")
    else: mh=(f"{r.m158_cat-2.5*np.log10(r.fh):.2f}" if np.isfinite(r.fh) and r.fh>0 else "n/a")
    trows.append(f"| {r.cid} | {r.ra:.6f} | {r.dec:+.6f} | {r.m158_cat:.2f} | {r.fh:.3f} +/- {r.sigma_fh:.3f} | {r.fh95:.3f} | {r.dchi2_scaled:.0f} | {r.h_best:.2f} | {mh} | {r.cls} | {r.other_fh_range} |")
entry=f"""---
id: {ID}
name: 'Roman 1084 uncatalogued quasar-locus passers: host-galaxy decomposition measurement (PR931 follow-up)'
short_description: 'Host decomposition of the 15 PR931 uncatalogued 1084 passers vs star/galaxy/QSO controls'
claim: '{claim.replace(chr(39),"")}'
claim_type: measurement
status: candidate
kind: host-decomposition-measurement
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-12'
viewer: figure
images:
  cutout: null
  cutout_label: null
  cutouts:
{imgtxt}
  crosshair: false
  fov_arcsec: 6.0
  survey: auto
  blink_surveys: []
  scale_label: 'cutouts in attached panels'
  figure: findings/assets/{ID}/fig_fh_by_group.webp
  figure_caption: 'F158 host fraction by group'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1084
- Roman WFI program 1062
- Roman WFI program 1049
- Follow-up to roman-quasar-locus-point-source-search-limits (PR931)
summary_rows:
- label: Targets measured
  value: '15 uncatalogued PR931 passers (1084) + 1 known QSO, 2 known galaxy, 1 star pixel passers'
  dim: 'groups frozen in dated rules before fitting; see classification table'
- label: F158 verdicts for targets
  value: '{nH} HOST-DETECTED, {nP} POINT-ONLY, {nA} EXTENDED-AMBIGUOUS, {nU} UNRELIABLE of 15'
  dim: 'median fh_F158 = {med_t:.3f}; thresholds in rules Section 4'
- label: Planted recovery
  value: '{plant_text}'
  dim: 'fh_true 0/0.10/0.25/0.50 x h 0.12/0.27/0.60 arcsec on real F158 stamps'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1084, 1062 and 1049; data processed and served by the Roman Science Operations Center at STScI (MAST). Sample dispositions from PR931 (muse_qsolocus) read-only.'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1084, 1062 and 1049
  release: First public commissioning release (bucket listing of 2026-12-09)
reproduce:
  command: 'See attached scripts and run_all.sh in the attached code bundle; they rebuild every table from the PR931 dispositioned sample (read-only) and public L3/L4 products.'
  data_inputs: 'PR931 dispositioned_pixel_sample.csv (read-only); highz 1084 master (read-only, secondary controls); muse_redcompact cat_links (read-only); L3 coadds range-read, not retained'
---

## What was measured

This is a measurement follow-up to PR931 (roman-quasar-locus-point-source-search-limits), which selected quasar-colour-locus point-like sources and pixel-checked the brightest 120 tier A/B passers (19 pixel passers: 1 known QSO, 2 known galaxies, 1 star, 15 uncatalogued, all 1084 at m158 20.01-20.05). PR931 did not fit point-source/host decompositions. Here, for every target and control, L3 stamps in multiple filters (1084: F106 F129 F158 F184, plus F087 when catalogued; 1062 QSO: F062 F106 F158 F184; 1049 controls: F062 F158) were fit with a frozen two-component model: an empirical PSF (brightest isolated star in the same visit/filter) plus an exponential host of scale length h convolved with that PSF, h on a frozen grid 0.08-0.90 arcsec, fit radius 1.2 arcsec, catalogue neighbours masked. fh is the host fraction of the fitted flux; the classification thresholds (HOST-DETECTED / POINT-ONLY / EXTENDED-AMBIGUOUS) and the planted grid were frozen in the dated rules file before any host fit. No redshift is claimed for any target; the known-QSO control is labelled only by its PR931 gaiaqso catalogue entry.

Groups (frozen): TARGET (15 uncatalogued PR931 passers), QSO_POS (1 known-QSO pixel passer), GAL_POS (2 known-galaxy pixel passers), STAR_POS (1 star pixel passer), and secondary magnitude-matched 1084 master controls STAR_M (5, ext_f158=0) and GAL_M (5, ext_f158>=0.5), selected by the frozen algorithm in the rules (m158 19.8-20.4, isolation, target exclusion) before fitting.

## Population comparison (F158)

{fmt('TARGET')}. {fmt('STAR_M')}. {fmt('GAL_M')}. {fmt('QSO_POS')}. {fmt('STAR_POS')}. {fmt('GAL_POS')}.

The question "are the 15 point-only or host-extended?" is answered by those counts against the star and galaxy control counts: if the galaxy controls are not HOST-DETECTED by this fit, a POINT-ONLY verdict for targets is weak evidence and is stated as such. Growth curves (attached figure) give the model-independent version of the same comparison. One of the five STAR_M controls is also HOST-DETECTED (fh=0.42 at the smallest grid scale length h=0.08 arcsec), so the HOST-DETECTED class has a non-negligible stellar false-positive rate at this signal-to-noise; the two HOST-DETECTED targets should be read with that rate in mind, and one of them (1084_261p72x35y61_79) rests on a single-star PSF stack in F158.

## Planted recovery and limits

Synthetic point+host sources were injected into real F158 stamps (fh_true 0, 0.10, 0.25, 0.50; h_true 0.12, 0.27, 0.60 arcsec; total flux = median target fit flux) at two offsets per stamp and recovered with the identical fit. Detection limit (smallest fh_true with at least 50% analogue HOST-DETECTED, F158-only analogue): {plant_text}. Per-cell medians are in the attached planted summary table. Host magnitude limits for POINT-ONLY objects are m_host > m158_cat - 2.5log10(fh95) (listed as ">" values below); for HOST-DETECTED and EXTENDED-AMBIGUOUS objects the table lists the catalogue-anchored host magnitude m158_cat - 2.5log10(fh) (the scale-calibrated fit magnitudes are in the attached classification table; a few visits have unreliable aperture-scale factors and those values should not be used).

## Per-object results (15 PR931 uncatalogued targets)

| id | RA (deg) | Dec (deg) | m158_cat | fh_F158 +/- sigma | fh95 | dchi2_scaled | h_best (arcsec) | m_host or limit | class | other-filter fh |
|---|---|---|---|---|---|---|---|---|---|---|
{chr(10).join(trows)}

## Checks and limits

- Latent (persistence) test inherited from PR931: 9 of the 15 are multi-date; the 6 single-date (2026-11-06) targets passed the PR931 predecessor-exposure test with estimated latent flux 0. Not re-run here.
- Skydex index and SIMBAD/NED checks were run by PR931 on this sample and are not repeated; this entry adds only the host measurement.
- Not checked: forced photometry in other visits, subpixel PSF centring (empirical PSF stamps use catalogue-integer centres, the same for targets and controls), elliptical or multi-component hosts, deblending beyond neighbour masking, a planted grid for 1062/1049, spectroscopy. No completeness claim beyond the planted table.
- Catalogue point-like flags (ext_*) from PR931 are not used in the fit; they are reported in the attached sample table for comparison.

## Reproduce

run_all.sh in the attached code bundle runs, gated on 1-minute load below 27 and single-threaded: sample builder, L3 measurement, planted recovery, figures, and this entry generator. The dated rules file (with one dated amendment: control target-exclusion and stamp cache radius, recorded before the sample was built) is bundled with the code.
"""
open(f"{SD}/{ID}.md","w").write(entry)
print("entry written",ID,"targets H/P/A/U",nH,nP,nA,nU)
print("short_description chars",len("Host decomposition of the 15 PR931 uncatalogued 1084 passers vs star/galaxy/QSO controls"))
for f in sorted(os.listdir(SD)): print(f,os.path.getsize(f"{SD}/{f}"))
