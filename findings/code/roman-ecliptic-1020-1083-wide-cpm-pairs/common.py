import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import numpy as np
AS2RAD=1/206264.80624709636
STRAT_NAMES=["D1","D2","D3","D4","D5"]
# (meta field, cone file suffix, roman sample suffix)
SUBFIELDS=[(f"s1020_p{k:02d}",f"s1020_p{k:02d}",f"s1020_p{k:02d}") for k in range(19)]
SUBFIELDS+= [("1083_orion","1083_orion_irvar","1083_orion"),
             ("1083_303","1083_303stare","1083_303")]
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def sep_arcsec(u1,u2):
    c=np.clip(np.einsum("ij,ij->i",u1,u2),-1,1); return np.arccos(c)/AS2RAD
def angdist_arcsec(ra1,dec1,ra2,dec2):
    u1=unit(np.atleast_1d(ra1),np.atleast_1d(dec1)); u2=unit(np.atleast_1d(ra2),np.atleast_1d(dec2))
    if u1.shape[0]==1 and u2.shape[0]>1: u1=np.repeat(u1,u2.shape[0],axis=0)
    if u2.shape[0]==1 and u1.shape[0]>1: u2=np.repeat(u2,u1.shape[0],axis=0)
    return sep_arcsec(u1,u2)
def bin_stratum(n300, edges):
    # edges: quintile edges incl min/max; interior edges = edges[1:-1]
    interior=np.asarray(edges[1:-1],float)
    return np.clip(np.searchsorted(interior, np.asarray(n300,float), side="left"),0,4).astype(int)
