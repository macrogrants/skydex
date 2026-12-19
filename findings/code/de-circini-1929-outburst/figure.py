"""Plot only measured quantities and a comparison-star scale. Requires Matplotlib."""
from check import test, rows
from datetime import datetime
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Circle
navy,teal,rust,gray='#162c46','#007975','#bd4d22','#5c6f80'
plt.rcParams.update({'text.color':navy,'axes.labelcolor':navy,'xtick.color':gray,'ytick.color':gray,'font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#abbbc4','axes.titleweight':'bold'})
old,modern,nw,offsets=test()
fig, (a,b) = plt.subplots(1,2,figsize=(10,5.05),gridspec_kw={'width_ratios':[1.12,1]})
fig.subplots_adjust(left=.084,right=.97,wspace=.29,bottom=.22,top=.765)
fig.text(.053,.906,'DE Circini   /   The outburst on the 1929 Harvard plates',weight='bold',size=17)
fig.text(.053,.85,'Boyden Station     •     Metcalf Triplet and Ross Fecker     •     DASCH DR7',color=gray,size=10)
a.set_title('Brightness on ten plates',loc='left',pad=11,fontsize=12)
for r in rows('plates'):
    t=datetime.fromisoformat(r['mid_UT'])
    d=(t-datetime.fromisoformat('1929-03-01T00:00:00Z')).total_seconds()/86400
    if r['B_phot']:
        a.errorbar(d,float(r['B_phot']),float(r['working_allowance']),fmt='o',ms=5,color=rust if r['status']=='support' else teal,capsize=3,lw=1.6)
    else:
        y=float(r['fainter_than'])
        a.annotate('',(d,y+.56),(d,y),arrowprops={'arrowstyle':'->','lw':1.35,'color':gray,'shrinkA':0,'shrinkB':0})
        a.plot(d,y,'_',ms=7,color=gray)
a.text(19.1,10.39,'RB00213',weight='bold',color=teal,size=9)
a.text(31.9,13.77,'3 plates',color=teal,size=9,ha='right')
a.text(23.3,15.72,'↓ fainter than limit',color=gray,size=9)
a.set(xlim=(9.5,41),ylim=(16.48,9.55),ylabel='Photographic B (mag)',xticks=[11,18,25,32,39],xticklabels=['Mar 12','19','26','Apr 2','9'],xlabel='1929 • mid-exposure date (UT)')
a.grid(axis='y',alpha=.19)
b.set_title('Where did it erupt?',loc='left',pad=11,fontsize=12)
b.add_patch(Circle((0,0),.64018,edgecolor='#6f8999',lw=1,linestyle='--',facecolor='none'))
b.scatter(*zip(*offsets),s=10,color='#a8bbc9',alpha=.65,linewidth=0)
for (x,y),lab,c,marker,x2,y2 in [((0,0),'P',navy,'+',-.14,.13),(nw,'NW',navy,'+',-.98,1.07),(old,'April 1929',teal,'o',.45,-.22),(modern,'2003 display',rust,'D',-.36,-.66)]:
    b.scatter(x,y,marker=marker,s=62 if marker=='+' else 34,color=c,zorder=5)
    b.text(x2,y2,lab,color=c,weight='bold',size=9,ha='right' if lab=='April 1929' else 'left')
b.set(xlim=(1.7,-1.7),ylim=(-1.4,1.4),xlabel='East from P (arcsec)',ylabel='North from P (arcsec)',aspect='equal')
fig.text(.053,.074,'Arrows mark plate limits. April errors share a calibration term. P and NW are shown at 1929.25.',size=9,color=gray)
fig.text(.053,.036,'Offsets use P at each epoch. The circle encloses 68% of 92 comparison residuals (gray).    Joshua Wicoff • 2026',size=9,color=gray)
fig.savefig(Path(__file__).with_name('measurements.png'),dpi=145)
