"""Key the drawn parts (chroma green -> alpha) into layers/, write a rest-pose composite and a contact sheet."""
import numpy as np, json
from pathlib import Path
from PIL import Image
R = Path(__file__).parent; SRC = R/'src/out'; OUT = R/'layers'; OUT.mkdir(exist_ok=True)
NAMES = ['legs','wing_back','body','wing_front','tuft','head','eyes_white','pupils','face','eyes_closed','eyes_happy','mouth_half','mouth_open']
def key(p):
    a = np.array(Image.open(p).convert('RGB').resize((1024,1024), Image.LANCZOS)).astype(np.float32)
    r,g,b = a[...,0],a[...,1],a[...,2]
    spill = g-np.maximum(r,b); alpha = 1-np.clip((spill-20)/110,0,1)
    aa = np.clip(alpha,0.08,1)
    r,g,b = r/aa,(g-(1-alpha)*255)/aa,b/aa
    g = np.where(g>np.maximum(r,b),np.maximum(r,b),g)
    o = np.dstack([r,g,b,alpha*255]).clip(0,255).astype(np.uint8); o[o[...,3]<8]=0
    return o
L = {n:key(SRC/f'{n}.png') for n in NAMES}
L['master'] = key(SRC/'master.png')
if __name__ == '__main__':
    for n,a in L.items(): Image.fromarray(a,'RGBA').save(OUT/f'{n}.png')
    sheet = Image.new('RGB',(5*320,3*320),(255,0,255))
    for i,n in enumerate(['master']+NAMES):
        im = Image.fromarray(L[n],'RGBA').resize((320,320)); sheet.paste(im,((i%5)*320,(i//5)*320),im)
    sheet.save(R/'sheet.png')
    for n in NAMES:
        ys,xs = np.where(L[n][...,3]>60); print(n, xs.min(),xs.max(),ys.min(),ys.max())
