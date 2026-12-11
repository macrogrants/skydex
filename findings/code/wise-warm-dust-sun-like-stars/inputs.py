"""Targets, fixed reference files and cached archive queries for the four stars and the control blend.

Every download lands in RUN/inputs. The fixed files (WISE band responses, Castelli-Kurucz models) are checked against
their SHA-256. Archive queries are cached as returned; the values the page quotes are copied into results.json.
Each script takes RUN as its first argument (default: run).
"""
import csv
import hashlib
import io
import sys
import time
from pathlib import Path

import requests

STARS = {
    "552588812974325120": {"label": "J0528+7810", "allwise": "J052821.18+781027.1"},
    "3123364302861180032": {"label": "J0623+0053", "allwise": "J062318.92+005347.2"},
    "5914805003276584832": {"label": "J1655-5949", "allwise": "J165502.73-594903.3"},
    "2615318634369233024": {"label": "J2221-0909", "allwise": "J222151.99-090934.6"},
}
CONTROL = {"646167178164715648": {"label": "TYC 1962-296-1", "allwise": None}}  # known blend; AllWISE match by position
IRSA_TAP = "https://irsa.ipac.caltech.edu/TAP/sync"
GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
IBE = "https://irsa.ipac.caltech.edu/ibe"
VIZIER = ("vizier.cfa.harvard.edu", "vizier.cds.unistra.fr")
RSR_URL = "https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/figures/RSR-W{b}.txt"
CK_URL = "https://archive.stsci.edu/hlsps/reference-atlases/cdbs/grid/ck04models/ckp00/ckp00_{t}.fits"
SHA256 = {
    "RSR-W1.txt": "6ade5b074dc7652e08c4de7767969126b7e48fdf4b6295bbf7f44e22d33ec1e9",
    "RSR-W2.txt": "b0a86a7e86b07713cecfe9c853292d56f19da6c385de45f6265b676cc1330f2a",
    "RSR-W3.txt": "8b22f32cc64d82aaf2fa3e7360cea220fc808c62823c5220b6c88b46c74bdb8b",
    "RSR-W4.txt": "4ca190e312c8eefba40f068e5443fe2e1a01389dfac03cc73ecf938aa38a7f8c",
    "ckp00_4500.fits": "f8d3ed91b1a676a019ed46b2154c22dd30900fe26e550f0fb389629ddbe413a0",
    "ckp00_4750.fits": "4774d088b744f61684b4f678370340959618b0037ba9b5af61605f63e82623fc",
    "ckp00_5000.fits": "d217b79d347b0b1b96b8e4f8e2524340db2daf626c20750ba9c127c11172e1e3",
    "ckp00_5250.fits": "9ef26e45b90cdccd5e14e03253661d711a5f3142dd647bbd75e4165e7db8662f",
    "ckp00_5500.fits": "f291fd041added7ab06537a34f6d8c618db923d77f4d86b680040b7aeae9d4ac",
    "ckp00_5750.fits": "d9de1de06b7cb9d5737f8217f3fa0bb615154c609bd56a602aafa71fad6942da",
    "ckp00_6000.fits": "169117c6be4d758c982fe729526f65f8351ef49945be5a9e58a0a7aba6f00852",
    "ckp00_6250.fits": "51a7422935fa74c8cd2330a02c1633c9ffff5afc80543be6d79e4720d4e77de4",
    "ckp00_6500.fits": "504003ffc4d7242924277c496565cc81808353e4adbc75dd70bb09587fce0099",
    "ckp00_6750.fits": "40482a32699b621d46d3363b55f96888b2c904659279fde9c551eccd4210302f",
    "ckp00_7000.fits": "a17c7b197f571e5a23db6d147a291f001a41b07c11a586b96e75005e6667629e",
}


def run_dir():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "run")
    (out / "inputs").mkdir(parents=True, exist_ok=True)
    return out


def get(url, params=None, tries=6):
    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, timeout=600)
            if r.status_code not in (429, 500, 502, 503, 504):
                r.raise_for_status()
                return r
        except requests.RequestException:
            pass
        time.sleep(min(30 * (attempt + 1), 180))
    raise RuntimeError(f"{url} failed {tries} times")


def fixed(out, name, url):
    path = out / "inputs" / name
    if not path.exists():
        path.write_bytes(get(url).content)
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256[name]:
        raise SystemExit(f"{name}: SHA-256 mismatch")
    return path


def rsr(out, band):
    return fixed(out, f"RSR-W{band}.txt", RSR_URL.format(b=band))


def ck(out, teff):
    return fixed(out, f"ckp00_{teff}.fits", CK_URL.format(t=teff))


def tap(out, name, url, query):
    path, sql = out / "inputs" / f"{name}.csv", out / "inputs" / f"{name}.sql"
    if not path.exists() or not sql.exists() or sql.read_text() != query:
        text = get(url, {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}).text
        if text.lstrip().startswith("<"):
            raise RuntimeError(f"{name}: {text[:300]}")
        path.write_text(text)
        sql.write_text(query)
    return list(csv.DictReader(io.StringIO(path.read_text())))


def allwise(out, name, ra, dec, radius_deg, cols, where=""):
    """AllWISE catalogue rows (IRSA allwise_p3as_psd) within radius_deg of (ra, dec), as an astropy Table."""
    from astropy.table import Table

    rows = tap(out, name, IRSA_TAP, f"SELECT {cols} FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS', ra, dec), "
               f"CIRCLE('ICRS', {ra:.7f}, {dec:.7f}, {radius_deg:.7f})) = 1" + (f" AND {where}" if where else ""))
    names = [c.strip() for c in cols.split(",")]
    conv = {c: (str if c in ("designation", "cc_flags") else lambda v: float(v) if v not in ("", None) else float("nan"))
            for c in names}
    return Table(rows=[[conv[c](r[c]) for c in names] for r in rows] or None, names=names)


def vizier(out, name, catalog, ra, dec, radius_arcsec, columns=("**",), filters=None):
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from astropy.table import Table
    from astroquery.vizier import Vizier

    path = out / "inputs" / f"{name}.ecsv"
    if not path.exists():
        errors = []
        for attempt in range(3):
            for server in VIZIER:
                try:
                    v = Vizier(catalog=catalog, columns=list(columns), row_limit=-1, timeout=180, vizier_server=server)
                    res = v.query_region(SkyCoord(ra, dec, unit="deg"), radius=radius_arcsec * u.arcsec,
                                         column_filters=filters or {})
                    t = res[0] if len(res) else Table()
                    t.meta = {"catalog": catalog, "server": server}
                    t.write(path, overwrite=True)
                    return Table.read(path)
                except Exception as exc:
                    errors.append(f"{server}: {exc}"[:200])
            time.sleep(30)
        raise RuntimeError(f"{name}: {errors}")
    return Table.read(path)
