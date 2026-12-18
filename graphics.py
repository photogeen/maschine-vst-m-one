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
def grad(d,x,y,w,h,top,bottom,r=0):
 rect(d,x,y,w,h,bottom,r)
 for i in range(int(h)):
  c=tuple(round(a+(b-a)*i/max(1,h-1)) for a,b in zip(top,bottom))
  z=max(0,r-min(i,h-i-1))*.46
  line(d,x+z,y+i+.4,x+w-z,y+i+.4,c,1.1)

def led(d,x,y,on,r=3):
 disk(d,x,y,r+1.6,'#060608')
 if on:
  for a,c in [(1.22,'#972c1c'),(1,'#ff4534'),(.65,'#ff7552')]:disk(d,x,y,r*a,c)
  disk(d,x-.6,y-.7,.38*r,'#fff3bb')
 else:
  disk(d,x,y,r,'#522526');disk(d,x-.5,y-.8,r*.4,'#81443d')

def key(d,x,y,w,h,label='',active=False,style='black',size=14):
 top,low,fg={'black':((73,75,81),(31,32,37),'#f4f3ea'),'grey':((132,137,148),(70,74,85),'#fff'),'gold':((251,216,119),(181,134,48),'#302411'),'blue':((119,179,218),(59,107,148),'#081c2c'),'red':((215,103,87),(142,43,32),'#fff7dd')}[style]
 rect(d,x-w/2-2,y-h/2-2,w+4,h+7,'#525357',3)
 rect(d,x-w/2-2,y-h/2-3,w+4,h+7,'#08090c',3)
 rect(d,x-w/2,y-h/2+2,w,h,'#17171a',2)
 y+=1 if active else -1
 grad(d,x-w/2,y-h/2,w,h,top,low,3)
 line(d,x-w/2+2,y-h/2,x+w/2-2,y-h/2,'#bfc4c6' if style!='gold' else '#fff4bd',.8)
 if label:text(d,x,y-.5,label,size,fg,w-5)
def rubber(d,x,y,w,h):
 rect(d,x-w/2-2,y-h/2-1,w+4,h+6,'#050506',3)
 grad(d,x-w/2,y-h/2,w,h,(92,93,97),(23,24,27),2)
 line(d,x-w/2+1,y-h/2,x+w/2-1,y-h/2,'#b7babc',.8)
def tri(d,x,y,dx,dy):
 d.polygon([xy(x+dx,y+dy),xy(x-dx-dy,y-dy+dx),xy(x-dx+dy,y-dy-dx)],fill='#ebece9')
def lcd(d,x,y,w,h):
 rect(d,x-5,y-5,w+10,h+11,'#626267',4)
 rect(d,x-5,y-6,w+10,h+11,'#070709',4)
 grad(d,x,y,w,h,*glass)
 for i in range(3):line(d,x,y+i,x+w,y+i,shadow[i],1)
def paint():
 im=Image.new('RGB',xy(480,237),black);d=ImageDraw.Draw(im)
 grad(d,0,0,480,237,*body)
 line(d,0,1,480,1,'#63646a',.6)
 for x in (9,471):
  disk(d,x,15,3.8,'#0c0d0f');disk(d,x,15,2.8,'#4b4d51');line(d,x-1.6,16.3,x+1.6,13.7,'#16171a',1)
 return im,d
body=((58,54,60),(31,29,34))
glass=((151,159,49),(201,210,89))
shadow=['#555620','#72752b','#909639']
dark='#222509';accent='#ced659';cream='#e4e0db'
titles=['PROGRAM','QUICK EDIT','EFFECTS','EFFECT 1','EFFECT 2']
values=['Factory P','Universe','-4 dB','Off','On','+0','+0','+0']
def kind(j):
 if j in (0,1,17,19):return 'select'
 if len(rows[j][4])==2:return 'toggle'
 if len(rows[j][4])==3:return 'modes' if j==16 else 'bypass'
 return 'dial'
def control(d,t,k):
 if t=='dial':
  rect(d,44,7,22,108,'#69646a',3);rect(d,44,6,22,108,'#100e11',3)
  rect(d,47,9,16,101,'#39363a');rect(d,52,10,6,100,'#030304')
  for i in range(11):
   y=16+i*8.6
   line(d,69,y,81 if i%5==0 else 76,y,'#b2aa9e',1)
  text(d,33,16,'+',14,cream);text(d,33,102,'−',15,cream)
  y=102-86*k/63
  rubber(d,55,y,33,26)
  for a in range(-9,11,3):line(d,40,y+a,70,y+a,'#171619',1)
  rect(d,39,y-1.5,32,3,'#f1e4ce')
 elif t=='select':
  for i in range(8):
   rect(d,9+i*12,18,8,5,'#060605',1)
   rect(d,10+i*12,19,6,3,'#f44224' if i==round(k/9) else '#582929')
  for x,dx in [(30,-4),(80,4)]:
   key(d,x,54,44,23)
   tri(d,x,53,dx,0)
  text(d,55,89,'VALUE',12,'#b9aa89')
  line(d,10,89,35,89,'#988866');line(d,75,89,100,89,'#988866')
 elif t in ('modes','bypass'):
  for i,label in enumerate(['MEM','PAR','SER'] if t=='modes' else ['MEM','OFF','ON']):
   key(d,56,22+i*38,58,18,label,i==round(k/31.5),size=12)
   led(d,17,22+i*38,i==round(k/31.5))
 else:
  led(d,55,27,k>31,4);key(d,55,57,79,22,'',k>31)
  line(d,25,58,85,58,'#141416',2);line(d,25,59,85,59,'#5e5960',.7)
  text(d,55,89,'ON / OFF',13,'#c6b996')
def logo(d):
 text(d,20,16,'M-ONE',25,'#efe8e0',94,'lm')
def page(d,pg,side):
 text(d,238,16,titles[pg],16,cream)
 for i in range(5):led(d,363+20*i,16,i==pg,2.8)
 lcd(d,11,39,458,28)
 for i in range(4):
  x=60+120*i
  if i:line(d,x-60,42,x-60,63,'#7f8531')
  text(d,x,213,rows[pg*8+side*4+i][1],16,cream,105)
 for y in [228,231,234]:line(d,0,y,480,y,'#101013',1.6)
valueY=40
controlY=76
knobs=[kind(j) for j in range(len(rows))]
strips={}
for t in sorted(set(knobs)):
 strip=Image.new('RGBA',(110,124*64))
 for k in range(64):
  im=Image.new('RGBA',xy(110,124));control(ImageDraw.Draw(im),t,k)
  strip.paste(im.resize((110,124),Image.Resampling.LANCZOS),(0,k*124))
 strips[t]=strip;strip.save(D/(t+'.png'))
for pg,title in enumerate(titles):
 preview=Image.new('RGB',(960,237))
 for side in range(2):
  im,d=paint();logo(d);page(d,pg,side)
  img=im.resize((480,237),Image.Resampling.LANCZOS)
  img.save(D/f'monep{pg+1}-{"right" if side else "left"}.png')
  if pg==0:
   for i in range(4):
    j=side*4+i;k=round(defaults[j]*63)
    a=strips[knobs[j]].crop((0,124*k,110,124*(k+1)))
    img.paste(a,(5+120*i,controlY),a)
    t=Image.new('RGBA',xy(100,26));text(ImageDraw.Draw(t),50,13,values[j],16,dark,96)
    v=t.resize((100,26));img.paste(v,(10+i*120,valueY),v)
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
