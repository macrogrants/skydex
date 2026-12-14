import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
# Visual second check of automatic SPIKE PASS_PSF stamps (RULES A2), from 03b montages viewed 2026-12-13.
# PASS = centred compact core visible. FAIL reasons: saturated-offset / blend / extended.
import pandas as pd
W="work/muse_1026flare"
VIS_PASS={108016,108140,108057,125766,99412,99345,90690,36563,99371,18452,264,
          36590,108217,36626,99484,64386,81297,117384,81336,45532,54991,134500}
REASON={15:"saturated-offset neighbour, no centred core",64043:"saturated-offset neighbour, no centred core",
        90536:"saturated-offset neighbour, no centred core",90530:"saturated-offset neighbour, no centred core",
        142954:"blend pair centred between cores",54761:"blend pair centred between cores",
        99384:"blend pair, merged double core",9723:"blend pair, merged double core",
        18530:"blend pair centred between cores",9774:"blend pair, merged double core",
        270:"blend pair centred between cores",36613:"blend pair, merged double core",
        99421:"blend pair, elongated double core",
        36513:"extended fuzzy host around core",27192:"extended galaxy pair",
        54628:"extended spiral galaxy",72580:"extended spiral galaxy",
        81203:"extended galaxy envelope, two cores",151935:"edge-on galaxy disc, no point core",
        80995:"extended galaxy envelope",18663:"diffuse extended patch, no compact core",
        45280:"extended galaxy pair"}
pix=pd.read_csv(f"{W}/results/pixel_verdicts.csv")
rows=[]
for _,r in pix[(pix.tier=="SPIKE")&(pix.verdict=="PASS_PSF")].iterrows():
    rid=int(r.rid)
    if rid in VIS_PASS: rows.append(dict(rid=rid,visual="PASS",reason="centred compact core visible"))
    else: rows.append(dict(rid=rid,visual="FAIL",reason=REASON.get(rid,"see montage")))
D=pd.DataFrame(rows)
assert set(D.rid)==set(pix[(pix.tier=="SPIKE")&(pix.verdict=="PASS_PSF")].rid), "visual roster mismatch"
D.to_csv(f"{W}/results/visual_verdicts.csv",index=False)
print(D.visual.value_counts().to_dict(),flush=True)
print(D.to_string(index=False),flush=True)
print("03c DONE")
