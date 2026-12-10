"""Step 6: remote cone queries (5") per pair, validation target and shifted negative control:
Milliquas v8 (HEASARC TAP, table milliquas), SIMBAD (CfA mirror TAP; CDS Strasbourg was unavailable),
NED (objdir TAP), Gaia FPR lens_candidates, Gaia DR4 grav_lens_component, Gaia DR3/DR4 qso_candidates.
Any failure is written as LOOKUP_FAILED."""
from common import *
import urllib.request, urllib.parse
R=5.0
VAL=json.load(open(HERE+"/validation_targets.json"))
P=[("pair",p["uid"],f(p["ra"]),f(p["dec"])) for p in pairs()]
T=P+[("positive_control",v["name"],v["ra"],v["dec"]) for v in VAL]+[("negative_control",u+"_shift3arcmin",ra,de+0.05) for _,u,ra,de in P]
def heasarc(ra,de):
    cd=math.cos(math.radians(de)); dr=R/3600
    q=f"SELECT name,ra,dec,broad_type,rmag,redshift,ref_name,class FROM milliquas WHERE ra BETWEEN {ra-dr/cd} AND {ra+dr/cd} AND dec BETWEEN {de-dr} AND {de+dr}"
    d=urllib.parse.urlencode({"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"text","QUERY":q}).encode()
    t=urllib.request.urlopen(urllib.request.Request("https://heasarc.gsfc.nasa.gov/xamin/vo/tap/sync",data=d,headers=UA),timeout=90).read().decode()
    if "QUERY_STATUS" in t and "ERROR" in t: raise LookupFailed(t[:200])
    rows=[]
    for ln in t.splitlines():
        c=[x.strip() for x in ln.split("|")]
        if len(c)>=8:
            try: float(c[1]); float(c[2])
            except ValueError: continue
            rows.append({"name":c[0],"ra":c[1],"dec":c[2],"info":f"type={c[3]} R={c[4]} z={c[5]} ref={c[6]}"})
    return rows
TAPS["simbad"]="https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"; TAPS["ned"]="https://ned.ipac.caltech.edu/tap/sync"
def simbad(ra,de):
    r=tap("simbad",f"SELECT main_id,otype,ra,dec,rvz_redshift FROM basic WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{de},{R/3600}))",timeout=60)
    return [{"name":x["main_id"],"ra":x["ra"],"dec":x["dec"],"info":f"otype={x['otype']} z={x['rvz_redshift']}"} for x in r]
def ned(ra,de):
    r=tap("ned",f"SELECT prefname,ra,dec,prefphytype,z FROM NEDTAP.objdir WHERE 1=CONTAINS(POINT('J2000',ra,dec),CIRCLE('J2000',{ra},{de},{R/3600}))",timeout=90)
    return [{"name":x["prefname"],"ra":x["ra"],"dec":x["dec"],"info":f"type={x['prefphytype']} z={x['z']}"} for x in r]
def gbox(ra,de,rc,dc):
    cd=math.cos(math.radians(de)); dr=R/3600
    return f"{rc} BETWEEN {ra-dr/cd} AND {ra+dr/cd} AND {dc} BETWEEN {de-dr} AND {de+dr}"
def gfpr(ra,de):
    r=tap("gaia",f"SELECT name,source_id,ra_component,dec_component,n_components,g_mag_component FROM gaiafpr.lens_candidates WHERE {gbox(ra,de,'ra_component','dec_component')}",timeout=120)
    return [{"name":x["name"],"ra":x["ra_component"],"dec":x["dec_component"],"info":f"ncomp={x['n_components']} G={x['g_mag_component']}"} for x in r]
def gdr4lens(ra,de):
    r=tap("gaia",f"SELECT name,lens_source_id,ra,dec,n_components,g_mag,is_quasar FROM gaiadr4.grav_lens_component WHERE {gbox(ra,de,'ra','dec')}",timeout=120)
    return [{"name":x["name"],"ra":x["ra"],"dec":x["dec"],"info":f"ncomp={x['n_components']} G={x['g_mag']} is_quasar={x['is_quasar']}"} for x in r]
def gqso(rel):
    def fn(ra,de):
        zc="q.redshift_qsoc"
        r=tap("gaia",f"SELECT g.source_id,g.ra,g.dec,g.phot_g_mean_mag,{zc} FROM gaia{rel}.gaia_source AS g JOIN gaia{rel}.qso_candidates AS q ON g.source_id=q.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),CIRCLE('ICRS',{ra},{de},{R/3600}))",timeout=90)
        return [{"name":x["source_id"],"ra":x["ra"],"dec":x["dec"],"info":f"G={x['phot_g_mean_mag']} z_qsoc={x['redshift_qsoc']}"} for x in r]
    return fn
SV=[("Milliquas v8 (HEASARC)",heasarc),("SIMBAD (CfA mirror)",simbad),("NED objdir",ned),("Gaia FPR lens_candidates",gfpr),("Gaia DR4 grav_lens_component",gdr4lens),("Gaia DR3 qso_candidates",gqso("dr3")),("Gaia DR4 qso_candidates",gqso("dr4"))]
only=[a for a in sys.argv[1:]]
res=[]
for sname,fn in SV:
    if only and not any(o.lower() in sname.lower() for o in only): continue
    for grp,nm,ra,de in T:
        try:
            r=None
            for k in range(2):
                try: r=fn(ra,de); break
                except LookupFailed: raise
                except Exception as e: err=repr(e)[:150]; time.sleep(4)
            if r is None: raise LookupFailed(err)
            if not r: res.append({"service":sname,"group":grp,"target":nm,"status":"NO_MATCH"})
            for x in r:
                x.update({"service":sname,"group":grp,"target":nm,"status":"MATCH","d_arcsec":round(sep_arcsec(ra,de,f(x["ra"]),f(x["dec"])),2)})
                if x["d_arcsec"]<=R: res.append(x)
            if r and not any(z.get("target")==nm and z["service"]==sname for z in res): res.append({"service":sname,"group":grp,"target":nm,"status":"NO_MATCH"})
        except LookupFailed as e:
            res.append({"service":sname,"group":grp,"target":nm,"status":"LOOKUP_FAILED","info":str(e)[:120]})
        time.sleep(0.35)
    sub=[x for x in res if x["service"]==sname]
    print("==",sname,"| failed:",sum(x["status"]=="LOOKUP_FAILED" for x in sub),"| pair matches:",sum(x["status"]=="MATCH" and x["group"]=="pair" for x in sub),"| neg-control matches:",sum(x["status"]=="MATCH" and x["group"]=="negative_control" for x in sub),flush=True)
    for x in sub:
        if x["status"]=="MATCH" or (x["status"]=="LOOKUP_FAILED" and x["group"]!="negative_control"): print("  ",x["group"],x["target"],x["status"],x.get("name",""),x.get("d_arcsec",""),x.get("info",""),flush=True)
    wcsv(OUT+"/lensdb_remote"+("_"+"_".join(only) if only else "")+".csv",res,["service","group","target","status","name","ra","dec","d_arcsec","info"])
