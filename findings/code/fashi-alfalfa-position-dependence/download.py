"""Input downloads with fixed selection. Reuse a verified local input if present."""
from pathlib import Path
from urllib.request import urlopen
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
import subprocess
out=Path('input')
out.mkdir(exist_ok=True)
ranges={'OH':(.13,.31),'HI':(-.015,.12)}
urls={'fashi1.csv':'https://zcp521.github.io/img/Table2-FASHI_extragalactic_HI_source_catalog.csv','alfalfa.csv':'https://egg.astro.cornell.edu/alfalfa/data/a100files/a100.code12.table2.190808.csv','oh.pdf':'https://arxiv.org/pdf/2401.15397v2'}
urls["fashi2.csv"]="https://pan.cstcloud.cn/s/api/shareDownload?shareId=XfSZ82LQc4&fid=2292176801235116"
urls["cross.csv"]="https://pan.cstcloud.cn/s/api/shareDownload?shareId=XfSZ82LQc4&fid=2292176801235117"
urls["fashi2_readme.txt"]="https://pan.cstcloud.cn/s/api/shareDownload?shareId=XfSZ82LQc4&fid=2292176801235115"
for m,(a,b) in ranges.items():
    where=f"where zWarning=0 and class='GALAXY' and z between {a} and {b}"
    for k,cols in [('n','count(*) as n'),('data','top 500000 ra,dec,z,zerr,plate,mjd,fiberID')]:
        urls[f'sdss_{m}_{k}.csv']='https://skyserver.sdss.org/dr18/SkyServerWS/SearchTools/SqlSearch?'+urlencode({'format':'csv','cmd':f"select {cols} from SpecObj {where}"})
wise='''SELECT designation,ra,dec,w1mpro,w2mpro,w3mpro,w4mpro,w1snr,w2snr,w3snr,w4snr,cc_flags FROM allwise_p3as_psd WHERE dec BETWEEN -16 AND 68 AND w4mpro<7.5 AND w1mpro-w2mpro>0.5 AND w2mpro-w3mpro>3.0 AND w1snr>4 AND w2snr>4 AND w3snr>4 AND w4snr>4'''
urls['wise.csv']='https://irsa.ipac.caltech.edu/TAP/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','MAXREC':'1000000','QUERY':wise})
def get(item):
    name,url=item
    path=out/name
    if not path.exists():
        with urlopen(url,timeout=300) as r:
            b=r.read()
            if b[:1]==b'<': raise ValueError(b[:200])
            path.write_bytes(b)
        print(name,len(b),b[:70],flush=True)
    if name=='oh.pdf':
        subprocess.run(['pdftotext','-layout',str(path),str(out/'oh.txt')],check=True)
if __name__=='__main__':
    for k,u in urls.items():
        if k != 'wise.csv': get((k,u))
