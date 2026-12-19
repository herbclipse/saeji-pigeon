"""Final rig layers from the keyed parts: split the floating face features by connected component, write layers/, rig.js anchors, rest composite + diff vs master."""
import numpy as np, json
from pathlib import Path
from PIL import Image
from scipy import ndimage as ndi
from build import L, R
OUT = R/'rig'; OUT.mkdir(exist_ok=True)
face = L['face']; lab, n = ndi.label(face[...,3] > 40)
comp = {k: np.zeros_like(face) for k in ('blush','beak','mouth_closed')}
info = []
for i, sl in enumerate(ndi.find_objects(lab), 1):
    m = lab == i; ys, xs = np.where(m); cx, cy, area = xs.mean(), ys.mean(), m.sum()
    if area < 12: continue
    info.append((round(cx), round(cy), int(area)))
    if cy < 460 and area > 1500: continue                      # eyes: taken from eyes_white + pupils instead
    k = 'beak' if (440 < cx < 580 and area > 1500) else 'mouth_closed' if (470 < cx < 560 and cy > 520) else 'blush'
    comp[k][m] = face[m]
print(info)
ew = L['eyes_white'].astype(np.float32); lum = ew[...,:3].mean(axis=2)
wh = np.clip((lum-90)/110, 0, 1) * (ew[...,3]/255)                      # white interior of the eyeball (soft edge)
eye_fill = np.dstack([np.full_like(lum,255)]*3 + [wh*255]).astype(np.uint8)
eye_line = np.dstack([ew[...,0], ew[...,1], ew[...,2], (1-np.clip((lum-90)/110,0,1))*ew[...,3]]).astype(np.uint8)
layers = dict(eye_fill=eye_fill, eye_line=eye_line, legs=L['legs'], wing_back=L['wing_back'], body=L['body'], wing_front=L['wing_front'], tuft=L['tuft'], head=L['head'],
              blush=comp['blush'], eyes_white=L['eyes_white'], pupils=L['pupils'], eyes_closed=L['eyes_closed'], eyes_happy=L['eyes_happy'],
              beak=comp['beak'], mouth_closed=comp['mouth_closed'], mouth_half=L['mouth_half'], mouth_open=L['mouth_open'])
meta = {}
for nme, a in layers.items():
    ys, xs = np.where(a[...,3] > 40); x0, x1, y0, y1 = int(xs.min())-4, int(xs.max())+5, int(ys.min())-4, int(ys.max())+5
    Image.fromarray(a[y0:y1, x0:x1], 'RGBA').save(OUT/f'{nme}.png'); meta[nme] = dict(x=x0, y=y0, w=x1-x0, h=y1-y0)
# eye centres (per side) from the whites
w = L['eyes_white'][...,3] > 40
for side, sl in (('L', slice(0,512)), ('R', slice(512,1024))):
    m = np.zeros_like(w); m[:, sl] = w[:, sl]; ys, xs = np.where(m)
    meta[f'eye{side}'] = dict(cx=float(xs.mean()), cy=float(ys.mean()), x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()))
# pupils: drawn in place by the image model (checked by overlay on the master); centre per eye for the gaze transform
for side, sl, sgn in (('L', slice(0,512), 1), ('R', slice(512,1024), -1)):
    one = np.zeros_like(L['pupils']); one[:, sl] = L['pupils'][:, sl]; ys, xs = np.where(one[...,3] > 60)
    meta['eye'+side].update(pdx=1*sgn, pdy=0, psc=1.0, pcx=float(xs.mean()), pcy=float(ys.mean()))
(OUT/'rig.js').write_text('window.RIG = ' + json.dumps(meta, indent=1) + ';\n')
order = ['legs','wing_back','body','wing_front','tuft','head','blush','eyes_white','beak','mouth_closed']
c = Image.new('RGBA', (1024,1024), (0,255,0,255))
for nme in order: c.alpha_composite(Image.fromarray(layers[nme], 'RGBA'))
m = Image.new('RGBA', (1024,1024), (0,255,0,255)); m.alpha_composite(Image.fromarray(L['master'], 'RGBA'))
A, B = np.array(c.convert('L')).astype(int), np.array(m.convert('L')).astype(int)
ink = lambda g: g < 60
ia, ib = ink(A), ink(B); near = ndi.binary_dilation(ia, iterations=3)
print('master ink within 3px of composite ink: %.1f%%' % (100*(ib & near).sum()/ib.sum()), ' abs diff>60 px:', int((abs(A-B) > 60).sum()))
s = Image.new('RGB', (2048,1024)); s.paste(m.convert('RGB'), (0,0)); s.paste(c.convert('RGB'), (1024,0)); s.save(R/'rest_cmp.png')
