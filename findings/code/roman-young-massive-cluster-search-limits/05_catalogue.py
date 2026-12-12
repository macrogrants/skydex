import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v,"1")
import io, datetime, requests, pandas as pd, numpy as np
inp="work/muse_ymclusters/results/pixel_all.csv"
D=pd.read_csv(inp)
# catalogue-check every automated cluster_provisional, plus (for provenance) all TierA disc survivors if <=250 total; else provisional only (stated)
prov=D[D.class_auto=="cluster_provisional"].copy()
targets=D[D.tier=="A"].copy()
sel=prov if len(targets)>250 else (targets if len(prov)==0 else pd.concat([prov,targets]).drop_duplicates(subset=["target","ra","dec"]))
print(f"catalogue input rows={len(sel)} (provisional={len(prov)}, TierA_disc={len(targets)})")
S=requests.Session(); S.headers["User-Agent"]="python-requests"
EP="https://simbad.harvard.edu/simbad/sim-tap/sync"; NED="https://ned.ipac.caltech.edu/tap/sync"; R=10/3600.0
def q(adql,ep,fmt):
    try:
        data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",request="doQuery",lang="adql",format="csv",query=adql,QUERY=adql) if fmt=="both" else dict(request="doQuery",lang="adql",format="csv",query=adql)
        r=S.post(ep,data=data,timeout=60)
        if r.status_code==200 and not r.text.lstrip().startswith("<"):
            return pd.read_csv(io.StringIO(r.text)),ep
    except Exception as e:
        return None,str(e)
    return None,None
now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
log=[f"queries {now} UTC; input {inp} rows={len(sel)}"]
c,ep=q("SELECT main_id, ra, dec, rvz_redshift FROM basic WHERE rvz_redshift > 6.3 AND CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', 170.0062, 6.6901, 0.2)) = 1",EP,"lower")
sim_ok=c is not None and len(c)>0
log.append(f"SIMBAD control ULAS region: {'FAILED' if not sim_ok else str(len(c))+' rows '+';'.join(c.main_id.astype(str).head(3))}")
c2,ep2=q("SELECT prefname, ra, dec, z FROM NEDTAP.objdir WHERE z > 6.3 AND CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', 170.0062, 6.6901, 0.2)) = 1",NED,"both")
ned_ok=c2 is not None and len(c2)>0
log.append(f"NED control ULAS region: {'FAILED' if not ned_ok else str(len(c2))+' rows '+';'.join(c2.prefname.astype(str).head(3))}")
rows=[]
for _,r in sel.iterrows():
    rec=dict(target=r.target,tier=r.tier,ra=r.ra,dec=r.dec,class_auto=r.class_auto)
    if sim_ok:
        d,_=q(f"SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra}, {r.dec}, {R})) = 1",EP,"lower")
        if d is None: rec.update(simbad="NOT CHECKED (query failed)",simbad_id="",simbad_sep=np.nan,simbad_otype="")
        elif len(d)==0: rec.update(simbad="no match within 10 arcsec",simbad_id="",simbad_sep=np.nan,simbad_otype="")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(simbad=f"{d.main_id.iloc[j]} type={d.otype.iloc[j]}",simbad_id=d.main_id.iloc[j],simbad_sep=float(sep.iloc[j]),simbad_otype=str(d.otype.iloc[j]))
    else: rec.update(simbad="NOT CHECKED (control failed)",simbad_id="",simbad_sep=np.nan,simbad_otype="")
    if ned_ok:
        d,_=q(f"SELECT prefname, ra, dec, z, prefphytype FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', {r.ra}, {r.dec}, {R})) = 1",NED,"both")
        if d is None: rec.update(ned="NOT CHECKED (query failed)",ned_id="",ned_sep=np.nan,ned_type="")
        elif len(d)==0: rec.update(ned="no match within 10 arcsec",ned_id="",ned_sep=np.nan,ned_type="")
        else:
            sep=np.hypot((d.ra-r.ra)*np.cos(np.deg2rad(r.dec)),d.dec-r.dec)*3600; j=int(np.argmin(sep))
            rec.update(ned=f"{d.prefname.iloc[j]} type={d.prefphytype.iloc[j]} z={d.z.iloc[j]}",ned_id=d.prefname.iloc[j],ned_sep=float(sep.iloc[j]),ned_type=str(d.prefphytype.iloc[j]))
    else: rec.update(ned="NOT CHECKED (control failed)",ned_id="",ned_sep=np.nan,ned_type="")
    rows.append(rec); log.append(f"{r.target} {r.ra:.5f},{r.dec:+.5f} SIMBAD {rec['simbad']} | NED {rec['ned']}")
pd.DataFrame(rows).to_csv("work/muse_ymclusters/results/catalogue_matches.csv",index=False)
open("work/muse_ymclusters/results/catalogue_log.txt","w").write("\n".join(log)+"\n")
print("\n".join(log))
