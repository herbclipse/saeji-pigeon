"""Phase 2 art (Codex image tool): season garments, props, expression sheets. Usage: gen2.py [name ...] [--force]"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__))
PRE = ('Use your built-in image generation tool (not code, not SVG, not PIL drawing) to EDIT the attached image and save the result as '
       'the given 1024x1024 PNG path. Do nothing else. Style: the SAME wobbly hand-drawn black marker outline and flat colours as the attached '
       'pigeon mascot (no shading, no gradients). The background and everything that is not requested must be one perfectly flat pure chroma '
       'green (#00FF00). No text, no logos. Do not use green in the drawing. When done print the saved path.')
ITEM = ('Draw ONLY the item described below, positioned and sized exactly as it would be if this pigeon were wearing/using it in this exact pose '
        'and framing (same pixel positions). Do NOT draw the pigeon: no head, face, body, wings or legs; everything that is not the item is '
        'chroma green. The item must be complete (also the parts the pigeon would hide), with black outlines and flat colours.\n\nItem: ')
GARMENT = ('a garment worn on the round BODY only (the light grey torso below the head): it wraps the upper part of the body from just under '
           'the head down to about the middle of the belly, following the round body outline on both sides, and is drawn complete also where '
           'the wings would cover it. Nothing on the head, wings or legs. Garment: ')
FACE = ('Change ONLY the facial expression as described, then keep ONLY these features floating on chroma green at the SAME positions and '
        'sizes: the two eyes and the mouth under the beak, plus any tears or marks described. REMOVE everything else: the head shape and its '
        'outline, the feather tuft, the blush dots, the mole, the BEAK, the body, wings and legs all become chroma green.\n\nExpression: ')
T = {
 'outfit_spring': ITEM + GARMENT + 'a pastel pink short cape (capelet) with a round white collar and a small yellow flower brooch at the centre front.',
 'outfit_summer': ITEM + GARMENT + 'a white sailor collar with a sky-blue stripe along its edge and a small red neckerchief knot at the centre front, over a light blue sleeveless top.',
 'outfit_autumn': ITEM + GARMENT + 'a warm brown knitted vest with a V neck, cable-knit lines, and a mustard yellow collar.',
 'outfit_winter': ITEM + GARMENT + 'a thick red knitted scarf wrapped around the neck (just under the head) with one scarf end with fringe hanging down the front, over a cream white fluffy poncho.',
 'prop_glasses': ITEM + 'a pair of round black-rimmed glasses worn on the face: the two round rims centred on the two eyes and a little bigger than them, a short bridge between them over the top of the beak. Lenses are EMPTY (chroma green shows through), only the frame is drawn.',
 'prop_cat': ITEM + 'a pair of cat ears worn on top of the head as a headband accessory: two white triangular ears with pink inner ear, one on the upper left and one on the upper right of the head, left and right of the feather tuft, each standing on the head outline.',
 'prop_ribbon': ITEM + 'one cute pink ribbon bow with a darker pink knot and two short tails, worn on the upper right side of the head (right side of the image), on the head outline next to the feather tuft.',
 'prop_mic': ITEM + 'a studio condenser microphone with a round pop filter on a short desk stand, standing in the lower left corner of the picture (left of the pigeon, not overlapping the head), pointing toward the beak. Dark grey body, silver mesh head, pink pop-filter ring.',
 'prop_desk': ITEM + 'the front edge of a light wooden desk along the bottom of the picture (the bottom 17 percent of the image height, full width), with a white keyboard with pastel pink keys in the middle and a small pink mug at the right. Nothing above the desk.',
 'expr_angry': FACE + 'angry: both eyes open but with the upper lid cutting straight and slanted down toward the beak across each eye (angry half-moon eyes, pupils visible), a small tight frowning mouth, and a small red comic anger vein mark above the right eye.',
 'expr_cry': FACE + 'crying: both eyes open and glossy with big wobbly highlights, a big light-blue tear drop at the lower outer edge of each eye and a light-blue tear stream running down below each eye, and a small trembling wavy mouth.',
 'expr_shock': FACE + 'shocked: both eyes opened wide as big white circles with tiny black dot pupils in the centre, a small rounded open mouth (O shape) under the beak, and three short vertical blue gloom lines above the left eye.',
 'expr_heart': FACE + 'love-struck: each eye is a big glossy pink heart with a white highlight instead of the eyeball (same position, a bit larger than the eye), and a small happy open smiling mouth under the beak.',
 'expr_happy': FACE + 'happy: both eyes closed into thick black upward-curving happy arcs (^ ^) with lashes at the outer corners, and a small happy open smiling mouth (a D shape turned sideways, dark red-brown inside) under the beak.',
}
def run(n):
    if os.path.exists(f'{W}/out/{n}.png') and '--force' not in sys.argv: return n, 'cached'
    r = subprocess.run(['codex', 'exec', '--sandbox', 'workspace-write', '--skip-git-repo-check', '-i', 'out/master.png', '-'],
                       input=f'{PRE}\n\nOutput file: ./out/{n}.png\n\nEdit request: {T[n]}\n', text=True, capture_output=True, cwd=W, timeout=900)
    open(f'{W}/out/{n}.log', 'w').write(r.stdout + r.stderr)
    return n, os.path.exists(f'{W}/out/{n}.png')
names = [a for a in sys.argv[1:] if not a.startswith('--')] or list(T)
with ThreadPoolExecutor(7) as ex:
    for res in ex.map(run, names): print(res, flush=True)
