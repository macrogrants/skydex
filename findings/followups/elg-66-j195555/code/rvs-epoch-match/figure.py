"""Optional figure. Requires matplotlib and Pillow."""
import json, datetime as dt
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.dates as dates
R=json.loads(Path(__file__).with_name('epochs.json').read_text())['rows']
def day(t):
    return dt.datetime(2010,1,1)+dt.timedelta(days=t)
navy,teal,rust='#162942','#00776C','#B83D20'
fig,(a,b)=plt.subplots(2,1,sharex=True,figsize=(10,5.1),height_ratios=(1.2,1))
fig.subplots_adjust(hspace=.22,left=.102,right=.955,bottom=.13,top=.84)
fig.text(.103,.921,'ELG-66    |    The faint RVS point came four years later',color=navy,weight='bold',size=16)
for ax in (a,b):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=6,labelcolor=navy)
    ax.grid(axis='y',alpha=.18)
    ax.set_axisbelow(True)
    ax.set_xlim(dt.date(2014,6,1),dt.date(2020,4,15))
    ax.xaxis.set_major_locator(dates.YearLocator())
    ax.xaxis.set_major_formatter(dates.DateFormatter('%Y'))
for q in R:
    if 'g' in q:
        a.scatter(day(q['day']),q['g'],color=rust if q['g']>14.6 else teal,s=22,zorder=4)
    if q['rvs_spectrum']:
        b.plot(day(q['rvs_day']),13.88,'|',color='#8194A2',ms=10)
    if 'grvs' in q:
        b.scatter(day(q['rvs_day']),q['grvs'],color=rust if q['grvs']>13.5 else teal,s=45,zorder=4)
a.set(ylim=(14.94,14.11),yticks=[14.2,14.5,14.8],ylabel='Gaia G (mag)')
b.set(ylim=(13.98,12.78),yticks=[12.9,13.3,13.7],ylabel='Gaia G$_{RVS}$ (mag)')
a.text(dt.date(2015,6,15),14.83,'8–9 Mar 2015   ·   four optical samples',color=rust,weight='bold')
b.text(dt.date(2019,8,5),13.68,'12 Nov 2019   ·   flux / error = 0.13',ha='right',color=rust,weight='bold')
a.annotate('G = 14.217',xy=(dt.date(2019,11,12),14.22),xytext=(dt.date(2019,9,25),14.60),arrowprops={'arrowstyle':'->','color':navy},ha='right',color=navy)
fig.text(.102,.024,'Barycentric dates (TCB)    ·    Gray ticks mark 22 spectra. Four have valid G$_{RVS}$ values.    ·    ESA / Gaia / DPAC',color=navy,size=9)
fig.savefig('epochs.webp',dpi=145,pil_kwargs={'quality':92})
