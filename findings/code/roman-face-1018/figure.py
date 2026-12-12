"""Plot the extracted series with Matplotlib and Pillow."""
from pathlib import Path
import csv
from datetime import datetime
import math
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

D = Path(__file__).resolve().parent
with (D/"rotation.csv").open() as f:
    rows = [r for r in csv.DictReader(f) if r["quality"]=="AQ_DOF_3" and int(r["stars"])>0]
times = [datetime.fromisoformat(r["timestamp"]) for r in rows]
t = [(v-times[0]).total_seconds() for v in times]
y = [math.degrees(float(r["epsilon_rad"]))*3600000 for r in rows]
fig,axes=plt.subplots(2,1,figsize=(8,6.6),dpi=160)
fig.subplots_adjust(top=.83,bottom=.12,left=.16,right=.95,hspace=.53)
fig.text(.07,.931,"Roman guide telemetry",weight="bold",fontsize=21,color="#162e4b")
fig.text(.07,.88,"Program 1018   /   Visit 29   /   17 November 2026",fontsize=13,color="#425568")
for ax,lo,hi,title in [(axes[0],0,len(y),"Full record"),(axes[1],len(y)//2,len(y),"Second half at a finer scale")]:
    ax.plot(t[lo:hi],y[lo:hi],color="#126c7c",lw=1.3)
    ax.set_xlim(t[lo],t[hi-1])
    ax.set_title(title,loc="left",fontsize=12,weight="bold")
    ax.set_ylabel("F2 rotation (mas)")
    ax.spines[["top","right"]].set_visible(False)
    ax.grid(axis="y",alpha=.25)
axes[0].axvspan(0,t[29],color="#f0aa43",alpha=.32)
axes[0].axvline(t[len(y)//2],ls="--",color="#526884",lw=1)
axes[0].text(.105,.84,"First 30 samples shaded",transform=axes[0].transAxes,fontsize=10)
axes[1].set_xlabel("Seconds from first valid estimate")
fig.canvas.draw()
out=D.parents[1]/"assets"/D.name/"rotation.webp"
out.parent.mkdir(exist_ok=True,parents=True)
Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB").save(out,quality=88)
