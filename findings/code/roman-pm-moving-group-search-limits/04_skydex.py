import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import subprocess
import pandas as pd

ROOT = "."
OUT = f"{ROOT}/work/muse_movinggroups"
g = pd.read_csv(f"{OUT}/groups_all.csv")
real = g[(g.kind == "real") & (~g.bulk_core)]
pts = [("COSMOS_grp%d_centre" % int(r.cluster), float(r.ra_mean), float(r.dec_mean))
       for r in real.itertuples() if r.field == "COSMOS"]
q = pd.DataFrame(pts, columns=["label", "ra", "dec"])
q.to_csv(f"{OUT}/skydex_query_pts.csv", index=False)
r = subprocess.run([f"{ROOT}/.venv/bin/python", f"{ROOT}/code/skydex/match.py",
                    "--csv", f"{OUT}/skydex_query_pts.csv", "--ra-col", "ra",
                    "--dec-col", "dec", "--id-col", "label", "--radius", "10"],
                   capture_output=True, text=True, cwd=ROOT)
open(f"{OUT}/skydex_matches.txt", "w").write(r.stdout + "\nSTDERR\n" + r.stderr)
print(r.stdout[-3000:])
print("rc", r.returncode)
