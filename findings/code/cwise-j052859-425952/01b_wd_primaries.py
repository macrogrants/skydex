# White-dwarf primaries from Gentile Fusillo+ 2021 (VizieR J/MNRAS/508/3877/maincat, CfA mirror)
import numpy as np
from astropy.table import Table
t = Table.read("raw/gf21_100pc.tsv", format="ascii.tab", comment="#", data_start=3)
for c in ["RA_ICRS","DE_ICRS","Plx","e_Plx","pmRA","pmDE","Pwd","Gmag"]:
    t[c]=np.array([float(x) if str(x).strip() else np.nan for x in t[c]])
pm=np.hypot(t["pmRA"],t["pmDE"])
m=(t["Pwd"]>0.75)&(t["Plx"]>10)&(t["Plx"]/t["e_Plx"]>10)&(pm>80)
t=t[m]; print("WD primaries",len(t))
o=Table({"pid":np.array(t["GaiaEDR3"],dtype="int64"),"ra":t["RA_ICRS"],"dec":t["DE_ICRS"],"plx":t["Plx"],"pmra":t["pmRA"],"pmdec":t["pmDE"],"gmag":t["Gmag"],"name":[s.strip() for s in t["WDJname"]]})
o["rad_deg"]=np.minimum(10000.0*o["plx"]/1000.0, 300.0)/3600.0   # 10,000 AU, capped at 5 arcmin
o.write("raw/prim_wd.fits",overwrite=True); print(np.percentile(o["rad_deg"]*3600,[5,50,95]))
