"""Completeness: catalogued variables (OGLE-IV ECL, OGLE RRL, VSX; data/canaries_1054.csv) that Roman measured
(nearest Roman star within 0.3" and present in varstats), and how many pass the group cut. Usage: python scripts/completeness.py"""
import pandas as pd
c = pd.read_csv("data/canaries_1054.csv", dtype={"det": str}); c["det"] = c.det.str.zfill(2)
m = c[(c.sep_arcsec < 0.3) & c.eta.notna()].copy()
# one row per Roman star; prefer the VSX row (it carries type and period)
m["vsx"] = m.catalog.eq("B/vsx"); m = m.sort_values("vsx", ascending=False).drop_duplicates(["det", "roman_star"])
m["short_ecl"] = m.typ.astype(str).str.match(r"^(E|EC|EA|EB|EW|NC|C)$") & ((m.period < 1) | m.period.isna() & m.catalog.eq("J/AcA/66/405"))
print(m[["det", "catalog", "name", "typ", "period", "roman_star", "eta", "pass_group_cut", "short_ecl"]].to_string(index=False))
for lab, s in (("all", m), ("eclipsing, P < 1 d", m[m.short_ecl]), ("other", m[~m.short_ecl])):
    print(f"{lab}: {int(s.pass_group_cut.sum())} of {len(s)} recovered")
print("by detector:", m.groupby("det").pass_group_cut.agg(["sum", "size"]).to_dict("index"))
