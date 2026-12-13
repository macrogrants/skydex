import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
from PIL import Image, ImageDraw
import io
names=["1049_1 comp1","1049_1 comp2","1062_3 comp1","1062_3 comp2","1084_4 comp1","1084_4 comp2"]
files=["1049_1_comp1","1049_1_comp2","1062_3_comp1","1062_3_comp2","1084_4_comp1","1084_4_comp2"]
imgs=[]
for n in files:
    im=Image.open(f"work/muse_deepwidebin/pixel/{n}.png").convert("RGB")
    if im.width>420: im=im.crop((0,0,int(im.width*0.49),im.height))
    im=im.crop((0,int(im.height*0.21),im.width,im.height))
    im.thumbnail((320,320)); imgs.append(im)
cw=max(i.width for i in imgs); ch=max(i.height for i in imgs)+22
mont=Image.new("RGB",(cw*3,ch*2),"white"); dr=ImageDraw.Draw(mont)
for k,im in enumerate(imgs):
    x=(k%3)*cw; y=(k//3)*ch
    dr.text((x+6,y+4),names[k],fill="black")
    mont.paste(im,(x+(cw-im.width)//2,y+22))
buf=io.BytesIO(); mont.save(buf,format="JPEG",quality=85)
open("work/muse_deepwidebin/figs/pixel_montage.jpg","wb").write(buf.getvalue())
print("montage2 bytes",len(buf.getvalue()))
