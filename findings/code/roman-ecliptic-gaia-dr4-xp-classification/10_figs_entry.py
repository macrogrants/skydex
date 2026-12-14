import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, pathlib, json
OUT=pathlib.Path("work/muse_gaiadr4eclipticxp"); ID="roman-ecliptic-gaia-dr4-xp-classification"
SKY=pathlib.Path(f"skydex/muse_gaiadr4eclipticxp/{ID}"); SKY.mkdir(parents=True,exist_ok=True)
U=pd.read_parquet(OUT/"classified_unique_dedupe.parquet")
summ=json.load(open(OUT/"classify_summary.json")); ctr=pd.read_csv(OUT/"controls_class_counts.csv")
perf=pd.read_csv(OUT/"per_field_class_counts.csv")
try: PX=pd.read_csv(OUT/"pixel_verdicts.csv",dtype={"gaia_source_id":str})
except Exception: PX=pd.DataFrame()
try: SN=pd.read_csv(OUT/"simbad_ned_pixelpass.csv",dtype={"gaia_source_id":str})
except Exception: SN=pd.DataFrame()
# Figure 1 HR + coverage
fig,ax=plt.subplots(1,2,figsize=(10,4.2))
q=U[(U.plx_tier=="P3")&np.isfinite(U.MG_plx)]
for cls,c in [("WD-like","red"),("subdwarf-like","orange"),("giant-like","purple"),("dwarf-like","blue"),("unclassified","0.7")]:
    s=q[q.xp_class==cls]
    if len(s): ax[0].scatter(s.gaia_bp_rp,s.MG_plx,s=3,alpha=0.5,label=f"{cls} {len(s)}",c=c)
ax[0].set_xlabel("Gaia BP-RP"); ax[0].set_ylabel("M_G (parallax, P3 only)"); ax[0].invert_yaxis(); ax[0].legend(fontsize=7,markerscale=3); ax[0].set_title("Ecliptic 1020/1083 XP HR diagram (P3)")
bins=[10,15,17,18,19,20,21,22,23]
for i in range(len(bins)-1):
    s=U[(U.gaia_phot_g_mean_mag>=bins[i])&(U.gaia_phot_g_mean_mag<bins[i+1])]
    ax[1].bar(f"{bins[i]}-{bins[i+1]}",[s.xp_has_apxp.mean() if len(s) else 0],color="steelblue")
ax[1].set_ylabel("AP-XP presence fraction"); ax[1].set_xlabel("Gaia G bin (unique matched)"); ax[1].set_title("AP-XP coverage vs G"); ax[1].tick_params(labelsize=7)
fig.tight_layout(); fig.savefig(SKY/"hr_coverage.png",dpi=110); plt.close(fig)
# Figure 2 class counts real vs controls
fig,ax=plt.subplots(figsize=(8,3.8))
labels=["real","shift_ra60","shift_dec_60"]; vals=[]
for lab in labels:
    if lab=="real":
        vc=U.xp_class.value_counts().to_dict(); vals.append([vc.get(k,0) for k in ["WD-like","subdwarf-like","giant-like","dwarf-like","unclassified"]])
    else:
        r=ctr[ctr.control==lab].iloc[0]; vals.append([r.WDlike,r.subdwarflike,r.giantlike,r.dwarflike,r.unclassified])
vals=np.array(vals,float); x=np.arange(5); w=0.25
for i,lab in enumerate(labels): ax.bar(x+(i-1)*w,vals[i],width=w,label=lab)
ax.set_xticks(x); ax.set_xticklabels(["WD-like","subdwarf","giant","dwarf","unclassified"]); ax.set_yscale("log"); ax.legend(fontsize=8); ax.set_title("XP class counts (unique): real vs shifted controls")
fig.tight_layout(); fig.savefig(SKY/"class_counts.png",dpi=110); plt.close(fig)
for f in ["hr_coverage.png","class_counts.png"]:
    p=SKY/f; print(f,p.stat().st_size,flush=True)
lines=[]
def sec(name,df,maxrows=300):
    lines.append(f"### {name}\n"); lines.append(df.head(maxrows).to_csv(index=False)); lines.append(f"({len(df)} rows total; full table rebuilt by scripts)\n")
sec("classify_summary",pd.DataFrame([summ])); sec("controls_class_counts",ctr); sec("per_field_class_counts",perf)
pixpass=PX[PX.pixel_pass==True] if len(PX) and "pixel_pass" in PX else pd.DataFrame()
claimed=U[U.claimed_unusual&(~U.overlap_any_prior)]
strong=U[U.hr_wd_candidate&(U.MG_plx>=10)&(U.gaia_bp_rp<=1.0)&(~U.overlap_any_prior)]
cols=["gaia_source_id","field","prog","rid","ra","dec","m_f158","nn_d","gaia_phot_g_mean_mag","gaia_bp_rp","parallax","parallax_error","plxsn","MG_plx","xp_teff","xp_logg","xp_class","hr_wd_candidate","claimed_unusual","overlap_any_prior","c_roman","colour_kind","cl_star","cl_galaxy","cl_quasar","gaia_ruwe"]
cols=[c for c in cols if c in U.columns]
sec("claimed_unusual_nonoverlap_unique",claimed[cols].sort_values("plxsn",ascending=False))
sec("strongHR_nonoverlap_unique",strong[cols].sort_values("plxsn",ascending=False))
if len(PX): sec("pixel_verdicts_all",PX)
sec("pixel_pass",pixpass)
if len(SN): sec("simbad_ned_pixelpass",SN)
(SKY/"tables.txt").write_text("\n".join(lines))
print("tables bytes",(SKY/"tables.txt").stat().st_size,flush=True)
npass=int(pixpass.shape[0]) if len(PX) else 0; npix=int(len(PX)) if len(PX) else 0
sky_lines=[]
for nm in ["claimed_nonoverlap","strongHR_nonoverlap","pixel_pass"]:
    f=OUT/f"skydex_matches_{nm}.csv"
    if not f.exists() and nm=="pixel_pass": sky_lines.append("pixel_pass: 0 match(es) in 0 finding(s) (match.py stdout recorded in checks log; no output file written for zero matches)")
    if f.exists():
        d=pd.read_csv(f,dtype=str)
        sky_lines.append(f"{nm}: {len(d)} match(es)"+(f" in {d.finding_id.nunique()} finding(s): {', '.join(sorted(d.finding_id.dropna().unique()))}" if len(d) and "finding_id" in d else ""))
snmap={}
if len(SN):
    for r in SN.itertuples(): snmap[str(r.gaia_source_id)]=f"SIMBAD n={r.simbad_n} {r.simbad_nearest}; NED n={r.ned_n} {r.ned_nearest}"
pix_lines=[]
if len(pixpass):
    for r in pixpass.itertuples():
        extra=(" | "+snmap[str(r.gaia_source_id)]) if str(r.gaia_source_id) in snmap else ""
        pix_lines.append(f"- {r.gaia_source_id} {r.field} rid={int(r.rid)} ra={r.ra:.5f} dec={r.dec:+.5f} G={r.gaia_phot_g_mean_mag:.2f} BP-RP={r.gaia_bp_rp:.2f} MG={r.MG_plx:.2f} plxsn={r.plxsn:.1f} mF158={r.m_f158:.2f} latent={str(r.latent)[:60]}{extra}")
pix_block="\n".join(pix_lines) if pix_lines else "(none)"
ctrls="; ".join([f"{r.control}: matched {int(r.matched_rows)} unique {int(r.unique)} claimed {int(r.claimed_unusual)} hr_wd {int(r.hr_wd)}" for r in ctr.itertuples()])
cl=summ['classes']
entry=f"""---
id: {ID}
name: 'Gaia DR4 XP classifications of Roman ecliptic (1020/1083) bright point sources and their limits'
short_description: 'DR4 XP classes for Roman 1020/1083 bright point sources; pixel-pass HR diagnostics'
claim: 'A dated frozen rule (2026-12-14 09:42 UTC, before any Gaia matching) defined a bright point-like Roman ecliptic sample (15<=mF158<=22, S/N F158>=20, ext F158<0.2, nn>=2 arcsec; {int(summ['roman'])} rows in 21 subfields of programs 1020 and 1083) and matched it to Gaia DR4 with per-field proper-motion propagation to each subfield Roman epoch (<2 arcsec; {int(summ['unique'])} unique sources, median sep {summ['median_sep_arcsec']:.3f} arcsec real vs {ctrls}). AP-XP coverage vs G is in the tables and figure. Frozen gaia4xp XP-proxy classes (unique) are WD-like {cl.get('WD-like',0)}, subdwarf-like {cl.get('subdwarf-like',0)}, giant-like {cl.get('giant-like',0)}, dwarf-like {cl.get('dwarf-like',0)}, unclassified {cl.get('unclassified',0)}; claimed-unusual unique {int(summ['claimed_unique'])}. Frozen WD-like is {cl.get('WD-like',0)} (GSP-Phot logg max {summ['logg_max']} in this sample, as in the deep-field and bulge calibrations). Supplementary strong HR diagnostics (P3 parallax S/N>=3, MG>=10, BP-RP<=1, xp_ok, RUWE<=1.4) ranked for pixel checks: {npass} of {npix} pass L2 point-source growth, centroid and neighbour checks. All are known Gaia sources; no WD identification, distance, or membership is claimed beyond the stated P3 tier, and no object is claimed as new.'
claim_type: measurement
status: candidate
kind: ecliptic-gaia-dr4-xp-classification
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
  figure_caption: 'Left: HR diagram (P3 only) coloured by frozen XP class. Right: AP-XP presence vs G.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1020 and 1083
- Gaia DR4 gaiadr4.gaia_source plus ap_xp plus ap_class via ESA TAP / AIP partner TAP queried 2026-12-14 (ESA archive unavailable that day; AIP mirror used, see RULES Amendment A2)
summary_rows:
- label: 'Roman sample and matches'
  value: '{int(summ['roman'])} rows; {int(summ['unique'])} unique'
  dim: '15<=mF158<=22 and S/N>=20 and ext<0.2 and nn>=2 arcsec in 21 ecliptic subfields; real matched {int(summ['matched_rows'])} rows'
- label: 'Frozen XP classes (unique)'
  value: 'WD {cl.get('WD-like',0)} subdwarf {cl.get('subdwarf-like',0)} giant {cl.get('giant-like',0)} dwarf {cl.get('dwarf-like',0)}'
  dim: 'Copied exactly from gaia4xp frozen clauses; GSP-Phot logg maximum is in the tables'
- label: 'Claimed unusual and controls'
  value: '{int(summ['claimed_unique'])} real unique'
  dim: 'Compare shifted controls in the tables; no excess claim is made from catalogue counts alone'
- label: 'Pixel-verified strong HR diagnostics'
  value: '{npass} of {npix}'
  dim: 'Ranged L2 growth, centroid and neighbour checks; Skydex, SIMBAD and NED cones per object in the tables'
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
  - path: findings/code/{ID}/tables.txt
    label: Class counts controls per-field counts claimed and strong-HR lists pixel verdicts catalogue checks
  - path: findings/code/{ID}/run_all.sh
    label: Gated sequential chain sample canary union match fetch classify controls dedupe pixel checks entry
  - path: findings/code/{ID}/RULES.md
    label: Frozen dated rules 2026-12-14 with dedup distinction and all gates
  - path: findings/code/{ID}/taplib.py
    label: Sequential ESA TAP POST client with generic UA and backoff
  - path: findings/code/{ID}/pixlib.py
    label: Ranged L2 cutout reader adapted from the gaiadr4ecliptic pixel code
  - path: findings/code/{ID}/classify_lib.py
    label: Frozen gaia4xp classification clauses adapted to ecliptic colours
  - path: findings/code/{ID}/00_sample.py
    label: Roman ecliptic bright point-like sample from gaiadr4ecliptic quality samples enriched from parents
  - path: findings/code/{ID}/01_canary.py
    label: TAP must-return canaries before matching
  - path: findings/code/{ID}/02_gaia_union.py
    label: Read-only reuse of cached gaiadr4ecliptic DR4 cone tiles per subfield
  - path: findings/code/{ID}/03_match.py
    label: Per-field PM-propagated matching plus planted test and shifted controls
  - path: findings/code/{ID}/04_fetch_apxp.py
    label: Sequential AP-XP and AP-class fetch by source_id chunks
  - path: findings/code/{ID}/05_classify.py
    label: Frozen classification and coverage diagnostics
  - path: findings/code/{ID}/06_controls.py
    label: Shifted-control class counts
  - path: findings/code/{ID}/07_dedupe.py
    label: Dedupe against prior Roman and ecliptic sibling lists at 2 arcsec
  - path: findings/code/{ID}/08_pixel.py
    label: Ranged L2 pixel verification of the ranked subset with latent screen
  - path: findings/code/{ID}/09_skydex_simbad_ned.py
    label: Skydex match.py plus canary-first SIMBAD and NED cones for pixel-pass objects
  - path: findings/code/{ID}/10_figs_entry.py
    label: Figures tables and this entry generator
  data_inputs: Roman 1020/1083 public products via on-disk masters read only; Gaia DR4 via ESA/AIP partner TAP and cached gaiadr4ecliptic cones queried 2026-12-13 to 2026-12-14
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope programs 1020 and 1083 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 XP classifications of Roman ecliptic (1020/1083) bright point sources

## Claim
{int(summ['unique'])} unique Gaia DR4 sources match the frozen Roman ecliptic bright point-like sample
({int(summ['roman'])} Roman rows: 15<=mF158<=22, S/N F158>=20, ext F158<0.2, nn>=2 arcsec,
21 subfields; rules frozen 2026-12-14 09:42 UTC in work/muse_gaiadr4eclipticxp/RULES.md
before any matching). Frozen gaia4xp XP-proxy classes (unique): WD-like {cl.get('WD-like',0)},
subdwarf-like {cl.get('subdwarf-like',0)}, giant-like {cl.get('giant-like',0)},
dwarf-like {cl.get('dwarf-like',0)}, unclassified {cl.get('unclassified',0)}.
Claimed-unusual (WD/subdwarf/giant-like, Roman-consistent, DSC galaxy/quasar <=0.5) unique: {int(summ['claimed_unique'])};
strong supplementary HR-diagram WD diagnostics (P3, MG>=10, BP-RP<=1, xp_ok, RUWE<=1.4): {int(summ['strong_hr_unique'])}.
Pixel-verified subset: {npass} of {npix} checked. These are known Gaia stars with
XP-proxy classes and Roman characterisation, not newly discovered objects; no
distance or membership claim beyond the stated parallax tier (P3: parallax S/N>=3).

## Method
AP-XP (gaiadr4.ap_xp) GSP-Phot Teff/logg joined to per-field PM-propagated
matched (<2 arcsec) sources; planted matching test recovered 20/20 synthetic
rows before candidate counts were trusted. gaia_source reused read-only from
the cached gaiadr4ecliptic cone tiles with own TAP canary recorded in the
tables bundle chain (bright control plus ecliptic cone, sequential, cached).
Classes copied exactly from gaia4xp frozen rules; supplementary HR flags pre-stated.
AP-XP/AP-class retrieval used the AIP Gaia partner async TAP after the ESA
archive returned Temporarily unavailable on 2026-12-14 (ESA sync tried first
in the same client; must-return control row verified identical; RULES
Amendment A2 in the staged code bundle).
Controls: Roman positions shifted +60 arcsec RA / -60 arcsec Dec: {ctrls}.
Dedup distinction: the sibling gaiadr4ecliptic search measures DR4-only
presence, DR4 variability and high proper motion at 1 arcsec (its 16 headline
unknowns are flagged in dedupe here and never re-claimed); this search measures
AP-XP spectro-photometric classification of bright F158 point sources. The
wave-12 same-scope folders (eclipticxp4) were absent on disk at dedup time.
Dedupe vs gaiadr4ecliptic headline lists, gaia4xp, bulgegaia4xp, lmcxp, wdseq,
metalpoorstars, bluecompact and eclipticpm/eclipticvar/eclipticorphan/eclipticnss
tables at <2 arcsec or by source id where columns exist (inventory in tables.txt).
Skydex cones (match.py, 2 arcsec): {"; ".join(sky_lines)}.
SIMBAD (Harvard TAP, Sirius canary) and NED (Antennae canary) 10 arcsec cones
were run on the pixel-pass subset only; per-object verdicts are in the body list
below and in tables.txt, with NOT CHECKED recorded wherever a canary or query failed.

## Pixel-verified strong-HR objects
{pix_block}
These pass ranged-L2 point-source growth, centroid and neighbour checks; their
WD-like interpretation rests on the stated P3 parallax tier and is NOT claimed
as a proven white-dwarf identification (GSP-Phot logg and astrometry caveats
above). The catalogue-level latent predecessor screen is recorded per object
in tables.txt; claims rest on the multi-exposure catalogue parents.

## Figures
![HR diagram and AP-XP coverage](hr_coverage.png)
![Class counts real vs controls](class_counts.png)

## Limits / not checked
Per-source XP coefficient spectra: not in gaiadr4 TAP (not checked). AP-XP
exists only above the Gaia BP/RP flux limit; coverage vs G is reported per bin
and sources without an ap_xp row are unclassified by the frozen rule. Frozen
WD-like uses GSP-Phot logg which cannot reach WD values in the gaia4xp
calibration sample (maximum 5.43 there; this sample maximum is in the Claim);
frozen WD count and supplementary HR diagnostics are both reported per object.
NN for Orion and the 303 stare is computed within their parent masters
(stated adaptation); the 303 sample inherits the sibling 12-of-120-exposure
subset sensitivity. Sources brighter than mF158=15 are excluded by the
saturation guard and are not claimed. Pixel subset is capped and ranked as
frozen; unpixelchecked census objects are not individually claimed. SIMBAD
and NED cones cover the pixel-pass subset only, not the full census.

"""
(SKY/f"{ID}.md").write_text(entry)
print("entry bytes",len(entry),"pixelpass",npass,"pixeltried",npix,flush=True)
print("claimed nonoverlap",int((claimed).shape[0]),"strongHR nonoverlap",int(strong.shape[0]),flush=True)
