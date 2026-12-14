import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import pandas as pd

# Frozen sample (RULES.md, 2026-12-14). Metadata only; no pixel values.
# 1018: F146 OK exptime>60 NONE stare; epochA 2026-11-17 / epochB >=2026-11-29;
# drop first exposure of each epoch, then 3 at round(k*(N-1)/2) (Amendment 1,
# 2026-12-14, timing mechanics); all 18 det.
# 1006: CT1 prog=1006 rows; per filter earliest/latest date, drop first
# exposure of the filter-date, take first remaining; earliest 18 det,
# latest 6-det subset (PR1084 design).
SUBSET = ["wfi01","wfi04","wfi07","wfi10","wfi13","wfi16"]
ALLDET = [f"wfi{i:02d}" for i in range(1, 19)]
rows = []
notes = []

d = pd.read_csv("data/index/exposures_1018.csv", dtype={"exp": str})
d = d[(d["filt"]=="F146") & (d["quality"]=="OK") & (d["exptime"]>60) & (d["dither"]=="NONE")].sort_values("start").reset_index(drop=True)
for tier, sel in (("epochA", d[d["start"].str[:10]=="2026-11-17"]),
                  ("epochB", d[d["start"]>="2026-11-29"])):
    pool = sel.iloc[1:].reset_index(drop=True)  # drop first chronological exposure of the epoch
    n = len(pool)
    idx = sorted({round(k*(n-1)/2) for k in range(3)})
    print("1018", tier, "pool after drop-first N=", n, "indices", idx, flush=True)
    assert len(idx) == 3, (tier, idx)
    for i in idx:
        r = pool.iloc[i]
        for det in ALLDET:
            rows.append(dict(prog=1018, filt="F146", tier=tier, date=str(r["start"])[:10], exp=str(r["exp"]),
                             start=r["start"], mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]),
                             det=det, epoch_index=int(i), epoch_n=int(n)))

d6 = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv", dtype={"exp": str})
d6 = d6[d6["prog"]==1006].sort_values("start").reset_index(drop=True)
d6 = d6.drop_duplicates("exp").reset_index(drop=True)
print("1006 distinct exposures", len(d6), "filters", sorted(d6["filt"].unique()), flush=True)
assert set(d6["filt"].str.lower().unique()) == {"f062","f087","f106","f129","f146","f158","f184","f213"}
for filt_lo in sorted(d6["filt"].str.lower().unique()):
    fd = d6[d6["filt"].str.lower()==filt_lo].sort_values("start").reset_index(drop=True)
    filt = filt_lo.upper()
    dates = sorted(fd["start"].str[:10].unique())
    for tier, dat in (("earliest", dates[0]), ("latest", dates[-1])):
        day = fd[fd["start"].str[:10]==dat].reset_index(drop=True)
        if len(day) < 2:
            notes.append(f"1006 {filt} {tier} {dat}: fewer than 2 exposures, cannot drop first")
            continue
        r = day.iloc[1]  # drop first chronological exposure of the filter-date, take first remaining
        dets = ALLDET if tier=="earliest" else SUBSET
        for det in dets:
            rows.append(dict(prog=1006, filt=filt, tier=tier, date=dat, exp=str(r["exp"]),
                             start=r["start"], mjd_mid=float(r["mjd_mid"]), exptime=float(r["exptime"]),
                             det=det, epoch_index=0, epoch_n=0))

out = pd.DataFrame(rows)
os.makedirs("work/muse_lmcreadnoise", exist_ok=True)
out.to_csv("work/muse_lmcreadnoise/sample.csv", index=False)
print(out.groupby(["prog","filt","tier","exp","exptime"]).size().reset_index(name="ndet").to_string(index=False))
print("total detector-exposures", len(out), "exposures", out.drop_duplicates(["prog","exp"]).shape[0])
for nn in notes: print("NOTE", nn)
assert len(out) == 300, f"expected 300 detector-exposures (Amendment 1), got {len(out)}"
print("MANIFEST_DONE")
