import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, pathlib, json
OUT=pathlib.Path("work/muse_gaiadr41007xp"); SKY=pathlib.Path("skydex/muse_gaiadr41007xp/roman-1007-gaia-dr4-xp-classification"); SKY.mkdir(parents=True,exist_ok=True)
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
summ=json.load(open(OUT/"classify_summary.json")); ctr=pd.read_csv(OUT/"controls_class_counts.csv")
try: PX=pd.read_csv(OUT/"pixel_verdicts.csv")
except Exception: PX=pd.DataFrame()
try: CONE=pd.read_csv(OUT/"cone_disposition.csv")
except Exception: CONE=pd.DataFrame()
planted=(OUT/"planted_match.txt").read_text().strip() if (OUT/"planted_match.txt").exists() else "NOT CHECKED"
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
q=U[(U.plx_tier=="P3")&np.isfinite(U.MG_plx)]
for cls,c in [("WD-like","red"),("subdwarf-like","orange"),("giant-like","purple"),("dwarf-like","blue"),("unclassified","0.7")]:
    s=q[q.xp_class==cls]
    if len(s): ax[0].scatter(s.gaia_bp_rp,s.MG_plx,s=3,alpha=0.5,label=f"{cls} {len(s)}",c=c)
ax[0].set_xlabel("Gaia BP-RP"); ax[0].set_ylabel("M_G (parallax, P3 only)"); ax[0].invert_yaxis(); ax[0].legend(fontsize=7,markerscale=3); ax[0].set_title("Program 1007 XP HR diagram (P3)")
mm=U.copy(); bins=[10,15,17,18,19,20,21,22,23]
for i in range(len(bins)-1):
    s=mm[(mm.gaia_phot_g_mean_mag>=bins[i])&(mm.gaia_phot_g_mean_mag<bins[i+1])]
    if len(s): ax[1].bar(f"{bins[i]}-{bins[i+1]}", [s.xp_has_apxp.mean()], color="steelblue")
ax[1].set_ylabel("AP-XP presence fraction"); ax[1].set_xlabel("Gaia G bin (unique matched)"); ax[1].set_title("AP-XP coverage vs G"); ax[1].tick_params(labelsize=7)
fig.tight_layout(); fig.savefig(SKY/"hr_coverage.png",dpi=110); plt.close(fig)
fig,ax=plt.subplots(figsize=(8,3.8))
labels=["real","shift_ra60","shift_dec_60"]; vals=[]
for lab in labels:
    if lab=="real": vc=U.xp_class.value_counts().to_dict(); vals.append([vc.get(k,0) for k in ["WD-like","subdwarf-like","giant-like","dwarf-like","unclassified"]])
    else:
        r=ctr[ctr.control==lab].iloc[0]; vals.append([r.WDlike,r.subdwarflike,r.giantlike,r.dwarflike,r.unclassified])
vals=np.array(vals,float); x=np.arange(5); w=0.25
for i,lab in enumerate(labels): ax.bar(x+(i-1)*w,vals[i],width=w,label=lab)
ax.set_xticks(x); ax.set_xticklabels(["WD-like","subdwarf","giant","dwarf","unclassified"]); ax.set_yscale("log"); ax.legend(fontsize=8); ax.set_title("XP class counts (unique) real vs shifted controls")
fig.tight_layout(); fig.savefig(SKY/"class_counts.png",dpi=110); plt.close(fig)
for f in ["hr_coverage.png","class_counts.png"]:
    p=SKY/f
    from PIL import Image
    im=np.asarray(Image.open(p).convert("L")); print(f,p.stat().st_size,"std",float(im.std()),"nonblank",bool(im.std()>1),flush=True)
lines=[]
def sec(name,df,maxrows=400):
    lines.append(f"### {name}\n"); lines.append(df.head(maxrows).to_csv(index=False)); lines.append(f"({len(df)} rows total; full table rebuilt by scripts)\n")
sec("classify_summary",pd.DataFrame([summ])); sec("controls_class_counts",ctr)
pixpass=PX[PX.pixel_pass==True] if len(PX) and "pixel_pass" in PX else pd.DataFrame()
claimed=U[U.claimed_unusual&(~U.overlap_any_prior)]
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)]
cols=["gaia_source_id","ra","dec","mag","nn_arcsec","gaia_phot_g_mean_mag","gaia_bp_rp","parallax","parallax_error","plxsn","MG_plx","xp_teff","xp_logg","xp_class","hr_wd_candidate","claimed_unusual","overlap_any_prior","cl_star","cl_galaxy","cl_quasar"]
cols=[c for c in cols if c in U.columns]
sec("claimed_unusual_nonoverlap_unique",claimed[cols].sort_values("plxsn",ascending=False) if len(claimed) else claimed)
sec("strongHR_nonoverlap_unique",strong[cols].sort_values("plxsn",ascending=False) if len(strong) else strong)
if len(PX): sec("pixel_verdicts_all",PX)
sec("pixel_pass",pixpass)
if len(CONE): sec("simbad_ned_cones_pixel_pass",CONE)
sec("dedupe_inventory",pd.read_csv(OUT/"dedupe_inventory.csv") if (OUT/"dedupe_inventory.csv").exists() else pd.DataFrame(columns=["source","status"]))
(SKY/"tables.txt").write_text("\n".join(lines))
npass=int(pixpass.shape[0]) if len(PX) else 0; npix=int(len(PX)) if len(PX) else 0
sky_lines=[]
for nm in ["claimed_nonoverlap","strongHR_nonoverlap","pixel_pass"]:
    f=OUT/f"skydex_matches_{nm}.csv"; lg=OUT/f"skydex_log_{nm}.txt"
    if f.exists():
        try:
            d=pd.read_csv(f,dtype=str)
            sky_lines.append(f"{nm} {len(d)} matches in {d.finding_id.nunique() if 'finding_id' in d else 0} findings")
        except Exception: sky_lines.append(f"{nm} match file unreadable")
    elif lg.exists(): sky_lines.append(f"{nm} SKYDEX NOT CHECKED see work log")
    else: sky_lines.append(f"{nm} SKYDEX NOT CHECKED no run recorded")
cone_lines=[]
if len(CONE):
    for r in CONE.itertuples(): cone_lines.append(f"{r.gaia_source_id} SIMBAD {r.simbad_verdict} NED {r.ned_verdict}")
else: cone_lines.append("no pixel-pass finalists so no SIMBAD or NED cone was run; SIMBAD and NED NOT CHECKED for this entry beyond that empty set")
pix_lines=[]
if len(pixpass):
    for r in pixpass.itertuples(): pix_lines.append(f"- {r.gaia_source_id} ra={r.ra:.5f} dec={r.dec:+.5f} G={r.gaia_phot_g_mean_mag:.2f} BP-RP={r.gaia_bp_rp:.2f} MG={r.MG_plx:.2f} plxsn={r.plxsn:.1f} F146={r.ref_F146:.2f}")
pix_block="\n".join(pix_lines) if pix_lines else "(none)"
ctrls="; ".join([f"{r.control} matched {int(r.matched_rows)} unique {int(r.unique)} claimed {int(r.claimed_unusual)} hr_wd {int(r.hr_wd)}" for r in ctr.itertuples()])
cl=dict(summ["classes"])
entry=f"""---
id: roman-1007-gaia-dr4-xp-classification
name: 'Gaia DR4 XP classifications of Roman program 1007 bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1007 bright point sources; pixel-pass strong HR subset listed'
claim: 'A dated frozen rule (2026-12-14 09:44 UTC, before any Gaia matching) defined a bright point-like Roman 1007 sample (F146 mag 15-20, nn>=2 arcsec, sharpness 0.3-1.3; {int(summ["roman"])} rows from the muse_1007orphan F146 cluster cache) and matched it to Gaia DR4 with proper-motion propagation from ref_epoch 2017.5 to Roman epoch 2026.87 (<2 arcsec; {int(summ["unique"])} unique sources). Planted pipeline test {planted}. Frozen gaia4xp XP-proxy classes (unique) were WD-like {cl.get("WD-like",0)}, subdwarf-like {cl.get("subdwarf-like",0)}, giant-like {cl.get("giant-like",0)}, dwarf-like {cl.get("dwarf-like",0)}, unclassified {cl.get("unclassified",0)}. Claimed-unusual unique {int(summ["claimed_unique"])}; controls were {ctrls}. Frozen WD-like rests on GSP-Phot logg which may not reach WD values (see limits). Pixel checks (L2 F146 growth, centroid, neighbour) on the frozen ranked cap of 30 gave {npass} passes. All subjects are known Gaia sources; no new object, WD identification, distance or membership is claimed beyond the stated P3 parallax tier.'
claim_type: measurement
status: candidate
kind: program-1007-gaia-dr4-xp-classification
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: '2026-12-14'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/roman-1007-gaia-dr4-xp-classification/hr_coverage.png
  figure_caption: 'Left HR diagram for P3 sources coloured by frozen XP class. Right AP-XP presence fraction vs Gaia G for unique matched sources.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007
- Gaia DR4 ap_xp plus ap_class via ESA TAP queried 2026-12-14 (AIP async canary also PASS); gaia_source union reused read-only from muse_kepgaia4new cache (Amendment A2)
summary_rows:
- label: 'Roman sample and matches'
  value: '{int(summ["roman"])} rows; {int(summ["unique"])} unique'
  dim: 'F146 15-20 and nn>=2 arcsec from muse_1007orphan cluster cache (read-only)'
- label: 'Frozen XP classes (unique)'
  value: 'WD {cl.get("WD-like",0)} subdwarf {cl.get("subdwarf-like",0)} giant {cl.get("giant-like",0)} dwarf {cl.get("dwarf-like",0)}'
  dim: 'Copied exactly from muse_gaia4xp clauses via muse_bulgegaia4xp PR1259'
- label: 'Claimed unusual and controls'
  value: '{int(summ["claimed_unique"])} real unique'
  dim: 'Shifted controls in tables (claimed rate vs shifted controls; see claim)'
- label: 'Pixel-verified subset'
  value: '{npass} of {npix}'
  dim: 'L2 F146 growth centroid neighbour checks on frozen ranked cap 30'
reproduce:
  command: sh findings/code/roman-1007-gaia-dr4-xp-classification/run_all.sh
  files:
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/tables.txt
    label: Class counts controls claimed and strong HR lists pixel verdicts cones dedupe
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/run_all.sh
    label: Sequential gated chain sample canary fetch match classify controls dedupe pixel known figs
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/RULES.md
    label: Frozen dated rules 2026-12-14 before matching
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/taplib.py
    label: Sequential ESA TAP POST client with backoff and generic UA
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/classify_lib.py
    label: Frozen gaia4xp classification clauses with neutral Roman colour
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/00_sample.py
    label: Roman 1007 bright point-like sample from orphan F146 cache
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/02_gaia_fetch.py
    label: Cached Gaia DR4 box fetch in four sub-boxes with backoff
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/03_match.py
    label: PM-propagated matching to 2026.87 plus planted test and shifted controls
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/07_dedupe.py
    label: Dedupe against prior Roman lists at 2 arcsec
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/08_pixel.py
    label: L2 F146 pixel verification of ranked subset
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/08b_skydex.py
    label: Skydex index cones at 2 arcsec for three subsets
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/09_known.py
    label: SIMBAD and NED cones for pixel-pass finalists with canaries
  - path: findings/code/roman-1007-gaia-dr4-xp-classification/10_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: Roman 1007 muse_1007orphan F146 cache read only; Gaia DR4 ap tables via ESA TAP queried 2026-12-14; gaia_source union from muse_kepgaia4new cache read only
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1007 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman program 1007 bright point sources

## Claim
{int(summ["unique"])} unique Gaia DR4 sources match the frozen Roman 1007 bright point-like sample
({int(summ["roman"])} Roman rows, rules frozen 2026-12-14 09:44 UTC in work/muse_gaiadr41007xp/RULES.md
before any matching). Frozen XP-proxy classes (unique) are listed in the summary rows and tables.
Claimed-unusual (WD/subdwarf/giant-like, xp_ok, DSC galaxy/quasar <=0.5) unique is {int(summ["claimed_unique"])}.
Strong supplementary HR diagnostics (P3, MG>=10, BP-RP<=1) unique are {int(summ["strong_hr_unique"])}.
Pixel-verified subset is {npass} of {npix} checked. These are known Gaia stars with XP-proxy
classes and Roman characterisation, not newly discovered objects; no distance or membership
claim beyond the stated parallax tier (P3 parallax S/N>=3).

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot joined to PM-propagated (2017.5 to 2026.87) <2 arcsec matches.
Gaia box RA 293.55-295.30 Dec 45.80-46.90 union reused read-only from the muse_kepgaia4new cached
DR4 cone survey (Amendment A2, ESA was down at fetch time); TAP canaries PASS on both the AIP partner
async endpoint and later ESA sync (control source plus 1007 cone, identical control row). AP-XP/AP-class
were fetched by source_id chunks via ESA TAP (Amendment A4/A6). Classes copied exactly from muse_gaia4xp via muse_bulgegaia4xp (PR1259).
Controls shifted +60 arcsec RA and -60 arcsec Dec: {ctrls}.
Planted pipeline test: {planted}.
Dedupe vs prior 1007 and XP lists at <2 arcsec is in tables (overlap_any_prior; absent lists NOT CHECKED).
Skydex cones (match.py, 2 arcsec): {"; ".join(sky_lines)}.
SIMBAD and NED cones were run only for pixel-pass finalists, canary first, failures recorded as NOT CHECKED:
{chr(10).join("- "+l for l in cone_lines)}

## Pixel-verified subset (known Gaia stars, XP-proxy diagnostics, Roman point-like)
{pix_block}

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra are not in gaiadr4 TAP (NOT CHECKED). Roman multi-filter colour
consistency is NOT CHECKED (F146-only sample cache; neutral in the frozen rule). The orphan F146
cache has no per-source extinction or SNR column beyond sharpness median (used as frozen).
Frozen WD-like uses GSP-Phot logg whose calibration maximum in gaia4xp was 5.43; both the frozen
WD count and the supplementary HR diagnostics are reported per object so the method failure mode is visible.
Pixel subset is capped and ranked as frozen; census objects outside the cap are not individually verified.
Latent/persistence test is inapplicable as frozen (multi-exposure F146 clusters over one night, no
single-detection discovery claim); the single-night span means no Roman proper motion is used here.
SIMBAD and NED status is per pixel-pass row above; rows or services marked NOT CHECKED were not passed.
Skydex status is per subset above; a failed or absent run is marked NOT CHECKED there.
"""
(SKY/"roman-1007-gaia-dr4-xp-classification.md").write_text(entry)
print("entry written", len(entry), "short_desc_len", len("DR4 XP classes for Roman 1007 bright point sources; pixel-pass strong HR subset listed"),flush=True)
print("done")
