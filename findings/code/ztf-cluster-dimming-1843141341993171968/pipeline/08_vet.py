#!/usr/bin/env python3
"""Per-candidate vetting: every ZTF object (all fields, g/r/i) at the position, per-field depth in the event
window (split by field/CCD), photometric-quality columns in and out of the event, the same window in neighbouring
stars on the same CCD quadrant (systematics test), and Gaia DR3 sources within 5 arcsec (blend check).
Usage: 08_vet.py <label> <ra> <dec> <t0> <t1> [outdir=vet]"""
import sys, os, io, json, time, numpy as np, pandas as pd, requests
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import dipsearch as D
lab,ra,dec,t0,t1=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5]); od=sys.argv[6] if len(sys.argv)>6 else "vet"
H={"User-Agent":"astro-research-script/1.0"}; TAP="https://irsa.ipac.caltech.edu/TAP/sync"; LC="https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
def tap(q):
    for a in range(4):
        try:
            r=requests.post(TAP,data={"QUERY":q,"FORMAT":"csv"},headers=H,timeout=300)
            if r.status_code==200: return pd.read_csv(io.StringIO(r.text))
        except Exception as e: pass
        time.sleep(10)
    raise RuntimeError("TAP failed")
def lcs_irsa(ids,timeout=60):
    r=requests.post(LC,data=[("ID",str(i)) for i in ids]+[("FORMAT","csv")],headers=H,timeout=timeout)
    if r.status_code==200 and r.text.startswith("oid,"): return pd.read_csv(io.StringIO(r.text))
    raise RuntimeError(f"IRSA LC http {r.status_code}")
def lcs_snad(ids):
    out=[]
    for i in ids:
        for a in range(4):
            try:
                j=requests.get("https://db.ztf.snad.space/api/v3/data/dr24/oid/full/json",params={"oid":int(i)},headers=H,timeout=60).json().get(str(int(i)))
                if j: d=pd.DataFrame(j["lc"]); d["oid"]=int(i); d["catflags"]=0; d["filtercode"]=j["meta"]["filter"]; out.append(d)
                break
            except Exception as e: time.sleep(5)
        time.sleep(0.3)
    return pd.concat(out,ignore_index=True) if out else pd.DataFrame(columns=["oid","mjd","mag","magerr","catflags","filtercode"])
def lcs(ids,full=False):
    """Light curves by object ID.  full=True tries the IRSA API first (it carries chi, sharp, limitmag, airmass and the
    flagged epochs); otherwise, or if IRSA fails, the SNAD DR24 mirror (catflags==0 epochs, no quality columns)."""
    if full:
        try: res_src.append("IRSA"); return lcs_irsa(ids)
        except Exception as e: res_src[-1]="SNAD (IRSA light-curve API failed: %s)"%repr(e)[:60]
    return lcs_snad(ids)
res_src=[]
cols="oid,ra,dec,field,ccdid,qid,filtercode,nobsrel,ngoodobsrel,medianmag,medianabsdev,maxmag,minmag"
obj=tap(f"SELECT {cols} FROM ztf_objects_dr24 WHERE CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},0.000417))=1")
lc=lcs(obj.oid.tolist(),full=True); lc.to_csv(f"{od}/{lab}_lc.csv",index=False)
res=dict(label=lab,ra=ra,dec=dec,t0=t0,t1=t1,lc_source=res_src[-1],objects=obj.to_dict("records"),per_object=[],neighbours=[])
fig,ax=plt.subplots(2,1,figsize=(11,7),facecolor="#FAFAFA")
colr={"zg":"#4C8C6B","zr":"#C2584A","zi":"#8A6FB0"}; mk=["o","s","^","D","v","<",">"]
fields=sorted(obj.field.unique())
for o in obj.itertuples():
    d=lc[(lc.oid==o.oid)]; c=d[d.catflags==0]
    if len(c)<5: continue
    tn,mn=D.nightly(c.mjd.values,c.mag.values); base=np.median(mn[(tn<t0-5)|(tn>t1+5)]) if ((tn<t0-5)|(tn>t1+5)).sum()>3 else np.median(mn)
    inn=(tn>=t0)&(tn<=t1); cin=c[(c.mjd>=t0)&(c.mjd<=t1)]; cout=c[(c.mjd<t0-5)|(c.mjd>t1+5)]
    q=lambda x,k: float(np.median(x[k])) if (len(x) and k in x) else None
    res["per_object"].append(dict(oid=int(o.oid),field=int(o.field),ccd=int(o.ccdid),qid=int(o.qid),band=o.filtercode,n_nights=int(len(tn)),n_in=int(inn.sum()),
        base=float(base),depth_med_in=float(np.median(mn[inn]-base)) if inn.sum() else None,depth_max_in=float((mn[inn]-base).max()) if inn.sum() else None,
        frac_flagged_in=float((d[(d.mjd>=t0)&(d.mjd<=t1)].catflags!=0).mean()) if ((d.mjd>=t0)&(d.mjd<=t1)).sum() else None,
        chi_in=q(cin,"chi"),chi_out=q(cout,"chi"),sharp_in=q(cin,"sharp"),sharp_out=q(cout,"sharp"),limitmag_in=q(cin,"limitmag"),limitmag_out=q(cout,"limitmag"),
        airmass_in=q(cin,"airmass"),airmass_out=q(cout,"airmass")))
    for a in ax: a.plot(tn,mn-base,mk[fields.index(o.field)%7],ms=3,color=colr[o.filtercode],alpha=.75,label=f"{o.filtercode} f{o.field} c{o.ccdid}q{o.qid}")
for a in ax: a.invert_yaxis(); a.axvspan(t0,t1,color="#DDD",alpha=.5,lw=0); a.grid(alpha=.2); a.set_ylabel("mag - baseline"); a.set_facecolor("#FAFAFA")
pad=max(60,1.5*(t1-t0)); ax[1].set_xlim(t0-pad,t1+pad); ax[1].set_xlabel("MJD"); ax[0].legend(fontsize=6,ncol=4,frameon=False); ax[0].set_title(f"{lab}  RA {ra:.5f} Dec {dec:.5f}",fontsize=10)
# neighbours: same field/ccd/quadrant r objects within 3 arcmin, |dmag|<1.5, >=30 good obs
for o in obj[obj.filtercode=="zr"].itertuples():
    nb=tap(f"SELECT {cols} FROM ztf_objects_dr24 WHERE CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},0.05))=1 AND field={o.field} AND ccdid={o.ccdid} AND qid={o.qid} AND filtercode=\x27zr\x27 AND ngoodobsrel>=30")
    nb=nb[(nb.oid!=o.oid)&(abs(nb.medianmag-o.medianmag)<1.5)].copy()
    nb["sep"]=np.hypot((nb.ra-ra)*np.cos(np.deg2rad(dec)),nb.dec-dec)*3600; nb=nb[nb.sep>3].sort_values("sep").head(12)
    if not len(nb): continue
    nl=lcs(nb.oid.tolist()); nl=nl[nl.catflags==0]
    for n in nb.itertuples():
        c=nl[nl.oid==n.oid]
        if len(c)<10: continue
        tn,mn=D.nightly(c.mjd.values,c.mag.values); inn=(tn>=t0)&(tn<=t1); b=np.median(mn[~inn]) if (~inn).sum()>3 else np.median(mn)
        res["neighbours"].append(dict(ref_oid=int(o.oid),field=int(o.field),oid=int(n.oid),sep_arcsec=float(n.sep),medmag=float(n.medianmag),n_in=int(inn.sum()),
            depth_med_in=float(np.median(mn[inn]-b)) if inn.sum() else None,depth_max_in=float((mn[inn]-b).max()) if inn.sum() else None,sig=float(D.robust(mn)[1])))
# Gaia DR3 blend check (ESA archive), 5 arcsec
try:
    r=requests.get("https://gea.esac.esa.int/tap-server/tap/sync",params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":
        f"SELECT source_id,ra,dec,phot_g_mean_mag,bp_rp,parallax,pmra,pmdec,ruwe,phot_variable_flag,DISTANCE(POINT({ra},{dec}),POINT(ra,dec))*3600 AS sep FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({ra},{dec},{5/3600})) ORDER BY sep"},headers=H,timeout=120)
    res["gaia_5arcsec"]=pd.read_csv(io.StringIO(r.text)).to_dict("records") if r.status_code==200 else f"FAILED http {r.status_code}"
except Exception as e: res["gaia_5arcsec"]="FAILED "+repr(e)[:100]
fig.tight_layout(); fig.savefig(f"{od}/{lab}.png",dpi=110); json.dump(res,open(f"{od}/{lab}_vet.json","w"),indent=1,default=str)
P=pd.DataFrame(res["per_object"]); print(P.round(3).to_string()); N=pd.DataFrame(res["neighbours"]); print(N.round(3).to_string() if len(N) else "no neighbours"); print("gaia:",res["gaia_5arcsec"])
