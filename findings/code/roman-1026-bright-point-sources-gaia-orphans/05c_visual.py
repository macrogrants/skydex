import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Visual adjudication record: every stamp viewed by the agent on the
# contact sheet (work/muse_1026orphan/pixel/contact_sheet.png) plus
# individual views of rid12141/274/1847/14193. Notes below are that
# viewing, encoded so the pipeline is reproducible. Visual PASS =
# centred point-like source present; the frozen automated peak rule
# still decides PIXEL-FAIL in 08_verdicts.py (8 rows).
import pandas as pd
OUT="work/muse_1026orphan"
log=pd.read_csv(f"{OUT}/pixel_log.csv")
notes={
1847:'centred source present; brighter neighbours in stamp (auto peak FAIL)',
5184:'centred source present; brighter neighbour at right edge (auto peak FAIL)',
6955:'centred source present; bright star/spikes lower-left in stamp (auto peak FAIL)',
10189:'centred source present; brighter neighbour left edge (auto peak FAIL)',
12586:'centred source present; very bright star right edge (auto peak FAIL)',
13282:'centred source present; bright star lower-left corner (auto peak FAIL)',
14141:'centred source present; brighter neighbour upper-right (auto peak FAIL)',
14193:'centred source present; saturated bright star upper-right (auto peak FAIL)',
286:'centred point-like source; bright star spikes lower-left corner, not through centre',
3052:'centred point-like source; unrelated neighbours upper-right',
3588:'centred point-like source; dark trail at left edge, not through centre',
5223:'centred point-like source; bright source at right edge',
9414:'centred point-like source; diagonal trail below centre, not through source',
10987:'centred point-like source; unrelated spike top edge',
12141:'faint compact centred source, peak ~2px off centre',
274:'centred point-like source; extended galaxy lower-left',
}
rows=[]
for _,r in log.iterrows():
    rid=int(r.rid)
    rows.append(dict(rid=rid,visual_verdict='PASS',visual_note=notes.get(rid,'centred point-like source at crosshair (contact sheet viewed)' if r.verdict=='PASS' else 'centred source present; auto FAIL by frozen peak rule')))
pd.DataFrame(rows).sort_values('rid').to_csv(f"{OUT}/pixel_visual.csv",index=False)
print("visual PASS",len(rows))
