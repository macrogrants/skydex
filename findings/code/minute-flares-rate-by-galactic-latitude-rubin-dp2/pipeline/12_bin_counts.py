import numpy as np,pandas as pd,json,sys
R=np.vstack([np.load(f'work/recF{w}.npy') for w in range(4)]); s=pd.read_parquet('work/flares2.parquet'); G=np.arange(16,24.01,.5); B=np.abs(R[:,3]); sb=s.b.abs(); E=np.einsum('w,pwg->pg',(.15,.55,.3),R[:,5:].reshape(-1,3,17)); bins=np.arange(18,23.6,.5)
o=dict(note='Counts of flares and simulated effective exposure. Peak brightness is the g magnitude a 10,000 K blackbody flare would have (AB).',peak_g_grid=G.tolist(),count_bin_edges=bins.tolist(),latitude_bins=[])
for lo,hi in ((0,5),(5,15),(15,30),(30,90)):
    m=(B>lo)&(B<=hi); k=(sb>lo)&(sb<=hi); o['latitude_bins'].append(dict(abs_b=[lo,hi],n=int(k.sum()),counts=np.histogram(s.geq[k],bins)[0].tolist(),effective_deg2_hours=E[m].sum(0).round(2).tolist(),area_deg2=round(float((R[m,4]>0).sum()*41253*(1+np.sin(np.radians(20)))/2/110000),0),monitored_deg2_hours=round(float(R[m,4].sum()),0)))
json.dump(o,open(sys.argv[1]+'/binned.json','w'),indent=1)
