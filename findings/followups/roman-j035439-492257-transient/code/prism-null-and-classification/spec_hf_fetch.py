"""Task 8 (optional item): fetch the Level-2 prism cal images (data, dq) of the WFI05 exposures covering the known transient H-F
(268.437769, +64.894942) from the public bucket (HTTP range reads; nothing else is kept) and store them as float32 arrays with dq != 0
set to NaN in work/transients2/spec/hf/img/<exposure>.npy, plus a table of start time / exposure time / roll / undispersed pixel.
Exposures: program 1042 (298 s; two pointings, each observed on 2026-11-15, 11-18 [before first detection 11-28] and 11-30, 12-06
[after]) and program 1028 (12 x 601 s on 2026-11-29).  usage: spec_hf_fetch.py"""
import os, sys, numpy as np, pandas as pd, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_calio as C
W = "work/transients2/spec/hf"; os.makedirs(W + "/img", exist_ok=True)
R = pd.read_csv("work/transients2/spec/coverage_known.csv"); h = R[(R.id == "H-F") & (R.detector == "WFI05") & (R.element == "PRISM") & (R.start_utc >= "2026-11-10")].sort_values("start_utc")
rows = []
for r in h.itertuples():
    key = "roman/public/%d/L2/%s_cal.asdf" % (r.program, r.exposure); f = "%s/img/%s.npy" % (W, r.exposure)
    out, meta = C.read_cal(key, names=("data", "dq")); a = np.array(out["data"], np.float32); a[out["dq"] != 0] = np.nan; np.save(f, a)
    rows.append(dict(exposure=r.exposure, program=r.program, start=meta["start"], exptime=meta["exptime"], roll_ref=meta["roll_ref"], ra_ref=meta["ra_ref"], dec_ref=meta["dec_ref"], x=r.x_undispersed, y=r.y_undispersed,
                     median=float(np.nanmedian(a)), dq_frac=float((out["dq"] != 0).mean())))
    print(rows[-1], flush=True)
pd.DataFrame(rows).to_csv(W + "/hf_exposures.csv", index=False)
