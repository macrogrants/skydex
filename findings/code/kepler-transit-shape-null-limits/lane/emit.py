"""Hook to the swarm's anomaly table (`lanekit.anomaly`, ~/data/astro/anomalies.jsonl; ASTRO_ANOMALIES overrides it).

Two ways in:
  * the runner calls `to_anomalies(candidates, lane_dir)` after the known-object check when lane.toml has
    `[anomaly] auto_emit = true`; edit the mapping below (source id, coordinates, the signal class);
  * from any lane code or notebook:   from lane.emit import emit;  emit(source_id="...", kind="acceleration", stat_name="...", stat_value=...)

An entry is a candidate for attention, not a claim. `kind` is one of the classes in three families (`lanekit anomaly checks` lists each with its
checklist, data sources and limit helpers):
  A directed:   beacon_pattern, earth_transit_reply, narrow_line, radio
  B undirected: radio_leakage, waste_heat, atmospheric_pollutant, transit_debris, transit_shape, artificial_illumination, abundance, vanishing_star
  C propulsion: magsail_cyclotron, lightsail_leakage, relativistic_craft, antimatter_exhaust, acceleration, interstellar_object_accel, warp_ftl_search
(warp_ftl_search is a search category only), or other. Run `lanekit anomaly vet <id> --evidence evidence.json` to apply the checklist for the class and
get the Rio 2.0 score; nothing may be called alien, artificial or a technosignature (wording rule R6) unless that score allows it.
"""
import os
import sys
import tomllib
from pathlib import Path

sys.path[:0] = [os.environ.get("LANEKIT_HOME", "")]

from lanekit import anomaly, significance  # noqa: E402
from lanekit.util import read_json  # noqa: E402

LANE_DIR = Path(__file__).resolve().parents[1]


def _cfg(lane_dir=LANE_DIR) -> dict:
    return tomllib.loads((Path(lane_dir) / "lane.toml").read_text())


def emit(lane_dir=LANE_DIR, **kw) -> dict:
    """anomaly.add with this lane's name and origin filled in from lane.toml."""
    cfg = _cfg(lane_dir)
    kw.setdefault("lane", cfg["lane"]["name"])
    kw.setdefault("kind", cfg.get("anomaly", {}).get("kind", "other"))
    kw.setdefault("origin", "targeted")
    return anomaly.add(**kw)


def to_anomalies(candidates: list[dict], lane_dir=LANE_DIR) -> list[dict]:
    """Candidates of the shape search -> anomaly.add keywords: source `KIC <id>`, the Kepler position, z and its empirical p against the lane's
    own null (results/null.json; the null repeats the per-star statistic, the sample maximum is corrected by the sample size n_targets)."""
    lane_dir = Path(lane_dir)
    null = read_json(lane_dir / "results" / "null.json") or {}
    n_t = len(candidates) and int(_cfg(lane_dir)["limits"].get("n_sample", 1))
    out = []
    for c in candidates:
        ev = {k: v for k, v in c.items() if k not in ("ra", "dec")}
        kw = dict(source_id=f"KIC {c.get('kepid')}", ra=c.get("ra"), dec=c.get("dec"), data="Kepler long cadence PDCSAP Q1-Q17",
                  stat_name="max template z (pseudo-transit null)", stat_value=c.get("stat"), evidence=ev)
        if null.get("null_stats") and c.get("stat") is not None:
            ep = significance.empirical_p(float(c["stat"]), null["null_stats"])
            kw.update(p_global=min(1.0, ep["p"] * max(n_t, 1)), calibration_source="results/null.json (per-star null p x n_targets)", n_trials=max(n_t, 1))
        out.append(kw)
    return out
