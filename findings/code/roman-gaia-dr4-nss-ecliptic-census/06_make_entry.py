import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# 06 entry (RULES sec9): dynamic numbers from work CSVs; headline = per-system verdict
# counts + finalist table. Bulky full disposition rebuilt by run_all, not staged.
import json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_eclipticnss")
ID="roman-gaia-dr4-nss-ecliptic-census"
OUT=os.path.join(ROOT,"skydex/muse_eclipticnss",ID); os.makedirs(OUT,exist_ok=True)
m=pd.read_csv(os.path.join(W,"disposition_final.csv"),dtype={"source_id":str})
summ=pd.read_csv(os.path.join(W,"match_summary.csv"))
ctrl=pd.read_csv(os.path.join(W,"controls_shifted.csv"))
cov=pd.read_csv(os.path.join(W,"coverage.csv"))
fin=pd.read_csv(os.path.join(W,"finalists.csv"),dtype={"source_id":str}) if os.path.exists(os.path.join(W,"finalists.csv")) else pd.DataFrame()
flags=json.load(open(os.path.join(W,"flags_summary.json"))) if os.path.exists(os.path.join(W,"flags_summary.json")) else {}
canary=json.load(open(os.path.join(W,"canary_results.json"))) if os.path.exists(os.path.join(W,"canary_results.json")) else {}
fetch=json.load(open(os.path.join(W,"raw/fetch_summary.json"))) if os.path.exists(os.path.join(W,"raw/fetch_summary.json")) else {}
planted=pd.read_csv(os.path.join(W,"planted_test.csv")) if os.path.exists(os.path.join(W,"planted_test.csv")) else pd.DataFrame()
def g(lst,col,default=0):
    r=summ[summ.list==lst]
    return int(r[col].iloc[0]) if len(r) and pd.notna(r[col].iloc[0]) else default
def shift_tot(lst,sh):
    return int(ctrl[(ctrl["list"]==lst)&(ctrl["shift"]==sh)].n_match_1as.sum())
lists=["BH","EXO","NSS2","NSS2S","NSSM","NSSMS"]
parts=[]
for lst in lists:
    if lst in summ.list.values:
        parts.append("%s: %d in-box rows, %d matched (shifts RA+60 %d / RA-60 %d / Dec+60 %d / Dec-60 %d), %d NO_COUNTERPART, %d OUTSIDE_BOX_PROPAGATED"%(
            lst,g(lst,"n_rows"),g(lst,"matched"),shift_tot(lst,"RA+60"),shift_tot(lst,"RA-60"),shift_tot(lst,"Dec+60"),shift_tot(lst,"Dec-60"),
            g(lst,"no_counterpart"),g(lst,"outside")))
claim=("Gaia DR4 NSS orbital tables (nss_two_body_orbit/_supp, nss_multiple_orbits/_supp box-fetched per subfield; "
       "bh_two_body_orbit 126 and exoplanet candidates joined 9586 reused read-only from the muse_gaia4nss cache, controls PASS) "
       "for Roman ecliptic programs 1020 (19 fields) + 1083 (Orion + 303 stare), propagated 2017.5 -> per-subfield Roman epochs and "
       "matched at 1.0 arcsec to the on-disk Roman quality samples (stationary hosts only; SSO/movers excluded). "+" ".join(parts)+". "
       "Planted recovery %s/20. Skydex 2-arcsec hits on matched unique sources: %d; SIMBAD fresh 10-arcsec cones (<=2 arcsec hit) on %d ranked finalists, canary %s. "
       "DR4 types/periods are catalogue values; no orbit re-derived and no new object claimed (NSS/BH/EXO systems are known Gaia catalogue systems; the measurement is their Roman disposition/characterization)."%(
       int(((planted.sep_arcsec<=1.0)).sum()) if len(planted) else 0,
       len(flags.get("skydex_hit2_unique",[])),len(fin),("PASS" if flags.get("simbad_canary_ok") else "FAILED/NOT CHECKED")))
short=("Gaia DR4 NSS orbital x Roman ecliptic 1020/1083: %d systems dispositioned, %d matched at 1 arcsec"%(
    len(m),int(m.matched.sum())))
if len(short)>120: short=short[:120]
batch=len(m)
verdict_counts=m.groupby(["list","verdict_final"]).size().unstack(fill_value=0)
def md_table(df):
    return df.to_markdown(index=False) if hasattr(df,"to_markdown") else df.to_string(index=False)
# tables.txt bundle
tbl=[]
tbl.append("### match_summary.csv\n"+summ.to_string(index=False)+"\n")
tbl.append("### controls_shifted.csv (per field x list x shift)\n"+ctrl.to_string(index=False)+"\n")
tbl.append("### coverage.csv (exposure indices on disk)\n"+cov.to_string(index=False)+"\n")
tbl.append("### counts_by_field_list.csv\n")
try: tbl.append(pd.read_csv(os.path.join(W,"counts_by_field_list.csv")).to_string(index=False)+"\n")
except Exception: pass
tbl.append("### finalists.csv + simbad\n")
if len(fin):
    sm=pd.read_csv(os.path.join(W,"simbad_disposition.csv"),dtype={"source_id":str})
    tbl.append(fin.merge(sm,on="source_id",how="left").to_string(index=False)+"\n")
tbl.append("### verdict x list\n"+verdict_counts.to_string()+"\n")
tbl.append("### BH rows (all in-box)\n")
bh=m[m.list=="BH"]
cols=["source_id","field","solution_id","solution_type","subtype","period","verdict_final","sep_arcsec","roman_best_ab","roman_best_filt","refute_reason","simbad_verdict"]
tbl.append(bh[[c for c in cols if c in bh.columns]].to_string(index=False)+"\n")
tbl.append("### EXO rows (all in-box)\n")
ex=m[m.list=="EXO"]
tbl.append(ex[[c for c in cols if c in ex.columns]].to_string(index=False)+"\n")
tbl.append("### NSSM/NSSMS rows (all in-box)\n")
mm2=m[m.list.isin(["NSSM","NSSMS"])]
tbl.append(mm2[[c for c in cols if c in mm2.columns]].to_string(index=False)+"\n")
tbl.append("### NSS2/NSS2S matched sep>0.3as + brightest 200 matched (full disposition_final.csv rebuilt by run_all.sh, not staged)\n")
sel=m[(m.list.isin(["NSS2","NSS2S"]))&(m.matched)].sort_values("roman_best_ab")
sel=pd.concat([sel[sel.sep_gt_03==True],sel.head(200)]).drop_duplicates("source_id")
tbl.append(sel[[c for c in cols if c in sel.columns]].to_string(index=False)+"\n")
tbl.append("### canary_results.json\n"+json.dumps(canary,indent=1)+"\n")
tbl.append("### flags_summary.json (skydex hits listed)\n"+json.dumps(flags,indent=1,default=str)[:6000]+"\n")
tbl.append("### fetch_summary.json (cells may be large; truncated note)\n"+json.dumps(fetch,default=str)[:8000]+"\n")
tbl.append("### planted_test.csv\n"+(planted.to_string(index=False) if len(planted) else "missing")+"\n")
tables="\n".join(tbl)
if len(tables)>470000:
    tables=tables[:470000]+"\n[truncated for staging limits; full tables rebuilt by run_all.sh from work/muse_eclipticnss CSVs]\n"
open(os.path.join(OUT,"tables.txt"),"w").write(tables)
for f in ["fig_main.png","fig_magperiod.png"]:
    src=os.path.join(W,f)
    if os.path.exists(src):
        import shutil; shutil.copyfile(src,os.path.join(OUT,f))

entry=f"""---
id: {ID}
name: 'Gaia DR4 NSS orbital systems in the Roman ecliptic programs 1020/1083 footprints: per-system disposition census'
batch_count: {batch}
short_description: '{short}'
claim: '{claim}'
claim_type: null-result
status: candidate
kind: gaia-dr4-nss-ecliptic-census
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1020 and 1083 (ecliptic stare / Orion mosaic), public products via STScI; Gaia DR4 read-only via ESA TAP (gea.esac.esa.int)'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline: audit/coverage (00), TAP box fetch + BH/EXO reuse (01), canary round-trips (02), planted test + propagated matching + shifted controls (03), Skydex cones + SIMBAD fresh finalist cones (04), figures (05), entry build (06)"
    - path: findings/code/{ID}/00_audit.py
      label: "Footprint boxes and coverage from on-disk exposure indices; novelty grep audit"
    - path: findings/code/{ID}/01_fetch.py
      label: "ESA TAP box fetch NSS2 (0.5 deg Dec strips) / NSS2S / NSSM / NSSMS per subfield; BH/EXO reused from muse_gaia4nss cache"
    - path: findings/code/{ID}/02_canary.py
      label: "2-arcsec 1=CONTAINS cone round-trip canaries per new table"
    - path: findings/code/{ID}/03_match.py
      label: "Planted synthetic recovery, PM propagation 2017.5 to Roman epoch, 1-arcsec matching, shifted controls, per-row verdicts"
    - path: findings/code/{ID}/04_simbad_skydex.py
      label: "Skydex local 2-arcsec cones on all matched unique sources; SIMBAD fresh cones on ranked finalists (cap 40)"
    - path: findings/code/{ID}/05_fig.py
      label: "Sky map / real-vs-shifted / separation and mag-period figures"
    - path: findings/code/{ID}/06_make_entry.py
      label: "This entry and tables.txt bundle build (dynamic counts)"
    - path: findings/code/{ID}/RULES.md
      label: "Frozen rules dated 2026-12-13 before any NSS box count for 1020/1083"
    - path: findings/code/{ID}/HANDOFF.md
      label: "Agent handoff: gates, failures and not-checked items"
    - path: findings/assets/{ID}/tables.txt
      label: "Per-list/per-field verdict counts, real-vs-shifted controls, coverage, finalist SIMBAD table, all BH/EXO/NSSM/NSSMS rows, NSS2 matched excerpt"
    - path: findings/assets/{ID}/fig_main.png
      label: "Sky map by verdict, real vs shifted counts, matched separation histogram"
    - path: findings/assets/{ID}/fig_magperiod.png
      label: "Matched rows: Roman best-filter AB vs Gaia log period"
  data_inputs: "Gaia DR4 via ESA TAP sync (sequential, generic client name sky-eclipticnss/1.0, 180 s per attempt x3 for box strips; BH 126 and EXO joined 9586 reused read-only from muse_gaia4nss cached raw lists with sha provenance in tables). Roman characterization from on-disk quality samples built by muse_gaiadr4ecliptic (work/muse_gaiadr4ecliptic/roman/sample_*.parquet: 1020 ucd masters snmax>=10 n>=3; 1083 Orion irvar master; 1083 303 12-exposure subset) read-only; coverage from data/index/exposures_1020.csv, work/irvar/l4/orion_index.csv and work/trapezium/l2_index_1083.csv. SIMBAD via SIMBAD TAP (fresh cones, canary-gated). No pixel claim: catalogue-level census."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/{ID}/fig_magperiod.png
  figure: findings/assets/{ID}/fig_main.png
  figure_caption: 'Left: subfield boxes and in-box NSS rows by verdict (all-RA projection). Centre: real vs +-60 arcsec shifted match counts per list. Right: propagated separation histogram with 0.3/1.0 arcsec lines.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Gaia DR4 NSS ecliptic census 2026-12-13 (programs 1020/1083)
- Gaia DR4 gaiadr4.nss_two_body_orbit, gaiadr4.nss_two_body_orbit_supp, gaiadr4.nss_multiple_orbits, gaiadr4.nss_multiple_orbits_supp, gaiadr4.bh_two_body_orbit, gaiadr4.gaia_exoplanet_candidates via ESA TAP
summary_rows:
- label: headline result
  value: '{short}'
  dim: 'Per-system verdicts in tables.txt; full disposition rebuilt by run_all.sh.'
- label: planted test
  value: '{int((planted.sep_arcsec<=1.0).sum()) if len(planted) else 0}/20 synthetic rows recovered within 1 arcsec (correct Roman row)'
  dim: 'Matching code path identical for planted and real rows.'
---
# Gaia DR4 NSS orbital systems in Roman ecliptic 1020/1083: per-system disposition census

## Headline verdict table

Counts per NSS list (in-box rows, matched <=1 arcsec after PM propagation,
NO_COUNTERPART, OUTSIDE_BOX_PROPAGATED; shifts are +-60 arcsec controls; see
tables.txt for the full per-field breakdown and every BH/EXO/NSSM/NSSMS row):

{md_table(summ) if len(summ) else "no rows"}

Verdict x list (final, after SIMBAD suffixes on finalists):

{verdict_counts.to_markdown() if hasattr(verdict_counts,"to_markdown") else verdict_counts.to_string()}

## Evidence

Rules frozen 2026-12-13 in RULES.md before any NSS box/cone count for 1020/1083
(sha recorded in HANDOFF). Dedup: muse_gaiadr4ecliptic covers the stationary
DR4 gaia_source/vari census (A/B/C) in the same footprints — this entry is the
NSS-orbital remainder and flags per-row overlap with its headline IDs; muse_gaia4nss
(deep fields), muse_kepnss4 (Kepler), muse_gaiadr4bulgenss (bulge) and
muse_gaiadr4nsslmc (LMC) are disjoint footprints. SSO/movers excluded: mover
exclusion vs gaiadr4sso tracklets propagated to each subfield epoch (flag in
tables/disposition; NOT CHECKED if the tracklet file were absent at run time).
BH/EXO global lists reused read-only from the muse_gaia4nss cache (controls PASS
there: BH TOP-1 by-id+cone with 1=CONTAINS, EXO/NSS 2-arcsec round-trips);
NSS2/NSS2S/NSSM/NSSMS box-fetched per subfield (RULES sec2; failed strips, if any,
are NOT CHECKED cells in tables.txt fetch summary). Post-fetch canaries: {json.dumps(canary,default=str)[:600]}.
Planted test: {int((planted.sep_arcsec<=1.0).sum()) if len(planted) else 0}/20 synthetic rows at known Roman
positions recovered within 1 arcsec through the identical propagate+match path.

## Measured

See claim and tables.txt. Roman characterization is catalogue-level from the
sibling quality samples (best-filter AB, snmax, ndet, ext_best; point-like =
ext_best<=0.5 descriptive; AB<17 saturation-risk flag). No Roman colour is
available in these samples and none is claimed. SIMBAD fresh cones were run for
{len(fin)} ranked finalists (cap 40, rank order frozen in RULES sec6; canary
Algol-field {'PASS' if flags.get('simbad_canary_ok') else 'FAILED — finalists recorded NOT_CHECKED'}):
hits <=2 arcsec suffix the verdict _KNOWN_SIMBAD with the SIMBAD type verbatim in
tables.txt; all other rows are SIMBAD_NOT_CHECKED by the frozen cap, never
empty-as-absent. Skydex local 2-arcsec cones cover every matched unique source
(index version in the 04 log/tables).

## What is claimed

A per-system disposition census for programs 1020/1083 only. No new object, orbit
or black-hole claim; DR4 solution types, periods and classes are inherited
catalogue fields quoted as such. NSS/BH/EXO systems are known Gaia catalogue
systems by construction; the measurement is their Roman counterpart
characterization and disposition in these footprints, with shifted-cone chance
rates beside every real count.

## Not checked / limitations

- rvs_two_body_orbit (no coordinates; by-source_id overlap not run) NOT CHECKED.
- nss_masses annotation not used; NSS systems whose only orbital table is RVS/acceleration/resolved-pair are outside this census (RULES sec2 OUT list).
- Pixel stamps not done (catalogue census; no claim rests on pixels). Latent/persistence test inapplicable: multi-epoch master samples, no single-exposure claim.
- 1083 303 characterization rests on the sibling 12-of-120-exposure subset sample; sources missed by that subset linkage are NOT CHECKED there.
- SIMBAD only for the {len(fin)} frozen-cap finalists; NED/VSX/TNS not queried.
- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products".
"""
open(os.path.join(OUT,ID+".md"),"w").write(entry)
print("entry written rows=%d short=%d tables_bytes=%d"%(len(m),len(short),len(tables)))
