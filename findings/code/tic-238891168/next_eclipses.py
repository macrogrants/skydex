"""TIC 238891168: next eclipse windows from the two TESS eclipses and the allowed period range.

Standard library only. Inputs are the oddball-worlds outputs (commit given in the Skydex entry):
  eclipse centres (trapezoid fits, cool/deep.py): BTJD 1673.125 (Jul 2019, conjunction A) and
  BTJD 3172.444 (Aug 2023, conjunction B); BTJD = BJD_TDB - 2457000.
  periods within 4 sigma of Gaia DR3's 152.36 +- 0.45 d still allowed by every TESS sector
  (cool/gaiaorbit.py): 152.735 - 152.823 d.
Each conjunction type repeats with the orbital period, so its next window is t0 + k*P over the
allowed P range. Dates are UTC to within a minute (TDB - UTC ~ 69 s is ignored).

Usage: python3 tic238891168_next_eclipses.py [YYYY-MM-DD start] [n windows per type]
"""

import datetime as dt
import math
import sys

ECLIPSES = {"A (like the Jul 2019 eclipse, 27% deep)": 1673.125,
            "B (like the Aug 2023 eclipse, 41% deep)": 3172.444}
P_LO, P_HI = 152.735, 152.823
UNIX_JD = 2440587.5


def btjd_to_utc(btjd: float) -> dt.datetime:
    return dt.datetime(1970, 1, 1) + dt.timedelta(days=btjd + 2457000.0 - UNIX_JD)


def main() -> None:
    start = dt.datetime.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime(2026, 12, 10)
    n_win = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    start_btjd = (start - dt.datetime(1970, 1, 1)).total_seconds() / 86400 + UNIX_JD - 2457000.0
    rows = []
    for lab, t0 in ECLIPSES.items():
        k0 = math.ceil((start_btjd - t0) / P_HI)
        for k in range(k0, k0 + n_win):
            lo, hi = t0 + k * P_LO, t0 + k * P_HI
            rows.append(((lo + hi) / 2, lab, k, lo, hi))
    print("conjunction,cycles_after_t0,btjd_mid,utc_mid,utc_earliest,utc_latest,half_width_d")
    for mid, lab, k, lo, hi in sorted(rows):
        print(f"{lab.split()[0]},{k},{mid:.3f},{btjd_to_utc(mid):%Y-%m-%d %H:%M},"
              f"{btjd_to_utc(lo):%Y-%m-%d %H:%M},{btjd_to_utc(hi):%Y-%m-%d %H:%M},{(hi - lo) / 2:.2f}")


if __name__ == "__main__":
    main()
