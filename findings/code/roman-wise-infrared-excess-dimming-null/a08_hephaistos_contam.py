"""Channel A control (c): would the contamination rule flag the Hephaistos candidates that Ren, Garrett & Siemion (2024)
attribute to background dust-obscured galaxies (A, B, G; radio sources 4.9, 0.4, 5.0 arcsec from the stars)?
Public high-resolution data used: DESI Legacy Imaging Surveys DR10 (DECam g,r,i,z, 0.262 arcsec/pixel, seeing about 1 arcsec)
through the public sky viewer: Tractor catalogue rows within a box of +-15 arcsec, and a FITS cutout.
The rule of cuts_A section 6 is applied with z band standing in for the 1.3-1.6 micron flux (no Roman image exists):
neighbour between r_blind (1.0 arcsec here: ground-based seeing) and 6/12 arcsec, EXTENDED = Tractor type not PSF/DUP,
flux ratio S_excess/S_z <= 3000. The Gaia star is moved to the Legacy epoch (about 2016-2019; proper motion over 3 yr is
< 0.3 arcsec, ignored)."""
import sys, io, re, time, datetime, requests, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA, sep_arcsec
LOG = OUT + "/queries_A.log"; D = OUT + "/heph"
def get(url, ctx, binary=False):
    for att in range(3):
        t0 = time.time()
        try: r = requests.get(url, headers=UA, timeout=120); st = r.status_code
        except Exception as e: st = "EXC " + type(e).__name__; r = None
        open(LOG, "a").write("%s | %s | GET | %s | %s | %d | %.1f | %d\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), ctx, url, st, len(r.content) if r is not None else 0, time.time() - t0, att + 1))
        if st == 200: return r.content if binary else r.text
        time.sleep(5)
    return None
def parse_cat(html):
    rows = re.findall(r"<tr>\s*<th>([^<]+)</th>(.*?)</tr>", html, flags=re.S); d = {}
    for name, body in rows: d[name.strip()] = [x.strip() for x in re.findall(r"<td>(.*?)</td>", body, flags=re.S)]
    n = max(len(v) for v in d.values()) if d else 0
    return pd.DataFrame({k: v for k, v in d.items() if len(v) == n})
C = pd.read_csv(OUT + "/controls_list.csv"); C = C[C.kind == "hephaistos"]; out = []
ex = pd.read_csv(OUT + "/controls_excess.csv") if len(sys.argv) > 1 else None
for r in C.itertuples():
    h = 15 / 3600.0; cd = np.cos(np.radians(r.dec)); tag = r.name.replace(" ", "_")
    html = get("https://www.legacysurvey.org/viewer/ls-dr10/cat.json?ralo=%.6f&rahi=%.6f&declo=%.6f&dechi=%.6f" % (r.ra - h / cd, r.ra + h / cd, r.dec - h, r.dec + h), "HEPH legacy cat " + r.name)
    if html is None: print(r.name, "Legacy catalogue: not checked (request failed)"); continue
    t = parse_cat(html)
    if not len(t): print(r.name, "Legacy catalogue: no rows (outside DR10 or empty)"); continue
    t.to_csv(D + "/legacy_cat_%s.csv" % tag, index=False)
    for c in t.columns:
        try: t[c] = pd.to_numeric(t[c])
        except Exception: pass
    t["sep"] = sep_arcsec(t.ra.values, t.dec.values, r.ra, r.dec); t = t.sort_values("sep")
    keep = [c for c in ("sep", "ra", "dec", "type", "flux_g", "flux_r", "flux_i", "flux_z", "flux_w1", "flux_w2", "flux_w3", "flux_w4", "flux_ivar_w3", "flux_ivar_w4", "shape_r") if c in t.columns]
    print("\n==", r.name, "Gaia DR3", int(r.source_id), "ra %.5f dec %.5f" % (r.ra, r.dec)); print(t[keep].round(4).to_string(index=False))
    fits = get("https://www.legacysurvey.org/viewer/cutout.fits?ra=%.6f&dec=%.6f&layer=ls-dr10&pixscale=0.262&size=120" % (r.ra, r.dec), "HEPH legacy cutout " + r.name, binary=True)
    if fits: open(D + "/legacy_%s.fits" % tag, "wb").write(fits)
    t["name"] = r.name; out.append(t[["name"] + keep])
if out: pd.concat(out).to_csv(D + "/legacy_neighbours_all.csv", index=False)
