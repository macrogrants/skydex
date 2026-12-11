#!/usr/bin/env python
"""ZZ Ceti candidate RLMCV 09-011245: known-object checks, each with a control query on a known object.
Cones around the Gaia DR3 position; read-only public services; generic client name.
Output: work/lmcvar/zz/known_checks.csv (one row per check), known_checks_rows.txt (returned rows)
usage (project root): python code/lmcvar/24_zz_known.py"""
import os, sys, io, time, subprocess, requests, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V, extcat
ZZ = os.path.join(V.W, "zz"); RA, DEC = 80.213946, -69.197669; H = {"User-Agent": "python-catalog-client"}
VIZ = "https://vizier.idia.ac.za/viz-bin/asu-tsv"; rows = []; txt = open(os.path.join(ZZ, "known_checks_rows.txt"), "w")
now = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def viz(src, ra, dec, rad):
    r = requests.get(VIZ, params={"-source": src, "-c": "%.6f %.6f" % (ra, dec), "-c.rs": rad, "-out.add": "_r", "-out.max": 50, "-sort": "_r"}, headers=H, timeout=120)
    lines = [l for l in r.text.splitlines() if l and not l.startswith("#")]
    return r.status_code, lines[3:] if len(lines) > 3 else [], (lines[0] if lines else "")


def add(name, service, radius, n, nearest, control, ok, note=""):
    rows.append(dict(utc=now(), check=name, service=service, radius_arcsec=radius, n_within=n, nearest=nearest, control=control, control_ok=ok, note=note)); print(rows[-1], flush=True)


# controls: Ross 548 = ZZ Cet (24.0567, -11.3425) for white-dwarf and variable-star tables; an LMC OGLE RR Lyrae for the LMC tables
CTL = (24.0567, -11.3425)
for name, src, rad, ctl, crad in [("AAVSO VSX", "B/vsx/vsx", 10, CTL, 10), ("Gaia EDR3 white dwarfs (Gentile Fusillo 2021)", "J/MNRAS/508/3877/maincat", 10, CTL, 10),
                                  ("Gaia DR2 white dwarfs (Gentile Fusillo 2019)", "J/MNRAS/482/4570/gaia2wd", 10, CTL, 10),
                                  ("MACHO variables", "II/247/machovar", 5, (80.8958, -69.2292), 60), ("EROS-2 periodic variables (Kim 2014)", "J/A+A/566/A43", 5, (80.5, -69.5), 120),
                                  ("Magellanic Clouds Photometric Survey (Zaritsky 2004)", "J/AJ/128/1606/lmc", 3, (80.5, -69.5), 30), ("SkyMapper DR4", "II/379/smssdr4", 3, (80.5, -69.5), 30),
                                  ("VMC DR4", "II/351/vmc_dr4", 3, (80.5, -69.5), 30), ("2MASS", "II/246/out", 3, (80.5, -69.5), 60), ("IRSF Magellanic Clouds (Kato 2007)", "II/288/out", 3, (80.5, -69.5), 30),
                                  ("GALEX GR6+7 (Bianchi 2017)", "II/335/galex_ais", 5, CTL, 10), ("Gaia DR3 (mirror)", "I/355/gaiadr3", 3, CTL, 5)]:
    try:
        sc, got, head = viz(src, RA, DEC, rad); sc2, cg, _ = viz(src, ctl[0], ctl[1], crad)
        txt.write("== %s (%s) target cone %g arcsec\n%s\n%s\n" % (name, src, rad, head, "\n".join(got)))
        add(name, "vizier.idia.ac.za:" + src, rad, len(got), got[0].split("\t")[0] if got else "", "%d rows at control position (%.4f %.4f, %g arcsec)" % (len(cg), ctl[0], ctl[1], crad), len(cg) > 0, "" if sc == 200 else "HTTP %d" % sc)
    except Exception as e:
        add(name, "vizier.idia.ac.za:" + src, rad, -1, "", "", False, "FAILED " + repr(e)[:100])
# SIMBAD TAP
def simbad(ra, dec, rad):
    q = "SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',%.6f,%.6f))*3600 AS sep FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f)) ORDER BY sep" % (ra, dec, ra, dec, rad / 3600)
    r = requests.post("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=H, timeout=120)
    return pd.read_csv(io.StringIO(r.text)) if r.status_code == 200 else None
try:
    s = simbad(RA, DEC, 20); c = simbad(CTL[0], CTL[1], 10)
    txt.write("== SIMBAD 20 arcsec\n%s\n" % s.to_string())
    add("SIMBAD", "simbad.cfa.harvard.edu TAP", 20, int((s.sep < 5).sum()), "%s (%s) at %.1f arcsec" % (s.main_id.iloc[0], s.otype.iloc[0], s.sep.iloc[0]) if len(s) else "none within 20", "control: %s" % (c.main_id.iloc[0] if len(c) else "nothing"), len(c) > 0)
except Exception as e:
    add("SIMBAD", "simbad.cfa.harvard.edu TAP", 20, -1, "", "", False, "FAILED " + repr(e)[:100])
# AAVSO VSX API directly
try:
    def vsx(ra, dec, rad):
        r = requests.get("https://vsx.aavso.org/index.php", params={"view": "api.list", "ra": ra, "dec": dec, "radius": rad / 3600, "format": "json"}, headers=H, timeout=120)
        return r.json().get("VSXObjects", {}) if r.status_code == 200 else None
    a = vsx(RA, DEC, 10); c = vsx(CTL[0], CTL[1], 10); na = len(a.get("VSXObject", [])) if a else 0; nc = len(c.get("VSXObject", [])) if c else 0
    txt.write("== VSX API 10 arcsec\n%s\n" % a)
    add("AAVSO VSX (API)", "vsx.aavso.org", 10, na, "", "control: %s" % (c["VSXObject"][0]["Name"] if nc else "nothing"), nc > 0)
except Exception as e:
    add("AAVSO VSX (API)", "vsx.aavso.org", 10, -1, "", "", False, "FAILED " + repr(e)[:100])
# local copies used for the catalogue cross-match (OGLE-III/IV variables, EROS-2, MACHO, Gaia DR3 variables, VMC, SIMBAD, VSX): nearest row of each
E = pd.read_parquet(os.path.join(V.W, "ext", "ext_all.parquet")) if os.path.exists(os.path.join(V.W, "ext", "ext_all.parquet")) else extcat.load_all()
cd = np.cos(np.radians(DEC)); E["sep"] = np.hypot((E.ra - RA) * cd, E.dec - DEC) * 3600
for cat, g in E.groupby("cat"):
    j = g.sep.idxmin(); add("local copy: " + cat, "see work/lmcvar/ext/query_log.csv", 5, int((g.sep < 5).sum()), "%s (%s) at %.1f arcsec" % (g.name[j], g.vtype[j], g.sep[j]), "path confirmed on OGLE-LMC-RRLYR-12118 in step 9", True)
# Skydex index and Transient Name Server mirror
py = sys.executable
for name, cmd, ctl in [("Skydex position index", [py, "code/skydex/match.py", "%.6f" % RA, "%.6f" % DEC, "30"], [py, "code/skydex/match.py", "80.612182", "-69.342433", "5"]),
                       ("Transient Name Server (Fink mirror)", [py, "code/skydex/tns_mirror.py", "cone", "%.6f" % RA, "%.6f" % DEC, "30"], [py, "code/skydex/tns_mirror.py", "cone", "263.03981", "73.05540", "10"])]:
    a = subprocess.run(cmd, capture_output=True, text=True, cwd=V.ROOT); c = subprocess.run(ctl, capture_output=True, text=True, cwd=V.ROOT)
    txt.write("== %s\n%s\n-- control\n%s\n" % (name, a.stdout[-1500:], c.stdout[-1500:]))
    add(name, " ".join(cmd[1:2]), 30, -2, a.stdout.strip().splitlines()[-1][:160] if a.stdout.strip() else a.stderr[-160:], c.stdout.strip().splitlines()[-1][:160] if c.stdout.strip() else "", bool(c.stdout.strip()))
pd.DataFrame(rows).to_csv(os.path.join(ZZ, "known_checks.csv"), index=False); txt.close()
