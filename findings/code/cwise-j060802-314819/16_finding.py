"""Write the Skydex finding page (YAML front matter + body) from the result tables. Usage: 16_finding.py res nov out.md lead other"""
import sys, os, csv, json, math
res, nov, outp, lead, other = sys.argv[1:6]
FID = "cwise-j060802-314819"
def fl(x):
    try:
        v = float(x); return v if v == v else None
    except Exception: return None
s4 = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "stage4_lit.csv")))}
ast = json.load(open(os.path.join(res, "astrom.json"))); ph = json.load(open(os.path.join(res, "phot.json")))
cnt = json.load(open(os.path.join(res, "stage_counts.json"))); s4s = json.load(open(os.path.join(res, "stage4_summary.json")))
rec = json.load(open(os.path.join(res, "recovery_summary.json"))); cov = json.load(open(os.path.join(res, "coverage.json")))
fin = json.load(open(os.path.join(res, "final_counts.json")))
ac = json.load(open(os.path.join(nov, "allcat_summary.json"))) if os.path.exists(os.path.join(nov, "allcat_summary.json")) else {}
yr = lambda m: 2000 + (m - 51544.5) / 365.25
def series(n):
    r = s4[n]; pa, pd = fl(r["pmra"]), fl(r["pmdec"]); mu = math.hypot(pa, pd); ua, ud = pa / mu, pd / mu; vm = fl(r["v_jmjd"])
    pts = list(csv.DictReader(open(os.path.join(res, "astrom_%s.csv" % n))))
    ex = json.load(open(os.path.join(res, "extra_%s.json" % n)))
    out = {"vhs": [], "decam": [], "allwise": []}
    nights = {}
    for p in pts:
        along = fl(p["dE"]) * ua + fl(p["dN"]) * ud
        if p["src"].startswith("VHS"): out["vhs"].append([round(yr(fl(p["mjd"])), 3), round(along, 3), fl(p["err"])])
        else: nights.setdefault(int(fl(p["mjd"])), []).append((fl(p["mjd"]), along, fl(p["err"])))
    for k in sorted(nights):
        v = nights[k]; w = [1 / e[2] ** 2 for e in v]
        out["decam"].append([round(yr(sum(e[0] for e in v) / len(v)), 3), round(sum(a[1] * b for a, b in zip(v, w)) / sum(w), 3), round(max(0.05, 1 / math.sqrt(sum(w))), 3)])
    for a in ex["allwise"]["rows"]:
        out["allwise"].append([2010.5, round(fl(a["dE"]) * ua + fl(a["dN"]) * ud, 3), round(math.hypot(fl(a["sigra"]), fl(a["sigdec"])) / math.sqrt(2), 3)])
    vy = yr(vm); out["line"] = [[2009.5, round(mu * (2009.5 - vy), 3)], [2018.5, round(mu * (2018.5 - vy), 3)]]; out["mu"] = mu
    return out
S = {n: series(n) for n in (lead, other)}
def ys(points, ind="      "):
    return "".join("%s- - %s\n%s  - %s\n%s  - %s\n" % (ind, p[0], ind, p[1], ind, p[2]) if len(p) == 3 else "%s- - %s\n%s  - %s\n" % (ind, p[0], ind, p[1]) for p in points)
A, B = s4[lead], s4[other]; aA, aB = ast[lead], ast[other]; pA, pB = ph[lead], ph[other]
def pmtxt(a): return "μα* = %+.0f ± %.0f, μδ = %+.0f ± %.0f mas/yr" % (a["pmra_fit"]["pm"] * 1e3, a["pmra_fit"]["err"] * 1e3, a["pmdec_fit"]["pm"] * 1e3, a["pmdec_fit"]["err"] * 1e3)
def cwtxt(r): return "μα* = %+.0f ± %.0f, μδ = %+.0f ± %.0f mas/yr" % (fl(r["pmra"]) * 1e3, fl(r["sigpmra"]) * 1e3, fl(r["pmdec"]) * 1e3, fl(r["sigpmdec"]) * 1e3)
acs = lambda n: ("answered (%d tables named, %s)" % (ac[n]["n_tables"], ac[n]["utc"])) if ac.get(n, {}).get("status") == "ok" else "not checked (mirrors did not answer)"
_root = os.path.join(os.path.dirname(outp), "code", FID)
files = sorted(os.path.relpath(os.path.join(d, f), _root) for d, _, fs in os.walk(_root) for f in fs)
fm = f"""---
id: {FID}
name: CWISE J060802.26-314819.8
batch_count: 2
short_description: Two faint, fast-moving candidate T-type brown dwarfs about 150 light-years away, found by matching infrared sky surveys
subtitle: Candidate T dwarfs · CWISE J060802.26−314819.8 (≈T5, 0.33″/yr) and CWISE J133204.59−344018.1 (≈T2.5, 0.30″/yr) · no spectrum, no parallax
claim: Two candidate previously unreported T dwarfs, CWISE J060802.26-314819.8 (photometric type about T5) and CWISE J133204.59-344018.1
  (about T2.5), each with a proper motion near 0.3 arcsec/yr measured twice independently (WISE alone, and VISTA plus DECam positions),
  T-dwarf colours and no Gaia counterpart.
claim_type: new discovery
status: candidate
kind: brown-dwarf
moving: false
discoverer: Tim Lantin (@timlantin)
discovered_date: '2026-12-10'
viewer: data-plot
coords:
  ra_deg: {fl(A['v_ra2000']):.6f}
  dec_deg: {fl(A['v_dec2000']):.6f}
  epoch_mjd: {fl(A['v_jmjd']):.3f}
identifiers:
- CWISE J060802.26-314819.8
- WISEA J060802.26-314817.8
- VHS DR5 sourceID {A['v_sourceid']}
- 'second object: CWISE J133204.59-344018.1 (RA {fl(B['v_ra2000']):.6f}, Dec {fl(B['v_dec2000']):.6f} at MJD {fl(B['v_jmjd']):.3f}; VHS DR5 sourceID {B['v_sourceid']})'
images:
  cutout: null
  cutouts:
  - src: findings/assets/{FID}/vhs_j.webp
    label: VHS J · 2017-03-11
  - src: findings/assets/{FID}/ls_dr10_z.webp
    label: Legacy Surveys DR10 z · DECam stack, 2014–2020
  - src: findings/assets/{FID}/unwise_w2.webp
    label: unWISE W2 · coadd
  cutout_label: VHS J (2017.2), Legacy Surveys DR10 z, unWISE W2 · centred on the VHS position of CWISE J060802.26−314819.8 · N up, E left
  fov_arcsec: 30
  survey: legacy
  blink_surveys:
  - dss2
  - legacy
  - unwise
  scale_label: 5" (~{5 * pA['dist_pc']:.0f} AU at ~{pA['dist_pc']:.0f} pc, photometric distance)
  figure: findings/assets/{FID}/vetting_sheet.webp
  figure_caption: 'Vetting sheets for both candidates (40 arcsec, N up, E left). Circle: VHS J position. Cross: position expected
    at each survey''s nominal epoch from the CatWISE2020 motion. Nothing is visible in DSS2 red or 2MASS J at either position.'
summary_rows:
- label: CWISE J060802.26−314819.8
  value: J = {fl(A['v_japermag3']):.2f}, W2 = {fl(A['w2mpro_pm']):.2f}, W1−W2 = {pA['W1_W2']:.2f}, J−Ks ≈ {fl(A['v_japermag3']) - fl(A['v_ksapermag3']):.1f}
  dim: photometric type about {pA['spt_med']} ({pA['spt_range']}), about {pA['dist_pc']:.0f} pc ({pA['dist_range_pc']})
- label: its motion, WISE only (CatWISE2020)
  value: {cwtxt(A)}
  dim: {A['pm_snr']}σ total; 2010–2018
- label: its motion, VISTA + DECam only
  value: {pmtxt(aA)}
  dim: {aA['n_points']} positions on {aA['n_nights']} nights over {aA['span_yr']} yr; no WISE data
- label: CWISE J133204.59−344018.1
  value: J = {fl(B['v_japermag3']):.2f}, W2 = {fl(B['w2mpro_pm']):.2f}, W1−W2 = {pB['W1_W2']:.2f}, J−Ks = {fl(B['v_japermag3']) - fl(B['v_ksapermag3']):.2f}
  dim: photometric type about {pB['spt_med']} ({pB['spt_range']}), about {pB['dist_pc']:.0f} pc ({pB['dist_range_pc']})
- label: its motion, WISE only (CatWISE2020)
  value: {cwtxt(B)}
  dim: {B['pm_snr']}σ total; 2010–2018
- label: its motion, VISTA + DECam only
  value: {pmtxt(aB)}
  dim: {aB['n_points']} positions on {aB['n_nights']} nights over {aB['span_yr']} yr; no WISE data
- label: Gaia
  value: no DR3 source within 10″ of either
  dim: T dwarfs at these distances are far below Gaia's limit
- label: search
  value: {fin['confirmed_any']} motion-confirmed sources, {fin['in_literature']} already published, {fin['ctrl_confirmed_any']} control passes
  dim: {cov['total_area_vhs_b15_deg2']:.0f} deg² of VHS at Dec < −30°, |b| > 15°; reversed-motion control on the same {fin['n_stage3']} sources
viewer_data:
  export_pill: 'Offset along the direction of motion vs time: AllWISE, DECam, VISTA vs the CatWISE2020 motion'
  plot:
    mode: timeseries
    x_label: Epoch (year)
    y_label: Offset from the VHS position along the CatWISE motion direction (arcsec)
    series:
    - label: J0608−3148, CatWISE2020 motion ({S[lead]['mu'] * 1e3:.0f} mas/yr) drawn through the VHS position
      style: line
      color: '#64748b'
      points:
{ys(S[lead]['line'])}    - label: J0608−3148, AllWISE (2010.5)
      color: '#059669'
      points:
{ys(S[lead]['allwise'])}    - label: J0608−3148, DECam nights (NSC DR2)
      color: '#1d4ed8'
      points:
{ys(S[lead]['decam'])}    - label: J0608−3148, VHS J
      color: '#dc2626'
      points:
{ys(S[lead]['vhs'])}    - label: J1332−3440, CatWISE2020 motion ({S[other]['mu'] * 1e3:.0f} mas/yr) drawn through the VHS position
      style: line
      color: '#94a3b8'
      points:
{ys(S[other]['line'])}    - label: J1332−3440, AllWISE (2010.5)
      color: '#10b981'
      points:
{ys(S[other]['allwise'])}    - label: J1332−3440, DECam night (NSC DR2)
      color: '#60a5fa'
      points:
{ys(S[other]['decam'])}    - label: J1332−3440, VHS J
      color: '#f87171'
      points:
{ys(S[other]['vhs'])}reproduce:
  command: sh findings/code/{FID}/run_post.sh
  files:
""" + "".join("  - findings/code/%s/%s\n" % (FID, f) for f in files) + f"""  repo: null
  data_inputs: 'Public archives only: CatWISE2020 (IRSA TAP catwise_2020), VHS DR5, Gaia DR3, 2MASS PSC, NSC DR2 (object and
    meas), Legacy Surveys DR10, DES DR2 and AllWISE through the NOIRLab Astro Data Lab query service; UltracoolSheet v2.1.0;
    HiPS cutouts through CDS hips2fits. The per-box downloads are reduced to the tables committed here; raw rows are not committed.'
credit:
  observed_by: WISE / NEOWISE (NASA, JPL-Caltech, IPAC) and the CatWISE2020 team; VISTA Hemisphere Survey (ESO, VISTA, CASU/WFAU);
    DECam (CTIO Blanco, NSF NOIRLab) through the DES, DECaLS/Legacy Surveys and community programmes; ESA Gaia (DPAC); 2MASS; DSS2
  measured_by: Survey catalogue pipelines (CatWISE2020, VHS DR5, NOIRLab Source Catalog DR2, Legacy Surveys DR10, DES DR2, AllWISE);
    proper-motion fits and photometric typing by Tim Lantin with AI assistance (Claude Code)
  found_by: Tim Lantin (@timlantin), CatWISE2020 x VHS DR5 cross-match search for high-motion sources without Gaia counterparts,
    run with AI assistance (Claude Code)
data:
  survey: CatWISE2020, VHS DR5, NOIRLab Source Catalog DR2, Legacy Surveys DR10, DES DR2, AllWISE, Gaia DR3, 2MASS
  release: CatWISE2020 (IRSA catwise_2020); VHS DR5, NSC DR2, LS DR10, DES DR2, Gaia DR3, AllWISE, 2MASS PSC (NOIRLab Astro Data
    Lab); accessed 2026-12-10 UTC
  usage_rules: All public archive data. Image cutouts are from public HiPS surveys served by CDS (VISTA VHS, DESI Legacy Surveys
    DR10, unWISE, AllWISE, 2MASS, DSS2, DES DR2).
known_check:
  date: '2026-12-10'
  sources:
  - SIMBAD (CfA mirror TAP; cone along the proper-motion track 1995-2026)
  - UltracoolSheet v2.1.0 (Main and In Progress)
  - 'Local copies of literature tables, about 190,000 rows: Schneider+ 2026 Backyard Worlds (arXiv:2604.01323), Honaker+ 2026
    (arXiv:2612.08216), Cepeda-Arroita & Rebolo 2026 (arXiv:2611.37777), Kirkpatrick+ 2011-2024, Meisner+ 2020, Best+ 2018-2021,
    Schneider+ 2016/2023, Luhman 2014, Brooks+ 2024, Carnero Rosell+ 2019 and Dal Ponte+ 2023 (DES), Sarro+ 2023, Smart+ 2019'
  - 'VizieR all-catalogue cone, 8 arcsec (CfA / IDIA mirrors): J0608 {acs(lead)}; J1332 {acs(other)}'
  - SIMPLE Archive source list (GitHub SIMPLE-AstroDB/SIMPLE-db, 3,632 sources)
  - Gaia DR3 (10 arcsec), 2MASS PSC (10 arcsec)
  - Skydex findings and pull requests
  - 'arXiv API and web search by designation (no working positive control: not validated)'
  result: 'Neither object appears as a brown dwarf, ultracool dwarf or proper-motion object in any path whose positive control
    worked. CWISE J060802.26-314819.8 IS catalogued twice as an extragalactic candidate on colours alone: a photometric high-redshift
    quasar candidate (Ye+ 2024, J/ApJS/275/19, z_phot 6.2, probability 0.37) and a WISE AGN candidate (Assef+ 2018, J/ApJS/234/23);
    its 0.33 arcsec/yr motion rules that reading out. Not checked: NASA ADS full text, CDS Strasbourg (down; mirrors used),
    unpublished Backyard Worlds lists. NED lists the AllWISE entry of J0608 as an
    extragalactic object (2.4 arcsec, the 2010 position), consistent with the AGN-candidate catalogue above (redshift field not inspected).'
reported_to: not yet
---
"""
open(outp, "w").write(fm + open(os.path.join(res, "body_filled.md")).read())
print("written", outp)
