import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import subprocess, sys
import pandas as pd, numpy as np
OUT="work/muse_gaiadr41007spec"
lines=[]
try:
    S=pd.read_csv(OUT+"/spec_catalogue.csv",dtype={"source_id":str},low_memory=False)
except Exception as e:
    open(OUT+"/novelty_summary.txt","w").write(f"NOT CHECKED: spec_catalogue.csv unavailable ({e!r}); TAP path failed (see fetch/inventory logs). This is not a null.\n")
    print("no catalogue"); raise SystemExit(0)
def num(c): return pd.to_numeric(S[c],errors="coerce") if c in S else pd.Series(np.nan,index=S.index)
S["n1_qso"]=False
qso_tiles=S.tables.astype(str).str.contains("qso_candidates")
gum_only=(~qso_tiles)&S.tables.astype(str).str.contains("gum_qso")
zz=num("zprob")
cond_tiles=qso_tiles&(num("prob_quasar")>=0.5)&num("z").notna()&((zz>=0.5)|zz.isna())
cond_gum=gum_only&num("z").notna()
S["n1_qso"]=cond_tiles|cond_gum
S["n1_subtype"]=np.where(qso_tiles,"qso_candidates",np.where(gum_only,"gum_qso_only","-"))
S["n2_roman"]=(num("sep_orph_real")<=1.0)&(num("orph_mag")>=15.0)&(num("orph_mag")<=21.5)&(num("sep_rall_real")<=1.0)
# N4 ap_class stellar-dominated (supporting cols if present)
S["n4_pass"]=True; S["apc_star"]=np.nan
if "apc_classprob_dsc_combmod_star" in S:
    st=num("apc_classprob_dsc_combmod_star"); ga=num("apc_classprob_dsc_combmod_galaxy"); qu=num("apc_classprob_dsc_combmod_quasar")
    S["apc_star"]=st
    stellar=(st>0.9)&(ga<0.1)&(qu<0.1)
    S["n4_pass"]=~stellar.fillna(False)
pre=S[S.n1_qso&S.n2_roman&S.n4_pass].copy()
lines.append(f"spec n={len(S)} class_counts={S.dr4_class.value_counts().to_dict()}")
lines.append(f"N1 QSO candidates={int(S.n1_qso.sum())} (tiles {int(cond_tiles.sum())}, gum-only {int(cond_gum.sum())})")
lines.append(f"N1+N2+N4 pre-Skydex={len(pre)}")
lines.append(f"shifted N1+N2 analogue (dec60 orph+rall<=1, same N1 by source): {int((S.n1_qso&(num('sep_orph_shdec')<=1)&(num('sep_rall_shdec')<=1)).sum())}")
lines.append(f"shifted RA60 analogue: {int((S.n1_qso&(num('sep_orph_shra')<=1)&(num('sep_rall_shra')<=1)).sum())}")
S["skydex_minsep"]=np.nan; S["novelty_pass"]=False
if len(pre):
    inp=OUT+"/novelty_skydex_input.csv"
    with open(inp,"w") as f:
        f.write("idx,ra,dec\n")
        for sid,r in pre.iterrows(): f.write(f"{sid},{r.ra_prop},{r.dec_prop}\n")
    outp=OUT+"/novelty_skydex_matches.csv"
    p=subprocess.run([sys.executable,"code/skydex/match.py","--csv",inp,"--id-col","idx","--ra-col","ra","--dec-col","dec","--radius","5","--out",outp],capture_output=True,text=True)
    tail=(p.stderr or "")[-300:]; sout=(p.stdout or "")
    lines.append(f"Skydex match.py rc={p.returncode} stderr_tail={tail!r}")
    lines.append("Skydex stdout tail: "+sout.strip().splitlines()[-1] if sout.strip() else "Skydex stdout empty")
    # match.py writes --out ONLY when matches exist (len(o)>0): a missing file with rc=0 and a 0-match stdout line is a genuine zero-match pass; anything else is NOT CHECKED and grants no pass.
    sky_ok=False; minsep={}
    if os.path.exists(outp):
        try:
            M=pd.read_csv(outp)
            sky_ok=True
            if len(M):
                c0=M.columns[0]
                for q,g in M.groupby(c0): minsep[str(q)]=float(pd.to_numeric(g.sep_arcsec,errors="coerce").min())
        except Exception as e: lines.append(f"Skydex parse failed {e!r} -> NOT CHECKED, no novelty pass")
    elif p.returncode==0 and "0 match(es)" in sout:
        sky_ok=True; lines.append("Skydex zero matches: out file absent by match.py design (writes only if matches); rc=0 + 0-match stdout line = genuine N3 pass for all pre candidates")
    else:
        lines.append("Skydex NOT CHECKED: no out file and no zero-match stdout evidence -> no novelty pass granted")
    if sky_ok:
        for sid in pre.index:
            if str(sid) in minsep: S.loc[sid,"skydex_minsep"]=minsep[str(sid)]
        S.loc[pre.index[~pre.index.astype(str).isin(minsep.keys())],"novelty_pass"]=True
    # (index here is RangeIndex row numbers; csv idx used row label)
    lines.append(f"novelty_pass N1-N4 n={int(S.novelty_pass.sum())}")
    for _,r in S[S.novelty_pass].sort_values("orph_mag").iterrows():
        lines.append(f" NOVEL sid={r.source_id} class={r.dr4_class} subtype={r.n1_subtype} z={r.z} probQ={r.prob_quasar} ra={r.ra_prop:.6f} dec={r.dec_prop:+.6f} orph_mag={r.orph_mag} sep_orph={r.sep_orph_real:.2f} sep_rall={r.sep_rall_real:.2f} skydex_minsep={r.skydex_minsep}")
else:
    lines.append("novelty_pass n=0 (pre-Skydex empty)")
S.to_csv(OUT+"/spec_catalogue_novelty.csv",index=False)
open(OUT+"/novelty_summary.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines)); print("NOVELTY_DONE")
