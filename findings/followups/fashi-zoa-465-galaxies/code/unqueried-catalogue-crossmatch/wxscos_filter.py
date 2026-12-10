"""Stream the WISExSCOS photo-z catalogue (Bilicki+ 2016; WFAU/SSA file wiseScosPhotoz160708.csv.gz) and keep rows
within RAD arcsec of any of the 465 candidate positions or of the control positions. Also records the header,
the row count and the first data rows (used as control positions on a second pass / self-test)."""
import sys,csv,bisect,math,json
RAD=120.0
cat=list(csv.DictReader(open(sys.argv[1])))
pts=sorted([(float(x['Dec_gal']),float(x['RA_gal']),x['FASHI_DR2']) for x in cat]+[(-2.2091463+5/3600.,0.7215319,'CONTROL_first_row_shifted_5arcsec'),(-2.1515195,0.4851225,'CONTROL_second_row')])
decs=[p[0] for p in pts]
def sep(ra1,de1,ra2,de2):
    r=math.radians
    a=math.sin(r(de2-de1)/2)**2+math.cos(r(de1))*math.cos(r(de2))*math.sin(r(ra2-ra1)/2)**2
    return math.degrees(2*math.asin(min(1,math.sqrt(a))))*3600
rd=csv.reader(sys.stdin)
hdr=next(rd)
lo=[h.lower() for h in hdr]
ira=[i for i,h in enumerate(lo) if h in('ra','radeg','ra_wise','rawise')]; ide=[i for i,h in enumerate(lo) if h in('dec','decdeg','dec_wise','decwise')]
out={'header':hdr,'ra_col':None,'dec_col':None,'n':0,'first_rows':[],'hits':[],'nbox':0}
if not ira or not ide:
    json.dump(out,open(sys.argv[2],'w')); sys.exit('no ra/dec col: %s'%hdr)
ira,ide=ira[0],ide[0]; out['ra_col']=hdr[ira]; out['dec_col']=hdr[ide]
d=RAD/3600.
nfoot=0
for row in rd:
    out['n']+=1
    if out['n']<=3: out['first_rows'].append(row)
    try: ra=float(row[ira]); de=float(row[ide])
    except Exception: continue
    i=bisect.bisect_left(decs,de-d); j=bisect.bisect_right(decs,de+d)
    for k in range(i,j):
        s=sep(ra,de,pts[k][1],pts[k][0])
        if s<=RAD: out['hits'].append({'FASHI_DR2':pts[k][2],'sep_gal':round(s,1),'row':row})
json.dump(out,open(sys.argv[2],'w'))
print('rows',out['n'],'hits',len(out['hits']))
