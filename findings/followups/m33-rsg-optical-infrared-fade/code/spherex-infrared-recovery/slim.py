from measure import *
import hashlib,zipfile
def run():
    stars=catalog()
    out=[]
    Path('reduced').mkdir(exist_ok=True)
    for j,row in enumerate(pd.read_csv('manifest.csv').itertuples()):
        path=Path(row.file)
        if not path.exists():continue
        dest=Path('reduced')/path
        dest.parent.mkdir(exist_ok=True)
        with fits.open(path,memmap=False) as f:
            if not dest.exists():
                h=f[1].header;w=WCS(h);x,y=w.all_world2pix(stars.ra,stars.dec,0)
                xy=np.c_[x+1-h['CRPIX1A'],y+1-h['CRPIX2A']]
                t=f[5].data;idx=cdist(xy,np.c_[t['XCENTER'],t['YCENTER']]).argmin(axis=1)
                f[5].data=t[np.unique(idx)]
                f.writeto(dest,overwrite=True,checksum=True)
        sha=lambda fn:hashlib.sha256(fn.read_bytes()).hexdigest()
        out.append(dict(file=row.file,original_sha256=sha(path),slim_sha256=sha(dest)))
    pd.DataFrame(out).to_csv('checksums.csv',index=False)
    print(len(out),'images')
    with zipfile.ZipFile('m33-spherex-inputs.zip','w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
        for x in out:z.write('reduced/'+x['file'],x['file'])
        z.write('checksums.csv')
    with zipfile.ZipFile('m33-spherex-inputs.zip') as z:assert z.testzip() is None
if __name__=='__main__':run()
