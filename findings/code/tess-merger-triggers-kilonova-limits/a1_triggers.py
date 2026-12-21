# Round 4 angle A: merger-type triggers (Swift EE / merger-candidate long GRBs, Fermi GBM short 5-10 deg, Einstein Probe FXTs)
# and their TESS coverage (on silicon while the sector was running, 0..+10 d).
import json, glob, re, os, numpy as np, pandas as pd, pyvo, warnings
from astropy.time import Time
from astropy.coordinates import SkyCoord
import astropy.units as u
import tess_stars2px as tp
warnings.filterwarnings("ignore")
pass
orb = pd.read_csv("orbit_times.csv", comment="#")
orb["t0"] = Time(list(orb["Start of Orbit"])).mjd; orb["t1"] = Time(list(orb["End of Orbit"])).mjd
SEC = orb.groupby("Sector").agg(t0=("t0", "min"), t1=("t1", "max"))
def running(mjd):  # sectors observing at mjd .. mjd+10 (needs overlap with [t, t+10])
    return [int(s) for s, r in SEC.iterrows() if r.t0 <= mjd + 10 and r.t1 >= mjd]
def on_sil(ra, dec, secs):
    if not secs: return []
    o = tp.tess_stars2px_function_entry([0], [ra], [dec]); return sorted(set(int(v) for v in o[3] if int(v) in secs))
# --- GCN circulars
C = []
for f in glob.glob("gcn/archive.json/*.json"):
    j = json.load(open(f)); C.append((j.get("eventId") or "", j.get("subject", ""), j.get("body", ""), j.get("createdOn", 0), j.get("circularId")))
G = pd.DataFrame(C, columns=["ev", "subj", "body", "created", "cid"]); G["created_mjd"] = G.created / 86400000 + 40587
print("circulars", len(G), flush=True)
ee = set()
for ev, b, s in zip(G.ev, G.body, G.subj):
    t = (s + " " + b).lower()
    if ev.startswith("GRB") and ("extended emission" in t or "short grb with extended" in t or "merger origin" in t or "kilonova" in t):
        ee.add(ev.replace(" ", ""))
print("GRBs whose circulars mention extended emission / merger / kilonova:", len(ee), flush=True)
rows = []
sw = pd.read_csv("./grb/swift_table.csv")
sw["t90"] = pd.to_numeric(sw["BAT T90 [sec]"], errors="coerce")
for _, r in sw.iterrows():
    g = str(r.GRB)
    if not g[:2].isdigit() or int(g[:2]) < 18: continue
    nm = "GRB" + g
    short = r.t90 < 2
    if short or nm not in ee: continue          # short ones were done in round 1; here: T90>=2 merger-type
    try:
        if isinstance(r["XRT RA (J2000)"], str) and ":" in r["XRT RA (J2000)"]:
            c = SkyCoord(r["XRT RA (J2000)"], r["XRT Dec (J2000)"], unit=(u.hourangle, u.deg)); err = 5 / 3600
        else:
            c = SkyCoord(float(str(r["BAT RA (J2000)"]).split()[0]) * u.deg, float(str(r["BAT Dec (J2000)"]).split()[0]) * u.deg); err = float(r["BAT 90% Error Radius [arcmin]"]) / 60
    except Exception: continue
    try: t = Time(f"20{g[:2]}-{g[2:4]}-{g[4:6]}T{r['Time [UT]']}").mjd
    except Exception: t = Time(f"20{g[:2]}-{g[2:4]}-{g[4:6]}T12:00:00").mjd
    rows.append(dict(cat="Swift merger-type (T90>=2, EE/merger in GCN)", name=nm, ra=c.ra.deg, dec=c.dec.deg, err_deg=err, t_mjd=t, t90=r.t90, z=r.Redshift))
# GRB 230307A (Fermi/GBM; JWST/Swift-XRT position)
rows.append(dict(cat="known merger GRB (control)", name="GRB230307A", ra=60.8584, dec=-75.3786, err_deg=1/3600, t_mjd=Time("2023-03-07T15:44:06").mjd, t90=35, z="0.065"))
# --- Fermi GBM short with 5<=err<10
s = pyvo.dal.TAPService("https://heasarc.gsfc.nasa.gov/xamin/vo/tap")
fe = s.run_sync("SELECT name,ra,dec,error_radius,trigger_time,t90 FROM fermigbrst WHERE t90 < 2 AND trigger_time > 58119 AND error_radius >= 5 AND error_radius < 10").to_table().to_pandas()
for r in fe.itertuples():
    tt = r.trigger_time
    try: t = float(tt)
    except Exception: t = Time(str(tt).strip()).mjd
    rows.append(dict(cat="Fermi GBM short, 5-10 deg", name=str(r.name).strip(), ra=r.ra, dec=r.dec, err_deg=r.error_radius, t_mjd=t, t90=r.t90, z=""))
# --- Einstein Probe transients from GCN
ep = G[G.ev.str.startswith("EP")]
pos_re = re.compile(r"R\.?A\.?\s*,?\s*(?:and\s*)?Dec\.?\s*(?:\(J2000\))?\s*[=:]\s*\(?\s*([0-9]{1,3}\.[0-9]+)\s*(?:deg)?\s*,\s*([-+]?[0-9]{1,2}\.[0-9]+)", re.I)
pos_re2 = re.compile(r"R\.?\s*A\.?\s*(?:\(J2000\))?\s*[=:]\s*([0-9]{1,3}\.[0-9]+)\s*(?:deg(?:rees)?)?\s*,?\s*(?:and\s*)?Dec(?:l|lination)?\.?\s*(?:\(J2000\))?\s*[=:]\s*([-+]?\s?[0-9]{1,2}\.[0-9]+)", re.I)
err_re = re.compile(r"(?:uncertainty|error|accuracy)[^.]{0,60}?([0-9]+(?:\.[0-9]+)?)\s*(arcmin|arcsec|\")", re.I)
time_re = re.compile(r"(20[2-3][0-9]-[01][0-9]-[0-3][0-9])[T ]([0-2][0-9]:[0-5][0-9]:[0-5][0-9](?:\.[0-9]+)?)")
ep = ep.assign(evl=ep.ev.str.replace(" ", "").str.lower())
for ev, grp in ep.sort_values("cid").groupby("evl"):
    best = None
    cmin = grp.created_mjd.min(); ts = []
    for b in grp.body:
        for d, h in time_re.findall(b):
            try:
                tt = Time(f"{d}T{h}").mjd
                if cmin - 3 <= tt <= cmin + 0.01: ts.append(tt)
            except Exception: pass
    t_trig = min(ts) if ts else cmin - 0.5
    for b, cm in zip(grp.body, grp.created_mjd):
        m = pos_re.search(b) or pos_re2.search(b)
        if not m: continue
        e = err_re.search(b[m.start():m.start() + 600]) or err_re.search(b)
        er = (float(e.group(1)) / (60 if e.group(2).lower() == "arcmin" else 3600)) if e else 3 / 60
        t = t_trig
        cand = (er, float(m.group(1)), float(m.group(2).replace(' ','')), t)
        if best is None or er < best[0]: best = cand
    if best and best[0] < 10 / 60:
        rows.append(dict(cat="Einstein Probe FXT", name=ev, ra=best[1], dec=best[2], err_deg=best[0], t_mjd=best[3], t90=np.nan, z=""))
T = pd.DataFrame(rows)
T["sectors_running"] = [running(t) for t in T.t_mjd]
T["tess_sectors"] = [on_sil(a, d, s) for a, d, s in zip(T.ra, T.dec, T.sectors_running)]
T["tess"] = T.tess_sectors.str.len() > 0
T.to_csv("a1_triggers_all.csv", index=False)
print(T.groupby("cat").agg(n=("name", "size"), on_tess=("tess", "sum")).to_string())
print(T[T.tess][["cat", "name", "ra", "dec", "err_deg", "t_mjd", "t90", "z", "tess_sectors"]].round(4).to_string(index=False))
