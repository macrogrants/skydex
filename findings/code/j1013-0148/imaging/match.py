import csv,math
def read(name):
 if name.endswith('tsv'):
    lines=[l for l in open(name) if not l.startswith('#') and l.strip()]
    return list(csv.DictReader([lines[0]]+lines[3:],delimiter='\t'))
 return list(csv.DictReader(open(name)))
rows=read('redshifts.csv')
def dist(t,ra,dec):return 3600*math.hypot((float(t['ra'])-float(ra))*math.cos(math.radians(float(dec))),float(t['dec'])-float(dec))
if __name__=='__main__':
 for fn,cols,keys in [('ps1.csv',['raStack','decStack'],['objID','yPSFMag','yPSFMagErr','yPSFFlux','yPSFFluxErr']),('uk11b.csv',['ra','dec'],['sourceid','yapermag3','j_1apermag3','hapermag3','kapermag3']),('vhs.tsv',['RAJ2000','DEJ2000'],['SrcID','Yap3','e_Yap3','Jap3','e_Jap3','Ksap3','e_Ksap3','YMJD','JMJD','KsMJD','Yperrbits','Jperrbits','Ksperrbits']),('twomass.tsv',['RAJ2000','DEJ2000'],['2MASS'])]:
    data=read(fn)
    for t in rows:
        d,r=min([(dist(t,r[cols[0]],r[cols[1]]),r) for r in data],key=lambda x:x[0])
        print(fn,t['member'],round(d,3),[r.get(k,'-').strip() for k in keys])
