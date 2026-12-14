import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import numpy as np, pandas as pd, pathlib, sys, json, shutil
sys.path.insert(0, "code/muse_gaiadr4eclipticapclass")
from aplib import OUT
SKY = pathlib.Path("skydex/muse_gaiadr4eclipticapclass")
canary_ok = (OUT / "canary_verdict.txt").exists() and (OUT / "canary_verdict.txt").read_text().startswith("PASS")
canary = json.loads((OUT / "canary_verdict.json").read_text()) if (OUT / "canary_verdict.json").exists() else {}
endpoint = canary.get("endpoint") or "not reached"
def rd(name, **kw):
    p = OUT / name
    return pd.read_csv(p, **kw) if p.exists() and canary_ok else pd.DataFrame()
real = rd("tiers_real_by_field_stratum.csv"); ctrl = rd("tiers_controls_by_field_stratum.csv")
U = rd("unknown_objects.csv", dtype={"gaia_source_id": str})
M = rd("verdicts_all_high.csv", dtype={"gaia_source_id": str})
def tot(df, col, kind=None):
    q = df if kind is None else df[df.kind == kind]
    return int(q[col].sum()) if len(q) and col in q else 0
def cmean(col):
    return float(ctrl.groupby("kind")[col].sum().mean()) if len(ctrl) else 0.0
js = json.loads((OUT / "join_summary.json").read_text()) if (OUT / "join_summary.json").exists() and canary_ok else {}
try:
    P = pd.read_csv(OUT / "planted_test.csv"); planted_n = int(P.recovered_lt1.sum()); planted_s = int(P.recovered_shift60_lt1.sum())
except Exception:
    planted_n = planted_s = -1
n_unk = len(U)
EID = "roman-ecliptic-gaia-dr4-apclass-dsc-candidates" if n_unk else "roman-ecliptic-gaia-dr4-apclass-dsc-search-limits"
if not canary_ok:
    EID = "roman-ecliptic-gaia-dr4-apclass-dsc-search-not-checked"
sd = SKY / EID; sd.mkdir(parents=True, exist_ok=True)
(OUT / "entry_id.txt").write_text(EID + "\n")
for f in ["tiers_stratum.png", "tiers_group.png", "pixel_contact.png"]:
    if (OUT / f).exists(): shutil.copy(OUT / f, sd / f)
shutil.copy(OUT / "tables_bundle.txt", sd / "tables.txt")
vc = M.verdict.value_counts().to_dict() if len(M) and "verdict" in M else {}
unk_lines = ""
if n_unk:
    lines = []
    for _, r in U.iterrows():
        smtxt = "none within 30arcsec" if not np.isfinite(float(r.simbad_minsep)) else f"{float(r.simbad_minsep):.1f}as"
        lines.append(f"- {r.gaia_source_id} ra={float(r.ra):.5f} dec={float(r.dec):.5f} {r.tier} pq={float(r.pq):.3f} pg={float(r.pg):.3f} ps={float(r.ps):.3f} sep={float(r.gaia_sep):.2f}as G={float(r.gaia_phot_g_mean_mag):.2f} mF158={float(r.m_f158):.2f} {r.field} {r.stratum} pixel growth={float(r.growth):.2f} (star {float(r.growth_star):.2f}) offset={float(r.centroid_off_arcsec):.2f}as SIMBAD nearest {smtxt}")
    unk_lines = "\n".join(lines)
fig = "findings/assets/%s/tiers_stratum.png" % EID
figcap = "Left: HIGH-QSO counts. Right: HIGH-GALAXY counts. Real (dark) vs shifted-control mean (light), per Roman nearest-neighbour density stratum, sep<1 arcsec, unique Gaia sources, ecliptic programs 1020/1083."
if canary_ok:
    claim = (
        f"A dated frozen rule (2026-12-14, before any ecliptic ap_class tier count by this search) defined DSC tiers on gaiadr4.ap_class combmod probabilities "
        f"(HIGH-QSO pq>=0.90 and pg<=0.10; HIGH-GALAXY pg>=0.90 and pq<=0.10; MID tiers 0.50-0.90 reported, never headline) and applied them to the frozen bright "
        f"Roman ecliptic sample (15<=mF158<=22, S/N>=20, ext<0.2, nn_d>=2 arcsec; 120099 rows: 1020 in 19 fields plus Orion and the 303-deg stare in 1083) "
        f"matched to Gaia DR4 by proper-motion propagation to each field epoch (real match reused read-only from muse_gaiadr4eclipticxp; headline uses its stored sep<1 arcsec subset; "
        f"{js.get('unique_matched','-')} unique matched at sep<2, ap_class present for {js.get('apclass_present','-')} of them). "
        f"Unique HIGH tiers at sep<1: HIGH-QSO {tot(real,'HIGH_QSO')} and HIGH-GALAXY {tot(real,'HIGH_GALAXY')} real, against shifted-control means "
        f"{cmean('HIGH_QSO'):.1f} and {cmean('HIGH_GALAXY'):.1f} (+60 arcsec RA / -60 arcsec Dec, own re-match to the same cone tiles, per density stratum and per field in the tables). "
        f"Planted test recovered {planted_n}/20 synthetic rows at <1 arcsec (shifted +60 arcsec: {planted_s}/20). "
        f"Verdicts over the {len(M)} HIGH sep<1 catalogue candidates: {json.dumps({k:int(v) for k,v in vc.items()})}. "
        + (f"UNKNOWN-OBJECTS rows ({n_unk}) are high-probability DR4 ap_class quasar/galaxy matches with a pixel-verified Roman counterpart, outside prior selections, with no fresh SIMBAD hit within 10 arcsec and no Skydex hit within 2 arcsec; no AGN identification is claimed beyond the DR4 DSC class plus these frozen gates. " if n_unk else
           "No source passes all frozen gates to the UNKNOWN-OBJECTS verdict, so no candidate is claimed; the tier census with shifted-control sensitivities is the result. ")
        + "DSC probabilities in crowded or nebular ecliptic fields are catalogue classifications, not confirmed quasars or galaxies, and shifted controls measure the chance-match floor."
    )
else:
    claim = ("NOT CHECKED: the Gaia TAP canary failed on both the ESA endpoint and the AIP partner fallback (bounded retries, see canary_verdict.json in tables.txt), so no ap_class tier count from this search is trusted and no candidate is claimed. "
             "This is a frozen-waiter draft, not a null result: rerun run_all.sh unchanged when TAP recovers. The frozen rules (2026-12-14, before any count) are in RULES.md.")
short = (f"NOT CHECKED: Gaia TAP canary failed on ESA and AIP; ecliptic ap_class search not executed" if not canary_ok else
         f"DR4 ap_class DSC tiers for Roman ecliptic 1020/1083; {n_unk} unknown-object rows pass all frozen gates" if n_unk else
         "DR4 ap_class DSC tiers for Roman ecliptic 1020/1083 vs shifted controls; no unknown-object rows")
if len(short) > 120: short = short[:120].rsplit(" ", 1)[0]
files = [("tables.txt", "Tier tables per field and density stratum real vs shifted, canary, planted test, dedupe notes, pixel verdicts, cone disposition, verdicts"),
         ("run_all.sh", "Gated sequential chain canary join controls dedupe pixel cones figs entry"),
         ("gated.sh", "Load-gated launcher wait at load>=40 never start >=48"),
         ("RULES.md", "Frozen dated rules 2026-12-14 before any DSC tier count"),
         ("taplib.py", "Sequential TAP client ESA first AIP fallback generic UA"), ("aplib.py", "Stratum group and frozen tier definitions"),
         ("00_canary.py", "TAP must-return canaries plus own-cone verification before any count"), ("01_join.py", "Real DSC join on reused read-only DR4 match"),
         ("02_controls.py", "Own shifted-position controls re-match plus planted test"),
         ("03_dedupe.py", "Prior and concurrent sibling dedupe inventory at runtime"),
         ("04_pixel.py", "L2 pixel vetting of ranked capped finalists with latent screen"),
         ("05_cones.py", "Fresh SIMBAD and Skydex cones for pixel pass finalists"),
         ("06_figs_entry.py", "Figures verdicts and tables bundle"), ("07_entry.py", "This entry generator")]
repro = "\n".join(f"  - path: findings/code/{EID}/{fn}\n    label: {lab}" for fn, lab in files)
extra_figs = ""
if (sd / "tiers_group.png").exists():
    extra_figs += f"\n  - findings/assets/{EID}/tiers_group.png"
if (sd / "pixel_contact.png").exists():
    extra_figs += f"\n  - findings/assets/{EID}/pixel_contact.png"
unkdim = f"{n_unk} UNKNOWN-OBJECTS rows" if n_unk else "0 UNKNOWN-OBJECTS rows (limits result)"
entry = f"""---
id: {EID}
name: 'Gaia DR4 ap_class DSC probabilities for Roman ecliptic (1020/1083) sources: tier census and limits'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: ecliptic-gaia-dr4-apclass-dsc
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
- Roman WFI programs 1020 and 1083
- Gaia DR4 gaiadr4.gaia_source plus gaiadr4.ap_class queried 2026-12-14 via {endpoint} TAP
summary_rows:
- label: 'DSC tiers real vs shifted (sep<1 arcsec)'
  value: 'HIGH-QSO {tot(real,'HIGH_QSO')} vs {cmean('HIGH_QSO'):.1f}; HIGH-GALAXY {tot(real,'HIGH_GALAXY')} vs {cmean('HIGH_GALAXY'):.1f}'
  dim: 'Unique matched Gaia sources; shifted controls +60 arcsec RA and -60 arcsec Dec, per density stratum and per field in tables'
- label: 'UNKNOWN-OBJECTS verdict'
  value: '{unkdim}'
  dim: 'HIGH tier plus sep<1 plus outside prior selections plus pixel PASS plus fresh SIMBAD/Skydex gates; no AGN claim beyond DR4 class and gates'
- label: 'Provenance'
  value: 'Real DR4 match and ap_class cache reused read-only from muse_gaiadr4eclipticxp'
  dim: 'That search used ap_class only as a DSC guard inside XP stellar classes and took no DSC tier counts; this entry is the ap_class tier product'
reproduce:
  command: sh findings/code/{EID}/run_all.sh
  files:
{repro}
  data_inputs: Roman ecliptic quality samples read only via muse_gaiadr4eclipticxp caches (bright sample, real match, ap_class cache); Gaia DR4 cone tiles from muse_gaiadr4ecliptic queried 2026-12-13/14; own TAP canary and own-cone verification queried 2026-12-14; Roman L2 public bucket
credit:
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  observed_by: "Nancy Grace Roman Space Telescope programs 1020 and 1083 public commissioning release; ESA Gaia DR4 public release 2026-12-02"
reported_to: not yet
---
# Gaia DR4 ap_class DSC probabilities for Roman ecliptic (1020/1083) sources

## Claim
{claim}

## Method
Frozen rules in RULES.md (dated 2026-12-14, before any ecliptic DSC tier
count by this search). Roman parent: 120099 bright rows (mF158 15-22,
S/N>=20, ext<0.2, nn_d>=2 arcsec) from the muse_gaiadr4ecliptic quality
samples, read-only via muse_gaiadr4eclipticxp. Real Gaia DR4 match reused
read-only (per-field epoch propagation, stored separations; headline
subset sep<1 arcsec). ap_class combmod probabilities from the sibling
read-only cache (51220 rows fetched for the real+shifted matched union);
own TAP canary before any count (ap_class by-id row, own s1020_p00 cone,
and an own 0.5-deg s1020_p06 cone verification against the cache; ESA TAP
first, AIP partner fallback once if ESA is unavailable, endpoint named
in identifiers). All tier counts per Roman nearest-neighbour density
stratum (nn 2-3, 3-5, 5+ arcsec), per field (21 subfields), and per group
(1020 pooled, Orion, 303 stare), real against two shifted controls
(+60 arcsec RA, -60 arcsec Dec) re-matched by this search to the same
cone tiles and joined identically; planted test 20/20 required (see
tables). Prior/concurrent dedupe at 2 arcsec against the eclipticxp
pixel-pass/claimed/overlap lists, the gaiadr4ecliptic headline list, and
any gaiadr4eclipticqso/gaiadr4eclipticspec headline tables present at
runtime (inventoried with timestamps in dedupe_notes.json; absent lists
are NOT_PRESENT_AT_RUNTIME and the coordinator rechecks before any PR).
Pixel vetting (cap 15 per HIGH tier, ranked as frozen) on L2 stamps:
growth, centroid offset, bright-star growth reference, neighbour/wedge
tests, and the predecessor-exposure latent screen. Fresh SIMBAD TAP
cones (30 arcsec query, 10 arcsec identity radius, Harvard mirror,
3C 273 canary in the same run) and Skydex match.py cones (2 arcsec) for
pixel-pass finalists. NED not checked. No AGN claim beyond the DR4 DSC
class plus the frozen gates is made anywhere in this entry. Distinct
siblings: gaiadr4eclipticxp owns AP-XP stellar classes (ap_class was its
guard only), gaiadr4eclipticqso owns qso_candidates DQ90-primary gates,
gaiadr4eclipticspec owns galaxy/qso candidate redshifts, and
gaiadr4ecliptic owns DR4-only/vari/high-PM observables; this entry uses
ap_class combmod tiers alone.

## UNKNOWN-OBJECTS table
{unk_lines if n_unk else "None. Every HIGH-tier sep<1 candidate is accounted for in the verdict counts: " + json.dumps({k:int(v) for k,v in vc.items()}) + " (see tables.txt verdicts_all_high). No candidate is claimed."}

## What was not checked
qso_candidates, galaxy_candidates and gum tables were not used (ap_class
product only). NED not checked. Pixel cap 30 as frozen; remaining
eligible sources are catalogue-level verdicts. The 303 stare inherits
the sibling 12-of-120-exposure subset sensitivity. DSC combmod classes
in crowded/nebular ecliptic fields (Orion) are expected to misclassify
stars and blends; shifted controls measure the chance floor and
validate no single class.
Additional figures staged with this entry:{extra_figs if extra_figs else " none (main figure only)"}
"""
(sd / f"{EID}.md").write_text(entry)
print("entry", EID, "unknown", n_unk, "canary_ok", canary_ok, "short", len(short), flush=True)
print("DONE07", flush=True)
