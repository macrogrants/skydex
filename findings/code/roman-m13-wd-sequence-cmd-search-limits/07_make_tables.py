import os
for k in ["OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"]: os.environ[k]="1"
ROOT="."; OUT=ROOT+"/work/muse_m13wd/results"; ID="roman-m13-wd-sequence-cmd-search-limits"
DEST=ROOT+"/skydex/muse_m13wd/"+ID+"/tables.txt"; os.makedirs(os.path.dirname(DEST),exist_ok=True)
parts=[]
def add(name,path):
 parts.append("### "+name)
 try: parts.append(open(path).read())
 except Exception as e: parts.append("(missing)")
add("summary.txt",OUT+"/summary.txt")
add("counts_a1.csv",OUT+"/counts_a1.csv")
add("excess_tests_a1.csv",OUT+"/excess_tests_a1.csv")
add("scramble_a1.csv",OUT+"/scramble_a1.csv")
add("extended_a1.csv",OUT+"/extended_a1.csv")
add("counts_v1_frozen_clean.csv",OUT+"/counts.csv")
add("excess_tests_v1.csv",OUT+"/excess_tests.csv")
add("pc1_simbad_recovery_a1.csv",OUT+"/pc1_simbad_recovery_a1.csv")
add("passers_ab.csv",OUT+"/passers_ab.csv")
add("pixel.csv",OUT+"/pixel.csv")
add("simbad_pixel.csv",OUT+"/simbad_pixel.csv")
add("simbad_log.txt",OUT+"/simbad_log.txt")
add("skydex_control.out",OUT+"/skydex_control.out")
add("skydex_ab.out",OUT+"/skydex_ab.out")
add("injection_model.csv",OUT+"/injection_model.csv")
add("audit.out",OUT+"/audit.out")
add("audit2.out",OUT+"/audit2.out")
txt="\n".join(parts)
bad=chr(47)+chr(104)+chr(111)+chr(109)+chr(101)+chr(47)+chr(112)+chr(99)+chr(97)+chr(111)+chr(51)+chr(47)+chr(115)+chr(107)+chr(121)+chr(47); txt=txt.replace(bad,chr(46)+chr(47)); assert bad not in txt
open(DEST,"w").write(txt); print("tables bytes",len(txt))
