"""Keplerian RV predictions from the parents' Gaia DR4 orbits (no refitting of orbital elements).
Times: t_rel = TCB days relative to J2017.5 (JD 2457936.875 = J2010.0 + 2739.375 d).  MJD -> t_rel = MJD + 2400000.5 - 2457936.875.
(TCB-UTC ~ 69 s is ignored: < 0.001 d against periods of 900-2500 d.)"""
import numpy as np
JD_REF=2457936.875; J2010_TO_REF=2739.375
AU_KM=1.495978707e8; DAY=86400.0
def kepler_E(M,e):
    E=np.array(M,dtype=float,copy=True)
    for _ in range(80): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def rv_shape(t_rel,P,e,omega_deg,Tp):
    """cos(nu+omega)+e cos(omega)"""
    t_rel=np.atleast_1d(np.asarray(t_rel,float))
    M=np.mod(2*np.pi*(t_rel-Tp)/P,2*np.pi); E=kepler_E(M,e)
    nu=2*np.arctan2(np.sqrt(1+e)*np.sin(E/2),np.sqrt(1-e)*np.cos(E/2)); w=np.radians(omega_deg)
    return np.cos(nu+w)+e*np.cos(w)
def K_from_astrometry(a0_mas,plx_mas,P_d,e,inc_deg):
    """K1 [km/s] if the photocentre orbit is the primary's orbit (dark companion)."""
    a1_km=a0_mas/plx_mas*AU_KM
    return 2*np.pi*a1_km*abs(np.sin(np.radians(inc_deg)))/(P_d*DAY*np.sqrt(1-e*e))
def mjd_to_trel(mjd): return np.asarray(mjd,float)+2400000.5-JD_REF

ORBITS={
 # Gaia DR4 nss_two_body_orbit AstroSpectroSB1 (as quoted by the parent)
 "hd-241325": dict(P=942.6868976517865,eP=0.77133375,e=0.10439818698140439,ee=0.0033740608,omega=154.3132982765575,eomega=2.5260494,
                   Tp=309.1810946876923,eTp=7.159218,K=21.807351874079025,eK=0.42445588,gamma=6.559488105239385,egamma=0.07274957,sign_known=True),
 # Gaia DR4 nss_two_body_orbit Orbital; K1 from a0, parallax, i (dark companion); gamma and node sign from the parent's fit to 32 Gaia RVs
 "tyc-5538-1204-1": dict(P=2533.9040044823796,eP=62.332085,e=0.4890312273332786,ee=0.01905487,omega=164.23131239190099,eomega=1.0528756,
                   Tp=62.740145534051216,eTp=4.1102924,a0=4.961929073384067,ea0=0.08574305,plx=1.734579426266454,eplx=0.009011574,inc=74.31304366019732,einc=0.21384828,
                   gamma=11.70,sign_known=True),
 # Gaia DR4 nss_two_body_orbit Orbital (astrometry only: RV sign ambiguous, gamma unknown)
 "gaia-bh-4041396": dict(P=1576.14874204524,eP=108.06067,e=0.5658719517121898,ee=0.0671088,omega=79.59680355482888,eomega=8.953893,
                   Tp=377.0632565535723,eTp=33.983856,a0=0.8669401143008354,ea0=0.06304559,plx=0.22166647401125428,eplx=0.025356678,inc=122.40700968053558,einc=4.7812977,sign_known=False),
 "gaia-dr4-5805568321200905728": dict(P=1224.0115037699395,eP=13.925765,e=0.711388649770631,ee=0.026692033,omega=116.14266779204176,eomega=1.7586278,
                   Tp=-8.97197230852014,eTp=4.404675,a0=1.7204175841021945,ea0=0.07001105,plx=0.8203979110899173,eplx=0.015540384,inc=71.90605811587275,einc=0.8325234,sign_known=False),
}
def K_of(o):
    return o["K"] if "K" in o else K_from_astrometry(o["a0"],o["plx"],o["P"],o["e"],o["inc"])
def predict(name,t_rel,sign=+1,gamma=None):
    o=ORBITS[name]; g=o.get("gamma",0.0) if gamma is None else gamma
    return g+sign*K_of(o)*rv_shape(t_rel,o["P"],o["e"],o["omega"],o["Tp"])
def predict_mc(name,t_rel,n=4000,sign=+1,gamma=None,seed=1):
    """Propagate the quoted 1-sigma element errors (independent Gaussians; correlations ignored -> conservative) to the predicted RV."""
    o=ORBITS[name]; rng=np.random.default_rng(seed); t_rel=np.atleast_1d(np.asarray(t_rel,float)); out=np.empty((n,len(t_rel)))
    for k in range(n):
        P=o["P"]+rng.normal()*o["eP"]; e=float(np.clip(o["e"]+rng.normal()*o["ee"],0,0.98)); om=o["omega"]+rng.normal()*o["eomega"]; Tp=o["Tp"]+rng.normal()*o["eTp"]
        if "K" in o: K=o["K"]+rng.normal()*o["eK"]
        else: K=K_from_astrometry(o["a0"]+rng.normal()*o["ea0"],o["plx"]+rng.normal()*o["eplx"],P,e,o["inc"]+rng.normal()*o["einc"])
        g=(o.get("gamma",0.0)+rng.normal()*o.get("egamma",0.0)) if gamma is None else gamma
        out[k]=g+sign*K*rv_shape(t_rel,P,e,om,Tp)
    return np.median(out,0),np.percentile(out,16,0),np.percentile(out,84,0)

# Location of the parents' published code/tables (findings/code/) from either the working layout or the repo layout.
import os as _os
REPO_CODE=next((p for p in ("../../../repo/findings/code/","../../../../../code/","../../../../../../findings/code/") if _os.path.isdir(p)),"../../../repo/findings/code/")
