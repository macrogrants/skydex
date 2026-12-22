"""Generate a compact offline copy of the exact public inputs. Python >=3.10."""
from pathlib import Path
import urllib.request,hashlib
from astropy.table import Table
import numpy as np
CENTERS={'target':'266.582562+61.184951','comparison':'266.617153+61.196303'}
COLUMNS=('ra,dec,mjd,scan_id,frame_num,qual_frame,qi_fact,moon_masked,saa_sep,'
         'nb,na,cc_flags,ph_qual,w1sat,w2sat,w1mpro,w1sigmpro,w2mpro,'
         'w2sigmpro,w2rchi2,w2x,w2y,w2sky,w2mag,w2sigm,w2flg,allwise_cntr')
def url(name):
    return ('https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?spatial=cone'
            '&radius=3&radunits=arcsec&objstr='+CENTERS[name]+
            '&catalog=neowiser_p1bs_psd&outfmt=1&selcols='+COLUMNS)
def fetch(name):
    from io import BytesIO
    import csv
    with urllib.request.urlopen(url(name),timeout=130) as h:
        b=h.read(3000000)
    t=Table.read(BytesIO(b),format='ascii.ipac')
    t.sort('mjd')
    fn=Path(name+'.csv')
    with fn.open('w',newline='') as h:
        w=csv.writer(h,lineterminator='\n')
        cols=COLUMNS.split(',')+['dist']
        w.writerow(cols)
        for row in t:
            w.writerow(['' if np.ma.is_masked(row[k]) else str(row[k]) for k in cols])
    print(name,len(t),fn.stat().st_size,hashlib.sha256(fn.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    for name in CENTERS:fetch(name)
