# Landing-style ad (layout idea only, own content): barman + 6 cards on shelves + book + buy button
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920; GOLD=(216,180,106); BG=(14,12,10)
fb=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",s)
fr=lambda s:ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",s)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
for r in range(1000,0,-8):
    a=int(50*(1-r/1000)**1.6); d.ellipse([W/2-r,900-r,W/2+r,900+r],fill=(14+a,12+int(a*.72),10+int(a*.3)))
def c(t,y,f,fill,st=0): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=fill,stroke_width=st,stroke_fill='black')
c("Nicht alles auswendig lernen.",70,fb(58),'white')
c("Karte ansehen, Schritte folgen,",160,fr(38),(220,208,182)); c("zurück an die Bar.",208,fr(38),(220,208,182))
d.line([(W/2-100,275),(W/2+100,275)],fill=GOLD,width=3)
# barman (middle layer)
b=Image.open('barman3.png').convert('RGB').resize((W,1920),Image.LANCZOS).crop((0,120,W,1400))
m=Image.new('L',b.size,255); md=ImageDraw.Draw(m)
for y in range(0,200): md.line([(0,y),(W,y)],fill=int(255*y/200))
for y in range(b.size[1]-260,b.size[1]): md.line([(0,y),(W,y)],fill=int(255*(b.size[1]-y)/260))
im.paste(b,(0,490),m)
d=ImageDraw.Draw(im)
# shelves with 6 cards (behind-ish, small, on top row) 
ids=['neg','moj','psm','zom','ssl','mju']
cw,ch=150,188; gap=14; x0=(W-6*cw-5*gap)//2; y=310
for k,i in enumerate(ids):
    ph=Image.open(f'/home/user/academy/public/cards/{i}.webp').convert('RGB').resize((cw,ch),Image.LANCZOS)
    x=x0+k*(cw+gap); d.rectangle([x-3,y-3,x+cw+3,y+ch+3],fill=GOLD); im.paste(ph,(x,y))
d.rectangle([40,y+ch+10,W-40,y+ch+22],fill=(70,44,22))
# book held in front
bk=Image.open('book-3d-t.png').convert('RGBA'); bb=bk.getbbox(); bk=bk.crop(bb); bw=330; bk=bk.resize((bw,int(bk.size[1]*bw/bk.size[0])),Image.LANCZOS)
sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.paste(Image.new('RGBA',bk.size,(0,0,0,170)),((W-bw)//2+14,1075+14),bk.split()[3])
im=Image.alpha_composite(im.convert('RGBA'),sh.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(bk,((W-bw)//2,1075)); im=im.convert('RGB'); d=ImageDraw.Draw(im)
d.rectangle([22,22,W-22,H-22],outline=GOLD,width=3)
c("6 Rezeptkarten gratis zum Ansehen",1668,fb(36),GOLD,2)
d.rounded_rectangle([70,1745,W-70,1835],50,fill=GOLD)
t="Alle 300 Cocktails im Buch  \u2192  Link in der Bio"; f=fb(34); d.text(((W-d.textlength(t,font=f))/2,1771),t,font=f,fill=BG)
c("Clement's Bartender's Bible",1860,fr(24),GOLD)
im.save('ad-landing-style.png')
