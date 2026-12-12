"""Inputs for the class fits (cls_classify.py, RULES_classification.txt) of the thirteen program-1084 changing sources.
Per object: work/transients2/p1084_b/<id>/lc_all.csv (every date and filter except F146, whose zero point has no star check; statistical errors, the fitter adds its own 5 per cent term)
and one row of work/transients2/p1084_b/objects.csv.  Flux mode by rule R0 with amendments A3 and A4: "baseline" (one free constant per
filter, so that only changes of flux are fitted) when an extended Roman catalogue source lies at the position or within 1.0 arcsec or
within twice its semi-major axis, or when the faintest date of each filter (filters with at least two dates) combined is above 5 sigma;
"raw" otherwise.  No spectroscopic redshift was found for any of the thirteen (hostz.json, archives).  Two photometric redshifts
from the Legacy Surveys DR8 table of Duncan 2022 (VII/292) are used as priors under rule A3 (host adopted when dA < 4), each flagged:
F04, the source itself (0.04 arcsec; 0.405 +- 0.246, quality flag 0); F21, the galaxy 1.7 arcsec away (dA 3.5; 0.497 +- 0.130,
quality flag 1; the association with the compact varying source is not secure).  That table is not in the rule's priority list
(it ranks DR10 and DR9), so the free-redshift result is the one quoted first.  All other objects: zkind = none.
usage: p1084b_classprep.py"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p1084b_lib as B
PZ = {"P1084_F04": (0.405, 0.246, "Legacy Surveys DR8 photo-z (Duncan 2022) of the source itself, 0.04 arcsec; quality flag 0"),
      "P1084_F21": (0.497, 0.130, "Legacy Surveys DR8 photo-z (Duncan 2022) of the galaxy 1.7 arcsec away (dA 3.5); association not secure")}
HZ = json.load(open(B.OUT + "hostz.json")) if os.path.exists(B.OUT + "hostz.json") else {}; rows = []
for cid in B.IDS:
    l = B.lc(cid); l = l[l.filt != "f146"]; os.makedirs(B.OUT + cid, exist_ok=True); l[["epoch", "mjd", "filt", "n_exp", "flux_nJy", "err_nJy"]].to_csv(B.OUT + cid + "/lc_all.csv", index=False)
    s = 0.0; w = 0.0
    for filt, g in l.groupby("filt"):
        if len(g) < 2: continue
        m = g.loc[g.flux_nJy.idxmin()]; s += m.flux_nJy / m.err_nJy ** 2; w += 1 / m.err_nJy ** 2
    faint = s / np.sqrt(w) if w > 0 else 0.0
    me = json.load(open(B.OUT + cid + "/roman_self.json")); nb = pd.read_csv(B.OUT + cid + "/roman_neighbours.csv"); ext = nb[(nb.ext >= 0.5) & ((nb.sep < 1.0) | (nb.sep < 2 * nb.semimajor))]
    selfext = me["reference"].get("n_rows", 0) > 0 and me["reference"].get("extended_fraction", 0) >= 0.5
    mode = "baseline" if (selfext or len(ext) or faint > 5) else "raw"
    d = HZ.get(cid + " mw_dust", {}).get("result") or {}; ebv = d.get("ebv_sandf_mean", 0.030)
    why = "; ".join(x for x in ["extended catalogue source at the position" if selfext else "", "extended source within 1 arcsec or twice its semi-major axis (%.2f arcsec)" % ext.sep.min() if len(ext) else "", "faintest dates combine to %.1f sigma" % faint] if x)
    rows.append(dict(id=cid, lcfile=B.OUT + cid + "/lc_all.csv", tag="p1084_b", status="new", prog=1084, mwebv=round(ebv, 4), flux=mode, zkind="phot" if cid in PZ else "none", z=PZ[cid][0] if cid in PZ else "", zlo=round(PZ[cid][0] - PZ[cid][1], 3) if cid in PZ else "", zhi=round(PZ[cid][0] + PZ[cid][1], 3) if cid in PZ else "", zsource=PZ[cid][2] if cid in PZ else "no redshift found", host_desc="", note="flux mode: %s" % why))
    print(cid, mode, "|", why, "| E(B-V)", ebv, "| points", len(l), "filters", l.filt.nunique())
pd.DataFrame(rows).to_csv(B.OUT + "objects.csv", index=False)
