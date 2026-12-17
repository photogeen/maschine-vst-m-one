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
black='#070c14';cream='#e7effc';accent='#51eddf'
strips={}
for kind in ['dial','toggle']:
 strip=Image.new('RGBA',(110,124*64))
 for k in range(64):
  im=Image.new('RGBA',xy(110,124));d=ImageDraw.Draw(im)
  if kind=='dial':
   d.arc(xy(5,12,105,112),135,405,fill='#283847',width=12)
   if k:d.arc(xy(5,12,105,112),135,135+270*k/63,fill=accent,width=12)
   for i in range(41):
    a=radians(135+270*i/40)
    def pt(r):return 55+r*cos(a),62+r*sin(a)
    line(d,*pt(42),*pt(45 if i%5 else 47),'#8893a1',1)
   disk(d,55,64,40,'#030508');disk(d,55,62,38,'#85858a')
   for r in range(37,0,-1):disk(d,55,62-.055*(37-r),r,grey(173+round(60*sin(r/6))))
   disk(d,55,62,33,'#17171b')
   for r in range(32,0,-1):disk(d,55-.27*(32-r),62-.4*(32-r),r,grey(34+round(28*(1-r/32))))
   a=radians(135+270*k/63)
   line(d,*pt(15),*pt(31),cream,3.8)
  else:
   on=k>31
   rect(d,14,43,82,39,'#515964',20);rect(d,14,42,82,38,'#020507',19)
   x=77 if on else 33
   disk(d,x,61,15,accent if on else '#748191');disk(d,x,60,13,'#8efbed' if on else '#aab4be')
   text(d,41 if on else 70,61,'ON' if on else 'OFF',15,cream)
  strip.paste(im.resize((110,124),Image.Resampling.LANCZOS),(0,k*124))
 strips[kind]=strip;strip.save(D/(kind+'.png'))
photo=Image.open('artwork/keys.png').resize(xy(480,360))
def paint():
 im=Image.new('RGB',xy(480,237),black)
 im=Image.blend(im,photo.crop((0,105,*xy(480,237+35))).convert('RGB'),.15);d=ImageDraw.Draw(im)
 rect(d,5,39,470,194,'#435464',9);rect(d,6,40,468,192,'#101722',9)
 return im,d
def logo(d):
 text(d,18,18,'M-',26,cream,40,'lm');text(d,43,18,'ONE',26,accent,70,'lm')
titles=['PLAYER','QUICK EDIT','EFFECTS','EFFECT 1','EFFECT 2']
for pg,title in enumerate(titles):
 preview=Image.new('RGB',(960,237))
 for side in range(2):
  im,d=paint();logo(d)
  rect(d,110,4,270,31,'#020509',6)
  rect(d,113,7,264,25,'#232bd0',4);line(d,118,8,372,8,'#525cfa')
  text(d,245,19,title,17,cream)
  text(d,429,18,f'0{pg+1}   /   05',16,accent)
  for i in range(4):
   x=60+i*120;r=rows[pg*8+side*4+i]
   text(d,x,59,r[1],17,'#c7d4e4',98)
   rect(d,x-50,198,100,29,'#253441',4);rect(d,x-50,197,100,29,'#060a12',4)
  img=im.resize((480,237),Image.Resampling.LANCZOS)
  img.save(D/f'monep{pg+1}-{"right" if side else "left"}.png')
  if pg==0:
   for i in range(4):
    j=side*4+i;k=[63,0,42,0,63,32,32,32][j]
    a=strips['toggle' if j in (3,4) else 'dial'].crop((0,124*k,110,124*(k+1)))
    img.paste(a,(5+120*i,73),a)
    t=Image.new('RGBA',xy(100,26));text(ImageDraw.Draw(t),50,13,['Fullban / Pre.','DualPnoHse','-4 dB','Off','On','+0','+0','+0'][j],16,accent,96)
    v=t.resize((100,26));img.paste(v,(10+i*120,201),v)
   preview.paste(img,(480*side,0))
 if pg==0:preview.save(screens/'preview-1.png')
im,d=paint();logo(d);rect(d,14,122,452,27,accent,3)
im.resize((480,237)).save(D/'picker.png')
b=Path('upstream/Preview.m1b').read_bytes()
for view,items,pos in [('bank',['Factory P','Factory C','Fullban / Preview'],2),('preset',[b[8+i*143:18+i*143].decode().strip() for i in range(10)],3)]:
 ui=im.copy();d=ImageDraw.Draw(ui)
 text(d,307,20,('BANK' if view=='bank' else 'Fullban / Preview')+f'    /    {pos+1} OF {len(items)}',17,cream,327)
 for i,label in enumerate(items[:pos+4]):text(d,240,136+26*(i-pos),f'{i+(view=="bank"):02}   {label}',19 if i==pos else 17,black if i==pos else cream,430)
 ui.resize((480,237)).save(screens/f'{view}-list.png')
# Workstation illustration inside the browser's grey safe area.
wide=D/'MST_wide_v3.png'
im=Image.new('RGB',xy(480,172),'#282828');d=ImageDraw.Draw(im)
rect(d,48,41,384,100,'#111317',6);rect(d,49,39,382,98,'#343842',5)
rect(d,55,41,369,46,'#202229',2);rect(d,81,87,333,49,black)
for i in range(36):rect(d,82+i*9.2,88,8.7,46,'#e4e6e9',.7)
for i in range(35):
 if i%7 not in [2,6]:rect(d,88+i*9.2,87,6,28,'#15171a',.6)
for i in range(2):
 rect(d,57+11*i,98,8,23,black,1);rect(d,58+11*i,103,6,8,'#6a7280',2)
for i in range(3):rect(d,89+9*i,50,3,28,black);rect(d,87+9*i,55+i*5,7,5,'#7c8290')
for a in [125,273]:
 for i in range(8):
  for j in range(3):rect(d,a+i*10,52+j*9,8,5,'#7a8394' if j else '#535868',1)
  disk(d,a+i*10+4,49,1,accent if i==2 else '#712837')
rect(d,209,52,55,24,black,2);rect(d,212,55,49,17,'#353bf7',1)
text(d,236,63,'DualPnoHse',7,cream,46);text(d,389,60,'M-ONE',16,cream,55)
im.resize((480,172),Image.Resampling.LANCZOS).save(wide)
def mag(*args):subprocess.run(['magick',*args],check=True)
mag(wide,'-resize','240x','-background','#282828','-gravity','center','-extent','240x196','-strip',D/'MST_logo.png')
for keyname,dims in [('plugin','127x70'),('artwork','134x66')]:
 mag(screens/'preview-1.png','-crop','480x237+0+0','+repage','-resize',dims,'-gravity','center','-background','#202124','-extent',dims,'-strip',D/('MST_'+keyname+'_v2.png'))
mag(D/'MST_plugin_v2.png','-gravity','center','-background','#161719','-extent','151x172',wide,'+append',screens/'overview.png')
