from orbit import *

def screen():
 d=pd.read_csv('MPCORB.csv').query('epoch=="2026-06-09" and q>=20').reset_index(drop=True)
 assert (pd.Timestamp('2026-06-09')-pd.Timestamp('1858-11-17')).days==epoch
 x,v=initial(d)
 A=np.load('tracks.npy')
 ok=(A['mjd']>47500)&(A['span']>.025)&(np.hypot(A['vx'],A['vy'])<11)&(A['rms']<1.0)&(A['n']>=2)
 t=pd.DataFrame(A[ok])
 t.id=t.id.str.decode('ascii');t.site=t.site.str.decode('ascii')
 t['mirror']=False
 u=t[t.site.isin(['705','309'])].copy();u['mirror']=True;u.ra=360-u.ra;u.vx=-u.vx
 t=pd.concat([t,u]).sort_values('mjd').reset_index(drop=True)
 t['grp']=np.rint((t.mjd-epoch)/8).astype(int)
 print(len(d),len(t),len(u),t.grp.min(),t.grp.max(),flush=True)
 vec=uv(t.ra,t.dec); geoc=get(399,t.mjd.values+.0008);result=[]
 arc=206264.806
 for sign in [1,-1]:
  dt=sign*32
  S=states(x,v,dt,1+int(np.abs(t.grp).max()/4))
  for n,(xx,vv) in enumerate(S):
   for sub in range(4):
    grp=sign*(n*4+sub)
    if grp==0 and sign<0:continue
    j1,j2=np.searchsorted(t.grp,[grp,grp+1])
    if j2<=j1:continue
    j=np.arange(j1,j2)
    y=xx+vv*(sub*dt/4)-get(399,epoch+8*grp)
    q=norm(y); y/=q[:,None]
    tree=cKDTree(y)
    # 4-day parallax at 20 AU up to 735 arcsec plus 1800" orbit mismatch
    ij=tree.sparse_distance_matrix(cKDTree(vec[j]),2700/arc,output_type='ndarray')
    if len(ij)==0:continue
    ii=ij['i']; jj=j[ij['j']]
    tt=t.mjd.values[jj]+.0008-(epoch+n*dt)
    rel=xx[ii]-geoc[jj]
    dd=tt-norm(rel)/speed
    xp=xx[ii]+vv[ii]*dd[:,None]+accel(xx[ii],np.stack([get(p,epoch+n*dt) for p in bodies]))*dd[:,None]**2/2
    rho=xp-geoc[jj];R=norm(rho);rho/=R[:,None]
    sep=norm(rho-vec[jj])*arc
    keep=sep<1800
    if not keep.any():continue
    a=t.iloc[jj[keep]].reset_index(drop=True);b=d.iloc[ii[keep]].reset_index(drop=True)
    m=pd.concat([a,b],axis=1);m['sep']=sep[keep];m['magpred']=b.H+5*np.log10(norm(xp[keep])*R[keep]);m['dist']=R[keep]
    result.append(m)
   if (n*4>t.grp.max() and sign>0) or (n*4>-t.grp.min() and sign<0):break
 r=pd.concat(result).sort_values('sep')
 r.to_csv('rawhits.csv',index=False)
 print(len(r),r.iloc[:12][['name','sep','site','id','H','q']])
if __name__=='__main__':screen()
