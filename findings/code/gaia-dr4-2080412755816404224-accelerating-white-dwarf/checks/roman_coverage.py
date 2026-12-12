"""Which public Roman exposures cover the star? (MAST observation index, anonymous.)

1. Cone search of MAST's observation index (CAOM) at the star's position at the Roman epoch, radius 72 arcsec.
   Rows whose footprint contains the position have distance 0. The exposure the original search used is the
   positive control: it must come back.
2. For every program folder in the public bucket (programs.json from roman_list.py), ask the same index how many
   Roman observations it holds and their sky range. A program the index does not know is "not checked".

Usage: python roman_coverage.py <programs.json> <out.json>
"""
import json, sys, time, urllib.parse, urllib.request

RA, DEC = 295.60232, 46.33658  # Gaia DR4 position moved to 2026.77 with the catalogue proper motion
KNOWN = "r0108701016001001006_0001_wfi06_f146"
API = "https://mast.stsci.edu/api/v0/invoke"


def mast(req):
    data = urllib.parse.urlencode({"request": json.dumps(req)}).encode()
    r = urllib.request.Request(API, data=data, headers={"User-Agent": "python-research-check/1.0"})
    for _ in range(3):
        try:
            return json.loads(urllib.request.urlopen(r, timeout=180).read())
        except Exception as e:
            err = repr(e)
            time.sleep(10)
    return {"status": "ERROR", "msg": err, "data": []}


def main():
    programs = json.load(open(sys.argv[1]))
    out = {"checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "position": [RA, DEC]}
    cone = mast({"service": "Mast.Caom.Cone", "params": {"ra": RA, "dec": DEC, "radius": 0.02}, "format": "json",
                 "pagesize": 5000, "page": 1, "removenullcolumns": True, "timeout": 120})
    rows = cone.get("data", [])
    keep = ("obs_collection", "obs_id", "instrument_name", "filters", "t_min", "t_max", "t_exptime", "proposal_id",
            "calib_level", "dataproduct_type", "distance")
    out["cone_status"] = cone.get("status")
    out["cone_rows_all_missions"] = len(rows)
    out["missions"] = sorted({str(r.get("obs_collection")) for r in rows})
    roman = [{k: r.get(k) for k in keep} for r in rows if r.get("obs_collection") == "ROMAN"]
    out["roman_rows"] = sorted(roman, key=lambda r: (r["calib_level"], r["t_min"]))
    out["roman_l2_covering"] = [r["obs_id"] for r in out["roman_rows"] if r["calib_level"] == 2 and r["distance"] == 0]
    out["positive_control_returned"] = KNOWN in out["roman_l2_covering"]
    out["programs"] = {}
    for p in programs:
        res = mast({"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5, "page": 1,
                    "params": {"columns": "COUNT_BIG(*)", "filters": [
                        {"paramName": "obs_collection", "values": ["ROMAN"]},
                        {"paramName": "proposal_id", "values": [p]}]}})
        n = res.get("data", [{}])[0].get("Column1") if res.get("status") == "COMPLETE" and res.get("data") else None
        near = mast({"service": "Mast.Caom.Filtered", "format": "json", "pagesize": 5, "page": 1,
                     "params": {"columns": "COUNT_BIG(*)", "filters": [
                         {"paramName": "obs_collection", "values": ["ROMAN"]},
                         {"paramName": "proposal_id", "values": [p]},
                         {"paramName": "s_ra", "values": [{"min": RA - 1.5, "max": RA + 1.5}]},
                         {"paramName": "s_dec", "values": [{"min": DEC - 1.0, "max": DEC + 1.0}]}]}})
        m = near.get("data", [{}])[0].get("Column1") if near.get("status") == "COMPLETE" and near.get("data") else None
        out["programs"][p] = {"observations_in_index": n, "pointed_within_1deg_box": m,
                              "status": "checked" if n else "not checked (index holds no rows or lookup failed)"}
        print(p, n, m, flush=True)
    out["programs_not_checked"] = [p for p, v in out["programs"].items() if v["status"] != "checked"]
    out["programs_pointed_nearby"] = [p for p, v in out["programs"].items() if v["pointed_within_1deg_box"]]
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    print("L2 exposures covering:", out["roman_l2_covering"], "control:", out["positive_control_returned"])
    print("not checked:", out["programs_not_checked"], "nearby:", out["programs_pointed_nearby"])


if __name__ == "__main__":
    main()
