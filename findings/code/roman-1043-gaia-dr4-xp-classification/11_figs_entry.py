import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, pathlib, json
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("11_figs_entry")
OUT=pathlib.Path("work/muse_gaiadr41043xp")
ID="roman-1043-gaia-dr4-xp-classification"
SKY=pathlib.Path(f"skydex/muse_gaiadr41043xp/{ID}"); SKY.mkdir(parents=True,exist_ok=True)
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
summ=json.load(open(OUT/"classify_summary.json")); ctr=pd.read_csv(OUT/"controls_class_counts.csv")
try: PX=pd.read_csv(OUT/"pixel_verdicts.csv")
except Exception: PX=pd.DataFrame()
try: KN=pd.read_csv(OUT/"known_dispositions.csv",dtype=str)
except Exception: KN=pd.DataFrame()
try: PLANTED=(OUT/"planted_summary.txt").read_text()
except Exception: PLANTED="not run"
# Figure 1: HR diagram P3 only + AP-XP coverage
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
q=U[(U.plx_tier=="P3")&np.isfinite(U.MG_plx)]
for cls,c in [("WD-like","red"),("subdwarf-like","orange"),("giant-like","purple"),("dwarf-like","blue"),("unclassified","0.7")]:
    s=q[q.xp_class==cls]
    if len(s): ax[0].scatter(s.gaia_bp_rp,s.MG_plx,s=3,alpha=0.5,label=f"{cls} {len(s)}",c=c)
ax[0].set_xlabel("Gaia BP-RP"); ax[0].set_ylabel("M_G (parallax, P3 only)"); ax[0].invert_yaxis(); ax[0].legend(fontsize=7,markerscale=3); ax[0].set_title("Program 1043 XP HR diagram (P3)")
mm=U.copy(); bins=[10,15,17,18,19,20,21,22,23]
for i in range(len(bins)-1):
    s=mm[(mm.gaia_phot_g_mean_mag>=bins[i])&(mm.gaia_phot_g_mean_mag<bins[i+1])]
    ax[1].bar(f"{bins[i]}-{bins[i+1]}", [s.xp_has_apxp.mean() if len(s) else 0], color="steelblue")
ax[1].set_ylabel("AP-XP presence fraction"); ax[1].set_xlabel("Gaia G bin (unique matched)"); ax[1].set_title("AP-XP coverage vs G"); ax[1].tick_params(labelsize=7)
fig.tight_layout(); fig.savefig(SKY/"hr_coverage.png",dpi=110); plt.close(fig)
# Figure 2: real vs controls
fig,ax=plt.subplots(figsize=(8,3.8))
vals=[]
vc=U.xp_class.value_counts().to_dict(); vals.append([vc.get(k,0) for k in ["WD-like","subdwarf-like","giant-like","dwarf-like","unclassified"]])
for lab in ["shift_ra60","shift_dec_60"]:
    r=ctr[ctr.control==lab].iloc[0]; vals.append([r.WDlike,r.subdwarflike,r.giantlike,r.dwarflike,r.unclassified])
vals=np.array(vals,float)
x=np.arange(5); w=0.25
for i,lab in enumerate(["real","shift_ra60","shift_dec_60"]): ax.bar(x+(i-1)*w,vals[i],width=w,label=lab)
ax.set_xticks(x); ax.set_xticklabels(["WD-like","subdwarf","giant","dwarf","unclassified"]); ax.set_yscale("log"); ax.legend(fontsize=8); ax.set_title("XP class counts (unique): real vs shifted controls")
fig.tight_layout(); fig.savefig(SKY/"class_counts.png",dpi=110); plt.close(fig)
for f in ["hr_coverage.png","class_counts.png"]:
    p=SKY/f; print(f,p.stat().st_size,flush=True)
# Tables bundle (keep under 500 KB: capped rows, essential columns)
lines=[]
def sec(name,df,maxrows=200):
    lines.append(f"### {name}\n"); lines.append(df.head(maxrows).to_csv(index=False)); lines.append(f"({len(df)} rows total; full table rebuilt by scripts)\n")
sec("classify_summary",pd.DataFrame([summ]))
sec("controls_class_counts",ctr)
pixpass=PX[PX.pixel_pass==True] if len(PX) and "pixel_pass" in PX else pd.DataFrame()
claimed=U[U.claimed_unusual&(~U.overlap_any_prior)]
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)]
cols=["gaia_source_id","ra","dec","mag_f158","mag_f062","nn_med","gaia_phot_g_mean_mag","gaia_bp_rp","parallax","parallax_error","plxsn","MG_plx","xp_teff","xp_logg","xp_class","hr_wd_candidate","claimed_unusual","overlap_any_prior","c062_158","cl_star","cl_galaxy","cl_quasar","gaia_ruwe"]
cols=[c for c in cols if c in U.columns]
sec("claimed_unusual_nonoverlap_unique_top200_by_plxsn",claimed[cols].sort_values("plxsn",ascending=False))
sec("strongHR_nonoverlap_unique",strong[cols].sort_values("plxsn",ascending=False))
if len(PX): sec("pixel_verdicts_all",PX)
if len(pixpass): sec("pixel_pass",pixpass)
if len(KN): sec("known_dispositions_SIMBAD_NED_10as",KN)
lines.append("### planted_summary\n"+PLANTED+"\n")
try: lines.append("### dedupe_inventory\n"+(OUT/"dedupe_inventory.csv").read_text()+"\n")
except Exception: pass
try: lines.append("### known_log\n"+(OUT/"known_log.txt").read_text()+"\n")
except Exception: pass
(SKY/"tables.txt").write_text("\n".join(lines))
npass=int(pixpass.shape[0]) if len(PX) else 0
npix=int(len(PX)) if len(PX) else 0
sky_lines=[]
for nm in ["claimed_nonoverlap","strongHR_nonoverlap","pixel_pass"]:
    f=OUT/f"skydex_matches_{nm}.csv"
    if f.exists():
        try:
            d=pd.read_csv(f,dtype=str)
            sky_lines.append(f"{nm} {len(d)} match(es)" + (f" in {d.finding_id.nunique()} finding(s)" if len(d) and "finding_id" in d.columns else ""))
        except Exception as e: sky_lines.append(f"{nm} unreadable {e!r}")
    else:
        sky_lines.append(f"{nm} no output file (zero matches or empty set)")
pix_lines=[]
if len(pixpass):
    for r in pixpass.itertuples():
        pix_lines.append(f"- {r.gaia_source_id} ra={r.ra:.5f} dec={r.dec:+.5f} G={r.gaia_phot_g_mean_mag:.2f} BP-RP={r.gaia_bp_rp:.2f} MG={r.MG_plx:.2f} plxsn={r.plxsn:.1f} F158={r.mag_f158:.2f}")
pix_block="\n".join(pix_lines) if pix_lines else "(none)"
ctrls="; ".join([f"{r.control} matched {int(r.matched_rows)} unique {int(r.unique)} claimed {int(r.claimed_unusual)} hr_wd {int(r.hr_wd)}" for r in ctr.itertuples()])
cl=dict(summ["classes"])
claimed_n=int(summ["claimed_unique"]); claimed_non=int(claimed.shape[0])
real_rate=(claimed_n/max(int(summ["unique"]),1))
ctrl_rates=[]
for r in ctr.itertuples(): ctrl_rates.append(f"{int(r.claimed_unusual)}/{int(r.unique)}")
entry=f"""---
id: {ID}
name: 'Gaia DR4 XP classifications of Roman program 1043 bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1043 bright point sources; {npass} pixel-pass HR diagnostics'
claim: 'A dated frozen rule (2026-12-14, before any Gaia matching) defined a bright point-like Roman 1043 sample (mag F158 15-19, median neighbour distance at least 2 arcsec; {int(summ['roman'])} rows) and matched it to Gaia DR4 with proper-motion propagation from ref_epoch 2017.5 to Roman epoch 2026.82 (under 2 arcsec; {int(summ['unique'])} unique sources, {int(summ['matched_rows'])} matched rows). Real versus shifted controls: {ctrls}. Frozen XP-proxy classes (unique) WD-like {cl.get('WD-like',0)}, subdwarf-like {cl.get('subdwarf-like',0)}, giant-like {cl.get('giant-like',0)}, dwarf-like {cl.get('dwarf-like',0)}, unclassified {cl.get('unclassified',0)}. Claimed-unusual unique {claimed_n} (non-overlap {claimed_non}); frozen WD-like is as calibrated in the deep fields (GSP-Phot logg cannot reach WD values there). Supplementary strong HR diagnostics (P3, MG at least 10, BP-RP at most 1, xp_ok, RUWE at most 1.4) count 0 in this field, so the capped pixel set is tier (ii): claimed subdwarf-like ranked by parallax S/N; {npass} of {npix} pass L2 F158 point-source growth, centroid and neighbour checks. All are known Gaia sources; no WD identification, distance or membership is claimed beyond the stated P3 tier.'
claim_type: measurement
status: candidate
kind: gaia-dr4-xp-classification-1043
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
  figure: findings/assets/{ID}/hr_coverage.png
  figure_caption: 'Left: HR diagram (P3 only) coloured by frozen XP class. Right: AP-XP presence versus G.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1043
- Gaia DR4 gaiadr4.gaia_source plus ap_xp plus ap_class via ESA TAP queried 2026-12-14
summary_rows:
- label: 'Roman sample and matches'
  value: '{int(summ['roman'])} rows; {int(summ['unique'])} unique'
  dim: 'mag F158 15-19 and nn_med at least 2 arcsec from the deepvar parent (read-only cache)'
- label: 'Frozen XP classes (unique)'
  value: 'WD {cl.get('WD-like',0)} subdwarf {cl.get('subdwarf-like',0)} giant {cl.get('giant-like',0)} dwarf {cl.get('dwarf-like',0)}'
  dim: 'Copied exactly from the gaia4xp frozen clauses; GSP-Phot logg limitation stated'
- label: 'Claimed unusual and controls'
  value: '{claimed_n} real vs {" / ".join(ctrl_rates)} shifted unique'
  dim: 'Real claimed rate {real_rate:.3f}; shifted controls measure chance-match class rates'
- label: 'Pixel-verified ranked subdwarf-like'
  value: '{npass} of {npix}'
  dim: 'L2 F158 growth/centroid/neighbour checks on the capped ranked set'
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/tables.txt
    label: Class counts controls claimed and strong-HR lists pixel verdicts known checks
  - path: findings/code/{ID}/run_all.sh
    label: Sequential gated chain audit sample canary tiles match fetch classify controls dedupe pixel known planted entry
  - path: findings/code/{ID}/RULES.md
    label: Frozen dated rules 2026-12-14 before matching
  - path: findings/code/{ID}/gate.py
    label: Load gate wait at 40 never start at 48
  - path: findings/code/{ID}/taplib.py
    label: Sequential ESA TAP POST client with backoff and generic UA
  - path: findings/code/{ID}/classify_lib.py
    label: Frozen gaia4xp classification clauses adapted to 1043 colours
  - path: findings/code/{ID}/00_audit.py
    label: Dedup audit on disk first
  - path: findings/code/{ID}/00_sample.py
    label: Roman 1043 bright point-like sample from deepvar parent
  - path: findings/code/{ID}/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/{ID}/02_gaia_tiles.py
    label: Tiled Gaia DR4 cone retrieval cached per tile
  - path: findings/code/{ID}/03_match.py
    label: PM-propagated matching to 2026.82 plus shifted controls
  - path: findings/code/{ID}/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/{ID}/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/{ID}/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/{ID}/07_dedupe.py
    label: Dedupe against prior Roman lists at 2 arcsec
  - path: findings/code/{ID}/08_pixel.py
    label: L2 F158 pixel verification of ranked subset
  - path: findings/code/{ID}/09_known.py
    label: SIMBAD NED cones and Skydex cones for ranked sets
  - path: findings/code/{ID}/10_planted.py
    label: Planted synthetic rows through classify and match
  - path: findings/code/{ID}/11_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: 'Roman program 1043 public L4 catalogues via the read-only deepvar parent cache (F062/F158 compact) and L2 F158 public bucket for pixel checks; Gaia DR4 gaiadr4.gaia_source, ap_xp and ap_class via ESA TAP (tiled cones, canary-gated, cached per tile and chunk); SIMBAD Harvard TAP and NED TAP cones for the capped ranked set; Skydex local index via match.py.'
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1043 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman program 1043 bright point sources

## Claim
{int(summ['unique'])} unique Gaia DR4 sources match the frozen Roman 1043 bright point-like sample
({int(summ['roman'])} Roman rows from the deepvar parent; rules frozen 2026-12-14 before any
matching, in the staged RULES.md). Frozen XP-proxy classes (unique): WD-like {cl.get('WD-like',0)},
subdwarf-like {cl.get('subdwarf-like',0)}, giant-like {cl.get('giant-like',0)}, dwarf-like {cl.get('dwarf-like',0)},
unclassified {cl.get('unclassified',0)}. Claimed-unusual unique {claimed_n} (non-overlap {claimed_non});
strong supplementary HR-diagram WD diagnostics (P3, MG at least 10, BP-RP at most 1):
{int(summ['strong_hr_unique'])} before the pixel quality gate. Pixel-verified subset: {npass} of {npix} checked.
These are known Gaia stars with XP-proxy classes and Roman characterisation, not newly
discovered objects; no distance or membership claim beyond the stated parallax tier
(P3 means parallax S/N at least 3). AP-XP coverage versus G is in the figure.

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot Teff and logg joined to PM-propagated (ref_epoch 2017.5 to
Roman 2026.82) matches under 2 arcsec; gaia_source retrieved by own tiled cones on ESA TAP
with a must-return canary (bright control source plus 1043-centre cone), sequential requests
with backoff, cached per tile and per AP-XP chunk. Classes copied exactly from the gaia4xp
frozen clauses (also used for the bulge 1054 remainder); supplementary HR flags pre-stated.
Controls: Roman positions shifted +60 arcsec RA and -60 arcsec Dec: {ctrls}. The real
claimed-unusual rate is {real_rate:.3f}; shifted chance matches give the comparison in the
figure and tables, and no excess over controls is claimed where the counts do not show one.
Roman colour consistency uses F062-F158 as frozen for 1043. Dedupe against prior 1043 and
deep-field lists at under 2 arcsec (inventory in tables.txt). Skydex cones (match.py,
2 arcsec): {"; ".join(sky_lines)}. SIMBAD and NED 10 arcsec cones (canary-gated, Harvard
TAP primary for SIMBAD) for the pixel-pass plus strong-HR union capped at 60 are tabled;
canary or endpoint failures are recorded as NOT CHECKED there and in known_log.txt.
Pixel checks use L2 F158 growth, centroid and neighbour criteria copied from the bulge
remainder, with the deepvar clustered detection as the position. Planted synthetic cases
(WD-like, giant-like, subdwarf-like, dwarf-like, unclassified, blocked-claimed and a
PM-propagated match) are reported in planted_summary.txt in tables.txt.

## Pixel-verified ranked subdwarf-like objects (known Gaia stars, XP-proxy classes, Roman point-like)
{pix_block}
These pass L2 F158 point-source growth, centroid and neighbour checks. They are
subdwarf-like by the frozen XP-proxy clauses with P3 parallaxes, not proven
subdwarfs; GSP-Phot and astrometry caveats are in Limits.

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra are not in DR4 TAP (not checked). The Roman parent
inherits deepvar catalogue cuts (sharpness, extended flag, psf flags); no additional
per-source sharpness cut was applied here. Frozen WD-like uses GSP-Phot logg, which in
the deep-field calibration sample maxed at 5.43 and cannot reach WD values; frozen WD
counts and supplementary HR diagnostics are both reported per object, and supplementary
HR objects are not proven white dwarfs. The pixel subset is capped and ranked as frozen;
census objects outside it are not individually pixel-claimed. The latent/persistence
predecessor test is inapplicable as frozen because the claim rests on multi-exposure
parent catalogue positions (8 or more dates per parent source), not a single date.
Sources with no AP-XP row (mostly G at least 20) are unclassified by construction.
SIMBAD/NED results are only as tabled for the capped set; anything recorded NOT CHECKED
there was not checked. No report was sent to any outside service beyond read-only TAP cones.

"""
(SKY/f"{ID}.md").write_text(entry)
print("entry bytes",len(entry),"pixelpass",npass,"pixeltried",npix,flush=True)
print("claimed nonoverlap",claimed_non,"strongHR nonoverlap",int(strong.shape[0]),flush=True)
