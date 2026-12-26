# final classes, ranges and scrambled control
import sys; sys.path.insert(0,'code')
from summary import *
P,_=pickle.load(open('out/cls.pkl','rb')); R3={}; [R3.update(pickle.load(open(f,'rb'))) for f in glob.glob('out/s3_*_2.pkl')]; S3={}; [S3.update(pickle.load(open(f,'rb'))) for f in glob.glob('out/scan3_?.pkl')]; cr,crs=pickle.load(open('out/c.pkl','rb')); I=sorted(R3); N=len(I); d=dict(z=np.load('out/c_z.npy')); s=table(); prog=None
def bsig(o,sc,arr): return sc>20 and np.mean(arr>=sc)<.01
def b2(o):           # as in TEST.md, but a doublet-like profile no longer overrules three or more partner lines each above 2.5 sigma
    sc,n,z=bbest(o); strong=bsig(o,sc,o['b_scr']) and sum(x>2.5 for x in o['b'][n][2])>=3; return strong or isb(o)
def a2(i,dt=-25,g=100): v=R3[i][0]; return v[0]>dt and P[i]['chi_pair']-v[4]>g
def a2s(i,dt=-25,g=100): v=R3[i][1]; return v[0]>dt and P[i]['chi_pair']-v[4]>g
def aold(o): return abest(o)[0]>0 and isb(o)
cl={}
for i in I:
    o=P[i]; b=b2(o); sc,n,_=bbest(o); a=a2(i) or aold(o)
    if a2(i) and b and sc>30 and R3[i][0][1]=='OII': a=False       # partner lines say otherwise
    cl[i]='c' if cr[i][0] else 'a' if a else 'b' if b else 'd'
from collections import Counter
if __name__=='__main__':
    from collections import Counter
    print('rows',N,Counter(cl.values())); [print(c,wil(sum(v==c for v in cl.values()),N)) for c in 'abcd']; print('a+b+c',wil(sum(v!='d' for v in cl.values()),N))
    print('a by reading',Counter(R3[i][0][1] for i in I if cl[i]=='a')); print('b by reading',Counter(bbest(P[i])[1] for i in I if cl[i]=='b'))
    for dt,g in ((0,200),(-25,100),(-75,50)): print('a rule',dt,g,'real',wil(sum(a2(i,dt,g) for i in I),N),'scrambled',wil(sum(a2s(i,dt,g) for i in I),N))
    print('a rule by D>0 of the galaxy-only test: real',sum(abest(P[i])[0]>0 for i in I),'scrambled per draw',np.mean([np.mean(np.array(P[i]['a_scr'])>0) for i in I])*N)
    print('b scrambled',100*np.mean([b_scrfrac(P[i]) for i in I]),'% ; c scrambled',100*crs)
    ns=np.array([[bsig(P[i],x,P[i]['b_scr']) for x in P[i]['b_scr'][:200]] for i in I]).mean(); print('b scrambled without any guard %.2f%%'%(100*ns))
    dark=np.load('out/c_dark.npy'); print('dark rows only',[ (c,wil(sum(cl[i]==c for i in I if dark[i]),dark[I].sum())) for c in 'abcd'])
    print('scan: rows',len(S3),'where z_f is not the best place for the galaxy',sum(v['cf']>min(v['cs'],v['co']) for v in S3.values()),' and by >25',sum(v['cf']>min(v['cs'],v['co'])+25 for v in S3.values()),'; among class a',sum(S3[i]['cf']>min(S3[i]['cs'],S3[i]['co']) for i in S3 if cl[i]=='a'),'of',sum(cl[i]=='a' and i in S3 for i in I),'; class d with z_f beaten by >25:',[i for i in S3 if cl[i]=='d' and S3[i]['cf']>min(S3[i]['cs'],S3[i]['co'])+25])
    dn=[P[i]['dchi_line'] for i in I if cl[i]=='d']; print('class d rows with an unconfirmed line (<25)',sum(x<25 for x in dn))
    R=np.loadtxt('out/random150.txt',dtype=int); E={int(x):l.split()[0] for l in open('out/eye_read.txt') for x in l.split()[1:]}; print('random 150, rule',Counter(cl[i] for i in R if i in cl),' eye',Counter(E.get(i,'d') for i in R)); print(Counter((E.get(i,'d'),cl[i]) for i in R if i in cl))
    print('DR1 Redrock redshift differs from the table and puts the line on a known line at its own redshift:'); FN=np.array([3426.85,3728.6,3869.86,4341.68,4862.68,4960.3,5008.24,6564.61,6585.27,6718.3,6732.7])
    for i in I:
        if abs(d['z'][i]-P[i]['zf'])>.003:
            dv=(P[i]['Lc']/(1+d['z'][i])/FN-1)*C; k=np.abs(dv).argmin(); print(i,P[i]['name'],cl[i],'zf',round(P[i]['zf'],4),'DR1',round(float(d['z'][i]),4),FN[k] if abs(dv[k])<500 else '-',round(dv[k]) if abs(dv[k])<500 else '')
    Table(dict(name=[P[i]['name'] for i in I],zf=[P[i]['zf'] for i in I],zb=[P[i]['zb'] for i in I],cls=[cl[i] for i in I],a_D3=[R3[i][0][0] for i in I],a_reading=[R3[i][0][1] for i in I],a_z=[R3[i][0][2] for i in I],b_score=[bbest(P[i])[0] for i in I],b_reading=[bbest(P[i])[1] for i in I],b_z=[bbest(P[i])[2] for i in I],line_dchi2=[P[i]['dchi_line'] for i in I])).write('out/classes.csv',overwrite=True)
