import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
"""Known-object checks for pixel-vetted finalists: Gaia DR4 vari (eclipsing
highlighted), SIMBAD variable types, Skydex index. Canaries first; failures
NOT CHECKED with reason. Sequential, generic UA. Adapted from
code/muse_1043ebls/05_known.py."""
import sys, io, time, warnings, subprocess, datetime, re
sys.path.insert(0, "code/muse_lmcebls")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd, requests
from common2 import W

HDR = {"User-Agent": "lmcebls/1.0"}
log = []
def L(s):
    line = f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}\t{s}"
    log.append(line); print(line, flush=True)

def sep_arcsec(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, (ra1, dec1, ra2, dec2))
    a = np.sin((dec2 - dec1) / 2) ** 2 + np.cos(dec1) * np.cos(dec2) * np.sin((ra2 - ra1) / 2) ** 2
    return np.degrees(2 * np.arcsin(np.sqrt(np.clip(a, 0, 1)))) * 3600

fin = pd.read_csv(os.path.join(W, "finalists_E.csv"))
pix = pd.read_csv(os.path.join(W, "pixel_measurements.csv"))
targets = pix.merge(fin, on=["det", "sid"], how="left", suffixes=("", "_fin"))
L(f"vetted targets: {len(targets)}")
targets.to_csv(os.path.join(W, "vetted_targets.csv"), index=False)

def tap(q, timeout=120):
    last = None
    for base in ("https://gea.esac.esa.int/tap-server/tap", "https://gaia.aip.de/tap"):
        try:
            r = requests.get(base + "/sync", params=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=HDR, timeout=timeout)
            r.raise_for_status()
            if r.text.lstrip().startswith("<"): raise RuntimeError(r.text[:200])
            return pd.read_csv(io.StringIO(r.text)), base
        except Exception as e:
            last = e; time.sleep(2)
    raise RuntimeError(repr(last)[:300])

CANARY_OK = False
try:
    df, base = tap("SELECT TOP 3 source_id FROM gaiadr4.vari_rrlyrae")
    L(f"Gaia canary vari_rrlyrae TOP3 rows={len(df)} at {base}")
    csid = int(df.source_id.iloc[0])
    df2, _ = tap(f"SELECT source_id, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id = {csid}")
    df3, _ = tap(f"SELECT TOP 1 source_id FROM gaiadr4.vari_summary WHERE source_id = {csid}")
    CANARY_OK = len(df) > 0 and len(df2) > 0 and len(df3) > 0
    L(f"Gaia canary rows gaia_source={len(df2)} vari_summary={len(df3)} ok={CANARY_OK}")
except Exception as e:
    L(f"Gaia canary FAIL {e!r:.200}")

VARI_TABLES = ["vari_summary", "vari_eclipsing_binary", "vari_rrlyrae", "vari_cepheid",
               "vari_long_period_variable", "vari_short_timescale", "vari_unsupervised",
               "vari_flaring_star", "vari_rotation_modulation", "vari_agn", "vari_yso",
               "vari_planetary_transit", "vari_microlensing", "vari_pms_oscillator", "vari_compact_companion"]
EPOCH = 2026.87
grows = []
for r in targets.itertuples():
    ra, dec = float(r.ra), float(r.dec)
    rec = dict(det=str(r.det), sid=int(r.sid), gaia_status="NOT CHECKED (canary failed)", gaia_source="", gaia_sep="", vari="", eclipsing="")
    if CANARY_OK:
        try:
            q = (f"SELECT source_id, ra, dec, pmra, pmdec, phot_g_mean_mag, ref_epoch FROM gaiadr4.gaia_source "
                 f"WHERE DISTANCE({ra:.7f}, {dec:.7f}, ra, dec) < 5./3600.")
            df, base = tap(q)
            if len(df) == 0:
                rec.update(gaia_status="no DR4 source within 5arcsec (catalogue position)")
            else:
                refo = pd.to_numeric(df.get("ref_epoch"), errors="coerce").fillna(2017.5).values if "ref_epoch" in df else np.full(len(df), 2017.5)
                dt = EPOCH - refo
                pra = df.ra.values + (pd.to_numeric(df.pmra, errors="coerce").fillna(0).values * dt / 3.6e6) / np.cos(np.radians(df.dec.values))
                pde = df.dec.values + (pd.to_numeric(df.pmdec, errors="coerce").fillna(0).values * dt / 3.6e6)
                s = sep_arcsec(ra, dec, pra, pde); j = int(np.argmin(s))
                rec.update(gaia_status="ok", gaia_source=str(int(df.source_id.iloc[j])), gaia_sep=f"{s[j]:.2f}")
                if s[j] <= 2.0:
                    sid4 = int(df.source_id.iloc[j]); hits = []; ecl = ""
                    for tb in VARI_TABLES:
                        try:
                            vf, _ = tap(f"SELECT TOP 5 * FROM gaiadr4.{tb} WHERE source_id = {sid4}", timeout=90)
                            if len(vf):
                                cols = {c: str(vf.iloc[0][c])[:80] for c in vf.columns if c != "source_id"}
                                txt = f"{tb}: " + ",".join(f"{k}={v}" for k, v in list(cols.items())[:8])
                                hits.append(txt)
                                if tb == "vari_eclipsing_binary": ecl = txt
                            time.sleep(0.5)
                        except Exception as e:
                            hits.append(f"{tb}: NOT CHECKED ({e!r:.80})")
                    rec["vari"] = " | ".join(hits); rec["eclipsing"] = ecl
                else:
                    rec["gaia_status"] = f"nearest DR4 propagated sep {s[j]:.2f}arcsec >2, no vari query"
        except Exception as e:
            rec.update(gaia_status=f"NOT CHECKED ({e!r:.140})"); L(f"{r.det} sid {int(r.sid)} gaia FAIL {e!r:.160}")
    grows.append(rec); L(f"{r.det} sid {int(r.sid)} gaia {rec['gaia_status']} src={rec['gaia_source']} sep={rec['gaia_sep']} vari={rec['vari'][:300]}")
    time.sleep(1)
pd.DataFrame(grows).to_csv(os.path.join(W, "gaia_checks.csv"), index=False)

SIMBAD_TAPS = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
def stapp(url, q, timeout=90):
    r = requests.post(url, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers=HDR, timeout=timeout)
    r.raise_for_status()
    if r.text.lstrip().startswith("<"): raise RuntimeError(r.text[:200])
    return pd.read_csv(io.StringIO(r.text))

def simbad_cone(ra, dec, rad_arcsec):
    q = (f"SELECT main_id, otype, ra, dec FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), "
         f"CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {rad_arcsec/3600:.7f})) = 1")
    last = "NOT CHECKED"
    for url in SIMBAD_TAPS:
        for _ in range(2):
            try: return stapp(url, q), url
            except Exception as e:
                last = f"NOT CHECKED ({e!r:.120} at {url})"; time.sleep(2)
    return None, last

CANARY_S = False
cdf, curl = simbad_cone(279.2347, 38.7837, 10.0)
if cdf is not None and len(cdf) and any("* alf Lyr" in str(x) for x in cdf.main_id):
    CANARY_S = True
L(f"SIMBAD canary Vega rows={0 if cdf is None else len(cdf)} ok={CANARY_S} via {curl}")
srows = []
for r in targets.itertuples():
    ra, dec = float(r.ra), float(r.dec)
    rec = dict(det=str(r.det), sid=int(r.sid), simbad_status="NOT CHECKED (canary failed)", hits30="", var_hit2="")
    if CANARY_S:
        df, url = simbad_cone(ra, dec, 30.0)
        if df is None:
            rec["simbad_status"] = url
        else:
            rec["simbad_status"] = f"ok via {url} n30={len(df)}"
            if len(df):
                d2 = df.copy(); d2["sep"] = sep_arcsec(ra, dec, d2.ra.values.astype(float), d2.dec.values.astype(float))
                d2 = d2.sort_values("sep")
                rec["hits30"] = " | ".join(f"{row.main_id} [{row.otype}] sep={row.sep:.1f}" for row in d2.itertuples())
                vh = d2[(d2.sep <= 2.0) & (d2.otype.astype(str).str.match(r"^(V\*|EB|EA|EW|EL|RR|DS|CE|RS|BY|UV|IN|BI|HB|PB|SR|MIR|C\*W|GAM)"))]
                rec["var_hit2"] = " | ".join(f"{row.main_id} [{row.otype}]" for row in vh.itertuples())
    srows.append(rec); L(f"{r.det} sid {int(r.sid)} simbad {rec['simbad_status']} var2={rec['var_hit2']} hits={rec['hits30'][:240]}")
    time.sleep(1)
pd.DataFrame(srows).to_csv(os.path.join(W, "simbad_checks.csv"), index=False)

lines = []
for r in targets.itertuples():
    try:
        cp = subprocess.run([sys.executable, "code/skydex/match.py", f"{float(r.ra):.7f}", f"{float(r.dec):.7f}", "10"],
                            capture_output=True, text=True, timeout=120)
        lines.append(f"=== {r.det} sid {int(r.sid)} ra={float(r.ra):.7f} dec={float(r.dec):.7f} rc={cp.returncode}\n{cp.stdout}{cp.stderr}")
    except Exception as e:
        lines.append(f"=== {r.det} sid {int(r.sid)} FAILED {e!r:.160}")
open(os.path.join(W, "skydex_checks.txt"), "w").write("\n".join(lines))
open(os.path.join(W, "known_queries.log"), "w").write("\n".join(log))
print("DONE05")
