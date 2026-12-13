"""Fetch the public Fermi GBM localisation maps (HEALPix FITS, glg_healpix_all_bn<id>_v<nn>.fit) for the GBM bursts
of the window from the HEASARC archive tree (heasarc.gsfc.nasa.gov/FTP/fermi/data/gbm/bursts/2026/<id>/quicklook or
current).  Sequential requests, generic client name.  A burst without a map falls back to a Gaussian model later.

Inputs : work/grb/raw/heasarc/fermigbrst_2026.csv
Outputs: work/grb/raw/gbm_maps/<id>.fit, work/grb/raw/gbm_maps/log.csv
Run    : .venv/bin/python code/grb/08_gbm_maps.py
"""
import os, re, sys, time, requests, pandas as pd
O = "the project root/work/grb/raw/gbm_maps"; os.makedirs(O, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "astro-research-script/1.0"; B = "https://heasarc.gsfc.nasa.gov/FTP/fermi/data/gbm/bursts/2026/"
g = pd.read_csv("the project root/work/grb/raw/heasarc/fermigbrst_2026.csv"); g = g[(g.trigger_time > 61266.5) & (g.trigger_time < 61383.0)]   # 2026-08-14.5 .. 2026-12-09
log = []
for tn in sorted(g.trigger_name):
    f = os.path.join(O, tn + ".fit"); got = ""
    if os.path.exists(f) and os.path.getsize(f) > 10000: log.append((tn, "cached", "")); continue
    for sub in ("quicklook/", "current/"):
        try:
            r = S.get(B + tn + "/" + sub, timeout=60)
            names = sorted(set(re.findall(r'href="(glg_healpix_all_%s[^"]*\.fit)"' % tn, r.text)))
            if names:
                d = S.get(B + tn + "/" + sub + names[-1], timeout=120)
                if d.status_code == 200 and len(d.content) > 10000:
                    open(f, "wb").write(d.content); got = sub + names[-1]; break
        except Exception as e:
            got = "error " + repr(e)[:80]
        time.sleep(0.2)
    log.append((tn, "ok" if got and not got.startswith("error") else "none", got)); print(log[-1], flush=True)
pd.DataFrame(log, columns=["trigger", "status", "file"]).to_csv(os.path.join(O, "log.csv"), index=False)
print(pd.DataFrame(log)[1].value_counts())
