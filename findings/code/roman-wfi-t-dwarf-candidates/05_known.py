"""Catalogued ultracool dwarfs (and candidates) in and around each field: SIMBAD (Harvard mirror, TAP), The UltracoolSheet v2.0
(Zenodo 10.5281/zenodo.15802304), and VizieR tables through the Harvard mirror (asu-tsv): Zerjal+ 2026 Euclid Q1 photometric
UCDs (J/A+A/711/A37), Mohandasan+ 2026 (J/A+A/713/A245), dal Ponte+ 2023 DES Y6 UCDs (J/MNRAS/522/1951), Carnero Rosell+ 2019
DES Y3 L/T (J/MNRAS/489/5301), Kirkpatrick+ 2021 20-pc census (J/ApJS/253/7), Sarro+ 2023 Gaia DR3 UCDs (J/A+A/669/A139).
Each path is first exercised on a known object. Output: work/ucd/known/<field>_{simbad,ucs,viz_<cat>}.csv, known/controls.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import re
K = W + "/known"; os.makedirs(K, exist_ok=True)
F = pd.read_csv(W + "/fields.csv")
out = ["query date (UTC): " + time.strftime("%Y-%m-%d %H:%M", time.gmtime())]
VCATS = {"zerjal26": "J/A+A/711/A37/tablea3", "mohandasan26": "J/A+A/713/A245", "dalponte23": "J/MNRAS/522/1951", "carnero19": "J/MNRAS/489/5301",
         "kirkpatrick21": "J/ApJS/253/7", "sarro23": "J/A+A/669/A139"}


def simbad(ra, dec, r_deg):
    q = ("SELECT main_id, otype, ra, dec, pmra, pmdec, sp_type, plx_value FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %f, %f, %f)) = 1" % (ra, dec, r_deg))
    return tap_sync(SIMBAD, q, ctx="simbad_field", tries=2, timeout=180)


def vizier(cat, ra, dec, r_deg):
    b = http_get(VIZ, ctx="vizier_" + cat, timeout=180, tries=2, params={"-source": cat, "-c": "%.5f %+.5f" % (ra, dec), "-c.rd": "%.3f" % r_deg, "-out.all": "", "-out.max": "200000"})
    txt = b.decode("utf-8", "replace"); blocks = []
    lines = [l for l in txt.splitlines() if not l.startswith("#")]
    # one or more tables: header line, units line, dashes line, rows, blank
    i = 0; tabs = []
    while i < len(lines):
        if i + 2 < len(lines) and lines[i + 2].startswith("---"):
            hdr = lines[i].split("\t"); j = i + 3; rows = []
            while j < len(lines) and lines[j].strip(): rows.append(lines[j].split("\t")); j += 1
            tabs.append(pd.DataFrame([r for r in rows if len(r) == len(hdr)], columns=hdr)); i = j
        else: i += 1
    return (pd.concat(tabs, ignore_index=True) if tabs else pd.DataFrame()), ("#INFO" in txt or "#Table" in txt or len(tabs) > 0)


def isucd(sp, ot):
    sp = str(sp); ot = str(ot)
    return bool(re.match(r"\s*(sd|esd|d)?\s*(M[6-9]|L|T|Y)", sp)) or ot in ("BD*", "BD?", "LM*", "LM?")


# ---------------- controls ----------------
try:
    d = simbad(58.13250, -49.18317, 0.02); ok = d.main_id.astype(str).str.contains("J035231.80-491059").any()
    out.append("CONTROL SIMBAD (Harvard mirror): cone at WISEA J035231.80-491059.4 -> %d rows, object %s" % (len(d), "found" if ok else "NOT found")); sim_ok = ok
except Exception as e:
    out.append("CONTROL SIMBAD: FAILED %s" % str(e)[:120]); sim_ok = False
viz_ok = {}
for k, cat in VCATS.items():
    try:
        ra0, dec0 = {"zerjal26": (58.8, -49.4), "mohandasan26": (269.7, 66.0), "dalponte23": (58.8, -49.4), "carnero19": (40.0, -45.0), "kirkpatrick21": (58.13, -49.18), "sarro23": (58.8, -49.4)}[k]
        d, good = vizier(cat, ra0, dec0, 1.0); viz_ok[k] = len(d) > 0
        out.append("CONTROL VizieR (Harvard mirror) %s [%s]: cone of 1 deg at (%.2f, %.2f) -> %d rows -> %s" % (cat, k, ra0, dec0, len(d), "pass" if len(d) else "no rows (path not confirmed)"))
    except Exception as e:
        viz_ok[k] = False; out.append("CONTROL VizieR %s: FAILED %s" % (cat, str(e)[:120]))
U = pd.read_csv(W + "/ext/UltracoolSheet_Main.csv", low_memory=False)
U["ra"] = pd.to_numeric(U.ra_j2000_formula, errors="coerce"); U["dec"] = pd.to_numeric(U.dec_j2000_formula, errors="coerce")
ctl = U[U.name.astype(str).str.contains("0352") & U.name.astype(str).str.contains("4910")]
out.append("CONTROL UltracoolSheet v2.0: %d rows, %d with coordinates; WISEA J0352-4910 present: %s" % (len(U), U.ra.notna().sum(), "yes" if len(ctl) else "no"))

# ---------------- per field ----------------
summ = []
for _, f in F.iterrows():
    rec = dict(field=f.field)
    if sim_ok:
        try:
            d = simbad(f.ra, f.dec, f.radius_deg); d["ucd"] = [isucd(a, b) for a, b in zip(d.sp_type, d.otype)]
            d.to_csv(K + "/%s_simbad.csv" % f.field, index=False); rec["simbad_all"] = len(d); rec["simbad_ucd"] = int(d.ucd.sum())
        except Exception as e:
            rec["simbad_all"] = "not checked (%s)" % str(e)[:60]
    else: rec["simbad_all"] = "not checked (control failed)"
    s = sep_arcsec(U.ra, U.dec, f.ra, f.dec) / 3600; u = U[s < f.radius_deg]
    u[["name", "ra", "dec", "spt_opt", "spt_ir", "pmra_formula", "pmdec_formula", "plx_formula", "J_MKO", "H_MKO", "W1", "W2"]].to_csv(K + "/%s_ucs.csv" % f.field, index=False)
    rec["ucs"] = len(u)
    for k, cat in VCATS.items():
        if k == "mohandasan26" and not (f.dec > 60 and 255 < f.ra < 285): rec[k] = "outside catalogue area (EDF-N only)"; continue
        try:
            d, good = vizier(cat, f.ra, f.dec, f.radius_deg)
            if len(d): d.to_csv(K + "/%s_viz_%s.csv" % (f.field, k), index=False)
            rec[k] = len(d) if viz_ok.get(k) or len(d) else "0 rows (path not confirmed by control)"
        except Exception as e:
            rec[k] = "not checked (%s)" % str(e)[:60]
    summ.append(rec); print(rec, flush=True)
pd.DataFrame(summ).to_csv(K + "/summary.csv", index=False)
open(K + "/controls.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))
