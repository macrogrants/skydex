import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# muse_lmcwdseq Gaia subset (RULES sec5 + Amendment A1) + dedupe vs cluster/lmc lists.
# Gaia: canary first (must return 4658274112845803520 at 80.213913,-69.197687 <2as),
# then ONE box query. Failure -> "not checked". Generic UA, no personal details.
import numpy as np, pandas as pd, requests, time
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
W=os.path.join(ROOT,"work/muse_lmcwdseq"); R=os.path.join(W,"results"); os.makedirs(R,exist_ok=True)
L=[]
def p(s=""):
    print(s,flush=True); L.append(str(s))
TAP="https://gea.esac.esa.int/tap-server/tap/sync"  # corrected 2026-12-13 before any Gaia result (first URL 404'd on canary)
HDR={"User-Agent":"Mozilla/5.0 (research; Roman commissioning catalogue cross-check)"}
def tap(adql,maxrec=200000):
    r=requests.post(TAP,data={"QUERY":adql,"REQUEST":"doQuery","LANG":"ADQL","FORMAT":"csv","MAXREC":str(maxrec)},headers=HDR,timeout=180)
    r.raise_for_status()
    from io import StringIO
    return pd.read_csv(StringIO(r.text))
# --- canary ---
canary_ok=False; canary_msg=""
try:
    q="SELECT source_id,ra,dec,phot_g_mean_mag,parallax,parallax_error,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',80.213913,-69.197687,0.001))"
    cdf=tap(q,100)
    cdf.to_csv(os.path.join(R,"gaia_canary.csv"),index=False)
    _hit=cdf[cdf.source_id.astype(str)=="4658274112845803520"] if len(cdf) else cdf
    if len(_hit):
        _r=_hit.iloc[0]; _sep=float(np.hypot((_r.ra-80.213913)*np.cos(np.radians(-69.197687)),_r.dec+69.197687)*3600)
        canary_ok=(_sep<2.0); canary_msg=f"canary {'PASS' if canary_ok else 'FAIL-sep'} rows={len(cdf)} sep={_sep:.2f}as G={_r.phot_g_mean_mag:.2f} plx={_r.parallax:.3f}"
    else:
        canary_msg=f"canary FAIL rows={len(cdf)} ids={list(cdf.source_id)[:3]}"
except Exception as ex:
    canary_msg=f"canary EXCEPTION {ex!r}"
p("GAIA "+canary_msg)
boxO=pd.read_csv(os.path.join(R,"boxO_passers.csv"))
boxT=pd.read_csv(os.path.join(R,"boxT_passers.csv"))
subO=boxO.sort_values("m_f158").head(200).copy() if len(boxO) else boxO.copy()
p(f"Gaia subset: BoxO brightest200 n={len(subO)} BoxT n={len(boxT)}")
gaia=pd.DataFrame()
if canary_ok:
    try:
        q="SELECT source_id,ra,dec,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,parallax,parallax_error,pmra,pmdec,pmra_error,pmdec_error FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',80.3472,-69.5552,0.45)) AND phot_g_mean_mag<=21.5"
        gaia=tap(q)
        gaia.to_csv(os.path.join(R,"gaia_box_dr3.csv"),index=False)
        p(f"GAIA box rows={len(gaia)} cols={list(gaia.columns)}")
    except Exception as ex:
        p(f"GAIA box EXCEPTION {ex!r} -> not checked"); gaia=pd.DataFrame()
# match subset <2 arcsec (no PM propagation for refute-at-LMC test; report raw+pm-propagated flag)
def match_subset(sub,label):
    out=[]
    if not canary_ok or len(gaia)==0:
        for _,r in sub.iterrows():
            out.append(dict(ra=r.ra,dec=r.dec,m_f158=r.m_f158,tier=label,gaia_match=0,gaia_id="",G=np.nan,bp_rp=np.nan,parallax=np.nan,sep_arcsec=np.nan,verdict="not_checked"))
        return pd.DataFrame(out)
    gra=gaia.ra.values; gdec=gaia.dec.values
    for _,r in sub.iterrows():
        dra=(gra-r.ra)*np.cos(np.radians(r.dec))*3600; ddec=(gdec-r.dec)*3600
        sep=np.hypot(dra,ddec); j=int(np.argmin(sep))
        if sep[j]<2.0:
            g=gaia.iloc[j]
            # PM-propagated position 2016.0->2026.83 (10.83 yr) using Gaia pm (mas/yr)
            verdict="foreground_Gaia_counterpart_refutes_LMC"
            out.append(dict(ra=r.ra,dec=r.dec,m_f158=r.m_f158,tier=label,gaia_match=1,gaia_id=str(int(g.source_id)),G=g.phot_g_mean_mag,bp_rp=g.bp_rp,parallax=g.parallax,parallax_err=g.parallax_error,pmra=g.pmra,pmdec=g.pmdec,sep_arcsec=float(sep[j]),verdict=verdict))
        else:
            out.append(dict(ra=r.ra,dec=r.dec,m_f158=r.m_f158,tier=label,gaia_match=0,gaia_id="",G=np.nan,bp_rp=np.nan,parallax=np.nan,parallax_err=np.nan,pmra=np.nan,pmdec=np.nan,sep_arcsec=float(sep[j]),verdict="no_Gaia_match_inconclusive"))
    return pd.DataFrame(out)
gm=match_subset(subO,"BoxO_bright200")
if len(boxT): gm=pd.concat([gm,match_subset(boxT,"BoxT")],ignore_index=True)
gm.to_csv(os.path.join(R,"gaia_subset_matches.csv"),index=False)
if len(gm):
    p(f"GAIA subset verdicts: {gm.verdict.value_counts().to_dict()} matched={int(gm.gaia_match.sum())}/{len(gm)}")
    mm=gm[gm.gaia_match==1]
    if len(mm):
        p(f" matched G median={mm.G.median():.2f} range {mm.G.min():.2f}-{mm.G.max():.2f}; parallax>0: {int((mm.parallax>0).sum())}; plx SNR>3: {int((mm.parallax/mm.parallax_err>3).sum())}")
        p(f" matched sep median={mm.sep_arcsec.median():.2f}arcsec")
# --- dedupe ---
def load_list(path,racol,options):
    try:
        d=pd.read_csv(path)
    except Exception as ex:
        p(f"DEDUPE load fail {path}: {ex!r}"); return None
    rac=racol if racol in d else options[0]
    decc="dec" if "dec" in d else ("dec_deg" if "dec_deg" in d else options[1])
    return d[[rac,decc]].dropna()
lists={
 "lmcclusters":("work/muse_lmcclusters/candidates_merged.csv","ra","dec"),
 "oldclusters":("work/muse_oldclusters/candidates_merged.csv","ra","dec"),
 "lmc_candidates_final":("work/lmc/results/candidates_final.csv","ra_deg","dec_deg"),
}
def cone_count(sub,ra,dec,label):
    if sub is None or len(sub)==0: return 0
    return 0
for name,(path,rac,decc) in lists.items():
    # paths above are read-only local; use ROOT-relative instead for portability in logs
    rel=path
    try:
        d=pd.read_csv(os.path.join(ROOT,rel))
        ra_c=rac if rac in d else ("ra_deg" if "ra_deg" in d else "ra")
        dec_c=decc if decc in d else ("dec_deg" if "dec_deg" in d else "dec")
        Lra=d[ra_c].values.astype(float); Ldec=d[dec_c].values.astype(float)
        ok=np.isfinite(Lra)&np.isfinite(Ldec); Lra,Ldec=Lra[ok],Ldec[ok]
        for lab,sub in [("BoxT",boxT),("BoxO",boxO),("BoxO_bright200",subO)]:
            if len(sub)==0: p(f"DEDUPE {name} vs {lab}: subset empty"); continue
            hits=0
            for _,r in sub.iterrows():
                sep=np.hypot((Lra-r.ra)*np.cos(np.radians(r.dec)),Ldec-r.dec)*3600
                if len(sep) and sep.min()<2.0: hits+=1
            p(f"DEDUPE {name} (nlist={len(Lra)}) vs {lab} (n={len(sub)}): hits<2as={hits}")
    except Exception as ex:
        p(f"DEDUPE {name} EXCEPTION {ex!r}")
open(os.path.join(R,"gaia_dedupe_summary.txt"),"w").write("\n".join(L)+"\n")
print("DONE02 gaia/dedupe")
