from direct import *
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import re
p=np.loadtxt('extended/periods.csv',delimiter=',',usecols=(2,3,4))
ts=np.array([[float(x) for x in re.findall(r'float64\(([0-9.]+)\)',l)] for l in open('extended/cadence.txt') if l.startswith('TESS except')])
print('TESS jack',ts[1:,1].std()*np.sqrt(6)*86400,'diff',86400*(ts[0,1]-p[-1,1]))
fig,ax=plt.subplots(2,1,figsize=(9,6.3),layout='constrained',gridspec_kw={'height_ratios':[1.1,1]})
ref=p[2,1];teal='#00776c';gold='#a34e21';ink='#16354d'
fig.suptitle('OGLE-SMC-ECL-01095    /    Independent period fits',weight='bold',color=ink,size=16)
for i,(name,v,err) in enumerate([('OGLE-II',p[0,1],p[0,2]),('OGLE-III',ref,p[2,2]),('OGLE-IV early',p[4,1],p[4,2]),('OGLE-IV late',p[5,1],p[5,2]),('TESS',ts[0,1],ts[1:,1].std()*np.sqrt(6)*86400)]):
 x=(v-ref)*86400
 ax[0].errorbar(x,4-i,xerr=err,color=teal if i!=4 else gold,capsize=4,fmt='o',ms=7)
 ax[0].text(x+err+.09,4-i,f'{x:+.2f} s',va='center',color=ink)
ax[0].set(yticks=range(5),yticklabels=['TESS','OGLE-IV late','OGLE-IV early','OGLE-III','OGLE-II'],xlabel='Period relative to OGLE-III (seconds)',xlim=(-1.85,3.4),ylim=(-.6,4.6))
ax[0].axvline(0,c=ink,lw=.7,alpha=.5)
ax[0].set_title('Error bars show sensitivity to omitting one observing season or TESS sector.',size=10,loc='left')
u=np.loadtxt('extended/control0.csv',delimiter=',')
bins=np.linspace(-.25,2.35,106)
for j,col,title in [(0,ink,'Fixed period'),(1,teal,'Different periods')]:
 ax[1].hist(u[:,j],bins=bins,color=col,label=title)
ax[1].axvline(2.03168477,c=gold,ls='--',lw=2,label='Observed change')
ax[1].legend(frameon=False,loc='upper center')
ax[1].set(xlabel='OGLE-IV period minus OGLE-III period (seconds)',ylabel='Simulations per bin')
for a in ax:
 a.spines[['right','top']].set_visible(False);a.grid(axis='x',alpha=.15)
fig.savefig('extended/periods.png',dpi=130)
