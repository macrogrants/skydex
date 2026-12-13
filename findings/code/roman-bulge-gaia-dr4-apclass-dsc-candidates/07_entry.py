import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json, shutil
sys.path.insert(0, "code/muse_bulgeapclass")
from aplib import OUT
SKY = pathlib.Path("skydex/muse_bulgeapclass")
real = pd.read_csv(OUT / "tiers_real_by_subfield_stratum.csv")
ctrl = pd.read_csv(OUT / "tiers_controls_by_subfield_stratum.csv")
U = pd.read_csv(OUT / "unknown_objects.csv", dtype={"gaia_source_id": str}) if (OUT / "unknown_objects.csv").exists() else pd.DataFrame()
M = pd.read_csv(OUT / "verdicts_all_high.csv", dtype={"gaia_source_id": str}) if (OUT / "verdicts_all_high.csv").exists() else pd.DataFrame()
def tot(df, col, kind=None):
    q = df if kind is None else df[df.kind == kind]
    return int(q[col].sum())
def cmean(col):
    return ctrl.groupby("kind")[col].sum().mean()
n_unk = len(U)
EID = "roman-bulge-gaia-dr4-apclass-dsc-candidates" if n_unk else "roman-bulge-gaia-dr4-apclass-dsc-search-limits"
sd = SKY / EID; sd.mkdir(parents=True, exist_ok=True)
(OUT / "entry_id.txt").write_text(EID + "\n")
for f in ["tiers_stratum.png", "tiers_subfield.png", "pixel_contact.png"]:
    if (OUT / f).exists(): shutil.copy(OUT / f, sd / f)
shutil.copy(OUT / "tables_bundle.txt", sd / "tables.txt")
vc = M.verdict.value_counts().to_dict() if len(M) else {}
unk_lines = ""
if n_unk:
    lines = []
    for _, r in U.iterrows():
        lines.append(f"- {r.gaia_source_id} ra={float(r.ra):.5f} dec={float(r.dec):.5f} {r.tier} pq={float(r.pq):.3f} pg={float(r.pg):.3f} ps={float(r.ps):.3f} sep={float(r.gaia_sep):.2f}as G={float(r.gaia_phot_g_mean_mag):.2f} F213={float(r.ref_F213):.2f} subfield F{int(r.subfield)+1} {r.stratum} pixel growth={float(r.growth):.2f} (star {float(r.growth_star):.2f}) offset={float(r.centroid_off_arcsec):.2f}as SIMBAD nearest {float(r.simbad_minsep):.1f}as")
    unk_lines = "\n".join(lines)
fig = "findings/assets/%s/tiers_stratum.png" % EID
figcap = "Left: HIGH-QSO counts. Right: HIGH-GALAXY counts. Real (dark) vs shifted-control mean (light), per Roman nearest-neighbour density stratum, sep<1 arcsec, unique Gaia sources."
claim = (
    f"A dated frozen rule (2026-12-13, before any ap_class tier count for program 1054) defined DSC tiers on gaiadr4.ap_class combmod probabilities "
    f"(HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright "
    f"Roman 1054 sample (ref_F213 15-19, nn_d>=2 arcsec; 743979 rows) matched to Gaia DR4 by proper-motion propagation to epoch 2026.76 "
    f"(real match reused read-only from muse_bulgegaia4xp; headline uses its stored sep<1 arcsec subset; 179221 unique matched at sep<1, of which ap_class present for the tier denominators in the tables). "
    f"Unique HIGH tiers at sep<1: HIGH-QSO {tot(real,'HIGH_QSO')} and HIGH-GALAXY {tot(real,'HIGH_GALAXY')} real, against shifted-control means "
    f"{cmean('HIGH_QSO'):.1f} and {cmean('HIGH_GALAXY'):.1f} (+60 arcsec RA / -60 arcsec Dec, same matching and ap_class cache, reported per density stratum and per subfield in the tables). "
    f"Verdicts over the {len(M)} HIGH sep<1 catalogue candidates: NOT-PIXEL-VETTED-CAP {vc.get('NOT-PIXEL-VETTED-CAP',0)}, KNOWN-SIMBAD {vc.get('KNOWN-SIMBAD',0)}, UNKNOWN-OBJECTS {vc.get('UNKNOWN-OBJECTS',0)}, PIXEL-FAIL {vc.get('PIXEL-FAIL',0)}. "
    + (f"UNKNOWN-OBJECTS rows ({n_unk}) are high-probability DR4 ap_class quasar/galaxy matches with a pixel-verified Roman counterpart, outside prior selections, with no fresh SIMBAD hit within 10 arcsec and no Skydex hit within 2 arcsec; no AGN identification is claimed beyond the DR4 DSC class plus these frozen gates. " if n_unk else
       "No source passes all frozen gates to the UNKNOWN-OBJECTS verdict, so no candidate is claimed; the tier census with shifted-control sensitivities is the result. ")
    + "DSC probabilities in the crowded extincted bulge are catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor."
)
short = (f"DR4 ap_class DSC tiers for Roman bulge 1054; {n_unk} unknown-object rows pass all frozen gates" if n_unk else
         "DR4 ap_class DSC tiers for Roman bulge 1054 vs shifted controls; no unknown-object rows")
if len(short) > 120: short = short[:120].rsplit(" ", 1)[0]
files = [("tables.txt", "Tier tables per subfield and density stratum real vs shifted, dedupe notes, pixel verdicts, cone disposition, verdicts"),
         ("run_all.sh", "Sequential chain canary join controls dedupe pixel cones figs entry"),
         ("RULES.md", "Frozen dated rules 2026-12-13 before any DSC tier count"),
         ("taplib.py", "Sequential ESA TAP client generic UA"), ("aplib.py", "Subfield stratum and frozen tier definitions"),
         ("00_canary.py", "TAP must-return canaries before any join"), ("01_join.py", "Real DSC join on reused read-only DR4 match"),
         ("02_controls.py", "Shifted-position controls re-match with same propagation"),
         ("03_dedupe.py", "Prior-selection dedupe at 2 arcsec"), ("04_pixel.py", "L2 F213 pixel vetting of ranked capped finalists"),
         ("05_cones.py", "Fresh SIMBAD and Skydex cones for pixel pass finalists"),
         ("06_figs_entry.py", "Figures verdicts and tables bundle"), ("07_entry.py", "This entry generator")]
repro = "\n".join(f"  - path: findings/code/{EID}/{fn}\n    label: {lab}" for fn, lab in files)
extra_figs = ""
if (sd / "tiers_subfield.png").exists():
    extra_figs += "\n  - findings/assets/%s/tiers_subfield.png" % EID
if (sd / "pixel_contact.png").exists():
    extra_figs += "\n  - findings/assets/%s/pixel_contact.png" % EID
unkdim = f"{n_unk} UNKNOWN-OBJECTS rows" if n_unk else "0 UNKNOWN-OBJECTS rows (limits result)"
entry = f"""---
id: {EID}
name: 'Gaia DR4 ap_class DSC probabilities for Roman bulge (1054) sources: tier census and limits'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: bulge-gaia-dr4-apclass-dsc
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
  figure: {fig}
  figure_caption: '{figcap}'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1054
- Gaia DR4 gaiadr4.gaia_source plus gaiadr4.ap_class via ESA TAP queried 2026-12-13
summary_rows:
- label: 'DSC tiers real vs shifted (sep<1 arcsec)'
  value: 'HIGH-QSO {tot(real,'HIGH_QSO')} vs {cmean('HIGH_QSO'):.1f}; HIGH-GALAXY {tot(real,'HIGH_GALAXY')} vs {cmean('HIGH_GALAXY'):.1f}'
  dim: 'Unique matched Gaia sources; shifted controls +60 arcsec RA and -60 arcsec Dec, per density stratum and subfield in tables'
- label: 'UNKNOWN-OBJECTS verdict'
  value: '{unkdim}'
  dim: 'HIGH tier plus sep<1 plus outside prior selections plus pixel PASS plus fresh SIMBAD/Skydex gates; no AGN claim beyond DR4 class and gates'
- label: 'Provenance'
  value: 'Real DR4 match and ap_class cache reused read-only from muse_bulgegaia4xp'
  dim: 'That search used ap_class only as a <=0.5 veto inside XP classes and took no DSC tier counts; this entry is the DSC product'
reproduce:
  command: sh findings/code/{EID}/run_all.sh
  files:
{repro}
  data_inputs: Roman 1054 tile-master sample read only via muse_bulgegaia4xp caches; Gaia DR4 via ESA TAP and cached cone-tile survey queried 2026-12-13; Roman L2 F213 public bucket
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1054 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 ap_class DSC probabilities for Roman bulge (1054) sources

## Claim
{claim}

## Method
Frozen rules in RULES.md (dated 2026-12-13, before any DSC tier count).
Roman parent: 743979 rows ref_F213 15-19, nn_d>=2 arcsec from bulge2 tile
masters (read-only cache via muse_bulgegaia4xp). Real Gaia DR4 match
reused read-only (proper motion propagated ref_epoch 2017.5 to Roman
epoch 2026.76, stored separations; headline subset sep<1 arcsec).
ap_class combmod probabilities joined from the sibling read-only cache
(497172 rows fetched by muse_bulgegaia4xp for its real+shifted union);
own TAP canary PASS before the join (ap_class by-id row plus bulge cone).
Crowding is severe in 1054: all tier counts are reported per Roman
nearest-neighbour density stratum (nn 2-3, 3-5, 5+ arcsec) and per
subfield (the six 1054 pointings), real against two shifted controls
(+60 arcsec RA, -60 arcsec Dec) re-matched and re-joined identically.
Prior-selection dedupe at 2 arcsec against the muse_bulgegaia4xp XP
claimed/overlap lists, bulge2 known variables, and muse_gaiadr4bulgepm
tier-1 lists (bulgenew tables had no ra/dec table on disk: recorded
NOT_CHECKED-STRUCTURE). Pixel vetting (cap 15 per HIGH tier, ranked as
frozen) on L2 F213 stamps: growth, centroid offset, bright-star growth
reference, neighbour/wedge tests. Fresh SIMBAD TAP cones (30 arcsec
query, 10 arcsec identity radius, Harvard mirror, 3C 273 canary in the
same run) and Skydex match.py cones (2 arcsec) for pixel-pass finalists.
NED not checked. No AGN claim beyond the DR4 DSC class plus the frozen
gates is made anywhere in this entry.

## UNKNOWN-OBJECTS table
{unk_lines if n_unk else "None. Every HIGH-tier sep<1 candidate is accounted for in the verdict counts: " + json.dumps({k:int(v) for k,v in vc.items()}) + " (see tables.txt verdicts_all_high). No candidate is claimed."}

## What was not checked
qso_candidates and galaxy_candidates DR4 tables were not used (ap_class
product only). Per-source Roman sharpness/extendedness is unavailable in
the tile master (nn_d proxy). Pixel cap 30 as frozen; remaining eligible
sources are catalogue-level verdicts. DSC combmod classes in the crowded
extincted bulge are expected to misclassify stars and blends; the shifted
controls measure the chance floor and validate no single class.
"""
(sd / f"{EID}.md").write_text(entry)
print("entry", EID, "unknown", n_unk, "short", len(short), flush=True)
print("DONE07", flush=True)
