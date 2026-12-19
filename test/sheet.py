from PIL import Image
n=['rest','yawL','yawR','combo','up','half','open','blinkMid','blink','happy','happyTalk','hop','wave']
s=Image.new('RGB',(5*400,3*400),'white')
for i,k in enumerate(n): s.paste(Image.open(f'test/shots/{k}.png').convert('RGB').resize((400,400),Image.LANCZOS),((i%5)*400,(i//5)*400))
s.save('test/sheet.png')
z=Image.new('RGB',(4*500,2*500))
for i,k in enumerate(['rest','yawL','yawR','combo','open','blinkMid','happy','happyTalk']): z.paste(Image.open(f'test/shots/{k}.png').convert('RGB').crop((260,90,760,590)),((i%4)*500,(i//4)*500))
z.save('test/zoom.png')

m=Image.open('layers/master.png').convert('RGBA'); bg=Image.new('RGBA',m.size,(0,255,0,255)); bg.alpha_composite(m)
c=Image.new('RGB',(3*900,600)); b=(350,350,650,550)
c.paste(bg.convert('RGB').crop(b).resize((900,600),Image.LANCZOS),(0,0)); c.paste(Image.open('test/shots/rest.png').convert('RGB').crop(b).resize((900,600),Image.LANCZOS),(900,0))
c.paste(Image.open('test/shots/downTalk.png').convert('RGB').crop((300,330,720,610)).resize((900,600),Image.LANCZOS),(1800,0)); c.save('test/eyes.png')
