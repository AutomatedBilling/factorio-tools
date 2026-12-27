import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from core.paths import PREVIEW

from PIL import Image, ImageDraw, ImageFont
folder=PREVIEW / 'one-tile'
sheet=Image.new('RGB',(1200,580),'#242629')
draw=ImageDraw.Draw(sheet)
def label(x,y,text,size):
    draw.text((x,y),text,anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',size),fill='#e2e3e5')
for i,title in enumerate(['Arch mill','Low feed mill','Upright forming mill']):
    key='ABC'[i]
    src=Image.open(folder/(key+'.png')).convert('RGBA')
    x=200+400*i
    label(x,34,key+'   /   '+title,23)
    for n,y,dx in [(384,246,0),(97,485,-65),(49,497,65)]:
        pic=src.resize((n,n),Image.Resampling.LANCZOS)
        sheet.paste(pic,(x+dx-n//2,y-n//2),pic)
    for dx,size in [(-65,64),(65,32)]:
        label(x+dx,549,str(size)+' px/tile',14)
sheet.save(folder/'comparison.png')
