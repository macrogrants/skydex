"""Job lists for D3: real cross-date pairs of field r141 (8 x 7, amendment D-1), and controls for the pairs that pass.
usage: D3_jobs.py real            -> work/satellite/D/jobs_real.txt
       D3_jobs.py controls        -> work/satellite/D/jobs_controls.txt (20 translations 60-600 arcsec, seed 20261212, + mirror per passing pair)"""
import os, sys, json, glob, numpy as np
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
A = ["048", "054", "055", "056", "057", "061", "S5_004", "S5_020"]; B = ["049", "050", "051", "053", "058", "059", "060"]
path = lambda k: "work/satellite/D/1020_1024_r141_%s_obs.csv" % k if k.startswith("S5") else "work/satellite/D/SH-R1020-%s_obs.csv" % k if not os.path.exists("work/satellite/C/SH-R1020-%s_obs.csv" % k) else "work/satellite/C/SH-R1020-%s_obs.csv" % k
if sys.argv[1] == "real":
    with open("work/satellite/D/jobs_real.txt", "w") as f:
        for a in A:
            for b in B: f.write("%s %s real_%s_%s\n" % (path(a), path(b), a, b))
else:
    rng = np.random.default_rng(20261212)
    with open("work/satellite/D/jobs_controls.txt", "w") as f:
        for a in A:
            for b in B:
                j = json.load(open("work/satellite/D/fits/real_%s_%s.json" % (a, b)))
                if not j["link"]: continue
                for k in range(20):
                    r = rng.uniform(60, 600); t = rng.uniform(0, 2 * np.pi); f.write("%s %s ctl_%s_%s_t%02d --shift %.2f,%.2f\n" % (path(a), path(b), a, b, k, r * np.cos(t), r * np.sin(t)))
                f.write("%s %s ctl_%s_%s_mirror --mirror\n" % (path(a), path(b), a, b))
print(open("work/satellite/D/jobs_%s.txt" % ("real" if sys.argv[1] == "real" else "controls")).read().count("\n"), "jobs")
