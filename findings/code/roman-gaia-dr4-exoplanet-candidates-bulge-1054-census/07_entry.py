import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
# Build the Skydex draft entry + bundled tables.txt from cached products (RULES s7-s8).
import json
import numpy as np, pandas as pd
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); W=os.path.join(ROOT,'work/muse_gaiadr4exobulge')
ID='roman-gaia-dr4-exoplanet-candidates-bulge-1054-census'
OUT=os.path.join(ROOT,'skydex/muse_gaiadr4exobulge',ID); os.makedirs(OUT,exist_ok=True)
def rd(p):
    try: return open(p).read()
    except Exception: return '(missing: %s)'%p
def hav(ra1,dec1,ra2,dec2):
    r1,d1,r2,d2=[np.radians(np.asarray(x,float)) for x in (ra1,dec1,ra2,dec2)]
    h=np.sin((d2-d1)/2)**2+np.cos(d1)*np.cos(d2)*np.sin((r2-r1)/2)**2
    return np.degrees(2*np.arcsin(np.sqrt(np.clip(h,0,1))))*3600
hosts=pd.read_csv(os.path.join(W,'tables/hosts_union.csv'),dtype={'source_id':str})
disp=pd.read_csv(os.path.join(W,'tables/hosts_disposition.csv'),dtype={'source_id':str})
lcv=pd.read_csv(os.path.join(W,'tables/lc_verdicts.csv'),dtype={'source_id':str})
stats=json.load(open(os.path.join(W,'tables/match_stats.json')))
prep=json.load(open(os.path.join(W,'tables/prepare_summary.json')))
nea=json.load(open(os.path.join(W,'tables/nea_summary.json')))
box=pd.read_csv(os.path.join(W,'raw/exo_box_bulge_crosscheck.csv'),dtype={'source_id':str})
h=hosts.iloc[0] if len(hosts) else None
def nearest_nea(table):
    d=pd.read_csv(os.path.join(W,'raw/nea_%s_bulgebox.csv'%table))
    sep=hav(h.ra_prop,h.dec_prop,d.ra.values,d.dec.values); k=int(np.argmin(sep))
    return float(sep[k]),str(d.iloc[k,0]),len(d)
nps=nearest_nea('pscomppars'); nto=nearest_nea('toi')
var=pd.read_csv(os.path.join(W,'raw/vari_joined_all.csv'),dtype={'source_id':str})
dd=np.hypot((var.ra-266.95)*np.cos(np.radians(-29.2)),var.dec+29.2); kv=dd.idxmin()
var_nearest=(float(dd[kv]),str(var.loc[kv,'source_id']),float(var.loc[kv,'transit_period']))
# tables.txt
T=[]
T.append('### match_stats.json'); T.append(json.dumps(stats,indent=1))
T.append(''); T.append('### hosts_union (in-footprint hosts, one row)')
T.append(hosts.to_csv(index=False))
T.append('### hosts_disposition (Skydex/NEA/SIMBAD/bulgepm per host)')
T.append(disp[['source_id','parent_table','tier','sep_arcsec','lc_verdict','skydex_10arcsec','nea_match','simbad_10arcsec','gaiadr4bulgepm_overlap']].to_csv(index=False))
T.append('### lc_verdicts.csv'); T.append(lcv.to_csv(index=False))
T.append('### exo in-box but NOT in footprint union (coverage-gap rows, catalogue positions)')
T.append(box[['source_id','gaia_candidate_id','ra','dec','pmra','pmdec','phot_g_mean_mag','bp_rp','parallax','origin','solution_type']].to_csv(index=False))
T.append('### vari_planetary_transit global')
T.append('global joined rows: %d; in-box (catalogue): 0; in-footprint: 0. Nearest row to box centre: source %s at %.3f deg, transit_period %.4f (catalogue value, units unstated in TAP_SCHEMA).'%(len(var),var_nearest[1],var_nearest[0],var_nearest[2]))
T.append(''); T.append('### inventory (00_tap_schema_inventory.py, 2026-12-13T06:27Z, before freeze)')
T.append('gaiadr4.gaia_exoplanet_candidates global n=9595 (own COUNT, PASS); gaiadr4.vari_planetary_transit global n=1007 (PASS; columns solution_id,source_id,transit_reference_time,transit_period,transit_depth,transit_duration,num_in_transit); gaiadr4.rvs_transit_description columns solution_id,source_id,transit_id,ccd_* (COUNT UNAVAILABLE HTTP408 x3; TOP5 OK) - excluded per RULES s1c (no ephemeris).')
T.append('exo cache verification: rows=%s unique source_id=%s sha256=%s (read-only reuse of the muse_gaia4nss global join; own TAP box cross-check reproduced the identical 3 in-box source_ids).'%(prep['exo_rows'],prep['exo_source_id_unique'],prep['exo_cache_sha256'][:16]))
T.append(''); T.append('### controls')
T.append('ESA TAP controls (02): C1 vari TOP1 join n=1 PASS; C2 exo TOP1 join n=1 PASS (source 2887262013499972864); C3 bulge 0.1-deg gaia_source cone n=20 PASS.')
T.append('Skydex control: AT 2026amvp cone via match.py (index c6143cc7cb52e2427473d1e06c3a824a33f33a80, 2026-12-13T05:40:37Z) returned 12 matches in 9 findings (PASS). Host cone 10 arcsec: 0 matches.')
T.append('NEA controls: pscomppars HAT-P-7 b box-cone n=1 PASS; toi TOI-700 n=4 PASS. Own TAP box over RA 264.3-269.6 Dec -31.6..-26.8: pscomppars n=%d, toi n=%d. Nearest to host: pscomppars %s at %.0f arcsec; toi %s at %.0f arcsec; none within 2 arcsec.'%(nps[2],nto[2],nps[1],nps[0],nto[1],nto[0]))
T.append('SIMBAD control: Algol cone returns * bet Per [SB*] (Harvard endpoint, PASS after mechanics amendment in 05_disposition.py; first DISTANCE-form attempt timed out on both endpoints and is retained in raw/disposition_log.txt). Host: %s.'%disp.iloc[0].simbad_10arcsec if len(disp) else '')
T.append(''); T.append('### injections')
T.append('NOT RUN: the single matched host is INSUFFICIENT-LC (no F146 LC entry within 0.5 arcsec; diagnostic: no LC entry within 10 arcsec), so the frozen injection grid (host-series injections) had no sufficient series to inject into. Prior sensitivity from the blind bulge search (muse_bulgetransit, staged limits entry): catalogue-level recovery essentially nil below 5% depth, ~1% even at 5% depth/P=0.05d/low-sigma - quoted as prior, not re-measured here.')
T.append(''); T.append('### roman sample')
T.append('Tile-master sample built by 01_prepare.py: %s rows from %s tiles (work/bulge2/tiles, read-only); host tile %s.'%(prep['roman_sample']['n_rows'],prep['roman_sample']['n_tiles'],h.roman_tile if h is not None else 'none'))
open(os.path.join(OUT,'tables.txt'),'w').write('\n'.join(T)+'\n')
# entry md
short='DR4 exoplanet candidates x bulge 1054: 1 in footprint (matched, saturated, dip INSUFFICIENT-LC), 0 transit-table in box'
assert len(short)<=120, len(short)
img1='findings/assets/%s/fig_footprint.png'%ID; img2='findings/assets/%s/fig_host_zoom.png'%ID
md=[]
md.append('---')
md.append('id: %s'%ID)
md.append("name: 'Gaia DR4 exoplanet candidates in the Roman bulge (program 1054): one in-footprint host, Roman dip test inconclusive'")
md.append("short_description: '%s'"%short)
md.append("claim: 'Gaia DR4 exoplanet-candidate lists were inventoried in TAP_SCHEMA (gaiadr4.gaia_exoplanet_candidates, 9,595 rows global; gaiadr4.vari_planetary_transit, 1,007 rows global with transit_period/depth/duration fields; gaiadr4.rvs_transit_description excluded as it carries no ephemeris) and matched, with proper-motion propagation from the DR4 epoch to Roman epoch 2026.76 at 1.0 arcsec, against the Roman bulge (1054) tile-master catalogues. The vari_planetary_transit table has 0 rows in the bulge box. Of the exoplanet candidates, 3 fall in the footprint bounding box (catalogue positions; an independent ESA TAP box query reproduced the identical 3 source_ids as the cached global join) and exactly 1 lies inside the Roman footprint union: Gaia-ASOI-00486 (source 4057563292254490752, G=11.22, BP-RP=0.95, parallax 6.03 mas; origin ExoProba;PDark), matched to a Roman tile-master row at 0.0096 arcsec (both-ways nearest). That Roman row has no finite reference magnitude in any filter (a saturated bright star; tile nn_d 0.215 arcsec), and there is no F146 night-2 light-curve entry within 0.5 arcsec (diagnostic: none within 10 arcsec), so the frozen candidate-led dip characterisation verdict is INSUFFICIENT-LC: Roman data here neither confirm nor refute a dip for this candidate, and no planet claim is made. Disposition: SIMBAD identifies the host as TYC 6840-135-1 (star, 0.7 arcsec); no Skydex index entry within 10 arcsec; no NASA Exoplanet Archive pscomppars/toi row within 2 arcsec (nearest 2768 arcsec). The other two in-box candidates lie outside the footprint union (coverage gaps, not faint-source verdicts). Shifted-position controls (+-60 arcsec) each also return 1 match per shift in this crowded field, so chance alignment at the 1-arcsec radius is common; the 9.6-mas real separation, a bright G=11.2 star with SIMBAD/Tycho identity at the same position, is the counterpart evidence.'")
md.append('claim_type: null-result')
md.append('status: candidate')
md.append('kind: gaia-dr4-exoplanet-bulge-census')
md.append('moving: false')
md.append('discoverer: "@pmcao, Anna Cao, Alex Cao"')
md.append('credit:')
md.append('  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"')
md.append('  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"')
md.append("  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning program 1054 (bulge time series), public products via STScI bulge2 tile-master products on disk (read only); Gaia DR4 and SIMBAD and NASA Exoplanet Archive read-only via TAP'")
md.append('reproduce:')
md.append('  command: "sh findings/code/roman-gaia-dr4-exoplanet-candidates-bulge-1054-census/run_all.sh"')
md.append('  files:')
for lab,path in [
 ('Gated pipeline launcher: schema inventory (00), prepare/catalogue build (01), controls+fetch (02), matching (03), light-curve dip tests (04), disposition (05), figures (06), entry build (07)', 'run_all.sh'),
 ('TAP_SCHEMA-only inventory of the DR4 exoplanet/transit tables before the freeze', '00_tap_schema_inventory.py'),
 ('Verify the read-only gaia4nss exoplanet global-join cache, footprint union, build the Roman tile-master sample', '01_prepare.py'),
 ('Must-return TAP controls, global vari_planetary_transit join fetch, exoplanet bulge-box cross-check (all cached in script outputs)', '02_controls_fetch.py'),
 ('Footprint filter, PM propagation, 1-arcsec both-ways matching with +-60 arcsec shifted controls', '03_match.py'),
 ('Candidate-led F146 dip characterisation (T1 screen, T2 period-consistent, T3 single-event; scrambles/inverted; injections if sufficient)', '04_lc_dip.py'),
 ('Skydex cone, NEA TAP box, SIMBAD cone, sibling-overlap disposition', '05_disposition.py'),
 ('Footprint map and host zoom figures', '06_figs.py'),
 ('This entry and tables.txt builder', '07_entry.py'),
 ('Box/BLS/dip pipeline library copied read-only from muse_bulgetransit bls_lib.py', 'bls_lib.py'),
 ('Frozen rules dated 2026-12-13 before any bulge cone/box count (incl. novelty gate vs muse_gaia4nss)', 'RULES.md'),
 ('Agent handoff: state, counts, failures, not-checked items', 'HANDOFF.md')]:
    md.append('    - path: findings/code/%s/%s'%(ID,path)); md.append('      label: "%s"'%lab)
md.append('    - path: findings/assets/%s/tables.txt'%ID); md.append('      label: "Match statistics real vs shifted, per-host UNKNOWN table rows, in-box coverage-gap rows, LC verdicts, controls, NEA nearest rows, inventory and injection status"')
md.append('    - path: %s'%img1); md.append('      label: "Footprint union map with the 3 in-box exoplanet candidates (1 in footprint, matched; 2 in box only)"')
md.append('    - path: %s'%img2); md.append('      label: "Zoom at the single in-footprint host (ASOI-00486): matched tile row at 0.0096 arcsec with all reference magnitudes NaN (saturated G=11.22 star), tile edge visible"')
md.append('  data_inputs: "Gaia DR4 via ESA TAP sync (gea.esac.esa.int), generic client name, sequential, 120 s/attempt (180 s for the exoplanet bulge-box cross-check), 3 attempts; queries and CSV caches written by scripts 00/02 into raw/ in the work products. The exoplanet global join (9,586 rows) is the read-only cache from muse_gaia4nss (raw/exo_joined_all.csv, sha256 in tables.txt) verified by 01_prepare.py and cross-checked by an own TAP box query. Roman inputs read-only: work/bulge2/tiles tile masters (via 01 sample build), work/bulge/lc F146 night-2 matrices, work/bulge2/footprint_grid.npz, work/exoplanet/ext NEA bulge caches. Frozen rules in RULES.md (staged), dated 2026-12-13 before any bulge-footprint row count; SIMBAD mechanics amendment recorded in HANDOFF.md."')
md.append("discovered_date: '2026-12-13'")
md.append('viewer: figure')
md.append('images:')
md.append('  cutouts:')
md.append('    - src: %s'%img1); md.append("      caption: 'Roman 1054 footprint union (yellow) in the survey box. Star: Gaia-ASOI-00486, the only exoplanet candidate inside the footprint union (matched at 0.0096 arcsec). Crosses: the other two in-box candidates, outside the union (coverage gaps). The vari_planetary_transit table (1,007 rows) has no row in the box.'")
md.append('    - src: %s'%img2); md.append("      caption: 'Tile-master sources within 60 arcsec of ASOI-00486 (propagated position, red cross; 1-arcsec match circle). The matched Roman row is at the cross but every reference magnitude is NaN - a saturated G=11.22 star - and no F146 light-curve entry exists within 10 arcsec, hence the INSUFFICIENT-LC dip verdict. Sources fill only the south-west of the panel because the host sits at a tile edge.'")
md.append('  figure: %s'%img1)
md.append("  figure_caption: 'Footprint union and the 3 in-box DR4 exoplanet candidates; 1 in footprint.'")
md.append('coords:')
md.append('  ra_deg: null'); md.append('  dec_deg: null'); md.append('  epoch_mjd: null')
md.append('identifiers:')
md.append('- Gaia DR4 exoplanet candidate bulge 1054 census 2026-12-13 ASOI-00486 source 4057563292254490752')
md.append('- Gaia DR4 gaiadr4.gaia_exoplanet_candidates (9595) and gaiadr4.vari_planetary_transit (1007) bulge1054 exo-bulge-20261213')
md.append('summary_rows:')
md.append('- label: headline result')
md.append("  value: 'exoplanet candidates: 3 in box, 1 in footprint, 1 matched (0.0096 arcsec, saturated, no Roman mags); vari transit table: 0 in box'")
md.append("  dim: 'The matched host ASOI-00486 (G=11.22) has no F146 LC entry within 0.5 arcsec, so its Roman dip verdict is INSUFFICIENT-LC.'")
md.append('- label: real vs shifted matching')
md.append("  value: 'exo real 1 vs +-60 arcsec shifts 1/1/1/1; vari real 0 vs shifts 0/0/0/0'")
md.append("  dim: 'In this crowded field a 1-arcsec circle has order-unity chance occupancy; the 9.6-mas separation plus SIMBAD TYC identity carry the counterpart case.'")
md.append('- label: dip disposition')
md.append("  value: '1 host tested: INSUFFICIENT-LC (0 dip-consistent verdicts, 0 single-dips, 0 no-dip); injections not run (no sufficient series)'")
md.append("  dim: 'SIMBAD: TYC 6840-135-1 star at 0.7 arcsec. Skydex 10-arcsec cone: 0. NEA pscomppars/toi: none within 2 arcsec.'")
md.append('---')
md.append('')
md.append('# Gaia DR4 exoplanet candidates in the Roman bulge (1054): per-host verdicts')
md.append('')
md.append('## UNKNOWN-OBJECTS table (per-host verdicts first)')
md.append('')
md.append('| host (DR4) | Roman match | Roman characterisation | dip verdict (frozen gates) | disposition |')
md.append('|---|---|---|---|---|')
md.append('| Gaia-ASOI-00486, source 4057563292254490752; origin ExoProba;PDark; solution Orbital;OrbitalAlternative; G=11.22, BP-RP=0.95, parallax 6.03 mas, PMtot 27.7 mas/yr | PRIMARY, sep 0.0096 arcsec (propagated 2017.5 to 2026.76), tile 14_30, nn_d 0.215 arcsec | tile row exists at the position but ref_F213/ref_F184/ref_F062/ref_F146/ref_F087 are all NaN (saturated bright star); crowding-suspect by nn_d | INSUFFICIENT-LC: no F146 night-2 light-curve entry within 0.5 arcsec (diagnostic: none within 10 arcsec); T1/T2/T3 not run, scrambles/inverted/injections not applicable | SIMBAD TYC 6840-135-1 [*] at 0.7 arcsec (known star); Skydex 10-arcsec cone 0 matches; NEA pscomppars/toi none within 2 arcsec (nearest 2768/5165 arcsec); known_system empty in DR4 table |')
md.append('| Gaia-ASOI-04086 (269.055, -29.949; G=13.76) and Gaia-ASOI-03886 (268.668, -30.913; G=14.87, no PM) | no Roman match possible: propagated/catalogue positions are in the survey box but outside the footprint union (coverage gaps) | none | not tested (no coverage) | listed in tables.txt; not faint-source verdicts |')
md.append('| gaiadr4.vari_planetary_transit (1,007 rows global, transit_period/depth/duration fields) | 0 rows in box, 0 in footprint | n/a | not tested (no hosts); nearest row is %.2f deg from the box centre' % var_nearest[0] + ' | catalogue periods quoted in tables.txt only; units/epoch of its transit fields are unstated in TAP_SCHEMA, so no epoch folding is claimed |')
md.append('')
md.append('No planet claim is made for any row: DR4 candidates remain candidates, and Roman data here can confirm or refute a dip only under the frozen gates of RULES.md - for the single matched host those gates return INSUFFICIENT-LC because the bright saturated star has no usable F146 light-curve entry.')
md.append('')
md.append('## Evidence')
md.append('')
md.append('Novelty gate (on disk before freezing): muse_gaia4nss (PR1085) covers the DR4 exoplanet list only in the deep fields 1049/1062/1084 - its RULES/HANDOFF/fetch lists contain no 1054 - so the bulge remainder is not a duplicate; if that agent extends to 1054 this entry must be re-gated. TAP_SCHEMA inventory (script 00, 2026-12-13T06:27Z, before the freeze and before any bulge row count): gaiadr4.gaia_exoplanet_candidates n=9,595 (no coordinates; join to gaiadr4.gaia_source), gaiadr4.vari_planetary_transit n=1,007 (solution_id/source_id/transit_reference_time/transit_period/transit_depth/transit_duration/num_in_transit; units and epoch unstated in the schema descriptions, treated verbatim), gaiadr4.rvs_transit_description (CCD validity/arrays only; global COUNT timed out HTTP 408 three times, recorded; excluded per frozen rules - no ephemeris to test). Rules were frozen in RULES.md dated 2026-12-13 before any footprint cone/box count or Roman matching. Must-return controls passed before matching: vari and exoplanet TOP-1 joins n=1, a 0.1-deg gaiadr4.gaia_source cone at the bulge centre n=20. The exoplanet global join cache (9,586 rows, read-only reuse with hash verification) and an independent own TAP bulge-box query return the identical 3 in-box source_ids.')
md.append('')
md.append('## Measured')
md.append('')
md.append('- Counts: exoplanet candidates 9,586 joined global -> 3 in box (catalogue) -> 1 in footprint union -> 1 PRIMARY match (median-separation sanity: the single match is at 0.0096 arcsec). Vari transit table 1,007 global joined -> 0 in box -> 0 in footprint. Shifted controls (+-60 arcsec RA/Dec, identical matching): exo 1 per shift (1/1/1/1), vari 0 per shift.')
md.append('- The matched host is bright (G=11.22) with a 6.03 mas parallax (about 166 pc at face value, inferred) and small proper motion; SIMBAD/Tycho identity at 0.7 arcsec confirms a known bright star, not a new object. Its Roman tile row has no finite magnitude in any filter and its nearest tile neighbour is 0.215 arcsec away, so even the catalogue characterisation is saturation/crowding limited - stated, not repaired by widening cuts.')
md.append('- Dip characterisation (frozen RULES s5): F146 night-2 matrices (108 units, 35 exposures, about 5 h) were searched for an entry within 0.5 arcsec of the propagated host position: none. A diagnostic widening to 10 arcsec also finds no light-curve entry (the saturated source is absent from the F146 master lists), so the verdict is INSUFFICIENT-LC and the scramble/inverted/injection stages were not run (no sufficient series). This neither confirms nor refutes a dip; a forced-photometry dip test on the pixel data would be a different, unfrozen measurement and is not claimed here.')
md.append('- Disposition: Skydex index cone (10 arcsec, control cone on AT 2026amvp returning it, index c6143cc7) gives 0 matches for the host. NASA Exoplanet Archive TAP box queries over the full bulge box (controls HAT-P-7 b and TOI-700 pass) return 109 pscomppars and 2 toi rows, none within 2 arcsec of the host (nearest 2768 and 5165 arcsec); the on-disk NEA bulge caches (1.2-deg cone only) also have no match. SIMBAD (Algol control pass, Harvard endpoint; first DISTANCE-form attempt timed out on both endpoints, retained in the log) returns TYC 6840-135-1 [star] at 0.7 arcsec and an X-ray-source catalogue entry at 9.8 arcsec. The DR4 row itself has empty known_system/gaia_confirmed_id fields.')
md.append('')
md.append('## What is claimed')
md.append('')
md.append('A census measurement only: in the Roman bulge (1054) footprint there is 1 Gaia DR4 exoplanet candidate with a Roman tile-master counterpart (ASOI-00486, saturated, no Roman magnitudes, dip verdict INSUFFICIENT-LC), 2 further candidates inside the bounding box but outside Roman coverage, and 0 vari_planetary_transit rows. No new object and no planet claim is made; the host is a SIMBAD-known bright star whose DR4 candidacy Roman F146 catalogue data cannot test.')
md.append('')
md.append('## Not checked / limitations')
md.append('')
md.append('- Pixel-level dip test (forced photometry) for ASOI-00486: not run - frozen rules allow pixel work only for a DIP-CONSISTENT-CATALOGUE finalist, and none exists. The latent/persistence predecessor test is therefore inapplicable (no pixel claim rests on a single exposure or visit).')
md.append('- Injections: not run (no sufficient host series); the blind-search sensitivity quoted in tables.txt is muse_bulgetransit prior work, not re-measured here.')
md.append('- transit_reference_time/transit_depth/transit_duration units and epoch in vari_planetary_transit are unstated in TAP_SCHEMA; no epoch folding at the catalogue reference time was performed (only period-consistency would have been used, and there are no in-footprint vari hosts).')
md.append('- rvs_transit_description: global COUNT unavailable (HTTP 408 x3, recorded); the table carries no ephemeris and was excluded by frozen rules rather than queried per-object.')
md.append('- The tile master is F213-defined and saturated stars have all-NaN reference magnitudes: the single host is exactly that failure mode. The two in-box non-footprint candidates are coverage gaps (footprint union = 0), not evidence of absence in Roman data.')
md.append('- SIMBAD first attempt (DISTANCE/ORDER BY query form) timed out on both endpoints; the simplified circle query (Harvard endpoint, Algol control pass) is the recorded mechanics amendment in HANDOFF.md.')
md.append('- Credit: discoverer "@pmcao, Anna Cao, Alex Cao"; found_by "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"; measured_by "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products". Observed_by: Roman WFI commissioning program 1054 public products via STScI; Gaia DR4, NEA and SIMBAD read-only via TAP.')
open(os.path.join(OUT,ID+'.md'),'w').write('\n'.join(md)+'\n')
print('entry written',ID,'short len',len(short))
