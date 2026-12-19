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
# ---- phase 2 art: season garments, props, expression sheets (eyes+marks / mouth split by position) ----
from build import key
SRC = R/'src/out'
for n in ('outfit_spring','outfit_summer','outfit_autumn','outfit_winter','prop_glasses','prop_cat','prop_ribbon','prop_mic','prop_desk'):
    if (SRC/f'{n}.png').exists(): layers[n] = key(SRC/f'{n}.png')
def split_expr(a):
    lab, _ = ndi.label(a[...,3] > 40); eyes, mouth = np.zeros_like(a), np.zeros_like(a)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = lab == i; ys, xs = np.where(m)
        if m.sum() < 12: continue
        (mouth if (455 < xs.mean() < 565 and ys.mean() > 525 and ys.min() > 500) else eyes)[m] = a[m]
    return eyes, mouth
for e in ('angry','cry','shock','heart','happy'):
    if not (SRC/f'expr_{e}.png').exists(): continue
    eyes, mouth = split_expr(key(SRC/f'expr_{e}.png'))
    if e == 'happy':
        if (mouth[...,3] > 40).sum() > 60: layers['mouth_smile'] = mouth
        continue
    layers[f'expr_{e}'] = eyes
    if (mouth[...,3] > 40).sum() > 60: layers[f'expr_{e}_mouth'] = mouth
# ---- plumage styles: the flat fill of each plumage part is rescaled to the style's colour (ink stays dark) ----
STYLED = ['wing_back','body','wing_front','tuft','head']
STYLES = {'base': None, 'white': dict(head=(250,250,252), body=(255,255,255)), 'sparrow': dict(head=(176,122,82), body=(243,227,200)), 'crow': dict(head=(84,80,98), body=(146,143,158))}
def recolor(a, target):
    rgb = a[...,:3].astype(np.float32); lum = rgb.mean(axis=2); m = (a[...,3] > 200) & (lum > 110)
    med = np.median(rgb[m], axis=0); out = a.copy()
    k = np.clip((lum - 40) / 60, 0, 1)[..., None]                     # ink (dark) keeps its colour, fill takes the ratio
    out[...,:3] = np.clip(rgb * (1 - k) + rgb * (np.array(target) / med) * k, 0, 255).astype(np.uint8)
    return out
meta = {}
def crop_save(a, path, nme):
    ys, xs = np.where(a[...,3] > 40); x0, x1, y0, y1 = max(0,int(xs.min())-4), min(1024,int(xs.max())+5), max(0,int(ys.min())-4), min(1024,int(ys.max())+5)
    if nme in meta: m = meta[nme]; x0, y0, x1, y1 = m['x'], m['y'], m['x']+m['w'], m['y']+m['h']
    else: meta[nme] = dict(x=x0, y=y0, w=x1-x0, h=y1-y0)
    path.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(a[y0:y1, x0:x1], 'RGBA').save(path)
import shutil
for f in OUT.glob('*.png'): f.unlink()
styled = {}
for st, col in STYLES.items():
    styled[st] = {n: (layers[n] if col is None else recolor(layers[n], col['head'] if n in ('head','tuft') else col['body'])) for n in STYLED}
    for n in STYLED: crop_save(styled[st][n], OUT/st/f'{n}.png', n)
for nme, a in layers.items():
    if nme not in STYLED: crop_save(a, OUT/f'{nme}.png', nme)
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

# ---- reference pictures + PSD per style ----
ORDER = ['legs','wing_back','body','outfit_spring','outfit_summer','outfit_autumn','outfit_winter','wing_front','prop_cat','tuft','head','prop_ribbon','blush','eyes_white','pupils','eye_line',
         'eyes_closed','eyes_happy','expr_angry','expr_cry','expr_shock','expr_heart','mouth_closed','mouth_half','mouth_open','mouth_smile',
         'expr_angry_mouth','expr_cry_mouth','expr_shock_mouth','expr_heart_mouth','beak','prop_glasses','prop_mic','prop_desk']
VISIBLE = ['legs','wing_back','body','wing_front','tuft','head','blush','eyes_white','pupils','eye_line','mouth_closed','beak']
import pytoshop
from pytoshop import layers as psd_layers
def save_psd(ld, path):
    psd = pytoshop.PsdFile(num_channels=4, height=1024, width=1024, color_mode=pytoshop.enums.ColorMode.rgb); recs = []
    for name, a in ld.items():
        ys, xs = np.where(a[...,3] > 0); top, left, bottom, right = int(ys.min()), int(xs.min()), int(ys.max())+1, int(xs.max())+1
        c = a[top:bottom, left:right]; comp = pytoshop.enums.Compression.raw
        ch = {0: psd_layers.ChannelImageData(image=c[:,:,0], compression=comp), 1: psd_layers.ChannelImageData(image=c[:,:,1], compression=comp),
              2: psd_layers.ChannelImageData(image=c[:,:,2], compression=comp), -1: psd_layers.ChannelImageData(image=c[:,:,3], compression=comp)}
        recs.append(psd_layers.LayerRecord(top=top, left=left, bottom=bottom, right=right, name=name, channels=ch, opacity=255, visible=name in VISIBLE))
    psd.layer_and_mask_info.layer_info.layer_records = recs
    with open(path, 'wb') as f: psd.write(f)
(R/'psd').mkdir(exist_ok=True); (R/'reference').mkdir(exist_ok=True)
for st in STYLES:
    ld = {n: (styled[st][n] if n in STYLED else layers[n]) for n in ORDER if n in layers or n in STYLED}
    save_psd(ld, R/'psd'/f'{st}.psd')
    c = Image.new('RGBA', (1024,1024), (255,255,255,255))
    for n in VISIBLE: c.alpha_composite(Image.fromarray(ld[n], 'RGBA'))
    c.convert('RGB').save(R/'reference'/f'{st}.png')
print('layers', len(layers), 'psd', [p.name for p in (R/'psd').glob('*.psd')])
