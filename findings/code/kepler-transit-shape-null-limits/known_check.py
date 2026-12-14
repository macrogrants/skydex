#!/usr/bin/env python3
"""Known-object check for this lane's candidates, against two or more catalogues.

  * "lookup failed" (timeout, HTTP error, bad answer) is recorded apart from "no match" and is never read as one;
  * a known object is queried first in every catalogue; if that does not match, the catalogue's path is unproven and
    its "no match" answers are downgraded to "lookup failed".
Writes results/known_check.json, the novelty-check record that finding.md points to (`novelty_record:`).

    python3 known_check.py                 # candidates from results/candidates.json
    python3 known_check.py --target NAME RA DEC
"""
import csv
import os
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [os.environ.get("LANEKIT_HOME", "")]

from lanekit.catalogs import DEFAULT_KNOWN_OBJECT, make_catalogue, run_known_check  # noqa: E402
from lanekit.util import read_json, write_json  # noqa: E402


def candidate_targets(lane_dir: Path) -> list[dict]:
    """The lane's candidates (results/candidates.json): KIC id with the position from the Kepler FITS header (saved by the stream)."""
    cands = (read_json(lane_dir / "results" / "candidates.json", {}) or {}).get("candidates", [])
    return [{"id": f"KIC {c['kepid']}", "ra": c["ra"], "dec": c["dec"]} for c in cands if c.get("ra") is not None]


def run(lane_dir) -> dict:
    lane_dir = Path(lane_dir)
    cfg = tomllib.loads((lane_dir / "lane.toml").read_text())
    kc = cfg["known_check"]
    cats = [make_catalogue(s, lane_dir) for s in kc["catalogues"]]
    rec = run_known_check(candidate_targets(lane_dir), cats, known_object=kc.get("known_object", DEFAULT_KNOWN_OBJECT),
                          radius_arcsec=kc.get("radius_arcsec", 5.0), control_radius_arcsec=kc.get("control_radius_arcsec", 15.0))
    write_json(lane_dir / "results" / "known_check.json", rec)
    return rec


if __name__ == "__main__":
    if "--target" in sys.argv:
        i = sys.argv.index("--target")
        name, ra, dec = sys.argv[i + 1], float(sys.argv[i + 2]), float(sys.argv[i + 3])
        cfg = tomllib.loads((ROOT / "lane.toml").read_text())["known_check"]
        out = run_known_check([{"id": name, "ra": ra, "dec": dec}], [make_catalogue(s, ROOT) for s in cfg["catalogues"]],
                              known_object=cfg.get("known_object", DEFAULT_KNOWN_OBJECT))
    else:
        out = run(ROOT)
    for n, c in out["catalogues"].items():
        print(f"{n}: query path {'proven' if c['path_ok'] else 'NOT proven'} on {c['control']['object']} ({c['control']['status']})")
    for t in out["targets"]:
        print(f"{t['id']}: {t['verdict']}  " + ", ".join(f"{n}={r['status']}" for n, r in t["results"].items()))
    sys.exit(0 if not out["summary"]["inconclusive"] else 3)
