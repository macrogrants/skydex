#!/usr/bin/env python3
"""How common are Gaia DR4 variability flags among ordinary sample members?  Negative control for the DR4 novelty path.
Usage: 15_dr4_baserate.py <sample_members.csv> <out.json>"""
import requests, io, json, sys, pandas as pd, time
H={"User-Agent":"astro-research-script/1.0"}; ESA="https://gea.esac.esa.int/tap-server/tap/sync"
def q(s):
    for a in range(3):
        try:
            r=requests.post(ESA,data={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":s},headers=H,timeout=150)
            if r.status_code==200: return pd.read_csv(io.StringIO(r.text))
            e="FAILED http %d %s"%(r.status_code,r.text[:200])
        except Exception as x: e="FAILED "+repr(x)[:100]
        time.sleep(8)
    return e
out={}
ids=[1843141341993171968,3108637650283074560,4280702545677588736,4280744911231881216,253473271710973952,1843141410712649728]
t=q("SELECT * FROM gaiadr4.vari_classifier_result WHERE source_id IN (%s)"%",".join(map(str,ids)))
if isinstance(t,str): print(t)
else:
    out["classifier"]={}
    for r in t.to_dict("records"):
        pr={k:v for k,v in r.items() if k.startswith("prob_") and v==v}; top=sorted(pr.items(),key=lambda x:-x[1])[:4]
        out["classifier"][str(r["source_id"])]=dict(best=str(r.get("classifier_best_class_name")),best_prob=r.get("classifier_best_class_prob"),top=top)
        print(r["source_id"],r.get("classifier_name"),r.get("classifier_best_class_name"),r.get("classifier_best_class_prob"),top)
m=pd.read_csv(sys.argv[1]); col=[c for c in m.columns if "Gaia" in c or c=="sid"][0]
s=m.sample(400,random_state=1)[col].astype(int).tolist(); lst=",".join(map(str,s+[1843141410712649728]))
a=q("SELECT source_id,phot_variable_flag FROM gaiadr4.gaia_source WHERE source_id IN (%s)"%lst)
out["flag_random400"]=a if isinstance(a,str) else a[a.source_id.isin(s)].phot_variable_flag.value_counts().to_dict()
out["flag_neighbour"]=a if isinstance(a,str) else a[a.source_id==1843141410712649728].phot_variable_flag.tolist()
b=q("SELECT source_id,classifier_best_class_name FROM gaiadr4.vari_classifier_result WHERE source_id IN (%s)"%lst)
out["classifier_random400"]=b if isinstance(b,str) else dict(n=int(b.source_id.isin(s).sum()),classes=b[b.source_id.isin(s)].classifier_best_class_name.fillna("none").value_counts().to_dict(),neighbour=int((b.source_id==1843141410712649728).sum()))
for tb in ("vari_unsupervised","vari_yso"):
    c=q("SELECT source_id FROM gaiadr4.%s WHERE source_id IN (%s)"%(tb,lst)); out[tb+"_random400"]=c if isinstance(c,str) else int(c.source_id.isin(s).sum())
print(json.dumps({k:v for k,v in out.items() if k!="classifier"},indent=1)); json.dump(out,open(sys.argv[2],"w"),indent=1,default=str)
