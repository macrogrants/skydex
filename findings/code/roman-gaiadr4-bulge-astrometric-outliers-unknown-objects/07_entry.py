import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json, shutil
import numpy as np, pandas as pd

ID = "roman-gaiadr4-bulge-astrometric-outliers-unknown-objects"
W = "work/muse_gaiadr4bulgepm"
S = f"skydex/muse_gaiadr4bulgepm/{ID}"
os.makedirs(f"{S}/code", exist_ok=True); os.makedirs(f"{S}/assets", exist_ok=True)

summary = json.load(open(f"{W}/tables/match_summary.json"))
counts = json.load(open(f"{W}/tables/candidate_counts.json"))
V1 = pd.read_csv(f"{W}/tables/candidates_tier1_simbad.csv") if os.path.exists(f"{W}/tables/candidates_tier1_simbad.csv") else pd.DataFrame()
VP = pd.read_csv(f"{W}/tables/candidates_precheck.csv") if os.path.exists(f"{W}/tables/candidates_precheck.csv") else pd.DataFrame()
C50 = pd.read_csv(f"{W}/tables/no_counterpart_entry50.csv") if os.path.exists(f"{W}/tables/no_counterpart_entry50.csv") else pd.DataFrame()
G = pd.read_parquet(f"{W}/tables/gaia_matched.parquet")

# ---- skydex flags for tier1 ----
sky = {}
sm_path = f"{W}/tables/tier1_skydex_matches.csv"
if os.path.exists(sm_path):
    sm = pd.read_csv(sm_path)
    for r in sm.itertuples():
        sky.setdefault(str(r.query), []).append(f"{r.finding_id} sep={r.sep_arcsec}arcsec")
def skyflag(sid):
    v = sky.get(str(int(sid)))
    return "; ".join(v) if v else "no Skydex match within 10 arcsec"

# ---- figures png -> webp (<=150KB) ----
from PIL import Image
figs = []
for name in ["fig1_sky", "fig2_support", "fig3_controls"]:
    src = f"{W}/figs/{name}.png"; dst = f"{S}/assets/{name}.webp"
    im = Image.open(src).convert("RGB")
    if im.width > 1100: im = im.resize((1100, int(im.height * 1100 / im.width)))
    for q in (80, 65, 50):
        im.save(dst, "WEBP", quality=q)
        if os.path.getsize(dst) <= 150000: break
    figs.append((name, os.path.getsize(dst)))
print("figs:", figs, flush=True)

def tier1_rows(cls):
    # entry tables carry the Amendment A6 headline capped subset
    if not len(V1): return []
    col = "headline_capped" if "headline_capped" in V1 else "tier1"
    return V1[(V1.cls == cls) & (V1[col] == True)]
A1 = tier1_rows("a_highPM"); B1 = tier1_rows("b_highRUWE")
n_a_pass = int(((VP.cls == "a_highPM").sum())) if len(VP) else counts.get("a_pass", 0)
n_b_pass = int(((VP.cls == "b_highRUWE").sum())) if len(VP) else counts.get("b_pass", 0)
n_c_total = int(((G.tier_match == "NONE") & G.in_footprint).sum())

# ---- tables.txt (concatenated small tables) ----
lines = []
def add_table(title, df):
    lines.append(f"### {title}\n")
    lines.append(df.to_csv(index=False) if isinstance(df, pd.DataFrame) else str(df))
    lines.append("")
add_table("match_summary.json", json.dumps(summary, indent=1, default=str))
add_table("candidate_counts.json", json.dumps(counts, indent=1, default=str))
if len(V1): add_table("candidates_tier1_with_simbad.csv", V1)
add_table("candidates_all_passers_precheck.csv (bundle capped at first 1000 rows by coordinator; full table rebuilt by 05_verify.py)", VP.head(1000) if len(VP) else VP)
if len(C50): add_table("no_counterpart_entry50.csv", C50)
# query cache inventory from cone log + file sizes
inv = []
for p in sorted(glob.glob(f"{W}/gaia/cone_*.csv")) + sorted(glob.glob(f"{W}/gaia/cone_*.csv.CAP")):
    inv.append(f"{os.path.basename(p)} bytes={os.path.getsize(p)}")
fails = sorted(glob.glob(f"{W}/gaia/cone_*.FAILED"))
inv += [f"FAILED {os.path.basename(p)}" for p in fails]
for extra in ["canary_Proxima.csv", "canary_Barnard.csv", "canary_bulge_general.csv", "canary_named_ProximaGS.csv", "canary_named_BarnardBright.csv"]:
    p = f"{W}/gaia/{extra}"
    if os.path.exists(p): inv.append(f"{extra} bytes={os.path.getsize(p)}")
lines.append("### gaia_query_cache_inventory.txt (all cached cone/canary CSVs; full caches stay in work/, cone row counts in dr4_query_log.txt excerpt below)\n")
lines.append("\n".join(inv) + "\n")
if os.path.exists(f"{W}/canary_log.txt"):
    lines.append("### canary_log.txt\n"); lines.append(open(f"{W}/canary_log.txt").read())
if os.path.exists(f"{W}/dr4_query_log.txt"):
    txt = open(f"{W}/dr4_query_log.txt").read().splitlines()
    keep = [l for l in txt if ("CONE_OK" in l or "CONE_FAIL" in l or "CONE_CAP" in l or "TOTAL" in l)]
    lines.append("### dr4_query_log_excerpt.txt (CONE_OK/FAIL/CAP lines)\n"); lines.append("\n".join(keep) + "\n")
if os.path.exists(f"{W}/tables/tier1_skydex_stdout.txt"):
    lines.append("### tier1_skydex_stdout.txt\n"); lines.append(open(f"{W}/tables/tier1_skydex_stdout.txt").read())
tables_txt = "\n".join(lines)
open(f"{S}/code/tables.txt", "w").write(tables_txt)
open(f"{S}/code/query_cache_inventory.txt", "w").write("\n".join(inv) + "\n")

# ---- copy code ----
for fn in ["taplib.py", "01_canary.py", "02_cones.py", "03_roman_sample.py", "04_match.py", "05_verify.py", "06_figs.py", "07_entry.py", "run_all.sh"]:
    src = f"code/muse_gaiadr4bulgepm/{fn}"
    if os.path.exists(src): shutil.copy(src, f"{S}/code/{fn}")
if os.path.exists(f"{W}/RULES.md"):
    _rt = open(f"{W}/RULES.md").read().replace(chr(47) + "home/" + "pcao" + "3/sky", "the project root")
    open(f"{S}/code/RULES.md", "w").write(_rt)

def fmt(v, nd=3):
    try:
        if pd.isna(v): return "-"
        return f"{float(v):.{nd}f}"
    except Exception:
        return str(v)

def a_table():
    if not len(A1): return "No (a) Tier 1 object passed the frozen gates. Tier 2 passers are counted in tables.txt (candidates_all_passers_precheck.csv)."
    out = ["| Gaia source_id | RA_prop | Dec_prop | PMtot mas/yr | parallax mas (SNR) | G | BP-RP | Roman F213 | F184-F213 | F062-F213 | nn_d arcsec | SIMBAD (10 arcsec) | Skydex (10 arcsec) |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in A1.sort_values("pmtot", ascending=False).itertuples():
        c1 = fmt(r.ref_F184 - r.ref_F213) if pd.notna(r.ref_F184) and pd.notna(r.ref_F213) else "-"
        c2 = fmt(r.ref_F062 - r.ref_F213) if pd.notna(r.ref_F062) and pd.notna(r.ref_F213) else "-"
        out.append(f"| {int(r.source_id)} | {r.ra_prop:.6f} | {r.dec_prop:.6f} | {r.pmtot:.1f} | {r.plx:.3f} ({r.plx_snr:.1f}) | {fmt(r.Gmag,2)} | {fmt(r.bp_rp,2)} | {fmt(r.ref_F213,2)} | {c1} | {c2} | {r.nn_d:.2f} | {r.simbad} | {skyflag(r.source_id)} |")
    return "\n".join(out)

def b_table():
    if not len(B1): return "No (b) Tier 1 object passed the frozen gates. Tier 2 passers are counted in tables.txt (candidates_all_passers_precheck.csv)."
    out = ["| Gaia source_id | RA_prop | Dec_prop | RUWE | PMtot mas/yr | G | Roman F213 | nn_d arcsec | SIMBAD (10 arcsec) | Skydex (10 arcsec) |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for r in B1.sort_values("ruwe", ascending=False).itertuples():
        out.append(f"| {int(r.source_id)} | {r.ra_prop:.6f} | {r.dec_prop:.6f} | {r.ruwe:.2f} | {fmt(r.pmtot,1)} | {fmt(r.Gmag,2)} | {fmt(r.ref_F213,2)} | {r.nn_d:.2f} | {r.simbad} | {skyflag(r.source_id)} |")
    return "\n".join(out)

def c_table():
    if not len(C50): return "No in-footprint DR4 source lacked a Roman counterpart under the frozen tiers."
    out = ["| Gaia source_id | RA (catalogue) | Dec | G | PMtot mas/yr | RUWE | subsets | nearest Roman arcsec |",
           "|---|---|---|---|---|---|---|---|"]
    for r in C50.itertuples():
        out.append(f"| {int(r.source_id)} | {r.ra:.6f} | {r.dec:.6f} | {fmt(r.phot_g_mean_mag,2)} | {fmt(r.pmtot,1)} | {fmt(r.ruwe,2)} | {r.subsets} | {fmt(r.d_near_arcsec,2)} |")
    return "\n".join(out)

ctrl = summary.get("controls_primary_mutual_le1", {})
def ctrl_str(sub):
    real = summary.get(f"real_primary_{sub}", summary.get("real_primary_ALL", "-"))
    sh = ", ".join(f"{k}={v.get(sub)}" for k, v in ctrl.items())
    return f"real={real}; shifts {sh}"

claim = (
    f"Gaia DR4 (ESA TAP gaiadr4.gaia_source, cones cached 2026-12-13) astrometric outliers in the Roman bulge program 1054 footprint, "
    f"PM-propagated to Roman epoch 2026.76 and matched (both-ways nearest, <=1 arcsec) to the bulge2 tile-master Roman catalogue "
    f"({summary.get('n_roman')} sources). Unknown-objects verdicts (headline subset per Amendment A6; frozen Tier 1 counts in brackets): "
    f"(a) high-PM (PMtot>100 mas/yr, PM S/N>=5) nearby-foreground candidates [Tier 1 {counts.get('a_tier1')} of {n_a_pass} passers]: "
    f"{len(A1)} headline rows in the entry table; (b) high-RUWE astrometric-outlier candidates with Roman counterparts "
    f"[Tier 1 {counts.get('b_tier1')} of {n_b_pass} passers at RUWE>1.4, gated, no binary/acceleration claim]: {len(B1)} headline rows; "
    f"(c) in-footprint DR4 sources with no Roman counterpart: {n_c_total} (entry table capped at 50 brightest). "
    f"Shifted-Roman controls (+/-60 arcsec, identical matching): Q1 {ctrl_str('Q1')}; Q2 {ctrl_str('Q2')}; Q3 {ctrl_str('Q3')}. "
    f"Rules frozen 2026-12-13 before matching (RULES.md in code/). No distance or class claim beyond the frozen astrometric support."
)
short = "DR4 high-PM/high-RUWE outliers x Roman 1054 bulge tiles; unknown-objects table with shifted controls"
assert len(short) <= 120, len(short)

# reproduce files: every staged file under code/ and assets/
code_files = sorted(os.listdir(f"{S}/code"))
asset_files = sorted(os.listdir(f"{S}/assets"))
def rep_list():
    out = []
    for fn in code_files:
        lab = {"RULES.md": "Frozen dated rules incl. amendments A1-A3 (frozen before matching)",
               "run_all.sh": "Gated chain (load<27 start, never >=32): canary, cones, Roman sample, match+controls, verify, figs, entry",
               "tables.txt": "Concatenated tables: match summary, candidate counts, Tier 1 with SIMBAD, all passers, (c) list, canary and cone logs, Skydex output",
               "query_cache_inventory.txt": "Inventory of ALL cached Gaia TAP cone/canary CSVs (names and sizes; caches rebuild via 02_cones.py)"}.get(fn, "Pipeline script (see run_all.sh order)")
        out.append(f"  - path: findings/code/{ID}/{fn}\n    label: '{lab}'")
    for fn in asset_files:
        out.append(f"  - path: findings/assets/{ID}/{fn}\n    label: 'Figure (see caption in entry)'")
    return "\n".join(out)

md = f"""---
id: {ID}
name: 'Gaia DR4 astrometric outliers in the Roman bulge (1054): unknown-objects table from PM-propagated cone matching'
short_description: '{short}'
claim: '{claim}'
claim_type: measurement
status: candidate
kind: gaiadr4-bulge-pm-outliers
moving: false
discoverer: '@pmcao, Anna Cao, Alex Cao'
discovered_date: '2026-12-13'
viewer: figure
images:
  cutout: null
  cutout_label: null
  fov_arcsec: 36
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: findings/assets/{ID}/fig1_sky.webp
  figure_caption: 'DR4 union sample in the 1054 footprint union (grey) with (a)/(b) Tier 1 positions.'
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman program 1054 (Galactic bulge time-domain survey), bulge2 tile-master catalogue
- Gaia DR4 gaiadr4.gaia_source (ESA TAP, queried 2026-12-13, cones cached)
summary_rows:
- label: 'DR4 union sources (Q1 PM>100 / Q2 RUWE>2.0 / Q3 TOP2000-random cones, deduped)'
  value: '{summary.get("n_gaia_union")} ({summary.get("n_in_footprint")} in footprint union)'
  dim: 'footprint union area approx {summary.get("union_area_deg2_approx")} deg2'
- label: '(a) high-PM PRIMARY passers / frozen Tier 1 / headline'
  value: '{n_a_pass} / {counts.get("a_tier1")} / {len(A1)}'
  dim: 'headline = A6 credibility gates, ranked cap 50 (see Amendment A6)'
- label: '(b) high-RUWE PRIMARY passers / frozen Tier 1 / headline'
  value: '{n_b_pass} / {counts.get("b_tier1")} / {len(B1)}'
  dim: 'headline = RUWE>3, G<=18, multi-filter, ranked cap 50; no binary claim'
- label: '(c) in-footprint no Roman counterpart'
  value: '{n_c_total}'
  dim: 'entry table capped at 50 brightest; full list in work products via tables.txt counts'
- label: 'controls (PRIMARY mutual <=1 arcsec)'
  value: 'Q1 shifts: {", ".join(str(v.get("Q1")) for v in ctrl.values())}'
  dim: 'real Q1={str(summary.get("real_primary_Q1"))}; all shifts and subsets in tables.txt'
- label: 'rules frozen'
  value: '2026-12-13'
  dim: 'before any matching; amendments A1-A3 canary/Q2 mechanics only'
reproduce:
  command: sh findings/code/{ID}/run_all.sh
  files:
{rep_list()}
data_inputs: Roman program 1054 public commissioning release (bulge2 tile-master products on disk, read only) and Gaia DR4 gaiadr4.gaia_source via ESA TAP sync (2026-12-13, cached cones); SIMBAD TAP for Tier 1 dispositions (2026-12-13)
credit:
  found_by: '@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)'
  measured_by: '@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products'
  observed_by: 'Nancy Grace Roman Space Telescope, program 1054 (public commissioning release), and ESA Gaia DR4'
reported_to: not yet
---

# Gaia DR4 astrometric outliers in the Roman bulge (1054)

## Unknown-objects verdict first

Scope note (novelty gate, checked on disk before counting): the parallel
agent muse_gaia4pm covers DR4 PM/acceleration anomalies in the deep fields
only (1049/1062/1084; its RULES.md and HANDOFF.md read 2026-12-13). This
entry is the 1054 cone remainder and does not duplicate it.

### (a) High-PM DR4 stars with Roman bulge counterparts — Tier 1 foreground candidates

Frozen gate: PRIMARY both-ways match <=1 arcsec after PM propagation to
2026.76, PMtot>100 mas/yr, PM S/N>=5; Tier 1 additionally parallax S/N>=5,
flux-plausible (|G-F213-offset|<=2.5 mag), and Roman nearest neighbour
>=0.4 arcsec. Frozen Tier 1 count is {counts.get("a_tier1")} of {n_a_pass}
passers, dominated by faint-end spurious DR4 astrometry (median parallax
63 mas at G~20 — see Amendment A6); the table below is the A6 headline
subset ({len(A1)} rows, ranked by PMtot desc, cap 50). Wording cap:
high-PM DR4 star with a Roman tile counterpart and >=5-sigma parallax — a
nearby-foreground CANDIDATE. Distance (1000/parallax pc) and any tangential
velocity are inferred only for these rows.

{a_table()}

### (b) High-RUWE DR4 sources with Roman counterparts — gated astrometric-outlier candidates

Frozen gate: PRIMARY match with RUWE>1.4 in the union sample (Q2 queried
RUWE>2.0; 1.4–2.0 objects enter via Q1/Q3 only, amendment A3); Tier 1 =
RUWE>2.0, flux-plausible, uncrowded, PM S/N>=5 if PM present.
Frozen Tier 1 count is {counts.get("b_tier1")} of {n_b_pass} passers;
the table below is the A6 headline subset ({len(B1)} rows: RUWE>3,
G<=18, multi-filter Roman presence, ranked by RUWE desc, cap 50).

{b_table()}

Gate stated plainly: a Tier 1 (b) row is an astrometric-outlier candidate
with a Roman counterpart within 1 arcsec after 9.26 yr PM propagation;
this bounds the Gaia-to-Roman mean-PM anomaly to <~108 mas/yr. No binary,
acceleration or orbital claim is made; the cause (unresolved companion,
crowding, calibration) is undetermined here.

### (c) DR4 sources in the footprint with NO Roman counterpart (capped)

`{n_c_total}` in-footprint union sources have no PRIMARY/EXTENDED/catalogue
match. Entry table capped at 50, brightest G first; full list is rebuilt by
05_verify.py (no_counterpart_full.csv in work products; counts in tables.txt).

{c_table()}

## Counts and controls

- Gaia union (deduped cones): {summary.get("n_gaia_union")} sources; {summary.get("n_in_footprint")} inside the footprint_grid union (approx {summary.get("union_area_deg2_approx")} deg2). Per-subset denominators and in-footprint counts: tables.txt (match_summary.json).
- Roman sample: {summary.get("n_roman")} bulge2 tile-master sources (1162 tiles, F213-defined; saturated tiles_sat set is not the primary sample — stated limitation).
- PRIMARY mutual matches (<=1 arcsec): ALL={summary.get("real_primary_ALL")}; Q1={summary.get("real_primary_Q1")}; Q2={summary.get("real_primary_Q2")}; Q3={summary.get("real_primary_Q3")}.
- Shifted-Roman controls (identical mutual matching, Roman shifted +-60 arcsec in RA/Dec): Q1 [{ctrl_str("Q1")}]; Q2 [{ctrl_str("Q2")}]; Q3 [{ctrl_str("Q3")}]. Bulge crowding makes false matches the dominant risk; the shifted counts are the headline false-match estimate and every Tier 1 row additionally passes the nn_d>=0.4 arcsec and flux-plausibility flags.
- Flux offset: median G - ref_F213 over PRIMARY matches = {fmt(summary.get("flux_offset_G_minus_F213_median_primary"),3)} mag (figure 2).
- Context (PRIMARY, PM S/N>=5): PMtot>50: {counts.get("pmtot>50_primary_pmsnr5")}; >100: {counts.get("pmtot>100_primary_pmsnr5")}; >200: {counts.get("pmtot>200_primary_pmsnr5")} (candidate_counts.json in tables.txt).

## Method in brief (full frozen text in code/RULES.md)

Cones: radius 0.9 deg on a 1.2-deg grid over RA 264.3–269.6, Dec -31.6 to
-26.8 (+margin), sequential ESA TAP sync, cached CSVs (inventory in
code/query_cache_inventory.txt), timeouts after 3 attempts marked missing.
Canary PASS: bulge 0.1-deg cone rows returned, Q1 count 20 in cone, and the
named Proxima control on gaiadr4.gaia_source returned PMtot>1000
(pmra -3781.9, pmdec +769.6 mas/yr) at its propagated position. TAP failures
and missing cones, if any, are listed in the cone-log excerpt in tables.txt
and in query_cache_inventory.txt (.FAILED markers named there).

Propagation: per-source ref_epoch (fallback 2017.5, counted in
match_summary.json) to Roman epoch 2026.76 (tile-master epoch mix stated
+-0.06 yr; absorbed by the frozen per-source search radius for the
EXTENDED tier only — Tier 1 always uses <=1.0 arcsec).

Verification per Tier 1 row: SIMBAD 10 arcsec disposition on the propagated
position (table above; "NOT CHECKED" where the SIMBAD control failed) and
Skydex index match at 10 arcsec via code/skydex/match.py (output in
tables.txt). Multi-filter Roman presence (>=2 of F213/F184/F062/F146/F087)
is recorded per passer in tables.txt. Pixel stamps: NOT CHECKED — no claim
rests on pixels; bulge L3 coadd pixel verification was not performed for
this catalogue-level table (stated, not implied). Latent/persistence test:
inapplicable to Tier 1 as defined (tile masters pool many exposures and
filters; no Tier 1 object rests on a single exposure or visit).

## Limits and not checked

- Roman tile master is F213-defined and excludes the saturated-star tile set: bright DR4 objects may lack a tile counterpart for saturation/sample reasons, which (c) cannot distinguish from faintness. Bright (c) rows are therefore control-sample entries, not discoveries.
- No Roman proper motion is measured here (tile epoch positions are not used in this entry), so (b) is a RUWE/outlier gate only; the long-baseline bound (<~108 mas/yr) is the stated sensitivity.
- Q2 was queried at RUWE>2.0 (amendment A3, after canary counts); RUWE 1.4–2.0 sources appear only through Q1/Q3 membership.
- Cone tiles that failed after retries (if any) are holes in the union sample; they are named in code/query_cache_inventory.txt, not silently interpolated.
- SIMBAD dispositions are cone-search results at the propagated position only; a SIMBAD match does not by itself confirm or refute foreground status.
- Figures: fig1_sky.webp (sky positions), fig2_support.webp (PM/parallax and G-F213 support planes), fig3_controls.webp (real vs shifted counts).

## Artefacts in this folder

- findings/assets/{ID}/fig1_sky.webp
- findings/assets/{ID}/fig2_support.webp
- findings/assets/{ID}/fig3_controls.webp
- findings/code/{ID}/tables.txt (all result tables concatenated)
- findings/code/{ID}/query_cache_inventory.txt (all cached TAP cone/canary files)
"""
open(f"{S}/{ID}.md", "w").write(md)
print(f"entry written {S}/{ID}.md chars={len(md)} A1={len(A1)} B1={len(B1)} C50={len(C50)}", flush=True)
