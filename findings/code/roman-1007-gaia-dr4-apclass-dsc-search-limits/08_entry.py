import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json, shutil
sys.path.insert(0, "code/muse_gaiadr41007apclass")
from aplib import OUT
SKY = pathlib.Path("skydex/muse_gaiadr41007apclass")
real = pd.read_csv(OUT / "tiers_real_by_stratum.csv")
ctrl = pd.read_csv(OUT / "tiers_controls_by_stratum.csv")
try:
    JS = json.loads((OUT / "join_summary.json").read_text())
except Exception:
    JS = {}
cov_n = JS.get("apclass_present", 0); cov_d = JS.get("unique_matched", 0)
cov_txt = (f"ap_class rows were present for {cov_n} of {cov_d} unique matched sources in this run; "
           f"the remaining union ids (saved in topup_missing_ids.txt in the work folder, not staged) had no "
           f"fetched ap_class row because both TAP endpoints were unavailable for part of the fetch (ESA maintenance "
           f"page and Gaia@AIP HTTP 504 episode), and are coverage loss, never read as a probability. A top-up fetch "
           f"of those ids followed by a rerun of the join onward is the recorded next step when an endpoint recovers. ")
U = pd.read_csv(OUT / "unknown_objects.csv", dtype={"gaia_source_id": str}) if (OUT / "unknown_objects.csv").exists() else pd.DataFrame()
M = pd.read_csv(OUT / "verdicts_all_high.csv", dtype={"gaia_source_id": str}) if (OUT / "verdicts_all_high.csv").exists() else pd.DataFrame()
def tot(df, col, kind=None):
    q = df if kind is None else df[df.kind == kind]
    return int(q[col].sum())
def cmean(col):
    return ctrl.groupby("kind")[col].sum().mean()
n_unk = len(U)
EID = "roman-1007-gaia-dr4-apclass-dsc-candidates" if n_unk else "roman-1007-gaia-dr4-apclass-dsc-search-limits"
sd = SKY / EID; sd.mkdir(parents=True, exist_ok=True)
(OUT / "entry_id.txt").write_text(EID + "\n")
for f in ["tiers_stratum.png", "sky_dsc.png", "pixel_contact.png"]:
    if (OUT / f).exists(): shutil.copy(OUT / f, sd / f)
shutil.copy(OUT / "tables_bundle.txt", sd / "tables.txt")
vc = M.verdict.value_counts().to_dict() if len(M) else {}
unk_lines = ""
if n_unk:
    lines = []
    for _, r in U.iterrows():
        lines.append(f"- {r.gaia_source_id} ra={float(r.ra):.5f} dec={float(r.dec):.5f} {r.tier} pq={float(r.pq):.3f} pg={float(r.pg):.3f} ps={float(r.ps):.3f} sep={float(r.gaia_sep):.2f}as G={float(r.gaia_phot_g_mean_mag):.2f} F146={float(r.mag):.2f} {r.stratum} pixel growth={float(r.growth):.2f} (star {float(r.growth_star):.2f}) offset={float(r.centroid_off_arcsec):.2f}as SIMBAD nearest {float(r.simbad_minsep):.1f}as NED nearest {float(r.ned_minsep):.1f}as")
    unk_lines = "\n".join(lines)
fig = "findings/assets/%s/tiers_stratum.png" % EID
figcap = "Left HIGH-QSO counts. Right HIGH-GALAXY counts. Real (dark) vs shifted-control mean (light), per Roman nearest-neighbour density stratum, sep<1 arcsec, unique Gaia sources."
claim = (
    f"A dated frozen rule (2026-12-14, before any ap_class tier count for program 1007) defined DSC tiers on gaiadr4.ap_class combmod probabilities "
    f"(HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright "
    f"Roman 1007 sample (15<=F146<=20, nn>=2 arcsec, sharpness 0.3-1.3; 24755 rows, read-only sibling cache) matched to Gaia DR4 by proper-motion propagation to epoch 2026.87 "
    f"(real match reused read-only from muse_gaiadr41007xp; headline uses its stored sep<1 arcsec subset). "
    f"Own sequential ap_class fetch (ESA TAP with Gaia@AIP partner async fallback, canary-gated) joined the real plus shifted-control matched ids. "
    f"Unique HIGH tiers at sep<1: HIGH-QSO {tot(real,'HIGH_QSO')} and HIGH-GALAXY {tot(real,'HIGH_GALAXY')} real, against shifted-control means "
    f"{cmean('HIGH_QSO'):.1f} and {cmean('HIGH_GALAXY'):.1f} (+60 arcsec RA / -60 arcsec Dec, same matching, reported per density stratum in the tables). "
    f"Verdicts over the {len(M)} HIGH sep<1 catalogue candidates: " + ", ".join(f"{k} {int(v)}" for k, v in sorted(vc.items())) + ". "
    + (f"UNKNOWN-OBJECTS rows ({n_unk}) are high-probability DR4 ap_class quasar/galaxy matches with a pixel-verified Roman counterpart, outside prior selections, with no fresh SIMBAD or NED hit within 10 arcsec and no Skydex hit within 2 arcsec; no AGN identification is claimed beyond the DR4 DSC class plus these frozen gates. " if n_unk else
       "No source passes all frozen gates to the UNKNOWN-OBJECTS verdict, so no candidate is claimed; the tier census with shifted-control sensitivities is the result. ")
    + "DSC probabilities are Gaia catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor. "
    + cov_txt
)
short = (f"DR4 ap_class DSC tiers for Roman 1007; {n_unk} unknown-object rows pass all frozen gates" if n_unk else
         "DR4 ap_class DSC tiers for Roman 1007 vs shifted controls; no unknown-object rows")
if len(short) > 120: short = short[:120].rsplit(" ", 1)[0]
files = [("tables.txt", "Tier tables per density stratum real vs shifted, canary and planted logs, dedupe notes, pixel verdicts, cone disposition, verdicts"),
         ("run_all.sh", "Sequential chain canary fetch join controls dedupe pixel cones figs entry"),
         ("RULES.md", "Frozen dated rules 2026-12-14 before any DSC tier count"),
         ("taplib.py", "Sequential ESA TAP client with Gaia@AIP async fallback generic UA"), ("aplib.py", "Stratum and frozen tier definitions"),
         ("00_canary.py", "TAP must-return canaries before any join"), ("01_fetch_apclass.py", "Own ap_class fetch by matched source_id IN lists cached"),
         ("01b_topup.py", "Top-up fetch for union ids left without an ap_class row by failed chunks"),
         ("02_join.py", "Real DSC join on reused read-only DR4 match"),
         ("03_controls.py", "Shifted-position controls and planted test re-match with same propagation"),
         ("04_dedupe.py", "Prior-selection dedupe at 2 arcsec"), ("05_pixel.py", "L2 F146 pixel vetting of ranked capped finalists"),
         ("06_cones.py", "Fresh SIMBAD NED and Skydex cones for pixel pass finalists"),
         ("07_figs_verdicts.py", "Figures verdicts and tables bundle"), ("08_entry.py", "This entry generator")]
repro = "\n".join(f"  - path: findings/code/{EID}/{fn}\n    label: {lab}" for fn, lab in files)
extra_figs = ""
if (sd / "sky_dsc.png").exists():
    extra_figs += "\n  - findings/assets/%s/sky_dsc.png" % EID
if (sd / "pixel_contact.png").exists():
    extra_figs += "\n  - findings/assets/%s/pixel_contact.png" % EID
unkdim = f"{n_unk} UNKNOWN-OBJECTS rows" if n_unk else "0 UNKNOWN-OBJECTS rows (limits result)"
entry = f"""---
id: {EID}
name: 'Gaia DR4 ap_class DSC probabilities for Roman 1007 sources: tier census and limits'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: gaia-dr4-apclass-dsc-1007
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
  figure: {fig}
  figure_caption: '{figcap}'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI program 1007
- Gaia DR4 gaiadr4.ap_class via ESA TAP with Gaia@AIP async fallback queried 2026-12-14
summary_rows:
- label: 'DSC tiers real vs shifted (sep<1 arcsec)'
  value: 'HIGH-QSO {tot(real,'HIGH_QSO')} vs {cmean('HIGH_QSO'):.1f}; HIGH-GALAXY {tot(real,'HIGH_GALAXY')} vs {cmean('HIGH_GALAXY'):.1f}'
  dim: 'Unique matched Gaia sources; shifted controls +60 arcsec RA and -60 arcsec Dec, per density stratum in tables'
- label: 'UNKNOWN-OBJECTS verdict'
  value: '{unkdim}'
  dim: 'HIGH tier plus sep<1 plus outside prior selections plus pixel PASS plus fresh SIMBAD NED Skydex gates; no AGN claim beyond DR4 class and gates'
- label: 'Provenance'
  value: 'Real DR4 match reused read-only; ap_class fetched own by matched ids'
  dim: 'Sibling XP search used ap_class only as a <=0.5 veto and took no DSC tier counts; this entry is the DSC product'
reproduce:
  command: sh findings/code/{EID}/run_all.sh
  files:
{repro}
  data_inputs: Roman 1007 sample and real DR4 match read only via muse_gaiadr41007xp caches; Gaia DR4 ap_class via ESA TAP with Gaia@AIP async fallback queried 2026-12-14; Roman L2 F146 public bucket
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope program 1007 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 ap_class DSC probabilities for Roman 1007 sources

## Claim
{claim}

## Method
Frozen rules in RULES.md (dated 2026-12-14, before any DSC tier count).
Roman parent: 24755 rows with 15<=F146<=20, nn>=2 arcsec and sharpness
0.3-1.3 from the read-only muse_gaiadr41007xp sample (itself from
muse_1007orphan F146 clusters). Real Gaia DR4 match reused read-only
(proper motion propagated ref_epoch 2017.5 to Roman epoch 2026.87,
headline subset sep<1 arcsec). ap_class combmod probabilities were
fetched own by matched source_id IN-lists for the real plus both shifted
control unions, sequential cached TAP with the ESA sync endpoint first
and the Gaia@AIP partner async TAP as the documented fallback while ESA
served its maintenance page; canary-gated before the fetch (ap_class
by-id row plus 1007 cone rows). Counts are reported per Roman
nearest-neighbour density stratum (nn 2-3, 3-5, 5+ arcsec), real against
two shifted controls (+60 arcsec RA, -60 arcsec Dec) re-matched and
re-joined identically, plus a planted 200-source recovery test through
the same matching path (log in tables.txt). Prior-selection dedupe at
2 arcsec against the on-disk 1007 prior lists recorded in tables.txt
(absent lists are NOT_CHECKED-STRUCTURE, never passed silently).
Pixel vetting (cap 15 per HIGH tier, ranked as frozen) on L2 F146 stamps
from the catalogue best detection: growth, centroid offset, bright-star
growth reference, neighbour and wedge tests. Fresh SIMBAD (Harvard
mirror, 3C 273 canary) and NED (NGC 1316 canary) TAP cones at 30 arcsec
query with a 10 arcsec identity radius, and Skydex match.py cones at
2 arcsec, for pixel-pass finalists. No AGN claim beyond the DR4 DSC
class plus the frozen gates is made anywhere in this entry.

## UNKNOWN-OBJECTS table
{unk_lines if n_unk else "None. Every HIGH-tier sep<1 candidate is accounted for in the verdict counts: " + json.dumps({k:int(v) for k,v in vc.items()}) + " (see tables.txt verdicts_all_high). No candidate is claimed."}

## What was not checked
qso_candidates and galaxy_candidates DR4 tables were not used (ap_class
product only, as in muse_bulgeapclass). Roman multi-filter colours are
not used as a gate (the frozen sample is F146-only clusters). Pixel cap
30 as frozen; remaining eligible sources are catalogue-level verdicts.
The single-visit latent-image test is inapplicable as gated because the
sample rests on multi-exposure F146 clusters, not a single detection
(stated per the frozen rule). DSC combmod classes can misclassify stars
and blends; the shifted controls measure the chance floor and validate
no single class.
"""
(sd / f"{EID}.md").write_text(entry)
print("entry", EID, "unknown", n_unk, "short", len(short), flush=True)
print("DONE08", flush=True)
