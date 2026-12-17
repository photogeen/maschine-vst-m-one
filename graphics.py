from pathlib import Path
from params import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import sin,cos,radians
import random,subprocess
from functools import lru_cache
S=3
D=Path('panel/MOne');D.mkdir(exist_ok=True,parents=True)
screens=Path('screens');screens.mkdir(exist_ok=True)
ink='#312341'
silver='#c5c6c8'
def xy(*v):return tuple(round(i*S) for i in v)
def rect(d,x,y,w,h,c,r=0):d.rounded_rectangle(xy(x,y,x+w,y+h),round(S*r),fill=c)
def line(d,x,y,u,v,c,w=1):d.line(xy(x,y,u,v),fill=c,width=round(S*w))
def disk(d,x,y,r,c):d.ellipse(xy(x-r,y-r,x+r,y+r),fill=c)
def grey(n):return (n,n,n+2)
@lru_cache(None)
def font(n):return ImageFont.truetype('artwork/BarlowCondensed-Bold.ttf',int(n*S))
def text(d,x,y,t,n=15,c=ink,w=110,anchor='mm'):
 while font(n).getlength(t)>w*S:n-=.25
 d.text(xy(x,y),t,font=font(n),anchor=anchor,fill=c)
black='#09090b';cream='#e6e5e3';accent='#b8cd55';dark='#192409'
def lcd(d,x,y,w,h):
 rect(d,x-5,y-5,w+10,h+11,'#48484b',5)
 rect(d,x-5,y-5,w+10,h+10,black,5)
 for j in range(h):
  n=round(21*sin(3.14*j/h))-max(0,4-j)*5
  line(d,x,y+j,x+w,y+j,(162+n,181+n,64+n),1.1)
strips={}
for kind in ['dial','toggle']:
 strip=Image.new('RGBA',(110,124*64))
 for k in range(64):
  im=Image.new('RGBA',xy(110,124));d=ImageDraw.Draw(im)
  if kind=='dial':
   for j in range(21):
    y=19+j*4.3
    for side in (-1,1):
     line(d,55+side*22,y,55+side*(31 if j%5==0 else 26),y,'#b7b7b7' if j%5==0 else '#858589',1.2)
   rect(d,44,7,22,111,'#5e5e62',4);rect(d,44,6,22,111,black,4)
   rect(d,46,8,18,106,'#1c1c20',3);rect(d,52,10,6,102,'#020203',2)
   y=105-86*k/63
   rect(d,36,y-12,38,28,black,4);rect(d,37,y-13,36,26,'#757579',3)
   for i in range(24):
    line(d,38,y-11+i,72,y-11+i,grey(28+int(35*(1-i/24)**2)+10*(i%3==0)),1)
   rect(d,38,y-1,34,2,cream)
  else:
   on=k>31
   for r,c in [(9,'#505054'),(8,black),(6,'#992018' if on else '#351f20'),(4,'#ff4328' if on else '#492425'),(2,'#ffd3ab' if on else '#613638')]:disk(d,55,33,r,c)
   rect(d,17,48,76,41,'#57575b',10);rect(d,17,47,76,41,black,10)
   y=51 if on else 48
   rect(d,20,y,70,34,'#1a1a1d',8)
   for i in range(13):rect(d,21,y+i,68,29-i,grey(100-int(62*(i/12)**.4)),7)
   text(d,55,y+15,'ON' if on else 'OFF',14,cream)
  strip.paste(im.resize((110,124),Image.Resampling.LANCZOS),(0,k*124))
 strips[kind]=strip;strip.save(D/(kind+'.png'))
def paint():
 im=Image.new('RGB',xy(480,237),black);d=ImageDraw.Draw(im)
 for j in range(237):
  n=round(42-12*j/237+15*max(0,1-abs(j-3)/3))
  line(d,0,j,480,j,(n,n,n+4),1.1)
 line(d,0,38,480,38,'#55555a');line(d,0,37,480,37,black)
 return im,d
def logo(d):
 text(d,16,15,'M-ONE',25,cream,87,'lm')
 rect(d,17,29,60,3,silver);rect(d,77,29,12,3,'#66a8da')
titles=['PLAYER','QUICK EDIT','EFFECTS','EFFECT 1','EFFECT 2']
for pg,title in enumerate(titles):
 preview=Image.new('RGB',(960,237))
 for side in range(2):
  im,d=paint();logo(d)
  text(d,240,19,title,18,cream)
  for j in range(5):
   x=380+j*18;disk(d,x,19,5,black);disk(d,x,19,3,'#ff4829' if j==pg else '#512624')
  lcd(d,12,201,456,24)
  for i in range(4):
   x=60+i*120;r=rows[pg*8+side*4+i]
   text(d,x,56,r[1].upper(),16,cream,100)
   if i:line(d,x-60,205,x-60,221,'#87963d')
  img=im.resize((480,237),Image.Resampling.LANCZOS)
  img.save(D/f'monep{pg+1}-{"right" if side else "left"}.png')
  if pg==0:
   for i in range(4):
    j=side*4+i;k=[0,0,42,0,63,32,32,32][j]
    a=strips['toggle' if j in (3,4) else 'dial'].crop((0,124*k,110,124*(k+1)))
    img.paste(a,(5+120*i,73),a)
    t=Image.new('RGBA',xy(100,26));text(ImageDraw.Draw(t),50,13,['Factory P','Universe','-4 dB','Off','On','+0','+0','+0'][j],16,dark,96)
    v=t.resize((100,26));img.paste(v,(10+i*120,201),v)
   preview.paste(img,(480*side,0))
 if pg==0:preview.save(screens/'preview-1.png')
im,d=paint();logo(d);lcd(d,12,46,456,180);rect(d,14,123,452,26,dark,2)
im.resize((480,237)).save(D/'picker.png')
b=Path('upstream/Preview.m1b').read_bytes()
for view,items,pos in [('bank',['Factory P','Factory C','Fullban / Preview'],2),('preset',[b[8+i*143:18+i*143].decode().strip() for i in range(10)],3)]:
 ui=im.copy();d=ImageDraw.Draw(ui)
 text(d,307,20,('BANK' if view=='bank' else 'Fullban / Preview')+f'    /    {pos+1} OF {len(items)}',17,cream,327)
 for i,label in enumerate(items[:pos+4]):text(d,240,136+26*(i-pos),f'{i+(view=="bank"):02}   {label}',19 if i==pos else 17,accent if i==pos else dark,430)
 ui.resize((480,237)).save(screens/f'{view}-list.png')

wide=D/'MST_wide_v3.png'
def mag(*args):subprocess.run(['magick',*args],check=True)
mag('artwork/M-ONE.png','-resize','366x116','-gravity','center','-background','#282828','-extent','480x172','-alpha','remove','-alpha','off','-strip',wide)
mag(wide,'-resize','240x','-background','#282828','-gravity','center','-extent','240x196','-strip',D/'MST_logo.png')
for keyname,dims in [('plugin','127x70'),('artwork','134x66')]:
 mag(screens/'preview-1.png','-crop','480x237+0+0','+repage','-resize',dims,'-gravity','center','-background','#202124','-extent',dims,'-strip',D/('MST_'+keyname+'_v2.png'))
mag(D/'MST_plugin_v2.png','-gravity','center','-background','#161719','-extent','151x172',wide,'+append',screens/'overview.png')
