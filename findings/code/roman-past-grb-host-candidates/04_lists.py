"""Parse the downloaded burst position lists into one table of positions (one row per burst per source).

Sources (all public, fetched without an account; dates in work/grb/raw/fetch_log.txt):
  swift   Swift GRB table text export  swift.gsfc.nasa.gov/archive/grb_table  (BAT, XRT, UVOT positions)
  ukssdc  UKSSDC XRT position list     www.swift.ac.uk/xrt_positions
  greiner J. Greiner's table           www.mpe.mpg.de/~jcg/grbgen.html  (coarse: RA to 1 s, Dec to 1 arcmin)
  heasarc HEASARC TAP tables swiftgrb (XRT, UVOT, optical transient positions), grbcat (+ afterglow flag)
Outputs: work/grb/positions_lists.csv  (src, grb, kind, ra, dec, err_arcsec, conf, t0_iso, extra)
Run    : .venv/bin/python -I code/grb/04_lists.py
"""
import os, re, sys, html, json
import numpy as np, pandas as pd
R = "the project root/work/grb"; rows = []


def sex(ra, dec):
    """'09:19:36.85', '12:38:16.3' or with h m s / d ' "  -> degrees"""
    a = [float(x) for x in re.findall(r"[\d.]+", ra)]; d = [float(x) for x in re.findall(r"[\d.]+", dec)]
    if len(a) < 2 or len(d) < 2: return np.nan, np.nan
    a += [0.0] * (3 - len(a)); d += [0.0] * (3 - len(d))
    sg = -1.0 if dec.strip().startswith(("-", "\u2212")) else 1.0
    return 15.0 * (a[0] + a[1] / 60 + a[2] / 3600), sg * (d[0] + d[1] / 60 + d[2] / 3600)


def fl(x):
    try: return float(str(x).strip())
    except Exception: return np.nan


def grbdate(name, tm=""):
    m = re.match(r"(\d\d)(\d\d)(\d\d)", name)
    if not m: return ""
    yy = int(m.group(1)); y = 1900 + yy if yy > 80 else 2000 + yy
    return "%04d-%s-%s%s" % (y, m.group(2), m.group(3), ("T" + tm) if re.match(r"\d\d:\d\d:\d\d", tm or "") else "")


# ---- Swift table
t = pd.read_csv(os.path.join(R, "raw/swift_table/grb_table.txt"), sep="\t", dtype=str, keep_default_na=False, encoding="latin-1", quoting=3)
c = list(t.columns); print("swift", len(t))
for r in t.itertuples(index=False):
    d = dict(zip(c, r)); g = d["GRB"]; t0 = grbdate(g, d["Time [UT]"])
    ex = dict(t90=d["BAT T90 [sec]"], z=d["Redshift"], host=d["Host Galaxy"], other=d["Other Observatory Detections"][:300], uvot=d["UVOT Magnitude"], refs=d["References"][:300], comments=d["Comments"][:200])
    exj = json.dumps(ex)
    if np.isfinite(fl(d["BAT RA (J2000)"])) and np.isfinite(fl(d["BAT Dec (J2000)"])):
        rows.append(("swift", g, "BAT", fl(d["BAT RA (J2000)"]), fl(d["BAT Dec (J2000)"]), 60 * fl(d["BAT 90% Error Radius [arcmin]"]), 0.9, t0, exj))
    a, b = sex(d["XRT RA (J2000)"], d["XRT Dec (J2000)"])
    if np.isfinite(a): rows.append(("swift", g, "XRT", a, b, fl(d["XRT 90% Error Radius [arcsec]"]), 0.9, t0, exj))
    a, b = sex(d["UVOT RA (J2000)"], d["UVOT Dec (J2000)"])
    if np.isfinite(a): rows.append(("swift", g, "UVOT", a, b, fl(d["UVOT 90% Error Radius [arcsec]"]), 0.9, t0, exj))
# ---- UKSSDC XRT positions
s = open(os.path.join(R, "raw/xrt_pos/index.html"), encoding="utf-8", errors="replace").read()
n = 0
for m in re.finditer(r"<tr[^>]*><td headers='grb'>(.*?)</td><td headers='seq'>.*?</td><td headers='RA'>(.*?)</td><td headers='dec'>(.*?)</td><td headers='err'>(.*?)</td><td headers='source'>(.*?)</td></tr>", s, re.S):
    g = re.sub(r"<[^>]+>", "", m.group(1)).strip(); ra = html.unescape(m.group(2)); de = html.unescape(m.group(3)); src = re.sub(r"<[^>]+>", "", m.group(5)).strip()
    a, b = sex(ra, de); gg = re.sub(r"^GRB\s*", "", g)
    if np.isfinite(a): rows.append(("ukssdc", gg, "XRT-" + src, a, b, fl(m.group(4)), 0.9, grbdate(gg), "")); n += 1
print("ukssdc", n)
# ---- Greiner
s = open(os.path.join(R, "raw/greiner/grbgen.html"), encoding="latin-1").read()
s = re.sub(r"<!--.*?-->", "", s, flags=re.S); n = 0
for r in re.split(r"(?i)<tr[^>]*>", s)[1:]:
    td = [html.unescape(re.sub(r"<[^>]+>", " ", x)).replace("\xa0", " ").strip() for x in re.findall(r"(?is)<td[^>]*>(.*?)</td>", r)]
    if len(td) < 10 or not re.match(r"\d{6}", td[0]): continue
    m = re.match(r"\s*(\d+)\s*h\s*(\d+)\s*m\s*([\d.]+)\s*s\s*([+\-\u2212]?)\s*(\d+)\s*°\s*([\d.]+)", td[1].replace("\n", " "))
    if not m: continue
    a = 15 * (float(m.group(1)) + float(m.group(2)) / 60 + float(m.group(3)) / 3600); b = (float(m.group(5)) + float(m.group(6)) / 60) * (-1 if m.group(4) in ("-", "\u2212") else 1)
    err = td[2]; e1 = fl(re.split(r"[*x]", err)[0]) if err else np.nan      # arcmin (radius or box side)
    ex = json.dumps(dict(err=err, inst=td[3], ipn=td[4], XA=td[5], OT=td[6], RA=td[7], z=td[9]))
    rows.append(("greiner", td[0], "coarse", a, b, 60 * e1 if np.isfinite(e1) else np.nan, np.nan, grbdate(td[0]), ex)); n += 1
print("greiner", n)
# ---- HEASARC swiftgrb
t = pd.read_csv(os.path.join(R, "raw/heasarc/swiftgrb.csv"), low_memory=False); n = 0
for r in t.itertuples(index=False):
    g = str(r.name).replace("GRB", "").strip(); t0 = grbdate(g)
    for k, ra, de, er in (("XRT", r.xrt_ra, r.xrt_dec, r.xrt_pos_err), ("UVOT", r.uvot_ra, r.uvot_dec, r.uvot_pos_err), ("OT", r.ot_ra, r.ot_dec, r.ot_pos_err)):
        if np.isfinite(fl(ra)) and np.isfinite(fl(de)): rows.append(("heasarc_swiftgrb", g, k, fl(ra), fl(de), fl(er), np.nan, t0, json.dumps(dict(z=str(r.redshift), gal=str(r.galaxy_name))))); n += 1
print("heasarc swiftgrb", n)
# ---- HEASARC grbcat circles with afterglow flag or small regions
t = pd.read_csv(os.path.join(R, "raw/heasarc/grbcat.csv"), low_memory=False); n = 0
for r in t.itertuples(index=False):
    if np.isfinite(fl(r.ra)) and np.isfinite(fl(r.dec)):
        g = str(r.name).replace("GRB", "").strip()
        rows.append(("heasarc_grbcat", g, str(r.observatory), fl(r.ra), fl(r.dec), np.nan, np.nan, grbdate(g), json.dumps(dict(ag=str(r.afterglow_flag), region=str(r.region), flag=str(r.coord_flag), ref=str(r.reference)[:80])))); n += 1
print("heasarc grbcat", n)
P = pd.DataFrame(rows, columns=["src", "grb", "kind", "ra", "dec", "err_arcsec", "conf", "t0", "extra"])
P.to_csv(os.path.join(R, "positions_lists.csv"), index=False)
print(P.groupby(["src", "kind"]).size().to_string()); print(len(P), "rows;", P.grb.nunique(), "burst names")
