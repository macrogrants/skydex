"""Gaia DR4's own period products for every passer: vari_short_timescale (a period table) and vari_classifier_feature
(the Lomb-Scargle frequency DPAC used as a classification feature; same G photometry as this search, so not independent).
Writes results/dr4_periods.csv, read by h18_classify.py.
Usage: uv run --project ../pn-binaries python -I scripts/w14_dr4_periods.py
"""
import io
from pathlib import Path
import pandas as pd, requests
ROOT = Path(__file__).resolve().parents[1]
u = pd.read_csv(ROOT / "results/a3_candidates.csv", dtype={"source_id": "int64"})[["source_id", "P_gaia"]]
ids = ",".join(str(x) for x in u.source_id)
def tap(q):
    r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}, timeout=600)
    if r.status_code != 200 or r.text.lstrip().startswith("<"):
        raise RuntimeError(r.text[:300])
    return pd.read_csv(io.StringIO(r.text), dtype={"source_id": "int64"}).drop_duplicates("source_id").set_index("source_id").p
u["dr4_short_period"] = u.source_id.map(tap(f"SELECT source_id, 1/frequency AS p FROM gaiadr4.vari_short_timescale WHERE source_id IN ({ids})"))
u["dr4_feature_period"] = u.source_id.map(tap(f"SELECT source_id, 1/ls_frequency AS p FROM gaiadr4.vari_classifier_feature WHERE source_id IN ({ids})"))
for k in ("rotation_modulation", "compact_companion"):
    col = "best_rotation_period" if k == "rotation_modulation" else "period"
    u["dr4_" + k] = u.source_id.map(tap(f"SELECT source_id, {col} AS p FROM gaiadr4.vari_{k} WHERE source_id IN ({ids})"))
m = lambda p, q: q == q and min(abs(q / p / k - 1) for k in (1, 2, 0.5)) < 0.02
u["dr4_feature_matches"] = [m(p, q) for p, q in zip(u.P_gaia, u.dr4_feature_period)]
u.to_csv(ROOT / "results/dr4_periods.csv", index=False)
print("stars", len(u), "| in DR4 short-timescale table:", int(u.dr4_short_period.notna().sum()), "| rotation:", int(u.dr4_rotation_modulation.notna().sum()), "| compact companion:", int(u.dr4_compact_companion.notna().sum()),
      "| classifier-feature frequency present:", int(u.dr4_feature_period.notna().sum()), "| it matches my period:", int(u.dr4_feature_matches.sum()))
