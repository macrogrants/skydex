"""Stars and known variables in each target's TESS cutout.

For every target: (1) Gaia DR4 stars within 9 arcmin brighter than G = 19
(positions and magnitudes, used for comparison stars, crowding and the
"which star varies" test); (2) AAVSO VSX variables within 9 arcmin (the
known positives for the control test). Anonymous, read-only.

Usage: uv run --no-project python -I checks/field_stars.py checks/targets.json checks/field_stars.json
"""
import csv
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

UA = {"User-Agent": "astro-check/1.0"}
RADIUS_DEG = 0.15


def get(url, data=None, timeout=180, tries=4):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace")
        except Exception as e:
            last = f"{type(e).__name__}: {e}"
            time.sleep(5 * (i + 1))
    raise RuntimeError(last)


def gaia_cone(ra, dec):
    adql = ("SELECT source_id, ra, dec, phot_g_mean_mag, phot_rp_mean_mag, phot_bp_mean_mag "
            "FROM gaiadr4.gaia_source WHERE phot_g_mean_mag < 19 AND 1=CONTAINS(POINT('ICRS', ra, dec), "
            f"CIRCLE('ICRS', {ra}, {dec}, {RADIUS_DEG}))")
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                   "QUERY": adql}).encode()
    text = get("https://gea.esac.esa.int/tap-server/tap/sync", data=data)
    if text.lstrip().startswith("<"):
        raise RuntimeError(text[:300])
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        rows.append({"source_id": r["source_id"], "ra": float(r["ra"]), "dec": float(r["dec"]),
                     "g": float(r["phot_g_mean_mag"]),
                     "rp": float(r["phot_rp_mean_mag"]) if r["phot_rp_mean_mag"] else None,
                     "bp": float(r["phot_bp_mean_mag"]) if r["phot_bp_mean_mag"] else None})
    return rows


def vsx_cone(ra, dec):
    t = get("https://vsx.aavso.org/index.php?" + urllib.parse.urlencode(
        {"view": "api.list", "ra": ra, "dec": dec, "radius": RADIUS_DEG, "format": "json"}))
    d = json.loads(t).get("VSXObjects") or {}
    rows = d.get("VSXObject", []) if isinstance(d, dict) else []
    if isinstance(rows, dict):
        rows = [rows]
    return [{"name": x.get("Name"), "type": x.get("VariabilityType"), "period": x.get("Period"),
             "max": x.get("MaxMag"), "min": x.get("MinMag"),
             "ra": float(x["RA2000"]), "dec": float(x["Declination2000"])} for x in rows]


def main():
    targets = json.load(open(sys.argv[1], encoding="utf-8"))
    out = {"queried_utc": datetime.now(timezone.utc).isoformat(), "radius_deg": RADIUS_DEG, "fields": {}}
    # Positive control for the VSX cone: Algol must come back.
    try:
        out["vsx_control_algol_found"] = any("bet Per" in (r["name"] or "") for r in
                                             vsx_cone(47.04221, 40.95565))
    except Exception as e:
        out["vsx_control_algol_found"] = f"error: {e}"
    for gid, t in targets.items():
        rec = {}
        try:
            rec["gaia"] = gaia_cone(t["ra"], t["dec"])
            rec["gaia_status"] = "ok" if any(r["source_id"] == gid for r in rec["gaia"]) else \
                "error: target itself not returned"
        except Exception as e:
            rec["gaia"], rec["gaia_status"] = [], f"error: {e}"
        try:
            rec["vsx"] = vsx_cone(t["ra"], t["dec"])
            rec["vsx_status"] = "ok"
        except Exception as e:
            rec["vsx"], rec["vsx_status"] = [], f"error: {e}"
        out["fields"][gid] = rec
        print(gid, rec["gaia_status"], len(rec["gaia"]), "Gaia stars;", rec["vsx_status"],
              len(rec["vsx"]), "VSX variables", flush=True)
        json.dump(out, open(sys.argv[2], "w", encoding="utf-8"))
    json.dump(out, open(sys.argv[2], "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
