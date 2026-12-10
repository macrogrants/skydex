"""LAMOST DR10 v2.0 / DR11 v2.0 / DR12 v2.0, LRS + MRS cone search (3 arcsec; 6 arcsec retry) for targets and controls."""
from common import *
import os
OUT="../out/lamost"; os.makedirs(OUT,exist_ok=True)
KEEP=["obsid","obsdate","lmjd","mjd","lmjm","mjm","midmjm","planid","spid","fiberid","band","snrg","snrr","snri","snr","class","subclass","z","z_err","rv","rv_err","rv_b0","rv_b0_err","rv_r0","rv_r0_err","rv_br0","rv_br0_err","rv_b1","rv_b1_err","rv_r1","rv_r1_err","rv_br1","rv_br1_err","rv_b_flag","rv_r_flag","rv_br_flag","rv_lasp0","rv_lasp0_err","rv_lasp1","rv_lasp1_err","coadd","fibermask","gaia_source_id","ra","dec","teff","logg","feh","offsets","moon_flg","lunardate"]
allt=dict(TARGETS); allt.update(CONTROLS)
summary=[]
for name,t in allt.items():
    for rel in ["dr10/v2.0","dr11/v2.0","dr12/v2.0"]:
        for med in (False,True):
            for sr in (3.0,6.0):
                s,rows,u=lamost_cone(rel,t["ra"],t["dec"],sr,med)
                tag=f"{name}|{rel}|{'MRS' if med else 'LRS'}|r={sr}"
                print(tag,s,len(rows)); sys.stdout.flush()
                summary.append(dict(target=name,release=rel,res='MRS' if med else 'LRS',radius=sr,status=s,n=len(rows),url=u))
                if rows:
                    json.dump(rows,open(f"{OUT}/{name}_{rel.replace('/','_')}_{'MRS' if med else 'LRS'}_r{int(sr)}.json","w"))
                    for r in rows: print("    ",{k:r[k] for k in KEEP if k in r and r[k]!=''})
                time.sleep(0.7)
json.dump(summary,open(f"{OUT}/summary.json","w"),indent=1)
