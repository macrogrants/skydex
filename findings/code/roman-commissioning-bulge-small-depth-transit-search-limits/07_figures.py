"""Folded-curve PNG per dedup passer + screen-plane figure (depth vs SNR)."""
import os,sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np,pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
here=os.path.dirname(os.path.abspath(__file__)); root=os.path.abspath(os.path.join(here,"..","..")); W=os.path.join(root,"work","muse_bulgetransit")
BAD=(1<<1)|(1<<12)
def get_series(det,sid):
    d=np.load(os.path.join(root,"work","bulge","lc",det+".npz")); F=np.array(d["psf_flux"],dtype="f4")
    bad=~np.isfinite(F)|(F<=0)|((np.asarray(d["psf_flags"])&BAD)!=0)|((np.asarray(d["image_flags"])&1)!=0); F[bad]=np.nan
    med=np.nanmedian(F[sid]); r=F[sid]/med-1
    # common mode from all stars (same as prep)
    medall=np.nanmedian(F,axis=1); rall=F/medall[:,None]-1; rall[~np.isfinite(medall)]=np.nan
    cm=np.nanmedian(rall,axis=0); r=r-cm; r=r-np.nanmedian(r); return np.asarray(d["mjd"],"f8"),r
def main():
    pas=pd.read_csv(os.path.join(W,"results","passers_dedup.csv")) if os.path.exists(os.path.join(W,"results","passers_dedup.csv")) else pd.DataFrame()
    fd=os.path.join(W,"figs"); os.makedirs(fd,exist_ok=True)
    for k,r in (pas.iterrows() if len(pas) else []):
        t,y=get_series(str(r["det"]),int(r["sid"])); P=float(r["bls_period"]); t0=float(r["bls_t0"]); dur=float(r["bls_duration"])
        ph=((t-t0)/P+0.5)%1-0.5; inn=np.abs(ph)<dur/(2*P)
        fig,ax=plt.subplots(figsize=(7,4))
        ax.scatter(ph[~inn],y[~inn],s=18,label="out"); ax.scatter(ph[inn],y[inn],s=30,color="red",label="in-transit")
        bins=np.linspace(-0.5,0.5,21); bc=[]; bm=[]
        for i in range(20):
            s=(ph>=bins[i])&(ph<bins[i+1])&np.isfinite(y)
            if s.sum()>=1: bc.append(0.5*(bins[i]+bins[i+1])); bm.append(np.median(y[s]))
        ax.plot(bc,bm,"k.-",label="binned median")
        ax.axvspan(-dur/(2*P),dur/(2*P),color="red",alpha=0.12); ax.set_xlabel("phase (cycles)"); ax.set_ylabel("fractional residual r")
        ax.set_title(f"{r['det']} sid{int(r['sid'])} P={P:.5f}d dur={dur:.4f}d depth={float(r['depth']):.4f} SNR={float(r['snr']):.1f}"); ax.legend(fontsize=8); fig.tight_layout()
        fig.savefig(os.path.join(fd,f"fold_P{k}.png"),dpi=110); plt.close(fig)
    allr_path=os.path.join(W,"results","all_bls_rows.csv")
    if os.path.exists(allr_path):
        a=pd.read_csv(allr_path); fig,ax=plt.subplots(figsize=(7,4.5))
        for mode,col in [("real","tab:blue"),("scrambled","tab:orange"),("inverted","tab:green")]:
            s=a[a["mode"]==mode]; ax.scatter(s["depth"],s["snr"],s=4,alpha=0.25,label=f"{mode} n={len(s)} pass={int(s['pass_all'].sum()) if 'pass_all' in s else 0}",color=col)
        ax.axhline(8,color="k",lw=1); ax.axvspan(0.005,0.055,color="gray",alpha=0.15); ax.axvline(0.055,color="k",lw=1); ax.axvline(0.005,color="k",lw=1)
        ax.set_xlim(-0.02,0.12); ax.set_ylim(-2,25); ax.set_xlabel("folded depth"); ax.set_ylabel("folded SNR"); ax.legend(fontsize=8); ax.set_title("Bulge small-depth BLS screen: real vs controls (grey=claim band)")
        fig.tight_layout(); fig.savefig(os.path.join(fd,"screen_plane.png"),dpi=110); plt.close(fig)
    # injection efficiency figure if present
    cells=os.path.join(W,"results","injection_cells.csv")
    if os.path.exists(cells):
        c=pd.read_csv(cells); fig,axes=plt.subplots(1,3,figsize=(10,3.2),sharey=True)
        for ax,P in zip(axes,sorted(c.P_inj.unique())):
            s=c[c.P_inj==P]; piv=s.pivot_table(index="depth_inj",columns="dur_inj",values="rec_frac")
            im=ax.imshow(piv.values,aspect="auto",vmin=0,vmax=1); ax.set_xticks(range(len(piv.columns))); ax.set_xticklabels([str(x) for x in piv.columns]); ax.set_yticks(range(len(piv.index))); ax.set_yticklabels([str(x) for x in piv.index]); ax.set_xlabel("duration d"); ax.set_title(f"P={P} d")
            for i in range(piv.shape[0]):
                for j in range(piv.shape[1]):
                    if np.isfinite(piv.values[i,j]): ax.text(j,i,f"{piv.values[i,j]:.2f}",ha="center",va="center",fontsize=8)
        axes[0].set_ylabel("depth"); fig.suptitle("Injection recovery (catalogue-level, period within 3%)"); fig.colorbar(im,ax=axes,fraction=0.02); fig.tight_layout(rect=[0,0,0.95,0.92]); fig.savefig(os.path.join(fd,"efficiency.png"),dpi=110); plt.close(fig)
    print("figures done passers",len(pas))
if __name__=="__main__": main()
