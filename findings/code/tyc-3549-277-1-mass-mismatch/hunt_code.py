#!/usr/bin/env python3
# Claude Science — the python cells of one conversation, exported 2026-12-20 07:54 UTC
# assembled by Claude Science from its record of each cell (the cell's code as read back after it ran) — the code that RAN, nothing re-derived but for ACCOUNT-ID-REMOVED, which stands for an account's folder in a path, and for a cell marked kept, which stands indented inside try/except and ends with the statement that failed; run it top to bottom in one interpreter

# ── cell 1 · run_egg0cfxpjqt8kav7gnecwvwppv · failed — as far as it ran: without the statement that failed in the chat at an import, and the lines after it ──
import numpy as np, requests, io, time, os
import pandas as pd

# ── cell 2 · run_b9zddew0s4hbsfn4gs4gpqg0gq · succeeded ─────────────────────────────────────────────
import numpy as np, requests, io, time, os
import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
seed = int(time.time()) % 10000000
print("seed", seed)
rng = np.random.default_rng(seed)
prev=[(4.4,44.6),(175.75,35.4),(256.65,21.1),(49.9,5.4),(228.475,-17.5)]
while True:
    ra = rng.uniform(0,360); dec = np.degrees(np.arcsin(rng.uniform(np.sin(np.radians(-60)), np.sin(np.radians(60)))))
    c = SkyCoord(ra*u.deg, dec*u.deg)
    if abs(c.galactic.b.deg) > 15 and all(c.separation(SkyCoord(a*u.deg,b*u.deg)).deg>10 for a,b in prev): break
print(round(ra,3), round(dec,3), "l", round(c.galactic.l.deg,2), "b", round(c.galactic.b.deg,2), c.get_constellation())
def tap(q, timeout=180):
    r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q), timeout=timeout)
    return pd.read_csv(io.StringIO(r.text))
q = f"""SELECT source_id, ra, dec, parallax, parallax_over_error, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe,
ipd_frac_multi_peak, non_single_star, phot_variable_flag, radial_velocity, radial_velocity_error
FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.5)) AND phot_g_mean_mag<15"""
g = tap(q); print(len(g))
os.makedirs(os.environ["CS_WORKDIR"]+"/.cache", exist_ok=True)
g.to_csv(os.environ["CS_WORKDIR"]+"/.cache/gaia_patch.csv", index=False)
patch=(ra,dec)

# ── cell 3 · run_13we2ywa8hm7ffhfb0zvdeyck7 · succeeded ─────────────────────────────────────────────
from scipy.spatial import cKDTree
pd.set_option('display.width',250)
def rz(x):
    x=np.asarray(x,float); m=np.nanmedian(x); mad=1.4826*np.nanmedian(np.abs(x-m))
    return (x-m)/mad
d=g.copy()
print("flags: nss>0", (d.non_single_star>0).sum(), " VARIABLE", (d.phot_variable_flag=="VARIABLE").sum(), " ruwe>1.4", (d.ruwe>1.4).sum(), " RV", d.radial_velocity.notna().sum())
ids_nss=",".join(map(str,d.source_id[d.non_single_star>0]))
nss = tap(f"SELECT source_id,nss_solution_type,period,eccentricity,semi_amplitude_primary,a_thiele_innes,b_thiele_innes,f_thiele_innes,g_thiele_innes,significance,goodness_of_fit FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids_nss})") if ids_nss else pd.DataFrame()
ids_var=",".join(map(str,d.source_id[d.phot_variable_flag=="VARIABLE"]))
var = tap(f"SELECT source_id,best_class_name,best_class_score FROM gaiadr3.vari_classifier_result WHERE source_id IN ({ids_var})") if ids_var else pd.DataFrame()
print(nss.to_string()); print(var.to_string())
d['z_ruwe']=np.clip(rz(np.log(d.ruwe)),0,10)
d['z_nss']=np.where(d.non_single_star>0, 5.0, 0.0)
good=(d.parallax_over_error>5)
d['MG']=d.phot_g_mean_mag+5*np.log10(d.parallax/100.)
gg=good&d.bp_rp.notna()&np.isfinite(d.MG)
X=np.c_[d.bp_rp[gg]*4, d.MG[gg]]
dist,_=cKDTree(X).query(X,k=6); knn=dist[:,5]
zc=np.zeros(len(d)); zc[gg.values]=np.clip(rz(np.log(knn)),0,10); d['z_cmd']=zc
d['vtan']=4.74*np.hypot(d.pmra,d.pmdec)/(d.parallax/1000.)/1000.
d.loc[~good,'vtan']=np.nan
d['z_vtan']=np.clip(np.nan_to_num(rz(d.vtan)),0,10)
cs=SkyCoord(d.ra.values*u.deg,d.dec.values*u.deg)
comov=np.zeros(len(d),int)
i1,i2,sep,_=cs.search_around_sky(cs,1*u.arcmin)
for a,b in zip(i1,i2):
    if a==b: continue
    A,B=d.iloc[a],d.iloc[b]
    if A.parallax_over_error>5 and B.parallax_over_error>5 and abs(A.parallax-B.parallax)<3*np.hypot(A.parallax/A.parallax_over_error,B.parallax/B.parallax_over_error)+0.2 and np.hypot(A.pmra-B.pmra,A.pmdec-B.pmdec)<0.1*np.hypot(A.pmra,A.pmdec)+1:
        comov[a]=1
d['comoving']=comov; d['z_comov']=comov*3.0
d['z_var']=np.where(d.phot_variable_flag=="VARIABLE",4.0,0.0)
z_rv=np.zeros(len(d)); hr=d.radial_velocity_error.notna()
p=np.polyfit(d.phot_g_mean_mag[hr],np.log(d.radial_velocity_error[hr]),2)
rr=np.log(d.radial_velocity_error[hr])-np.polyval(p,d.phot_g_mean_mag[hr])
z_rv[hr.values]=np.clip(rz(rr),0,10); d['z_rv']=z_rv
signs=['z_ruwe','z_nss','z_cmd','z_vtan','z_comov','z_var','z_rv']
d['score']=d[signs].sum(1)
d=d.sort_values('score',ascending=False).reset_index(drop=True)
print("comoving stars", comov.sum())
print(d[['source_id','phot_g_mean_mag','bp_rp','MG','parallax','ruwe','vtan','non_single_star','phot_variable_flag','radial_velocity','radial_velocity_error','score']+signs].head(12).round(2).to_string())
print("score spread: median", round(d.score.median(),2), " 90th", round(d.score.quantile(0.9),2), " 99th", round(d.score.quantile(0.99),2), "n", len(d))
d.to_csv(os.environ["CS_WORKDIR"]+"/.cache/scored.csv",index=False)

# ── cell 4 · run_vevhg71n11xkgd9ek6yw2hxc97 · succeeded ─────────────────────────────────────────────
top=d.head(10).copy()
ids=",".join(map(str,top.source_id))
acc=tap(f"SELECT source_id,nss_solution_type,accel_ra,accel_dec,significance FROM gaiadr3.nss_acceleration_astro WHERE source_id IN ({ids})")
print(acc.to_string())
print(var[var.source_id.isin(top.source_id)].to_string())
print("sep from Kepler FOV centre (290.67,44.5):", round(SkyCoord(patch[0]*u.deg,patch[1]*u.deg).separation(SkyCoord(290.67*u.deg,44.5*u.deg)).deg,2))
from astroquery.mast import Catalogs
tics=[]
for _,s in top.iterrows():
    try:
        t=Catalogs.query_region(SkyCoord(s.ra*u.deg,s.dec*u.deg),radius=3*u.arcsec,catalog="TIC").to_pandas()
        t=t[t.GAIA.astype(str)==str(s.source_id)]
        tics.append(t.ID.iloc[0] if len(t) else None)
    except Exception as e: tics.append(f"err {e}")
top['TIC']=tics
print(top[['source_id','TIC','ra','dec','phot_g_mean_mag','score']].to_string())
top.to_csv(os.environ["CS_WORKDIR"]+"/.cache/top10.csv",index=False)

# ── cell 5 · run_m1vvqtg04ezwr1h9f5qy3q4dca · cancelled — left out: it did not succeed, so a re-run skips it ──

# ── cell 6 · run_94hsghb51nw8z9t7gt690mrtya · succeeded ─────────────────────────────────────────────
import pickle
top3=list(top.source_id[:3])
nb=tap(f"SELECT * FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({','.join(map(str,top3))})")
print(nb.to_string())
ids4=",".join(map(str,nb.source_id))
res4={}
for tb in ['gaia_source','nss_two_body_orbit','nss_masses','nss_multiple_orbits','nss_acceleration_astro','vari_classifier_result','vari_eclipsing_binary','vari_rotation_modulation','ap_chem','rvs_two_body_orbit','vari_short_timescale']:
    try:
        x=tap(f"SELECT * FROM gaiadr4.{tb} WHERE source_id IN ({ids4})",timeout=120)
        res4[tb]=x; print(tb, len(x) if 'source_id' in x.columns else x.columns.tolist()[:3])
    except Exception as e: print(tb,'ERR',e)
try:
    x=tap(f"SELECT * FROM gaiadr4.nss_resolved_pair WHERE source_id IN ({ids4}) OR source_id_secondary IN ({ids4})",timeout=120); res4['nss_resolved_pair']=x; print('resolved',len(x) if 'source_id' in x.columns else x.columns.tolist()[:3])
except Exception as e: print('resolved ERR',e)
pickle.dump(res4,open(os.environ["CS_WORKDIR"]+"/.cache/dr4.pkl","wb"))

# ── cell 7 · run_6c17begqv401181vefmsz7arks · succeeded ─────────────────────────────────────────────
gs=res4['gaia_source']; print(gs[[c for c in ['source_id','parallax','parallax_error','ruwe','phot_g_mean_mag','bp_rp','radial_velocity','radial_velocity_error','non_single_star'] if c in gs.columns]].to_string())
o=res4['nss_two_body_orbit']
print(o[[c for c in ['source_id','solution_type','subtype','period','period_error','eccentricity','inclination','semi_major_axis','semi_amplitude_primary','parallax','rv_used','significance'] if c in o.columns]].to_string())
m=res4['nss_masses']; print(m[[c for c in ['source_id','m1','m1_lower','m1_upper','m2','m2_lower','m2_upper','fluxratio','fluxratio_upper','combination_method'] if c in m.columns]].to_string())
print(res4['rvs_two_body_orbit'].iloc[:, :20].T.to_string())
vc=res4['vari_classifier_result']; print(vc[['source_id']+[c for c in vc.columns if 'best' in c]].to_string())
rm=res4['vari_rotation_modulation']; print(rm[[c for c in rm.columns if c=='source_id' or 'best_rotation' in c or 'amplitude' in c]].T.to_string())
ap=res4['ap_chem']; print(ap[[c for c in ap.columns if c in ('source_id','teff','logg','mh','alphafe','teff_gspphot','logg_gspphot','mh_gspphot','teff_gspspec','logg_gspspec','mh_gspspec','vsini','vbroad')]].T.to_string())
print(ap.columns.tolist()[:80])

# ── cell 8 · run_dt28f77wwfeyxakxhb053tqseh · succeeded ─────────────────────────────────────────────
from scipy.optimize import brentq
o1=o[o.source_id==2133676466313603968].iloc[0]; rv=res4['rvs_two_body_orbit'].iloc[0]
plx=o1.parallax; a0=o1.semi_major_axis/plx; P=o1.period/365.25; e=o1.eccentricity; i=np.radians(o1.inclination)
print("a0 AU",round(a0,3),"P yr",round(P,3),"astrometric mass fn",round(a0**3/P**2,5))
K=rv.semi_amplitude_primary; Pd=rv.period; erv=rv.eccentricity
fRV=1.0361e-7*(1-erv**2)**1.5*K**3*Pd
a1=K*Pd*86400*np.sqrt(1-erv**2)/(2*np.pi*np.sin(i))/1.496e8
print("RV mass fn",round(fRV,4),"true star orbit a1 AU (RV+incl)",round(a1,3),"photocentre/true",round(a0/a1,3))
for M1 in (1.2,1.34,1.5):
    m2=brentq(lambda m:(m*np.sin(i))**3/(M1+m)**2-fRV,0.01,5); md=brentq(lambda m:m**3/(M1+m)**2-a0**3/P**2,0.01,5)
    print(f" M1 {M1}: m2 from RV+incl {m2:.3f};  m2 if partner dark (astrometry only) {md:.3f}")
r=requests.get("https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt",timeout=60); print(r.status_code)
open(os.environ["CS_WORKDIR"]+"/.cache/mamajek.txt","w").write(r.text)

# ── cell 9 · run_pgps7bc1ceqdhnsfdbgtm3q527 · succeeded ─────────────────────────────────────────────
lines=[l for l in r.text.splitlines()]
hdr=[l for l in lines if l.startswith('#SpT')][0].split()
rows=[]
for l in lines:
    p=l.split()
    if len(p)==len(hdr) and not l.startswith('#') and p[0][-1]=='V': rows.append(p)
mj=pd.DataFrame(rows,columns=hdr)
print(hdr)
for c in ['Msun','M_G','Bp-Rp']: mj[c]=pd.to_numeric(mj[c],errors='coerce')
mj=mj.dropna(subset=['Msun','M_G']).sort_values('Msun')
MGtot=d.loc[d.source_id==2133676466313603968,'MG'].iloc[0]; print("system MG (DR3)",round(MGtot,2), "DR4-plx MG", round(10.1819+5*np.log10(3.562377/100),2))
MGtot=10.1819+5*np.log10(3.562377/100)
M1=1.34
def model(m2):
    MG2=np.interp(m2,mj.Msun,mj.M_G)
    L2=10**(-0.4*MG2); Ltot=10**(-0.4*MGtot); beta=min(L2/Ltot,0.99)
    arel=((M1+m2)*P**2)**(1/3); B=m2/(M1+m2)
    return arel*(B-beta), beta, MG2, arel
for m2 in [0.25,0.45,0.6,0.8,0.9,1.0,1.1,1.2]:
    a0p,beta,MG2,arel=model(m2)
    Kp=2*np.pi*(m2/(M1+m2))*arel*1.496e8*np.sin(i)/(Pd*86400*np.sqrt(1-erv**2))
    print(f"m2 {m2:.2f}  MG2 {MG2:.2f}  light share {beta:.3f}  predicted photocentre a0 {a0p:.3f} AU (obs {a0:.3f})  predicted K {Kp:.2f} km/s (obs {K:.2f})")

# ── cell 10 · run_zn8tq5gfe6bzjdt49d900k40vh · succeeded ────────────────────────────────────────────
s1=top.iloc[0]
try:
    gx=Catalogs.query_region(SkyCoord(s1.ra*u.deg,s1.dec*u.deg),radius=10*u.arcsec,catalog="Galex").to_pandas()
    print(gx[[c for c in gx.columns if c in ('ra','dec','distance_arcmin','fuv_mag','fuv_magerr','nuv_mag','nuv_magerr','fuv_artifact','nuv_artifact','survey')]].to_string() if len(gx) else "no GALEX source within 10 arcsec")
except Exception as e: print("GALEX err",e)
# other two too
for k in (1,2):
    s=top.iloc[k]
    try:
        gx2=Catalogs.query_region(SkyCoord(s.ra*u.deg,s.dec*u.deg),radius=10*u.arcsec,catalog="Galex").to_pandas()
        print(k, gx2[['distance_arcmin','fuv_mag','nuv_mag']].to_string() if len(gx2) else "none")
    except Exception as e: print(k,"err",e)

# ── cell 11 · run_kdtektjm0ysfd0tvayj3a5bwc8 · succeeded ────────────────────────────────────────────
try:
    gxa=Catalogs.query_region(SkyCoord(s1.ra*u.deg,s1.dec*u.deg),radius=20*u.arcmin,catalog="Galex").to_pandas()
    print(len(gxa), "GALEX sources within 20 arcmin"); 
    if len(gxa): print(gxa.distance_arcmin.min())
except Exception as e: print("err",e)

# ── cell 12 · run_kbtgnq976v13z6kg08z75bxtrt · succeeded ────────────────────────────────────────────
import concurrent.futures as cf
out=os.environ["CS_WORKDIR"]+"/.cache/lc"; os.makedirs(out,exist_ok=True)
want={}
for tic in ["279919473","405683868","48503310"]:
    req={"service":"Mast.Caom.Filtered","format":"json","params":{"columns":"provenance_name,sequence_number,dataURL","filters":[{"paramName":"target_name","values":[tic, tic.zfill(16)]},{"paramName":"dataproduct_type","values":["timeseries"]}]}}
    rows=mast(req)["data"]
    spoc=[r for r in rows if r["provenance_name"] in ("TESS-SPOC","SPOC")]
    use=spoc if spoc else [r for r in rows if r["provenance_name"]=="QLP"]
    want[tic]=[r["dataURL"] for r in use]
    print(tic, "using", use[0]["provenance_name"] if use else None, sorted(r["sequence_number"] for r in use))
def get(uri):
    fn=out+"/"+uri.split("/")[-1]
    if os.path.exists(fn) and os.path.getsize(fn)>10000: return fn,0
    rc=subprocess.run(["curl","-sL","-m","180","-o",fn,"https://mast.stsci.edu/api/v0.1/Download/file?uri="+uri]).returncode
    return fn,rc
with cf.ThreadPoolExecutor(8) as ex:
    for fn,rc in ex.map(get,[u_ for v in want.values() for u_ in v]): print(fn.split('/')[-1][:70], rc, os.path.getsize(fn) if os.path.exists(fn) else 0)
json.dump(want,open(out+"/want.json","w"))

# ── cell 13 · run_7y77nq0gxa2bnycgmc2zm3h591 · succeeded ────────────────────────────────────────────
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares, LombScargle
import glob
def load(tic):
    T=[];F=[];S=[];C=[]
    for fn in sorted(glob.glob(f"{out}/*{tic.zfill(16)}*_lc.fits")):
        h=fits.open(fn); dd=h[1].data; sec=h[0].header.get('SECTOR')
        t=np.array(dd['TIME'],float); f=np.array(dd['PDCSAP_FLUX'],float); q=np.array(dd['QUALITY'])
        m=np.isfinite(t)&np.isfinite(f)&(q==0); t,f=t[m],f[m]
        if len(t)<100: continue
        gaps=np.where(np.diff(t)>0.5)[0]
        edges=[t[0]]+[x for i_ in gaps for x in (t[i_],t[i_+1])]+[t[-1]]
        keep=np.ones(len(t),bool)
        for e_ in edges: keep&=np.abs(t-e_)>0.5
        t,f=t[keep],f[keep]; f=f/np.nanmedian(f)
        cad=np.median(np.diff(t))*1440
        print(tic,'S',sec,'cadence min',round(cad,1),len(t),'pts, scatter ppm',round(1e6*1.4826*np.median(np.abs(f-np.median(f)))), 'p2p %', round(100*(np.percentile(f,99)-np.percentile(f,1)),2))
        T.append(t);F.append(f);S.append(np.full(len(t),sec));C.append(np.full(len(t),cad))
    return np.concatenate(T),np.concatenate(F),np.concatenate(S),np.concatenate(C)
lcs={}
for tic in ["279919473","405683868"]:
    t,f,s,c=load(tic); lcs[tic]=(t,f,s,c)
    fast=c<15
    ls=LombScargle(t[fast],f[fast]); fr,pw=ls.autopower(minimum_frequency=1/15,maximum_frequency=60,samples_per_peak=5)
    order=np.argsort(pw)[::-1]; picked=[]
    for j in order:
        if all(abs(fr[j]-x)>0.05 for x in picked): picked.append(fr[j])
        if len(picked)==6: break
    for x in picked:
        A=np.sqrt(ls.model_parameters(x)[1]**2+ls.model_parameters(x)[2]**2)
        print(f"  {tic} freq {x:.4f} c/d  period {1/x:.5f} d ({24/x:.2f} h)  amplitude {A*1e6:.0f} ppm")
np.savez(out+"/clean.npz",**{f"{k}_{n}":v for k,vals in lcs.items() for n,v in zip('tfsc',vals)})

# ── cell 14 · run_xfphvmtbjz2rsj7gm9v14939km · succeeded ────────────────────────────────────────────
import time as _t
def prewhiten(t,f,n=20,fmax=30):
    y=f-1; freqs=[]
    for k in range(n):
        ls=LombScargle(t,y); fr,pw=ls.autopower(minimum_frequency=0.05,maximum_frequency=fmax,samples_per_peak=10)
        freqs.append(fr[np.argmax(pw)])
        X=np.column_stack([np.ones_like(t)]+[g(2*np.pi*x*t) for x in freqs for g in (np.sin,np.cos)])
        cc,*_=np.linalg.lstsq(X,f-1,rcond=None); y=f-1-X@cc
    return y+1, freqs
def mask_bad(Pp):
    bad=np.zeros(len(Pp),bool)
    for a in (6.85,13.7,27.4): bad|=np.abs(Pp-a)<0.3
    return bad
def bin30(t,y,s):
    tb=[];yb=[]
    for sec in np.unique(s):
        m=s==sec; tt=t[m]; yy=y[m]; e=np.arange(tt.min(),tt.max()+0.0209,0.02083)
        idx=np.digitize(tt,e); 
        for k in np.unique(idx):
            mm=idx==k
            tb.append(tt[mm].mean()); yb.append(yy[mm].mean())
    return np.array(tb),np.array(yb)
periods=np.exp(np.linspace(np.log(0.5),np.log(40),200000))
bres={}
for tic in ["279919473","405683868"]:
    t,f,s,c=lcs[tic]; t0=_t.time()
    # prewhiten per sector (modes/spots not phase-stable across years)
    yw=np.empty_like(f)
    for sec in np.unique(s):
        m=s==sec; yw[m],_=prewhiten(t[m],f[m],n=12 if tic=="279919473" else 6)
    tb,yb=bin30(t,yw,s)
    print(tic,"binned pts",len(tb),"residual scatter ppm",round(1e6*np.std(yb)))
    def bls(y):
        b=BoxLeastSquares(tb,y); r_=b.power(periods,[0.06,0.12,0.2],objective='snr')
        p_=np.where(mask_bad(periods),0,np.array(r_.power)); j=np.argmax(p_); return periods[j],p_[j],r_.depth[j],r_.transit_time[j],r_.duration[j]
    real=bls(yb); flip=bls(2-yb)
    print(f"  BLS real P {real[0]:.4f} SNR {real[1]:.2f} depth {real[2]*1e6:.0f} ppm | flipped P {flip[0]:.4f} SNR {flip[1]:.2f} | ratio {real[1]/flip[1]:.2f}  ({_t.time()-t0:.0f}s)")
    bres[tic]=dict(real=real,flip=flip,tb=tb,yb=yb)
pickle.dump(bres,open(out+"/bls.pkl","wb"))

# ── cell 15 · run_fnb01tm8tdh67rcmh765gg74p3 · succeeded ────────────────────────────────────────────
for tic in ["279919473","405683868"]:
    tb,yb=bres[tic]['tb'],bres[tic]['yb']; dy=np.full(len(tb),1.4826*np.median(np.abs(yb-np.median(yb))))
    def bls(y):
        b=BoxLeastSquares(tb,y,dy); r_=b.power(periods,[0.06,0.12,0.2],objective='snr')
        p_=np.where(mask_bad(periods),0,np.array(r_.power)); j=np.argmax(p_); return periods[j],p_[j],r_.depth[j],r_.transit_time[j],r_.duration[j]
    real=bls(yb); flip=bls(2-yb)
    print(f"{tic} BLS real P {real[0]:.4f} d SNR {real[1]:.2f} depth {real[2]*1e6:.0f} ppm dur {real[4]*24:.1f} h | flipped P {flip[0]:.4f} SNR {flip[1]:.2f} | real/flipped {real[1]/flip[1]:.2f}")
    bres[tic].update(real=real,flip=flip)
pickle.dump(bres,open(out+"/bls.pkl","wb"))

# ── cell 16 · run_r9ekmw2gg044829x6qpb8gbbd9 · succeeded ────────────────────────────────────────────
import os, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
try:  # load Claude Science's figure helpers
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
apply_figure_style(sizes=(13,11,10))
os.makedirs("hunt6",exist_ok=True)
from PIL import Image
PICK=2133676466313603968
lab={PICK:"#1 the pick: pulsing star\nwith a 2.5-year partner",2133653681509923840:"#2 Sun-like star,\n3.8-year partner",2133870152158139264:"#3 distant blue\nvariable star"}
cols={PICK:"#C2185B",2133653681509923840:"#1565C0",2133870152158139264:"#2E7D32"}
# --- CMD
# Shows: Colour-brightness chart: 679 Gaia stars of the Draco patch, colour (BP-RP) across, brightness (absolute G) up; top 3 oddness stars marked. The pick sits on the upper main sequence among hot stars.
# Methods:
# 1. Gaia DR3 gaia_source, all stars G<15 within 0.5 deg of RA 285.366 Dec +50.389 (ESA TAP).
# 2. Absolute brightness from G and parallax; only stars with parallax_over_error>5 drawn as grey dots.
# 3. Top 3 by oddness score (sum of seven capped robust z-scores) marked and labelled.
gd=d[(d.parallax_over_error>5)&d.bp_rp.notna()]
fig,ax=plt.subplots(figsize=(7.5,6.5))
ax.scatter(gd.bp_rp,gd.MG,s=9,c="#9E9E9E",lw=0,label=f"{len(gd)} stars in the patch")
for sid,txt in lab.items():
    r_=d[d.source_id==sid].iloc[0]
    ax.scatter(r_.bp_rp,r_.MG,s=180,facecolor="none",edgecolor=cols[sid],lw=2.4,zorder=5)
    ax.annotate(txt,(r_.bp_rp,r_.MG),xytext=(r_.bp_rp+0.55,r_.MG-1.2+(1.6 if sid==2133653681509923840 else 0)),fontsize=10,color=cols[sid],arrowprops=dict(arrowstyle="-",color=cols[sid],lw=1))
ax.invert_yaxis(); ax.set_xlabel("Colour (Gaia BP − RP)   bluer ←  → redder"); ax.set_ylabel("Brightness (absolute G mag)\nbrighter ↑")
ax.set_title("Where the odd stars sit among their 679 neighbours")
ax.legend(loc="lower left"); ax.margins(0.04)
fig.savefig("hunt6/1_colour_brightness_chart.png"); check_figure(fig,"hunt6/1_colour_brightness_chart.png",final_width_in=7.5,min_pt=9); plt.close(fig)
# --- top10 bars
# Shows: Oddness top 10: horizontal stacked bars, score across, star rank down, coloured by sign (wobble, Gaia binary flag, colour, speed, co-moving, variable, RV scatter). Pick 24.2 vs next 19.0; patch median 1.8.
# Methods:
# 1. Seven signs per star, each a robust z-score from the patch median (MAD), capped at 10; flags fixed at 5 (Gaia binary), 4 (variable), 3 (co-moving).
# 2. Score = sum of signs; top 10 shown, stacked by sign.
sgn={'z_ruwe':('Wobble (RUWE)','#5E35B1'),'z_nss':('Gaia binary flag','#C2185B'),'z_cmd':('Odd colour/brightness','#F9A825'),'z_vtan':('Fast across sky','#00897B'),'z_comov':('Co-moving pal','#6D4C41'),'z_var':('Flagged variable','#1E88E5'),'z_rv':('Shaky speed (RV error)','#E64A19')}
t10=d.head(10).iloc[::-1]
fig,ax=plt.subplots(figsize=(9,6))
left=np.zeros(10)
for k,(nm,cl) in sgn.items():
    ax.barh(range(10),t10[k],left=left,color=cl,label=nm,height=0.7); left+=t10[k].values
ylabels=[f"#{10-j}  Gaia DR3 …{str(s)[-6:]}" for j,s in enumerate(t10.source_id)]
ax.set_yticks(range(10)); ax.set_yticklabels(ylabels)
for j,v in enumerate(left): ax.text(v+0.3,j,f"{v:.1f}",va="center",fontsize=10)
ax.axvline(d.score.median(),color="#6B6B6B",ls=":",lw=1.2); ax.text(d.score.median()+0.3,-0.9,f"typical star {d.score.median():.1f}",fontsize=10,color="#6B6B6B")
ax.set_xlabel("Oddness score (higher = odder)"); ax.set_title("The ten oddest stars and which signs lit up")
ax.legend(loc="center left",bbox_to_anchor=(1.0,0.5)); ax.set_xlim(0,28)
fig.savefig("hunt6/2_oddness_top10.png"); check_figure(fig,"hunt6/2_oddness_top10.png",final_width_in=9,min_pt=9); plt.close(fig)
# --- sky patch with top 3
# Shows: Sky photo of the 1.1-degree Draco patch (DSS2 colour) with the 0.5-degree search circle and the top 3 oddness stars circled and numbered.
# Methods:
# 1. DSS2 colour image from the CDS hips2fits service, 1.1 deg wide, TAN projection centred on the patch.
# 2. Star positions converted to pixels with a tangent-plane projection; circle shows the 0.5 deg search radius.
im=np.array(Image.open(os.environ["CS_WORKDIR"]+"/.cache/sky_patch.jpg"))
ra0,de0=patch; fov=1.1; npx=im.shape[0]
def pix(ra,dec):
    c0=SkyCoord(ra0*u.deg,de0*u.deg); off=c0.spherical_offsets_to(SkyCoord(ra*u.deg,dec*u.deg))
    x=npx/2-off[0].deg/fov*npx; y=npx/2-off[1].deg/fov*npx; return x,y
fig,ax=plt.subplots(figsize=(7.5,7.5)); ax.imshow(im); ax.set_axis_off()
th=np.linspace(0,2*np.pi,300); ax.plot(npx/2+0.5/fov*npx*np.cos(th),npx/2+0.5/fov*npx*np.sin(th),color="white",lw=1,ls="--")
for n,(sid,txt) in enumerate(lab.items(),1):
    r_=d[d.source_id==sid].iloc[0]; x,y=pix(r_.ra,r_.dec)
    ax.add_patch(plt.Circle((x,y),22,fill=False,color=cols[sid] if n>1 else "#FF4081",lw=2.5)); ax.text(x+26,y-26,f"#{n}",color="white",fontsize=14,weight="bold")
ax.set_title("Our random patch in Draco, with the top 3 circled",loc="left")
fig.savefig("hunt6/0_sky_patch_top3.jpg",dpi=150); plt.close(fig)
print(d.score.iloc[:3].round(2).tolist())

# ── cell 17 · run_9ab126ba4zhajjvzv5h8brq68a · succeeded ────────────────────────────────────────────
# Shows: Colour-brightness chart: 660 well-measured Gaia stars of the Draco patch, colour (BP-RP) across, brightness (absolute G) up; top 3 oddness stars circled. The pick sits on the upper main sequence among hot stars.
# Changed: labels moved into empty space; title count matches the plotted stars.
# Methods:
# 1. Gaia DR3 gaia_source, all stars G<15 within 0.5 deg of RA 285.366 Dec +50.389 (ESA TAP).
# 2. Absolute brightness from G and parallax; only stars with parallax_over_error>5 drawn as grey dots.
# 3. Top 3 by oddness score (sum of seven capped robust z-scores) circled and labelled.
fig,ax=plt.subplots(figsize=(7.5,6.5))
ax.scatter(gd.bp_rp,gd.MG,s=9,c="#9E9E9E",lw=0)
pos={PICK:(2.3,2.4),2133653681509923840:(2.3,4.9),2133870152158139264:(2.3,0.2)}
for sid,txt in lab.items():
    r_=d[d.source_id==sid].iloc[0]
    ax.scatter(r_.bp_rp,r_.MG,s=180,facecolor="none",edgecolor=cols[sid],lw=2.4,zorder=5)
    ax.annotate(txt,(r_.bp_rp,r_.MG),xytext=pos[sid],fontsize=11,color=cols[sid],va="center",arrowprops=dict(arrowstyle="-",color=cols[sid],lw=1,shrinkB=8))
ax.invert_yaxis(); ax.set_xlabel("Colour (Gaia BP − RP)   bluer ←  → redder"); ax.set_ylabel("Brightness (absolute G mag)\nbrighter ↑")
ax.set_title(f"Where the odd stars sit among {len(gd)} well-measured neighbours")
ax.margins(0.04)
fig.savefig("hunt6/1_colour_brightness_chart.png"); check_figure(fig,"hunt6/1_colour_brightness_chart.png",final_width_in=7.5,min_pt=9); plt.close(fig)

# ── cell 18 · run_z8e9bb8y23ja0x5y6g8zk90thd · succeeded ────────────────────────────────────────────
print("a0 err mas", o1.get('semi_major_axis_error'), "K err", rv.semi_amplitude_primary_error, "incl err", o1.get('inclination_error'))
t,f,s,c=lcs["279919473"]
m=(s==74); tt=t[m]; ff=f[m]; t0_=tt.min()+2; w=(tt>t0_)&(tt<t0_+4)
fast=c<15; ls=LombScargle(t[fast],f[fast]); fr,pw=ls.autopower(minimum_frequency=0.05,maximum_frequency=8,samples_per_peak=10)
amp=np.sqrt(pw)  # for shape only
# amplitude spectrum in ppm (direct)
N=fast.sum(); Aspec=np.sqrt(4*pw*np.var(f[fast]-1)/1)*1e6/np.sqrt(1)  
# Shows: Pick's TESS light: (a) 4 days of sector 74 brightness in per cent, rising and falling by about 1% with beating; (b) rhythm strength vs cycles per day, strongest at 1.534 per day (15.65 h).
# Methods:
# 1. TESS-SPOC FFI light curves (PDCSAP flux, quality 0) for 11 sectors, 0.5 d cut at each gap edge, each sector divided by its median.
# 2. (a) raw points from sector 74 (200-s cadence) with a 1-hour running median.
# 3. (b) Lomb-Scargle periodogram on the 10-min and 200-s sectors (8 sectors), scaled to amplitude in ppm.
fig,(a1,a2)=plt.subplots(2,1,figsize=(9,7.5))
a1.plot(tt[w]-t0_,(ff[w]-1)*100,'.',ms=2,color="#BDBDBD")
from scipy.ndimage import median_filter
a1.plot(tt[w]-t0_,median_filter((ff[w]-1)*100,size=19),color="#C2185B",lw=2)
a1.set_xlabel("Days (TESS sector 74, 2024)"); a1.set_ylabel("Brightness change (%)")
a1.set_title("The star breathes: a slow, beating rise and fall of about 1%")
panel_letter(a1,"a")
A_ppm=np.sqrt(pw*4*np.var(f[fast]))*1e6/np.sqrt(4)  # approximate amplitude scale
A_ppm=np.sqrt(pw)*np.std(f[fast])*np.sqrt(2)*1e6
a2.plot(fr,A_ppm,color="#C2185B",lw=1)
j=np.argmax(pw); a2.annotate(f"strongest: every {24/fr[j]:.1f} hours",(fr[j],A_ppm[j]),xytext=(3.5,A_ppm[j]*0.9),fontsize=11,arrowprops=dict(arrowstyle="-",lw=1))
a2.set_xlabel("Rhythm (cycles per day)"); a2.set_ylabel("Strength (ppm)"); a2.set_xlim(0,8)
a2.set_title("Many rhythms near 1.5–2.5 a day: typical of a γ Doradus pulsator")
panel_letter(a2,"b")
fig.tight_layout(); fig.savefig("hunt6/3_tess_light_curve.png"); check_figure(fig,"hunt6/3_tess_light_curve.png",final_width_in=9,min_pt=9); plt.close(fig)
print("peak", fr[j], A_ppm[j])

# ── cell 19 · run_bjqqh9zs09mb8r0ejmqmh85kp0 · succeeded ────────────────────────────────────────────
import matplotlib.image as mpimg
# re-save light curve with corrected title (same code, title only)
# Shows: Pick's TESS light: (a) 4 days of sector 74 brightness in per cent, rising and falling by up to about 0.8% with beating; (b) rhythm strength vs cycles per day, strongest at 1.534 per day (15.65 h, 1925 ppm).
# Changed: title says "up to about 0.8%" instead of "about 1%".
# Methods:
# 1. TESS-SPOC FFI light curves (PDCSAP flux, quality 0) for 11 sectors, 0.5 d cut at each gap edge, each sector divided by its median.
# 2. (a) raw points from sector 74 (200-s cadence) with a 19-point running median.
# 3. (b) Lomb-Scargle periodogram on the 10-min and 200-s sectors (8 sectors), scaled to amplitude in ppm.
fig,(a1,a2)=plt.subplots(2,1,figsize=(9,7.5))
a1.plot(tt[w]-t0_,(ff[w]-1)*100,'.',ms=2,color="#BDBDBD"); a1.plot(tt[w]-t0_,median_filter((ff[w]-1)*100,size=19),color="#C2185B",lw=2)
a1.set_xlabel("Days (TESS sector 74, early 2024)"); a1.set_ylabel("Brightness change (%)"); a1.set_title("The star breathes: a slow, beating rise and fall of up to about 0.8%"); panel_letter(a1,"a")
a2.plot(fr,A_ppm,color="#C2185B",lw=1); a2.annotate(f"strongest: every {24/fr[j]:.1f} hours",(fr[j],A_ppm[j]),xytext=(3.5,A_ppm[j]*0.9),fontsize=11,arrowprops=dict(arrowstyle="-",lw=1))
a2.set_xlabel("Rhythm (cycles per day)"); a2.set_ylabel("Strength (ppm)"); a2.set_xlim(-0.05,8); a2.set_title("Many rhythms near 1.5–2.5 a day: typical of a γ Doradus pulsator"); panel_letter(a2,"b")
fig.tight_layout(); fig.savefig("hunt6/3_tess_light_curve.png"); check_figure(fig,"hunt6/3_tess_light_curve.png",final_width_in=9,min_pt=9); plt.close(fig)

m2g=np.linspace(0.15,1.25,300); a0p=[];Kp=[]
for mm in m2g:
    a_,beta,MG2,arel=model(mm); a0p.append(a_*plx)  # mas
    Kp.append(2*np.pi*(mm/(M1+mm))*arel*1.496e8*np.sin(i)/(Pd*86400*np.sqrt(1-erv**2)))
a0p=np.array(a0p); Kp=np.array(Kp)
# Shows: Partner test for TIC 279919473: assumed partner mass across (0.15-1.25 Msun, normal star); (a) predicted photocentre wobble (mas) vs Gaia's 1.215; (b) predicted speed swing (km/s) vs Gaia's 5.43. Wobble fits near 0.25 or 1.08 Msun, speed fits near 0.45: no single partner fits both.
# Methods:
# 1. Gaia DR4 nss_two_body_orbit (Orbital, P 919.7 d, e 0.32, i 130.2, photocentre a0 1.215 mas, plx 3.562) and rvs_two_body_orbit (K 5.43 km/s, P 917 d, e 0.307).
# 2. Primary mass fixed at 1.34 Msun (DR4 nss_masses m1).
# 3. Partner assumed a normal main-sequence star: its G-band brightness from Mamajek's dwarf table by mass; its light pulls the photocentre back.
# 4. Kepler's law gives the orbit size; predicted wobble and speed swing compared with Gaia's values (bands = 1 sigma; i error not included).
fig,(b1,b2)=plt.subplots(1,2,figsize=(11,5))
b1.plot(m2g,a0p,color="#5E35B1",lw=2.5); b1.axhspan(1.215-0.012*3,1.215+0.012*3,color="#5E35B1",alpha=0.15); b1.axhline(1.215,color="#5E35B1",ls="--",lw=1)
b1.text(0.17,1.215+0.12,"Gaia's measured wobble 1.215 mas",color="#4527A0",fontsize=11)
b1.set_xlabel("Partner's mass (Suns), if a normal star"); b1.set_ylabel("Wobble of the light-centre (mas)")
b1.set_title("Wobble says: tiny partner, or a bright Sun-like one"); panel_letter(b1,"a"); b1.margins(0.04)
b2.plot(m2g,Kp,color="#E64A19",lw=2.5); b2.axhspan(5.427-0.379,5.427+0.379,color="#E64A19",alpha=0.15); b2.axhline(5.427,color="#E64A19",ls="--",lw=1)
b2.text(0.6,5.427-1.1,"Gaia's measured speed swing 5.4 km/s",color="#BF360C",fontsize=11)
b2.set_xlabel("Partner's mass (Suns), if a normal star"); b2.set_ylabel("Speed swing toward/away (km/s)")
b2.set_title("Speed says: a 0.45-Sun partner"); panel_letter(b2,"b"); b2.margins(0.04)
for ax_ in (b1,b2):
    ax_.axvline(0.456,color="#6B6B6B",ls=":",lw=1)
fig.tight_layout(); fig.savefig("hunt6/4_partner_test.png"); check_figure(fig,"hunt6/4_partner_test.png",final_width_in=11,min_pt=9); plt.close(fig)
mt=np.where(np.diff(np.sign(a0p-1.215)))[0]; print("wobble matches at m2", m2g[mt].round(3)); print("K matches at", m2g[np.argmin(abs(Kp-5.427))].round(3))

# ── cell 20 · run_w989mr4cw2x9p12j5w2x9133xj · succeeded ────────────────────────────────────────────
# Shows: Partner test for TIC 279919473: assumed partner mass across (0.15-1.15 Msun, normal star); (a) predicted photocentre wobble (mas) vs Gaia's 1.215, matching at 0.25 or 1.07; (b) predicted speed swing (km/s) vs Gaia's 5.43, matching at 0.45. No single normal partner fits both.
# Changed: mass range stops at 1.15 (partner brighter than the star past that), shorter titles, label moved off the line.
# Methods:
# 1. Gaia DR4 nss_two_body_orbit (Orbital, P 919.7 d, e 0.32, i 130.2, photocentre a0 1.215 mas, plx 3.562) and rvs_two_body_orbit (K 5.43 km/s, P 917 d, e 0.307).
# 2. Primary mass fixed at 1.34 Msun (DR4 nss_masses m1).
# 3. Partner assumed a normal main-sequence star: its G-band brightness from Mamajek's dwarf table by mass; its light pulls the photocentre back.
# 4. Kepler's law gives the orbit size; predicted wobble and speed swing compared with Gaia's values (bands: 3 sigma for the wobble, 1 sigma for the speed).
k_=m2g<=1.15
fig,(b1,b2)=plt.subplots(1,2,figsize=(11,5))
b1.plot(m2g[k_],a0p[k_],color="#5E35B1",lw=2.5); b1.axhspan(1.215-0.036,1.215+0.036,color="#5E35B1",alpha=0.2); b1.axhline(1.215,color="#5E35B1",ls="--",lw=1)
b1.text(0.45,0.85,"Gaia's measured\nwobble 1.215 mas",color="#4527A0",fontsize=11)
for x_ in (0.249,1.073): b1.plot(x_,1.215,'o',color="#4527A0",ms=8)
b1.set_xlabel("Partner's mass (Suns), if a normal star"); b1.set_ylabel("Wobble of the light-centre (mas)")
b1.set_title("Wobble fits 0.25 or 1.07 Suns"); panel_letter(b1,"a"); b1.set_ylim(0,2.9)
b2.plot(m2g[k_],Kp[k_],color="#E64A19",lw=2.5); b2.axhspan(5.427-0.379,5.427+0.379,color="#E64A19",alpha=0.2); b2.axhline(5.427,color="#E64A19",ls="--",lw=1)
b2.plot(0.455,5.427,'o',color="#BF360C",ms=8)
b2.text(0.6,4.0,"Gaia's measured speed\nswing 5.4 km/s",color="#BF360C",fontsize=11)
b2.set_xlabel("Partner's mass (Suns), if a normal star"); b2.set_ylabel("Speed swing toward/away (km/s)")
b2.set_title("Speed fits 0.45 Suns"); panel_letter(b2,"b"); b2.margins(0.04)
fig.tight_layout(); fig.savefig("hunt6/4_partner_test.png"); check_figure(fig,"hunt6/4_partner_test.png",final_width_in=11,min_pt=9); plt.close(fig)

# ── cell 21 · run_2n15t8dzzb14n1bran8ccmyt9r · succeeded ────────────────────────────────────────────
from matplotlib.patches import Ellipse
sk=np.array(Image.open(os.environ["CS_WORKDIR"]+"/.cache/sky_pick.jpg"))
# Shows: Real DSS2 colour photo, 0.3 deg wide, centred on TIC 279919473 (the pick), with its position marked.
# Methods:
# 1. DSS2 colour image from the CDS hips2fits service centred on RA 285.3361 Dec +50.5971, 0.3 deg field.
# 2. Two tick marks point to the star at the image centre.
fig,ax=plt.subplots(figsize=(6.5,7)); ax.imshow(sk); ax.set_axis_off()
cx=sk.shape[1]/2; ax.plot([cx-45,cx-18],[cx,cx],color="#FF4081",lw=2.5); ax.plot([cx,cx],[cx-45,cx-18],color="#FF4081",lw=2.5)
ax.set_title("TIC 279919473 (TYC 3549-277-1) in Draco\nreal photo, Digitized Sky Survey, 18 arcmin wide",loc="left")
fig.savefig("hunt6/0_sky_photo_pick_dss.jpg",dpi=150); plt.close(fig)
# Shows: Hunt summary card: sky photo of the pick, a to-scale sketch of its 2.5-year orbit with the partner, and key numbers (score 24.2 vs 19.0, rhythms 15.6 h, orbit 920 d, the mass puzzle), verdict "Worth a second look".
# Methods:
# 1. Photo: DSS2 colour via CDS hips2fits. Orbit: DR4 P 919.7 d, e 0.32, relative orbit for 1.34 + 0.45 Msun from Kepler's law, drawn face-on (not to sky tilt).
# 2. Numbers quoted from earlier cells (oddness score, Lomb-Scargle, BLS real vs flipped, partner test).
fig=plt.figure(figsize=(12,6.75),facecolor="#0B1026")
axp=fig.add_axes([0.02,0.08,0.38,0.80]); axp.imshow(sk); axp.set_axis_off()
axp.plot([cx-45,cx-18],[cx,cx],color="#FF4081",lw=2.5); axp.plot([cx,cx],[cx-45,cx-18],color="#FF4081",lw=2.5)
fig.text(0.02,0.92,"Star Hunter · odd one out #6 · Draco",color="#FFD54F",fontsize=20,weight="bold")
fig.text(0.02,0.04,"Real photo: DSS2 via CDS · data: Gaia DR3/DR4, TESS",color="#B0BEC5",fontsize=10)
axo=fig.add_axes([0.42,0.45,0.25,0.42]); axo.set_facecolor("#0B1026"); axo.set_aspect("equal"); axo.set_axis_off()
Mt=1.34+0.456; arel=(Mt*P**2)**(1/3); ecc=0.324
E=np.linspace(0,2*np.pi,400); xr=arel*(np.cos(E)-ecc); yr=arel*np.sqrt(1-ecc**2)*np.sin(E)
q2=1.34/Mt; q1=0.456/Mt
axo.plot(-q1*xr,-q1*yr,color="#FFD54F",lw=1.5); axo.plot(q2*xr,q2*yr,color="#80DEEA",lw=1.5,ls="--")
axo.plot(0,0,'+',color="white",ms=8)
axo.plot(-q1*xr[60],-q1*yr[60],'o',color="#FFD54F",ms=14); axo.plot(q2*xr[60],q2*yr[60],'o',color="#80DEEA",ms=6)
axo.text(-1.4,1.85,"pulsing star (1.34 Suns)",color="#FFD54F",fontsize=10); axo.text(-1.4,-2.2,"partner: 0.45 Suns by speed …\n… but too bright for that?",color="#80DEEA",fontsize=10)
axo.set_xlim(-2.4,2.4); axo.set_ylim(-2.5,2.3)
axo.set_title("Their 2.5-year orbit, to scale (~2.3 AU apart)",color="white",fontsize=11)
lines=[("Oddness score","24.2  (next best 19.0, typical 1.8)"),("What it is","γ Doradus star: breathes every 15.6 h"),("Hidden partner","Gaia DR4 orbit: 920 days"),("The puzzle","wobble and speed disagree"),("Planet-style dips","none (36.1 d peak = flipped)"),("Catalogues","VSX lists the pulsing only")]
for k,(a_,b_) in enumerate(lines):
    fig.text(0.70,0.84-k*0.085,a_,color="#90A4AE",fontsize=11); fig.text(0.70,0.805-k*0.085,b_,color="white",fontsize=13)
fig.text(0.43,0.30,"Verdict",color="#90A4AE",fontsize=12)
fig.text(0.43,0.22,"Worth a second look",color="#FF4081",fontsize=24,weight="bold")
fig.text(0.43,0.12,"A known pulsing star with a partner that Gaia's two\nmeasurements describe differently. Not a discovery.",color="white",fontsize=11)
fig.savefig("hunt6/5_hunt_summary_card.png",dpi=150,facecolor=fig.get_facecolor(),bbox_inches=None); plt.close(fig)

