/* Sky plate from calibrated HST SCI arrays. Call plotVisit(canvas, year, data, calibration).
   North up, east left on the 2003 grid. Same 2.1 arcsec field and stretch for all dates.
   No star removal or inpainting. */
function plotVisit(canvas, year, data, calibration){
  const [k,m]=[year,calibration[year]], grid=data[k+'_field'],reg=data[k+'_reg'];
  const w=canvas.width,h=canvas.height,ctx=canvas.getContext('2d'),out=ctx.createImageData(w,h);
  const cx=m.x+reg[0][0],cy=m.y+reg[0][1];
  const scale=10**(.4*(23.90-m.zp_AB))*Math.abs(reg[1][0]*reg[2][1]-reg[1][1]*reg[2][0]);
  for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const x=((i+.5)/w-.5)*42,y=(.5-(j+.5)/h)*42;
    const u=30+cx-Math.round(cx)+x*reg[1][0]+y*reg[2][0];
    const v=30+cy-Math.round(cy)+x*reg[1][1]+y*reg[2][1];
    const a=Math.floor(u),b=Math.floor(v),f=u-a,g=v-b;
    const z=(1-g)*((1-f)*grid[b][a]+f*grid[b][a+1])+g*((1-f)*grid[b+1][a]+f*grid[b+1][a+1]);
    const val=Math.round(255*Math.asinh((z*scale-.100)*10)/Math.asinh(8));
    const p=(j*w+i)*4;
    out.data[p]=out.data[p+1]=out.data[p+2]=val;
    out.data[p+3]=255;
  }
  ctx.putImageData(out,0,0);
}
