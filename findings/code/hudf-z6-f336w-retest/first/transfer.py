"""mean number of rows a source's charge is moved to the amplifier (out/transfer.npz: rows on a 20-grid-pixel net), over the exposures used.  Chip 2 (first extension) is read towards row 0, chip 1 towards its last row."""
import sys; sys.argv=['x','none']; exec(open('code/native.py').read().split("if __name__=='__main__':")[0]); import json
O={e:o for e,o in json.load(open(W+'/align.json')).items() if e[:6] not in BADV}; s=np.zeros((236,236)); n=np.zeros((236,236)); r=np.r_[np.arange(2051),2050-np.arange(2051)][:,None]*np.ones((1,4096))
for e in O:
    z=geom(e); x,y=moved(z[0][::6,::6],z[1][::6,::6],O[e]); b=[np.arange(237)*20.-10]*2; n+=np.histogram2d(y.ravel(),x.ravel(),bins=b)[0]; s+=np.histogram2d(y.ravel(),x.ravel(),bins=b,weights=r[::6,::6].ravel())[0]
m=np.where(n>5,s/np.maximum(n,1),np.nan); m=np.where(np.isfinite(m),m,np.nanmedian(m)); np.savez(T+'/out/transfer.npz',rows=m,n=n); print('rows: 5, 50, 95 per cent of the covered field',np.percentile(m[n>5],[5,50,95]).round())
