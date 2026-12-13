"""Injection cells + strata from inj_*.csv."""
import os,sys,glob
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np,pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.abspath(os.path.join(here,"..","..")); W=os.path.join(root,"work","muse_bulgetransit")
def main():
    fs=sorted(glob.glob(os.path.join(W,"results","inj_*.csv"))); 
    if not fs: print("no injections"); return
    df=pd.concat([pd.read_csv(f) for f in fs],ignore_index=True); df.to_csv(os.path.join(W,"results","injections_all.csv"),index=False)
    cells=df.groupby(["P_inj","depth_inj","dur_inj"]).agg(n=("recovered","size"),rec=("recovered","sum"),pass_any=("stage",lambda s:(s=="pass").sum())).reset_index()
    cells["rec_frac"]=cells["rec"]/cells["n"]; cells["pass_any_frac"]=cells["pass_any"]/cells["n"]
    harm=df[(df["stage"]=="pass")&(df["period_match"]==2.0)].groupby(["P_inj","depth_inj","dur_inj"]).size().rename("harm").reset_index(); cells=cells.merge(harm,on=["P_inj","depth_inj","dur_inj"],how="left").fillna({"harm":0})
    cells.to_csv(os.path.join(W,"results","injection_cells.csv"),index=False)
    df["sigma_bin"]=pd.cut(df["sigma_real"],[-np.inf,0.012,0.020,0.025],labels=["<0.012","0.012-0.020","0.020-0.025"])
    df["mag_bin"]=pd.cut(df["mag"],[-np.inf,17,19,21,np.inf],labels=["<17","17-19","19-21",">21"])
    st=df.groupby(["depth_inj","sigma_bin"],observed=True)["recovered"].agg(["size","sum","mean"]).reset_index(); st.to_csv(os.path.join(W,"results","injection_by_sigma.csv"),index=False)
    stm=df.groupby(["depth_inj","mag_bin"],observed=True)["recovered"].agg(["size","sum","mean"]).reset_index(); stm.to_csv(os.path.join(W,"results","injection_by_mag.csv"),index=False)
    with open(os.path.join(W,"results","injection_summary.txt"),"w") as f:
        f.write(cells.to_string()+"\n\nby sigma:\n"+st.to_string()+"\n\nby mag:\n"+stm.to_string()+"\n")
    print(cells.to_string()); print(st.to_string())
if __name__=="__main__": main()
