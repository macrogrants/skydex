"""Draws the figure from the attached tables. Run: uv run --with numpy,matplotlib,pillow python make_figure.py"""
import csv,math,io,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image; from fit_pair import *
BL,OR,GR,T1,T2='#257de0','#f47230','#c4c4c4','#191919','#666666'
plt.rcParams.update({'font.size':10.5,'axes.edgecolor':'#bbbbbb','axes.linewidth':.8,'xtick.color':T2,'ytick.color':T2,'axes.labelcolor':T2,'text.color':T1,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':11.5,'axes.titleweight':'bold','axes.titlelocation':'left'})
F=plt.figure(figsize=(9,9.4)); G=F.add_gridspec(2,2,height_ratios=[1,1.45],hspace=.34,wspace=.27,left=.085,right=.975,top=.955,bottom=.065)
# 1. older surveys
a=F.add_subplot(G[0,0]); A,B=fit('A',False)[0],fit('B',False)[0]; fa,fb=10**(-.4*GA),10**(-.4*GB); w=fb/(fa+fb); x0,y0,mx,my=[(1-w)*A[i]+w*B[i] for i in(1,2,3,4)]; m=math.hypot(mx,my)
Q=[q for q in csv.DictReader(open('positions.csv')) if q['kind']!='catalogue']; T=np.array([float(q['epoch']) for q in Q]); D=np.array([((float(q['ra_deg'])-RA)*C*3.6e6-x0)*mx/m+((float(q['dec_deg'])-DE)*3.6e6-y0)*my/m for q in Q])/1000; E=np.array([float(q['error_arcsec']) for q in Q])
t=np.array([1947,2020]); a.plot(t,m*(t-2017.5)/1000,color=OR,lw=2,zorder=1); a.errorbar(T,D,E,fmt='o',ms=7,color=T1,mec='white',mew=1.2,ecolor=T1,elinewidth=1.2,zorder=3)
a.set_title('Older surveys: one moving star'); a.set_xlabel('Year'); a.set_ylabel('Distance moved, 0 = place in 2017.5 (arcsec)'); a.text(1970,-8.0,"Gaia's motion,\nrun back",color=T1,ha='right',va='bottom'); a.text(1954,-14.8,'two Palomar plates, 1950',color=T1,va='center'); a.text(1994.5,-9.9,'four more plates,\n1982 to 1996',color=T1,va='center'); a.text(2012,-4.2,'five surveys,\n2003 to 2013',color=T1,ha='center',va='top'); a.grid(axis='y',color='#eeeeee',lw=.8); a.set_axisbelow(True)
# 2. no bend
a=F.add_subplot(G[0,1]); (pA,_,_,kA),(pB,_,_,kB)=fit('A',False),fit('B',False); a1,b1=get('A')[:,kA],get('B')[:,kB]; R_=[]
for t_,an,pf,wb in b1.T:
    j=np.argmin(abs(a1[0]-t_))
    if abs(a1[0,j]-t_)<1e-4: s,c=math.sin(math.radians(an)),math.cos(math.radians(an)); f=lambda p: p[0]*pf+s*(p[1]+p[3]*t_)+c*(p[2]+p[4]*t_); R_.append((t_,s,c,(wb-f(pB))-(a1[3,j]-f(pA))))
R_=np.array(R_); u=(pB-pA)[1:3]; sep=math.hypot(*u); u=u/sep; e=np.linspace(R_[:,0].min()-.01,R_[:,0].max()+.01,9); X=[];Y=[];S=[]
for lo,hi in zip(e,e[1:]):
    k=(R_[:,0]>=lo)&(R_[:,0]<hi)
    if k.sum()<5: continue
    M=R_[k][:,1:3]; c=np.linalg.inv(M.T@M); p=c@M.T@R_[k][:,3]; r=R_[k][:,3]-M@p; v=c*max((r**2).sum()/(k.sum()-2),.2); X.append(R_[k][:,0].mean()); Y.append(p@u); S.append(math.sqrt(u@v@u))
pull=39.478*1.2/(sep/27.67)**2*27.67; q=np.linspace(R_[:,0].min(),R_[:,0].max(),200); z=np.polyfit(R_[:,0],-pull*R_[:,0]**2/2,1); a.plot(2017.5+q,-pull*q**2/2-np.polyval(z,q),color=T2,lw=2,ls=(0,(5,2))); a.axhline(0,color='#bbbbbb',lw=.8,zorder=0)
a.errorbar(2017.5+np.array(X),Y,S,fmt='o',ms=8,color=OR,mec='white',mew=1.2,ecolor=OR,zorder=3); print('binned offsets along the line (mas):',np.round(Y,2),'+-',np.round(S,2),'; pull drawn',round(pull,1),'mas/yr2')
a.set_title('Gaia: no bend seen'); a.set_xlabel('Year'); a.set_ylabel('Distance between the stars\nminus a steady change (mas)'); a.text(2017.35,-14,'measured (errors smaller\nthan the dots)',ha='center',va='top'); a.text(2017.35,37,'expected if the stars were\nonly 7 AU apart',ha='center',va='bottom'); a.set_ylim(-80,60); a.grid(axis='y',color='#eeeeee',lw=.8); a.set_axisbelow(True)
# 3. colour and brightness
a=F.add_subplot(G[1,:]); W=np.array([[float(x) for x in r] for r in list(csv.reader(open('single_white_dwarfs.csv')))[1:]]); a.scatter(W[:,0],W[:,1],s=5,color=GR,lw=0,label='single white dwarfs in Gaia (for comparison)',rasterized=True)
P=list(csv.DictReader(open('pairs.csv')))
for i,r in enumerate(P):
    n=r['star_1']=='2027883793984421504'; c=float(r['bp_rp_both']); m1,m2=float(r['abs_g_1']),float(r['abs_g_2']); K=OR if n else BL; a.plot([c,c],[m1,m2],color=K,lw=1.4,zorder=4 if n else 2); a.scatter([c,c],[m1,m2],s=95 if n else 42,color=K,ec='white',lw=1,zorder=5 if n else 3,label='J1946+2708, nearest of the 42' if n else 'the 41 others: two stars, one line' if i==1 else None)
a.set_xlim(-.65,1.7); a.set_ylim(16.3,9.9); a.set_title('Each star has the brightness of a white dwarf'); a.set_xlabel('Colour BP-RP, measured for both stars together (redder to the right)'); a.set_ylabel('Absolute G magnitude (brighter upwards)'); a.legend(frameon=False,loc='upper right',markerscale=1.2,labelcolor=T1); a.grid(color='#f0f0f0',lw=.8); a.set_axisbelow(True)
b=io.BytesIO(); F.savefig(b,dpi=130,facecolor='white'); im=Image.open(b).convert('RGB'); o='../../assets/j1946-2708/figure.webp'
for ql in(90,84,76,68):
    im.save(o,quality=ql,method=6)
    import os
    if os.path.getsize(o)<148000: break
print(im.size,ql,os.path.getsize(o))
