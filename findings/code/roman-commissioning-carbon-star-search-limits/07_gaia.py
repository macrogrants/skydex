"""Gaia DR3 match for pixel passers (RULES). Reuses cached gaiaorphans box query
(work/muse_gaiaorphans/gaia/, controls in its gaia_query_log.txt) + fresh ESA TAP
controls here. Matches within 1 and 5 arcsec (no PM propagation: Gaia epoch 2016
vs Roman 2026; 5 arcsec match is labelled unpropagated). Shifted control (+60as Dec)."""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import io, glob, datetime, requests, numpy as np, pandas as pd
from scipy.spatial import cKDTree
UA={"User-Agent":"python-requests"}; EP="https://gea.esac.esa.int/tap-server/tap/sync"
def q(adql):
    r=requests.get(EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=180)
    if r.status_code==200 and "source_id" in r.text[:300]: return pd.read_csv(io.StringIO(r.text))
    return None
log=[f"gaia check {datetime.datetime.now(datetime.timezone.utc).isoformat()}"]
ctrl=q("SELECT TOP 5 source_id,ra,dec,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',101.287,-16.716,0.1))=1")
log.append(f"Gaia control Sirius-field cone: {0 if ctrl is None else len(ctrl)} rows")
gaia_ok = ctrl is not None and len(ctrl)>0
inp="work/muse_carbonstars/pixel_passed_carbon.csv"
if not os.path.exists(inp): inp="work/muse_carbonstars/candidates_carbon.csv"; log.append(f"pixel_passed absent, using {inp}")
D=pd.read_csv(inp,dtype={"prog":str})
# cached boxes
cache={}
for prog in ["1049","1062"]:
    f=f"work/muse_gaiaorphans/gaia/gaia_{prog}.csv"
    cache[prog]=pd.read_csv(f) if os.path.exists(f) else None
f1084=["work/muse_gaiaorphans/gaia/gaia_1084.csv"]+sorted(glob.glob("work/muse_gaiaorphans/gaia/gaia_1084east_*.csv"))
cache["1084"]=pd.concat([pd.read_csv(f) for f in f1084 if os.path.exists(f)],ignore_index=True).drop_duplicates("source_id") if f1084 else None
def unit(ra,dec):
    ra=np.deg2rad(np.asarray(ra,float)); dec=np.deg2rad(np.asarray(dec,float)); return np.c_[np.cos(dec)*np.cos(ra),np.cos(dec)*np.sin(ra),np.sin(dec)]
trees={}
for prog,G in cache.items():
    if G is not None and len(G): trees[prog]=(G,cKDTree(unit(G.ra,G.dec)))
rows=[]
for i,r in D.iterrows():
    rec=dict(ra=float(r.ra),dec=float(r.dec),prog=str(r.prog))
    if not gaia_ok or str(r.prog) not in trees:
        rec.update(gaia="NOT CHECKED (control failed or no cached box)"); rows.append(rec); continue
    G,tr=trees[str(r.prog)]
    rec["n_gaia_1as"]=-1; rec["n_gaia_5as"]=-1  # filled from nearest sep below
    # nearest + shifted
    d,j=tr.query(unit([r.ra],[r.dec])); g=G.iloc[int(j[0])]
    sep=float(d[0])*206264.806
    rec.update(gaia_sep_arcsec=sep,gaia_source_id=str(g.source_id),gaia_G=float(g.phot_g_mean_mag),parallax=float(g.parallax),parallax_error=float(g.parallax_error),pmra=float(g.pmra),pmdec=float(g.pmdec))
    rec["n_gaia_1as"]=int(sep<=1); rec["n_gaia_5as"]=int(sep<=5)
    rec["parallax_sig"]=float(g.parallax/g.parallax_error) if pd.notna(g.parallax_error) and g.parallax_error>0 else np.nan
    ds,js=tr.query(unit([r.ra],[r.dec+60/3600])); rec["gaia_shifted60_sep_arcsec"]=float(ds[0])*206264.806
    rec["gaia"]="match<=5as" if sep<=5 else "no match within 5as (nearest %.1f)"%sep
    rows.append(rec)
pd.DataFrame(rows).to_csv("work/muse_carbonstars/gaia_matches_carbon.csv",index=False)
open("work/muse_carbonstars/gaia_log_carbon.txt","w").write("\n".join(log)+"\n")
print("\n".join(log)); print(pd.DataFrame(rows).to_string())
