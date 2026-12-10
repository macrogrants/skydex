"""Step 7: public spectra within 5" of each pair (and validation targets, and +3' shifted negative controls).
DESI DR1 (Data Lab desi_dr1.zpix), SDSS DR17 (Data Lab sdss_dr17.specobj), SPARCL index (Data Lab sparcl.main:
SDSS-DR17 / BOSS-DR17 / DESI-DR1), SDSS DR18 and DR19 SpecObjAll (SkyServer SQL), LAMOST DR10 v2.0 LRS cone search.
Distances to each Euclid component are reported so fibre blending (<1.5") can be judged."""
from common import *
import urllib.request, urllib.parse, re
R=5.0
import subprocess
def curl(u,timeout=40):
    """SkyServer and LAMOST stalled under urllib on 2026-12-10 but answered curl; use curl for these two."""
    p=subprocess.run(["curl","-sL","-m",str(timeout),"-A",UA["User-Agent"],u],capture_output=True)
    if p.returncode!=0: raise LookupFailed(f"curl exit {p.returncode}")
    return p.stdout.decode("utf-8","replace")
VAL=json.load(open(HERE+"/validation_targets.json"))
comp=list(csv.DictReader(open(OUT+"/components.csv")))
P=[("pair",p["uid"],f(p["ra"]),f(p["dec"])) for p in pairs()]
T=P+[("positive_control",v["name"],v["ra"],v["dec"]) for v in VAL]+[("negative_control",u+"_shift3arcmin",ra,de+0.05) for _,u,ra,de in P]
def box(ra,de,ra_c="ra",de_c="dec"):
    cd=math.cos(math.radians(de)); dr=R/3600
    return f"{ra_c} BETWEEN {ra-dr/cd} AND {ra+dr/cd} AND {de_c} BETWEEN {de-dr} AND {de+dr}"
def desi(ra,de):
    r=tap("datalab",f"SELECT targetid,mean_fiber_ra,mean_fiber_dec,z,zerr,zwarn,spectype,survey,program,zcat_primary FROM desi_dr1.zpix WHERE {box(ra,de,'mean_fiber_ra','mean_fiber_dec')}",timeout=90)
    return [{"id":x["targetid"],"ra":x["mean_fiber_ra"],"dec":x["mean_fiber_dec"],"z":x["z"],"cls":x["spectype"],"warn":x["zwarn"],"info":x["survey"]+"/"+x["program"]+" primary="+x["zcat_primary"]} for x in r]
def sdss17(ra,de):
    r=tap("datalab",f"SELECT specobjid,ra,dec,z,zerr,zwarning,class,plate,mjd,fiberid FROM sdss_dr17.specobj WHERE {box(ra,de)}",timeout=90)
    return [{"id":x["specobjid"],"ra":x["ra"],"dec":x["dec"],"z":x["z"],"cls":x["class"],"warn":x["zwarning"],"info":f"{x['plate']}-{x['mjd']}-{x['fiberid']}"} for x in r]
def sparcl(ra,de):
    r=tap("datalab",f"SELECT sparcl_id,ra,dec,redshift,redshift_warning,spectype,data_release FROM sparcl.main WHERE {box(ra,de)}",timeout=90)
    return [{"id":x["sparcl_id"],"ra":x["ra"],"dec":x["dec"],"z":x["redshift"],"cls":x["spectype"],"warn":x["redshift_warning"],"info":x["data_release"]} for x in r]
def skyserver(dr):
    def fn(ra,de):
        # indexed neighbour function (a BETWEEN box on SpecObjAll was too slow)
        q=f"SELECT s.specObjID,s.ra,s.dec,s.z,s.class,s.zWarning,s.survey,s.plate,s.mjd,s.fiberID FROM dbo.fGetNearbySpecObjAllEq({ra},{de},{R/60}) n JOIN SpecObjAll s ON s.specObjID=n.specObjID"
        u=f"https://skyserver.sdss.org/{dr}/SkyServerWS/SearchTools/SqlSearch?"+urllib.parse.urlencode({"cmd":q,"format":"csv"})
        t=curl(u)
        if "specObjID" not in t and "No rows" not in t and t.strip()!="#Table1": raise LookupFailed(t[:150])
        rows=list(csv.DictReader(io.StringIO("\n".join(l for l in t.splitlines() if not l.startswith("#")))))
        return [{"id":x["specObjID"],"ra":x["ra"],"dec":x["dec"],"z":x["z"],"cls":x["class"],"warn":x["zWarning"],"info":f"{x['survey']} {x['plate']}-{x['mjd']}-{x['fiberID']}"} for x in rows]
    return fn
def lamost(ra,de):
    u=f"https://www.lamost.org/dr10/v2.0/voservice/conesearch?ra={ra}&dec={de}&sr={R/3600}"
    t=curl(u)
    if 'QUERY_STATUS" value="OK"' not in t: raise LookupFailed(t[:200])
    names=re.findall(r'<FIELD[^>]*name="([^"]+)"',t); out=[]
    for tr in re.findall(r"<TR>(.*?)</TR>",t,flags=re.S):
        v=re.findall(r"<TD>(.*?)</TD>|<TD/>",tr,flags=re.S); d=dict(zip(names,v))
        out.append({"id":d.get("obsid"),"ra":d.get("ra"),"dec":d.get("dec"),"z":d.get("z"),"cls":d.get("class","")+" "+d.get("subclass",""),"warn":"","info":"obsdate "+d.get("obsdate","")})
    return out
SV=[("DESI DR1 zpix (Data Lab)",desi),("SDSS DR17 specobj (Data Lab)",sdss17),("SPARCL main (Data Lab)",sparcl),("SDSS DR18 SpecObjAll (SkyServer)",skyserver("dr18")),("SDSS DR19 SpecObjAll (SkyServer)",skyserver("dr19")),("LAMOST DR10 v2.0 LRS cone",lamost)]
only=sys.argv[1:]; res=[]
for sname,fn in SV:
    if only and not any(o.lower() in sname.lower() for o in only): continue
    for grp,nm,ra,de in T:
        r=None; err=""
        for k in range(3):
            try: r=fn(ra,de); break
            except Exception as e: err=repr(e)[:150]; time.sleep(3)
        if r is None: res.append({"service":sname,"group":grp,"target":nm,"status":"LOOKUP_FAILED","info":err}); continue
        r=[x for x in r if sep_arcsec(ra,de,f(x["ra"]),f(x["dec"]))<=R]
        if not r: res.append({"service":sname,"group":grp,"target":nm,"status":"NO_SPECTRUM"})
        for x in r:
            x.update({"service":sname,"group":grp,"target":nm,"status":"SPECTRUM","d_pos":round(sep_arcsec(ra,de,f(x["ra"]),f(x["dec"])),2)})
            cs=[c for c in comp if c["uid"]==nm]
            if cs:
                d={("AB"[int(c["comp"])-1]):round(sep_arcsec(f(x["ra"]),f(x["dec"]),f(c["ra"]),f(c["dec"])),2) for c in cs}
                x["d_A"]=d.get("A"); x["d_B"]=d.get("B")
            res.append(x)
        time.sleep(0.3)
    sub=[x for x in res if x["service"]==sname]
    print("==",sname,"| failed:",sum(x["status"]=="LOOKUP_FAILED" for x in sub),"of",len(sub),"| pairs with spectrum:",sorted({x["target"] for x in sub if x["status"]=="SPECTRUM" and x["group"]=="pair"}),"| neg-control spectra:",sum(x["status"]=="SPECTRUM" and x["group"]=="negative_control" for x in sub),flush=True)
    for x in sub:
        if x["status"]=="SPECTRUM" and x["group"]!="negative_control": print("  ",x["group"],x["target"],"d=",x["d_pos"],"dA",x.get("d_A"),"dB",x.get("d_B"),"z=",x["z"],x["cls"],"warn",x["warn"],x["info"],flush=True)
    fl=[x for x in sub if x["status"]=="LOOKUP_FAILED"]
    if fl: print("   FAILED e.g.",fl[0]["target"],fl[0]["info"],flush=True)
wcsv(OUT+"/spectra"+("_"+"_".join(only).replace(" ","") if only else "")+".csv",res,["service","group","target","status","id","ra","dec","d_pos","d_A","d_B","z","cls","warn","info"])
