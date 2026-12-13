import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
from PIL import Image
import io
names=["1049_1_comp1","1049_1_comp2","1062_3_comp1","1062_3_comp2","1084_4_comp1","1084_4_comp2"]
imgs=[]
for n in names:
    im=Image.open(f"work/muse_deepwidebin/pixel/{n}.png").convert("RGB")
    if im.width>420:  # two-panel stamp: keep F158 (left) panel only
        im=im.crop((0,0,int(im.width*0.49),im.height))
    im.thumbnail((320,320)); imgs.append(im)
cw=max(i.width for i in imgs); ch=max(i.height for i in imgs)
mont=Image.new("RGB",(cw*3,ch*2),"white")
for k,im in enumerate(imgs):
    mont.paste(im,((k%3)*cw+(cw-im.width)//2,(k//3)*ch+(ch-im.height)//2))
buf=io.BytesIO(); mont.save(buf,format="JPEG",quality=85)
open("work/muse_deepwidebin/figs/pixel_montage.jpg","wb").write(buf.getvalue())
print("montage bytes",len(buf.getvalue()))
