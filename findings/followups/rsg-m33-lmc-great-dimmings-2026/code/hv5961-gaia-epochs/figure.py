"""Optional figure. Requires matplotlib and Pillow."""
import json, datetime as dt
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.dates as dates
r=json.loads(Path(__file__).with_name('epochs.json').read_text())
def day(t):
    return dt.datetime(2010,1,1)+dt.timedelta(days=t)
navy,teal,rust='#162942','#00776C','#B83D20'
fig,(a,b)=plt.subplots(1,2,sharey=True,figsize=(10,4.8),width_ratios=(1,2.5))
fig.subplots_adjust(wspace=.09,left=.102,right=.968,bottom=.18,top=.76)
fig.text(.103,.90,'HV 5961    |    No later Gaia visit reached the 2016 sample',color=navy,weight='bold',size=15)
for ax,key,color,label in [(a,'dr4_event',rust,'2016 event   ·   6 transits'),(b,'later',teal,'July 2017 to January 2020   ·   42 transits')]:
    ax.set_title(label,color=color,pad=12,fontsize=11,loc='left')
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,labelcolor=navy)
    ax.grid(axis='y',alpha=.18)
    ax.set_axisbelow(True)
    ax.scatter([day(x['day']) for x in r[key]],[x['g'] for x in r[key]],color=color,s=31,zorder=4)
    ax.axhspan(min(x['g'] for x in r['dr4_event']),max(x['g'] for x in r['dr4_event']),color=rust,alpha=.065)
a.set(ylim=(12.79,11.32),ylabel='Gaia DR4 G (mag)')
a.xaxis.set_major_locator(dates.MonthLocator(bymonth=[4,5,6,7]))
a.xaxis.set_major_formatter(dates.DateFormatter('%b'))
b.xaxis.set_major_locator(dates.MonthLocator(bymonth=[1,7]))
b.xaxis.set_major_formatter(dates.DateFormatter('%b %Y'))
b.text(.51,.28,'Range sampled during the 2016 fade',color=rust,ha='center',transform=b.transAxes,size=11)
b.text(.51,.58,'Minimum separation   0.325 mag',color=navy,ha='center',transform=b.transAxes,weight='bold',size=11)
fig.text(.102,.036,'Different time scales on each panel    ·    Barycentric dates (TCB)    ·    Largest later gap 65.39 d    ·    ESA / Gaia / DPAC',color=navy,size=9)
fig.savefig('epochs.webp',dpi=145,pil_kwargs={'quality':92})
