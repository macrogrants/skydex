"""Match coordinate-style names (JHHMMSS.ss+DDMMSS.s) in the LaTeX/CSV sources of related FASHI papers to the 465."""
import re,sys,os,json
sys.path.insert(0,os.path.dirname(__file__)); import vz
cat=vz.load()
files={'Nazarova+2026 (arXiv:2604.09082)':'dl/src/2604.09082/0_FLV.tex','Karachentsev+2024 (arXiv:2404.07636)':'dl/src/2404.07636/Karachentsev_AAL.tex',
'Monaci+2026 (arXiv:2604.14699) tex':'dl/src/2604.14699/main_darkGalaxies.tex','Monaci+2026 DGC csv':'dl/src/2604.14699/DarkGalaxies_SUPPLEMENTARY_MATERIALS/FINAL_DARK_CLEAN.csv','Yuan&Wen 2026 (arXiv:2609.24060) tex sample':'dl/src/2609.24060/ms.tex'}
rx=re.compile(r'J(\d{2})(\d{2})(\d{2}(?:\.\d+)?)\s*\$?([+-]|\$-\$|\$\+\$)\$?\s*(\d{2})(\d{2})(\d{2}(?:\.\d+)?)')
out={}
for k,f in files.items():
    t=open(os.path.join(vz.W,f),errors='replace').read()
    names=set()
    for m in rx.finditer(t):
        h,mi,s,sg,d,dm,ds=m.groups(); sg='-' if '-' in sg else '+'
        ra=15*(int(h)+int(mi)/60+float(s)/3600); de=(int(d)+int(dm)/60+float(ds)/3600)*(-1 if sg=='-' else 1)
        names.add(('J%s%s%s%s%s%s%s'%(h,mi,s,sg,d,dm,ds),round(ra,5),round(de,5)))
    if not names:   # tables that give decimal degrees, e.g. "039.329 +38.930"
        for m in re.finditer(r'(?m)^\s*([^&\n]+?)\s*&\s*(\d{3}\.\d{3})\s+([+-]\d{2}\.\d{3})\s*&',t):
            names.add((m.group(1).strip(),float(m.group(2)),float(m.group(3))))
    hits=[]
    for n,ra,de in names:
        for x in cat:
            s1=vz.sep(ra,de,float(x['RA_HI']),float(x['Dec_HI'])); s2=vz.sep(ra,de,float(x['RA_gal']),float(x['Dec_gal']))
            if min(s1,s2)<300: hits.append((x['FASHI_DR2'],n,round(s1,1),round(s2,1)))
    out[k]={'n_names':len(names),'hits_within_300arcsec':hits}
    print(k,'| names parsed:',len(names),'| hits:',hits)
json.dump(out,open(os.path.join(vz.W,'out','res','literature_lists.json'),'w'),indent=1)
