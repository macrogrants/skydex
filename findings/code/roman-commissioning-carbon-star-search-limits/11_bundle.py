import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[v]="1"
W="work/muse_carbonstars"
names=["funnel_carbon.csv","calib_carbon.json","blackbody_locus.csv","injection_recovery.csv","pixel_input_log.txt","pixel_verdicts_carbon.csv","known_matches_carbon.csv","gaia_matches_carbon.csv","latent_carbon.csv","epochs_summary_carbon.csv","skydex_matches_carbon.csv","gaia_log_carbon.txt","known_log_carbon.txt","simbad_probe.log","simbad_shifted_carbon.csv"]
out=[]
for nm in names:
    p=W+"/"+nm
    if os.path.exists(p):
        out.append("### "+nm+"\n"+open(p).read().rstrip()+"\n")
open(W+"/tables_bundle.txt","w").write("\n".join(out))
print("bundle done")
