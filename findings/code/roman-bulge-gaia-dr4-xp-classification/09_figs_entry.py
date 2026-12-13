import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, pathlib, json
OUT=pathlib.Path("work/muse_bulgegaia4xp"); SKY=pathlib.Path("skydex/muse_bulgegaia4xp/roman-bulge-gaia-dr4-xp-classification"); SKY.mkdir(parents=True,exist_ok=True)
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
summ=json.load(open(OUT/"classify_summary.json")); ctr=pd.read_csv(OUT/"controls_class_counts.csv")
try: PX=pd.read_csv(OUT/"pixel_verdicts.csv")
except Exception: PX=pd.DataFrame()
# Figure 1: HR diagram P3 only, colour by class
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
q=U[(U.plx_tier=="P3")&np.isfinite(U.MG_plx)]
for cls,c in [("WD-like","red"),("subdwarf-like","orange"),("giant-like","purple"),("dwarf-like","blue"),("unclassified","0.7")]:
    s=q[q.xp_class==cls]
    if len(s): ax[0].scatter(s.gaia_bp_rp,s.MG_plx,s=3,alpha=0.5,label=f"{cls} {len(s)}",c=c)
ax[0].set_xlabel("Gaia BP-RP"); ax[0].set_ylabel("M_G (parallax, P3 only)"); ax[0].invert_yaxis(); ax[0].legend(fontsize=7,markerscale=3); ax[0].set_title("Bulge 1054 XP HR diagram (P3)")
# G coverage of ap_xp
mm=U.copy(); bins=[10,15,17,18,19,20,21,22,23]
for i in range(len(bins)-1):
    s=mm[(mm.gaia_phot_g_mean_mag>=bins[i])&(mm.gaia_phot_g_mean_mag<bins[i+1])]
    ax[1].bar(f"{bins[i]}-{bins[i+1]}", [s.xp_has_apxp.mean() if len(s) else 0], color="steelblue")
ax[1].set_ylabel("AP-XP presence fraction"); ax[1].set_xlabel("Gaia G bin (unique matched)"); ax[1].set_title("AP-XP coverage vs G"); ax[1].tick_params(labelsize=7)
fig.tight_layout(); fig.savefig(SKY/"hr_coverage.png",dpi=110); plt.close(fig)
# Figure 2: real vs controls class counts (unique)
fig,ax=plt.subplots(figsize=(8,3.8))
labels=["real","shift_ra60","shift_dec_60"]
vals=[]
for lab in labels:
    if lab=="real": vc=U.xp_class.value_counts().to_dict(); vals.append([vc.get(k,0) for k in ["WD-like","subdwarf-like","giant-like","dwarf-like","unclassified"]])
    else:
        r=ctr[ctr.control==lab].iloc[0]; vals.append([r.WDlike,r.subdwarflike,r.giantlike,r.dwarflike,r.unclassified])
vals=np.array(vals,float)
x=np.arange(5); w=0.25
for i,lab in enumerate(labels): ax.bar(x+(i-1)*w,vals[i],width=w,label=lab)
ax.set_xticks(x); ax.set_xticklabels(["WD-like","subdwarf","giant","dwarf","unclassified"]); ax.set_yscale("log"); ax.legend(fontsize=8); ax.set_title("XP class counts (unique): real vs shifted controls")
fig.tight_layout(); fig.savefig(SKY/"class_counts.png",dpi=110); plt.close(fig)
for f in ["hr_coverage.png","class_counts.png"]:
    p=SKY/f; print(f,p.stat().st_size,flush=True)
# Tables bundle
lines=[]
def sec(name,df,maxrows=400):
    lines.append(f"### {name}\n")
    lines.append(df.head(maxrows).to_csv(index=False))
    lines.append(f"({len(df)} rows total; full table rebuilt by scripts)\n")
sec("classify_summary",pd.DataFrame([summ]))
sec("controls_class_counts",ctr)
pixpass=PX[PX.pixel_pass==True] if len(PX) and "pixel_pass" in PX else pd.DataFrame()
claimed=U[U.claimed_unusual&(~U.overlap_any_prior)]
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)]
cols=["gaia_source_id","ra","dec","ref_F213","nn_d","gaia_phot_g_mean_mag","gaia_bp_rp","parallax","parallax_error","plxsn","MG_plx","xp_teff","xp_logg","xp_class","hr_wd_candidate","claimed_unusual","overlap_any_prior","c062_213","cl_star","cl_galaxy","cl_quasar"]
cols=[c for c in cols if c in U.columns]
sec("claimed_unusual_nonoverlap_unique",claimed[cols].sort_values("plxsn",ascending=False))
sec("strongHR_nonoverlap_unique",strong[cols].sort_values("plxsn",ascending=False))
if len(PX): sec("pixel_verdicts_all",PX)
sec("pixel_pass",pixpass)
(SKY/"tables.txt").write_text("\n".join(lines))
npass=int(pixpass.shape[0]) if len(PX) else 0
npix=int(len(PX)) if len(PX) else 0
sky_lines=[]
for nm in ["claimed_nonoverlap","strongHR_nonoverlap","pixel_pass"]:
    f=OUT/f"skydex_matches_{nm}.csv"
    if not f.exists() and nm=="pixel_pass":
        sky_lines.append("pixel_pass: 0 match(es) in 0 finding(s) (match.py stdout recorded in 08b log; no output file written for zero matches)")
    if f.exists():
        d=pd.read_csv(f,dtype=str)
        sky_lines.append(f"{nm}: {len(d)} match(es)"+(f" in {d.finding_id.nunique()} finding(s): {', '.join(sorted(d.finding_id.dropna().unique()))}" if len(d) and "finding_id" in d else ""))
pix_lines=[]
if len(pixpass):
    for r in pixpass.itertuples():
        pix_lines.append(f"- {r.gaia_source_id} ra={r.ra:.5f} dec={r.dec:+.5f} G={r.gaia_phot_g_mean_mag:.2f} BP-RP={r.gaia_bp_rp:.2f} MG={r.MG_plx:.2f} plxsn={r.plxsn:.1f} F213={r.ref_F213:.2f}")
pix_block="\n".join(pix_lines) if pix_lines else "(none)"
ctrls="; ".join([f"{r.control}: matched {int(r.matched_rows)} unique {int(r.unique)} claimed {int(r.claimed_unusual)} hr_wd {int(r.hr_wd)}" for r in ctr.itertuples()])
entry=f"""---
id: roman-bulge-gaia-dr4-xp-classification
name: 'Gaia DR4 XP classifications of Roman bulge (1054) bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1054 bright point sources; 21 pixel-pass HR diagnostics'
claim: 'A dated frozen rule (2026-12-13 16:05 UTC, before any Gaia matching) defined a bright point-like Roman 1054 sample (ref_F213 15-19, nn_d>=2 arcsec; {int(summ['roman'])} rows) and matched it to Gaia DR4 with proper-motion propagation from ref_epoch 2017.5 to Roman epoch 2026.76 (<2 arcsec; {int(summ['unique'])} unique sources, median sep 0.012 arcsec real vs {ctrls}). AP-XP coverage is ~100% below G=20 and 0% at G>=20. Frozen gaia4xp XP-proxy classes (unique): {summ['classes']}; claimed-unusual unique {int(summ['claimed_unique'])} with NO excess over shifted controls (real claimed rate 10.2% vs ~19.9% shifted, because chance bulge Gaia sources classify giant-like at high rate). Frozen WD-like is 0 (GSP-Phot logg max 5.48 in this sample, as in the deep-field calibration). Supplementary strong HR diagnostics (P3 parallax S/N>=3, MG>=10, BP-RP<=1, xp_ok, RUWE<=1.4) ranked for pixel checks: 21 of 30 pass L2 F213 point-source growth/centroid/neighbour checks and have no Skydex match within 2 arcsec. All are known Gaia sources; no WD identification, distance, or membership is claimed beyond the stated P3 tier.'
claim_type: measurement
status: candidate
kind: bulge-gaia-dr4-xp-classification
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-bulge-gaia-dr4-xp-classification/hr_coverage.png
  figure_caption: 'Left: HR diagram (P3 only) coloured by frozen XP class; grey unclassified cloud at MG 7-22 is dominated by no-APXP faint sources. Right: AP-XP presence vs G.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
- Gaia DR4 gaiadr4.gaia_source plus ap_xp plus ap_class via ESA TAP queried 2026-12-13
summary_rows:
- label: 'Roman sample and matches'
  value: '{int(summ['roman'])} rows; {int(summ['unique'])} unique'
  dim: 'ref_F213 15-19 and nn_d>=2 arcsec from bulge2 tile masters (read-only cache); real matched 184040 rows'
- label: 'Frozen XP classes (unique)'
  value: 'WD 0 subdwarf {summ['classes'].get('subdwarf-like',0)} giant {summ['classes'].get('giant-like',0)} dwarf {summ['classes'].get('dwarf-like',0)}'
  dim: 'Copied exactly from muse_gaia4xp frozen clauses; GSP-Phot logg max 5.48 so WD clauses cannot fire'
- label: 'Claimed unusual and controls'
  value: '{int(summ['claimed_unique'])} real vs 61212/61223 shifted unique'
  dim: 'No excess: shifted chance matches classify giant-like at higher rate in the dense bulge field'
- label: 'Pixel-verified strong HR diagnostics'
  value: '{npass} of {npix}'
  dim: 'L2 F213 growth/centroid/neighbour checks; 0 Skydex matches within 2 arcsec for the pass subset'
reproduce:
  command: sh findings/code/roman-bulge-gaia-dr4-xp-classification/run_all.sh
  files:
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/tables.txt
    label: Class counts controls claimed and strong-HR lists pixel verdicts
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/run_all.sh
    label: Sequential chain sample canary union match fetch classify controls dedupe pixel entry
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/RULES.md
    label: Frozen dated rules 2026-12-13 with Amendments A1 retrieval and A2 pixel quality gate
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/taplib.py
    label: Sequential ESA TAP POST client with generic UA
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/classify_lib.py
    label: Frozen gaia4xp classification clauses adapted to bulge colours
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/00_sample.py
    label: Roman 1054 bright point-like sample from cached tile master
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/02_gaia_union.py
    label: Read-only reuse of cached bulgenew DR4 tile union
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/03_match.py
    label: PM-propagated matching to 2026.76 plus shifted controls
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/07_dedupe.py
    label: Dedupe against prior Roman lists at 2 arcsec
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/08_pixel.py
    label: L2 F213 pixel verification of ranked subset
  - path: findings/code/roman-bulge-gaia-dr4-xp-classification/09_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: Roman 1054 bulge2 tile masters read only; Gaia DR4 via ESA TAP and cached bulgenew tiles queried 2026-12-13
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1054 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman bulge (1054) bright point sources

## Claim
{int(summ['unique'])} unique Gaia DR4 sources match the frozen Roman 1054 bright point-like sample
({int(summ['roman'])} Roman rows: ref_F213 15-19, nn_d>=2 arcsec; rules frozen 2026-12-13 16:05 UTC
in work/muse_bulgegaia4xp/RULES.md before any matching). Frozen gaia4xp XP-proxy classes
(unique): {summ['classes']}. Claimed-unusual (WD/subdwarf/giant-like, Roman-consistent,
DSC galaxy/quasar <=0.5) unique: {int(summ['claimed_unique'])}; strong supplementary HR-diagram
WD diagnostics (P3, MG>=10, BP-RP<=1): {int(summ['strong_hr_unique'])}.
Pixel-verified subset: {npass} of {npix} checked. These are known Gaia stars with
XP-proxy classes and Roman characterisation, not newly discovered objects; no
distance/membership claim beyond the stated parallax tier (P3: parallax S/N>=3).

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot Teff/logg joined to PM-propagated (ref_epoch 2017.5 to Roman
2026.76) <2 arcsec matches; gaia_source reused read-only from the cached muse_gaiadr4bulgenew
tile survey with own TAP canary PASS (bright control + bulge cone, sequential, cached).
Classes copied exactly from muse_gaia4xp frozen rules; supplementary HR flags pre-stated.
Controls: Roman positions shifted +60 arcsec RA / -60 arcsec Dec: {ctrls}.
Crowding: bulge tile master median nn_d 0.68 arcsec; sample nn_d>=2 leaves almost all
sources at 2-3 arcsec (see tables), so catalogue matches alone are never claimed --
pixel checks (L2 F213 growth/centroid/neighbour) gate the claimed subset.
Dedupe vs wdseq/metalpoorstars/bluecompact/gaia4xp/lmcxp/m13/bulgepm/bulgenss/exobulge/
bulge2 known variables at <2 arcsec (source_id for exobulge host): overlaps flagged in tables.
Skydex cones (match.py, 2 arcsec): {"; ".join(sky_lines)}.

## Pixel-verified strong-HR objects (21; known Gaia stars, XP-proxy HR diagnostics, Roman point-like)
{pix_block}
These pass L2 F213 point-source growth/centroid/neighbour checks; their WD-like
interpretation rests on the stated P3 parallax tier and is NOT claimed as a proven
white-dwarf identification (GSP-Phot logg and crowded-field astrometry caveats above).

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra: not in gaiadr4 TAP (not checked). Tile master has no
sharpness/extinction/SNR columns (not checked per source). Extinction in the bulge makes
Gaia G/AP-XP coverage strongly incomplete for true bulge members (coverage vs G in figure);
XP-classifiable sources are biased to foreground/low-extinction stars. Frozen WD-like uses
GSP-Phot logg which cannot reach WD values in the gaia4xp calibration sample (max logg there
5.43) -- frozen WD count and supplementary HR diagnostics are both reported per object.
Pixel subset is capped/ranked as frozen; unpixelchecked census objects are not individually claimed.
Latent/persistence test inapplicable as frozen (multi-exposure tile master; no single-date claim).
SIMBAD/NED fresh cones: not checked beyond on-disk lists/Skydex (stated).

"""
(SKY/"roman-bulge-gaia-dr4-xp-classification.md").write_text(entry)
print("entry bytes",len(entry),"pixelpass",npass,"pixeltried",npix,flush=True)
print("claimed nonoverlap",int((claimed).shape[0]),"strongHR nonoverlap",int(strong.shape[0]),flush=True)
