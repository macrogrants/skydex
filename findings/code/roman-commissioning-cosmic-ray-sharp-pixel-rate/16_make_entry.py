import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
import numpy as np, pandas as pd
ID="roman-commissioning-cosmic-ray-sharp-pixel-rate"
df=pd.read_csv("work/muse_cosmicrate/per_detexp.csv")
perdet=pd.read_csv("work/muse_cosmicrate/per_detector_program.csv")
cat=pd.read_csv("work/muse_cosmicrate/catrows.csv")
plant=pd.read_csv("work/muse_cosmicrate/planted.csv")
jump=pd.read_csv("work/muse_cosmicrate/jumpsplit.csv")
jagg=jump.groupby(["prog","kind","sigbin"])[["n","jump"]].sum().reset_index()
stats={}
for prog in [1049,1084]:
    g=df[df.prog==prog]; N=int(g.n_real_clean.sum()); I=int(g.n_inv_clean.sum()); A=float((g.area_pix*g.exptime).sum())
    jr=int(jagg[(jagg.prog==prog)&(jagg.kind=="real")].jump.sum()); ji=int(jagg[(jagg.prog==prog)&(jagg.kind=="inv")].jump.sum())
    sb=np.zeros(4,int); ib=np.zeros(4,int)
    for s,t in zip(g.sig_bins,g.inv_sig_bins):
        sb+=np.array([int(x) for x in str(s).split(";")]); ib+=np.array([int(x) for x in str(t).split(";")])
    stats[prog]=dict(N=N,I=I,net=N-I,err=float(np.sqrt(N+I)),A=A,raw_per=N/len(g),raw_err=float(np.sqrt(N))/len(g),
      net_rate=(N-I)/A*1e6,net_err=float(np.sqrt(N+I))/A*1e6,jr=jr,ji=ji,sb=sb,ib=ib,ndetexp=len(g),
      exptime=float(g.exptime.iloc[0]),jumpfrac=jr/max(N,1),invjumpfrac=ji/max(I,1))
catst={}
for prog in [1049,1084]:
    g=cat[cat.prog==prog]; R=int(g.nrows_xy.sum())
    catst[prog]=dict(rows=R,le2=int(g.rows_le2.sum()),le5=int(g.rows_le5.sum()),le2s=int(g.rows_le2_shift.sum()),le5s=int(g.rows_le5_shift.sum()),
      kept=int(g.nkept.sum()),cle1=int(g.clusters_le1_of_rows.sum()))
    catst[prog]["f2"]=catst[prog]["le2"]/R; catst[prog]["f5"]=catst[prog]["le5"]/R
    catst[prog]["f2s"]=catst[prog]["le2s"]/R; catst[prog]["f5s"]=catst[prog]["le5s"]/R
# tables.txt bundle
lines=[]
def sec(name): lines.append("### "+name)
sec("headline_by_program.csv (from per_detexp.csv)"); lines.append(pd.DataFrame([dict(prog=p,**{k:v for k,v in s.items() if k not in ("sb","ib")}) for p,s in stats.items()]).to_string(index=False))
sec("sig_bins_by_program.csv"); 
for p,s in stats.items(): lines.append(f"prog {p} real sigbins 12-20/20-40/40-100/>100 = {s[chr(115)+chr(98)].tolist()} inv = {s[chr(105)+chr(98)].tolist()}")
sec("per_detector_program.csv"); lines.append(perdet.to_string(index=False))
sec("catrows_by_detexp.csv"); lines.append(cat.to_string(index=False))
sec("planted.csv (pilot P2, deep wfi01, 40 positions per cell)"); lines.append(plant.to_string(index=False))
sec("summary2.txt"); lines.append(open("work/muse_cosmicrate/summary2.txt").read() if os.path.exists("work/muse_cosmicrate/summary2.txt") else "")
sec("per_detexp_counts.csv"); lines.append(df.to_string(index=False))
open("work/muse_cosmicrate/results/tables.txt","w").write("\n".join(lines)+"\n")
open("work/muse_cosmicrate/results/entry_id.txt","w").write(ID+"\n")
print("tables written", os.path.getsize("work/muse_cosmicrate/results/tables.txt"))
for p,s in stats.items(): print(p,s["N"],s["I"],s["net"],round(s["net_rate"],4),"+-",round(s["net_err"],4),"jumpfrac",round(s["jumpfrac"],3))
for p,c in catst.items(): print(p,c)
A=stats[1049]; B=stats[1084]; CA=catst[1049]; CB=catst[1084]
det01=perdet[(perdet.prog==1084)&(perdet.det==1)].iloc[0]
det10_1049=perdet[(perdet.prog==1049)&(perdet.det==10)].iloc[0]
med1084=float(perdet[perdet.prog==1084].rate_net_per1e6.median())
g=df[df.prog==1084]; gx=g[g.det!=1]; net_ex1=int(gx.n_real_clean.sum()-gx.n_inv_clean.sum()); A_ex1=float((gx.area_pix*gx.exptime).sum()); rate_ex1=net_ex1/A_ex1*1e6
dnu1049=int(df[df.prog==1049].dnu_peak.sum()); dnu1084=int(df[df.prog==1084].dnu_peak.sum())
series1049=",".join([str([int(r.det),round(float(r.rate_net_per1e6),4)]) for r in perdet[perdet.prog==1049].sort_values("det").itertuples()])
series1084=",".join([str([int(r.det),round(float(r.rate_net_per1e6),4)]) for r in perdet[perdet.prog==1084].sort_values("det").itertuples()])
factor=A["net_rate"]/B["net_rate"]
md=f"""---
id: {ID}
name: "Roman commissioning L2: sharp single-pixel excess (cosmic-ray-like) rate census in 72 detector-exposures, by program, detector and DQ flag"
short_description: "Sharp single-pixel excess census in 72 Roman L2 detector-exposures: rates by program, detector and DQ flag"
claim: 'Sharp single-pixel excess census in 72 Roman L2 detector-exposures (1049 F158 60 s and 1084 F158 294 s): net (real minus inverted) rates are 0.0357+-0.0016 (1049) and 0.0056+-0.0003 (1084) kept events per 10^6 pixel-seconds, not pooled because per-second rates differ 6.4x with read-pattern-dependent residuals rather than incident cosmic-ray flux; JUMP_DET recovery is 70.9% (1049) vs 5.8% (1084), and 1.38%/0.45% of catalogue rows lie within 2 px of a kept event.'
claim_type: measurement
status: candidate
kind: cosmic-ray-sharp-pixel-rate-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-12"
viewer: data-plot
images:
  cutout: null
  cutouts:
  - src: findings/assets/{ID}/per_detector.webp
    label: "Net (real minus inverted) kept sharp single-pixel events per 10^6 pixel-seconds by WFI detector, programs 1049 (60 s exposures, blue) and 1084 (294 s, orange). Errors are Poisson sqrt(N_real+N_inv). Detector 10 is negative in both programs pooled here per program; detector 1 in 1084 is the deep-field outlier."
  - src: findings/assets/{ID}/sig_bins.webp
    label: "Kept clusters by peak significance bin (36 detector-exposures per program): real vs inverted control, log counts. The 1049 excess is confined to sig 12-40; the 1084 excess extends to sig 40-100."
  crosshair: false
  fov_arcsec: null
  scale_label: "Detector-pixel census; no sky field of view"
  figure: findings/assets/{ID}/per_detector.webp
  figure_caption: "Per-detector net sharp-event rates. Rates differ by program configuration (exposure time and resultant count) and scatter far beyond Poisson errors between detectors; there is no single detector-independent number in these data."
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1049
- Roman WFI program 1084
summary_rows:
- label: "1049 F158 60.087 s (36 det-exp): kept sharp events"
  value: "{A["N"]} real, {A["I"]} inverted, net {A["net"]}"
  dim: "net rate {A["net_rate"]:.4f} +- {A["net_err"]:.4f} per 10^6 pixel-s; JUMP_DET on {A["jumpfrac"]:.1%} of real kept events"
- label: "1084 F158 294.110 s (36 det-exp): kept sharp events"
  value: "{B["N"]} real, {B["I"]} inverted, net {B["net"]}"
  dim: "net rate {B["net_rate"]:.4f} +- {B["net_err"]:.4f} per 10^6 pixel-s; JUMP_DET on {B["jumpfrac"]:.1%} of real kept events"
- label: "Catalogue rows with a kept event within 2 px (first-cycle det-exp)"
  value: "1049: {CA["f2"]:.2%} of rows; 1084: {CB["f2"]:.2%}"
  dim: "shifted (+50,+50 px) control: {CA["f2s"]:.3%} and {CB["f2s"]:.3%}"
- label: "Planted single-pixel recovery (pilot, deep wfi01)"
  value: "sig 12: 7/40; sig 20: 39/40; sig 40: 39/40"
  dim: "equal-brightness pair and triple plantings: 0/40 at all sig (rejected by the sharpness cuts, see Limitations)"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049 and 1084 (L2 calibrated detector images and L4 catalogues); data processed by the Roman Science Operations Center at STScI (MAST)."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049 and 1084 (L2 _cal.asdf detector images, roman/data SCI, roman/err, roman/dq; L4 _cat.parquet for the catalogue test)
  release: First public commissioning release (bucket listing of 2026-12-09)
viewer_data:
  export_pill: "Net sharp single-pixel rates per 10^6 pixel-s: 1049 (60 s) {A["net_rate"]:.4f}, 1084 (294 s) {B["net_rate"]:.4f}; DQ JUMP recovery {A["jumpfrac"]:.0%} vs {B["jumpfrac"]:.0%}"
  plot:
    mode: scatter
    x_label: WFI detector number
    y_label: Net sharp events per 10^6 pixel-s
    series: [{{"label":"1049 60 s net","points":[{series1049}]}},{{"label":"1084 294 s net","points":[{series1084}]}}]
reproduce:
  command: "See attached code bundle and run_all.sh. Census chunks gate each file on 1-min load below 27 and resume from saved per-detector npz tables; L2 arrays are fetched by ASDF range reads (fsspec) so no calibrated file is retained on disk."
  files:
  - path: findings/code/{ID}/run_all.sh
    label: attached file run_all.sh
  - path: findings/code/{ID}/RULES.md
    label: attached file RULES.md
  - path: findings/code/{ID}/detect_fast.py
    label: attached file detect_fast.py
  - path: findings/code/{ID}/11_census.py
    label: attached file 11_census.py
  - path: findings/code/{ID}/12_analyze.py
    label: attached file 12_analyze.py
  - path: findings/code/{ID}/13_catrows.py
    label: attached file 13_catrows.py
  - path: findings/code/{ID}/14_analysis2.py
    label: attached file 14_analysis2.py
  - path: findings/code/{ID}/15_figs.py
    label: attached file 15_figs.py
  - path: findings/code/{ID}/16_make_entry.py
    label: attached file 16_make_entry.py
  - path: findings/code/{ID}/17_jumpsplit.py
    label: attached file 17_jumpsplit.py
  - path: findings/code/{ID}/07_planted.py
    label: attached file 07_planted.py
  - path: findings/code/{ID}/tables.txt
    label: attached tables bundle (headline, per-detector, per-detector-exposure, catalogue-row and planted tables)
---
"""
md+=f"""
## What was measured

This entry is a detector-pixel census, not a sky-source claim. In Roman L2 calibrated images it counts sharp single-pixel excesses in SCI (roman/data) that look like cosmic-ray hits which survived ramp fitting: a local-maximum pixel at least 12 sigma above both its 8-neighbour median and its 128-pixel block median, with neighbour-maximum ratio at most 0.35, 3x3-sum ratio at most 1.90 and 5x5-sum ratio at most 2.40 (all frozen before counting; attached RULES.md, with one dated pre-census amendment). Clusters are 8-connected kept pixels of size 1-6; in practice every kept cluster in the census is a single pixel. DQ bits play no part in selecting peaks: they are read afterwards to measure flag recovery. Pixels in the static HOT/WARM reference maps, pixels flagged DO_NOT_USE in at least 3 of the 4 main exposures of their detector, and pixels that are significance seeds in at least 3 of those 4 exposures are excluded from peaks and from searched area (the stack-persistence hot-pixel rule).

The scope is exactly 72 detector-exposures in two configurations, and no wider claim is made:

- Deep mosaic: program 1084, F158, 294.110 s exposures (IM_294_16, 16 resultants), 2026-10-14 (_0001 dets 1-9, _0002 dets 10-18) and 2026-10-29 (_0001 dets 10-18, _0002 dets 1-9). 36 detector-exposures, every detector twice.
- High-cadence visit: program 1049, F158, 60.087 s exposures (IM_60_6_S_V2, 6 resultants), 2026-12-08, first six mosaic steps at about 1.7 min cadence, rotating detector groups of six. 36 detector-exposures, every detector twice.

Rates are per 10^6 pixel-seconds. At the nominal 10 um H4RG pixel pitch (1 pixel = 10^-6 cm^2; the pitch is not recorded in the file meta, which gives only the angular pixel area) the same numbers read as hits per cm^2 per s. The pixel-second form is primary and needs no pitch assumption. Errors are Poisson sqrt(N_real + N_inv) on the inverted-subtracted net counts. A pooled rate across the two configurations is not reported as a headline, because the two read patterns behave differently (below).

Novelty: a grep for cosmic-ray census or rate over the project README, the Muse progress log and every Skydex entry found no existing Roman cosmic-ray rate census, only anecdotal single-pixel artefacts. The crowded LMC high-cadence program 1018 was used only as a pilot and rejected for the headline (next section).

## Pilot controls that set the cuts (excluded from all rates)

Two pilot detector-exposures (1018 wfi01 F146 66 s and 1084 wfi01 F158 294 s, with their L4 catalogues) were used only to set cuts. Bright catalogue stars (psf_flux above 2x10^4 nJy, peak sig at least 12; 2930 in the LMC pilot and 154 in the deep pilot) have 3x3-sum ratios with median 3.0-3.2 and 5th percentile 2.47; none of the 3084 passes the frozen sum3 cut of 1.90, and saturated stars sit at neighbour-maximum ratios near 0.6-1.0. The HOT and WARM pixel sets are identical between the two pilot files (81190 and 129620 pixels), while JUMP sets overlap by only 1.9 percent: HOT/WARM are static reference maps and JUMP is per-exposure. In the deep pilot, 99 percent of inverted (negative) candidates that survive the HOT/WARM exclusion sit on static DO_NOT_USE/LOW_QE pixels; excluding static DO_NOT_USE (amendment A1) brought the pilot inverted count from 1299 to 18 against 215 real. Program 1018 itself was rejected as a headline field: 12186 not-HOT/WARM candidate pixels in one detector-exposure against 368 inverted, and 7x7 stamps of random far-from-catalogue candidates are faint PSF-like sources, not hits. That crowded-field failure is why the high-cadence sample above is the sparse 1049 visit instead.

Planted hits on the deep pilot (40 positions per cell, single pixel / horizontal pair at 0.8x / L triple at 0.7x and 0.6x, amplitudes in units of the pixel ERR): single-pixel recovery is 7/40 at sig 12, 39/40 at sig 20 and 39/40 at sig 40. Equal-brightness pairs and triples recover 0/40 at every sig, because the neighbour-maximum sharpness cut rejects them by construction. The headline rate is therefore the rate of single-pixel-dominated sharp events above sig 12, with near-complete recovery only above about sig 20; it is a lower bound for all cosmic-ray morphologies. In the deep pilot, local-maximum pixels passing a looser pair window (neighbour-maximum ratio 0.35-0.85, sum3 at most 2.3) number only 25 against 215 clean kept events, so the missed pair-like population in that field is at most of order 10 percent; no such bound is claimed for the crowded fields.

## Rates by configuration

| Program (filter, exposure, resultants) | Det-exp | Real kept | Inverted kept | Net | Net per det-exp | Net rate per 10^6 pix-s | JUMP on real kept |
|---|---|---|---|---|---|---|---|
| 1049 F158 60.087 s, 6 resultants | 36 | {A["N"]} | {A["I"]} | {A["net"]} +- {A["err"]:.0f} | {A["net"]/36:.1f} | {A["net_rate"]:.4f} +- {A["net_err"]:.4f} | {A["jumpfrac"]:.1%} ({A["jr"]} events) |
| 1084 F158 294.110 s, 16 resultants | 36 | {B["N"]} | {B["I"]} | {B["net"]} +- {B["err"]:.0f} | {B["net"]/36:.1f} | {B["net_rate"]:.4f} +- {B["net_err"]:.4f} | {B["jumpfrac"]:.1%} ({B["jr"]} events) |

Raw (not inverted-subtracted) rates are {A["raw_per"]:.1f} and {B["raw_per"]:.1f} kept events per detector-exposure. Per-detector-exposure counts are similar in the two configurations despite a factor 4.9 in exposure time, while the per-second rates differ by a factor {factor:.1f}. That is the central caveat of this census: these are residual slope excesses after ramp fitting, and both their survival and their flagging depend on the resultant pattern. They are not the incident cosmic-ray flux, most of whose charge the pipeline jump step removes from the slope (the pilots carry 1.3x10^5 to 3.6x10^5 JUMP-flagged pixels per detector-exposure, the great majority showing no sharp slope excess). The two configurations must be quoted separately, and neither extrapolates to the full release or to other exposure times.

By peak significance (real minus inverted): program 1049 nets are +898 (sig 12-20), +399 (20-40), -11 (40-100) and -9 (above 100); program 1084 nets are +674, +261, +35 and +6. The 60 s excess lives entirely below sig 40, consistent with jump-affected slopes at few-resultant read patterns; the 294 s excess has a small high-sig tail driven by detector 1 (below).

## DQ flag recovery

There is no cosmic-ray bit in the Roman pixel DQ; JUMP_DET (bit 4) is the ramp jump flag. Among kept real events the JUMP fraction is {A["jumpfrac"]:.1%} in program 1049 and {B["jumpfrac"]:.1%} in program 1084. The inverted controls carry JUMP on {A["invjumpfrac"]:.1%} (1049) and {B["invjumpfrac"]:.1%} (1084) of kept inverted events. In the 16-resultant deep data, jump-flagged pixels in the searchable area are therefore associated with sharp negative slope residuals ({B["ji"]} inverted vs {B["jr"]} real kept events) far more than with sharp positive ones: the jump step over-corrects or the flagged slopes scatter both ways, and a JUMP flag on its own neither confirms nor excludes a sig>=12 sharp peak. In the 6-resultant 60 s data the opposite holds: most sharp positive residuals are jump-flagged ({A["jr"]} of {A["N"]} real kept). DO_NOT_USE on the peak pixel occurs on {dnu1049} of {A["N"]} kept real events in 1049 ({dnu1049/A["N"]:.1%}) and {dnu1084} of {B["N"]} in 1084 ({dnu1084/B["N"]:.1%}). OUTLIER (128) and PERSISTENCE (32) occur on none of the pilot kept peaks and are not used.

## Per-detector rates and time variation

Per-detector net rates scatter far beyond Poisson errors (attached figure and tables.txt). In program 1084, detector 1 nets {int(det01["net"])} events over its two deep exposures (rate {float(det01["rate_net_per1e6"]):.3f} per 10^6 pix-s, {int(det01["N"])} real kept, only {float(det01["jump_frac"]):.1%} jump-flagged), against a median detector net rate of {med1084:.3f}. Detectors 10 and 13 in 1084 and detector 10 in 1049 (net {int(det10_1049["net"])} in 1049) carry large symmetric sharp-fluctuation populations: their inverted counts rival or exceed their real counts in both programs, so their net rates are consistent with zero or negative while their raw kept counts are among the largest in the array. These are detector-state populations (telegraph-like pixels not in the static maps), not a sky signal, and they are included in the program totals above; excluding detector 1 alone, the pooled deep net rate falls to {rate_ex1:.4f} per 10^6 pix-s, about 60 percent of the pooled deep value. Readers who need a single clean-field number should use the per-detector table, not the pooled mean.

Time variation was tested paired by detector (same detectors, same exposure time), because the rotating design makes raw per-exposure groupings compare different detector subsets. Program 1049 cycles (first three steps vs last three, 2026-12-08 within the visit): real kept 1111 vs 1151 (binomial p=0.41), inverted 510 vs 475; consistent with a constant rate within the visit. Program 1084 dates (2026-10-14 vs 2026-10-29): real kept 829 vs 938 (p=0.010) and inverted 425 vs 366, so the net counts are 404 vs 572. A 40 percent net change in 15 days at L2 is not a plausible cosmic-ray flux change; it reads as evolution of the unflagged telegraph-like populations (the same populations behind detectors 1 and 10), and no time-variable cosmic-ray claim is made. Within-night and between-date variation of the jump-flagged subset alone is small in absolute terms (deep: 102 events in 36 detector-exposures).

## Catalogue-based searches: affected-row fraction

For the 36 first-cycle detector-exposures with L4 catalogues, kept events were matched to catalogue rows at (x_psf, y_psf). Program 1049: {CA["le2"]} of {CA["rows"]} rows ({CA["f2"]:.2%}) lie within 2 px of a kept event, and {CA["f5"]:.2%} within 5 px; the +50,+50 px shifted control gives {CA["le2s"]} rows ({CA["f2s"]:.3%}). Program 1084: {CB["le2"]} of {CB["rows"]} rows ({CB["f2"]:.2%}) within 2 px ({CB["f5"]:.2%} within 5 px; shifted control {CB["f2s"]:.3%}). Most kept events were themselves extracted as catalogue rows within 1 px ({CA["cle1"]} of {CA["kept"]} kept events in 1049, {CB["cle1"]} of {CB["kept"]} in 1084). A catalogue-only search that does not mask or veto single-pixel sharp events should therefore expect of order 0.5 percent (294 s) to 1.4 percent (60 s) of its rows in these fields to sit on a sharp residual event, quite apart from the much larger population of jump-flagged pixels whose slopes were cleaned. This is the practical sense in which the DQ jump flag completeness measured above matters: in the 60 s data most of those rows carry a jump flag at the peak pixel, while in the 294 s data they mostly do not.

## Limitations and what was not done

- Not the incident cosmic-ray rate. The pipeline jump step removes most hit charge from the slope before these products exist; this census counts sig>=12 sharp slope residuals in the searched configurations only. No full-release rate is claimed, and no other filter, exposure time or resultant pattern was searched.
- Morphology: equal-brightness multi-pixel tracks recover 0/40 in plantings by construction. The deep-pilot pair-window count bounds that population at about 10 percent there; the bound is not measured per detector in the census.
- Per-detector heterogeneity exceeds Poisson errors by a large factor (detectors 1 and 10 above). Pooled program rates average over those detector states in these specific exposures; the attached per-detector table is the primary product.
- The cm^2/s reading assumes the nominal 10 um pitch; the files record angular pixel area only. Pixel-second rates need no assumption.
- The latent-image (persistence) test for single-date sky sources does not apply: no sky source is claimed, the events are detector pixels, and stack-persistence exclusion was applied at pixel level. Known-object and Skydex position checks are likewise not applicable to a detector census with no sky coordinates; novelty was checked by entry-level grep as described above.
- L4 catalogue matching uses (x_psf, y_psf) only; aperture-footprint contamination beyond 5 px, and rows whose PSF fit was perturbed by an event beyond 5 px, are not counted. The 2 px and 5 px fractions are very close, so the affected rows are overwhelmingly the extracted events themselves.

## Attachments

run_all.sh lists every step in order. detect_fast.py holds the frozen detector (the sign-flipped inverted control was validated to reproduce the full inverted run exactly on both pilots). 11_census.py fetches L2 arrays by ASDF range reads and gates each file on load; 12_analyze.py builds the exclusion unions and rates; 13_catrows.py does the catalogue test; 14_analysis2.py and 17_jumpsplit.py split rates by detector, date and DQ flag; 15_figs.py makes the two figures; 07_planted.py is the injection test. tables.txt bundles the headline, per-detector, per-detector-exposure, catalogue-row and planted tables with ### section headers; the per-detector-exposure npz tables (cluster positions and DQ per event) are rebuilt by the census scripts and are not attached.
"""
open(f"skydex/muse_cosmicrate/{ID}/{ID}.md","w").write(md)
print("entry written", len(md))
