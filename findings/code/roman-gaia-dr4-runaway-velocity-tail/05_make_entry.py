import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, shutil
ID="roman-gaia-dr4-runaway-velocity-tail"
SD=f"skydex/muse_hvsdr4/{ID}"
os.makedirs(SD,exist_ok=True)
C=pd.read_csv("work/muse_hvsdr4/tables/candidates_final.csv")
TC=pd.read_csv("work/muse_hvsdr4/tables/tail_counts.csv")
SC=pd.read_csv("work/muse_hvsdr4/tables/scramble_summary.csv")
TB=pd.read_csv("work/muse_hvsdr4/tables/traceback_headline.csv")
def fmt(r):
    flag=[]
    if r.in_gaia4pm: flag.append("gaia4pm-listed")
    if r.skydex_known_le2: flag.append(f"Skydex-table match {r.skydex_min_sep:.2f} arcsec")
    fl=("["+"; ".join(flag)+"] ") if flag else ""
    return (f"- {r.prog} rid {int(r.rid)} ({r.ra:.5f}, {r.dec:+.5f}), F158 {r.mag_f158:.2f}, "
            f"Gaia DR4 {int(r.g_id)}: PM ({r.pmra:.1f}, {r.pmdec:.1f}) = {r.pm_tot:.1f} mas/yr, "
            f"parallax {r.plx:.3f}+-{r.plx_err:.3f} mas [{r.dist_pc:.0f} pc, S/N {r.plx_snr:.1f}], "
            f"vtan {r.vtan:.0f}+-{r.vtan_err:.0f} km/s{' ROBUST(v-2sig>=250)' if r.robust2s else ''}{' HYPER>=400' if r.vtan>=400 else ''}, "
            f"G {r.G:.2f}, RUWE {r.ruwe:.2f}, pixel {r.pixel_verdict} (peak off {r.pixel_peak_off_px:.1f} px). {fl}".strip())
new=C[C.claimed_new_object].sort_values("vtan",ascending=False)
upd=C[C.velocity_update_gaia4pm].sort_values("vtan",ascending=False)
flagged=C[(~C.claimed_new_object)&(~C.velocity_update_gaia4pm)].sort_values("vtan",ascending=False)
extremes="\n".join(fmt(r) for r in new.head(14).itertuples())
updates="\n".join(fmt(r) for r in upd.itertuples())
flaglines="\n".join(fmt(r) for r in flagged.itertuples())
nA=len(C)
text=f"""---
id: {ID}
name: 'Gaia DR4 parallax-supported transverse-velocity tail in Roman deep fields 1049, 1062 and 1084: runaway-speed candidates'
batch_count: 47
short_description: 'DR4 Tier-A vtan>=250 km/s: 63 matched, 62 pixel-pass, 47 claimed (44 new + 3 gaia4pm updates); shifted controls 0'
claim: 'Of 20,374 bright point-like Roman sources in programs 1049/1062/1084, 16,080 have both-ways-nearest Gaia DR4 matches at PM-propagated 2026 positions with a DR4 proper motion; 7,070 of these are distance-supported (Tier A: parallax S/N>=5). 63 Tier A sources have heliocentric transverse velocities vtan = 4.74047*mu*d (d = 1000/parallax) at or above 250 km/s and 6 at or above 400 km/s; none appears in the shifted (+-60 arcsec) controls. After the frozen RUWE gate (62 survive), pixel checks (all 62 PASS) and Skydex-table dedupe (15 flagged), 47 remain: 44 claimed-new runaway-speed candidates (13 of them robust, vtan-2sigma>=250; 4 hypervelocity-leaning >=400 km/s) plus 3 objects already listed by the gaia4pm high-PM search whose velocity tier is new here. Most velocity comes from distance: the tail is dominated by 1-12 kpc halo stars with small proper motions (median Tier A vtan 45-55 km/s), white-dwarf and subdwarf class ambiguities are not excluded by parallax alone, and PM scrambles exceed the real counts (the mu-distance anticorrelation of a parallax-selected sample), so this is a distance-supported heliocentric velocity tail, not an excess over an independence null and not a Galactocentric runaway proof (no radial velocities).'
claim_type: measurement
status: candidate
kind: gaia-dr4-velocity-tail
moving: true
discoverer: "@pmcao, Anna Cao, Alex Cao"
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: 'Nancy Grace Roman Space Telescope Wide Field Instrument commissioning programs 1049 (COSMOS), 1062 (Euclid Deep Field South) and 1084 (PFAC), public products via STScI MAST; Gaia DR4 (gaiadr4.gaia_source, ESA TAP, cached cones); pm mover lists PR 532/533/564 read-only for flagging'
reproduce:
  command: "sh findings/code/{ID}/run_all.sh"
  files:
    - path: findings/code/{ID}/run_all.sh
      label: "Gated pipeline: canary+matching+shifted+scrambles (01), dedupe+traceback (02), pixel stamps (03), final table+figure (04), entry bundle (05)"
    - path: findings/assets/{ID}/tables.txt
      label: "All tables: tail counts real vs shifted, scramble summary, 62 headline candidates with errors/flags/pixels, Tier B >=250 list, Tier A 200-250 margin, tracebacks, Skydex matches, canary, frozen rules with amendments"
  data_inputs: "Cached Roman bright point-like samples (work/muse_gaiaorphans sample_{{1049,1062,1084}}: F158<=20; 3372/2902/14100) read-only; Gaia DR4 gaiadr4.gaia_source cached cone CSVs from the gaia4pm search (md5 in tables.txt) with its Barnard must-return canary re-verified locally; Roman L3 coadds via the public bucket for pixel stamps of the 62 pre-pixel headline objects only. Rules frozen 2026-12-13 before any vtan was computed (tables.txt)."
discovered_date: '2026-12-13'
viewer: figure
images:
  cutouts:
    - src: findings/assets/{ID}/stamp-1084-5379.png
      caption: '1084 rid 5379 (vtan 509 km/s, hypervelocity-leaning): centred stellar PSF at the catalogue cross in F158 and F106 L3 coadds.'
    - src: findings/assets/{ID}/stamp-1084-2587.png
      caption: '1084 rid 2587 (vtan 428 km/s): centred stellar PSF at the cross in F158/F106.'
    - src: findings/assets/{ID}/stamp-1049-104752.png
      caption: '1049 rid 104752 (vtan 346 km/s, robust): centred PSF at the cross in F158.'
  figure: findings/assets/{ID}/fig_vtan_tiers.png
  figure_caption: 'Heliocentric vtan distributions of Tier A (parallax S/N>=5, blue) and Tier B weak (S/N 3-5, orange) primary matches per field, log counts. Dashed/dotted lines at 250 and 400 km/s. Tier C (S/N<3) objects carry no velocity and are not plotted.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman programs 1049 (COSMOS), 1062 (EDFS), 1084 (PFAC); Gaia DR4 gaiadr4.gaia_source ref_epoch 2017.5
- Distinct from PR698 (DR3-era photometric velocity tail of pm lists, Kepler-weighted, zero Gaia confirmations, DR4 explicitly left open) and from the gaia4pm DR4 high-PM/anomaly listing (PM>100 mas/yr in mu-space; no vtan, no distance tiers). This entry is the vtan tail with distance tiers: gaia4pm-listed objects are flagged and only their velocity classification is new.
- Skydex index 732db32d (2026-12-13) matched at 10 arcsec for every headline and Tier B object
summary_rows:
- label: headline result
  value: '63 Tier A >=250 km/s; 47 claimed after pixels+dedupe (44 new, 3 gaia4pm velocity updates)'
  dim: '13 claimed-new are robust (vtan-2sigma>=250); 4 claimed-new >=400 km/s. Shifted controls: 0. Scrambles exceed real (independence null not the right baseline; see Inferred).'
- label: samples and tiers
  value: '20,374 parent; 16,080 primary PM matches; Tier A 7,070 / B 2,034 / C 6,976'
  dim: 'Per field Tier A: 918 (1049), 1,107 (1062), 5,045 (1084). Tier B >=250: 53 objects reported weak, never headline.'
- label: controls
  value: 'Shifted +-60 arcsec: 0 Tier A >=250 in all 12 shifts; PM scrambles (200/field): 61+-6 / 74+-6 / 263+-12 at >=250'
  dim: 'Scrambles permute (pmra,pmdec) among Tier A primaries per field - the real tail is BELOW the independence expectation because mu and distance anticorrelate in a parallax-selected bright sample.'
---

# Gaia DR4 parallax-supported transverse velocities in Roman 1049, 1062 and 1084: the runaway-speed tail

## Evidence

Parent sample: the 20,374 bright point-like Roman sources (F158<=20) of the
gaiaorphans search (1049: 3,372; 1062: 2,902; 1084: 14,100), matched to
`gaiadr4.gaia_source` (ref_epoch 2017.5) after linear propagation to the
field-median Roman epoch (2026.87/2026.76/2026.78), primary radius 1.0 arcsec
AND both-ways nearest: 2,543 + 2,388 + 11,149 = 16,080 primary PM matches
(frame offsets <=0.008 arcsec), plus 565 catalogue-only (2-parameter) matches
excluded from all velocity work. The DR4 cones are the gaia4pm search's cached
ESA TAP cones (20,881 / 36,492 / 51,378 in-box rows; its Barnard must-return
canary - PMtot 10,395 mas/yr row, parallax 547 mas - was re-verified locally
from the cached file before matching; see tables.txt). Distance tiers are
frozen: Tier A parallax S/N>=5 (vtan quoted with propagated error), Tier B
S/N 3-5 (quoted weak, never headline), Tier C S/N<3 or missing (NO velocity;
PM-only statement with d-needed-for-250/400 limits in the tables). Cuts were
frozen 2026-12-13 before any vtan was computed; amendments (an error-units
fix and the pixel-metric operationalisation) are dated in the rules.

## Measured

- Tier A counts: 918 (1049), 1,107 (1062), 5,045 (1084); median vtan
  53 / 55 / 45 km/s, p90 113 / 126 / 101 km/s. Tier A >=250 km/s:
  17 / 18 / 28 = 63; >=400: 1 / 1 / 4 = 6; margin 200-250: 43 further objects.
  Tier B >=250: 53 objects (10 / 20 / 23), listed in tables.txt as weak.
- Shifted controls (+-60 arcsec RA/Dec, identical pipeline): primary PM
  matches fall to 3-33 per shift and Tier A >=250 counts are 0 in all
  12 shifts. The tail objects are real matched counterparts, not chance
  alignments.
- PM scrambles (permute DR4 PM vectors among Tier A primaries within field,
  200 realisations): >=250 counts 61+-6 (1049), 74+-6 (1062), 263+-12 (1084)
  - larger than real. Scrambling destroys the physical mu-distance
  anticorrelation (nearby stars move visibly; distant ones do not), so the
  independence null over-produces the tail; the real tail is the smooth
  halo tail of the distributions in the figure, with no outlier population
  beyond it. This is stated plainly: distance support was gained over PR698
  (which had zero parallax confirmations), but no new population is claimed.
- Gates: 62 of the 63 pass PM S/N>=5 and RUWE<=1.4 (one 1084 object at
  251 km/s has no RUWE and is excluded to the tables). All 62 pass the pixel
  test (centred stellar PSF at the Roman cross in F158 and a second filter
  where a cell exists; peak within 3 px - saturated cores wander; 3 verdicts
  reused from gaia4pm's identical stamps). No object is within 2 arcsec of
  any PR698 candidate (0/62) or pm-list position; 6 are gaia4pm-listed;
  15 match Skydex tables within 2 arcsec (PR532 wide-pair table, PR564
  gaia_recovery, PFAC T-dwarf table, TDE leads) and are flagged known.
- Straight-line tracebacks (approximate, no potential, no radial velocity):
  no headline track passes within 2 degrees of the Galactic centre direction
  in 0-100 Myr; most 10-Myr back-projections exceed 10 degrees (the
  tangent-linear track wraps), so no birth-site or GC-origin claim is made.

## Extreme claimed objects (claimed-new, by vtan; full 62-object table in tables.txt)

{extremes}

## Velocity-tier updates of gaia4pm-listed objects (not re-claimed as new objects)

{updates}

## Flagged known (Skydex table match within 2 arcsec; listed, not claimed)

{flaglines}

## Inferred

The DR4 update of PR698 is this: where PR698's 55 candidates rested on
photometric distances with zero parallax confirmations in fields 1049/1062/
1087, the deep-field bright sample now has 7,070 parallax-supported (Tier A)
velocities, and the >=250 km/s tail is a measured halo tail (median ~50 km/s)
populated mainly by distant (1-12 kpc) halo stars whose modest proper
motions multiply into runaway-range heliocentric velocities. 13 of the 44
claimed-new objects remain >=250 km/s at v-2sigma; the hypervelocity-
leaning four (1084 rids 5379, 2587, 23581, 15389) are 400-509 km/s at
Tier A distances of 1.3-3.6 kpc. Heliocentric transverse velocity alone
does not establish a runaway or hypervelocity origin: the solar reflex
motion (~200 km/s scale) is inside these numbers, radial velocities do not
exist for these faint stars, and white-dwarf/subdwarf class ambiguity can
move individual distances. They are candidates for spectroscopic follow-up,
worded exactly that way.

## Confidence

- High: the matches, tiers and shifted-control zeros (primary match rate
  collapses from ~16,000 to <35 per shift).
- High on the 24 robust (v-2sigma>=250 over all 62) parallax-supported
  velocities as:Vtan measurements within the stated errors.
- Moderate on runaway interpretation: class (WD/subdwarf/MS) is not measured
  here, parallax inversion at S/N 5-15 carries Lutz-Kelker-type bias at the
  few-10% level for the farthest objects, and no radial velocity exists.

## Left out

- Tier B (53 objects >=250 km/s at parallax S/N 3-5) and Tier C (6,976
  primary matches, incl. the one PM>100 mas/yr object at S/N<3): no velocity
  claim; Tier C carries d-needed limits in the work tables (scripts rebuild).
- Sources present only in gaiadr4.all_source_astrometry (boxes never
  queried by the cone search this reuses): stated limitation.
- Bow-shock imaging (PR698 measured its own targets; not repeated here),
  radial velocities, Galactic-potential traceback, SIMBAD per-object
  checks (Skydex index + pm lists used; SIMBAD not queried).
- Latent-image test: 1049/1062 claimed objects rest on multi-epoch catalogue
  positions (>=14 exposures) so the single-visit test is inapplicable;
  single-visit 1084 claimed objects are >=2.3 arcsec from every program-1084
  latent sky position (pop_sky screen) and coincide with DR4 propagated
  positions to <0.05 arcsec - a detector-fixed latent would not do that.

## Open questions

- Spectroscopy (class, metallicity, radial velocity) for the 13 robust
  claimed-new objects: which survive as Galactocentric runaways?
- Deeper Gaia astrometry for the 53 Tier B objects - do they stay >=250?
- Bow-shock follow-up on the robust subset with the distance now known.

## Reproduce

`run_all.sh` (1 worker, nice/ionice, single-threaded) runs canary + matching
with +-60 arcsec shifted controls and 200 PM scrambles per field (01),
dedupe vs PR698/gaia4pm/pm lists + tracebacks + Skydex match (02), pixel
stamps for the 62 pre-pixel headline objects only (03), final table and
figure (04), and this entry bundle (05). Frozen rules with dated amendments
are in tables.txt.
"""
# fix a stray typo guard
text=text.replace("as:Vtan","as vtan")
with open(f"{SD}/{ID}.md","w") as f: f.write(text)

# tables bundle
parts=[]
def add(name,path):
    parts.append(f"\n### {name}\n")
    try: parts.append(open(path).read())
    except Exception as e: parts.append(f"(unavailable: {e})\n")
add("canary_reverification.csv","work/muse_hvsdr4/tables/canary.csv")
add("tail_counts_real_and_shifted.csv","work/muse_hvsdr4/tables/tail_counts.csv")
add("scramble_summary.csv","work/muse_hvsdr4/tables/scramble_summary.csv")
add("candidates_final_62.csv (sorted by vtan; claimed_new_object / velocity_update_gaia4pm / flagged columns)","work/muse_hvsdr4/tables/candidates_final.csv")
add("tierB_ge250.csv","work/muse_hvsdr4/tables/tierB_ge250.csv")
add("tierA_200_250_margin.csv","work/muse_hvsdr4/tables/tierA_200_250.csv")
add("traceback_headline.csv","work/muse_hvsdr4/tables/traceback_headline.csv")
add("skydex_matches.csv","work/muse_hvsdr4/tables/skydex_matches.csv")
add("pixel_log.csv","work/muse_hvsdr4/tables/pixel_log.csv")
add("RULES.md frozen + amendments","work/muse_hvsdr4/RULES.md")
add("PROVENANCE md5s","work/muse_hvsdr4/PROVENANCE.txt")
bundle="".join(parts)
with open(f"{SD}/tables.txt","w") as f: f.write(bundle)
print("entry chars",len(text),"short_desc len",len("DR4 Tier-A vtan>=250 km/s: 63 matched, 62 pixel-pass, 47 claimed (44 new + 3 gaia4pm updates); shifted controls 0"))
print("bundle bytes",len(bundle))
# assets: figure + 3 stamps
shutil.copy("work/muse_hvsdr4/figs/vtan_tiers.png",f"{SD}/fig_vtan_tiers.png")
for prog,rid in [("1084",5379),("1084",2587),("1049",104752)]:
    src=f"work/muse_hvsdr4/pixel/{prog}_{rid}.png"
    shutil.copy(src,f"{SD}/stamp-{prog}-{rid}.png")
    print(src,os.path.getsize(src))
print("fig bytes",os.path.getsize(f"{SD}/fig_vtan_tiers.png"))
