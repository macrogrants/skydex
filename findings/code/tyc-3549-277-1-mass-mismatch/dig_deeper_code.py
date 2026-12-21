#!/usr/bin/env python3
# Claude Science — the python cells of one conversation, exported 2026-12-20 08:20 UTC
# assembled by Claude Science from its record of each cell (the cell's code as read back after it ran) — the code that RAN, nothing re-derived but for ACCOUNT-ID-REMOVED, which stands for an account's folder in a path, and for a cell marked kept, which stands indented inside try/except and ends with the statement that failed; run it top to bottom in one interpreter

# ── cell 1 · run_9c6dpawbd152rfvgkmw8q37xv4 · succeeded ─────────────────────────────────────────────
import os, numpy as np, pandas as pd, pickle
from astropy.timeseries import LombScargle
out=os.environ["CS_WORKDIR"]+"/.cache/lc"
if 'lcs' not in globals():
    z=np.load(out+"/clean.npz"); lcs={k:tuple(z[f"{k}_{n}"] for n in 'tfsc') for k in ["279919473","405683868"]}
t,f,s,c=lcs["279919473"]; y=f-1
# global iterative prewhitening to get frequencies
freqs=[]; res_=y.copy()
for k in range(10):
    ls=LombScargle(t,res_); fr,pw=ls.autopower(minimum_frequency=0.3,maximum_frequency=6,samples_per_peak=50)
    fk=fr[np.argmax(pw)]
    # refine by local fine grid
    g_=np.linspace(fk-2e-4,fk+2e-4,401); pg=LombScargle(t,res_).power(g_); fk=g_[np.argmax(pg)]
    freqs.append(fk)
    X=np.column_stack([np.ones_like(t)]+[fn(2*np.pi*x*t) for x in freqs for fn in (np.sin,np.cos)])
    cc,*_=np.linalg.lstsq(X,y,rcond=None); res_=y-X@cc
amps=[np.hypot(cc[1+2*k],cc[2+2*k])*1e6 for k in range(len(freqs))]
for x,a in zip(freqs,amps): print(f"f {x:.6f} c/d  amp {a:.0f} ppm")
print("residual scatter ppm", round(np.std(res_)*1e6))
# per-sector phases with all freqs fixed
rows=[]
for sec in np.unique(s):
    m=s==sec; tt=t[m]; yy=y[m]
    X=np.column_stack([np.ones_like(tt)]+[fn(2*np.pi*x*tt) for x in freqs for fn in (np.sin,np.cos)])
    cs_,*_=np.linalg.lstsq(X,yy,rcond=None); r_=yy-X@cs_; sig=np.std(r_)
    cov=np.linalg.inv(X.T@X)*sig**2
    for k,x in enumerate(freqs):
        a,b=cs_[1+2*k],cs_[2+2*k]; A=np.hypot(a,b); ph=np.arctan2(b,a)
        # phase error
        va,vb=cov[1+2*k,1+2*k],cov[2+2*k,2+2*k]; eph=np.sqrt((b**2*va+a**2*vb))/A**2
        rows.append(dict(sector=sec,tmid=tt.mean(),k=k,f=x,A=A*1e6,ph=ph,eph=eph))
P_=pd.DataFrame(rows)
# reference phase: global fit phase (cc); time delay tau = -(ph - ph0)/(2 pi f) ; sin(2pi f (t - tau)) -> phase shift
for k,x in enumerate(freqs):
    a0,b0=cc[1+2*k],cc[2+2*k]; ph0=np.arctan2(b0,a0)
    sel=P_.k==k; dph=np.angle(np.exp(1j*(P_.loc[sel,'ph']-ph0)))
    P_.loc[sel,'tau_s']=dph/(2*np.pi*x)*86400  # model sin(2pi f t)*a + cos*b ; delay shifts phase by -2pi f tau... sign checked below
    P_.loc[sel,'etau_s']=P_.loc[sel,'eph']/(2*np.pi*x)*86400
P_.to_csv(out+"/phase_table.csv",index=False)
for k in range(4):
    q=P_[P_.k==k]; print(f"mode {k} f={freqs[k]:.4f}: tau(s) per sector", list(zip(q.sector, q.tau_s.round(0), q.etau_s.round(0))))

# ── cell 2 · run_hrysgs9maptssybqc27v8nanps · succeeded ─────────────────────────────────────────────
from scipy.optimize import brentq
P_['tau_s']=-P_['tau_s']  # delayed signal -> phase decreases; fix sign
use=[1,5,9]
print([round(freqs[k],4) for k in use])
Prv=916.9484; e_=0.307088; w_=np.radians(93.01213); inc=np.radians(129.4543); K_=5.4267
a1sini_s=K_*Prv*86400*np.sqrt(1-e_**2)/(2*np.pi)/299792.458  # light seconds
print("RV-predicted a1 sin i:", round(a1sini_s,1),"light-seconds =", round(a1sini_s*299792.458/1.496e8,3),"AU")
def zshape(tb,Tp):
    M=2*np.pi*(tb-Tp)/Prv; E=np.array([brentq(lambda E_:E_-e_*np.sin(E_)-m,-10,20) for m in np.mod(M,2*np.pi)])
    nu=2*np.arctan2(np.sqrt(1+e_)*np.sin(E/2),np.sqrt(1-e_)*np.cos(E/2))
    return (1-e_**2)/(1+e_*np.cos(nu))*np.sin(nu+w_)
D=P_[P_.k.isin(use)].copy()
for tag,ref in [("J2017.5",936.875),("J2016.0",389.5)]:
    Tp=ref-3.101781
    zz=zshape(D.tmid.values,Tp)
    # design: per-mode offset, common linear trend per mode (freq error), common amplitude
    cols_=[]
    for k in use:
        cols_.append((D.k==k).astype(float).values); cols_.append(((D.k==k)*(D.tmid-1500)/1000).values)
    X=np.column_stack(cols_+[zz*a1sini_s]); W=1/D.etau_s.values
    sol,*_=np.linalg.lstsq(X*W[:,None],D.tau_s.values*W,rcond=None)
    cov=np.linalg.inv((X*W[:,None]).T@(X*W[:,None])); r=(D.tau_s.values-X@sol)*W; chi2=np.sum(r**2); dof=len(r)-X.shape[1]
    sc=np.sqrt(max(chi2/dof,1))
    print(f"{tag}: orbit scale S = {sol[-1]:.2f} ± {np.sqrt(cov[-1,-1])*sc:.2f} (S=1 RV-size orbit, S=0.60 photocentre-size, S=0 no orbit); chi2/dof {chi2:.1f}/{dof}")
    # null model chi2
    X0=X[:,:-1]; s0,*_=np.linalg.lstsq(X0*W[:,None],D.tau_s.values*W,rcond=None); print("    chi2 without orbit", round(np.sum(((D.tau_s.values-X0@s0)*W)**2),1))
D.to_csv(out+"/delays_used.csv",index=False)
print(D[['sector','k','tau_s','etau_s','A']].round(1).to_string())

# ── cell 3 · run_yts7vp44r0cdgv83s360c9csf7 · succeeded ─────────────────────────────────────────────
D2=P_[P_.k.isin([1,9])].copy()
for tag,ref in [("J2017.5",936.875),("J2016.0",389.5)]:
    zz=zshape(D2.tmid.values,ref-3.101781)
    X=np.column_stack([(D2.k==k).astype(float).values for k in (1,9)]+[((D2.k==k)*(D2.tmid-1500)/1000).values for k in (1,9)]+[zz*a1sini_s]); W=1/D2.etau_s.values
    sol,*_=np.linalg.lstsq(X*W[:,None],D2.tau_s.values*W,rcond=None); cov=np.linalg.inv((X*W[:,None]).T@(X*W[:,None]))
    chi2=np.sum(((D2.tau_s.values-X@sol)*W)**2); dof=len(D2)-X.shape[1]; sc=np.sqrt(max(chi2/dof,1))
    print(f"{tag}: S={sol[-1]:.2f} ± {np.sqrt(cov[-1,-1])*sc:.2f}; chi2/dof {chi2:.1f}/{dof}")
q=D2[D2.k==1]; print("2.457 c/d mode delays: std", round(q.tau_s.std()), "s; median error", round(q.etau_s.median()), "s; expected orbit swing ±", round(a1sini_s), "s")
D2.to_csv(out+"/delays_clean.csv",index=False)

# ── cell 4 · run_c40sss0b422w35jxn6z89qpjd4 · succeeded ─────────────────────────────────────────────
import time as _t
print(r.text[3000:5000])
SID=2133676466313603968
got={}
for tb in ['all_source_rvs','ap_rvs_epoch','ap_rvs','ap_hot','ap_class','ap_xp','nss_multiplicity','rv_combined_orbital_solutions','nss_two_body_orbit_supp','nss_masses_supp','vari_compact_companion','rv_constrained_multiple_systems','rv_constrained_single_systems','gaia_source_environment','optical_pair','nss_non_linear_spectro','vari_classifier_feature']:
    t0=_t.time()
    try:
        rr_=requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=f"SELECT * FROM gaiadr4.{tb} WHERE source_id = {SID}"), timeout=150)
        if rr_.status_code!=200 or rr_.text.lstrip().startswith('<'): print(tb,'HTTP',rr_.status_code, rr_.text[:150].replace('\n',' ')); continue
        x=pd.read_csv(io.StringIO(rr_.text)); got[tb]=x; print(tb, len(x), f"{_t.time()-t0:.0f}s")
    except Exception as e: print(tb,'ERR',str(e)[:120])
pickle.dump(got,open(out+"/dr4_extra.pkl","wb"))

# ── cell 5 · run_nfyq1kcv5ydfdd63rmwn33hzt2 · succeeded ─────────────────────────────────────────────
pd.set_option('display.width',250); pd.set_option('display.max_colwidth',60)
for tb in ['ap_rvs','ap_class','ap_xp']:
    x=got[tb]; xx=x.T; xx=xx[xx[0].notna()]; print("==",tb); print(xx.to_string()[:2500])
for tb in ['nss_orbital_alternative_validation_criteria_k1_a0','nss_orbital_alternative_validation_criteria_k2_a0','nss_orbital_alternative_validation_criteria_k1_a23','vari_rad_vel_statistics','all_source_rvs']:
    rr_=requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery",LANG="ADQL",FORMAT="csv",QUERY=f"SELECT * FROM gaiadr4.{tb} WHERE source_id = {SID}"), timeout=150)
    print("==",tb,rr_.status_code)
    if rr_.status_code==200 and not rr_.text.lstrip().startswith('<'):
        x=pd.read_csv(io.StringIO(rr_.text)); got[tb]=x
        print(len(x)); 
        if len(x): print(x.T.to_string()[:3000] if len(x)<4 else x.head(40).to_string()[:4000])
pickle.dump(got,open(out+"/dr4_extra.pkl","wb"))

# ── cell 6 · run_2xrbm1dcs6e5mve8hqzesdvdmm · succeeded ─────────────────────────────────────────────
txt=open(os.environ["CS_WORKDIR"]+"/.cache/mamajek.txt").read().splitlines()
hdr=[l for l in txt if l.startswith('#SpT')][0].split()
rows=[l.split() for l in txt if not l.startswith('#') and len(l.split())==len(hdr) and l.split()[0][-1]=='V']
mj=pd.DataFrame(rows,columns=hdr)
for c_ in ['Teff','Msun','M_G','Bp-Rp','G-V','V-Ks','M_Ks','M_J','J-H','H-Ks','Mv','B-V']: mj[c_]=pd.to_numeric(mj[c_],errors='coerce')
mj=mj[mj['Bp-Rp'].notna()&mj['V-Ks'].notna()&mj['G-V'].notna()].sort_values('Teff')
mj['G-Ks']=mj['G-V']+mj['V-Ks']
# observed, dereddened with DR4 GSP-Phot extinctions (A_G .0325, A_BP .039, A_RP .0227, A_Ks ~0.004)
obs_bprp=0.4566-(0.039-0.0227); obs_gk=(10.1819-0.0325)-(9.394-0.004)
print("observed (dereddened) BP-RP",round(obs_bprp,3)," G-Ks",round(obs_gk,3),"+-0.03")
exp_gk=np.interp(obs_bprp,mj['Bp-Rp'],mj['G-Ks']); print("single normal star with that BP-RP would have G-Ks", round(exp_gk,3))
def mags(row): return dict(G=row['M_G'],BP=None)
# flux combination using G, Bp-Rp and G-Ks; approximate BP/RP from G and Bp-Rp via BP-G≈? use colour combine in G,Ks and Bp-Rp via BP,RP mags: need BP-G. Mamajek lacks; approximate BP=G+0.5*(BpRp)+0.1*... use Riello relation G-RP ~ approx
def bp_rp_parts(G,bprp):
    # G-RP from Gaia DR3 dwarf locus (fit): G-RP ≈ 0.04 + 0.51*bprp - 0.03*bprp^2 (adequate here)
    grp=0.04+0.51*bprp-0.03*bprp**2; RP=G-grp; BP=RP+bprp; return BP,RP
def combine(comps):
    F={}
    for G,bprp,gk in comps:
        BP,RP=bp_rp_parts(G,bprp); K=G-gk
        for band,m in (('G',G),('BP',BP),('RP',RP),('K',K)): F[band]=F.get(band,0)+10**(-0.4*m)
    M={b:-2.5*np.log10(v) for b,v in F.items()}; return M['BP']-M['RP'], M['G']-M['K'], M['G']
MGsys=10.1819-0.0325+5*np.log10(3.562377/100)
print("system M_G",round(MGsys,2))
# scenario A: primary + MS companion giving 11.5% G light -> companion M_G = MGsys - 2.5log10(0.115)
for share in (0.0,0.115,0.2,0.33):
    if share==0: continue
    MG2=MGsys-2.5*np.log10(share); MG1=MGsys-2.5*np.log10(1-share)
    comp=mj.iloc[np.argmin(abs(mj.M_G-MG2))]
    # choose primary colour so that combined BP-RP matches observed
    best=None
    for bp1 in np.linspace(0.2,0.6,401):
        gk1=np.interp(bp1,mj['Bp-Rp'],mj['G-Ks'])
        c_bprp,c_gk,_=combine([(MG1,bp1,gk1),(MG2,comp['Bp-Rp'],comp['G-Ks'])])
        if best is None or abs(c_bprp-obs_bprp)<best[0]: best=(abs(c_bprp-obs_bprp),bp1,c_gk)
    print(f"normal companion with {share*100:.1f}% of G light ({comp['#SpT']}, {comp.Msun} Msun): predicted G-Ks {best[2]:.3f} (obs {obs_gk:.3f}); primary BP-RP {best[1]:.3f}")
# scenario B: hot subdwarf (sdB ~ Teff 28000: BP-RP ~ -0.45, G-Ks ~ -1.0) with 11.5% of G light
for share in (0.05,0.115):
    MG2=MGsys-2.5*np.log10(share); MG1=MGsys-2.5*np.log10(1-share); best=None
    for bp1 in np.linspace(0.2,0.8,601):
        gk1=np.interp(bp1,mj['Bp-Rp'],mj['G-Ks']); c_bprp,c_gk,_=combine([(MG1,bp1,gk1),(MG2,-0.45,-1.0)])
        if best is None or abs(c_bprp-obs_bprp)<best[0]: best=(abs(c_bprp-obs_bprp),bp1,c_gk)
    print(f"hot subdwarf with {share*100:.1f}% of G light (M_G {MG2:.2f}): predicted G-Ks {best[2]:.3f}; primary BP-RP {best[1]:.3f}")

# ── cell 7 · run_ygkwvvxmmkmp6nsfpe1qq2bcz1 · succeeded ─────────────────────────────────────────────
mjb=mj.sort_values('Bp-Rp'); xb=mjb['Bp-Rp'].values; gkb=mjb['G-Ks'].values
gk_of=lambda b: np.interp(b,xb,gkb)
print(mjb[(mjb['Bp-Rp']>0.3)&(mjb['Bp-Rp']<0.6)][['#SpT','Teff','Bp-Rp','G-V','V-Ks','G-Ks','Msun']].to_string() if False else mjb[(mjb['Bp-Rp']>0.3)&(mjb['Bp-Rp']<0.6)].iloc[:,[0,1,hdr.index('Bp-Rp')]].assign(GK=mjb['G-Ks']).to_string())
exp_gk=gk_of(obs_bprp); print("single normal star with BP-RP",round(obs_bprp,3),"-> G-Ks",round(exp_gk,3),"; observed",round(obs_gk,3))
out_rows=[]
for share in (0.115,0.2,0.33):
    MG2=MGsys-2.5*np.log10(share); MG1=MGsys-2.5*np.log10(1-share)
    comp=mj.iloc[np.argmin(abs(mj.M_G-MG2))]; best=None
    for bp1 in np.linspace(0.1,0.7,601):
        c_bprp,c_gk,_=combine([(MG1,bp1,gk_of(bp1)),(MG2,comp['Bp-Rp'],comp['G-Ks'])])
        if best is None or abs(c_bprp-obs_bprp)<best[0]: best=(abs(c_bprp-obs_bprp),bp1,c_gk)
    print(f"normal companion {share*100:.1f}% of G light ({comp.iloc[0]}, {comp.Msun} Msun): G-Ks {best[2]:.3f}"); out_rows.append(("normal star",share,best[2]))
for share in (0.05,0.115):
    MG2=MGsys-2.5*np.log10(share); MG1=MGsys-2.5*np.log10(1-share); best=None
    for bp1 in np.linspace(0.1,0.9,801):
        c_bprp,c_gk,_=combine([(MG1,bp1,gk_of(bp1)),(MG2,-0.45,-1.0)])
        if best is None or abs(c_bprp-obs_bprp)<best[0]: best=(abs(c_bprp-obs_bprp),bp1,c_gk)
    print(f"hot subdwarf {share*100:.1f}% of G light: G-Ks {best[2]:.3f}; primary BP-RP {best[1]:.3f}"); out_rows.append(("hot subdwarf",share,best[2]))
pd.DataFrame(out_rows,columns=['partner','light_share','pred_G_Ks']).assign(obs=obs_gk,single=exp_gk).to_csv(out+"/colour_test.csv",index=False)

# ── cell 8 · run_synfaxbfdhe1mmz8np4fdajv7w · succeeded ─────────────────────────────────────────────
D2=D2.reset_index(drop=True)
S_=pd.DataFrame([dict(sector=sec,t=g_.tmid.mean(),tau=np.average(g_['corr'].values,weights=g_['w'].values),e=1/np.sqrt(g_['w'].sum())) for sec,g_ in D2.groupby('sector')])
print(S_.round(1).to_string())
tg=np.linspace(D2.tmid.min()-30,D2.tmid.max()+30,600); zg=zshape(tg,Tp)
to_year=lambda bt: 2014+(bt+2457000-2456658.5)/365.25
# Shows: (a) Pulse arrival delays per TESS sector (s) vs year, with Gaia-orbit curves for the speed-sized orbit (±217 s), the light-centre-sized orbit (×0.6) and no orbit; best fit 0.61±0.35 of speed size. (b) Star's G−Ks colour: observed 0.759 vs single F1 star 0.760 and with a bright partner 0.80–0.84.
# Methods:
# 1. TESS-SPOC FFI PDCSAP light curves, 11 sectors; 10 pulsation frequencies fitted to all data, then each sector's phase of the cleanest rhythm (2.457/day) and its harmonic (4.914/day) refitted with frequencies fixed.
# 2. Phase shifts turned into arrival delays; per-rhythm offset and linear drift removed; sector values are weighted means of the two rhythms (bars 1 sigma).
# 3. Curves: light-travel delay from the Gaia DR4 RV orbit (P 916.9 d, e 0.307, omega 93 deg, periastron 3.1 d before J2017.5), scaled 1.0, 0.6 and 0.
# 4. (b) Colour from Gaia DR4 G and 2MASS Ks, dereddened with DR4 GSP-Phot extinction; predictions from Mamajek's dwarf colour table, mixing fluxes so the combined BP-RP matches.
fig,(a1,a2)=plt.subplots(1,2,figsize=(12,5.2),gridspec_kw=dict(width_ratios=[2.1,1]))
a1.plot(to_year(tg),a1sini_s*zg,color="#E64A19",lw=2,label="speed-sized orbit (RV)")
a1.plot(to_year(tg),0.6*a1sini_s*zg,color="#5E35B1",lw=2,ls="--",label="light-centre-sized orbit")
a1.axhline(0,color="#9E9E9E",lw=1,ls=":",label="no orbit")
a1.errorbar(to_year(S_.t),S_.tau,yerr=S_.e,fmt='o',color="black",ms=6,capsize=3,label="TESS sectors")
a1.set_xlabel("Year"); a1.set_ylabel("Pulses late (+) / early (−), seconds")
a1.set_title("Pulse timing: an orbit fits a bit better than none, but it's noisy"); a1.legend(loc="lower left",ncol=2,fontsize=10); panel_letter(a1,"a"); a1.margins(0.04)
lbl=["Measured","Single star","+ normal\npartner","+ hot\nsubdwarf"]
a2.errorbar([0],[obs_gk],yerr=[0.03],fmt='o',color="black",ms=8,capsize=4)
a2.plot([1],[exp_gk],'s',color="#00897B",ms=9)
a2.plot([2,2,2],[0.840,0.841,0.802],'^',color="#E64A19",ms=9)
a2.plot([3,3],[0.796,0.820],'D',color="#1E88E5",ms=8)
a2.axhspan(obs_gk-0.03,obs_gk+0.03,color="#9E9E9E",alpha=0.2)
a2.set_xticks(range(4)); a2.set_xticklabels(lbl,fontsize=10); a2.set_ylabel("Colour G − Ks (mag), redder ↑")
a2.set_title("Colours look like one star"); panel_letter(a2,"b"); a2.set_xlim(-0.5,3.5); a2.set_ylim(0.7,0.88)
fig.tight_layout(); fig.savefig("hunt6/6_pulse_timing_and_colour.png"); check_figure(fig,"hunt6/6_pulse_timing_and_colour.png",final_width_in=12,min_pt=9); plt.close(fig)

# ── cell 9 · run_0dngrpwxske2yt09nby4ceyws6 · succeeded ─────────────────────────────────────────────
# Shows: (a) Pulse arrival delays per TESS sector (s) vs year, with Gaia-orbit curves for the speed-sized orbit (±217 s), the light-centre-sized orbit (×0.6) and no orbit; best fit 0.61±0.35 of speed size. (b) Star's G−Ks colour: observed 0.759 vs single F1 star 0.760 and with a bright partner 0.80–0.84.
# Changed: legend moved below the curves (y range extended).
# Methods:
# 1. TESS-SPOC FFI PDCSAP light curves, 11 sectors; 10 pulsation frequencies fitted to all data, then each sector's phase of the cleanest rhythm (2.457/day) and its harmonic (4.914/day) refitted with frequencies fixed.
# 2. Phase shifts turned into arrival delays; per-rhythm offset and linear drift removed; sector values are weighted means of the two rhythms (bars 1 sigma).
# 3. Curves: light-travel delay from the Gaia DR4 RV orbit (P 916.9 d, e 0.307, omega 93 deg, periastron 3.1 d before J2017.5), scaled 1.0, 0.6 and 0.
# 4. (b) Colour from Gaia DR4 G and 2MASS Ks, dereddened with DR4 GSP-Phot extinction; predictions from Mamajek's dwarf colour table, mixing fluxes so the combined BP-RP matches.
fig,(a1,a2)=plt.subplots(1,2,figsize=(12,5.4),gridspec_kw=dict(width_ratios=[2.1,1]))
a1.plot(to_year(tg),a1sini_s*zg,color="#E64A19",lw=2,label="speed-sized orbit (RV)")
a1.plot(to_year(tg),0.6*a1sini_s*zg,color="#5E35B1",lw=2,ls="--",label="light-centre-sized orbit")
a1.axhline(0,color="#9E9E9E",lw=1,ls=":",label="no orbit")
a1.errorbar(to_year(S_.t),S_.tau,yerr=S_.e,fmt='o',color="black",ms=6,capsize=3,label="TESS sectors")
a1.set_ylim(-620,460)
a1.set_xlabel("Year"); a1.set_ylabel("Pulses late (+) / early (−), seconds")
a1.set_title("Pulse timing: an orbit fits a bit better than none, but it's noisy"); a1.legend(loc="lower center",ncol=2,fontsize=10); panel_letter(a1,"a")
a2.errorbar([0],[obs_gk],yerr=[0.03],fmt='o',color="black",ms=8,capsize=4)
a2.plot([1],[exp_gk],'s',color="#00897B",ms=9); a2.plot([2,2,2],[0.840,0.841,0.802],'^',color="#E64A19",ms=9); a2.plot([3,3],[0.796,0.820],'D',color="#1E88E5",ms=8)
a2.axhspan(obs_gk-0.03,obs_gk+0.03,color="#9E9E9E",alpha=0.2)
a2.set_xticks(range(4)); a2.set_xticklabels(["Measured","Single star","+ normal\npartner","+ hot\nsubdwarf"],fontsize=10); a2.set_ylabel("Colour G − Ks (mag), redder ↑")
a2.set_title("Colours look like one star"); panel_letter(a2,"b"); a2.set_xlim(-0.5,3.5); a2.set_ylim(0.7,0.88)
fig.tight_layout(); fig.savefig("hunt6/6_pulse_timing_and_colour.png"); check_figure(fig,"hunt6/6_pulse_timing_and_colour.png",final_width_in=12,min_pt=9); plt.close(fig)

