"""Make the fixed-field HST comparison figure from the measured images."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from acquire import ROOT, NORTH, SCALE
from motion import C, J, on_grid, patch, smooth


def render(result, raw, jet):
    paper = Image.new('RGB',(1200,1338),'#080f19')
    draw = ImageDraw.Draw(paper)
    def text(x,y,s,size,fill='#f2f6fb',anchor='la'):
        draw.text((x,y),s,font=ImageFont.load_default(size=size),fill=fill,anchor=anchor)
    text(39,25,'HH 399    /    Two features moving apart',47)
    text(41,90,'HUBBLE     /     FIXED SKY WINDOWS                                      NORTH UP     /     EAST LEFT',23,'#afc0cf')
    xs = [40,418,796]
    for x,year in zip(xs,['1997','2008','2026']):
        text(x+182,135,year,36,anchor='ma')
    rows = [('Northern jet    /    [S II]', jet['S'], on_grid(J,NORTH), result['geometry']['north_arcsec']['norm']),
            ('Southern arc    /    [S II]', raw['S'], on_grid(C), None),
            ('Southern arc    /    H-alpha', raw['H'], on_grid(C), None)]
    for i,(label,planes,point,shift) in enumerate(rows):
        y=197+351*i
        if i:
            band='S' if i==1 else 'H'
            shift=np.linalg.norm(result['lines'][band]['pairs']['97_26']['dxy'])*SCALE
        tone='#9ddffb' if i==2 else '#ffca87'
        text(41,y,label,31,tone)
        text(1160,y,f'{shift:.2f} arcsec  '+('NE' if i==0 else 'SW'),31,anchor='ra')
        for j,(x,image) in enumerate(zip(xs,planes)):
            light=smooth(image,j==2) if i else image
            # 73 x 57 reference pixels; fixed crop, no tracking of the features.
            crop=patch(light,point,36)[8:65][::-1]
            lo,hi=np.percentile(crop,[2,99.9])
            z=np.clip((crop-lo)/(hi-lo),0,1)
            stops=[(7,12,21),(16,91,138),(113,205,247),(255,255,255)] if i==2 else [
                   (7,12,21),(116,52,32),(250,158,65),(255,250,222)]
            rgb=np.stack([np.interp(z,[0,.36,.72,1],v) for v in zip(*stops)],axis=2)
            im=Image.fromarray(np.uint8(rgb)).resize((365,285),Image.Resampling.BICUBIC)
            top=y+46
            paper.paste(im,(x,top))
            for xx in [x,x+333]:
                draw.line((xx,top+142,xx+31,top+142),fill='white',width=3)
            if j==0:
                draw.line((x+16,top+258,x+16+round(5/SCALE),top+258),fill='white',width=5)
                text(x+16,top+220,'1 arcsec',22)
    text(40,1262,'Ticks stay at the 1997 box centers.  Each panel spans 3.32 arcsec.',26)
    text(40,1300,'Local contrast per panel.   NASA / ESA HST     WFPC2 + WFC3     MAST',22,'#afc0cf')
    paper.save(ROOT/'pair.webp',quality=88,method=6)
