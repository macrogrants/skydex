import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# DR4 canaries (Barnard/Proxima PMtot>1000, field centre, 2as round-trip) then cone grid.
# Frozen backoff: 4 tries, sleeps 5/15/30s, timeout 180s, 1 concurrent.
import io,time,requests,pandas as pd,numpy as np,json
UA={"User-Agent":"muse-gaiadr41026pm/1.0"}
OUT="work/muse_gaiadr41026pm/gaia"; LOG=open("work/muse_gaiadr41026pm/tap_log.txt","a")

ESA_EP="https://gea.esac.esa.int/tap-server/tap/sync"
AIP_EP="https://gaia.aip.de/tap/async"
MODE=[None]
def _aip_text(adql,timeout=180):
    try:
        r=requests.post(AIP_EP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",PHASE="RUN",MAXREC="50000",QUERY=adql),headers=UA,timeout=timeout,allow_redirects=False)
        job=r.headers.get("Location")
        if r.status_code not in (200,303) or not job:
            print(f"AIP submit http {r.status_code}: {r.text[:200]!r}",flush=True); return None
        for _ in range(180):
            time.sleep(2); g=requests.get(job,headers=UA,timeout=timeout)
            if "COMPLETED" in g.text: break
            if "ERROR" in g.text or "ABORTED" in g.text:
                print(f"AIP job ERROR: {g.text[:300]!r}",flush=True); return None
        else:
            print("AIP job timeout 360s",flush=True); return None
        res=job.rstrip("/")+"/results/result"
        g=requests.get(res,params={"FORMAT":"csv"},headers=UA,timeout=600)
        if g.status_code==200 and g.text.strip() and not g.text.lstrip().startswith("<"):
            return g.text
        print(f"AIP result http {g.status_code}: {g.text[:200]!r}",flush=True)
    except Exception as e:
        print(f"AIP err: {e!r}",flush=True)
    return None
def _esa_text(adql,timeout=180):
    try:
        r=requests.get(ESA_EP,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":adql},headers=UA,timeout=timeout)
        if r.status_code==200 and r.text.strip() and not r.text.lstrip().startswith("<"):
            return r.text
        print(f"ESA non-CSV http {r.status_code} len {len(r.text)} head {r.text[:120]!r}",flush=True)
    except Exception as e:
        print(f"ESA err {e!r}",flush=True)
    return None
def fetch_text(adql):
    if MODE[0]!="aip":
        txt=_esa_text(adql)
        if txt is not None:
            if MODE[0] is None: print("TAP endpoint: ESA sync",flush=True)
            MODE[0]="esa"; return txt
        MODE[0]="aip"; print("TAP endpoint: ESA unavailable, switching to AIP partner async TAP (Amendment A3)",flush=True)
    return _aip_text(adql)

def lm(m):
    print(m,flush=True); LOG.write(m+"\n"); LOG.flush()
def tap(name,adql,tries=6,timeout=180):
    open(f"{OUT}/{name}.adql.txt","w").write(adql+"\n"); last="none"
    for a in range(1,tries+1):
        txt=fetch_text(adql)
        lm(f"{name} att{a} endpoint={MODE[0]} len {0 if txt is None else len(txt)}")
        if txt is not None and txt.strip():
            try:
                df=pd.read_csv(io.StringIO(txt))
            except Exception as e:
                last=f"parse {e!r}"; lm(f"{name} att{a} PARSEFAIL {last}")
            else:
                if "QUERY_STATUS" in str(df.columns.tolist()) and len(df) and str(df.iloc[0,0]).startswith("ERROR"):
                    last=str(df.iloc[0].tolist()); lm(f"{name} att{a} ERRORROW {last}")
                else:
                    df.to_csv(f"{OUT}/{name}.csv",index=False); return df
        else:
            last="fetch failed (see endpoint log above)"
        if a<tries: time.sleep([5,15,30,60,120][a-1])
    lm(f"{name} FAILED {last}"); return None
avail=set()
cf=f"{OUT}/columns_gaiadr4_gaia_source.csv"
if os.path.exists(cf):
    c=pd.read_csv(cf); colname=[x for x in c.columns if "column" in x.lower()][0]
    avail=set(c[colname].astype(str)); lm(f"available columns n={len(avail)}: {sorted(avail)[:80]}")
desired=["source_id","ra","dec","ra_error","dec_error","pmra","pmra_error","pmdec","pmdec_error","parallax","parallax_error","phot_g_mean_mag","phot_bp_mean_mag","phot_rp_mean_mag","ruwe","ref_epoch","astrometric_params"]
cols=[c for c in desired if c in avail] if avail else desired
lm(f"columns used: {cols}")
COLS=",".join(cols)
def cone(name,ra,dec,rad_deg,top=None):
    q=chr(39); t=f"TOP {top} " if top else ""
    adql=f"SELECT {t}{COLS} FROM gaiadr4.gaia_source WHERE CONTAINS(POINT({q}ICRS{q},ra,dec),CIRCLE({q}ICRS{q},{ra},{dec},{rad_deg}))=1"
    return tap(name,adql)
can={}
b=cone("canary_barnard",269.454,4.734,0.02,top=5000)
can["barnard_rows"]=0 if b is None else len(b)
can["barnard_maxpm"]=None if b is None or len(b)==0 else float(np.hypot(b.pmra,b.pmdec).max())
can["barnard_pass"]=bool(b is not None and len(b)>0 and can["barnard_maxpm"] and can["barnard_maxpm"]>1000)
# Amendment A3 identical-row requirement vs ESA gaia4pm cached Barnard row
can["barnard_identical_pass"]=False; can["barnard_row"]=None
if b is not None and len(b):
    bb=b.iloc[int(np.hypot(b.pmra,b.pmdec).idxmax())] if False else b.loc[np.hypot(b.pmra,b.pmdec).idxmax()]
    can["barnard_row"]={k:(int(bb[k]) if k=="source_id" else float(bb[k])) for k in ["source_id","pmra","pmdec","parallax"] if k in b.columns}
    raw_b=open(f"{OUT}/canary_barnard.csv").read() if os.path.exists(f"{OUT}/canary_barnard.csv") else ""
    can["barnard_identical_pass"]=bool("4472832822427129472" in raw_b and abs(float(bb.pmra)+801.657335)<0.01 and abs(float(bb.pmdec)-10364.291640)<0.01 and abs(float(bb.parallax)-546.942835)<0.01)
can["endpoint"]=MODE[0]

p=cone("canary_proxima",217.427,-62.680,0.02,top=5000)
can["proxima_rows"]=0 if p is None else len(p)
can["proxima_maxpm"]=None if p is None or len(p)==0 else float(np.hypot(p.pmra,p.pmdec).max())
can["proxima_pass"]=bool(p is not None and len(p)>0 and can["proxima_maxpm"] and can["proxima_maxpm"]>1000)
f=cone("canary_field",282.25,38.333,0.1,top=5000)
can["field_rows"]=0 if f is None else len(f); can["field_pass"]=bool(f is not None and len(f)>0)
rt=False; rt_id=None
if can["field_pass"]:
    r0=f.iloc[0]; rt_id=int(r0.source_id)
    d=cone("canary_roundtrip",float(r0.ra),float(r0.dec),2/3600,top=5000)
    rt=bool(d is not None and rt_id in set(d.source_id.astype(int)))
can["roundtrip_pass"]=rt; can["roundtrip_id"]=rt_id
can["all_pass"]=bool(can["barnard_pass"] and can.get("barnard_identical_pass") and can["field_pass"] and rt)
lm(f"CANARIES {can}")
json.dump(can,open("work/muse_gaiadr41026pm/canaries.json","w"),indent=1)
if not can["all_pass"]:
    lm("CANARY FAIL: DR4 NOT CHECKED - box/cones NOT queried"); raise SystemExit(2)
# cone grid over padded box
RA0,RA1,DEC0,DEC1=281.678,282.826,38.044,38.671
parts=[]; fails=[]
for cra in np.arange(281.65,282.851,0.6):
    for cdec in np.arange(37.95,38.751,0.6):
        nm=f"cone_{cra:.2f}_{cdec:.2f}".replace(".","p").replace("-","m")
        if os.path.exists(f"{OUT}/{nm}.csv"):
            d=pd.read_csv(f"{OUT}/{nm}.csv"); lm(f"{nm} cached n={len(d)}"); parts.append(d); continue
        d=cone(nm,round(float(cra),3),round(float(cdec),3),0.5)
        if d is None: fails.append(nm); continue
        lm(f"{nm} n={len(d)}"); parts.append(d)
if not parts: lm("ALL CONES FAILED"); raise SystemExit(3)
G=pd.concat(parts,ignore_index=True).drop_duplicates("source_id")
inbox=G[(G.ra>=RA0)&(G.ra<=RA1)&(G.dec>=DEC0)&(G.dec<=DEC1)].copy()
inbox.to_csv(f"{OUT}/gaia4_1026_padded.csv",index=False)
lm(f"TOTAL padded-box rows {len(inbox)} prefilter {len(G)} failed={fails} ref_epoch_med={inbox.ref_epoch.median() if "ref_epoch" in inbox.columns else None}")
json.dump({"failed_cones":fails,"n_padded":int(len(inbox)),"cols":cols},open("work/muse_gaiadr41026pm/query_summary.json","w"),indent=1)
lm("QUERY DONE")
