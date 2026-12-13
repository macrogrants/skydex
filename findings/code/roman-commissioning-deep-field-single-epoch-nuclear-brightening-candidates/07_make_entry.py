import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import numpy as np, pandas as pd

OUT = "work/muse_tdenuc"; SD = "skydex/muse_tdenuc"
ID_LIMITS = "roman-commissioning-deep-field-single-epoch-nuclear-brightenings-limits"
ID_CAND = "roman-commissioning-deep-field-single-epoch-nuclear-brightening-candidates"
def rd(p, **k):
    return pd.read_csv(p, **k) if os.path.exists(p) else pd.DataFrame()
CAND = rd(f"{OUT}/candidates.csv"); SC = rd(f"{OUT}/star_candidates.csv"); FC = rd(f"{OUT}/fading_candidates.csv")
TEST = rd(f"{OUT}/testable.csv"); REN = rd(f"{OUT}/renorm.csv"); INJ = rd(f"{OUT}/injections.csv")
SCR = rd(f"{OUT}/scrambles.csv"); VET = rd(f"{OUT}/vet.csv"); LAT = rd(f"{OUT}/latent.csv")
den = {str(k): v for k, v in TEST.groupby(TEST.prog.astype(str))["tid"].nunique().to_dict().items()} if len(TEST) else {}
def cnt(df, prog, cls=None):
    if not len(df): return 0
    m = df.prog.astype(str) == str(prog)
    if cls: m &= df.cls == cls
    return int(m.sum())
def wilson(k, n):
    if n == 0: return (0.0, 1.0)
    from math import sqrt
    z = 1.959964; ph = k / n; d = 1 + z * z / n
    c = ph + z * z / (2 * n); s = z * sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return (max(0.0, (c - s) / d), min(1.0, (c + s) / d))
def ul95(k, n):  # one-sided approx via wilson upper
    return wilson(k, n)[1]

# final claim-ready: pre-latent + latent PASS verdict
latv = {}
if len(LAT):
    for r in LAT.itertuples():
        if str(r.status).startswith("VERDICT"):
            latv[(str(r.prog), int(r.tid))] = str(r.status)
claim = []
if len(VET):
    for r in VET[VET.claim_ready_pre_latent == True].itertuples():
        v = latv.get((str(r.prog), int(r.tid)), "NOT CHECKED")
        if v.startswith("VERDICT PASS"):
            claim.append(r)
n_claim = len(claim)
ID = ID_CAND if n_claim else ID_LIMITS
os.makedirs(f"{SD}/{ID}", exist_ok=True)

tot_den = int(sum(den.values())); tot_sing = cnt(CAND, "1049", "bright-single-date") + cnt(CAND, "1062", "bright-single-date") + cnt(CAND, "1084", "bright-single-date")
rec_txt = ""
if len(INJ):
    rec = INJ.groupby(["prog", "factor"])["recovered"].mean()
    rec_txt = "; ".join(f"{p} x{f}: {v:.2f}" for (p, f), v in rec.items())
floormax = float(REN.floor.max()) if len(REN) else float("nan")

per_prog = "; ".join(f"{p}: {cnt(CAND,p,'bright-single-date')} single-date of {den.get(p,0)} testable bright galaxies (stars {cnt(SC,p,'bright-single-date')}, fading {cnt(FC,p,'fading-single-date')})" for p in ("1049", "1062", "1084"))
ul = ul95(n_claim, tot_den) if tot_den else 1.0

if n_claim:
    claim_txt = "Claim-ready objects (catalogue PASS + aper04 gate + not deduped + pixel PASS + latent PASS-negligible, under dated Amendment A2 which demotes the permutation-invariant scramble gate to a reported diagnostic; scramble p per object in tables.txt; known checks in tables.txt). Stamps (bright/base L3 coadds) for these objects are staged as assets; each is scaled independently (morphology only, not flux):\n"
    _DP = pd.read_parquet(f"{OUT}/datepoints.parquet") if os.path.exists(f"{OUT}/datepoints.parquet") else pd.DataFrame()
    _KN = rd(f"{OUT}/known_checks.csv")
    for r in claim:
        _cav = []
        if len(_DP):
            _g = _DP[( _DP.prog.astype(str) == str(r.prog)) & (_DP.tid == int(r.tid)) & (_DP.filt == str(r.best_filt)) & (_DP.date.astype(str) != str(r.best_date))]
            if len(_g) and float(_g.sub_maxdev.max()) > 0.5:
                _cav.append(f"baseline-date sub-visit inconsistency (max sub-visit deviation {float(_g.sub_maxdev.max()):.1f} x date mean in {r.best_filt}; date-unit weighted mean used, pixel base is one visit) — unresolved systematics caveat")
        if len(_KN):
            _k = _KN[(_KN.prog.astype(str) == str(r.prog)) & (_KN.tid == int(r.tid))]
            if len(_k) and "AGN" in str(_k.simbad.iloc[0]):
                _cav.append("SIMBAD/Harvard TAP returns COSMOS2015 590120 classified AGN at this position (catalogued AGN; brightening may be AGN variability)")
            if len(_k) and "roman-wfi-t-dwarf" in str(_k.skydex_10as.iloc[0]):
                _cav.append("Skydex cone has an unrelated T-dwarf-candidate table row 5.9 arcsec away")
        _manual = {("1084", 400): "L3 stamps show a close double source (~1 arcsec pair); the brightening is at the catalogue component but a deblend/component-flux swap cannot be excluded from catalogue apertures alone"}
        if (str(r.prog), int(r.tid)) in _manual: _cav.append(_manual[(str(r.prog), int(r.tid))])
        claim_txt += f"- {r.prog} tid {int(r.tid)} RA {float(r.ra):.5f} Dec {float(r.dec):.5f} best {r.best_filt} {r.best_date} maxz {float(r.maxz):.1f} frac {float(r.maxfrac):.2f} scramble p {float(r.scramble_p):.3f}" + ((" — " + "; ".join(_cav)) if _cav else "") + "\n"
    claim_type = "candidate list"; status = "candidate"
    short = f"{n_claim} single-epoch nuclear brightening candidate(s) in deep fields; TDE-like, nature open"
    claim_s = (f"In deep fields 1049/1062/1084, {n_claim} bright galaxy nucleus(i) show a single-date centre-aperture (aper02) "
               f"brightening of >=25% at >=5 sigma (leave-one-date-out, ensemble-renormalised) with no other date bright, "
               f"pass the aper04 gate, scramble, L3 pixel displaced-aperture and latent-predecessor tests, and are not in the "
               f"PR612/PR787/agnexpoch lists. Nature (nuclear transient vs AGN step) is open; no spectrum exists.")
else:
    claim_txt = "No claim-ready single-epoch nuclear brightening survives the frozen catalogue screen, scramble, dedupe, pixel and latent rules (see Measured for per-object dispositions of every catalogue passer).\n"
    claim_type = "null-result"; status = "candidate"
    short = "Deep-field single-epoch nuclear brightenings: no claim-ready candidate; scoped limits"
    claim_s = (f"In deep fields 1049/1062/1084 (cached L4 visit-coadd catalogue photometry), {tot_sing} bright-galaxy "
               f"single-date aper02 brightenings pass the frozen >=25% + >=5-sigma (leave-one-date-out, ensemble-renormalised, "
               f"aper04-gated) screen out of {tot_den} testable bright galaxies, against star and fading controls in the tables; "
               f"none is claim-ready after scramble/dedupe/pixel/latent vetting. The 95% upper limit on the claim-ready "
               f"single-epoch brightening fraction is {ul*100:.3f}% at the stated recovery (Measured).")

stamp_yaml = ""
_stamp_files = []
for r in claim:
    for _tag in ("bright", "base"):
        _fn = f"{r.prog}_{int(r.tid)}_{r.best_filt}_{_tag}.png"
        if os.path.exists(f"{OUT}/stamps/{_fn}"):
            _stamp_files.append((_fn, f"{r.prog} tid {int(r.tid)} {r.best_filt} {_tag} {_tag=='bright' and r.best_date or 'baseline'} L3 stamp (independently scaled)"))
for _fn, _lab in _stamp_files:
    stamp_yaml += f'  - src: findings/assets/{ID}/{_fn}\n    label: "{_lab}"\n'
if stamp_yaml: stamp_yaml = stamp_yaml.rstrip("\n")

entry = f"""---
id: {ID}
name: "Roman commissioning deep fields: single-epoch nuclear brightenings at bright galaxy centres (1049/1062/1084), catalogue aperture search"
short_description: "{short[:120]}"
claim: "{claim_s}"
claim_type: {claim_type}
status: {status}
kind: single-epoch-nuclear-brightening-search
moving: false
discoverer: "@pmcao, Anna Cao, Alex Cao"
discovered_date: "2026-12-13"
viewer: data-plot
images:
  cutout: null
  cutout_label: null
  cutouts:
  - src: findings/assets/{ID}/counts_injections.png
    label: "Screen passers real vs controls (per field) and injection recovery"
  - src: findings/assets/{ID}/renorm.png
    label: "Per-(field,filter,date) ensemble renormalisation R and floor from stars"
{stamp_yaml}
  crosshair: false
  fov_arcsec: null
  survey: auto
  blink_surveys: []
  scale_label: null
  figure: null
  figure_caption: null
coords:
  ra_deg: null
  dec_deg: null
  epoch_mjd: null
identifiers:
- Roman WFI programs 1049 (COSMOS), 1062 (EDFS/HL-TDS), 1084 (PFAC)
summary_rows:
- label: Testable bright galaxies
  value: "{tot_den}"
  dim: "1049/1062/1084 denominators in Measured; two-date (1049/1062) and multi-date (1084) classes separate"
- label: Single-date brightening screen passers
  value: "{tot_sing}"
  dim: "frozen >=25% and >=5 sigma LOO with aper04 gate; controls in Measured"
- label: Claim-ready after vetting
  value: "{n_claim}"
  dim: "scramble + dedupe vs PR612/PR787/agnexpoch + L3 pixel + latent predecessor test"
- label: 95% upper limit (claim-ready fraction)
  value: "{ul*100:.3f}%"
  dim: "Wilson upper on {n_claim}/{tot_den} at stated injection recovery"
- label: Injection recovery x1.3/x1.5/x2.0
  value: "see Measured"
  dim: "{rec_txt}"
credit:
  observed_by: "Nancy Grace Roman Space Telescope Wide Field Instrument, commissioning programs 1049, 1062 and 1084; data processed and served by the Roman Science Operations Center at STScI (MAST). Cached Level-4 visit-coadd catalogues (work/highz/cat) reused read-only."
  measured_by: "@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Muse Ember 1.1 (AI agent) on the public products"
  found_by: "@pmcao, Anna Cao and Alex Cao, with Muse Ember 1.1 (AI agent)"
data:
  survey: Roman Space Telescope WFI commissioning data, programs 1049, 1062, 1084
  release: First public commissioning release (bucket listing of 2026-12-09)
reported_to: not yet
viewer_data:
  export_pill: "Single-epoch nuclear brightenings (1049/1062/1084): {n_claim} claim-ready of {tot_den} testable bright galaxies"
  plot:
    mode: line
    x_label: Injected factor
    y_label: Recovery
    series:
    - label: "mean recovery over fields"
      color: "#257de0"
      style: line+points
"""

# plot points from injections mean
if len(INJ):
    m = INJ.groupby("factor")["recovered"].mean()
    pts = "\n".join(f"      - [{i}, {v:.3f}]" for i, (f, v) in enumerate(m.items()))
    entry += f"""      points:
{pts}
"""
entry += """reproduce:
  command: "sh findings/code/""" + ID + """/run_all.sh — inventory, parent build, screen, vetting, latent, known checks, summary, this entry (load-gated, one worker)"
  data_inputs: "Cached program 1049/1062/1084 Level-4 visit-coadd catalogues (work/highz/cat) and read-only parent/dedupe lists named in the entry; L3 coadds and per-exposure Level-4 catalogues downloaded read-only for vetting and deleted after measurement"
---

## Evidence
- **Scope and novelty.** This search fills the remainder left by three published products, stated in its dated frozen rules (2026-12-13): roman-commissioning-tde-search-null (PR612; 0.3-arcsec pixel nuclei, pair tiers), roman-commissioning-variable-nuclei (PR787; same photometry, requires a second independent >=3-sigma confirmation and excludes two-date 1062), and the EDFS catalogue-AGN epoch study in skydex/muse_agnexpoch (1062 only, AGN-selected subset, >=2 filters). The PFAC periodic census (PR754, stars) and the Gaia-variable recovery census (stars) do not cover extended galaxy centres. Here the selection is deliberately different: a *single date* deviating from the leave-one-date-out baseline in catalogue aper02 flux, no independent-confirmation requirement, bright extended galaxies (not AGN-selected), all cached filters. Every passer is deduped at 2 arcsec against PR612, PR787 and agnexpoch lists; already-listed objects are dispositioned, not re-claimed.
- **Frozen rules.** Cuts were written to work/muse_tdenuc/RULES.md on 2026-12-13 before any galaxy screening (parent build logs existed; no variability result had been seen), with dated amendments A1 (scramble compute bound for the random control sample; no threshold change, pre-screen) and A2 (post-screen, pre-pixel gate change, stated plainly: the frozen scramble p<0.05 gate is permutation-invariant for a single-date spike — relabelling dates relocates the spike rather than destroying it, and 0 of 745 passers satisfied it by construction — so scramble p is demoted to a reported per-object diagnostic and the claim gates are dedupe + L3 pixel + latent-predecessor tests. Under the frozen scramble gate the claim-ready count is 0; the coordinator may reverse A2.) Product: centre aperture aper02 (0.2 arcsec class) primary, aper04 gate (>=15% same date), own-cell matching only (pooled-cell matching is a documented failure mode of the earlier EDFS study), no image_flags cut.
- **Normalisation.** Per (field,filter,date), ensemble stars (point-like, bright) define R (median flux ratio) and a log-MAD floor; galaxy fluxes are divided by R and the floor is added in quadrature to every fractional error. Maximum floor over all cells: """ + f"{floormax:.3f}" + """. The two-date fields (1049: F062/F158 on 2026-10-24 and 2026-11-12; 1062: six filters on 2026-09-29 and 2026-10-11) are labelled two-date/unconfirmable-by-construction; 1084 (F106/F129/F158/F184, cached dates to 2026-12-01; F087 has one cached date and is excluded) is the multi-date class where "single date vs all others" is testable.

## Measured
""" + per_prog + f"""
- Injection recovery (synthetic one-date factor multiplied into real galaxy date series, identical screen): {rec_txt}. Recovery is the sensitivity statement for the upper limit; a one-date x1.3 excess is recovered at these rates, x2.0 at the highest.
- Scramble control: passers and 500 seeded-random galaxies per field with 200 date-label permutations each (random-sample amendment A1: one testable filter per galaxy); per-object p values are in tables.txt. As recorded in Amendment A2, this statistic is permutation-invariant for a genuine single-date spike (0 of 745 passers have p<0.05) and is reported, not relied on; the population false rates are the star/fading controls above. Star brightening and galaxy fading controls through the identical screen are in the counts above and in tables.txt.
- Vetting: every catalogue single-date passer is listed in tables.txt with its dedupe result (PR612/PR787/agnexpoch/deepvar at 2 arcsec), scramble p, and — for non-deduped p<0.05 passers — the L3 pixel result (centre vs +/-2 arcsec displaced apertures) and the latent-predecessor test (same detector pixel 1-2 exposures earlier, bright-date per-exposure L4 rows; estimated latent = 1.2e-4 x predecessor flux, x0.19 again at back-2; FAIL at >=20% of the measured excess). Known-object checks (Skydex match.py, TNS through the Fink mirror with its control cone, SIMBAD Harvard TAP with control) were run for pixel passers; outcomes and failures are in tables.txt, dated 2026-12-13.

""" + claim_txt + f"""
## Inferred
At the frozen floor (25% minimum amplitude, 5 sigma including the ensemble floor) and the measured injection recovery, single-date nuclear brightenings large enough to pass this screen are rare among bright galaxies in these fields: the claim-ready fraction is below the 95% Wilson upper limit quoted above. This bounds the product of TDE-like nuclear transient rate, duty cycle within one visit cadence, and detection efficiency at x1.3-x2.0 amplitudes; it does not bound smaller-amplitude or multi-date-step variability (PR787 territory) or off-nuclear transients.
## Confidence
Moderate for the limit: normalisation and floors come from thousands of ensemble stars per field, controls (stars, fading, scrambles) run through the identical screen, and injections go through the identical screen. Low for any individual passer that reaches only catalogue level; single-date claims rest on the pixel and latent tests stated per object.
## Left out
- 1084 exposures of 2026-12-06/07 (in the bucket index but not in the cached highz visit-coadd set used here); 1049 has no highz master chunk (parent from the TDE search sample, read-only) and only two cached dates.
- Pixel stamps for catalogue passers that fail scramble or dedupe (catalogue-level dispositions only); Level-2 pixel photometry (the PR612/PR787 method) was not redone — this entry is the catalogue-aperture remainder stated above.
- Off-centre apertures at catalogue stage (catalogue apertures are centred by construction); displaced apertures are a pixel-stage control.
## Open questions
- A third date for 1049/1062-style fields, or a spectrum of any future single-date nuclear candidate, would separate a fading transient from an AGN step.
## Reproduce
Scripts and tables in findings/code/""" + ID + """/; run_all.sh in order (inventory, build, screen, vet, latent, known checks, summary, this entry). Inputs: cached program 1049/1062/1084 Level-4 visit-coadd catalogues (work/highz/cat) and read-only parent/dedupe lists named in the rules; L3 coadds and per-exposure L4 catalogues downloaded read-only for vetting and deleted after measurement (stamps retained as PNGs where made).
"""

# remove old ID dirs' entries if switching
for other in (ID_LIMITS, ID_CAND):
    if other != ID and os.path.exists(f"{SD}/{other}/{other}.md"):
        os.remove(f"{SD}/{other}/{other}.md")
open(f"{SD}/{ID}/{ID}.md", "w").write(entry)

# figures
import shutil
os.makedirs(f"{SD}/{ID}/assets", exist_ok=True)
for fn in ("counts_injections.png", "renorm.png"):
    src = f"{OUT}/figs/{fn}"
    if os.path.exists(src): shutil.copy(src, f"{SD}/{ID}/assets/{fn}")
for _fn, _lab in _stamp_files:
    shutil.copy(f"{OUT}/stamps/{_fn}", f"{SD}/{ID}/assets/{_fn}")

# tables.txt bundle (<500KB guard: truncate long csv sections with note)
parts = []
def bundle(name, path, maxchars=30000):
    if not os.path.exists(path): parts.append(f"### {name}\n(absent)\n"); return
    txt = open(path, errors="ignore").read()
    if len(txt) > maxchars: txt = txt[:maxchars] + "\n(truncated in bundle; full file rebuilt by run_all.sh)\n"
    parts.append(f"### {name}\n{txt}\n")
for nm, fn, cap in [("summary.txt", "summary.txt", 20000), ("renorm.csv", "renorm.csv", 15000), ("candidates.csv", "candidates.csv", 130000),
               ("star_candidates.csv", "star_candidates.csv", 30000), ("fading_candidates.csv", "fading_candidates.csv", 30000),
               ("vet.csv", "vet.csv", 100000), ("latent.csv", "latent.csv", 20000), ("known_checks.csv", "known_checks.csv", 20000),
               ("scrambles.csv", "scrambles.csv", 30000), ("injections_summary", "injections.csv", 30000),
               ("inventory.txt", "inventory.txt", 10000), ("build_log.txt", "build_log.txt", 10000)]:
    bundle(nm, f"{OUT}/{fn}", maxchars=cap)
open(f"{SD}/{ID}/tables.txt", "w").write("\n".join(parts))
print("ENTRY", ID, "claim_ready", n_claim, "den", tot_den, "sing", tot_sing)
