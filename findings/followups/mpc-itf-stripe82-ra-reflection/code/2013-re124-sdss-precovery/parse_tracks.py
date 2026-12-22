import numpy as np
a=np.fromfile('tracks.bin',dtype=[('id','S7'),('site','S3'),('n','i4'),('row','i4')]+[(k,'f8') for k in 'mjd ra dec vx vy mag span rms'.split()])
a['id']=np.char.strip(a['id'])
np.save('tracks',a)
print(len(a),a['n'].sum(),a[:3],a['mjd'].min(),a['mjd'].max())
