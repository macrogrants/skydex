#!/usr/bin/env python3
"""Known-object check for candidate positions, with a positive control on every query path.
Each lookup returns ["ok", n_matches, detail] or ["FAILED", None, reason]; a failure is never counted as a non-match.
Usage: 09_novelty.py <candidates.csv: label,ra,dec,gaia_dr3> <out.json> [gsa_index.html] [lit_dir] [skydex_findings_dir]"""
import sys, io, json, time, re, glob, os, math, requests, pandas as pd, numpy as np
H={"User-Agent":"Mozilla/5.0 (archive-check script)"}
VZ=["https://vizier.cfa.harvard.edu/viz-bin/asu-tsv","http://vizier.china-vo.org/viz-bin/asu-tsv","https://vizier.cds.unistra.fr/viz-bin/asu-tsv"]
SB="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; ESA="https://gea.esac.esa.int/tap-server/tap/sync"
def get(url,**kw):
    r=requests.get(url,headers=H,timeout=kw.pop("timeout",60),**kw); r.raise_for_status(); return r
def wrap(f):
    def g(*a,**k):
        try: return list(f(*a,**k))
        except Exception as e: return ["FAILED",None,repr(e)[:160]]
    return g
def sep_as(ra1,de1,ra2,de2):
    a1,d1,a2,d2=map(math.radians,(ra1,de1,ra2,de2)); c=math.sin(d1)*math.sin(d2)+math.cos(d1)*math.cos(d2)*math.cos(a1-a2)
    return math.degrees(math.acos(max(-1,min(1,c))))*3600
@wrap
def vsx(ra,dec,rad=5):
    j=get("https://vsx.aavso.org/index.php",params={"view":"api.list","ra":ra,"dec":dec,"radius":rad/3600,"format":"json"}).json()
    o=j.get("VSXObjects",{}); o=o.get("VSXObject",[]) if isinstance(o,dict) else []
    return "ok",len(o),[(x.get("Name"),x.get("VariabilityType"),x.get("Period")) for x in o]
@wrap
def simbad(ra,dec,rad=5):
    q=f"SELECT main_id,otype,nbref,DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{ra},{dec}))*3600 AS sep FROM basic WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},{rad/3600}))=1"
    t=pd.read_csv(io.StringIO(get(SB,params={"request":"doQuery","lang":"adql","format":"csv","query":q}).text))
    return "ok",len(t),t.to_dict("records")
@wrap
def simbad_refs(ra,dec,rad=2):
    q=f"SELECT b.main_id,r.bibcode,r.title FROM basic b JOIN has_ref h ON h.oidref=b.oid JOIN ref r ON r.oidbib=h.oidbibref WHERE CONTAINS(POINT('ICRS',b.ra,b.dec),CIRCLE('ICRS',{ra},{dec},{rad/3600}))=1"
    t=pd.read_csv(io.StringIO(get(SB,params={"request":"doQuery","lang":"adql","format":"csv","query":q}).text))
    return "ok",len(t),t.to_dict("records")
def _vz(params,timeout=90):
    last="no attempt"
    for att in range(3):
        for base in VZ[:2]:
            try:
                r=requests.get(base,params=params,headers=H,timeout=timeout)
                if r.status_code!=200: last=f"http {r.status_code} {base}"; continue
                if "STDB_ERR" in r.text or "no connection" in r.text or "<html" in r.text[:300].lower(): last=f"server error page {base}"; continue
                return r.text
            except Exception as e: last=repr(e)[:100]
        time.sleep(4*(att+1))
    raise RuntimeError(last)
@wrap
def vizier(ra,dec,src,rad=5):
    txt=_vz({"-source":src,"-c":f"{ra} {dec:+}","-c.rs":rad,"-out.max":20})
    rows=[l for l in txt.split("\n") if l.strip() and not l.startswith("#")]
    return "ok",max(0,len(rows)-3),rows[3:6]
@wrap
def vizier_all(ra,dec,rad=2):
    txt=_vz({"-c":f"{ra} {dec:+}","-c.rs":rad,"-out.max":3,"-out":"_r"},timeout=100)
    names=[n for n in re.findall(r"#Name: (\S+)",txt) if "/" in n]
    if "#RESOURCE" not in txt: raise RuntimeError("no resource block")
    return "ok",len(names),names
@wrap
def esa(q):
    for att in range(3):
        r=requests.get(ESA,params={"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","QUERY":q},headers=H,timeout=150)
        if r.status_code==200: break
        time.sleep(15)
    else: raise RuntimeError(f"http {r.status_code} {r.text[:200]}")
    t=pd.read_csv(io.StringIO(r.text)); return "ok",len(t),t.to_dict("records")[:3]
_gsa=None
@wrap
def gsa(ra,dec,rad=5,html=None):
    global _gsa
    if _gsa is None:
        try:
            t=pd.read_csv(io.StringIO(get("http://gsaweb.ast.cam.ac.uk/alerts/alerts.csv",timeout=40).text)); t.columns=[c.strip().strip("#") for c in t.columns]
            rc=[c for c in t.columns if c.lower().startswith("ra")][0]; dc=[c for c in t.columns if c.lower().startswith("dec")][0]
            _gsa=("live alerts.csv",[(n,float(a),float(d)) for n,a,d in zip(t.iloc[:,0],t[rc],t[dc])])
        except Exception as e:
            if not html: raise
            s=open(html).read(); recs=[]
            for m in re.finditer(r'\{"name": "Gaia\d\d[a-z]+".*?"rvs": (?:true|false)\}',s):
                try: j=json.loads(m.group(0)); recs.append((j["name"],float(j["ra"]),float(j["dec"])))
                except Exception: pass
            _gsa=("archived index (Wayback 2026-12-05; live site timed out)",recs)
    src,recs=_gsa; m=[n for n,a,d in recs if abs(d-dec)<0.1 and sep_as(ra,dec,a,d)<rad]
    return "ok",len(m),m+[f"source={src}",f"n_alerts={len(recs)}"]
@wrap
def tns(ra,dec,rad=5):
    for att in range(3):
        r=requests.get("https://www.wis-tns.org/search",params={"ra":ra,"decl":dec,"radius":rad,"coords_unit":"arcsec","format":"csv"},headers=H,timeout=60)
        if r.status_code==200 and r.text.startswith('"ID"'): break
        time.sleep(20)
    else: raise RuntimeError(f"http {r.status_code} {r.text[:60]!r}")
    L=[l for l in r.text.strip().split("\n") if l]; return "ok",len(L)-1,[l[:60] for l in L[1:3]]
@wrap
def alerce(ra,dec,rad=3):
    j=get("https://api.alerce.online/ztf/v1/objects/",params={"ra":ra,"dec":dec,"radius":rad}).json(); it=j.get("items",[])
    return "ok",len(it),[(x.get("oid"),x.get("ndet"),x.get("class"),x.get("firstmjd"),x.get("lastmjd")) for x in it]
@wrap
def fink(ra,dec,rad=3):
    r=requests.post("https://api.ztf.fink-portal.org/api/v1/conesearch",json={"ra":ra,"dec":dec,"radius":rad,"columns":"i:objectId,d:tns"},headers=H,timeout=90); r.raise_for_status()
    j=r.json(); return "ok",len(j),sorted({str(x.get("i:objectId")) for x in j})[:5]
@wrap
def arxiv(term):
    for att in range(3):
        r=requests.get("http://export.arxiv.org/api/query",params={"search_query":f'all:"{term}"',"max_results":5},headers=H,timeout=60)
        if r.status_code==200: break
        time.sleep(20*(att+1))
    else: raise RuntimeError(f"http {r.status_code}")
    if "<feed" not in r.text: raise RuntimeError(r.text[:80])
    n=int(re.search(r"totalResults[^>]*>(\d+)<",r.text).group(1)); return "ok",n,re.findall(r"<id>(http://arxiv.org/abs/[^<]+)</id>",r.text)
@wrap
def openalex(term):
    for att in range(4):
        r=requests.get("https://api.openalex.org/works",params={"filter":f'fulltext.search:"{term}"',"per-page":5},headers=H,timeout=60)
        if r.status_code==200: break
        time.sleep(20*(att+1))
    else: raise RuntimeError(f"http {r.status_code}")
    j=r.json()
    return "ok",j["meta"]["count"],[(w.get("title") or "")[:80] for w in j["results"]]
@wrap
def local_list(ra,dec,path,rad=5):
    t=pd.read_csv(path); m=[i for i,(a,d) in enumerate(zip(t.ra,t.dec)) if sep_as(ra,dec,a,d)<rad]
    return "ok",len(m),t.iloc[m].to_dict("records")+[f"list_rows={len(t)}"]
@wrap
def skydex(ra,dec,sid,fdir,rad=60):
    hits=[]; n=0
    for f in glob.glob(os.path.join(fdir,"**","*.md"),recursive=True):
        s=open(f,errors="ignore").read(); n+=1
        if sid and str(sid) in s: hits.append(("id",os.path.basename(f)))
        for a,d in re.findall(r"ra_deg:\s*([0-9.]+)[,\s]+dec_deg:\s*([-+0-9.]+)",s):
            if sep_as(ra,dec,float(a),float(d))<rad: hits.append(("cone",os.path.basename(f)))
    for f in glob.glob(os.path.join(fdir,"code","**","*.csv"),recursive=True):
        if sid and str(sid) in open(f,errors="ignore").read(): hits.append(("id-in-csv",f[len(fdir):]))
    return "ok",len(hits),hits+[f"md_files={n}"]
CATS={"ASAS-SN variables (II/366)":"II/366/catv2021","ATLAS variables (J/AJ/156/241)":"J/AJ/156/241/table4","Chen+2020 ZTF periodic (J/ApJS/249/18)":"J/ApJS/249/18/table2",
      "Gaia DR3 vari_summary via VizieR (I/358)":"I/358/varisum","VSX via VizieR (B/vsx)":"B/vsx/vsx"}
def run(ra,dec,sid,gsa_html,lit,fdir):
    o={"VSX 5as":vsx(ra,dec),"SIMBAD 5as":simbad(ra,dec),"SIMBAD refs 2as":simbad_refs(ra,dec),"Gaia Science Alerts 5as":gsa(ra,dec,5,gsa_html),"TNS 5as":tns(ra,dec),
       "ALeRCE 3as":alerce(ra,dec),"Fink 3as":fink(ra,dec),"VizieR all tables 2as":vizier_all(ra,dec)}
    for k,s in CATS.items():
        if s: o[k+" 5as"]=vizier(ra,dec,s); time.sleep(0.5)
    if lit:
        for f in sorted(glob.glob(os.path.join(lit,"*.csv"))): o["list "+os.path.basename(f)+" 5as"]=local_list(ra,dec,f)
    if fdir: o["Skydex findings (id, 60as cone)"]=skydex(ra,dec,sid,fdir)
    if sid:
        o["Gaia DR3 phot_variable_flag (ESA)"]=esa(f"SELECT source_id,phot_variable_flag FROM gaiadr3.gaia_source WHERE source_id={sid} AND phot_variable_flag='VARIABLE'")
        o["Gaia DR3 vari_summary (ESA)"]=esa(f"SELECT source_id FROM gaiadr3.vari_summary WHERE source_id={sid}")
        o["Gaia DR4 phot_variable_flag (ESA)"]=esa(f"SELECT source_id,phot_variable_flag FROM gaiadr4.gaia_source WHERE source_id={sid} AND phot_variable_flag='VARIABLE'")
        o["arXiv API all-fields: Gaia id"]=arxiv(str(sid)); time.sleep(3)
        o["OpenAlex full text: Gaia id"]=openalex(str(sid))
    return o
if __name__=="__main__":
    gsa_html=sys.argv[3] if len(sys.argv)>3 else None; lit=sys.argv[4] if len(sys.argv)>4 else None; fdir=sys.argv[5] if len(sys.argv)>5 else None
    out={"date_utc":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"controls":{},"candidates":{}}
    C=out["controls"]; K=(100.29308,9.47597)  # KH 15D = V582 Mon
    C["VSX: KH 15D"]=vsx(*K); C["SIMBAD: KH 15D"]=simbad(*K); C["SIMBAD refs: KH 15D"]=simbad_refs(*K); C["SIMBAD refs: KH 15D"][2]=str(C["SIMBAD refs: KH 15D"][2])[:80]
    C["Gaia Science Alerts: Gaia21bcv"]=gsa(108.63865,-12.22426,5,gsa_html)
    C["TNS: SN 2023ixf"]=tns(210.910674,54.311651); C["ALeRCE: ZTF19acgfuql"]=alerce(344.36263,62.68541); C["Fink: ZTF19acgfuql"]=fink(344.36263,62.68541)
    C["VizieR all tables: KH 15D"]=vizier_all(*K)
    for k,s in CATS.items():   # path control: a 10 arcmin cone on NGC 2264 (dense in variables) must return rows from each catalogue
        if s: C[k+": 600as cone at NGC 2264"]=vizier(K[0],K[1],s,600)
    r=esa("SELECT TOP 1 source_id FROM gaiadr3.vari_summary"); 
    C["Gaia DR3 vari_summary (ESA): a row of the table"]=esa(f"SELECT source_id FROM gaiadr3.vari_summary WHERE source_id={r[2][0]['source_id']}") if r[0]=="ok" else r
    C["Gaia DR3 phot_variable_flag (ESA): same source"]=esa(f"SELECT source_id FROM gaiadr3.gaia_source WHERE source_id={r[2][0]['source_id']} AND phot_variable_flag='VARIABLE'") if r[0]=="ok" else r
    r=esa("SELECT TOP 1 source_id FROM gaiadr4.vari_rotation_modulation")
    C["Gaia DR4 phot_variable_flag (ESA): a source of vari_rotation_modulation"]=esa(f"SELECT source_id FROM gaiadr4.gaia_source WHERE source_id={r[2][0]['source_id']} AND phot_variable_flag='VARIABLE'") if r[0]=="ok" else r
    C["arXiv API: 'KH 15D'"]=arxiv("KH 15D"); C["OpenAlex full text: 'KH 15D'"]=openalex("KH 15D")
    if lit:
        for f in sorted(glob.glob(os.path.join(lit,"*.csv"))):
            t=pd.read_csv(f); C["list "+os.path.basename(f)+": its own first row"]=local_list(float(t.ra[0]),float(t.dec[0]),f)
    if fdir: C["Skydex: cep-ob3b position"]=skydex(344.36263,62.68541,None,fdir)
    for k,v in C.items(): print("CONTROL |",k,"|",v[0],v[1],str(v[2])[:140],flush=True)
    for c in pd.read_csv(sys.argv[1]).itertuples():
        o=run(c.ra,c.dec,int(c.gaia_dr3),gsa_html,lit,fdir); out["candidates"][c.label]=o
        for k,v in o.items(): print(c.label,"|",k,"|",v[0],v[1],str(v[2])[:220],flush=True)
    json.dump(out,open(sys.argv[2],"w"),indent=1,default=str)
