"""Dedupe table vs deepvar diagnostics + pfaceclipse passers (RULES sec.3,9)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import pandas as pd, numpy as np

OUT = "./work/muse_deltasct/results"
ours = pd.read_csv(f"{OUT}/ls_shard0.csv").set_index("rid")
dv = pd.read_csv("./work/muse_deepvar/results/ls_all.csv").set_index("rid")
vet = pd.read_csv("./work/muse_deepvar/results/vet_diagnostics.csv").set_index("rid")
pface = {
    61772: "pfaceclipse passer BLS P2.34d depth0.75: pixel FAIL (wild-cell artefact)",
    78397: "pfaceclipse passer BLS P1.56d depth0.22: pixel FAIL (5.3% vs 21.9%)",
    819559: "pfaceclipse passer BLS P0.38d depth0.78: catalogue toggles, pixel constant (02b)",
}
rids = sorted(set(vet.index.astype(int)) | set(pface))
rows = []
for rid in rids:
    o = ours.loc[rid]; d = dv.loc[rid] if rid in dv.index else None
    v = vet.loc[rid] if rid in vet.index else None
    rows.append(dict(
        rid=rid, never_claim=int(rid in pface),
        our_P=float(o.P_best), our_power=float(o.power), our_amp=float(o.amp),
        our_fap=float(o.fap_baluev), our_screen_pass=int(o.screen_pass),
        deepvar_P=float(d.P_best) if d is not None else np.nan,
        deepvar_power=float(d.power) if d is not None else np.nan,
        deepvar_amp=float(d.amp) if d is not None else np.nan,
        deepvar_wild_cells=(str(v.wild_cells) if v is not None and pd.notna(v.wild_cells) else ""),
        pfaceclipse_disposition=pface.get(rid, ""),
        disposition="never claimed (artefact, RULES sec.3)" if rid in pface else "deepvar diagnostic; not a deltasct passer"))
pd.DataFrame(rows).to_csv(f"{OUT}/dedupe.csv", index=False)
print(pd.DataFrame(rows)[["rid","our_P","our_power","our_amp","our_screen_pass"]].to_string(index=False), flush=True)
print("DONE06_dedupe")
