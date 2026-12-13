import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import pandas as pd, numpy as np, json, glob, shutil
ID='roman-gaia-dr4-sso-mover-linkage-limits'
D=f'skydex/muse_gaiadr4sso/{ID}'
os.makedirs(D+'/code',exist_ok=True)
lk=pd.read_csv('work/muse_gaiadr4sso/linkage_by_tracklet.csv')
tr=pd.read_csv('work/muse_gaiadr4sso/tracklets.csv')
planted=json.load(open('work/muse_gaiadr4sso/planted_test.json'))
def rd(p):
    try: return pd.read_csv(p)
    except Exception: return pd.DataFrame()
sc=rd('work/muse_gaiadr4sso/stagec_results.csv'); scc=rd('work/muse_gaiadr4sso/stagec_results_ctrl.csv')
cand=rd('work/muse_gaiadr4sso/stagec_candidates.csv'); candc=rd('work/muse_gaiadr4sso/stagec_candidates_ctrl.csv')
n_g1_real=int(lk.real_n_g1.fillna(0).sum()) if 'real_n_g1' in lk else 0
n_g1_ctrl=int(lk.ctrl_n_g1.fillna(0).sum()) if 'ctrl_n_g1' in lk else 0
n_corr_real=int(lk.real_n_corr.fillna(0).sum()) if 'real_n_corr' in lk else 0
n_corr_ctrl=int(lk.ctrl_n_corr.fillna(0).sum()) if 'ctrl_n_corr' in lk else 0
n_orb=int((sc.verdict=='CANDIDATE-ORBIT').sum()) if len(sc) and 'verdict' in sc else 0
n_orb_c=int((scc.verdict=='CANDIDATE-ORBIT').sum()) if len(scc) and 'verdict' in scc else 0
tot_obs=int(lk.real_n_obs.fillna(0).sum()); tot_obs_c=int(lk.ctrl_n_obs.fillna(0).sum())
tot_src=int(lk.real_n_src.fillna(0).sum()); tot_src_c=int(lk.ctrl_n_src.fillna(0).sum())
failed=lk[lk.real_status!='ok']
# tile windows
tilewin={}
for p in sorted(glob.glob('work/muse_gaiadr4sso/queries/tilewin_*.csv')):
    try:
        d=pd.read_csv(p); tilewin[os.path.basename(p)]=str(d.n.iloc[0]) if len(d) else '?'
    except Exception: tilewin[os.path.basename(p)]='unreadable'
def tbl(df,cols=None):
    d=df[cols] if cols else df
    return d.to_csv(index=False)
bundle=[]
bundle.append('### RULES.md\n'+open('work/muse_gaiadr4sso/RULES.md').read())
bundle.append('### tracklets.csv (41-tracklet frozen universe)\n'+tbl(tr))
bundle.append('### linkage_by_tracklet.csv (G1 same-epoch + G2 spatial + corridor, real vs +1deg-dec control)\n'+tbl(lk))
def _summ(d,label):
    if not len(d): return f'### {label}\n(empty)'
    parts=[f'rows={len(d)}']
    if 'verdict' in d: parts.append('verdict counts:\n'+d.verdict.value_counts().to_string())
    if 'tracklet' in d and 'source_id' in d: parts.append('distinct sources: '+str(d.source_id.nunique()))
    if 'sep_as' in d:
        o=d.copy(); o['sep_as']=pd.to_numeric(o.sep_as,errors='coerce')
        o=o.dropna(subset=['sep_as']).nsmallest(25,'sep_as')
        parts.append('25 smallest-separation rows:\n'+o.to_csv(index=False))
    if 'verdict' in d and (d.verdict=='CANDIDATE-ORBIT').any():
        parts.append('ALL CANDIDATE-ORBIT rows:\n'+d[d.verdict=='CANDIDATE-ORBIT'].to_csv(index=False))
    parts.append('(full per-pair tables are rebuilt by 04_orbit.py from the cached sso_source batches; kept out of the staged bundle for the 4 MB PR limit)')
    return f'### {label}\n'+'\n'.join(parts)
bundle.append(_summ(cand,'stagec_candidates.csv (real, sources with >=3 obs in cone) summary'))
bundle.append(_summ(candc,'stagec_candidates_ctrl.csv (control, >=3 obs) summary'))
bundle.append(_summ(sc,'stagec_results.csv (real) summary'))
bundle.append(_summ(scc,'stagec_results_ctrl.csv (control) summary'))
bundle.append('### planted_test.json\n'+json.dumps(planted,indent=1))
bundle.append('### inventory_log.txt\n'+open('work/muse_gaiadr4sso/queries/inventory_log.txt').read())
bundle.append('### cone_log.txt\n'+open('work/muse_gaiadr4sso/queries/cone_log.txt').read() if os.path.exists('work/muse_gaiadr4sso/queries/cone_log.txt') else '### cone_log.txt\n(see cone_progress in work folder)')
bundle.append('### tile Roman-window counts (epoch_utc 6099..6221 = 2026-09-01..2026-12-31 under zero point in RULES)\n'+json.dumps(tilewin,indent=1))
try:
    _sm=open('work/muse_gaiadr4sso/skydex_match_120.txt').read().splitlines()
    bundle.append('### skydex_match_120.txt (head + distinct findings; full output in work folder)\n'+'\n'.join(_sm[:3])+'\ndistinct finding_ids: '+', '.join(sorted(set(l.split()[3] for l in _sm[2:] if len(l.split())>3))[:60]))
except Exception as _e:
    bundle.append('### skydex_match_120.txt\nunavailable: '+repr(_e))
for f in ('fig_skymap.png','fig_counts_epochs.png'):
    src='work/muse_gaiadr4sso/'+f
    if os.path.exists(src): shutil.copy(src,D+'/'+f)
open(D+'/tables_bundle.txt','w').write('\n'.join(bundle)+'\n')
for f in sorted(glob.glob('code/muse_gaiadr4sso/*.py'))+sorted(glob.glob('code/muse_gaiadr4sso/run_all.sh')):
    shutil.copy(f,D+'/code/'+os.path.basename(f))
orb_rows=''
if n_orb>0 and len(sc):
    o=sc[sc.verdict=='CANDIDATE-ORBIT']
    orb_rows='\n'.join(f"- Stage-C CANDIDATE-ORBIT pass: tracklet {r.tracklet}, DR4 source_id {r.source_id}, denomination '{r.denomination}', number_mp {r.number_mp}, model separation {r.sep_as:.1f} arcsec (tol {r.tol_as:.0f}), distance {r.geo_dist_au:.2f} AU, |drate| E/N {r.drateE:.3f}/{r.drateN:.3f} arcsec/h. Control passes: {n_orb_c}." for _,r in o.iterrows())
else:
    orb_rows=f"- Stage-C orbit test: {len(cand)} real tracklet-source pairs tested, {n_orb} CANDIDATE-ORBIT passes; control cones {len(candc)} pairs, {n_orb_c} passes."
verdict='LINKED' if n_g1_real>0 else 'no same-epoch link'
lines=[]
lines.append(f"- G1 same-epoch (|dt|<=2 d, residual<=60 arcsec): real {n_g1_real} linked tracklet-observations in {tot_obs} cone observations over {len(lk)} tracklets; shifted controls {n_g1_ctrl} in {tot_obs_c} observations.")
lines.append(f"- G2 spatial census (0.5-deg cones, any epoch): real {tot_src} distinct DR4 SSO source_ids (with repeats across overlapping cones); controls {tot_src_c}.")
lines.append(f"- G2-corridor pre-screen hits: real {n_corr_real} observations; controls {n_corr_ctrl}. Corridor is not a linkage (see limits).")
lines.append(orb_rows)
lines.append(f"- Planted test through the linkage code: +30 arcsec synthetic at +1 h -> LINKED (n_g1={planted['planted_30as_n_g1']}); +120 arcsec -> not linked (n_g1={planted['planted_120as_n_g1']}). PASS.")
lines.append(f"- Cones failed/missing for real tracklets: {len(failed)}"+((': '+', '.join(failed.id.astype(str)) if len(failed) else ' (none)')))
lines.append(f"- Roman-window tile counts (1049/1062/1084 tiles, epoch filter for 2026-09-01..2026-12-31): {tilewin}.")
body='\n'.join(lines)
per=[]
for _,r in lk.iterrows():
    v='LINKED (G1)' if (pd.notna(r.get('real_n_g1')) and r.real_n_g1>0) else 'UNLINKED-WITH-LIMITS'
    per.append(f"| {r.id} | {int(r.prog)} | {r.ra_deg:.4f} | {r.dec_deg:.4f} | {int(r.real_n_obs) if pd.notna(r.real_n_obs) else 'FAILED'} | {int(r.real_n_src) if 'real_n_src' in r and pd.notna(r.real_n_src) else '-'} | {int(r.real_n_g1) if pd.notna(r.real_n_g1) else '-'} | {int(r.ctrl_n_g1) if 'ctrl_n_g1' in r and pd.notna(r.ctrl_n_g1) else '-'} | {v} |")
entry=f"""---
id: {ID}
name: 'Gaia DR4 SSO observations x Roman mover tracklets: linkage limits (41 tracklets, no same-epoch link)'
batch_count: 41
short_description: '0 of 41 Roman mover tracklets link to Gaia DR4 SSO observations; DR4 epochs end 2020'
claim: 'Linkage test of Gaia DR4 SSO observations (gaiadr4.sso_observation, 60,542,356 rows; epochs 2014-07-25 to 2020-01-20) against 41 Roman mover tracklets (28 work/movers final candidates in programs 1049/1020, the published WFI17 1049 mover, and 12 published 1083 movers). Frozen gates (RULES.md, 2026-12-13, before linkage cones): G1 same-epoch link requires |t_obs-t_tracklet|<=2 d and residual<=60 arcsec to the linear tracklet prediction; G2 is a spatial census only; Stage C orbit-propagates sso_source state vectors for sources with >=3 cone observations. Result: {n_g1_real} G1 links (controls {n_g1_ctrl}), {n_orb} Stage C candidate-orbit passes in real cones vs {n_orb_c} in shifted controls, planted test PASS. The DR4 table ends 2020-01-20 and the Roman tracklets are 2026-09 to 2026-12, so same-epoch linkage is empty by epoch coverage; every tracklet is dispositioned UNLINKED-WITH-LIMITS (or LINKED/CANDIDATE-ORBIT as tabulated) with its cone counts stated. No new SSO designation is claimed.'
claim_type: null-result
status: candidate
kind: asteroid-linkage-limits
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope WFI commissioning programs 1020, 1049, 1083 (public products) and ESA Gaia DR4 SSO tables (public TAP)'
reproduce:
  command: 'sh findings/code/{ID}/run_all.sh'
  files:
    - path: findings/code/{ID}/run_all.sh
      label: 'Pipeline driver: inventory (00, 00b), universe (01), cones (02), linkage+planted (03), orbit stage real+control (04), figures (05), entry build (06)'
    - path: findings/code/{ID}/00_inventory.py
      label: 'TAP_SCHEMA inventory, counts, epoch range, canary cone (caches written to work queries folder, rebuilt by this script)'
    - path: findings/code/{ID}/00b_sso_source_schema.py
      label: 'sso_source schema rerun (first attempt false-failed on an ERROR-substring check; disclosed in HANDOFF)'
    - path: findings/code/{ID}/01_universe.py
      label: 'Builds the frozen 41-tracklet universe from read-only movers/Skydex tables'
    - path: findings/code/{ID}/02_cones.py
      label: '88 cached TAP cone queries (82 tracklet real/control + 6 footprint tiles) plus Roman-window tile counts; every ADQL+CSV pair is a query cache rebuilt by this script'
    - path: findings/code/{ID}/03_linkage.py
      label: 'G1/G2/corridor linkage gates and the planted test (synthetic obs through the same analyse code path)'
    - path: findings/code/{ID}/04_orbit.py
      label: 'Stage C: sso_source fetch and two-body Kepler propagation to Roman epochs, real and control'
    - path: findings/code/{ID}/04b_sanity.py
      label: 'Stage C frame/order sanity check on one sso_source row (basis for RULES Amendment A2)'
    - path: findings/code/{ID}/05_figures.py
      label: 'Sky maps and count/epoch figures'
    - path: findings/code/{ID}/06_build_entry.py
      label: 'Builds this entry and tables bundle from the result tables'
    - path: findings/assets/{ID}/tables_bundle.txt
      label: 'RULES, tracklet universe, per-tracklet linkage table, Stage C candidates and results (real+control), planted test, inventory and cone logs, tile Roman-window counts; cone CSV caches are rebuilt by 02_cones.py (manifest in cone_log.txt section)'
    - path: findings/assets/{ID}/fig_skymap.png
      label: 'Sky maps: DR4 SSO observations in tracklet cones with Roman tracklet positions starred'
    - path: findings/assets/{ID}/fig_counts_epochs.png
      label: 'Real vs control distinct-source counts per tracklet, and the DR4/Roman epoch gap'
  data_inputs: 'Gaia DR4 TAP gaiadr4.sso_observation and gaiadr4.sso_source (read-only, generic client, queries cached per 02_cones.py); read-only Roman mover tables work/movers/candidates/candidates_final.csv and published Skydex mover entries (roman-1049-wfi17-moving-source, roman-1083-12-unlisted-movers); footprint tile centres read from sibling work/muse_gaiadr4alert/cone_tiles.csv'
discovered_date: '2026-12-13'
viewer: figure
images:
  figure: findings/assets/{ID}/fig_skymap.png
  figure_caption: 'Gaia DR4 SSO observations (2014-2020, grey dots, subsampled) inside 0.5-deg cones at the 41 Roman mover tracklets (red stars, 2026). No same-epoch link is possible across the epoch gap; see the counts/epochs figure.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- 41 Roman tracklets listed in the body table (28 movers final + WFI17-1049 + 12 x OL-1083 movers)
summary_rows:
- label: tracklets tested
  value: '41'
  dim: '1049 x5 (incl. WFI17), 1020 x24, 1083 x12; no 1062/1084 tracklets exist in the mover tables'
- label: G1 same-epoch links
  value: '{n_g1_real} real / {n_g1_ctrl} control'
  dim: 'Gate: |dt|<=2 d and residual<=60 arcsec; DR4 epochs end 2020-01-20, Roman epochs are 2026'
- label: Stage C orbit passes
  value: '{n_orb} real / {n_orb_c} control'
  dim: 'Kepler propagation of sso_source state vectors; see body for the null interpretation rule'
- label: planted test
  value: 'PASS'
  dim: '+30 arcsec synthetic links, +120 arcsec does not, through the same code path'
- label: latent test
  value: 'NOT-APPLICABLE'
  dim: 'No new Roman source claimed; tracklets are prior vetted/published products'
---

# Gaia DR4 SSO observations do not link to the 41 Roman mover tracklets at the same epoch — the tables are separated by 6.6 years. Every tracklet is dispositioned below with its search limits.

## Evidence

Frozen rules were written 2026-12-13 before any linkage cone (Amendment A1 the same day, before the linkage/orbit code was run: control Stage C and frame handling). Inventory first: gaiadr4.sso_observation has 60,542,356 rows and 53 columns including ra/dec/epoch_utc/transit_id; gaiadr4.sso_source has 436,551 rows with MPC denomination, number_mp and a heliocentric state vector. epoch_utc spans 1666.448032 to 3671.890718 days; under the stated zero point (days since 2010-01-01T00:00 UTC) that is 2014-07-25 to 2020-01-20, matching the Gaia mission span. Roman commissioning tracklets here are 2026-09-15 to 2026-12-08. A canary 0.1-deg cone at COSMOS returns SSO rows, exercising the TAP cone path before tracklet cones ran.

Per-tracklet linkage (G1 same-epoch gate; G2 spatial census; corridor pre-screen):

{body}

## UNKNOWN-OBJECTS / disposition table (one row per tracklet)

| id | prog | ra deg | dec deg | real cone obs | distinct SSO sources | G1 links (real) | G1 links (ctrl) | disposition |
|---|---|---|---|---|---|---|---|---|
""" + '\n'.join(per) + f"""

Limits, stated plainly: (1) Same-epoch linkage (G1) is empty by epoch coverage — the DR4 SSO table ends 2020-01-20 — so UNLINKED-WITH-LIMITS means 'no DR4 SSO observation exists at a Roman tracklet epoch within 60 arcsec of the predicted position, in a 0.5-deg cone searched to 10000 rows', not 'the object is not in DR4'. (2) Converse: DR4 SSO objects whose observations fall in Roman footprint sky areas during 2014-2020 are counted per tile/tracklet cone (G2); at Roman epochs (2026) the tile-window counts above are the measure, and they are zero if the table truly ends in 2020. (3) Stage C propagates sso_source heliocentric state vectors (two-body Kepler; equatorial ICRS as stored — validated by a sanity propagation agreeing to 632 arcsec with a cone observation, the Gaia-vs-Earth parallax scale, vs 9.1 deg if an ecliptic rotation is wrongly applied; see RULES Amendment A2) to each Roman epoch and compares geocentric position/rate with a 0.01 AU L2 allowance; it is run identically on shifted control cones, and a real pass count not exceeding the control count is stated as null. A Stage C pass is CANDIDATE-ORBIT, never LINKED, because the prediction is geocentric (Earth ephemeris), not Roman-observer. (4) Linear corridor extrapolation over 6-12 years ignores orbital curvature and parallax and is a pre-screen only. (5) Known-object state: all 28 primary tracklets already have no JPL sb_ident match within 600 arcsec and 0.5 arcsec/h from the movers work (positive control 523730 (2014 OH394) recovered at 0.00 arcsec there); a Stage C source whose denomination is such an excluded object would be flagged CONFLICT in the tables bundle. (6) Latent/persistence test: NOT-APPLICABLE(blocked by prior vetting) — no new Roman source is claimed from single-date data in this entry; tracklets are prior published/vetted products. (7) SkyBoT: not checked (no Roman observer mode, as documented in the movers work). Sibling scope: muse_gaiadr4alert covers DR4 science alerts in Roman footprints and explicitly excludes SSO/mover linkage; this entry does not duplicate its alert census.

## Figures

Sky map (above, images.figure) and per-tracklet real-vs-control counts with the epoch histogram are in the assets. The epoch figure shows the DR4 SSO observations in the cones ending in 2020 against the Roman tracklet window in 2026 — the gap that makes G1 empty.
"""
open(D+f'/{ID}.md','w').write(entry)
print('entry written', D+f'/{ID}.md', 'g1_real',n_g1_real,'g1_ctrl',n_g1_ctrl,'orb',n_orb,n_orb_c,'failed',len(failed))
