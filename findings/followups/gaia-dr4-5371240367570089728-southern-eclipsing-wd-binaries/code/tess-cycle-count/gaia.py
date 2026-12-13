"""Compare the post-selection TESS clocks with all Gaia visits from the parent."""
from pathlib import Path
import csv
import numpy as np
source=Path("findings/code/gaia-dr4-5371240367570089728-southern-eclipsing-wd-binaries/gaia_dr4_epochs.csv")
rows=list(csv.DictReader(source.open()))
for key,epoch,p in [('580593',60909.11344790431,.08801143936207288),('592309',60826.91881856152,.35170960401651874)]:
    t,y=np.array([(float(r['mjd_tcb']),float(r['g_mag'])) for r in rows if r['source_id'].startswith(key)]).T
    u=((t-epoch+p/2)%p-p/2)*1440
    print(key,'faint visits G>18.8 (min)',u[y>18.8],'nearest brighter visit (min)',min(abs(u[y<18.8])))
