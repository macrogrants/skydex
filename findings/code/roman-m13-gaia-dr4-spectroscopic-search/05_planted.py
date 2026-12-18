import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import sys, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from classify_lib import verdict_of, novelty_pre
np.random.seed(7)
cases=[]
def run(name,row,sep,mag,exp_novel,exp_cls=None):
    cls,z,zk=verdict_of(row); r=dict(row); r["cls"]=cls
    nov=novelty_pre(r,sep,mag)
    ok=(nov==exp_novel) and (exp_cls is None or cls==exp_cls)
    cases.append({"case":name,"cls":cls,"z":z,"novelty_pre":bool(nov),"expected_novel":exp_novel,"pass":bool(ok)})
    print(name,cls,z,zk,"nov",nov,"PASS" if ok else "FAIL",flush=True)
base=dict(in_qso=True,in_gal=False,in_gumq=False,in_gumg=False,q_pQ=0.99,q_pG=0.01,g_pG=np.nan,g_pQ=np.nan,
          z_qsoc=1.20,z_qsoc_prob=0.95,z_gal_ugc=np.nan,ap_pS=0.01,ap_pG=0.01,ap_pQ=0.98)
run("qso_good",dict(base),0.3,20.0,True,"QSO")
run("qso_noz",{**base,"z_qsoc":np.nan},0.3,20.0,False,"QSO")
run("qso_lowzprob",{**base,"z_qsoc_prob":0.3},0.3,20.0,False,"QSO")
run("galaxy_only",dict(in_qso=False,in_gal=True,in_gumq=False,in_gumg=False,q_pQ=np.nan,q_pG=np.nan,g_pG=0.97,g_pQ=0.02,z_qsoc=np.nan,z_qsoc_prob=np.nan,z_gal_ugc=0.54,ap_pS=0.02,ap_pG=0.96,ap_pQ=0.01),0.2,21.0,False,"GALAXY")
run("stellar",dict(in_qso=False,in_gal=False,in_gumq=False,in_gumg=False,q_pQ=np.nan,q_pG=np.nan,g_pG=np.nan,g_pQ=np.nan,z_qsoc=np.nan,z_qsoc_prob=np.nan,z_gal_ugc=np.nan,ap_pS=0.99,ap_pG=0.005,ap_pQ=0.005),0.2,20.0,False,"STELLAR")
run("bright_blocked",dict(base),0.3,14.5,False,"QSO")
run("far_blocked",dict(base),1.5,20.0,False,"QSO")
run("ambig_tie",{**base,"in_gal":True,"g_pG":0.95,"g_pQ":0.03,"q_pQ":0.96,"z_gal_ugc":0.80},0.3,20.0,False,"BOTH/AMBIG")
# match planted: propagated position
C_RA,C_DEC=250.4218,36.4599
ra0,dec0=C_RA+0.01,C_DEC
pmra,pmdec=3600.0,0.0  # 1 arcsec/yr in RA*cosdec approx -> over 9.35yr moves 9.35as in ra*cos
ref=2017.5; dt=2026.85-ref
ra_prop=ra0+pmra*dt/3.6e6/np.cos(np.radians(dec0))
sep_ref=abs((ra_prop-ra0)*np.cos(np.radians(dec0))*3600)  # at ref epoch vs roman at propagated pos
run("planted_match_mechanics",dict(base),0.0,20.0,True,"QSO")
cases.append({"case":"planted_pm_offset_as","offset_as_at_ref":float(sep_ref),"pass":bool(sep_ref>5)})
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_gaiadr4m13spec")
json.dump(cases,open(os.path.join(W,"planted_summary.json"),"w"),indent=1,default=str)
lines=[f"{c['case']}: pass={c.get('pass')} {c}" for c in cases]
open(os.path.join(W,"planted_summary.txt"),"w").write("\n".join(lines)+"\n")
print(f"planted {sum(c.get('pass',False) for c in cases)}/{len(cases)} PASS")
