"""Independent native-pixel aperture and centroid diagnostics on D1 only."""
from measure import *
def one(row,stars):
    with fits.open(row.file) as f:
        h=f[1].header
        w=WCS(h)
        x,y=w.all_world2pix(stars.ra,stars.dec,0)
        eps=f[5].data;xy=np.c_[x+1-h['CRPIX1A'],y+1-h['CRPIX2A']]
        loc=cdist(xy,np.c_[eps['XCENTER'],eps['YCENTER']]).argmin(axis=1)
        z=f[1].data.astype(float)
        good=((f[2].data.astype(int)&~(1<<21))==0)&np.isfinite(z)
        Y,X=np.indices(z.shape)
        out=[]
        for i in stars.index[stars.use]:
            ind=np.where((abs(x-x[i])<6.5)&(abs(y-y[i])<6.5))[0]
            ind=np.r_[i,ind[ind!=i]]
            sel=(abs(X-x[i])<=4.5)&(abs(Y-y[i])<=4.5)&good
            dx=X[sel]-x[i];dy=Y[sel]-y[i];rr=np.hypot(dx,dy)
            if sum(rr<1.65)<6 or sum(rr>3)<15:continue
            sky=np.median(z[sel][(rr>3)&(rr<4.5)])
            # PSF-independent aperture weights on detector pixels
            weights=np.exp(-rr**2/2)
            if weights.sum()<5.9:continue
            ap=np.sum((z[sel]-sky)*weights)*w.proj_plane_pixel_area().to_value('sr')*1e9
            p=np.column_stack([map_coordinates(eps['EPSF'][loc[j]],[16+(Y[sel]-y[j])*5,16+(X[sel]-x[j])*5],order=3,mode='constant')*25 for j in ind])
            if p[:,0].sum()<.8:continue
            def shift(a,b):
                return map_coordinates(eps['EPSF'][loc[i]],[16+(dy-b)*5,16+(dx-a)*5],order=3,mode='constant')*25
            px=(shift(.01,0)-shift(-.01,0))/.02
            py=(shift(0,.01)-shift(0,-.01))/.02
            a=np.column_stack([p[:,p.max(0)>.07],dx,dy,np.ones(len(dx)),px,py])
            b=np.linalg.lstsq(a,z[sel],rcond=None)[0]
            east,north=w.pixel_scale_matrix@(b[-2:]/b[0])*3600
            out.append(dict(file=row.file,star=i,ap=ap,east=east,north=north))
        return out
if __name__=='__main__':
    stars=catalog();out=[]
    for row in pd.read_csv('manifest.csv').query('d==1').itertuples():
        out.extend(one(row,stars))
    pd.DataFrame(out).to_csv('apertures.csv',index=False,float_format='%.7g')
