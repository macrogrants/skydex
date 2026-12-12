import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
v=pd.read_csv("work/muse_lensedgal/pixel/verdicts.csv",low_memory=False)
# known flags were already applied at pixel-selection stage (known_flag/excl_flag in pixel_list);
# re-assert from finder output for the record
pl=pd.read_csv("work/muse_lensedgal/pixel_list.csv",low_memory=False)
pl["sysid"]=pl.control.astype(str)+"_"+pl.prog.astype(str)+"_"+pl.pixel_rank.astype(str)
m=pl.set_index("sysid")[["known_flag","excl_flag","known_name","known_sep"]]
v=v.join(m,on="sysid")
# catalogue checks were run only for PASS_PIXEL_PREKNOWN systems (checks_*.csv / checks_log.txt).
# A system is a final PASS only if pre-known pixel pass AND not known/excluded AND checks ran with
# no lens/quasar identification at lens or features. Checks parsing is conservative:
# any SIMBAD/NED row with otype/prefphytype indicating galaxy/lens at <3as of a FEATURE flags it;
# rows at the lens centre alone (the deflector itself) do not by themselves reject if earlier
# finder known_flag is False. This script records the inputs; the human-readable decision for
# each pre-known passer is read from checks_log.txt + checks_*.csv by the agent and encoded in
# final_decisions.csv if present (sysid,final_verdict,reason). Without that file, pre-known
# passers are NOT promoted (final = REJECTED-pending-checks), which is the safe default.
dec=None
if os.path.exists("work/muse_lensedgal/final_decisions.csv"):
    dec=pd.read_csv("work/muse_lensedgal/final_decisions.csv",low_memory=False).set_index("sysid")
def decide(r):
    if r.verdict!="PASS_PIXEL_PREKNOWN": return "REJECTED"
    if bool(r.get("known_flag",False)) or bool(r.get("excl_flag",False)): return "REJECTED_KNOWN"
    if dec is not None and r.sysid in dec.index:
        dv=str(dec.loc[r.sysid,"final_verdict"])
        if dv=="PASS": return "PASS"
        if dv.startswith("REJECTED"): return "REJECTED"
    return "REJECTED_PENDING_CHECKS"
v["final_verdict"]=v.apply(decide,axis=1)
v.to_csv("work/muse_lensedgal/final_verdicts.csv",index=False)
print(v.groupby(["control","final_verdict"]).size().to_string())
print(v[v.final_verdict=="PASS"].to_string(index=False) if (v.final_verdict=="PASS").any() else "no final PASS")
