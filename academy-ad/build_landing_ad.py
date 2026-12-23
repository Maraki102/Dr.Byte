# Landing-style ad (layout idea only, own content): 6 full recipe cards on shelves + barman + book + buy button
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; GOLD=(216,180,106); BG=(14,12,10)
fb=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",s)
fr=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",s)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
for r in range(1100,0,-8):
    a=int(58*(1-r/1100)**1.6); d.ellipse([W/2-r,820-r,W/2+r,820+r],fill=(16+a,13+int(a*.72),10+int(a*.3)))
def c(t,y,f,fill,st=0): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=fill,stroke_width=st,stroke_fill='black')
c("Nicht alles auswendig lernen.",62,fb(58),'white')
c("Karte ansehen, Schritte folgen, zurück an die Bar.",150,fr(30),(220,208,182))
d.line([(W/2-100,205),(W/2+100,205)],fill=GOLD,width=3)
ids=[('neg',2),('moj',3),('psm',4),('zom',5),('ssl',6),('mju',7)]
cw=246; ch=round(cw*1750/1080); gap=18; x0=(W-4*cw-3*gap)//2
def shelf(y):
    d.rectangle([22,y,W-22,y+22],fill=(96,62,30)); d.rectangle([22,y,W-22,y+6],fill=(150,104,52)); d.rectangle([22,y+22,W-22,y+34],fill=(40,26,14))
def put(i,n,x,y):
    global im,d
    card=Image.open(f'slide-{n}-{i}.png').convert('RGB').crop((0,0,W,1750)).resize((cw,ch),Image.LANCZOS)
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle([x+8,y+14,x+cw+8,y+ch+14],fill=(0,0,0,200))
    im=Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(12))).convert('RGB'); d=ImageDraw.Draw(im)
    d.rectangle([x-4,y-4,x+cw+4,y+ch+4],fill=GOLD); im.paste(card,(x,y))
y1=235; y2=y1+ch+60
for k in range(4): put(*ids[k],x0+k*(cw+gap),y1)
shelf(y1+ch+8)
put(*ids[4],x0,y2); put(*ids[5],x0+3*(cw+gap),y2)
shelf(y2+ch+8)
b=Image.open('barman3.png').convert('RGB').resize((W,1920),Image.LANCZOS).crop((40,140,W-40,1700))
m=Image.new('L',b.size,255); md=ImageDraw.Draw(m)
for y in range(0,150): md.line([(0,y),(W,y)],fill=int(255*(y/150)))
for x in range(0,160): md.line([(x,0),(x,b.size[1])],fill=int(255*x/160)); md.line([(b.size[0]-x,0),(b.size[0]-x,b.size[1])],fill=int(255*x/160))
m=Image.composite(m,Image.new('L',b.size,0),m)
bs=0.56; b=b.resize((int(b.size[0]*bs),int(b.size[1]*bs)),Image.LANCZOS); m=m.resize(b.size)
im.paste(b,((W-b.size[0])//2,y2-60),m)
bk=Image.open('book-3d-t.png').convert('RGBA'); bk=bk.crop(bk.getbbox()); bw=330; bk=bk.resize((bw,int(bk.size[1]*bw/bk.size[0])),Image.LANCZOS)
by=1040
sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.paste(Image.new('RGBA',bk.size,(0,0,0,170)),((W-bw)//2+12,by+12),bk.split()[3])
im=Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(bk,((W-bw)//2,by)); im=im.convert('RGB'); d=ImageDraw.Draw(im)
g=Image.new('L',(1,H));
for y in range(H): g.putpixel((0,y),int(max(0,min(235,(y-1500)/1.0))))
im=Image.composite(Image.new('RGB',(W,H),(10,8,6)),im,g.resize((W,H))); d=ImageDraw.Draw(im)
d.rectangle([22,22,W-22,H-22],outline=GOLD,width=3)
c("6 Rezeptkarten gratis zum Ansehen",1640,fb(38),GOLD,2)
d.rounded_rectangle([70,1715,W-70,1815],50,fill=GOLD)
t="Alle 300 Cocktails im Buch  \u2192  Link in der Bio"; f=fb(34); d.text(((W-d.textlength(t,font=f))/2,1749),t,font=f,fill=BG)
c("Clement's Bartender's Bible",1846,fr(24),GOLD)
im.save('ad-landing-style.png')
