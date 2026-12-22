"""Epoch-matched contrasts, quality checks and independent ZTF test."""
from replay import *

def parse(s):
    return np.fromstring(str(s).strip("()"),sep=",")

def tests(p):
    g=pd.read_csv(HERE/"gaia.csv")
    a,b=[g[g.source_id==s].sort_values("btjd").copy() for s in (A,B)]
    for d in [a,b]:
        d["f"]=d.g_flux/d.g_flux.median()
    q=pd.merge_asof(b,a,on="btjd",direction="nearest",tolerance=1/86400,suffixes=("_b","_a")).dropna(subset=["f_a"])
    t=q.btjd.to_numpy()
    contrast=100*(q.f_a-q.f_b).to_numpy()
    j,h=phase(t,p)
    sel=abs(h)<.88
    print("Pairs and in-window n",len(t),sum(sel))
    print("Contrast percentage points",contrast[sel].round(3),"max outside",round(max(contrast[~sel]),3))
    print("In-window total pair loss",np.round(100*(1-(q.g_flux_a+q.g_flux_b)[sel]/(a.g_flux.median()+b.g_flux.median())),3).to_numpy())
    print("Southern star bit-7 count, bit-6 count, AF min to max loss %, SM loss %")
    for _,r in q[sel].iterrows():
        flags=parse(r.phot_ccd_proc_flags_b)[1:10].astype(int)
        l=100*(1-parse(r.af_flux_b)/b.g_flux.median())
        print(round(r.btjd,5),sum((flags&128)>0),sum((flags&64)>0),
              np.round([min(l),max(l),100*(1-r.sm_flux_b/b.sm_flux.median())],3))
    # Same pair of windows at each one-minute origin. Rank distinct selected sets.
    sets=set()
    for offset in np.arange(1,p[1]*1440)/1440:
        _,h2=phase(t-offset,p)
        use=abs(h2)<.88
        if sum(use)==sum(sel) and not np.array_equal(use,sel):
            sets.add(tuple(np.where(use)[0]))
    print("Other distinct equal-count samples",len(sets))
    print("Largest other median, actual",np.round([max(np.median(contrast[list(x)]) for x in sets),np.median(contrast[sel])],3))
    print("Largest other minimum, actual",np.round([max(min(contrast[list(x)]) for x in sets),min(contrast[sel])],3))
    print("Disjoint sets and best median",len([x for x in sets if not any(sel[list(x)])]),
          round(max(np.median(contrast[list(x)]) for x in sets if not any(sel[list(x)])),3))

def ground(p):
    d=pd.read_csv(HERE/"ztf.csv")
    for cut in [np.inf,3]:
        a=d[d.chi<cut].copy()
        a["dm"]=a.mag-a.groupby("oid").mag.transform("median")
        j,h=phase(a.btjd.to_numpy(),p)
        for sec in (0,1):
            m=a[(j==sec)&(abs(h)<.44)].groupby("night").dm.median()
            print("ZTF chi cut",cut,"sequence",sec,"nights, fainter, median magnitude change",len(m),sum(m>0),round(m.median(),4))

if __name__=="__main__":
    d=fit_series()
    p=solve(d[d.ok])
    print(d[d.ok].groupby("j").agg({"depth":"median","width":"median","k":"size"}))
    tests(p)
    ground([E0,P0,S0*P0])
    ground(p)
