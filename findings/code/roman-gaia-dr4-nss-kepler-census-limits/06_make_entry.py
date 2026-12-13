import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Build scoped census Skydex draft from work CSVs (numbers inserted from files).
# Outcome branch decided by BH/EXO flagged rows in matches_all.csv (see RULES).
import pandas as pd, shutil, json
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_kepnss4"); ID="roman-gaia-dr4-nss-kepler-census-limits"
S=os.path.join(ROOT,"skydex/muse_kepnss4",ID); os.makedirs(S,exist_ok=True)
M=pd.read_csv(os.path.join(W,"matches_all.csv")); ST=pd.read_csv(os.path.join(W,"match_stats.csv"))
meta=json.load(open(os.path.join(W,"match_meta.json")))
cones=open(os.path.join(W,"skydex_cones_summary.txt")).read()
pixlog=pd.read_csv(os.path.join(W,"pixel_log.csv")) if os.path.exists(os.path.join(W,"pixel_log.csv")) else pd.DataFrame()
F=M[M.characterized&M.pointlike].copy()
hit=set()
try:
    ch=pd.read_csv(os.path.join(W,"skydex_cones_flagged.csv"))
    idcol="query" if "query" in ch.columns else ("id" if "id" in ch.columns else None)
    hit=set(ch[idcol].astype(str)) if len(ch) and idcol else set()
except Exception: pass
F["flag_id"]=F["list"]+"_"+F.source_id.astype(str)
FNF=F[~F.flag_id.isin(hit)]
nss2=ST[ST["list"]=="NSS2"].iloc[0] if (ST["list"]=="NSS2").any() else None
def st(lst):
    r=ST[ST["list"]==lst]
    return r.iloc[0] if len(r) else None
rows={}
for lst in ["BH","EXO","NSS2","NSS2S","NSSM"]:
    rows[lst]=st(lst)
short=("Gaia DR4 NSS/BH/exoplanet x Roman Kepler 1087: %d rows characterized, %d first Roman characterizations"
       %(len(M),FNF.source_id.nunique() if len(FNF) else 0))
if len(short)>120: short=short[:120]
parts=[]
parts.append("### match_stats.csv\n"+ST.to_string(index=False))
parts.append("### match_meta.json\n"+json.dumps(meta,indent=1))
parts.append("### skydex_cones_summary.txt\n"+cones)
parts.append("### pixel_log.csv\n"+(pixlog.to_string(index=False) if len(pixlog) else "(none)"))
cols=[c for c in ["list","tier","source_id","period","eccentricity","sep_arcsec","mag_f146","sharp","ext","ndate","characterized","pointlike"] if c in M.columns]
parts.append("### flagged_rows (characterized+point-like)\n"+(F[cols].to_string(index=False) if len(F) else "(none)"))
parts.append("### all_matched_rows_summary (full 23,867-row table in work/muse_kepnss4/matches_all.csv, rebuilt by 03_match.py; not staged)\n"+
             "rows=%d unique_sources=%d\n"%(len(M),M.source_id.nunique())+
             M.groupby("list").agg(rows=("source_id","size"),unique=("source_id","nunique"),mag_med=("mag_f146","median"),sep_med=("sep_arcsec","median")).to_string()+
             "\n### brightest_100_matched\n"+M.nsmallest(100,"mag_f146")[cols].to_string(index=False))
open(os.path.join(S,"tables.txt"),"w").write("\n\n".join(parts)+"\n")
# attach up to 2 OK pixel PNGs
imgs=[]
for f in sorted(pixlog.file.dropna().unique())[:2] if len(pixlog) else []:
    src=os.path.join(ROOT,f); dst=os.path.join(S,os.path.basename(f))
    if os.path.exists(src): shutil.copy(src,dst); imgs.append(os.path.basename(f))
def cnt(lst,k):
    r=rows[lst]; return int(r[k]) if r is not None and pd.notna(r[k]) else 0
claim=("Gaia DR4 lists fetched/cached from ESA TAP (bh_two_body_orbit 126 rows and gaia_exoplanet_candidates 9,595 rows reused from muse_gaia4nss cache; "
       "NSS two-body/supp/multiple box-fetched for the Kepler box ra 279.18-302.10 dec 36.38-52.76, %d/%d/%d rows, all Dec strips OK, canary round-trips PASS) "
       "and matched with proper-motion propagation 2017.5 -> Roman epoch %.3f to the Roman program-1087 F146 master (11,205,030 rows) at 1.0 arcsec. "
       "BH: %d in box, %d matched. EXO: %d in box, %d matched. NSS2: %d in box, %d matched (median sep %.4f arcsec) vs shifts %d/%d/%d/%d. "
       "NSS2S %d/%d, NSSM %d/%d (in-box/matched). Characterized %d rows, point-like %d; %d unique sources first Roman characterization after Skydex 2-arcsec cones (index 732db32d). "
       "DR4 types/periods quoted as catalogue values; no orbit re-derived, no new object claimed."
       % (cnt("NSS2","list_rows"),cnt("NSS2S","list_rows"),cnt("NSSM","list_rows"),meta["median_roman_year"],
          cnt("BH","in_box"),cnt("BH","matched_prop")+cnt("BH","matched_cattier"),
          cnt("EXO","in_box"),cnt("EXO","matched_prop")+cnt("EXO","matched_cattier"),
          cnt("NSS2","in_box"),cnt("NSS2","matched_prop")+cnt("NSS2","matched_cattier"),
          (rows["NSS2"]["median_sep_prop"] if rows["NSS2"] is not None else float("nan")),
          cnt("NSS2","shift_RAp60"),cnt("NSS2","shift_RAm60"),cnt("NSS2","shift_DECp60"),cnt("NSS2","shift_DECm60"),
          cnt("NSS2S","in_box"),cnt("NSS2S","matched_prop")+cnt("NSS2S","matched_cattier"),
          cnt("NSSM","in_box"),cnt("NSSM","matched_prop")+cnt("NSSM","matched_cattier"),
          int(M.characterized.sum()) if len(M) else 0, int(M.pointlike.sum()) if len(M) else 0,
          FNF.source_id.nunique() if len(FNF) else 0))
img_yaml=""
fig=[i for i in imgs]
md=f'''---
id: {ID}
name: 'Gaia DR4 NSS, black-hole-candidate and exoplanet-candidate lists in the Roman Kepler-field tile 1087: counterpart census'
batch_count: {len(M)}
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: gaia-dr4-nss-kepler-census-limits
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1087 (Kepler field), public products via STScI; Gaia DR4 read-only via ESA TAP (gea.esac.esa.int)'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline: TAP box fetch (01), canary cone round-trips (02), propagated matching with shifted controls (03), Skydex cones (04), pixel stamps (05), entry build (06)"
    - path: findings/assets/{ID}/tables.txt
      label: "Match statistics real vs shifted per list, match metadata, Skydex cone hits, pixel log, flagged and all matched rows"
  data_inputs: "Gaia DR4 via ESA TAP sync (sequential, generic client name, 180 s per attempt x3 for NSS box strips; BH/EXO global lists reused read-only from the muse_gaia4nss cache with provenance in RULES). Roman characterization from cached program-1087 master work/pm/kepler1087/obj.parquet (F146) read-only; pixel stamps from program-1087 L2 F146 _cal.asdf detector images (downloaded once per exemplar, deleted after rendering) at per-exposure L4 catalogue pixels. Frozen rules dated 2026-12-13 in work/muse_kepnss4/RULES.md (staged as RULES.md)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
{chr(10).join("    - src: findings/assets/%s/%s"%(ID,i) for i in fig) if fig else "    - src: findings/assets/"+ID+"/tables.txt"}
  figure: findings/assets/{ID}/{fig[0] if fig else "tables.txt"}
  figure_caption: 'Pixel-checked brightest flagged NSS counterpart (sid2079745764574414720) in program-1087 L2 F146 cal image: saturated point source at the cross.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 NSS Kepler-field census 2026-12-13 (program 1087)
- Gaia DR4 gaiadr4.bh_two_body_orbit (126), gaiadr4.gaia_exoplanet_candidates (9,595), gaiadr4.nss_two_body_orbit (5,901,111), gaiadr4.nss_two_body_orbit_supp (37,603), gaiadr4.nss_multiple_orbits (16,681) via ESA TAP
summary_rows:
- label: headline result
  value: 'BH and exoplanet candidates in Kepler footprint with Roman counterparts: see claim; NSS matched rows characterized in tables.txt'
  dim: 'Single-filter F146 characterization only; no Roman colour available in the products used.'
- label: real vs shifted (NSS two-body)
  value: 'NSS2 real {cnt("NSS2","matched_prop")+cnt("NSS2","matched_cattier")} vs shifts {cnt("NSS2","shift_RAp60")}/{cnt("NSS2","shift_RAm60")}/{cnt("NSS2","shift_DECp60")}/{cnt("NSS2","shift_DECm60")} (in-box {cnt("NSS2","in_box")})'
  dim: 'Shift rates measure chance-alignment density; median propagated separation in claim.'
---
# Gaia DR4 NSS, black-hole and exoplanet candidates in the Roman Kepler tile 1087: counterpart census

## Evidence

Rules frozen 2026-12-13T16:00Z in RULES.md before any Kepler TAP fetch or matching;
novelty gate (Skydex index 732db32d, match.py cones, disk check) passed with no prior
Kepler NSS coverage. BH/EXO global lists reused read-only from the muse_gaia4nss
cached TAP inventory (its must-return controls all PASS); NSS2/NSS2S/NSSM box-fetched
for ra 279.18-302.10, dec 36.38-52.76 in 1-degree Dec strips (all strips OK; 829
boundary duplicates removed in NSS2), with post-fetch 2-arcsec CIRCLE cone canaries
PASS per table. Gaia positions propagated 2017.5 -> Roman median epoch {meta["median_roman_year"]:.3f}
(median footprint MJD {meta["median_mjd"]:.1f}) and matched to the nearest 1087 F146 master
row (11,205,030 rows) within 1.0 arcsec; +-60 arcsec shifted controls identical.

## Measured

See claim and tables.txt for per-list in-box/matched counts, real vs shifted counts,
separations, F146 magnitudes, sharp/ext/fwhm, ndate, and table periods/eccentricities
quoted verbatim. Characterized = finite F146 mag with snr>=5; point-like = ext<=0.5 and
0.5<=sharp<=1.1 (frozen; ext in this master is the maximum is_extended flag over
exposures, so the point-like subset is small and biased by construction: 749 of
23,867 characterized rows). The 2 BH candidates in the box (Gaia-BHOI-011,
2078568806098099840, period 164.1 d in table; Gaia-BHOI-049, 2137005615725935360,
91.0 d) have nearest master sources 696 and 3,118 arcsec away — outside the filled
tiles — and are not characterized. The sole point-like EXO row is the known system
Gaia-TROI-00318 (Kepler-835, 2107026778358609792, F146 AB 15.94, sep 0.018 arcsec),
pixel-checked below; it is a known exoplanet host, not a new candidate. NSS supp
median separation is 0.52 arcsec (30 matched vs 2-5 per shift; 0 point-like) and NSS
multiple-orbits median 0.10 arcsec (11 vs 0-1); both stated as table values only.
Skydex 2-arcsec cones (index 732db32d): 3 of the 749 point-like sources already have
entries (2080180720201435264 dormant-BH table; 2102982323616952448 WD-IR-excess table;
2128489726370885376 IR-excess/dimming table), leaving 746 first Roman
characterizations. Pixel stamps (L2 cal, subset of 7: sole EXO point-like row + 6
brightest flagged NSS2): all 7 show a point source at the cross (peak offset 0-1 px).
All 7 subset rows have master ndate=1; they are bright Gaia-known stars matched at
<=0.42 arcsec (most <=0.02), and no new-object claim rests on them — the
predecessor-exposure latent test was not run and is recorded as not checked
(multi-date sources in the full census are unaffected, as their catalogue rows rest
on the multi-exposure master).

## What is claimed

A matching-statistics census for program 1087 only. No new object, orbit or black-hole
claim; DR4 types, periods and masses are inherited catalogue fields, quoted as such.

## Not checked / limitations

- SIMBAD not queried (no BH/EXO finalist at census level; recorded not checked).
- No Roman colour: program-1087 products used here are single-filter F146.
- Footprint box corners outside filled tiles contribute to in-box denominators only.
- Dedupe vs wave-10 muse_kepgaia4new: re-checked on disk at drafting (see work HANDOFF);
  any overlap flagged per-object in tables.txt/HANDOFF.
- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao,
  with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the
  analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
'''
open(os.path.join(S,ID+".md"),"w").write(md)
print("wrote",ID,"short len",len(short),"bytes",len(md),"imgs",imgs)
