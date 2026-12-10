"""Cross-match six targets + positive controls against public spectroscopic archives.
Every query result is stored (status + rows) in ../out/xmatch/<service>.json.  A FAIL is never counted as 'no match'.
Search radius: 5 arcsec box/cone unless noted.   Run: python3 04_xmatch.py [service ...]
"""
from common import *
import os, math, concurrent.futures as cf
OUT="../out/xmatch"; os.makedirs(OUT,exist_ok=True)
R=5.0/3600.0
ALL=dict(TARGETS); ALL.update(CONTROLS)
def box(t, rac="ra", decc="dec", r=R):
    dra=r/max(math.cos(math.radians(t["dec"])),1e-3)
    return f"{rac} between {t['ra']-dra:.6f} and {t['ra']+dra:.6f} and {decc} between {t['dec']-r:.6f} and {t['dec']+r:.6f}"
def cone(t, rac="ra", decc="dec", r=R):
    return f"1=CONTAINS(POINT('ICRS',{rac},{decc}),CIRCLE('ICRS',{t['ra']:.6f},{t['dec']:.6f},{r:.6f}))"
def run(service, fn, names=None):
    res={}
    path=f"{OUT}/{service}.json"
    if os.path.exists(path): res=json.load(open(path))
    for name,t in ALL.items():
        if names and name not in names: continue
        if name in res and all(v["status"]=="OK" for v in res[name].values()): continue
        res[name]=fn(name,t)
        for k,v in res[name].items():
            print(f"[{service}] {name} | {k} -> {v['status']} n={len(v['rows'])}"); sys.stdout.flush()
        json.dump(res,open(path,"w"),indent=0)
        time.sleep(1.0)
    return res
def pack(s,rows,q): return dict(status=s,rows=rows,query=q,when=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()))

# ---------------- APOGEE DR17 (SkyServer DR17)
def apogee17(name,t):
    o={}
    q=f"select apogee_id,ra,dec,nvisits,snr,vhelio_avg,vscatter,verr,starflag,gaiaedr3_source_id from apogeeStar where {box(t)}"
    o["apogeeStar"]=pack(*skyserver("dr17",q),q)
    q=f"select apogee_id,ra,dec,plate,mjd,jd,snr,vhelio,vrelerr,starflag,dateobs from apogeeVisit where {box(t)} order by jd"
    o["apogeeVisit"]=pack(*skyserver("dr17",q,timeout=90,tries=4),q)
    return o
# ---------------- SDSS-V DR19 (SkyServer DR19): APOGEE DRP visits, BOSS spAll, legacy SpecObjAll
def sdss19(name,t):
    o={}
    q=f"select APOGEE_ID,RA,DEC,MJD,JD,SNR,VRAD,VRELERR,STARFLAGS,DATEOBS,TELESCOPE,N_COMPONENTS from apogee_drp_allvisit where {box(t,'RA','DEC')} order by JD"
    o["apogee_drp_allvisit"]=pack(*skyserver("dr19",q),q)
    q=f"select APOGEE_ID,RA,DEC,NVISITS,VRAD,VSCATTER,VERR,GAIA_SOURCEID from apogee_drp_allstar where {box(t,'RA','DEC')}"
    o["apogee_drp_allstar"]=pack(*skyserver("dr19",q),q)
    q=f"select field,mjd,catalogid,plug_ra,plug_dec,programname,firstcarton,class,subclass,z,z_err,zwarning,sn_median_all,elodie_z,elodie_z_err,nexp,exptime from mos_sdssv_boss_spall where {box(t,'plug_ra','plug_dec')}"
    o["mos_sdssv_boss_spall"]=pack(*skyserver("dr19",q,timeout=90,tries=4),q)
    q=f"select * from spAll_allepoch where {box(t,'fiber_ra','fiber_dec')}"
    o["spAll_allepoch"]=pack(*skyserver("dr19",q,timeout=90,tries=4),q)
    q=f"select specObjID,ra,dec,plate,mjd,fiberID,survey,programname,class,subClass,z,zErr,zWarning,snMedian,elodieZ,elodieZErr from SpecObjAll where {box(t)}"
    o["SpecObjAll"]=pack(*skyserver("dr19",q,timeout=90,tries=4),q)
    q=f"select sdss_id,ra,dec,gaia_dr3_source_id,mjd,telescope,snr,v_rad,e_v_rad,xcsao_v_rad,xcsao_e_v_rad from boss_net_boss_visit where {box(t)}"
    o["boss_net_boss_visit"]=pack(*skyserver("dr19",q),q)
    return o
# ---------------- GALAH DR4 (Data Central TAP)
DC="https://datacentral.org.au/vo/tap"
def galah4(name,t):
    o={}
    for tab in ("mainspectable","mainstartable"):
        cols="sobject_id,gaiadr3_source_id,mjd,ra,dec,flag_sp,flag_red,snr_px_ccd2,rv_comp_1,e_rv_comp_1,rv_gaia_dr3,teff,logg,fe_h"
        q=f"select {cols} from galah_dr4.{tab} where {box(t)}"
        o[tab]=pack(*tap(DC,q,timeout=120),q)
    return o
# ---------------- RAVE DR6 + LAMOST DR9 (ESA Gaia archive 'external' schema)
GA="https://gea.esac.esa.int/tap-server/tap"
def esa_external(name,t):
    o={}
    q=f"select * from external.ravedr6 where {cone(t,'ra_input','dec_input')}"
    o["external.ravedr6"]=pack(*tap(GA,q,timeout=120),q)
    for tab in ("lamost_dr9_lrs","lamost_dr9_mrs"):
        q=f"select * from external.{tab} where {cone(t)}"
        o["external."+tab]=pack(*tap(GA,q,timeout=120),q)
    return o
# ---------------- RAVE (GAVO mirror; DR5-era 'rave.main') and VizieR(IDIA) RAVE DR6
GAVO="https://dc.g-vo.org/tap"
def rave_gavo(name,t):
    q=f"select rave_obs_id,raveid,raj2000,dej2000,rv,e_rv,obsdate,snr_k from rave.main where {cone(t,'raj2000','dej2000')}"
    return {"rave.main":pack(*tap(GAVO,q,timeout=120),q)}
# ---------------- DESI DR1 (NOIRLab Data Lab)
DL="https://datalab.noirlab.edu/tap"
def desi1(name,t):
    o={}
    q=f"select targetid,survey,program,healpix,z,zerr,zwarn,spectype,subtype,coadd_numexp,coadd_exptime,min_mjd,max_mjd,mean_mjd,mean_fiber_ra,mean_fiber_dec from desi_dr1.zpix where {box(t,'mean_fiber_ra','mean_fiber_dec')}"
    o["zpix"]=pack(*tap(DL,q,timeout=120),q)
    q=f"select targetid,survey,program,tileid,lastnight,z,zerr,zwarn,spectype,coadd_numexp,min_mjd,max_mjd,mean_fiber_ra,mean_fiber_dec from desi_dr1.ztile where {box(t,'mean_fiber_ra','mean_fiber_dec')}"
    o["ztile"]=pack(*tap(DL,q,timeout=120),q)
    q=f"select * from desi_dr1.mws where {box(t,'target_ra','target_dec')}"
    o["mws"]=pack(*tap(DL,q,timeout=120),q)
    return o
def sdss17_datalab(name,t):
    q=f"select specobjid,ra,dec,plate,mjd,fiberid,survey,programname,class,subclass,z,zerr,zwarning,snmedian,elodiez,elodiezerr from sdss_dr17.specobjall where {box(t)}"
    return {"sdss_dr17.specobjall":pack(*tap(DL,q,timeout=120),q)}
# ---------------- ESO archive: Phase 3 products (ivoa.ObsCore) and raw science spectra (dbo.raw)
ESO="https://archive.eso.org/tap_obs"
def eso(name,t):
    o={}
    q=f"select dp_id,target_name,instrument_name,obs_collection,dataproduct_type,t_min,t_exptime,snr,proposal_id,obs_release_date from ivoa.ObsCore where intersects(s_region,circle('ICRS',{t['ra']:.6f},{t['dec']:.6f},{R:.6f}))=1 and dataproduct_type='spectrum'"
    o["phase3_spectra"]=pack(*tap(ESO,q,timeout=120),q)
    q=(f"select dp_id,object,target,instrument,dp_cat,dp_type,dp_tech,mjd_obs,exposure,prog_id,pi_coi,release_date,ra,dec from dbo.raw where "
       f"ra between {t['ra']-30/3600/max(math.cos(math.radians(t['dec'])),1e-3):.6f} and {t['ra']+30/3600/max(math.cos(math.radians(t['dec'])),1e-3):.6f} and dec between {t['dec']-30/3600:.6f} and {t['dec']+30/3600:.6f} "
       f"and dp_cat='SCIENCE' and instrument in ('HARPS','FEROS','UVES','ESPRESSO','XSHOOTER','GIRAFFE','FLAMES','CORALIE','NIRPS','CRIRES','FORS2','EFOSC','SOFI','EMMI','MUSE')")
    o["raw_spectrographs_30arcsec"]=pack(*tap(ESO,q,timeout=120),q)
    return o
# ---------------- Keck Observatory Archive
KOA="https://koa.ipac.caltech.edu/TAP"
def koa(name,t):
    o={}
    for tab in ("koa_hires","koa_esi","koa_deimos","koa_lris","koa_kpf","koa_nirspec"):
        q=f"select koaid,targname,date_obs,progpi,ra,dec from {tab} where contains(point('icrs',ra,dec),circle('icrs',{t['ra']:.6f},{t['dec']:.6f},{20/3600:.6f}))=1"
        o[tab]=pack(*tap(KOA,q,timeout=120),q)
    return o
# ---------------- SIMBAD (CfA mirror; data ingested to 2026-10-14)
SIM="https://simbad.cfa.harvard.edu/simbad/sim-tap"
def simbad(name,t):
    o={}
    q=f"select oid,main_id,otype,ra,dec,rvz_radvel,rvz_err,rvz_bibcode,rvz_qual,nbref from basic where {cone(t)}"
    s,rows=tap(SIM,q,timeout=90); o["basic"]=pack(s,rows,q)
    if rows:
        oid=rows[0]["oid"]
        q=f"select * from mesVelocities where oidref={oid}"
        o["mesVelocities"]=pack(*tap(SIM,q,timeout=90),q)
        q=f"select r.bibcode,r.title from has_ref h join ref r on h.oidbibref=r.oidbib where h.oidref={oid}"
        o["refs"]=pack(*tap(SIM,q,timeout=90),q)
    return o
# ---------------- CADC (CFHT/ESPaDOnS, Gemini, DAO, ... all spectra)
CADC="https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus"
def cadc(name,t):
    q=(f"select o.collection,o.instrument_name,o.target_name,p.dataProductType,p.time_bounds_lower,p.time_exposure,o.proposal_id,p.dataRelease from caom2.Observation o join caom2.Plane p on o.obsID=p.obsID "
       f"where INTERSECTS(p.position_bounds,CIRCLE('ICRS',{t['ra']:.6f},{t['dec']:.6f},{R:.6f}))=1 and p.dataProductType='spectrum'")
    return {"caom2_spectra":pack(*tap(CADC,q,timeout=150),q)}

SERVICES=dict(sdss17_datalab=sdss17_datalab,apogee17=apogee17,sdss19=sdss19,galah4=galah4,esa_external=esa_external,rave_gavo=rave_gavo,desi1=desi1,eso=eso,koa=koa,simbad=simbad,cadc=cadc)
if __name__=="__main__":
    want=sys.argv[1:] or list(SERVICES)
    with cf.ThreadPoolExecutor(len(want)) as ex:
        futs={ex.submit(run,s,SERVICES[s]):s for s in want}
        for f in cf.as_completed(futs):
            try: f.result(); print("DONE",futs[f])
            except Exception as e: print("CRASH",futs[f],repr(e)[:300])
            sys.stdout.flush()
