"""Draws the figure from the attached tables. Run: uv run --with numpy,matplotlib,pillow python make_figure.py"""
import csv,io,sys,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image
BL,OR,GR,UN,T1,T2='#257de0','#f47230','#c4c4c4','#6d6d6d','#191919','#5f5f5f'
plt.rcParams.update({'font.size':10.5,'axes.edgecolor':'#bbbbbb','axes.linewidth':.8,'xtick.color':T2,'ytick.color':T2,'axes.labelcolor':T2,'text.color':T1,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':11.5,'axes.titleweight':'bold','axes.titlelocation':'left'})
rd=lambda f: list(csv.DictReader(open(f))); C=rd('comparison.csv'); W=rd('weights.csv'); f=lambda R,k: np.array([float(r[k]) for r in R])
S=(('red dwarf','no',GR,'Red dwarfs (one in ten drawn)'),('undecided','no',UN,'Undecided (all)'),('white dwarf','no',BL,'Other white dwarfs'),('white dwarf','yes',OR,'White dwarfs listed here'))
F=plt.figure(figsize=(9,9.2)); G=F.add_gridspec(2,2,height_ratios=[1.45,1],hspace=.3,wspace=.26,left=.085,right=.975,top=.94,bottom=.065)
a=F.add_subplot(G[0,:])
for c,l,col,nm in S: R=[r for r in C if r['class_by_pseudocolour']==c and r['listed_here']==l]; a.scatter(f(R,'pseudocolour'),f(R,'abs_g'),s=11 if col in(GR,UN) else 15,color=col,lw=.4,ec='white',label=nm,zorder={GR:1,UN:1.5,BL:2,OR:3}[col],rasterized=True)
y=np.linspace(10.5,16,60); a.plot(np.interp(y,[10,10.5,11,12,13,14,15,15.5,16],[1.74,1.72,1.66,1.58,1.50,1.43,1.385,1.37,1.36]),y,color=T1,lw=1.2,ls=(0,(4,3)),zorder=4)
a.set_xlim(1.0,2.0); a.set_ylim(16,10.5); a.set_xlabel("Pseudocolour from Gaia's position fits (per micrometre; bluer to the right)"); a.set_ylabel('Absolute G magnitude (fainter downwards)'); a.set_title('Faint companions of brighter stars: two groups, with few in between',pad=24); a.legend(loc='lower left',bbox_to_anchor=(-.01,.995),ncol=4,frameon=False,handletextpad=.1,columnspacing=1.2,borderpad=0,markerscale=1.8,fontsize=9.8); a.annotate('dividing line',(1.545,12.45),(1.40,11.35),color=T1,arrowprops=dict(arrowstyle='-',color=T2,lw=.8),ha='center')
# share listed here against separation
a=F.add_subplot(G[1,0]); w=[r for r in C if r['class_by_pseudocolour']=='white dwarf']; s=f(w,'separation_arcsec'); l=np.array([r['listed_here']=='yes' for r in w]); E=[0.75,1,1.5,2,3,4,16]; N=['0.75-1','1-1.5','1.5-2','2-3','3-4','>4']
for i,(lo,hi) in enumerate(zip(E,E[1:])): m=(s>=lo)&(s<hi); p=100*l[m].mean(); a.bar(i,p,.72,color=OR); a.text(i,p+1.5,f'{p:.0f}%',ha='center',va='bottom',color=T1); N[i]+=f'\nof {m.sum()}'
a.set_xticks(range(6),N); a.set_ylim(0,100); a.set_yticks([0,50,100],['0','50%','100%']); a.set_xlabel('Distance from the brighter star (arcsec)',labelpad=4); a.set_title('Share of white dwarfs listed here'); a.tick_params(length=0); a.grid(axis='y',color='#eeeeee',lw=.8); a.set_axisbelow(True)
# weights
a=F.add_subplot(G[1,1])
for c,l,col,nm in S:
    R=[r for r in W if r['class_by_pseudocolour']==c and r['listed_here']==l]
    if R: a.errorbar(f(R,'abs_g'),f(R,'least_mass_suns'),f(R,'least_mass_error'),fmt='o',ms=6,color=col,mec='white',mew=.8,elinewidth=1,zorder={GR:1,BL:2,OR:3}[col])
R=sorted(W,key=lambda r: float(r['abs_g'])); a.plot(f(R,'abs_g'),f(R,'mass_of_two_equal_red_dwarfs_this_faint'),color=T1,lw=1.2,ls=(0,(4,3)),zorder=4); a.text(15.45,.235,'two red dwarfs\nthis faint',ha='right',va='bottom',color=T1,fontsize=9.5)
a.set_ylim(0,.9); a.set_xlim(11.4,15.6); a.set_xlabel('Absolute G magnitude of the companion'); a.set_ylabel('Least mass (suns)'); a.set_title('Least mass, from the pull on the star'); a.grid(axis='y',color='#eeeeee',lw=.8); a.set_axisbelow(True)
b=io.BytesIO(); F.savefig(b,dpi=150,facecolor='white'); im=Image.open(b).convert('RGB'); out=sys.argv[1] if len(sys.argv)>1 else 'figure.webp'; im.save(out,quality=78,method=6); print(out,im.size)
