"""Coaching references: the image model draws real turned-head views; the rig's turn is checked against them (not used as layers)."""
import subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__)); os.makedirs(f'{W}/coach', exist_ok=True)
PRE = ('Use your built-in image generation tool (not code, not SVG, not PIL drawing) to EDIT the attached image and save the result as the given '
       '1024x1024 PNG path. Do nothing else. Same character, same hand-drawn black marker outline, same flat colours, same size and position on the '
       'canvas, flat pure chroma green (#00FF00) background. The body, wings and legs stay exactly as they are. Change ONLY the head pose: ')
T = {'turn_left': 'the head is turned about 20 degrees toward the LEFT side of the image (a slight three-quarter view), as a round ball-shaped head would look: the eyes, blush, beak and mouth all move toward the left side of the head, the eye closer to the left edge becomes narrower, the beak points slightly left. Keep the eye design (big black pupils, lashes).',
     'turn_right': 'the head is turned about 20 degrees toward the RIGHT side of the image (a slight three-quarter view), as a round ball-shaped head would look: the eyes, blush, beak and mouth all move toward the right side of the head, the eye closer to the right edge becomes narrower, the beak points slightly right. Keep the eye design (big black pupils, lashes).',
     'look_down': 'the head is tilted about 12 degrees downward (nodding), as a round ball-shaped head would look: the eyes, blush, beak and mouth all sit lower on the head, more of the top of the head and the feather tuft is visible. Keep the eye design.'}
def run(n):
    r = subprocess.run(['codex', 'exec', '--sandbox', 'workspace-write', '--skip-git-repo-check', '-i', 'out/master.png', '-'],
                       input=f'{PRE}{T[n]}\n\nOutput file: ./coach/{n}.png\nWhen done print the saved path.\n', text=True, capture_output=True, cwd=W, timeout=900)
    open(f'{W}/coach/{n}.log', 'w').write(r.stdout + r.stderr); return n, os.path.exists(f'{W}/coach/{n}.png')
with ThreadPoolExecutor(3) as ex:
    for res in ex.map(run, sys.argv[1:] or list(T)): print(res, flush=True)
