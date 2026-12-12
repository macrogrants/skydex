import os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1"); os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
# Step 1: exposure selection per frozen RULES (2026-12-12) + tile amendment. Deterministic.
import csv, json
from collections import defaultdict

def rows_ok(prog):
    rows = list(csv.DictReader(open(f"data/index/exposures_{prog}.csv")))
    return [r for r in rows if r["quality"] == "OK"]

def pick(prog, filt, every=None, nwant=None):
    rows = sorted([r for r in rows_ok(prog) if r["filt"] == filt], key=lambda r: r["start"])
    if prog == "1018":
        groups = defaultdict(list)
        for r in rows:
            groups[(round(float(r["target_ra"]), 3), round(float(r["target_dec"]), 3))].append(r)
        gkey = max(groups, key=lambda k: len(groups[k]))
        rows = sorted(groups[gkey], key=lambda r: r["start"])
        n = nwant or 4
        if len(rows) <= n:
            return rows
        idx = sorted({round(i * (len(rows) - 1) / (n - 1)) for i in range(n)})
        return [rows[i] for i in idx]
    if prog == "1062":
        ref = min(rows_ok("1062"), key=lambda r: r["start"])
        ra0, dec0 = float(ref["target_ra"]), float(ref["target_dec"])
        rows = [r for r in rows if abs(float(r["target_ra"]) - ra0) < 0.1 and abs(float(r["target_dec"]) - dec0) < 0.1]
        return rows[::2]
    if every:
        return rows[::every]
    return rows

PLAN = [("1049", "F062", dict(every=2)), ("1049", "F158", dict(every=2)),
        ("1062", "F062", dict()), ("1062", "F087", dict()),
        ("1062", "F106", dict()), ("1062", "F129", dict()),
        ("1062", "F158", dict()), ("1062", "F184", dict()),
        ("1018", "F146", dict(nwant=4))]

def main():
    out = []; report = {}
    for prog, filt, kw in PLAN:
        chosen = pick(prog, filt, **kw)
        report[f"{prog}_{filt}"] = {"chosen": [r["exp"] for r in chosen],
                                    "chosen_starts": [r["start"] for r in chosen]}
        for r in chosen:
            out.append(dict(prog=prog, filt=filt, exp=r["exp"], start=r["start"],
                            target_ra=r["target_ra"], target_dec=r["target_dec"],
                            roll_ref=r["roll_ref"], exptime=r["exptime"]))
        print(prog, filt, "chosen", len(chosen), flush=True)
    os.makedirs("work/muse_psfshape", exist_ok=True)
    with open("work/muse_psfshape/exposures_selected.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    json.dump(report, open("work/muse_psfshape/exposure_inventory.json", "w"), indent=1)
    print("total exposures selected:", len(out))

if __name__ == "__main__":
    main()
