#!/usr/bin/env python3
# Claude Science — the python cells of one conversation, exported 2026-12-20 08:29 UTC
# assembled by Claude Science from its record of each cell (the cell's code as read back after it ran) — the code that RAN, nothing re-derived but for ACCOUNT-ID-REMOVED, which stands for an account's folder in a path, and for a cell marked kept, which stands indented inside try/except and ends with the statement that failed; run it top to bottom in one interpreter

# ── cell 1 · run_fm6pqav1azczrt81cccsm0kr46 · succeeded ─────────────────────────────────────────────
import zipfile, ast
ep=os.environ["CS_WORKDIR"]+"/.cache/epoch"
zf=zipfile.ZipFile(ep+"/rvs_epoch.csv"); print(zf.namelist())
raw=zf.read(zf.namelist()[0]).decode()
lines_=raw.splitlines(); print(len(lines_)); print(lines_[0][:800])
spec=pd.read_csv(io.StringIO(raw),comment='#'); print(spec.shape); print(spec.columns.tolist())
print(spec.iloc[0].to_string()[:1500])

# ── cell 2 · run_5kzbryc4r0met66kwz6nvhb8wh · succeeded ─────────────────────────────────────────────
specs={}
for nm_ in zf.namelist():
    x=pd.read_csv(io.StringIO(zf.read(nm_).decode()),comment='#')
    specs[int(x.transit_id.iloc[0])]=x
ph=pd.read_csv(ep+"/EPOCH_PHOTOMETRY.dat"); ast_=pd.read_csv(ep+"/EPOCH_ASTROMETRY.dat")
tmap=dict(zip(ph.transit_id,ph.g_obs_time))
# astrometry obs_time_tcb: first CCD time in ns since J2010.0 -> days
for tid,tt_ in zip(ast_.transit_id,ast_.obs_time_tcb):
    if tid not in tmap:
        try: tmap[tid]=float(str(tt_).strip('()').split(',')[0])/86400e9
        except: pass
print("spectra",len(specs),"with times",sum(t_ in tmap for t_ in specs))
x=specs[list(specs)[3]]; print(x[['wavelength','flux','flux_error']].dropna().describe().round(3).to_string())
print(x.combined_ccds_used.unique())

# ── cell 3 · run_g3wnn70s4nhjb9ezp665m9saem · succeeded ─────────────────────────────────────────────
c_kms=299792.458
both=[t_ for t_ in ph.transit_id if t_ in set(ast_.transit_id)][:3]
for t_ in both: print("time check", t_, ph.set_index('transit_id').g_obs_time[t_], float(str(ast_.set_index('transit_id').obs_time_tcb[t_]).strip('()').split(',')[0])/86400e9)
lg=np.linspace(np.log(847.0),np.log(869.0),3000); dv=(lg[1]-lg[0])*c_kms
S={}
for tid,x in specs.items():
    x=x.dropna(subset=['flux']); x=x[x.flux_error<0.2]
    if len(x)<500: continue
    fl=np.interp(lg,np.log(x.wavelength.values),x.flux.values)
    # mask Ca triplet strong + keep all; continuum ~1
    S[tid]=1-fl
tids=sorted(S,key=lambda t_:tmap[t_]); M=np.array([S[t_] for t_ in tids])
def ccf_shift(a,b,maxlag=60):
    lags=np.arange(-maxlag,maxlag+1); cc_=np.array([np.sum(a*np.roll(b,l)) for l in lags])
    j=np.argmax(cc_); 
    if 0<j<len(lags)-1:
        y0,y1,y2=cc_[j-1],cc_[j],cc_[j+1]; off=0.5*(y0-y2)/(y0-2*y1+y2)
    else: off=0
    return (lags[j]+off)
tmpl=M.mean(0)
for it in range(3):
    sh=np.array([ccf_shift(tmpl,m) for m in M])  # positive => m shifted to the right (redshift)
    al=np.array([np.roll(m,-int(round(s_))) for m,s_ in zip(M,sh)]); tmpl=al.mean(0)
rv_raw=sh*dv
T_=np.array([tmap[t_] for t_ in tids])  # days since J2010.0 (JD 2455197.5)
ep_rv=pd.DataFrame(dict(transit_id=tids,t=T_,rv_rel=rv_raw))
print("velocity step per pixel", round(dv,2)); print(ep_rv.round(2).to_string())
print("rel RV scatter", round(np.std(rv_raw),2), "range", round(np.ptp(rv_raw),1))

# ── cell 4 · run_5f5qjt5rvanf7apzzrc4ckzzhn · succeeded ─────────────────────────────────────────────
from scipy.optimize import least_squares
rv_row=res_rv=None
Prv=916.9484; e_=0.307088; w_=np.radians(93.01213)
# DR4 periastron: -3.10 d rel. to J2017.5 (BJD 2457936.875) -> days since J2010.0 (2455197.5)
Tp0=2457936.875-3.101781-2455197.5
def kepl_rv(t,P,e,w,Tp,K,g):
    M=2*np.pi*(t-Tp)/P; E=M.copy()
    for _ in range(30): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2))
    return g+K*(np.cos(nu+w)+e*np.cos(w))
tt_=ep_rv.t.values; bad=np.argmin(ep_rv.rv_rel.values)
print("bad visit at day",round(tt_[bad],2),"(",round(2010+tt_[bad]/365.25,2),")")
def fit(rv,ls_loss='linear'):
    p0=[Prv,e_,w_,Tp0,4.0,0.0]
    f_=lambda p: kepl_rv(tt_,*p)-rv
    lo=[700,0,-10,Tp0-400,0,-50]; hi=[1200,0.8,10,Tp0+400,30,50]
    r_=least_squares(f_,p0,bounds=(lo,hi),loss=ls_loss,f_scale=3.0)
    return r_.x
rng=np.random.default_rng(1)
for Ktrue,lab_ in [(3.23,"small dark partner (0.25 Suns)"),(5.43,"Gaia's value")]:
    Ks=[];Ks_rob=[];Ks_clean=[]
    for trial in range(300):
        rv=kepl_rv(tt_,Prv,e_,w_,Tp0,Ktrue,2.77)+rng.normal(0,1.3,len(tt_))
        rv_bad=rv.copy(); rv_bad[bad]+=24.0
        Ks.append(fit(rv_bad)[4]); Ks_clean.append(fit(rv)[4])
    print(f"true K {Ktrue} ({lab_}): fitted K with the bad visit {np.median(Ks):.2f} (16-84%: {np.percentile(Ks,16):.2f}-{np.percentile(Ks,84):.2f}); without it {np.median(Ks_clean):.2f}")
# where in the orbit is the bad visit? predicted RV there
print("Gaia-orbit RV at the bad visit:", round(kepl_rv(np.array([tt_[bad]]),Prv,e_,w_,Tp0,5.4267,2.768)[0],2), " vs Gaia vari max_rv 23.63")

# ── cell 5 · run_8bmv5tfk5fb4640bgsvvg9wh5m · succeeded ─────────────────────────────────────────────
q=f"""SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',285.3360612,50.5971453))*3600 AS sep FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',285.3360612,50.5971453,{30/3600}))"""
rr_=requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q), timeout=150)
nbh=pd.read_csv(io.StringIO(rr_.text)).sort_values('sep'); print(nbh.round(3).to_string())
# residual-frame shifts: scatter without the bad visit
good_=np.arange(len(ep_rv))!=bad; print("per-visit spectrum shift scatter without the bad visit:", round(np.std(ep_rv.rv_rel[good_]),2),"km/s")
ep_rv.to_csv(out+"/rvs_epoch_shifts.csv",index=False)

# ── cell 6 · run_tskyvfn3pbezke3a54q84j1jvr · failed — kept as far as the statement that failed in the chat, since later cells may use what it set before that; a re-run prints its error and goes on ──
try:
    import time as _t
    for attempt in range(4):
        rr_=requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=q), timeout=150)
        if rr_.status_code==200: break
        _t.sleep(10)
    tri=pd.read_csv(io.StringIO(rr_.text)); print(tri.round(4).to_string())
    cs3=SkyCoord(tri.ra.values*u.deg,tri.dec.values*u.deg); i0=int(np.where(tri.source_id==SID)[0][0])
except Exception:
    __import__("builtins").print("cell 6 failed; going on:", __import__("builtins").ascii(__import__("sys").exc_info()[1]))

# ── cell 7 · run_he63wegc6j8r41rvtj3fyy1509 · succeeded ─────────────────────────────────────────────
from astropy.coordinates import SkyCoord
import astropy.units as u
cs3=SkyCoord(tri.ra.values*u.deg,tri.dec.values*u.deg); i0=1; oth=[0,2]
print("sep between the two red entries:", round(cs3[0].separation(cs3[2]).arcsec,3),"arcsec =", round(cs3[0].separation(cs3[2]).arcsec*1000/3.56),"AU")
for k in oth: print(tri.source_id[k],"sep from pick", round(cs3[i0].separation(cs3[k]).arcsec,2),"arcsec =", round(cs3[i0].separation(cs3[k]).arcsec*1000/3.562),"AU; pm diff", round(np.hypot(tri.pmra[k]-tri.pmra[i0],tri.pmdec[k]-tri.pmdec[i0]),2),"mas/yr =",round(4.74*np.hypot(tri.pmra[k]-tri.pmra[i0],tri.pmdec[k]-tri.pmdec[i0])/3.562,2),"km/s")
MGr=tri.phot_g_mean_mag[[0,2]]+5*np.log10(3.562/100); print("red pair M_G",MGr.round(2).tolist())
mjm=mj.sort_values('M_G'); print("mass from M_G:", [round(float(np.interp(m,mjm.M_G,mjm.Msun)),2) for m in MGr], "; Mamajek BP-RP at that M_G:", [round(float(np.interp(m,mjm.M_G,mjm['Bp-Rp'])),2) for m in MGr])
print("escape speed at projected 4.4k AU for 1.8+0.7 Msun:", round(42.1*np.sqrt(2*2.5/4400),2),"km/s")
tri.to_csv(out+"/wide_companions.csv",index=False)

# ── cell 8 · run_2zkv8t9khq9mt4m80sx3xr8jm9 · succeeded ─────────────────────────────────────────────
Pout=np.sqrt(4400**3/(1.34+0.45+1.0)); print("outer period yr", round(Pout,-3))
# Shows: The pick's family: (a) Pan-STARRS colour close-up (58 arcsec) with the F star and the red-dwarf pair 15.7 arcsec away marked; (b) sketch of the four-star system with separations: hidden partner ~2.3 AU, red pair 103 AU apart, ~4,400 AU from the F star (orbit ~170,000 yr).
# Changed: outer orbit label gives the computed period; image notes the saturated centre.
# Methods:
# 1. Image: Pan-STARRS DR1 colour (z, zg, g) via CDS hips2fits, 0.016 deg wide; the bright star's centre is saturated.
# 2. Positions, parallaxes and motions from Gaia DR4 gaia_source; red pair masses from Mamajek's dwarf table by absolute G.
# 3. Inner orbit size from Kepler's law with 1.34 + 0.45 Suns and P 919.7 d (Gaia DR4); outer period from Kepler's law at the projected 4,400 AU with all four masses; sketch not to scale.
fig,(a1,a2)=plt.subplots(1,2,figsize=(12,6),gridspec_kw=dict(width_ratios=[1,1.15]))
a1.imshow(zim); a1.set_axis_off()
a1.add_patch(plt.Circle((x0,y0),40,fill=False,color="#FFD54F",lw=2)); a1.add_patch(plt.Circle((xr,yr),22,fill=False,color="#FF8A80",lw=2))
a1.text(x0+45,y0+60,"pulsing F star\n(+ hidden partner;\ncentre saturated)",color="#FFD54F",fontsize=12)
a1.text(xr-10,yr-40,"red-dwarf pair",color="#FF8A80",fontsize=12,ha="center")
a1.set_title("Close-up: the star has neighbours travelling with it",loc="left"); panel_letter(a1,"a")
a2.set_xlim(0,10); a2.set_ylim(0,10); a2.set_axis_off(); a2.set_title("The family, as Gaia DR4 sees it",loc="left"); panel_letter(a2,"b")
a2.plot(1.6,6.5,'o',ms=34,color="#FFD54F"); a2.text(1.6,8.3,"F star\n1.34 Suns, pulsing",ha="center",fontsize=11)
a2.plot(3.4,6.5,'o',ms=11,color="#90A4AE"); a2.text(3.4,4.3,"hidden partner\n0.45 Suns by speed\n(0.25 by wobble?)",ha="center",fontsize=10)
a2.annotate("",xy=(3.2,6.5),xytext=(2.1,6.5),arrowprops=dict(arrowstyle="<->",lw=1.2)); a2.text(2.65,6.9,"~2.3 AU\n2.5 yr",ha="center",fontsize=10)
a2.plot([7.6,8.9],[6.5,6.5],'o',ms=13,color="#E57373"); a2.text(8.25,8.1,"two red dwarfs\n~0.5 Suns each",ha="center",fontsize=11)
a2.annotate("",xy=(8.75,5.9),xytext=(7.75,5.9),arrowprops=dict(arrowstyle="<->",lw=1)); a2.text(8.25,5.2,"103 AU",ha="center",fontsize=10)
a2.annotate("",xy=(7.2,6.5),xytext=(4.0,6.5),arrowprops=dict(arrowstyle="<->",lw=1.2,ls="--")); a2.text(5.6,6.9,"~4,400 AU\n(~170,000-year orbit)",ha="center",fontsize=10)
a2.text(0.2,1.2,"Same distance (parallax 3.56 vs 3.64 and 3.43 mas) and\nsame motion (within 1.1–1.2 km/s, below the 1.4 km/s\nneeded to escape): very likely one four-star system.\nNot to scale.",fontsize=10,color="#424242")
fig.tight_layout(); fig.savefig("hunt6/7_star_family.png"); check_figure(fig,"hunt6/7_star_family.png",final_width_in=12,min_pt=9); plt.close(fig)

