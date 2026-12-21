"""Write a portable offline comparison tool for the equilibrium calculations."""

import pandas as pd
from pathlib import Path

df = pd.read_csv("equilibrium.csv")
df["key"] = df.Av.astype(str)
x = pd.read_csv("residual_models.csv")
x["key"] = "match"
allmodels = pd.concat([df, x], ignore_index=True)
html = """<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>HSC 44261340 | Which measurements could distinguish a survivor?</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f7f9fc;color:#122943;font:16px/1.52 system-ui,sans-serif}main{max-width:1060px;padding:36px 24px;margin:auto}
h1{font-size:clamp(26px,4.5vw,40px);line-height:1.18;letter-spacing:-.035em;margin:10px 0}header p{max-width:860px;font-size:18px}
h2{font-size:22px;margin:24px 0 8px}small,aside,p{color:#405971}aside{font-size:14px}
a,summary{color:#065d6a}summary{cursor:pointer;font-weight:650;padding:12px 0}
small{letter-spacing:.1em;text-transform:uppercase;font-weight:650}section{background:white;border:1px solid #d7e1e8;border-radius:12px;margin:17px 0;padding:20px}
select,button{font:inherit;font-size:15px;background:white;color:#122943;border:1px solid #b3c4d0;border-radius:6px;padding:9px;width:100%;margin:4px 0}button{cursor:pointer;border-color:#00776e;color:#006359}button:hover,button.active{color:white;background:#006359}
.form{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(164px,1fr))}label{font-size:14px;font-weight:600}section>h2{margin-top:0}
#stat{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-top:15px}#stat strong{display:block;font-size:20px}
.row{display:grid;grid-template-columns:62px minmax(80px,1fr) 87px;align-items:center;margin:10px 0;font-size:14px}
.row b{text-align:right;font-variant-numeric:tabular-nums}.bar{background:#f0f4f8;height:18px;border-radius:4px}.bar div{height:100%;background:#00776e;border-radius:4px}
#chart{padding:12px 0}#info{border-left:4px solid #c65c35;padding-left:14px;margin-bottom:0}
table{border-collapse:collapse;text-align:right;width:100%;font-variant-numeric:tabular-nums;font-size:15px}
th,td{border-bottom:1px solid #e1e9ef;padding:9px 6px}th:first-child,td:first-child{text-align:left}img{width:100%;height:auto}
@media(max-width:600px){main{padding:14px 11px}section{padding:12px}.form{grid-template-columns:1fr 1fr}table{font-size:12px}.form button{font-size:13px}th,td{padding:7px 3px}select{font-size:13px}}
</style><main>
<header><small>NGC 3621 &nbsp; / &nbsp; HSC 44261340 &nbsp; / &nbsp; 19 December 2026</small>
<h1>Could the star still be shining?</h1>
<p>Hubble measured a 32-fold fade. A faint peak remains, and Webb sees warm emission nearby. Each scenario below keeps the star shining and fits the two Webb fluxes. Use the other observations to challenge it.</p></header>
<a href="https://skydex.org/ngc-3621-hsc-44261340-fade#followup-faint-counterpart-and-motion">See the measurements and telescope images on Skydex</a>
<section><h2>Choose a scenario</h2>
<div class="form"><button id="visible">Star supplies the faint peak</button><button id="hidden">Star hidden behind thicker dust</button></div>
<p id="explain"></p>
<div class="form">
<label>Star · K / solar luminosities<select id="star"><option value="45000">2,450 / 45,000</option><option value="39000">2,450 / 39,000</option><option value="50000">2,450 / 50,000</option><option value="60000">3,000 / 60,000</option><option value="80000">3,500 / 80,000</option></select></label>
<label>Dust launch year<select id="event"><option>2008</option><option>2004.6</option><option>2006</option><option>2010</option><option>2011</option><option>2012</option><option>2012.75</option><option value="0">Fixed screen</option></select></label>
<label>Visual extinction in 2024<select id="av"><option value="match">Fit 3.12% in I</option>OPTIONS</select></label>
<label>Opacity exponent<select id="slope"><option>1</option><option>1.5</option><option>2</option></select></label>
<label>Webb fluxes · μJy<select id="webb"><option value="8.18">8.18 / 23.75</option><option value="8.6">8.60 / 30.98</option></select></label>
</div><div id="stat"></div>
<p id="info"></p>
</section>
<section><h2>Check against the archive</h2>
<table><thead><tr><th>Quantity</th><th>Observed</th><th>Model</th></tr></thead><tbody id="diagnostic"></tbody></table>
<p>Positive Spitzer differences mean fading. The 2014–15 to 2016–19 signal is weak. Scatter among control positions is about 1–2 μJy per band in the larger aperture. The flux ranges summarize different measurement choices.</p>
<aside>The optical and near-infrared ratios include residual light from the surrounding field. A lower prediction can leave light for a neighbor, companion, scattered light or other emission.</aside>
</section>
<section><h2>What could Webb see?</h2>
<div class="form"><label>Prediction date<select id="year"><option value="now">December 2026</option><option value="F">June 2024</option><option value="N">June 2028</option></select></label><p>Flux densities in microjanskys. All bars use a linear scale from zero to 40 μJy.</p></div>
<div id="chart" aria-live="polite"></div>
<aside>These are model predictions. Only the two longer wavelengths in June 2024 have measurements for this fit. Thin dust lets near-infrared light through, while high extinction can hide even a luminous star.</aside></section>
<p>For comparison, a single warm blackbody fitted to the June 2024 aperture fluxes would give about 0.47 μJy in F444W and less than 0.001 μJy in F200W at that epoch.</p>
<h2>How to read this experiment</h2>
<p>All models assume 6.64 Mpc. The opacity varies as wavelength raised to the negative of the selected exponent. We let dust cover part of the sky around the star, including our view, and balance absorbed and emitted power. In the expanding models, radius increases linearly with time and optical depth declines as inverse radius squared. The displayed mass assumes 100 cm²/g at visual wavelengths for gas and dust combined.</p>
<p>These are simplified tests of survival. They omit scattering, real dust features, detailed radiative transfer and stellar variability. The selected early star is a hypothesis. A grid entry can disagree with the early colors or be physically implausible. The number of matching entries does not measure the odds of survival.</p>
<a href="https://skydex.org/ngc-3621-hsc-44261340-fade#followup-dust-survival-predictions">Published Skydex follow-up</a> · Joshua Wolk · HSC 44261340
</main>
<script>
const table=MODEL_DATA;
const rows=table.data.map(row=>Object.fromEntries(table.columns.map((col,i)=>[col,row[i]])));
const el=id=>document.getElementById(id), fmt=(v,n=2)=>v.toFixed(n), low=v=>v<.001?'&lt;0.001':v<.1?fmt(v,3):fmt(v);
function render(){
const v=id=>el(id).value, x=rows.find(r=>r.Lstar===+v('star')&&r.event===+v('event')&&r.p===+v('slope')&&r.F77===+v('webb')&&r.key===v('av'));
const match=v('av')==='match';
el('visible').classList.toggle('active',match);el('hidden').classList.toggle('active',v('av')==='20');
el('explain').textContent=match?'Set the optical depth so that direct light from a survivor accounts for all the faint 2023 peak. The Spitzer trend is a separate test.':'Set the extinction independently and check how much optical light the star would contribute. Both Webb fluxes set the dust temperature and covering fraction.';
el('stat').innerHTML=[['Extinction',fmt(x.Av,1)+' mag'],['Temperature',fmt(x.Tdust,0)+' K'],['Sky covered',fmt(100*x.covering,1)+'%'],['Radius',fmt(x.R_AU,0)+' AU'],['Speed',x.event?fmt(x.km_s,0)+' km/s':'Fixed'],['Total mass',fmt(x.mass_Msun,3)+' M☉']].map(([k,a])=>'<aside>'+k+'<strong>'+a+'</strong></aside>').join('');
let msg=[];
if(x.I23>.05)msg.push('The star would be too bright in the 2023 Hubble image.');
if(x.K13>.30)msg.push('This predicts substantial near-infrared light in January 2013.');
if(x.T13>1500)msg.push('The modeled dust would be very hot in 2013. Dust survival needs checking.');
if(x.km_s>500)msg.push('The required expansion speed exceeds 500 km/s.');
if(x.tail36<-.2&&x.tail45<-.2)msg.push('The model brightens in both Spitzer bands while the data weakly favor fading.');
if(x.drop36<5||x.drop45<4)msg.push('The predicted earlier Spitzer fade is small.');
if(!msg.length)msg.push('Check the observed flux changes below. Agreement here still leaves other explanations open.');
el('info').textContent=msg.join(' ');
el('diagnostic').innerHTML=[['Hubble I · 2023 / 2003','3.1%',low(100*x.I23)+'%'],['Kₛ · 2013 / 2004','11–21%',low(100*x.K13)+'%'],['3.6 μm · 2004 minus late','7.7–11.9 μJy',fmt(x.drop36)+' μJy'],['4.5 μm · 2004 minus late','7.9–11.0 μJy',fmt(x.drop45)+' μJy'],['3.6 μm · 2014–15 minus 2016–19','1.1–1.4 μJy',fmt(x.tail36)+' μJy'],['4.5 μm · 2014–15 minus 2016–19','1.1–1.4 μJy',fmt(x.tail45)+' μJy']].map(([a,b,c])=>'<tr><td>'+a+'</td><td>'+b+'</td><td>'+c+'</td></tr>').join('');
el('chart').innerHTML=['200','444','77','21'].map((k,i)=>{let f=x[v('year')+k];return '<div class="row"><span>'+['2.0 μm','4.4 μm','7.7 μm','21 μm'][i]+'</span><div class="bar"><div style="width:'+Math.min(100,100*f/40)+'%"></div></div><b>'+low(f)+'</b></div>'}).join('');
}
el('visible').onclick=()=>{el('av').value='match';render()};el('hidden').onclick=()=>{el('av').value='20';render()};document.querySelectorAll('select').forEach(s=>s.onchange=render);render()
</script></html>"""
columns = "Lstar event p F77 key Av Tdust covering R_AU km_s mass_Msun I23 K13 T13 tail36 tail45 drop36 drop45 F200 F444 F21 now200 now444 now77 now21 N200 N444 N77 N21".split()
html = html.replace(
    "OPTIONS",
    "".join(f'<option value="{v}">{v} mag</option>' for v in sorted(df.Av.unique())),
).replace(
    "MODEL_DATA",
    allmodels[columns].to_json(orient="split", index=False, double_precision=5),
)
Path("explorer.html").write_text(html, encoding="utf-8")
