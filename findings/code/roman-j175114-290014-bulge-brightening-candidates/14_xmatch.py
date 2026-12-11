"""Catalogue checks for final candidates.  Every query path is first run on a control object that must match
(else the path is recorded as NOT CHECKED for all candidates).  Read-only public services, generic client name.
 SIMBAD (TAP; CDS, else the CfA mirror simbad.harvard.edu; 3")   control: V4459 Sgr position
 VSX (AAVSO VSX API, 3")                            control: V4459 Sgr
 Gaia DR3 source + variability flag (ESA TAP, 1")   control: a Gaia star found by a 60" cone at the first candidate
 Chandra CSC 2.1 / XMM 4XMM-DR13 / Swift 2SXPS (HEASARC TAP, 5")   control: Sgr A* region
 OGLE EWS 2026 / KMTNet 2026 event lists (local copies, 3"), OGLE OCVS + VSX/VIVACE local tables (2"; VIVACE and the
 local VSX copy cover only the six GBTDS fields), Skydex index (code/skydex/match.py, 10")
Usage: 14_xmatch.py candidates.csv out.csv      (candidates.csv: id, ra, dec)"""
import os, sys, io, re, time, subprocess, numpy as np, pandas as pd, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
H = {"User-Agent": "astro-catalog-client/1.0"}
TODAY = time.strftime("%Y-%m-%d")


def tap(url, q, timeout=90):
    for k in range(2):
        try:
            r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=H, timeout=timeout)
            if r.status_code == 200 and "\n" in r.text and "<" not in r.text[:5]:
                return pd.read_csv(io.StringIO(r.text))
        except Exception:
            pass
        time.sleep(3 + 3 * k)
    return None


def tap_vot(url, q, timeout=90):
    """TAP services that only return VOTable (HEASARC)."""
    from astropy.io.votable import parse_single_table
    for k in range(3):
        try:
            r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="votable", QUERY=q), headers=H, timeout=timeout)
            if r.status_code == 200 and 'value="OK"' in r.text[:2000]:
                return parse_single_table(io.BytesIO(r.content)).to_table().to_pandas()
        except Exception:
            pass
        time.sleep(3 + 3 * k)
    return None


SIMBAD_URLS = ["https://simbad.cds.unistra.fr/simbad/sim-tap/sync", "https://simbad.harvard.edu/simbad/sim-tap/sync"]      # CDS first, CfA mirror second


def simbad(ra, dec, r=3.0):
    for u in list(SIMBAD_URLS):
        t = _simbad(u, ra, dec, r)
        if t is not None:
            SIMBAD_URLS[:] = [u]          # keep using the endpoint that answered
            return t
    return None


def _simbad(url, ra, dec, r):
    return tap(url,
               f"SELECT main_id, otype, ra, dec, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r/3600})) = 1 ORDER BY sep")


def vsx(ra, dec, r=3.0):
    for k in range(3):
        try:
            x = requests.get("https://www.aavso.org/vsx/index.php", params={"view": "api.list", "ra": f"{ra:.6f}", "dec": f"{dec:.6f}", "radius": f"{r/3600:.6f}", "format": "json"}, headers=H, timeout=60)
            if x.status_code == 200:
                o = x.json().get("VSXObjects", {})          # an empty result comes back as a list
                v = o.get("VSXObject", []) if isinstance(o, dict) else []
                return pd.DataFrame(v if isinstance(v, list) else [v])
        except Exception:
            pass
        time.sleep(3)
    return None


def gaia(ra, dec, r=1.0):
    return tap("https://gea.esac.esa.int/tap-server/tap/sync",
               f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_variable_flag, DISTANCE(POINT('ICRS', ra, dec), POINT('ICRS', {ra}, {dec}))*3600 AS sep FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r/3600})) = 1 ORDER BY sep")


def heasarc(table, ra, dec, r=5.0):
    return tap_vot("https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync",
               f"SELECT name, ra, dec FROM {table} WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {r/3600})) = 1")


def fmt(d, cols, n=2):
    if d is None:
        return "FAILED"
    if len(d) == 0:
        return "no match"
    return "; ".join(" ".join(str(r[c]) for c in cols if c in d) for _, r in d.head(n).iterrows())


if __name__ == "__main__":
    C = pd.read_csv(sys.argv[1]); out = sys.argv[2]
    ctrl = {}
    t = simbad(266.15201, -29.0055, 5); ctrl["simbad"] = t is not None and len(t) > 0
    t = vsx(266.15201, -29.0055, 5); ctrl["vsx"] = t is not None and len(t) > 0
    t = tap("https://gea.esac.esa.int/tap-server/tap/sync", f"SELECT TOP 1 source_id, ra, dec FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {C.ra[0]}, {C.dec[0]}, {60/3600})) = 1")
    ctrl["gaia"] = t is not None and len(t) > 0
    if ctrl["gaia"]:
        g = gaia(float(t.ra[0]), float(t.dec[0])); ctrl["gaia"] = g is not None and len(g) > 0
    HT = {"chandra_csc": "csc", "xmm_4xmm": "xmmssc", "swift_2sxps": "swift2sxps"}
    for lab, tb in HT.items():
        t = heasarc(tb, 266.41683, -29.00781, 10); ctrl[lab] = t is not None and len(t) > 0
    print("control queries (must be True to count as checked):", ctrl, flush=True)
    EV = pd.read_csv(os.path.join(WORK, "known_events.csv")); VAR = pd.read_csv(os.path.join(WORK, "known_variables.csv"))
    # full event lists (not only in-footprint) for the name match
    rows = []
    for c in C.itertuples():
        r = dict(id=c.id, ra=c.ra, dec=c.dec, query_date=TODAY)
        r["simbad"] = fmt(simbad(c.ra, c.dec), ["main_id", "otype", "sep"]) if ctrl["simbad"] else "NOT CHECKED (control failed)"
        r["vsx"] = fmt(vsx(c.ra, c.dec), ["Name", "VariabilityType", "Period"]) if ctrl["vsx"] else "NOT CHECKED (control failed)"
        r["gaia_dr3"] = fmt(gaia(c.ra, c.dec), ["source_id", "phot_g_mean_mag", "phot_variable_flag", "sep"]) if ctrl["gaia"] else "NOT CHECKED (control failed)"
        for lab, tb in HT.items():
            r[lab] = fmt(heasarc(tb, c.ra, c.dec), ["name"]) if ctrl[lab] else "NOT CHECKED (control failed)"
        d = np.hypot((EV.ra - c.ra) * np.cos(np.radians(c.dec)), EV.dec - c.dec) * 3600
        r["ogle_kmt_2026"] = "; ".join(f"{EV.name[i]} {d[i]:.1f}\"" for i in np.nonzero(d < 3)[0]) or "no match (3\")"
        d = np.hypot((VAR.ra - c.ra) * np.cos(np.radians(c.dec)), VAR.dec - c.dec) * 3600
        r["local_variable_tables"] = "; ".join(f"{VAR.name.values[i]} [{VAR.src.values[i]}:{VAR.cls.values[i]}] {d[i]:.1f}\"" for i in np.nonzero(d.values < 2)[0][:3]) or "no match (2\")"
        try:
            o = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), os.path.join(ROOT, "code/skydex/match.py"), f"{c.ra:.6f}", f"{c.dec:.6f}", "10"], capture_output=True, text=True, timeout=120, cwd=ROOT).stdout.strip()
            r["skydex_10as"] = re.sub(r"\s+", " ", o)[:300] or "no output"
        except Exception as e:
            r["skydex_10as"] = "FAILED " + repr(e)[:60]
        r["moa_2026"] = "NOT CHECKED (MOA alert pages unreachable 2026-12-11: HTTP 404 / timeout)"
        r["tns"] = "NOT CHECKED (scripted access refused)"
        rows.append(r); print(c.id, {k: v for k, v in r.items() if k not in ("id", "ra", "dec", "query_date")}, flush=True)
    pd.DataFrame(rows).to_csv(out, index=False)
