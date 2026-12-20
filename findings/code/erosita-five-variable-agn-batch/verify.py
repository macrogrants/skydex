#!/usr/bin/env python3
"""Recompute the numbers quoted in the five-member eROSITA variable AGN batch entry from the bundled CSVs.

Standard library only, no network. Inputs (this folder):
  members.csv       one row per member: role, redshift, instruments that observe it, first/last X-ray year
  erass_fluxes.csv  0.2-2.3 keV fluxes: eROSITA DR1 (eRASS:1) and DR2 (cumulative eRASS:1-3) per member, plus the
                    ROSAT 2RXS / XMM Slew flux where the entry's table relies on it
Run from anywhere:  python3 -I findings/code/erosita-five-variable-agn-batch/verify.py
Exit 0 and "ALL CHECKS PASS" only if every check passes.
"""
import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILS = []


def check(name, ok, detail=""):
    print(("PASS  " if ok else "FAIL  ") + name + (("  " + detail) if detail else ""))
    if not ok:
        FAILS.append(name)


def rows(fn):
    with open(HERE / fn, newline="") as f:
        return list(csv.DictReader(f))


mem = rows("members.csv")
flux = rows("erass_fluxes.csv")
by = {m["member"]: m for m in mem}

# summary rows: batch size 5 objects, all known AGN or AGN candidates
check("batch size is 5", len(mem) == 5, str(len(mem)))
roles = [m["role"] for m in mem]
check("all 5 have the AGN role", roles.count("AGN") == 5, f"AGN={roles.count('AGN')}")
check("five distinct members", len(set(by)) == 5)

# summary row: lead object PGC 129582, z = 0.0266
check("lead object is PGC 129582", mem[0]["member"] == "PGC 129582")
check("lead z = 0.0266", f"{float(by['PGC 129582']['z']):.4f}" == "0.0266", by["PGC 129582"]["z"])
check("Z 8-14 z = 0.0332", f"{float(by['Z 8-14']['z']):.4f}" == "0.0332")
check("LEDA 125590 z = 0.1312", f"{float(by['LEDA 125590']['z']):.4f}" == "0.1312")
check("1eRASS J222636.1-444057 z = 0.1010", f"{float(by['1eRASS J222636.1-444057']['z']):.4f}" == "0.1010")

# summary row: X-ray span 1990-2021
lo, hi = min(int(m["xray_first_year"]) for m in mem), max(int(m["xray_last_year"]) for m in mem)
check("X-ray span is 1990-2021", (lo, hi) == (1990, 2021), f"{lo}-{hi}")

# summary row: corroboration >= 2 instruments, all 5 members
ninst = {m["member"]: len([i for i in m["instruments"].split(";") if i.strip()]) for m in mem}
check("every member has >= 2 instruments", all(n >= 2 for n in ninst.values()), str(ninst))
check("stated instrument counts match the lists", all(int(m["n_instruments"]) == ninst[m["member"]] for m in mem))

# claim: instruments named in the claim appear in the member lists
allinst = " ".join(m["instruments"] for m in mem)
for needle in ("ROSAT", "XMMSL", "Swift/XRT", "NEOWISE-R", "VLASS", "ZTF", "Gaia DR3", "eROSITA DR1/DR2"):
    check(f"claim instrument present: {needle}", needle in allinst)

# plotted fluxes: eRASS:1 vs eRASS:1-3 per member, and the two supporting ratios quoted in the entry's table
dr1 = {r["member"]: r for r in flux if r["instrument"] == "eROSITA DR1"}
dr2 = {r["member"]: r for r in flux if r["instrument"] == "eROSITA DR2 cumulative"}
check("all five members have DR1 and DR2 fluxes", set(dr1) == set(dr2) == set(by))
ratios = {k: float(dr2[k]["flux_cgs"]) / float(dr1[k]["flux_cgs"]) for k in by}
check("LEDA 125590, KUG 0330+025 and 1eRASS J222636.1-444057 fade between eRASS:1 and eRASS:1-3",
      all(ratios[k] < 1 for k in ("LEDA 125590", "KUG 0330+025", "1eRASS J222636.1-444057")),
      ", ".join(f"{k}={ratios[k]:.2f}" for k in ("LEDA 125590", "KUG 0330+025", "1eRASS J222636.1-444057")))
check("PGC 129582 cumulative flux is above eRASS:1 (rebound)", ratios["PGC 129582"] > 1, f"{ratios['PGC 129582']:.2f}")
leda = {r["instrument"]: r for r in flux if r["member"] == "LEDA 125590"}
rx = float(leda["XMMSL3"]["flux_cgs"]) / float(leda["ROSAT 2RXS"]["flux_cgs"])
sx = (float(leda["XMMSL3"]["flux_cgs"]) - float(leda["ROSAT 2RXS"]["flux_cgs"])) / math.hypot(
    float(leda["XMMSL3"]["flux_err_cgs"]), float(leda["ROSAT 2RXS"]["flux_err_cgs"]))
check("LEDA 125590 2RXS -> XMMSL3 is 4.9x (3.6 sigma)", f"{rx:.1f}" == "4.9" and f"{sx:.1f}" == "3.6", f"{rx:.2f}x, {sx:.2f} sigma")
j = {r["instrument"]: r for r in flux if r["member"] == "1eRASS J222636.1-444057"}
rj = float(dr1["1eRASS J222636.1-444057"]["flux_cgs"]) / float(j["ROSAT 2RXS"]["flux_cgs"])
check("1eRASS J222636.1-444057 eRASS:1 is 2.33x its 2RXS flux", f"{rj:.2f}" == "2.33", f"{rj:.3f}x")

print("ALL CHECKS PASS" if not FAILS else f"{len(FAILS)} CHECK(S) FAILED: {FAILS}")
sys.exit(1 if FAILS else 0)
