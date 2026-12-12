"""Novelty checks for a list of positions (name, ra, dec): is the object already catalogued?
Each source is queried with a positive control first; a source whose control fails is written as NOT CHECKED.
  SIMBAD (Harvard mirror, TAP), cone 5 arcsec           control: WISEA J035231.80-491059.4 at its catalogue position
  Gaia DR3 (ESA archive, TAP), cone 2 arcsec            control: Gaia source at 58.43279, -49.25177 (TYC 8070-1475-1)
  CatWISE2020 (IRSA, TAP), cone 4 arcsec                control: the T7 dwarf (W2 ~ 15.3)
  Euclid Q1 MER catalogue (IRSA, TAP), cone 1.5 arcsec  control: the T7 dwarf; returns fluxes and errors in VIS, Y, J, H
  Euclid DR1 MER deep-survey catalogue (IRSA, TAP), cone 1.5 arcsec; control: the T7 dwarf
  VizieR (Harvard mirror): Zerjal+ 2026 Euclid Q1 UCD candidates (J/A+A/711/A37/tablea3), dal Ponte+ 2023 (J/MNRAS/522/1951),
      Carnero Rosell+ 2019 (J/MNRAS/489/5301), Mohandasan+ 2026 (J/A+A/713/A245), cone 3 arcsec; control per table as in 05_known.py
  UltracoolSheet v2.0 (local copy from Zenodo), cone 10 arcsec; control: table loads with > 3000 rows
  Skydex index (work/skydex_index/positions.csv, refreshed by code/skydex/build_index.py), cone 10 arcsec
  the proper-motion search's lists in this project (work/pm/edfs1062/candidates.csv and the published batch), cone 2 arcsec
  Euclid DR1 MER wide-survey catalogue (IRSA, TAP), cone 1.5 arcsec; control: a cone at a covered field centre
The three Euclid catalogues are queried only for fields where a cone of 0.1 deg at the field centre returned a row
(work/ucd/ext/euclid_coverage.csv, written by 34_euclid_coverage.py); elsewhere the entry reads "no coverage".
usage: 32_novelty.py <positions.csv> <out_prefix> [part n_parts]      positions part::n_parts only, output <out_prefix>_part<k>
       32_novelty.py --merge <out_prefix> <part_prefix> [<part_prefix> ...]   concatenate parts (possibly of several runs)"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import glob
if sys.argv[1] == "--merge":
    pref = sys.argv[2]; parts = sys.argv[3:]; n = len(parts)
    pd.concat([pd.read_csv(q + ".csv") for q in parts], ignore_index=True).to_csv(pref + ".csv", index=False)
    for suf in ("_euclid_q1.csv", "_euclid_dr1_deep.csv", "_euclid_dr1_wide.csv"):
        fs = [q + suf for q in parts if os.path.exists(q + suf)]
        if fs: pd.concat([pd.read_csv(f, low_memory=False) for f in fs], ignore_index=True).to_csv(pref + suf, index=False)
    txt = [open(q + "_controls.txt").read() for q in parts]; bad = [l for t in txt for l in t.splitlines() if "FAILED" in l]
    dates = sorted(set(l for t in txt for l in t.splitlines() if l.startswith("query date")))
    open(pref + "_controls.txt", "w").write(txt[0] + "(%d parts, each run with its own controls; %s to %s; failed controls in any part: %s)\n" % (n, dates[0], dates[-1], "; ".join(bad) if bad else "none"))
    print(open(pref + "_controls.txt").read()); sys.exit()
C = pd.read_csv(sys.argv[1]); pref = sys.argv[2]
if len(sys.argv) > 4: C = C.iloc[int(sys.argv[3])::int(sys.argv[4])].reset_index(drop=True); pref += "_part" + sys.argv[3]
COV = pd.read_csv(W + "/ext/euclid_coverage.csv").set_index("field") if os.path.exists(W + "/ext/euclid_coverage.csv") else None
def covered(c, col):
    if COV is None or "field" not in c or c["field"] not in COV.index: return True
    v = COV.loc[c["field"], col]; return not (str(v) == "0")
T7 = (58.1325, -49.183167); ctl = ["query date (UTC): " + time.strftime("%Y-%m-%d %H:%M", time.gmtime())]; res = {n: {} for n in C.name}


def cone(url, table, rac, decc, r, cols="*", ra="ra", dec="dec", ctx=""):
    q = "SELECT %s FROM %s WHERE CONTAINS(POINT('ICRS', %s, %s), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (cols, table, ra, dec, rac, decc, r / 3600.0)
    return tap_sync(url, q, ctx=ctx, timeout=90, tries=2)


def run(label, control, query, fmt, cov=None):
    """control() -> (ok, text); query(ra, dec) -> DataFrame; fmt(df) -> short string"""
    try: ok, txt = control()
    except Exception as ex: ok, txt = False, "control query failed: " + repr(ex)[:150]
    ctl.append("CONTROL %s: %s -> %s" % (label, txt, "pass" if ok else "FAILED")); print(ctl[-1], flush=True)
    for _, c in C.iterrows():
        if cov is not None and not covered(c, cov): res[c["name"]][label] = "no coverage"; continue
        if not ok: res[c["name"]][label] = "NOT CHECKED (control failed)"; continue
        try:
            d = query(c.ra, c.dec); res[c["name"]][label] = fmt(d) if len(d) else "none"
        except Exception as ex: res[c["name"]][label] = "NOT CHECKED (query failed: %s)" % repr(ex)[:60]
    return ok


# ---- SIMBAD ----
def c_simbad():
    d = cone(SIMBAD, "basic", T7[0], T7[1], 10, "main_id, otype, sp_type, ra, dec", ctx="simbad_control")
    return bool(d.main_id.astype(str).str.contains("J035231.80-491059.4").any()), "cone 10 arcsec at the T7 dwarf returned %d rows (%s)" % (len(d), "; ".join(d.main_id.astype(str)))
run("simbad_5as", c_simbad, lambda r, d: cone(SIMBAD, "basic", r, d, 5, "main_id, otype, sp_type, ra, dec", ctx="simbad"), lambda d: "; ".join("%s [%s %s]" % (a, b, c) for a, b, c in zip(d.main_id, d.otype, d.sp_type)))


# ---- Gaia DR3 ----
def c_gaia():
    d = cone(GAIA, "gaiadr3.gaia_source", 58.43279, -49.25177, 3, "source_id, ra, dec, phot_g_mean_mag, pmra, pmdec", ctx="gaia_control")
    return len(d) >= 1, "cone 3 arcsec at TYC 8070-1475-1 returned %d rows (G = %s)" % (len(d), ", ".join("%.2f" % v for v in d.phot_g_mean_mag))
run("gaia_dr3_2as", c_gaia, lambda r, d: cone(GAIA, "gaiadr3.gaia_source", r, d, 2, "source_id, ra, dec, phot_g_mean_mag, parallax, pmra, pmdec", ctx="gaia"), lambda d: "; ".join("Gaia DR3 %d G=%.2f" % (a, b) for a, b in zip(d.source_id, d.phot_g_mean_mag)))


# ---- CatWISE2020 ----
def c_cw():
    d = cone(IRSA, "catwise_2020", T7[0], T7[1], 6, "source_name, ra, dec, w1mpro_pm, w2mpro_pm, pmra, pmdec, sigpmra, sigpmdec", ctx="catwise_control")
    return len(d) >= 1, "cone 6 arcsec at the T7 dwarf returned %d rows (%s)" % (len(d), "; ".join("%s W1=%.2f W2=%.2f pm=(%.0f,%.0f) mas/yr" % (a, b, c, 1e3 * e, 1e3 * f) for a, b, c, e, f in zip(d.source_name, d.w1mpro_pm, d.w2mpro_pm, d.pmra, d.pmdec)))
run("catwise2020_4as", c_cw, lambda r, d: cone(IRSA, "catwise_2020", r, d, 4, "source_name, ra, dec, w1mpro_pm, w2mpro_pm, w1snr_pm, w2snr_pm, pmra, pmdec", ctx="catwise"),
    lambda d: "; ".join("%s W1=%.2f W2=%.2f (S/N %.0f, %.0f)" % (a, b, c, e, f) for a, b, c, e, f in zip(d.source_name, d.w1mpro_pm, d.w2mpro_pm, d.w1snr_pm, d.w2snr_pm)))

# ---- Euclid Q1 MER ----
ECOLS = "object_id, ra, dec, vis_det, flux_vis_psf, fluxerr_vis_psf, flux_y_templfit, fluxerr_y_templfit, flux_j_templfit, fluxerr_j_templfit, flux_h_templfit, fluxerr_h_templfit, point_like_prob, spurious_flag, det_quality_flag"
eu = []


def c_eu():
    d = cone(IRSA, "euclid_q1_mer_catalogue", T7[0], T7[1], 4, ECOLS, ctx="euclid_control")
    return len(d) >= 1, "cone 4 arcsec at the T7 dwarf returned %d rows (H flux %s microJy)" % (len(d), ", ".join("%.2f" % v for v in d.flux_h_templfit))


def q_eu(r, d_):
    d = cone(IRSA, "euclid_q1_mer_catalogue", r, d_, 1.5, ECOLS, ctx="euclid"); d["q_ra"] = r; d["q_dec"] = d_; eu.append(d); return d
run("euclid_q1_mer_1.5as", c_eu, q_eu, lambda d: "; ".join("%d sep %.2f\" vis_det %d H=%.2f" % (a, sep_arcsec(b, c, e, f), g, 23.9 - 2.5 * np.log10(h) if h > 0 else np.nan) for a, b, c, e, f, g, h in zip(d.object_id, d.ra, d.dec, d.q_ra, d.q_dec, d.vis_det, d.flux_h_templfit)), cov="q1")
if eu: pd.concat(eu, ignore_index=True).to_csv(pref + "_euclid_q1.csv", index=False)
# ---- Euclid DR1 MER, deep survey (all columns kept: deeper VIS, Y, J, H and external DECam fluxes for the SED) ----
eu1 = []


def c_eu1():
    d = cone(IRSA, "euclid_dr1_mer_catalogue_deep_survey", T7[0], T7[1], 4, "*", ctx="euclid_dr1_control")
    return len(d) >= 1, "cone 4 arcsec at the T7 dwarf returned %d rows (H flux %s microJy)" % (len(d), ", ".join("%.2f" % v for v in d.flux_h_templfit))


def q_eu1(r, d_):
    d = cone(IRSA, "euclid_dr1_mer_catalogue_deep_survey", r, d_, 1.5, "*", ctx="euclid_dr1"); d["q_ra"] = r; d["q_dec"] = d_; eu1.append(d); return d
run("euclid_dr1_deep_1.5as", c_eu1, q_eu1, lambda d: "; ".join("%d sep %.2f\" vis_det %d H=%.2f" % (a, sep_arcsec(b, c, e, f), g, 23.9 - 2.5 * np.log10(h) if h > 0 else np.nan) for a, b, c, e, f, g, h in zip(d.object_id, d.ra, d.dec, d.q_ra, d.q_dec, d.vis_det, d.flux_h_templfit)), cov="dr1_deep")
if eu1: pd.concat(eu1, ignore_index=True).to_csv(pref + "_euclid_dr1_deep.csv", index=False)
# ---- Euclid DR1 MER, wide survey ----
eu2 = []; WCOLS = "object_id, ra, dec, vis_det, flux_vis_psf, fluxerr_vis_psf, point_like_prob, spurious_flag, det_quality_flag, " + ", ".join("flux_%s_templfit, fluxerr_%s_templfit, flux_%s_2fwhm_aper, fluxerr_%s_2fwhm_aper" % (b_, b_, b_, b_) for b_ in "yjh")
wc = None
if COV is not None:
    k = [f for f in COV.index if str(COV.loc[f, "dr1_wide"]) not in ("0", "nan") and not str(COV.loc[f, "dr1_wide"]).startswith("NOT")]
    if k: Fd_ = pd.read_csv(W + "/fields.csv").set_index("field"); wc = (k[0], float(Fd_.loc[k[0], "ra"]), float(Fd_.loc[k[0], "dec"]))


def c_eu2():
    if wc is None: return False, "no field with wide-survey coverage in euclid_coverage.csv"
    d = tap_sync(IRSA, "SELECT TOP 5 object_id FROM euclid_dr1_mer_catalogue_wide_survey WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.5f, %.5f, 0.02)) = 1" % (wc[1], wc[2]), ctx="euclid_dr1_wide_control", timeout=120, tries=2)
    return len(d) >= 1, "cone 0.02 deg at the centre of %s returned %d rows (TOP 5)" % (wc[0], len(d))


def q_eu2(r, d_):
    d = cone(IRSA, "euclid_dr1_mer_catalogue_wide_survey", r, d_, 1.5, WCOLS, ctx="euclid_dr1_wide"); d["q_ra"] = r; d["q_dec"] = d_; eu2.append(d); return d
if wc is not None:
    run("euclid_dr1_wide_1.5as", c_eu2, q_eu2, lambda d: "; ".join("%d sep %.2f\" vis_det %d" % (a, sep_arcsec(b, c, e, f), g) for a, b, c, e, f, g in zip(d.object_id, d.ra, d.dec, d.q_ra, d.q_dec, d.vis_det)), cov="dr1_wide")
    if eu2: pd.concat(eu2, ignore_index=True).to_csv(pref + "_euclid_dr1_wide.csv", index=False)
else:
    for n_ in res: res[n_]["euclid_dr1_wide_1.5as"] = "no coverage"

# ---- VizieR tables (Harvard mirror) ----
VT = [("zerjal26", "J/A+A/711/A37/tablea3", (58.80, -49.40)), ("dalponte23", "J/MNRAS/522/1951", (58.80, -49.40)), ("carnero19", "J/MNRAS/489/5301", (40.0, -45.0)), ("mohandasan26", "J/A+A/713/A245", (269.7, 66.0))]


def viz(cat, r, d, rad_arcsec):
    b = http_get(VIZ, ctx="vizier_" + cat, timeout=180, tries=2, params={"-source": cat, "-c": "%.6f %+.6f" % (r, d), "-c.rd": "%.6f" % (rad_arcsec / 3600.0), "-out.all": "", "-out.max": "200000"})
    lines = [l for l in b.decode("utf-8", "replace").splitlines() if not l.startswith("#")]; i = 0; tabs = []
    while i < len(lines):          # one or more tables: header line, units line, dashes line, rows, blank
        if i + 2 < len(lines) and lines[i + 2].startswith("---"):
            hdr = lines[i].split("\t"); k = i + 3; rows = []
            while k < len(lines) and lines[k].strip(): rows.append(lines[k].split("\t")); k += 1
            tabs.append(pd.DataFrame([r_ for r_ in rows if len(r_) == len(hdr)], columns=hdr)); i = k
        else: i += 1
    return pd.concat(tabs, ignore_index=True) if tabs else pd.DataFrame()


for lab, cat, cpos in VT:
    run("vizier_%s_3as" % lab, lambda cat=cat, cpos=cpos: (lambda d: (len(d) > 0, "%s cone of 1 deg at (%.2f, %.2f) -> %d rows" % (cat, cpos[0], cpos[1], len(d))))(viz(cat, cpos[0], cpos[1], 3600)),
        lambda r, d, cat=cat: viz(cat, r, d, 3), lambda d: "%d row(s): %s" % (len(d), "; ".join(" ".join(str(v).strip() for v in row[:4]) for row in d.values[:3])))

# ---- local tables ----
U = pd.read_csv(W + "/ext/UltracoolSheet_Main.csv", low_memory=False); ur = pd.to_numeric(U.ra_j2000_formula, errors="coerce"); ud = pd.to_numeric(U.dec_j2000_formula, errors="coerce")
ctl.append("CONTROL UltracoolSheet v2.0 (local): %d rows with coordinates -> %s" % (np.isfinite(ur).sum(), "pass" if np.isfinite(ur).sum() > 3000 else "FAILED"))
P = pd.read_csv(ROOT + "/work/skydex_index/positions.csv"); ver = open(ROOT + "/work/skydex_index/VERSION.txt").read().split("\n")[0]
ctl.append("CONTROL Skydex index: %s; %d positions; nearest indexed position to the T7 dwarf: %.1f arcsec" % (ver, len(P), np.nanmin(sep_arcsec(P.ra_deg.values, P.dec_deg.values, T7[0], T7[1]))))
pmf = [f for f in [ROOT + "/work/pm/edfs1062/candidates.csv", ROOT + "/skydex/pm/edfs-pm-batch/edfs_candidates.csv", ROOT + "/work/pm/edfs1062/final_for_known.csv"] if os.path.exists(f)]
PM = pd.concat([pd.read_csv(f).assign(src=os.path.basename(f)) for f in pmf], ignore_index=True) if pmf else pd.DataFrame(dict(ra=[], dec=[], src=[]))
ctl.append("proper-motion search lists read: %s (%d rows)" % (", ".join(os.path.basename(f) for f in pmf), len(PM)))
for _, c in C.iterrows():
    s = sep_arcsec(ur.values, ud.values, c.ra, c.dec); k = np.where(s < 10)[0]
    res[c["name"]]["ultracoolsheet_10as"] = "; ".join("%s (%.1f\")" % (U.name.values[i], s[i]) for i in k) if len(k) else "none"
    s = sep_arcsec(P.ra_deg.values, P.dec_deg.values, c.ra, c.dec); k = np.where(s < 10)[0]
    res[c["name"]]["skydex_index_10as"] = "; ".join("%s (%.1f\")" % (P.iloc[i].get("id", P.iloc[i].iloc[0]), s[i]) for i in k[:5]) if len(k) else "none"
    if len(PM):
        s = sep_arcsec(PM.ra.values, PM.dec.values, c.ra, c.dec); k = np.where(s < 2)[0]
        res[c["name"]]["pm_search_lists_2as"] = "; ".join("%s in %s (%.2f\")" % (PM.name.values[i] if "name" in PM else i, PM.src.values[i], s[i]) for i in k) if len(k) else "none"
R = pd.DataFrame(res).T; R.index.name = "name"; R.to_csv(pref + ".csv")
open(pref + "_controls.txt", "w").write("\n".join(ctl) + "\n"); print("\n".join(ctl)); pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60); print(R.to_string())
