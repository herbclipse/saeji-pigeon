"""Draw each rig part of the pigeon separately with the Codex CLI image tool. Usage: gen.py [name ...] [--force]"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__))
PRE = ('Use your built-in image generation tool (not code, not SVG, not PIL drawing) to EDIT the attached image and save the result as '
       'the given 1024x1024 PNG path. Do nothing else. This is one part layer for a 2D puppet rig of this hand-drawn pigeon mascot: keep the '
       'SAME framing, scale and pixel positions on the canvas, the SAME wobbly black marker outline weight and the SAME flat colours as the '
       'attached image (no shading, no gradients). The background and everything that is not the requested part must be one perfectly flat '
       'pure chroma green (#00FF00). No text, no extra objects. Do not use green in the drawing. When done print the saved path.')
FACE = ('Keep ONLY the facial features floating on chroma green, at exactly the same positions and sizes: {what}. REMOVE the head shape '
        '(the purple-grey head fill and its outline become chroma green), the feather tuft, the body, wings and legs.')
T = {
 'body': 'Keep ONLY the light grey round body (torso/belly) as ONE complete closed egg-like shape with black outline and flat light grey fill: also draw the parts that the head, the two wings and the legs were covering (the top of the body continues up as a rounded shoulder dome under where the head was; the belly is plain where the wing was). REMOVE the head, tuft, face, both wings and both legs entirely (chroma green).',
 'wing_front': 'Keep ONLY the wing on the LEFT side of the image, the one held across the belly like a pointing hand with the dark stripes near its outer end and the scalloped feather tips. Draw it as one complete closed shape with black outline and the same light grey fill, at the same position and size. REMOVE everything else: head, tuft, face, body, the other wing and legs become chroma green.',
 'wing_back': 'Keep ONLY the small wing on the RIGHT side of the image that hangs down at the side of the body (with its dark stripe and feather tips). Complete it as one closed shape with black outline and light grey fill, including the inner part the body was covering (extend it a little toward the body centre with a rounded edge). REMOVE everything else: head, tuft, face, body, the other wing and legs become chroma green.',
 'legs': 'Keep ONLY the two thin pink-red legs with their feet, same position and size, each leg extended a little upward (about 40 pixels longer at the top, straight) as it would continue hidden inside the body. REMOVE everything else: head, tuft, face, body and both wings become chroma green.',
 'head': 'Keep ONLY the purple-grey head as ONE complete closed blob with black outline and the same flat purple-grey fill: a full rounded shape, closed and smooth across the top where the feather tuft was attached, and closed along the bottom edge. The face must be BLANK: remove the eyes, lashes, blush dots, mole, beak and mouth line (plain purple-grey there). REMOVE the feather tuft on top, the body, both wings and both legs entirely (chroma green).',
 'tuft': 'Keep ONLY the three-lobed feather tuft (crest) from the top of the head, with its black outline, purple-grey fill and small light highlights, same position and size. Extend its base downward about 40 pixels as a narrowing rounded root that would be hidden behind the head. REMOVE the head, face, body, wings and legs entirely (chroma green).',
 'face': FACE.format(what='both eyes complete (white eyeballs with black outline, big black pupils with white highlights, lashes), the pink blush dots, the small mole, the dark grey beak, and the small frowning mouth line under the beak'),
 'eyes_white': FACE.format(what='ONLY the two eyeballs WITHOUT pupils: each eye is an empty pure white ball with its black outline and its lashes, the black pupils and their highlights erased (plain white inside). Nothing else: no blush, no mole, no beak, no mouth'),
 'pupils': 'Keep ONLY the two black pupils with their white oval highlights, floating on chroma green. Each pupil is a solid black oval: do NOT move, centre or resize it; it stays exactly where it is in the image (the left pupil sits toward the RIGHT side of its eyeball, the right pupil sits toward the LEFT side of its eyeball, both looking toward the beak), and the white highlight stays at exactly the same place inside it. Where a pupil touches the black eye outline, finish it as a complete smooth oval. REMOVE the white of the eyes (the white crescents become chroma green), the black eye outlines, the lashes, blush, mole, beak, mouth, head, tuft, body, wings and legs.',
 'eyes_closed': FACE.format(what='ONLY the two eyes, redrawn CLOSED in a relaxed neutral blink: each eye is one thick black downward-curving line (like a sleeping eye, a shallow U shape) as wide as the original eye, centred where the eye was, with the same lashes at the outer corner. No whites, no pupils, no blush, no mole, no beak, no mouth'),
 'eyes_happy': FACE.format(what='ONLY the two eyes, redrawn as happy closed smiling eyes: each eye is one thick black upward-curving arc (an upside-down U, like ^ ^) as wide as the original eye, centred where the eye was, with the same lashes at the outer corner. No whites, no pupils, no blush, no mole, no beak, no mouth'),
 'mouth_half': FACE.format(what='ONLY the mouth under the beak, redrawn slightly OPEN as if talking quietly: a small rounded open mouth (black outline, dark red-brown inside), about the same width as the original mouth line and about 22 pixels tall, centred where the mouth line was. No eyes, no blush, no mole, no beak'),
 'mouth_open': FACE.format(what='ONLY the mouth under the beak, redrawn wide OPEN as if talking loudly: a rounded open mouth (black outline, dark red-brown inside with a small pink tongue at the bottom), a little wider than the original mouth line and about 48 pixels tall, its top edge where the mouth line was. No eyes, no blush, no mole, no beak'),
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
