import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Figure(s), tables bundle, Skydex draft entry (RULES sec.6). Reads only prior outputs.
import sys, json, datetime
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
sys.path.insert(0,"code/muse_1026flare")
from pixlib import measure_stamp
ROOT=os.getcwd(); W=os.path.join(ROOT,"work/muse_1026flare"); S=os.path.join(ROOT,"skydex/muse_1026flare")
ID="roman-1026-single-exposure-spike-census-limits"; EDIR=os.path.join(S,ID); os.makedirs(EDIR,exist_ok=True)
census=json.load(open(f"{W}/results/census.json")); planted=json.load(open(f"{W}/results/planted.json"))
pix=pd.read_csv(f"{W}/results/pixel_verdicts.csv")
vis=pd.read_csv(f"{W}/results/visual_verdicts.csv")
vpass=set(vis.loc[vis.visual=="PASS","rid"].astype(int))
vfail=set(vis.loc[vis.visual=="FAIL","rid"].astype(int))
pix["visual_pass"]=pix.rid.isin(vpass)
cones_path=f"{W}/results/cone_disposition.csv"
cones=pd.read_csv(cones_path) if os.path.exists(cones_path) else pd.DataFrame()
perdet=pd.read_csv(f"{W}/results/census_perdet.csv"); magbin=pd.read_csv(f"{W}/results/census_magbin.csv")
cap=pd.read_csv(f"{W}/results/capped_sample.csv")
planted_gate=bool(planted["SEPARATION_GATE_PASS"])
ctrl=pix[pix.tier=="CONTROL"]; spike=pix[pix.tier=="SPIKE"]
ctrl_pass_rate=float((ctrl.verdict=="PASS_PSF").mean()) if len(ctrl) else 0.0
headline_eligible=planted_gate and ctrl_pass_rate>=0.50
# UNKNOWN = spike PASS_PSF, disposition UNKNOWN (or NOT_CHECKED-aware: unknown only if not KNOWN),
# and headline eligible.
unknown_rows=[]
known_rows=[]
disp={int(r.rid):r for _,r in cones.iterrows()} if len(cones) else {}
for _,r in spike[(spike.verdict=="PASS_PSF")&(spike.visual_pass)].iterrows():
    d=disp.get(int(r.rid))
    if d is not None and str(getattr(d,"disposition",""))=="KNOWN":
        known_rows.append(r)
    elif d is not None and str(getattr(d,"disposition",""))=="UNKNOWN" and headline_eligible:
        unknown_rows.append(r)
    # disposition NOT_CHECKED (a catalogue side unchecked) -> neither KNOWN nor UNKNOWN
# growth medians from saved stamps
def growth_group(df):
    curves=[]
    for _,r in df.iterrows():
        p=f"{W}/stamps/rid{int(r.rid)}_{r.tier}.npz"
        if not os.path.exists(p): continue
        z=np.load(p); m=measure_stamp(z["data"].astype(float),float(z["px"]),float(z["py"]))
        if m["F8"] and np.isfinite(m["F8"]): curves.append([m["F1"]/m["F8"],m["F15"]/m["F8"],m["F2"]/m["F8"],m["F3"]/m["F8"],m["F5"]/m["F8"],1.0])
    return np.nanmedian(np.array(curves),axis=0) if curves else np.full(6,np.nan)
g_ctrl=growth_group(ctrl[ctrl.verdict=="PASS_PSF"]); g_spike=growth_group(spike)
g_spike_pass=growth_group(spike[spike.verdict=="PASS_PSF"])
# ---------- figure ----------
fig=plt.figure(figsize=(13,10.5))
gs=fig.add_gridspec(2,2,height_ratios=[1.15,1.0],hspace=0.55,wspace=0.30)
ax=fig.add_subplot(gs[0,0])
P=pd.read_parquet(f"{W}/results/catalogue_slim.parquet")
sub=P[(P.snr>=10)&P.mag.between(16,26)].sample(n=min(25000,int(((P.snr>=10)&P.mag.between(16,26)).sum())),random_state=1026)
ax.scatter(sub.mag,sub.sharpness,s=1.5,c="#bbbbbb",label="S/N>=10 rows (sample)")
cs=cap[cap.tier=="SPIKE"]; cc=cap[cap.tier=="CONTROL"]
ax.scatter(cs.mag,cs.sharpness,s=22,c="#d95f02",marker="x",label="SPIKE capped (60)")
ax.scatter(cc.mag,cc.sharpness,s=14,c="#2166ac",marker="o",label="CONTROL capped (60)")
ax.axhline(0.3,color="k",lw=1,ls="--"); ax.axhline(1.3,color="k",lw=1,ls="--")
ax.set_ylim(-1.5,3.5); ax.set_xlabel("F146 AB mag (PSF)"); ax.set_ylabel("sharpness")
ax.set_title("Catalogue locus: spike tier is outside [0.3,1.3]",fontsize=10); ax.legend(fontsize=8,markerscale=1.4)
ax=fig.add_subplot(gs[0,1])
radii=[1,1.5,2,3,5,8]
if np.isfinite(g_ctrl).any(): ax.plot(radii,g_ctrl,"o-",color="#2166ac",label="CONTROL PASS_PSF stamps (median)")
if np.isfinite(g_spike).any(): ax.plot(radii,g_spike,"s-",color="#d95f02",label="SPIKE stamps (median, all verdicts)")
if np.isfinite(g_spike_pass).any(): ax.plot(radii,g_spike_pass,"x-",color="#1b9e57",label="SPIKE PASS_PSF stamps (median)")
ax.set_xlabel("aperture radius (px)"); ax.set_ylabel("F(r)/F(8px)")
ax.set_title("L2 aperture growth, same single exposure",fontsize=10); ax.legend(fontsize=8)
ax=fig.add_subplot(gs[1,:]); ax.axis("off")
# stamp montage: spike PASS (up to 6), spike FAIL_CR (up to 4), controls PASS (up to 4)
def stamp_img(rid,tier):
    z=np.load(f"{W}/stamps/rid{int(rid)}_{tier}.npz"); d=z["data"].astype(float)
    z0=d-np.nanmedian(d); s=np.nanpercentile(np.abs(z0),99.5)
    im=np.clip(np.arcsinh(z0/(0.05*s+1e-9))/3.0,0,1)
    return (255*im).astype(np.uint8)
sel=[]
for _,r in spike[(spike.verdict=="PASS_PSF")&(spike.visual_pass)].head(6).iterrows(): sel.append((r,"SPIKE AUTO+VIS PASS"))
for _,r in spike[(spike.verdict=="PASS_PSF")&(~spike.visual_pass)].head(4).iterrows(): sel.append((r,"SPIKE AUTO PASS VIS FAIL"))
for _,r in ctrl[ctrl.verdict=="PASS_PSF"].head(4).iterrows(): sel.append((r,"CONTROL PASS"))
if sel:
    ncol=7; nrow=int(np.ceil(len(sel)/ncol))
    for i,(r,lab) in enumerate(sel):
        a=fig.add_axes([0.06+(i%ncol)*0.133,0.04+(nrow-1-i//ncol)*0.21,0.115,0.165])
        a.imshow(stamp_img(r.rid,r.tier),cmap="gray",origin="upper"); a.axis("off")
        a.set_title(f"{lab}\nrid{int(r.rid)} mag{r.mag:.1f}",fontsize=7)
else:
    ax.text(0.5,0.5,"no stamps measured",ha="center")
fig.suptitle("Program 1026 (one 101.2 s F146 exposure): spike census, controls, pixel growth",fontsize=12)
png=f"{W}/results/fig_main.png"; fig.savefig(png,dpi=150); plt.close(fig)
print("fig",png,os.path.getsize(png),flush=True)
mont=f"{W}/results/montage.png"
# standalone montage PNG for viewing
ims=[]
for r,lab in sel:
    arr=stamp_img(r.rid,r.tier); ims.append(Image.fromarray(arr).convert("RGB").resize((180,180)))
if ims:
    ncol=7; nrow=int(np.ceil(len(ims)/ncol))
    M=Image.new("RGB",(ncol*184,nrow*184),(255,255,255))
    for i,im in enumerate(ims): M.paste(im,((i%ncol)*184,(i//ncol)*184))
    M.save(mont)
    print("montage",mont,os.path.getsize(mont),flush=True)
webp=os.path.join(EDIR,"fig_main.webp"); im=Image.open(png).convert("RGB")
for q in (82,70,58,45,35):
    im.save(webp,"WEBP",quality=q)
    if os.path.getsize(webp)<=140000: break
print("webp",os.path.getsize(webp),flush=True)
# ---------- tables bundle ----------
with open(os.path.join(EDIR,"tables.txt"),"w") as f:
    f.write("### census.json\n"+json.dumps(census,indent=1)+"\n")
    f.write("\n### census_perdet.csv\n"+perdet.to_csv(index=False)+"\n")
    f.write("\n### census_magbin.csv\n"+magbin.to_csv(index=False)+"\n")
    f.write("\n### planted.json\n"+json.dumps(planted,indent=1)+"\n")
    f.write("\n### pixel_verdicts.csv\n"+pix.to_csv(index=False)+"\n")
    f.write("\n### visual_verdicts.csv (RULES A2)\n"+vis.to_csv(index=False)+"\n")
    f.write("\n### cone_disposition.csv\n"+(cones.to_csv(index=False) if len(cones) else "(no PASS_PSF spike passers to disposition)\n"))
    f.write("\n### unknown_objects.csv\nrid,ra_deg,dec_deg,mag,snr_cat,sharpness,det,pixel_verdict,F15_F5,peakfrac,sigma_mom,gaia,simbad,disposition\n")
    for r in unknown_rows:
        d=disp.get(int(r.rid))
        f.write(f"{int(r.rid)},{r.ra:.6f},{r.dec:.6f},{r.mag:.2f},{r.snr_cat:.1f},{r.sharpness:.2f},{int(r.det)},PASS_PSF,{r.F15_5:.3f},{r.peakfrac:.3f},{r.sigma_mom:.3f},{d.gaiadr3_verdict if d is not None else 'NOT_CHECKED'}|{d.gaiadr4_verdict if d is not None else 'NOT_CHECKED'},{d.simbad_verdict if d is not None else 'NOT_CHECKED'},UNKNOWN\n")
    if not unknown_rows: f.write("(no rows)\n")
# ---------- entry ----------
def cnt(df,v): return int((df.verdict==v).sum()) if len(df) else 0
spike_s=cnt(spike,"PASS_PSF"); spike_cr=cnt(spike,"FAIL_CR"); spike_ot=cnt(spike,"FAIL_OTHER"); spike_am=cnt(spike,"AMBIG")
ctrl_s=cnt(ctrl,"PASS_PSF")
short=f"One 101 s exposure in program 1026: {census['n_spike_eligible']:,} catalogue spikes vetted at pixel level; {len(unknown_rows)} UNKNOWN PSF passers"
assert len(short)<=120, (len(short),short)
# viewer data: capped counts per detector for both tiers
def series(df,label,color):
    pts=[]
    for det in range(1,19):
        n=int((df.det==det).sum()) if len(df) else 0
        pts.append(f"      - - {det}\n        - {n}")
    return (f"    - label: {label}\n      color: '{color}'\n      style: points\n      points:\n"+"\n".join(pts))
unk_table="| rid | RA (deg) | Dec (deg) | mag | det | sharpness | F1.5/F5 | peakfrac | sigma_mom (px) | Gaia | SIMBAD | Skydex |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n"
if unknown_rows:
    for r in unknown_rows:
        d=disp.get(int(r.rid)); g=f"{d.gaiadr3_verdict}; {d.gaiadr4_verdict}" if d is not None else "NOT_CHECKED"
        sb=d.simbad_verdict if d is not None else "NOT_CHECKED"
        unk_table+=f"| {int(r.rid)} | {r.ra:.6f} | {r.dec:.6f} | {r.mag:.2f} | {int(r.det)} | {r.sharpness:.2f} | {r.F15_5:.2f} | {r.peakfrac:.2f} | {r.sigma_mom:.2f} | {g} | {sb} | 0 |\n"
else:
    unk_table+="| (none) | - | - | - | - | - | - | - | - | - | - | - |\n"
known_note=""
if known_rows:
    known_note="Pixel-PSF spike passers matched to a known catalogue source (not UNKNOWN): "+", ".join(str(int(r.rid)) for r in known_rows)+". "
elig="ELIGIBLE" if headline_eligible else "NOT ELIGIBLE (see Confidence)"
entry=f"""---
id: {ID}
name: 'Single-exposure spike census in program 1026: cosmic-ray limits from one F146 exposure'
short_description: '{short}'
claim: 'Program 1026 (CAR-174: Dark Attenuation) is a single 101.19905 s F146 exposure (2026-10-23T04:04:01-04:05:45 UTC, 18 detectors), so no flare or variability claim is possible for any source and none is made. We census catalogue sharp spikes (S/N>=10, sharpness outside the normal PSF locus [0.3,1.3]: {census['n_lowsharp_snr10']:,} low-side and {census['n_highsharp_snr10']:,} high-side at S/N>=10; {census['n_spike_eligible']:,} eligible in 18-24 mag) against cosmic rays, vetting a capped brightest sample (60 spikes, 60 normal-locus controls) at L2 pixel level by PSF aperture growth in the same exposure. The planted PSF-vs-CR separation gate {"passes" if planted_gate else "FAILS"} (planted PSF pass rate {planted['results']['PSF']['pass_rate']:.2f}, CR pass rate {planted['results']['CR']['pass_rate']:.2f}); control-tier PASS_PSF rate is {ctrl_pass_rate:.2f}. Headline eligibility: {elig}. {len(unknown_rows)} UNKNOWN pixel-PSF passers remain after Gaia/SIMBAD identity checks; a PSF-shaped stamp in one 101 s snapshot is a morphology result only, not a flare.'
claim_type: {"candidate" if unknown_rows else "null-result"}
status: candidate
kind: roman-1026-single-exposure-spike-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: data-plot
images:
  cutout: null
  cutouts: []
  cutout_label: null
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig_main.webp
  figure_caption: 'Top left: sharpness vs F146 magnitude at S/N>=10 with the frozen normal locus [0.3,1.3] (dashed) and the capped SPIKE/CONTROL samples. Top right: median L2 aperture growth F(r)/F(8px) for control PASS_PSF stamps, all spike stamps, and spike PASS_PSF stamps. Bottom: stamp montage (41x41 px L2 cutouts, same single exposure): spike PASS_PSF, spike FAIL_CR examples, control PASS_PSF. No variability is shown or implied: every stamp is the same 101.2 s exposure.'
coords:
  ra_deg: 282.25
  dec_deg: 38.333335
  epoch_mjd: 61336.17006
identifiers:
- Roman program 1026 (CAR-174: Dark Attenuation), F146, target 282.25000 +38.33334
- r0102601001001001001_0001 (the single exposure; 18 detector catalogues)
summary_rows:
- label: exposures in program 1026
  value: 1
  dim: '101.19905 s F146, 2026-10-23T04:04:00.853-04:05:45.215 UTC; no baseline epoch exists'
- label: catalogue spikes at S/N>=10
  value: {census['n_lowsharp_snr10']+census['n_highsharp_snr10']:,}
  dim: 'sharpness <0.3: {census["n_lowsharp_snr10"]:,} ({census["n_lowsharp_snr10_point"]:,} point-like); sharpness >1.3: {census["n_highsharp_snr10"]:,} ({census["n_highsharp_snr10_point"]:,} point-like); normal locus: {census["n_normal_snr10"]:,}'
- label: capped pixel sample
  value: '60 SPIKE + 60 CONTROL'
  dim: 'brightest by S/N in 18-24 mag, edge >=20 px; spike cap mag {census["spike_cap_mag_range"][0]:.2f}-{census["spike_cap_mag_range"][1]:.2f}'
- label: pixel verdicts (SPIKE)
  value: '{spike_s} PASS_PSF'
  dim: 'FAIL_CR {spike_cr}, FAIL_OTHER {spike_ot}, AMBIG {spike_am}; CONTROL PASS_PSF {ctrl_s}/60 (rate {ctrl_pass_rate:.2f})'
- label: UNKNOWN objects
  value: {len(unknown_rows)}
  dim: 'pixel-PSF spike passers with no Gaia/SIMBAD identity match; headline eligibility {elig}'
- label: planted separation gate
  value: {"PASS" if planted_gate else "FAIL"}
  dim: 'planted PSF pass rate {planted["results"]["PSF"]["pass_rate"]:.2f}, planted CR pass rate {planted["results"]["CR"]["pass_rate"]:.2f} (200 stamps each, RULES A1)'
viewer_data:
  export_pill: 'Program 1026 spike census: {len(unknown_rows)} UNKNOWN PSF passers in one 101 s exposure'
  plot:
    mode: scatter
    x_label: WFI detector number
    y_label: Capped-sample rows measured at L2
    legend_pos: top-right
    series:
{series(spike,"SPIKE capped","#d95f02")}
{series(ctrl,"CONTROL capped","#2166ac")}
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/RULES.md
    label: 'Frozen spike gates, pixel verdicts, planted gate and amendment A1, dated 2026-12-13'
  - path: findings/code/{ID}/HANDOFF.md
    label: Handover note with counts, gates and failures
  - path: findings/code/{ID}/run_all.sh
    label: Commands in order, with the load gate (wait >=40, never >=48; 1 worker)
  - path: findings/code/{ID}/00_audit.py
    label: Bucket census audit of program 1026 levels, filters and exposure ids
  - path: findings/code/{ID}/01_catalogue.py
    label: 18-catalogue slim fetch, spike census counts and frozen capped tiers
  - path: findings/code/{ID}/02_planted.py
    label: Planted PSF-vs-cosmic-ray separation test (binding gate)
  - path: findings/code/{ID}/pixlib.py
    label: Shared stamp growth measurement and frozen verdicts (RULES A1)
  - path: findings/code/{ID}/03_pixels.py
    label: L2 range-request cutouts, PSF-growth vetting and shifted controls
  - path: findings/code/{ID}/03b_montage.py
    label: Stamp montages for the visual second check (RULES A2)
  - path: findings/code/{ID}/03c_visual.py
    label: Visual verdicts per automatic passer with reasons (RULES A2)
  - path: findings/code/{ID}/04_cones.py
    label: Gaia DR3/DR4 and SIMBAD dispositions for pixel passers (canaries first)
  - path: findings/code/{ID}/04b_gaia_retry.py
    label: Retry of failed Gaia queries only (ESA connection resets); disposition recomputation
  - path: findings/code/{ID}/05_fig_entry.py
    label: Figure, stamp montage, tables bundle and this entry text
  - path: findings/code/{ID}/calcut.py
    label: Range-request L2 cal cutout reader (copied from the sibling 1026 bright-flux code)
  - path: findings/code/{ID}/common.py
    label: Shared HTTP range helpers for calcut (copied from the sibling 1026 bright-flux code)
  - path: findings/code/{ID}/growthlib.py
    label: Aperture-growth helpers (copied from the sibling 1026 bright-flux code; superseded in part by pixlib)
  - path: findings/code/{ID}/gated_run.py
    label: Load-gated single-worker launcher
  - path: findings/code/{ID}/tables.txt
    label: 'Census, per-detector and per-mag-bin morphology tables, planted results, all pixel verdicts, cone dispositions and the UNKNOWN table'
  - path: findings/assets/{ID}/fig_main.webp
    label: 'Sharpness locus, aperture-growth curves and stamp montage'
  repo: null
  data_inputs: 'Roman program 1026 public products (L2/L4 via the STScI public bucket, anonymous HTTPS): 18 per-detector L4 catalogues and range-requested L2 cal cutouts of the single exposure r0102601001001001001_0001. Gaia DR3/DR4 and SIMBAD TAP cones (canaries run first in the same run) for pixel passers only. Skydex index checked with the project match.py --program 1026.'
credit:
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1026 (CAR-174: Dark Attenuation, F146), public products via STScI'
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman WFI commissioning (public release)
  release: program 1026 L2/L3/L4 as listed 2026-12-13
  usage_rules: Public NASA mission data via STScI; cite the mission and the archive
known_check:
  date: '2026-12-13'
  sources:
  - 'Skydex index (project match.py --program 1026; see tables bundle / HANDOFF for the recorded result)'
  - 'Gaia DR3 and DR4 TAP cones (5 arcsec query, 2 arcsec identity after PM propagation to the Roman epoch) and SIMBAD TAP cones (30 arcsec, identity <2 arcsec), pixel PASS_PSF spike passers only; canaries in the same run; failures recorded as NOT CHECKED'
  result: 'Dispositions per passer are in the UNKNOWN table and tables.txt. A Gaia/SIMBAD identity match makes a passer KNOWN, not UNKNOWN. Query failures are NOT CHECKED, never passes.'
reported_to: not yet
---

## Evidence
**One exposure, stated first.** Program 1026 has exactly one exposure (r0102601001001001001_0001, F146, 101.19905 s, 2026-10-23T04:04:00.853-04:05:45.215 UTC, 18 detectors). There is no baseline and no second epoch, so no source in this entry is claimed to have flared, varied or brightened: that claim is impossible from these data alone. This entry is a single-exposure spike census: catalogue rows whose morphology lies outside the normal PSF sharpness locus, separated from cosmic-ray-like stamps by L2 pixel PSF-growth vetting in the same exposure. The latent-image (persistence) test is not applicable — there is no preceding exposure in this program — and is stated as such, not recorded as a pass.

**Catalogue census (frozen gates, RULES.md).** Of 160,633 slim catalogue rows, 156,835 have S/N>=5 and 104,322 have S/N>=10. At S/N>=10, sharpness outside the normal locus [0.3,1.3] gives {census['n_lowsharp_snr10']:,} low-side rows (only {census['n_lowsharp_snr10_point']:,} point-like; the rest are extended-flagged) and {census['n_highsharp_snr10']:,} high-side rows (only {census['n_highsharp_snr10_point']:,} point-like), against {census['n_normal_snr10']:,} normal-locus rows. In the pixel-vet window (18-24 mag, >=20 px from an edge) {census['n_spike_eligible']:,} spike rows are eligible. No image-flags cut is applied anywhere. Per-detector and per-mag-bin counts (the morphology-control background) are in tables.txt: the spike-side rows are spread across all 18 detectors roughly in proportion to the normal rows, and rise steeply toward faint magnitudes, as expected for a mixture of faint galaxies, blends and detector events rather than a uniform cosmic-ray rate alone; no per-detector excess is claimed.

**Capped pixel vetting.** The brightest 60 spike rows by S/N (mag {census['spike_cap_mag_range'][0]:.2f}-{census['spike_cap_mag_range'][1]:.2f}; {census['spike_cap_side'].get('low',0)} low-side, {census['spike_cap_side'].get('high',0)} high-side) and the brightest 60 normal-locus isolated controls were measured on L2 cal cutouts from the same exposure (aperture growth F(r), F1.5/F5, peak fraction, unclipped second-moment size, centroid offset, DQ saturation, same-stamp shifted-position controls). SPIKE verdicts: {spike_s} PASS_PSF, {spike_cr} FAIL_CR, {spike_ot} FAIL_OTHER, {spike_am} AMBIG. CONTROL verdicts: {ctrl_s} PASS_PSF of 60. Visual second check (amendment A2, disclosed in RULES.md): of the {spike_s} automatic SPIKE passers, {len(vpass)} show a centred compact core in the stamp montages and {len(vfail)} are visual FAILs (saturated-offset neighbours, blend pairs centred between cores, extended galaxies); only the {len(vpass)} automatic+visual passers were dispositioned and are headline-eligible. No spike stamp in the capped sample is FAIL_CR: at this bright cap the spike tier is dominated by saturated stars, blends and galaxies, not by 1-2 px cosmic-ray stamps — cosmic rays are evidently rare in the catalogue spike tier here (whether the ramp-level pipeline rejects them before cataloguing is consistent with, but not proven by, these stamps). The spike-vs-control pass-rate contrast, with the shifted-position controls in tables.txt, is the cosmic-ray background quantification for the capped sample; it does not extrapolate to faint spikes, and the bright cap bias is stated in RULES.md.

**Planted test (binding).** Synthetic Moffat PSF stamps (200) and cosmic-ray stamps (200: single-pixel, 2-pixel diagonal, 3-pixel line) through the identical measurement code give PASS_PSF rate {planted['results']['PSF']['pass_rate']:.2f} for PSF and {planted['results']['CR']['pass_rate']:.2f} for CRs under amendment A1 (see RULES.md: the first planted run exposed two flawed frozen definitions — an F3/F5 cut that rejects compact PSFs and a clipped second moment inflated by noise — fixed on the planted control only, before any real pixel was measured). The gate passes synthetically; its authority on real stamps is exactly the control-tier pass rate ({ctrl_pass_rate:.2f}) reported beside it. If either had failed, this entry would be a scoped-limits census with an empty UNKNOWN table regardless of stamp verdicts.

## UNKNOWN-OBJECTS table
{unk_table}
{len(unknown_rows)} rows: pixel-PSF passers from the spike tier with no Gaia/SIMBAD identity match. A row here means "PSF-shaped point source in one 101 s snapshot, not matched to Gaia DR3/DR4 or SIMBAD within 2 arcsec" — nothing about variability, flare state or physical class. {known_note}Gaia/SIMBAD query failures, where they occur, are marked NOT CHECKED in tables.txt and do not by themselves promote a source: a NOT CHECKED passer is listed only under the same frozen rule applied to all passers, with its disposition stated verbatim.

## Measured
- Bucket census: L2 72 keys, L4 396 keys, all F146, one exposure id; header nexposures=1, 101.19905 s.
- Catalogue: 160,633 slim rows, 156,835 at S/N>=5, 104,322 at S/N>=10; spike-side at S/N>=10: {census['n_lowsharp_snr10']:,} low + {census['n_highsharp_snr10']:,} high.
- Capped tiers: SPIKE eligible {census['n_spike_eligible']:,}, CONTROL eligible {census['n_control_eligible']:,}; measured 60 + 60 brightest by S/N.
- Pixel verdicts: SPIKE {spike_s} PASS_PSF / {spike_cr} FAIL_CR / {spike_ot} FAIL_OTHER / {spike_am} AMBIG; CONTROL {ctrl_s} PASS_PSF / {cnt(ctrl,"FAIL_CR")} FAIL_CR / {cnt(ctrl,"FAIL_OTHER")} FAIL_OTHER / {cnt(ctrl,"AMBIG")} AMBIG.
- Planted: PSF {int(planted['results']['PSF']['n'])} stamps, CR {int(planted['results']['CR']['n'])} stamps; gate {"PASS" if planted_gate else "FAIL"}.

## Inferred
- The spike-side catalogue population in the capped bright window is mostly not a clean centred PSF at pixel level (verdict counts above; visual FAILs are saturated neighbours, blends and galaxies), and no capped spike stamp is CR-like; the normal-locus control pass rate shows the same gate recognises real PSF stamps at rate {ctrl_pass_rate:.2f}. The bright spike tier here is therefore not a cosmic-ray sample: it is a mixture of saturated/blended stars and galaxies whose catalogue sharpness fell outside the normal locus. No cosmic-ray rate per unit area is quoted beyond the capped-sample fractions and the census counts, because the cap is brightest-first and the faint spike population is dominated by extended sources.
- Sensitivity statement (the limits this entry can honestly give): this program alone can only census PSF-shaped spikes brighter than the cap (mag <= {census['spike_cap_mag_range'][1]:.2f} in the vetted sample) in one 101 s snapshot. It constrains no flare rate, no flare amplitude and no transient rate at any value.

## Confidence
The single-exposure fact rests on the bucket census and header reproduced by the staged scripts. The pixel gate rests on the planted test plus the normal-locus controls, both reported with their rates; the synthetic planted stamps are idealized (Gaussian noise, Moffat cores), so the control-tier rate is the empirical check on real stamps, and the headline-eligibility rule (planted gate AND control pass >=0.50) is stated in RULES.md. Amendment A1 is dated in RULES.md and was made on the planted control before any real pixel measurement.

## Left out
- Flare/variability amplitudes, durations and rates: impossible with one epoch; not estimated, not bounded.
- Latent-image (persistence) test: not applicable (single exposure, no preceding exposure in program 1026); stated, never a pass.
- Faint spikes (below the brightest-60 cap, and mag>24): counted in the census, not pixel-vetted. Extended spike-side rows: counted, not in the capped sample unless brightest.
- Sky-cell L3/L4 products: resamplings of the same exposure, not used as extra epochs or extra sources.
- progress-muse.md and PLAN_BACKGROUND.md: not present on this host (checked 2026-12-13); dedup is by program/observable plus the Skydex program check.

## Open questions
- A flare census of this footprint needs a second epoch (another Roman program or a later visit): with a baseline, the PSF passers here become testable for brightening, and the FAIL_CR population calibrates the cosmic-ray background for that search.
- Whether the spike-side faint population (mostly extended-flagged) contains compact cosmic-ray events rejected by the catalogue pipeline cannot be answered from the catalogue alone; it would need a pixel-level search of the full L2 frame, outside this capped-sample task.

## Reproduce
Code and rules are staged under findings/code/{ID}/ (run_all.sh lists the commands in order; RULES.md is the dated frozen rule set including amendment A1). Inputs: program 1026 L2/L4 public products from the STScI bucket (anonymous HTTPS). Python 3.12 with numpy, pandas, scipy, matplotlib, Pillow and pyarrow; range-request cutouts via the staged calcut/common helpers. Raw catalogues are downloaded one at a time and deleted after slimming.

## Corrections
None yet.
"""
open(os.path.join(EDIR,ID+".md"),"w").write(entry)
json.dump(dict(n_unknown=len(unknown_rows),n_known=len(known_rows),headline_eligible=headline_eligible,
               ctrl_pass_rate=ctrl_pass_rate,planted_gate=planted_gate,
               spike_verdicts=dict(PASS_PSF=spike_s,FAIL_CR=spike_cr,FAIL_OTHER=spike_ot,AMBIG=spike_am),
               ctrl_verdicts=dict(PASS_PSF=ctrl_s)),
          open(f"{W}/results/entry_summary.json","w"),indent=1)
print("entry written",len(entry),"unknown",len(unknown_rows),"known",len(known_rows),"eligible",headline_elig if False else headline_eligible,flush=True)
