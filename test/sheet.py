from PIL import Image
import sys
D = sys.argv[1] if len(sys.argv) > 1 else 'test/shots'
n=['rest','yawL','yawR','combo','downTalk','up','half','open','openWide','blink','winkL','winkR','happy','angry','cry','shock','heart','sleep','angryL','cryR','hop','wave',
   'spring','summer','autumn','winter','white','sparrow','crow','props','propsL','propsR','tint','transparent']
s=Image.new('RGB',(6*340,6*340),'white')
for i,k in enumerate(n): s.paste(Image.open(f'{D}/{k}.png').convert('RGB').resize((340,340),Image.LANCZOS),((i%6)*340,(i//6)*340))
s.save('test/sheet.png')
z=Image.new('RGB',(6*400,2*340))
for i,k in enumerate(['happy','angry','cry','shock','heart','sleep','winkL','winkR','angryL','cryR','propsL','propsR']): z.paste(Image.open(f'{D}/{k}.png').convert('RGB').crop((250,170,770,612)).resize((400,340),Image.LANCZOS),((i%6)*400,(i//6)*340))
z.save('test/expr.png')
