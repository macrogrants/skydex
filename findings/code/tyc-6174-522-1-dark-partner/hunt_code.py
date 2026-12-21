#!/usr/bin/env python3
# Claude Science — the python cells of one conversation, exported 2026-12-20 07:22 UTC
# assembled by Claude Science from its record of each cell (the cell's code as read back after it ran) — the code that RAN, nothing re-derived but for ACCOUNT-ID-REMOVED, which stands for an account's folder in a path, and for a cell marked kept, which stands indented inside try/except and ends with the statement that failed; run it top to bottom in one interpreter

# ── cell 1 · run_pp9kqgyj655qr79mwbb9zgpmsx · failed — as far as it ran: without the statement that failed in the chat at an import, and the lines after it ──
import numpy as np, time, io, os
try:
    import astropy; print("astropy", astropy.__version__)
except Exception as e: print("no astropy", e)
seed = int(time.time()*1000) % 10**9
print("seed", seed)
rng = np.random.default_rng(seed)
prev=[(4.4,44.6),(175.75,35.4),(256.65,21.1),(49.9,5.4)]

# ── cell 2 · run_8yzen21ac884ds5v9w4m1khc06 · succeeded ─────────────────────────────────────────────
import numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
seed = 748877142
print("seed", seed)
rng = np.random.default_rng(seed)
prev=[(4.4,44.6),(175.75,35.4),(256.65,21.1),(49.9,5.4)]
tries=0
while True:
    tries+=1
    ra = rng.uniform(0,360); dec = np.degrees(np.arcsin(rng.uniform(np.sin(np.radians(-60)),np.sin(np.radians(60)))))
    c=SkyCoord(ra*u.deg,dec*u.deg)
    if abs(c.galactic.b.deg)>15 and all(c.separation(SkyCoord(a*u.deg,d*u.deg)).deg>10 for a,d in prev): break
print(tries, round(ra,3),round(dec,3),round(c.galactic.l.deg,2),round(c.galactic.b.deg,2), c.get_constellation())

# ── cell 3 · run_dhnfxv6h9p5vy2azw18kn0j4m0 · failed — kept as far as the statement that failed in the chat, since later cells may use what it set before that; a re-run prints its error and goes on ──
try:
    import requests, pandas as pd, io, os
    os.makedirs(os.path.expandvars("$CS_WORKDIR/.cache"),exist_ok=True)
    TAP="https://gea.esac.esa.int/tap-server/tap/sync"
    RA0,DEC0=228.475,-17.504
    def tap(q, timeout=180):
        r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),timeout=timeout)
        r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
    q=f"""SELECT source_id, ra, dec, parallax, parallax_over_error, pmra, pmdec, phot_g_mean_mag, bp_rp, ruwe,
ipd_frac_multi_peak, non_single_star, phot_variable_flag, radial_velocity, radial_velocity_error
FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA0},{DEC0},0.5)) AND phot_g_mean_mag<15"""
    g=tap(q); g.to_csv(os.path.expandvars("$CS_WORKDIR/.cache/gaia_patch.csv"),index=False)
    print(len(g)); print(g.describe().T[['count','median','max']].round(2))
except Exception:
    __import__("builtins").print("cell 3 failed; going on:", __import__("builtins").ascii(__import__("sys").exc_info()[1]))

# ── cell 4 · run_vj68xemb3ssedet3bkt1sf2p25 · succeeded ─────────────────────────────────────────────
print(g.describe().T[['count','50%','max']].round(2))
print("NSS>0:",(g.non_single_star>0).sum(),"VARIABLE:",(g.phot_variable_flag=='VARIABLE').sum(),"RUWE>1.4:",(g.ruwe>1.4).sum())

# ── cell 5 · run_01ezvjfx6yq3zh5zbkyhf18mgh · succeeded ─────────────────────────────────────────────
ids=",".join(str(s) for s in g.source_id)
nss=tap(f"SELECT * FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})")
vc=tap(f"SELECT source_id, best_class_name, best_class_score FROM gaiadr3.vari_classifier_result WHERE source_id IN ({ids})")
print(nss[['source_id','nss_solution_type','period','eccentricity','semi_amplitude_primary','a_thiele_innes']].to_string() if len(nss) else "no nss")
print(vc.to_string())
def rz(x):
    x=np.asarray(x,float); m=np.nanmedian(x); s=1.4826*np.nanmedian(np.abs(x-m))
    return (x-m)/s
cap=lambda z: np.clip(np.nan_to_num(z,nan=0),0,10)
d=g.copy()
d['s_ruwe']=cap(rz(np.log10(d.ruwe)))
d['s_nss']=np.where(d.non_single_star>0,5.0,0)+np.where(d.source_id.isin(nss.source_id),3.0,0)
good=(d.parallax_over_error>5)&d.bp_rp.notna()
d['MG']=d.phot_g_mean_mag+5*np.log10(d.parallax/100)
from scipy.spatial import cKDTree
X=np.c_[d.loc[good,'bp_rp']*3, d.loc[good,'MG']]  # colour stretched x3 to match mag range
dist,_=cKDTree(X).query(X,k=6); knn=dist[:,1:].mean(1)
d.loc[good,'cmd_knn']=knn; d['s_cmd']=0.0; d.loc[good,'s_cmd']=cap(rz(np.log10(knn)))
d['vtan']=np.where(d.parallax>0,4.74*np.hypot(d.pmra,d.pmdec)/d.parallax,np.nan)
d.loc[d.parallax_over_error<5,'vtan']=np.nan
d['vtot']=np.where(d.radial_velocity.notna(),np.hypot(d.vtan,d.radial_velocity),d.vtan)
d['s_motion']=cap(rz(d.vtot))
# co-moving neighbours within 1'
c=SkyCoord(d.ra.values*u.deg,d.dec.values*u.deg)
idx1,idx2,sep,_=c.search_around_sky(c,1*u.arcmin)
como={}
for i,j,s in zip(idx1,idx2,sep):
    if i>=j: continue
    a,b=d.iloc[i],d.iloc[j]
    if np.isnan(a.parallax) or np.isnan(b.parallax): continue
    perr=3*np.hypot(a.parallax/a.parallax_over_error,b.parallax/b.parallax_over_error)
    if abs(a.parallax-b.parallax)<max(perr,0.2) and np.hypot(a.pmra-b.pmra,a.pmdec-b.pmdec)<max(1.0,0.1*np.hypot(a.pmra,a.pmdec)):
        como[i]=como.get(i,[])+[(b.source_id,s.arcsec)]; como[j]=como.get(j,[])+[(a.source_id,s.arcsec)]
d['s_comove']=0.0
for i in como: d.iloc[i,d.columns.get_loc('s_comove')]=3.0
print("comoving pairs:",{int(d.iloc[i].source_id):v for i,v in como.items()})
d['s_var']=np.where(d.phot_variable_flag=='VARIABLE',4.0,0)
# rv error vs G
m=d.radial_velocity_error.notna()
p=np.polyfit(d.loc[m,'phot_g_mean_mag'],np.log10(d.loc[m,'radial_velocity_error']),2)
res=np.log10(d.radial_velocity_error)-np.polyval(p,d.phot_g_mean_mag)
d['s_rverr']=cap(rz(res))
S=['s_ruwe','s_nss','s_cmd','s_motion','s_comove','s_var','s_rverr']
d['score']=d[S].sum(1)
d=d.sort_values('score',ascending=False).reset_index(drop=True)
d=d.merge(vc,on='source_id',how='left')
pd.set_option('display.width',250)
print(d[['source_id','phot_g_mean_mag','bp_rp','MG','parallax','ruwe','vtot','radial_velocity','non_single_star','phot_variable_flag','best_class_name']+S+['score']].head(12).round(2).to_string())
print("score spread: median %.2f, 90th %.2f, 99th %.2f"%tuple(np.percentile(d.score,[50,90,99])))

# ── cell 6 · run_td3waw5593pzs6nmqzq8naq97k · succeeded ─────────────────────────────────────────────
pick=6257647851398552960
row=nss.iloc[0]
cols=[c for c in nss.columns if not c.startswith('corr') and pd.notna(row[c])]
print(row[cols].to_string())
bm=tap(f"SELECT * FROM gaiadr3.binary_masses WHERE source_id={pick}")
print(bm.T.to_string() if len(bm) else "no binary_masses row")
ap=tap(f"SELECT teff_gspphot, logg_gspphot, mh_gspphot, distance_gspphot, mass_flame, radius_flame, lum_flame, age_flame, evolstage_flame, radius_gspphot FROM gaiadr3.astrophysical_parameters WHERE source_id={pick}")
print(ap.T.to_string())
print(d[d.source_id==pick][['ra','dec','parallax','parallax_over_error','pmra','pmdec','ipd_frac_multi_peak','radial_velocity_error']].T)

# ── cell 7 · run_h1bjeft6f9wqk9s5wk0x1ha7n9 · succeeded ─────────────────────────────────────────────
A,B,F,G=row.a_thiele_innes,row.b_thiele_innes,row.f_thiele_innes,row.g_thiele_innes
k=(A**2+B**2+F**2+G**2)/2; j=A*G-B*F
a0=np.sqrt(k+np.sqrt(k**2-j**2))
cosi=j/a0**2
plx=row.parallax; P=row.period/365.25
a0au=a0/plx
fm=a0au**3/P**2
print(f"a0={a0:.3f} mas, a0={a0au:.3f} AU, i={np.degrees(np.arccos(abs(cosi))):.1f} deg, astrometric mass fn={fm:.4f} Msun, dist={1000/plx:.0f} pc")
MG2=11.02+5*np.log10(plx/100); print("MG with orbit parallax",round(MG2,2))
from scipy.optimize import brentq
for M1 in [1.0,1.3,1.6]:
    M2=brentq(lambda m: m**3/(M1+m)**2-fm,1e-4,20)
    print(f"M1={M1}: M2 (if partner dark) = {M2:.3f} Msun")
# DR4
try:
    nb=tap(f"SELECT * FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id={pick}")
    print(nb.to_string())
except Exception as e: print("DR4 nb fail",e)

# ── cell 8 · run_v0cth2yfda1g8vyhp0cytjx310 · succeeded ─────────────────────────────────────────────
tl=tap("SELECT table_name FROM tap_schema.tables WHERE schema_name='gaiadr4'")
names=list(tl.table_name); print(names)
out={}
for t in [n for n in names if any(s in n for s in ['nss','gaia_source','astrophysical_parameters','vari_classifier','epoch_rv'])]:
    if 'lite' in t: pass
    try:
        r=tap(f"SELECT * FROM {t} WHERE source_id={pick}",timeout=60); out[t]=r; print(t,len(r))
    except Exception as e: print(t,"ERR",str(e)[:80])

# ── cell 9 · run_terrgf1wp860kc33zjsm5zex70 · succeeded ─────────────────────────────────────────────
import requests, json, pandas as pd
def mast(req, timeout=120):
    r=requests.post("https://mast.stsci.edu/api/v0/invoke",data={"request":json.dumps(req)},timeout=timeout); r.raise_for_status(); return r.json()
top=["6257647851398552960","6258982413699911808","6257671456539055488"]
res=mast({"service":"Mast.Catalogs.Filtered.Tic","format":"json","params":{"columns":"ID,GAIA,Tmag,Teff,logg,rad,mass,ra,dec,d","filters":[{"paramName":"GAIA","values":top}]}})
tic=pd.DataFrame(res['data']); print(tic.to_string())
for t in tic.ID:
    r=mast({"service":"Mast.Caom.Filtered","format":"json","params":{"columns":"obs_collection,provenance_name,target_name,sequence_number,dataURL,t_exptime","filters":[{"paramName":"target_name","values":[str(t)]},{"paramName":"dataproduct_type","values":["timeseries"]}]}})
    df=pd.DataFrame(r['data']); print(t, len(df)); 
    if len(df): print(df[['obs_collection','provenance_name','sequence_number','t_exptime','dataURL']].to_string())

# ── cell 10 · run_3v4ea0k055k3n6n1daycpvx8wj · succeeded ────────────────────────────────────────────
import numpy as np, os
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares, LombScargle
C=os.path.expandvars("$CS_WORKDIR/.cache/")
def load(fn):
    h=fits.open(C+fn); d=h[1].data; print(fn, h[1].columns.names[:12])
    t=d['TIME']; f=d['SAP_FLUX'] if 'KSPSAP_FLUX' not in d.names else d['KSPSAP_FLUX']; q=d['QUALITY']
    m=np.isfinite(t)&np.isfinite(f)&(q==0); t,f=t[m],f[m]; f=f/np.median(f)
    # cut 0.5 d at gap edges
    gaps=np.where(np.diff(t)>0.5)[0]; edges=[t[0]]+[x for g in gaps for x in (t[g],t[g+1])]+[t[-1]]
    keep=np.ones(len(t),bool)
    for e in edges: keep&=np.abs(t-e)>0.5
    return t[keep],f[keep]
res={}
for tic,fn in [("432253941","hlsp_qlp_tess_ffi_s0091-0000000432253941_tess_v01_llc.fits"),("432247621","hlsp_qlp_tess_ffi_s0091-0000000432247621_tess_v01_llc.fits")]:
    t,f=load(fn); print(tic,len(t),"pts", round(t.min(),2),round(t.max(),2),"rms ppm",round(np.std(f)*1e6))
    periods=np.exp(np.linspace(np.log(0.3),np.log(12),20000)); durs=[0.04,0.08,0.12,0.2]
    def bls(y):
        r=BoxLeastSquares(t,y).power(periods,durs,objective='snr'); i=np.argmax(r.power); return r,i
    r,i=bls(f); rf,iff=bls(2-f)
    ok=np.ones(len(periods),bool)
    for a in [6.85,13.7]: ok&=np.abs(periods-a)>0.3
    i=np.argmax(np.where(ok,r.power,-1)); iff=np.argmax(np.where(ok,rf.power,-1))
    print(f"  BLS best P={periods[i]:.4f} d SNR={r.power[i]:.2f} depth={r.depth[i]*1e6:.0f} ppm; flipped best SNR={rf.power[iff]:.2f} ratio={r.power[i]/rf.power[iff]:.2f}")
    fr,pw=LombScargle(t,f).autopower(minimum_frequency=1/12,maximum_frequency=1/0.05,samples_per_peak=10)
    j=np.argmax(pw); amp=np.sqrt(pw[j])*np.std(f)*np.sqrt(2)
    print(f"  LS best P={1/fr[j]:.4f} d power={pw[j]:.4f}  approx amp {amp*1e6:.0f} ppm, FAP={LombScargle(t,f).false_alarm_probability(pw[j]):.2g}")
    res[tic]=dict(t=t,f=f,P=periods[i],snr=r.power[i],fsnr=rf.power[iff],per=periods,pow=r.power,fpow=rf.power,lsP=1/fr[j],lsf=fr,lsp=pw,t0=r.transit_time[i],dur=r.duration[i],depth=r.depth[i])
import pickle; pickle.dump(res,open(C+"lc_res.pkl","wb"))

# ── cell 11 · run_8k4cehc5090sec84qfydjvgfwp · failed — left out: it did not succeed, so a re-run skips it ──

# ── cell 12 · run_hr3nt9pkfm83yb130tgxyycxvs · succeeded ────────────────────────────────────────────
import numpy as np, os, pickle
from astropy.io import fits
from astropy.timeseries import BoxLeastSquares, LombScargle
C=os.path.expandvars("$CS_WORKDIR/.cache/")
def load(fn,col='DET_FLUX'):
    d=fits.open(C+fn)[1].data
    t=d['TIME']; f=d[col]; q=d['QUALITY']
    m=np.isfinite(t)&np.isfinite(f)&(q==0); t,f=t[m],f[m]; f=f/np.median(f)
    gaps=np.where(np.diff(t)>0.5)[0]; edges=[t[0]]+[x for g in gaps for x in (t[g],t[g+1])]+[t[-1]]
    keep=np.ones(len(t),bool)
    for e in edges: keep&=np.abs(t-e)>0.5
    print(fn[-40:],"gaps at",[round(t[g],2) for g in gaps])
    return t[keep],f[keep]
def sde(p): return (p-np.median(p))/np.std(p)
res={}
for tic,fn in [("432253941","hlsp_qlp_tess_ffi_s0091-0000000432253941_tess_v01_llc.fits"),("432247621","hlsp_qlp_tess_ffi_s0091-0000000432247621_tess_v01_llc.fits")]:
    t,f=load(fn); print(tic,len(t),"pts rms ppm",round(np.std(f)*1e6), "5-sigma n", np.sum(np.abs(f-1)>5*np.std(f)))
    periods=np.exp(np.linspace(np.log(0.3),np.log(11),20000)); durs=[0.04,0.08,0.12,0.2]
    ok=np.ones(len(periods),bool)
    for a in [6.85,13.7]: ok&=np.abs(periods-a)>0.3
    r=BoxLeastSquares(t,f).power(periods,durs); rf=BoxLeastSquares(t,2-f).power(periods,durs)
    s,sf=sde(r.power),sde(rf.power)
    i=np.argmax(np.where(ok,s,-99)); iff=np.argmax(np.where(ok,sf,-99))
    print(f"  BLS best P={periods[i]:.4f} d SDE={s[i]:.2f} depth={r.depth[i]*1e6:.0f}±{r.depth_err[i]*1e6:.0f} ppm dur={r.duration[i]:.2f}; flipped SDE={sf[iff]:.2f} at {periods[iff]:.3f}; ratio={s[i]/sf[iff]:.2f}")
    ls=LombScargle(t,f); fr,pw=ls.autopower(minimum_frequency=1/11,maximum_frequency=1/0.05,samples_per_peak=10)
    j=np.argmax(pw); print(f"  LS best P={1/fr[j]:.4f} d power={pw[j]:.4f} FAP={ls.false_alarm_probability(pw[j]):.2g}")
    res[tic]=dict(t=t,f=f,P=periods[i],sde=s[i],fsde=sf[iff],per=periods,pow=s,fpow=sf,lsP=1/fr[j],lsf=fr,lsp=pw,t0=r.transit_time[i],dur=r.duration[i],depth=r.depth[i])
d=fits.open(C+"hlsp_tars_tess_ffi_s0091-0000000432253941_tess_v01_lc.fits")[1].data; print("TARS cols",d.names)
pickle.dump(res,open(C+"lc_res.pkl","wb"))

# ── cell 13 · run_a515xnnhy5hw30xmbfgqb6vre5 · succeeded ────────────────────────────────────────────
for t in ['gaiadr4.nss_two_body_orbit','gaiadr4.nss_masses']:
    r=out[t].iloc[0]; print("==",t); print(r[[c for c in out[t].columns if pd.notna(r[c]) and not c.startswith('corr')]].to_string())
gs=out['gaiadr4.gaia_source'].iloc[0]
print(gs[[c for c in ['parallax','parallax_error','ruwe','phot_g_mean_mag','bp_rp','radial_velocity','non_single_star','phot_variable_flag'] if c in gs.index]].to_string())
for t,df in out.items(): df.to_csv(os.path.expandvars(f"$CS_WORKDIR/.cache/{t}.csv"),index=False)

# ── cell 14 · run_de1apeapvr9ng73ynqkahk01rf · succeeded ────────────────────────────────────────────
d.to_csv("oddness_scores_all348.csv",index=False)
o=out['gaiadr4.nss_two_body_orbit'].iloc[0]; mm=out['gaiadr4.nss_masses'].iloc[0]
a0au=o.semi_major_axis/o.parallax; P=o.period/365.25
amrf=a0au/(mm.m1**(1/3)*P**(2/3)); print("a0 AU",round(a0au,3),"AMRF",round(amrf,3))
# AMRF for a single MS companion: q/(1+q)^(2/3) * (1 - S(1+q)/(q(1+S))) with S=flux ratio; luminous MS q gives max ~
q=mm.m2/mm.m1; print("q",round(q,3),"dark-companion AMRF",round(q/(1+q)**(2/3),3))
MG1=o.phot_g_mean_mag+5*np.log10(o.parallax/100) if 'phot_g_mean_mag' in o else 11.0356+5*np.log10(o.parallax/100)
print("primary MG",round(MG1,2), "dist pc",round(1000/o.parallax))
for mg2,lab in [(6.8,'K5V ~0.68 Msun'),(7.3,'K7V ~0.63 Msun')]:
    print(lab,"expected G flux ratio",round(10**(-0.4*(mg2-MG1)),3))
print(d.head(11)[['source_id','score']].to_string())

# ── cell 15 · run_n40nx12wgkmpnfbvsfyx5zt1ch · succeeded ────────────────────────────────────────────
import os, pickle
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
apply_figure_style(sizes=(13,12,11))
FOC="#C2410C"; GR="#9CA3AF"
pick=6257647851398552960; P0=d.iloc[0]
sig={'s_ruwe':'wobble','s_nss':'Gaia orbit','s_cmd':'odd colour/brightness','s_motion':'fast','s_comove':'twin nearby','s_var':'variable','s_rverr':'shaky speed'}

# --- CMD
# Shows: Colour-brightness chart of 348 Libra-patch stars: BP-RP across, absolute G up (bright at top); grey stars, the pick circled. Pick sits among subgiants at MG 2.23, BP-RP 1.10.
# Methods:
# 1. Gaia DR3 stars G<15 within 0.5 deg of RA 228.475, Dec -17.504 (ESA TAP).
# 2. Absolute G from 1/parallax, only stars with parallax_over_error > 5; no dust correction.
# 3. Odd one out (top oddness score) circled in orange.
fig,ax=plt.subplots(figsize=(7.2,6))
g5=d[d.parallax_over_error>5]
ax.scatter(g5.bp_rp,g5.MG,s=14,c=GR,lw=0)
ax.scatter([P0.bp_rp],[P0.MG],s=260,facecolors='none',edgecolors=FOC,lw=2.5)
ax.annotate("odd one out\nTYC 6174-522-1",(P0.bp_rp,P0.MG),xytext=(P0.bp_rp+0.7,P0.MG-2.2),color=FOC,arrowprops=dict(arrowstyle='-',color=FOC))
ax.invert_yaxis(); ax.set_xlabel("Colour (Gaia BP−RP): bluer ← → redder"); ax.set_ylabel("Brightness if all at 10 pc (abs. G mag)")
ax.set_title(f"{len(g5)} stars in a Libra patch, by colour and true brightness"); ax.margins(0.04)
fig.savefig("1_colour_brightness_chart.png"); check_figure(fig,"1_colour_brightness_chart.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# --- top10 stacked bars
# Shows: Oddness score bar chart, top 10 stars, score across, stacked by sign (wobble, Gaia orbit, colour, speed, twin, variable, shaky RV). Pick 22.9, next 18.0; patch median 1.9.
# Methods:
# 1. Each sign is a robust z-score (median, 1.4826*MAD) vs the 348 patch stars, negative set to 0, capped at 10.
# 2. Gaia orbit sign: 5 if non_single_star>0, +3 if in nss_two_body_orbit; twin: 3; variable flag: 4.
# 3. Speed uses tangential speed from 1/parallax, combined with Gaia RV where present.
# 4. Signs added into one score.
t10=d.head(10).iloc[::-1]
cols=['#C2410C','#1D4ED8','#7C3AED','#0F766E','#B45309','#BE185D','#4B5563']
fig,ax=plt.subplots(figsize=(7.2,5.6)); left=np.zeros(10)
for (k,lab),c in zip(sig.items(),cols):
    ax.barh(range(10),t10[k],left=left,color=c,label=lab,height=0.7); left+=t10[k].values
labels=[("★ " if s==pick else "")+str(s) for s in t10.source_id]
ax.set_yticks(range(10)); ax.set_yticklabels(labels,fontsize=10); ax.set_xlabel("Oddness score (sum of signs)")
ax.set_title("Top 10 oddest stars: the pick leads by 4.9 points")
ax.axvline(np.median(d.score),color='k',ls=':',lw=1); ax.text(np.median(d.score)+0.3,-0.9,"typical star",fontsize=10)
ax.legend(loc='lower right',fontsize=10,ncol=2); ax.set_ylim(-1.2,9.6)
fig.savefig("2_oddness_top10.png"); check_figure(fig,"2_oddness_top10.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# ── cell 16 · run_rvy62np8trsrns4119mb7m4jna · succeeded ────────────────────────────────────────────
cols=['#C2410C','#1D4ED8','#7C3AED','#0F766E','#EAB308','#BE185D','#4B5563']
# Shows: Oddness score bar chart, top 10 stars, score across, stacked by sign (wobble, Gaia orbit, colour, speed, twin, variable, shaky RV). Pick 22.9, next 18.0; patch median 1.9.
# Changed: legend moved above bars; 'twin nearby' recoloured yellow.
# Methods:
# 1. Each sign is a robust z-score (median, 1.4826*MAD) vs the 348 patch stars, negative set to 0, capped at 10.
# 2. Gaia orbit sign: 5 if non_single_star>0, +3 if in nss_two_body_orbit; twin: 3; variable flag: 4.
# 3. Speed uses tangential speed from 1/parallax, combined with Gaia RV where present.
# 4. Signs added into one score.
fig,ax=plt.subplots(figsize=(7.2,6.2)); left=np.zeros(10)
for (k,lab),c in zip(sig.items(),cols):
    ax.barh(range(10),t10[k],left=left,color=c,label=lab,height=0.7); left+=t10[k].values
ax.set_yticks(range(10)); ax.set_yticklabels(labels,fontsize=10); ax.set_xlabel("Oddness score (sum of signs)")
ax.axvline(np.median(d.score),color='k',ls=':',lw=1); ax.text(np.median(d.score)+0.3,-0.95,"typical star",fontsize=10)
for i,s in enumerate(t10.score): ax.text(s+0.3,i,f"{s:.1f}",va='center',fontsize=10)
ax.set_ylim(-1.3,9.5); ax.set_xlim(0,26)
ax.legend(loc='lower center',bbox_to_anchor=(0.45,1.0),ncol=4,fontsize=10)
fig.suptitle("Top 10 oddest stars: the pick leads by 4.9 points",x=0.08,ha='left',y=1.06,fontsize=13)
fig.savefig("2_oddness_top10.png"); check_figure(fig,"2_oddness_top10.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# orbit
o=out['gaiadr4.nss_two_body_orbit'].iloc[0]
# Shows: Sky wobble of TYC 6174-522-1 from Gaia DR4 orbit: east-west across, north-south up, in milliarcseconds; ellipse 1.34 mas, period 647 d, seen 45 deg tilted.
# Methods:
# 1. Gaia DR4 nss_two_body_orbit (AstroSpectroSB1): P 647.17 d, e 0.185, a0 1.3375 mas, i 135.2, omega 350.6, Omega 26.8.
# 2. Kepler equation solved over one orbit; Thiele-Innes projection to sky offsets of the light centre.
# 3. Dots every 30 days; no data points drawn, this is the fitted orbit.
P,e,a,i,w,W=o.period,o.eccentricity,o.semi_major_axis,np.radians(o.inclination),np.radians(o.arg_periastron),np.radians(o.pos_ascending_node)
A=a*(np.cos(w)*np.cos(W)-np.sin(w)*np.sin(W)*np.cos(i)); B=a*(np.cos(w)*np.sin(W)+np.sin(w)*np.cos(W)*np.cos(i))
F=-a*(np.sin(w)*np.cos(W)+np.cos(w)*np.sin(W)*np.cos(i)); G=-a*(np.sin(w)*np.sin(W)-np.cos(w)*np.cos(W)*np.cos(i))
def orbit(tt):
    M=2*np.pi*tt/P; E=M.copy()
    for _ in range(50): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    X=np.cos(E)-e; Y=np.sqrt(1-e**2)*np.sin(E)
    return B*X+G*Y, A*X+F*Y   # dRA*, dDec
tt=np.linspace(0,P,800); x,y=orbit(tt); td=np.arange(0,P,30); xd,yd=orbit(td)
fig,ax=plt.subplots(figsize=(7.2,6.6),facecolor='#0B1020'); ax.set_facecolor('#0B1020')
ax.plot(x,y,color='#FDBA74',lw=2.5); ax.scatter(xd,yd,s=18,color='white',zorder=3)
ax.scatter([0],[0],marker='+',s=200,color='#93C5FD',lw=2); ax.text(0.06,-0.16,"centre of mass",color='#93C5FD',fontsize=11)
ax.scatter([x[0]],[y[0]],s=150,color='#FB923C',zorder=4); ax.text(x[0]+0.07,y[0]+0.05,"closest approach",color='#FB923C',fontsize=11)
ax.set_aspect('equal'); ax.invert_xaxis()
for s in ax.spines.values(): s.set_color('#CBD5E1')
ax.tick_params(colors='#CBD5E1'); ax.set_xlabel("East ← → West (milliarcsec)",color='#E2E8F0'); ax.set_ylabel("South ↓ ↑ North (milliarcsec)",color='#E2E8F0')
ax.set_title("TYC 6174-522-1 wobbles around an unseen partner every 647 days",color='white',fontsize=13)
ax.text(0.02,0.02,"Gaia DR4 orbit · white dots every 30 days\nwhole loop ≈ width of a coin seen from 3,000 km",transform=ax.transAxes,color='#CBD5E1',fontsize=10)
ax.margins(0.12)
fig.savefig("3_star_wobble_orbit.png",facecolor=fig.get_facecolor()); check_figure(fig,"3_star_wobble_orbit.png",final_width_in=7.2,min_pt=7); plt.close(fig)
print("orbit extent mas", round(np.ptp(x),2), round(np.ptp(y),2))

# ── cell 17 · run_ydqx3mzmdhfvbfg46h804epy7b · succeeded ────────────────────────────────────────────
print("coin km", 0.02/(np.radians(2.5/3.6e6))/1000)
# Shows: Sky wobble of TYC 6174-522-1 from Gaia DR4 orbit: east-west across, north-south up, in milliarcseconds; ellipse 1.34 mas, period 647 d, seen 45 deg tilted.
# Changed: closest-approach label moved off the line; coin distance corrected to 1,600 km.
# Methods:
# 1. Gaia DR4 nss_two_body_orbit (AstroSpectroSB1): P 647.17 d, e 0.185, a0 1.3375 mas, i 135.2, omega 350.6, Omega 26.8.
# 2. Kepler equation solved over one orbit; Thiele-Innes projection to sky offsets of the light centre.
# 3. Dots every 30 days; no data points drawn, this is the fitted orbit.
fig,ax=plt.subplots(figsize=(7.2,6.6),facecolor='#0B1020'); ax.set_facecolor('#0B1020')
ax.plot(x,y,color='#FDBA74',lw=2.5); ax.scatter(xd,yd,s=18,color='white',zorder=3)
ax.scatter([0],[0],marker='+',s=200,color='#93C5FD',lw=2); ax.text(0.06,-0.16,"centre of mass",color='#93C5FD',fontsize=11)
ax.scatter([x[0]],[y[0]],s=150,color='#FB923C',zorder=4); ax.annotate("closest approach",(x[0],y[0]),xytext=(x[0]+0.55,y[0]+0.35),color='#FB923C',fontsize=11,arrowprops=dict(arrowstyle='-',color='#FB923C'))
ax.set_aspect('equal'); ax.invert_xaxis()
for s in ax.spines.values(): s.set_color('#CBD5E1')
ax.tick_params(colors='#CBD5E1'); ax.set_xlabel("East ← → West (milliarcsec)",color='#E2E8F0'); ax.set_ylabel("South ↓ ↑ North (milliarcsec)",color='#E2E8F0')
ax.set_title("TYC 6174-522-1 wobbles around an unseen partner every 647 days",color='white',fontsize=13)
ax.text(0.02,0.02,"Gaia DR4 orbit · white dots every 30 days\nwhole loop ≈ a coin seen from 1,600 km away",transform=ax.transAxes,color='#CBD5E1',fontsize=10)
ax.margins(0.12); ax.set_ylim(-1.75,1.6)
fig.savefig("3_star_wobble_orbit.png",facecolor=fig.get_facecolor()); check_figure(fig,"3_star_wobble_orbit.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# light curve
res=pickle.load(open(os.path.expandvars("$CS_WORKDIR/.cache/lc_res.pkl"),"rb")); r=res["432253941"]
# Shows: TESS light curve of TIC 432253941, sector 91 (QLP): time across, brightness up; flat within ~0.1%. Lower panel: dip search strength for real (orange) vs flipped (grey) data; best 0.334 d SDE 12.1 < flipped 14.9.
# Methods:
# 1. TESS QLP FFI light curve, sector 91, DET_FLUX, QUALITY==0, divided by median.
# 2. 0.5 d removed at each gap edge; 30-min bins drawn over the raw points.
# 3. Box Least Squares 0.3-11 d, durations 1-4.8 h; strength as SDE; same search on the flipped light curve.
# 4. Periods within 0.3 d of 6.85 and 13.7 d skipped (TESS orbit).
fig,(a1,a2)=plt.subplots(2,1,figsize=(7.2,6.4),gridspec_kw=dict(hspace=0.55))
t,f=r['t'],r['f']; a1.scatter(t-t.min(),(f-1)*100,s=2,c=GR,lw=0)
nb=int(np.ptp(t)/0.0208); be=np.linspace(t.min(),t.max(),nb); idx=np.digitize(t,be); bm=np.array([np.mean(f[idx==k]) if np.any(idx==k) else np.nan for k in range(1,nb)]); bt=0.5*(be[1:]+be[:-1])
a1.plot(bt-t.min(),(bm-1)*100,color=FOC,lw=1.2); a1.set_ylim(-0.6,0.6)
a1.set_xlabel("Days since start of TESS sector 91"); a1.set_ylabel("Brightness change (%)"); a1.set_title("TESS sees a steady star: no dips")
a2.plot(r['per'],r['fpow'],color=GR,lw=1,label="flipped data"); a2.plot(r['per'],r['pow'],color=FOC,lw=1.2,label="real data")
a2.set_xscale('log'); a2.set_xticks([0.3,1,3,10]); a2.set_xticklabels(["0.3","1","3","10"]); a2.set_xlabel("Trial period (days)"); a2.set_ylabel("Dip-search strength")
a2.set_title(f"Best real peak ({r['sde']:.1f}) loses to flipped ({r['fsde']:.1f})"); a2.legend(loc='upper left',fontsize=10)
fig.savefig("4_tess_light_curve.png"); check_figure(fig,"4_tess_light_curve.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# ── cell 18 · run_wgtd1gpacgpar976pgn2rxpssh · succeeded ────────────────────────────────────────────
from PIL import Image
im=np.asarray(Image.open(os.path.expandvars("$CS_WORKDIR/.cache/patch_dss.jpg")))
RA0,DEC0=228.475,-17.504; sc=1.1/1200
def pix(ra,dec):
    r0,d0,r,dd=map(np.radians,(RA0,DEC0,ra,dec))
    cosc=np.sin(d0)*np.sin(dd)+np.cos(d0)*np.cos(dd)*np.cos(r-r0)
    xi=np.cos(dd)*np.sin(r-r0)/cosc; eta=(np.cos(d0)*np.sin(dd)-np.sin(d0)*np.cos(dd)*np.cos(r-r0))/cosc
    return 600-np.degrees(xi)/sc, 600-np.degrees(eta)/sc
# Shows: DSS2 colour photo of the 1-degree Libra patch, north up, east left; circle = search area; top 3 oddest stars ringed and numbered 1-3.
# Methods:
# 1. DSS2 colour image from CDS hips2fits, 1.1 deg wide, TAN projection centred on RA 228.475, Dec -17.504.
# 2. Gaia DR3 positions of the three highest oddness scores placed with the same projection.
fig,ax=plt.subplots(figsize=(7.2,7.4)); ax.imshow(im); ax.set_axis_off()
th=np.linspace(0,2*np.pi,300); ax.plot(600+0.5/sc*np.cos(th),600+0.5/sc*np.sin(th),color='white',lw=1,ls='--',alpha=0.7)
names=["1  odd one out: TYC 6174-522-1","2  fast halo giant (RV +335 km/s)","3  far-off fast giant"]
for k in range(3):
    px,py=pix(d.iloc[k].ra,d.iloc[k].dec); c=[FOC,'#38BDF8','#A3E635'][k]
    ax.scatter(px,py,s=500,facecolors='none',edgecolors=c,lw=2.2); ax.text(px+22,py-22,str(k+1),color=c,fontsize=15,weight='bold')
    ax.text(15,1120+k*-0+ (k*35)-35,names[k],color=c,fontsize=12,weight='bold',va='top')
ax.set_title("Our random patch of Libra (1° across), top 3 oddest stars ringed")
fig.savefig("0_sky_patch_top3.jpg",pil_kwargs=dict(quality=90)); check_figure(fig,"0_sky_patch_top3.jpg",final_width_in=7.2,min_pt=7); plt.close(fig)

# ── cell 19 · run_6qxctc6rsbma77qytzhqrs8x63 · succeeded ────────────────────────────────────────────
# Shows: DSS2 colour photo of the 1-degree Libra patch, north up, east left; circle = search area; top 3 oddest stars ringed and numbered 1-3.
# Changed: key moved below the photo, brighter colour for star 1.
# Methods:
# 1. DSS2 colour image from CDS hips2fits, 1.1 deg wide, TAN projection centred on RA 228.475, Dec -17.504.
# 2. Gaia DR3 positions of the three highest oddness scores placed with the same projection.
fig,ax=plt.subplots(figsize=(7.2,8)); ax.imshow(im); ax.set_axis_off()
ax.plot(600+0.5/sc*np.cos(th),600+0.5/sc*np.sin(th),color='white',lw=1,ls='--',alpha=0.7)
cc=['#FB923C','#38BDF8','#A3E635']; kc=['#C2410C','#0369A1','#4D7C0F']
for k in range(3):
    px,py=pix(d.iloc[k].ra,d.iloc[k].dec)
    ax.scatter(px,py,s=500,facecolors='none',edgecolors=cc[k],lw=2.2); ax.text(px+22,py-22,str(k+1),color=cc[k],fontsize=15,weight='bold')
    fig.text(0.1,0.085-k*0.03,names[k],color=kc[k],fontsize=12,weight='bold')
ax.set_title("Our random patch of Libra (1° across), top 3 oddest stars ringed")
fig.savefig("0_sky_patch_top3.jpg",pil_kwargs=dict(quality=90)); check_figure(fig,"0_sky_patch_top3.jpg",final_width_in=7.2,min_pt=7); plt.close(fig)

# summary card
pk=np.asarray(Image.open(os.path.expandvars("$CS_WORKDIR/.cache/pick_dss.jpg")))
# Shows: Hunt summary card: real DSS photo of TYC 6174-522-1 beside key results (score 22.9 vs 18.0, 647-day Gaia DR4 orbit, partner 0.65 Msun with ~no light, TESS flat).
# Methods:
# 1. DSS2 colour 0.3 deg cutout (CDS hips2fits) of the pick.
# 2. Numbers from this hunt's oddness scores, Gaia DR4 nss_two_body_orbit and nss_masses, and TESS QLP sector 91 search.
fig=plt.figure(figsize=(10,5.6),facecolor='#0B1020')
a=fig.add_axes([0.03,0.08,0.42,0.8]); a.imshow(pk); a.set_axis_off()
a.add_patch(plt.Circle((300,300),28,fill=False,ec='#FB923C',lw=2))
a.text(0,-18,"Real sky photo (DSS2), 0.3° wide",color='#CBD5E1',fontsize=11)
T=lambda y,s,**k: fig.text(0.49,y,s,color=k.pop('c','#E2E8F0'),**k)
T(0.88,"STAR HUNTER · ODD ONE OUT · LIBRA",fontsize=12,c='#94A3B8',weight='bold')
T(0.79,"TYC 6174-522-1",fontsize=24,c='white',weight='bold')
T(0.73,"Gaia DR3 6257647851398552960 · TIC 432253941",fontsize=11,c='#94A3B8')
lines=[("Oddest of 348 stars","22.9 points (next: 18.0)"),
       ("What it is","a swollen 'subgiant' star, ~1.3 Suns, 470 pc away"),
       ("The odd part","wobbles every 647 days (Gaia DR4)"),
       ("Its partner","~0.65 Suns of mass, but gives ~no light"),
       ("Best guess","a hidden white dwarf? (unconfirmed)"),
       ("TESS check","steady, no dips (sector 91)")]
for i,(k,v) in enumerate(lines):
    T(0.62-i*0.085,k,fontsize=11,c='#FDBA74'); T(0.575-i*0.085,v,fontsize=13)
T(0.04,"Verdict: Worth a second look",fontsize=14,c='#FB923C',weight='bold')
fig.savefig("5_hunt_summary_card.png",facecolor=fig.get_facecolor(),bbox_inches=None,dpi=200); check_figure(fig,"5_hunt_summary_card.png",final_width_in=10,min_pt=7,bbox_inches=None); plt.close(fig)

# ── cell 20 · run_jw896zkwb7848e7wpa2rgthsww · succeeded ────────────────────────────────────────────
import requests, pandas as pd, io, os, numpy as np
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def tap(q, timeout=90):
    r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),timeout=timeout); r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
pick=6257647851398552960
tabs=['ap_xp','ap_rvs','ap_chem','ap_class','ap_hot','vari_compact_companion','vari_summary','bh_two_body_orbit','gaia_exoplanet_candidates','nss_masses_supp','nss_two_body_orbit_supp','rvs_two_body_orbit','rv_combined_orbital_solutions','nss_orbital_alternative_validation_criteria_k1_a0','nss_orbital_alternative_validation_criteria_k1_a23','nss_orbital_alternative_validation_criteria_k2_a0','all_source_rvs','synthetic_photometry_gspc']
from concurrent.futures import ThreadPoolExecutor
def one(t):
    try: return t,tap(f"SELECT * FROM gaiadr4.{t} WHERE source_id={pick}")
    except Exception as e: return t,str(e)[:100]
with ThreadPoolExecutor(6) as ex: R=dict(ex.map(one,tabs))
os.makedirs(os.path.expandvars("$CS_WORKDIR/.cache/dr4"),exist_ok=True)
for t,v in R.items():
    if isinstance(v,str): print(t,"ERR",v); continue
    print("==",t,len(v))
    if len(v):
        v.to_csv(os.path.expandvars(f"$CS_WORKDIR/.cache/dr4/{t}.csv"),index=False)
        r=v.iloc[0]; keep=[c for c in v.columns if pd.notna(r[c]) and not c.startswith('corr') and 'flag' not in c.lower()]
        print(r[keep].to_string()[:2500])

# ── cell 21 · run_dkzqjm3j9qjnf2h6dx7401xbpz · succeeded ────────────────────────────────────────────
import pandas as pd, os, numpy as np
D=os.path.expandvars("$CS_WORKDIR/.cache/dr4/")
for t in ['ap_xp','ap_rvs']:
    r=pd.read_csv(D+t+'.csv').iloc[0]
    keys=[c for c in r.index if pd.notna(r[c]) and any(s in c for s in ['teff','logg','mh_','distance','mass_flame','radius_flame','lum_flame','age_flame','evolstage','vbroad','ebpminrp','ag_']) and not c.endswith(('_lower','_upper'))]
    print("==",t); print(r[keys].to_string())
s=pd.read_csv(D+'all_source_rvs.csv').iloc[0]; print(s[[c for c in s.index if any(k in c for k in ['double','sb2','vbroad','renorm','amplitude','radial_velocity_sys'])]].to_string())

# ── cell 22 · run_cva17psf1d4m0b5y5a4exk9c00 · succeeded ────────────────────────────────────────────
import numpy as np, pandas as pd, os
from scipy.optimize import brentq
C=os.path.expandvars("$CS_WORKDIR/.cache/")
L=open(C+"mamajek/eem.txt").read().splitlines()
hdr=L[22].lstrip('#').split(); rows=[]
for l in L[23:141]:
    p=l.split()
    if len(p)==len(hdr): rows.append(p)
mj=pd.DataFrame(rows,columns=hdr); mj=mj.loc[:,~mj.columns.duplicated()]
for c in ['M_G','Msun','Teff']: mj[c]=pd.to_numeric(mj[c],errors='coerce')
mj=mj.dropna(subset=['M_G','Msun']); mj=mj[mj.SpT.str.match(r'^[FGKM]')].sort_values('Msun')
o=pd.read_csv(C+"gaiadr4.nss_two_body_orbit.csv").iloc[0]
plx,a0,P,e,K,inc=o.parallax,o.semi_major_axis,o.period,o.eccentricity,o.semi_amplitude_primary,np.radians(o.inclination)
a_astro=a0/plx                                    # AU, photocentre orbit
a_rv=K*1e3*P*86400*np.sqrt(1-e**2)/(2*np.pi)/1.495978707e11/abs(np.sin(inc))   # AU, star's own orbit from RVs
print(f"orbit size from wobble {a_astro:.3f} AU; from speed changes {a_rv:.3f} AU; ratio {a_astro/a_rv:.3f}")
Pyr=P/365.25
# Dereddened primary MG: DR4 G 11.0356, plx 2.1208, A_G 0.248 (GSP-Phot)
MG1=11.0356+5*np.log10(plx/100)-0.248; print("primary MG dereddened", round(MG1,2))
out=[]
for M1,src in [(1.33,'Gaia nss_masses m1'),(1.53,'FLAME spec'),(1.74,'FLAME xp')]:
    for a1,lab in [(a_astro,'wobble'),(a_rv,'speed')]:
        M2=brentq(lambda m: (a1*(M1+m)/m)**3/Pyr**2-(M1+m),0.01,10)
        MG2=np.interp(M2,mj.Msun,mj.M_G); fr=10**(-0.4*(MG2-MG1))
        out.append((src,M1,lab,round(M2,3),round(MG2,2),round(fr,4)))
out=pd.DataFrame(out,columns=['M1 source','M1','orbit from','M2 (dark)','MG if normal star','light share if normal star'])
print(out.to_string()); out.to_csv("dark_partner_test.csv",index=False)
print("Gaia DR4 fluxratio -0.0078 (range -0.025 to 0.010)")
# two M dwarfs alternative
for m in [0.33,0.37]:
    print("two stars each",m,"Msun -> each MG",np.interp(m,mj.Msun,mj.M_G),"light share total",round(2*10**(-0.4*(np.interp(m,mj.Msun,mj.M_G)-MG1)),4))

# ── cell 23 · run_ybdn8sdp718kf9k3bgf03vn7kt · succeeded ────────────────────────────────────────────
import numpy as np, pandas as pd, os
C=os.path.expandvars("$CS_WORKDIR/.cache/")
out=pd.read_csv("dark_partner_test.csv")
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import matplotlib.pyplot as plt
apply_figure_style(sizes=(13,12,11))
# Shows: Dark-partner test: light share of the partner (%) across; rows are guesses for the partner; Gaia DR4 allows at most 1.0%. A normal star would give 0.9-3.7%; two red dwarfs 0.13-0.18%; a white dwarf ~0.
# Methods:
# 1. Partner mass from the Gaia DR4 orbit (P 647.17 d, e 0.185, i 135.2) using either the sky wobble (a0/parallax) or the speed changes (K 7.24 km/s), for star masses 1.33 (Gaia nss_masses), 1.53 and 1.74 Msun (FLAME).
# 2. A normal star of that mass given its Gaia brightness M_G from Mamajek's dwarf table; star's own M_G 2.42 after dust (A_G 0.248).
# 3. Light share = partner flux / star flux in the G band.
# 4. Shaded band: range allowed by Gaia DR4 nss_masses fluxratio (-0.025 to 0.010).
fig,ax=plt.subplots(figsize=(7.2,5.0))
ax.axvspan(-0.2,1.0,color='#BFDBFE',alpha=0.7,lw=0); ax.text(0.05,7.25,"what Gaia allows\n(≤ 1.0%)",color='#1E3A8A',fontsize=11,va='top')
ys=[];labs=[]
for i,r in out.iterrows():
    y=6-i*0.75; ys.append(y); ax.scatter(r['light share if normal star']*100,y,s=90,color='#C2410C',zorder=3,marker='o' if r['orbit from']=='wobble' else 's')
    labs.append(f"normal star, {r['M2 (dark)']:.2f} Suns")
ax.scatter([0.13,0.18],[1.3,1.3],s=90,color='#0F766E',zorder=3); ax.plot([0.13,0.18],[1.3,1.3],color='#0F766E',lw=3)
ax.scatter([0],[0.55],s=160,color='#6D28D9',marker='*',zorder=3)
ax.set_yticks(ys+[1.3,0.55]); ax.set_yticklabels(labs+["two small red dwarfs","white dwarf"],fontsize=11)
ax.set_xlabel("Share of the light that the partner adds (%)"); ax.set_xlim(-0.2,4.2); ax.set_ylim(0,7.4)
ax.set_title("A normal-star partner would mostly be too bright for Gaia")
ax.text(4.1,0.2,"● orbit from wobble   ■ orbit from speed",ha='right',fontsize=10,color='#6B6B6B')
fig.savefig("6_dark_partner_test.png"); check_figure(fig,"6_dark_partner_test.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# ── cell 24 · run_wktrzg79hj939hshv9zegmzm0c · succeeded ────────────────────────────────────────────
import numpy as np, pandas as pd, os
from astropy.time import Time
C=os.path.expandvars("$CS_WORKDIR/.cache/")
rv=pd.read_csv(C+"dr4/rvs_two_body_orbit.csv").iloc[0]; nss=pd.read_csv(C+"gaiadr4.nss_two_body_orbit.csv").iloc[0]
def pred(jd,o,omega_deg):
    P,e,K,V,tp=o.period,o.eccentricity,o.semi_amplitude_primary,o.center_of_mass_velocity,o.t_periastron
    t=jd-2457389.0   # Gaia DR4 time reference J2016.0 (BJD-TCB 2457389.0)
    M=2*np.pi*(t-tp)/P; E=M
    for _ in range(60): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)); w=np.radians(omega_deg)
    return V+K*(np.cos(nu+w)+e*np.cos(w))
obs=[("RAVE DR6","2009-04-01T16:33",-32.64,1.87),("RAVE DR6","2009-04-06T17:01",-32.53,1.50),("GALAH DR3","2017-02-20T12:00",-26.37,None)]
print("DR4 combined orbit omega",nss.arg_periastron,"; RV-only omega",rv.arg_periastron)
rows=[]
for s,dt,v,ev in obs:
    jd=Time(dt).jd
    p1=pred(jd,nss,nss.arg_periastron); p2=pred(jd,rv,rv.arg_periastron)
    # sensitivity to period error over ~2700 d
    rows.append((s,dt[:10],v,ev,round(p1,2),round(p2,2)))
df=pd.DataFrame(rows,columns=['survey','date','measured RV','err','predicted (DR4 combined)','predicted (DR4 RV-only)']); print(df.to_string())
# Period uncertainty effect for 2009 epoch: cycles back
print("cycles to 2009:", round((Time('2009-04-03').jd-2457389.0)/nss.period,2), "phase error from P err:", round(abs((Time('2009-04-03').jd-2457389.0)/nss.period)*nss.period_error,1),"d")
# full predicted curve for plotting
df.to_csv("old_survey_speed_check.csv",index=False)
tt=np.linspace(Time('2008-06-01').jd,Time('2027-01-01').jd,6000); curve=pred(tt,nss,nss.arg_periastron)
np.save(C+"rv_curve.npy",np.c_[tt,curve]); print("curve min max",curve.min().round(2),curve.max().round(2))

# ── cell 25 · run_ypj39983xj5twbhpmw8yhtrkn5 · succeeded ────────────────────────────────────────────
import requests, io
TAP="https://gea.esac.esa.int/tap-server/tap/sync"
def tap(q):
    r=requests.post(TAP,data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q),timeout=90); r.raise_for_status(); return pd.read_csv(io.StringIO(r.text))
c=tap("SELECT table_name,column_name,description,unit FROM tap_schema.columns WHERE (table_name='gaiadr4.nss_two_body_orbit' OR table_name='gaiadr4.rvs_two_body_orbit' OR table_name='gaiadr3.nss_two_body_orbit') AND column_name='t_periastron'")
for _,r in c.iterrows(): print(r.table_name,"|",r.unit,"|",r.description[:600],"\n")
print(tap("SELECT ref_epoch FROM gaiadr4.gaia_source WHERE source_id=6257647851398552960"))

# ── cell 26 · run_ctjaxdy1fgxqms29fdkaedm2ze · succeeded ────────────────────────────────────────────
from astropy.time import Time
def pred2(jd,o,ref):
    P,e,K,V,tp,w=o.period,o.eccentricity,o.semi_amplitude_primary,o.center_of_mass_velocity,o.t_periastron,np.radians(o.arg_periastron)
    M=2*np.pi*(jd-ref-tp)/P; E=M
    for _ in range(60): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return V+K*(np.cos(nu+w)+e*np.cos(w))
refs={'J2016.0':2457389.0,'J2017.5':Time(2017.5,format='jyear').jd}
for s,dt,v,ev in obs:
    jd=Time(dt).jd
    print(s,dt[:10],v, {k:round(float(pred2(jd,nss,r)),2) for k,r in refs.items()}, "RV-only:",{k:round(float(pred2(jd,rv,r)),2) for k,r in refs.items()})
# DR3 orbit periastron (ref J2016.0) vs DR4 under each ref, folded to nearest cycle
dr3_tp=2457389.0-304.918665
for k,r in refs.items():
    t4=r+nss.t_periastron; n=np.round((t4-dr3_tp)/nss.period); print(k,"DR4 periastron minus DR3 periastron:",round(t4-n*nss.period-dr3_tp,1),"d (DR3 err 16.4 d)")

# ── cell 27 · run_rd9be9gt7ksfgnfk6vn8m8j9rv · succeeded ────────────────────────────────────────────
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import matplotlib.pyplot as plt
apply_figure_style(sizes=(13,12,11))
ref=refs['J2017.5']
tt=np.linspace(Time('2008-06-01').jd,Time('2027-01-01').jd,8000); cv=pred2(tt,nss,ref); yr=Time(tt,format='jd').decimalyear
# Shows: Speed toward/away from us, 2008-2027: years across, km/s up; line = Gaia DR4 orbit (647 d); RAVE 2009 (-32.6, -32.5) and GALAH 2017 (-26.4) land on it (predicted -32.4, -32.2, -26.4).
# Methods:
# 1. Line: Gaia DR4 nss_two_body_orbit (P 647.17 d, e 0.185, K 7.24 km/s, omega 350.6, systemic -29.38), periastron time taken relative to the DR4 reference epoch J2017.5.
# 2. Points: RAVE DR6 (VizieR III/283) two 2009 spectra with errors; GALAH DR3 (J/MNRAS/506/150) 2017-02-20, no error given.
# 3. Shaded: Gaia DR4 observing span, 2014.6-2020.0 (assumed from the DR4 66-month data window).
fig,ax=plt.subplots(figsize=(7.2,4.6))
ax.axvspan(2014.57,2020.05,color='#DBEAFE',lw=0); ax.text(2017.3,-19.6,"Gaia DR4 watching",ha='center',color='#1E3A8A',fontsize=11)
ax.plot(yr,cv,color='#C2410C',lw=1.6)
for s,dt,v,ev in obs:
    y=Time(dt).decimalyear; mk='s' if 'RAVE' in s else 'D'
    ax.errorbar(y,v,yerr=ev if ev else None,fmt=mk,ms=9,color='#0F766E' if 'RAVE' in s else '#6D28D9',mec='white',zorder=4,capsize=3)
ax.annotate("RAVE 2009",(2009.25,-32.6),xytext=(2009.6,-23.2),fontsize=11,color='#0F766E',arrowprops=dict(arrowstyle='-',color='#0F766E'))
ax.annotate("GALAH 2017",(2017.14,-26.37),xytext=(2020.6,-24.0),fontsize=11,color='#6D28D9',arrowprops=dict(arrowstyle='-',color='#6D28D9'))
ax.set_xlabel("Year"); ax.set_ylabel("Speed along our line of sight (km/s)"); ax.set_ylim(-37,-18.5)
ax.set_title("Two older surveys land on Gaia's orbit, back to 2009")
fig.savefig("7_speed_curve_17_years.png"); check_figure(fig,"7_speed_curve_17_years.png",final_width_in=7.2,min_pt=7); plt.close(fig)

# ── cell 28 · run_pmx15yjqg92pzhwf5217t1hmg2 · failed — kept as far as the statement that failed in the chat, since later cells may use what it set before that; a re-run prints its error and goes on ──
try:
    import numpy as np, pandas as pd
    # Gaia DR4 (orbit-corrected) reference: epoch J2017.5
    ra4,de4,pmra4,pmde4=228.152047,-17.799484,6.31552,6.247348
    # note: DR4 nss ra/dec are rounded to 1e-6 deg (3.6 mas) in the earlier printout; reload full precision
    o=pd.read_csv(os.path.expandvars("$CS_WORKDIR/.cache/gaiadr4.nss_two_body_orbit.csv")).iloc[0]
except Exception:
    __import__("builtins").print("cell 28 failed; going on:", __import__("builtins").ascii(__import__("sys").exc_info()[1]))

# ── cell 29 · run_rn7hsf6s9pfh1h0cxdpwpg6x2r · succeeded ────────────────────────────────────────────
import numpy as np, pandas as pd, os
o=pd.read_csv(os.path.expandvars("$CS_WORKDIR/.cache/gaiadr4.nss_two_body_orbit.csv")).iloc[0]
ra4,de4,pmra4,pmde4=o.ra,o.dec,o.pmra,o.pmdec
cosd=np.cos(np.radians(de4))
old=[("Tycho-2 mean position",228.15201760,-17.79957178,1991.68,1991.51,34,49),
     ("UCAC4 (mean epoch)",228.1520139,-17.7995200,1984.76,1985.32,27,27),
     ("2MASS (~1999)",228.152005,-17.799532,1999.3,1999.3,70,70)]
rows=[]
for n,ra,de,er,ed,sr,sd in old:
    dra=(ra4-ra)*cosd*3.6e6; dde=(de4-de)*3.6e6
    rows.append((n,er,round(dra/(2017.5-er),2),round(sr/(2017.5-er),2),round(dde/(2017.5-ed),2),round(sd/(2017.5-ed),2)))
df=pd.DataFrame(rows,columns=['source','epoch','pmRA_long','e_pmRA','pmDec_long','e_pmDec'])
df['RA_off_sigma']=((df.pmRA_long-pmra4)/df.e_pmRA).round(2); df['Dec_off_sigma']=((df.pmDec_long-pmde4)/df.e_pmDec).round(2)
print(df.to_string()); print("Gaia DR4 pm (orbit-corrected):",round(pmra4,3),round(pmde4,3),"; DR4 position stored to",o.ra_error,"/",o.dec_error,"mas")
df.to_csv("old_position_drift_check.csv",index=False)

# ── cell 30 · run_73m8tzbn3108yxq56aajk17x0x · succeeded ────────────────────────────────────────────
import requests, json, io, pandas as pd, os
B="https://api.starglass.cfa.harvard.edu/public/dasch/dr7/"
r=requests.post(B+"querycat",json={"refcat":"apass","ra_deg":228.152045,"dec_deg":-17.799487,"radius_arcsec":20},timeout=120)
print(r.status_code, r.text[:300])
rows=r.json(); cat=pd.read_csv(io.StringIO("\n".join(rows))); print(cat.columns.tolist()); print(cat.to_string()[:1500])

# ── cell 31 · run_r9fda7v7wn048qwdwpg2fnxbmg · succeeded ────────────────────────────────────────────
r=requests.post(B+"lightcurve",json={"refcat":"apass","ref_number":415123652174758,"gsc_bin_index":58653146},timeout=300)
print(r.status_code)
lc=pd.read_csv(io.StringIO("\n".join(r.json())))
lc.to_csv(os.path.expandvars("$CS_WORKDIR/.cache/dasch_lc_raw.csv"),index=False)
print(len(lc)); print(lc.columns.tolist())
print(lc.describe().T[['count','50%','min','max']].round(3).to_string()[:3000])

# ── cell 32 · run_0t4yezaq2cj6h7e21rg4pn9eqs · failed — kept as far as the statement that failed in the chat, since later cells may use what it set before that; a re-run prints its error and goes on ──
try:
    from astropy.time import Time
    d=lc[lc.ref_number.notna()].copy()
    d['m']=d.magcal_magdep; d['yr']=Time(d.date_jd,format='jd').decimalyear
    good=(d.magcal_local_error<0.2)&(d.limiting_mag_local-d.m>0.75)&(d.drad_rms2<10)&(d.m>8)
    g=d[good].copy()
    med=g.m.median(); mad=1.4826*np.median(np.abs(g.m-med))
    g['clip']=np.abs(g.m-med)<4*mad
    print("detections",len(d),"after quality cuts",len(g),"within 4 sigma",g.clip.sum())
except Exception:
    __import__("builtins").print("cell 32 failed; going on:", __import__("builtins").ascii(__import__("sys").exc_info()[1]))

# ── cell 33 · run_kzqgwh2abbahm49hjh5jzb30zw · succeeded ────────────────────────────────────────────
import warnings; warnings.filterwarnings('ignore')
g['keep']=np.abs(g.m-med)<4*mad
print("detections",len(d),"after quality cuts",len(g),"within 4 sigma",int(g.keep.sum()))
print(f"median mag {med:.2f}, scatter (MAD-sigma) {mad:.3f}, span {g.yr.min():.1f}-{g.yr.max():.1f}")
gc=g[g.keep]
print(gc.groupby((gc.yr//10)*10).m.agg(['count','median','std']).round(3).to_string())
out=g[~g.keep].sort_values('yr'); print("outliers:",len(out)); print(out[['yr','m','magcal_local_error','limiting_mag_local','series']].head(12).to_string())
from astropy.timeseries import LombScargle
ls=LombScargle(gc.date_jd,gc.m); f,pw=ls.autopower(minimum_frequency=1/3000,maximum_frequency=1/1.5,samples_per_peak=5)
j=np.argmax(pw); print("LS best period",round(1/f[j],3),"d power",round(pw[j],4),"FAP",ls.false_alarm_probability(pw[j]))
ph=((gc.date_jd-2457936.875+248.95)/647.17)%1
bins=np.linspace(0,1,11); print("phase-binned median at 647 d:",[round(float(np.median(gc.m[(ph>=a)&(ph<b)])),3) for a,b in zip(bins[:-1],bins[1:])])
g.to_csv("dasch_lightcurve_clean.csv",index=False)

# ── cell 34 · run_pbw1gy1tzs77jh1j160z6p9b4j · succeeded ────────────────────────────────────────────
try:
    exec(open(os.environ["CS_PLUGINS"] + "/claude-science/skills/sci-core-figure-style/kernel.py", "rb").read())
except (KeyError, OSError):
    print("figure helpers not loaded")
    apply_figure_style = set_frame = panel_letter = goodness_arrow = check_figure = render_check = panel_crops = lambda *a, **k: {}
import matplotlib.pyplot as plt
apply_figure_style(sizes=(13,12,11))
dm=gc.groupby((gc.yr//5)*5+2.5).m.median()
# Shows: Brightness of TYC 6174-522-1 on Harvard glass plates 1889-1989: year across, magnitude up (brighter higher); 1,143 plates, steady near 12.1; 5-year medians within 12.07-12.15.
# Methods:
# 1. DASCH DR7 light curve (Harvard plates) for APASS source J151236.5-174758, via the public Starglass API.
# 2. Kept plates with calibration error < 0.2 mag, at least 0.75 mag above the plate limit and astrometric residual drad_rms2 < 10; magnitude = magcal_magdep.
# 3. Points beyond 4 robust sigma (8 plates) dropped; grey = single plates, orange = 5-year medians.
fig,ax=plt.subplots(figsize=(7.2,4.2))
ax.scatter(gc.yr,gc.m,s=5,color='#9CA3AF',lw=0,alpha=0.7)
ax.plot(dm.index,dm.values,'o-',color='#C2410C',ms=5,lw=1.5)
ax.invert_yaxis(); ax.set_xlabel("Year"); ax.set_ylabel("Brightness (magnitude, brighter ↑)")
ax.set_title("100 years on Harvard glass plates: the star never flickered")
ax.text(0.01,0.03,f"{len(gc):,} plates, 1889–1989 · orange: 5-year medians",transform=ax.transAxes,fontsize=10,color='#6B6B6B')
fig.savefig("8_century_on_glass_plates.png"); check_figure(fig,"8_century_on_glass_plates.png",final_width_in=7.2,min_pt=7); plt.close(fig)
print(dm.round(3).min(),dm.round(3).max())

