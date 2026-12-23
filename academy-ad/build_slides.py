import json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1920
GOLD=(216,180,106); BG=(14,12,10); CARD=(28,24,20)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"; FR="/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
fb=lambda s:ImageFont.truetype(FB,s); fr=lambda s:ImageFont.truetype(FR,s)
R={r['id']:r for r in json.load(open('/home/user/academy/data/recipes.json'))}
FS=32; LH=42
def wrap(d,t,font,w):
    out=[];line=''
    for wd in t.split():
        tt=(line+' '+wd).strip()
        if d.textlength(tt,font=font)<=w: line=tt
        else: out.append(line);line=wd
    if line: out.append(line)
    return out
def center(d,t,y,font,fill,stroke=0):
    d.text(((W-d.textlength(t,font=font))/2,y),t,font=font,fill=fill,stroke_width=stroke,stroke_fill='black')
def glow_bg():
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    for r in range(900,0,-8):
        a=int(46*(1-r/900)**1.7); d.ellipse([W/2-r,520-r,W/2+r,520+r],fill=(14+a,12+int(a*.72),10+int(a*.3)))
    return im
def frame(d):
    d.rectangle([22,22,W-22,H-22],outline=GOLD,width=3); d.rectangle([36,36,W-36,H-36],outline=(120,98,56),width=1)
def pill(d,x,y,w,k,v):
    d.rounded_rectangle([x,y,x+w,y+100],16,fill=CARD,outline=(120,98,56),width=2)
    d.text((x+20,y+12),k.upper(),font=fb(22),fill=GOLD)
    ls=wrap(d,v,fr(26),w-40)[:2]
    for j,l in enumerate(ls): d.text((x+20,y+42+j*32),l,font=fr(26),fill='white')
def buy(d,y):
    d.rounded_rectangle([70,y,W-70,y+92],46,fill=GOLD)
    t="Alle 300 Rezepte im Buch  \u2192  Link in der Bio"; f=fb(32)
    d.text(((W-d.textlength(t,font=f))/2,y+28),t,font=f,fill=BG)
def slide_card(i,n):
    r=R[i]; im=glow_bg(); d=ImageDraw.Draw(im); frame(d)
    center(d,f"KARTE {r['no']}   ·   GRATIS",70,fb(28),GOLD)
    center(d,r['name']['de'],115,fb(84),'white',3)
    center(d,r['sub']['de'],222,fr(32),(210,198,172))
    d.line([(W/2-90,282),(W/2+90,282)],fill=GOLD,width=3)
    pw,ph_=400,500
    ph=Image.open(f'/home/user/academy/public/cards/{i}.webp').convert('RGB').resize((pw,ph_),Image.LANCZOS)
    px=W-70-pw
    glow=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(glow).rectangle([px-10,320,px+pw+10,320+ph_+10],fill=(216,180,106,110))
    im.paste(Image.alpha_composite(im.convert('RGBA'),glow.filter(ImageFilter.GaussianBlur(30))).convert('RGB'))
    d=ImageDraw.Draw(im)
    d.rectangle([px-8,312,px+pw+8,320+ph_+8],fill=GOLD); d.rectangle([px-4,316,px+pw+4,320+ph_+4],fill=BG); im.paste(ph,(px,320))
    x=70; y=320; d.text((x,y),"ZUTATEN",font=fb(34),fill=GOLD); y+=54
    colw=px-x-30
    for a,t in r['ing']:
        amt=(f"{a} ml" if isinstance(a,(int,float)) else a['de'])
        d.text((x,y),amt,font=fb(FS-3),fill=GOLD)
        ls=wrap(d,t['de'],fr(FS-4),colw-125)
        for k,l in enumerate(ls): d.text((x+125,y+k*38),l,font=fr(FS-4),fill='white')
        y+=38*len(ls)+9
    y=max(y,320+ph_)+34
    pw2=(W-140-24)//2
    meta=[("Glas",r['glass']['de']),("Eis",r['ice']['de']),("Technik",r['tech']['de']),("Garnitur",r['garn']['de'])]
    for k,(kk,v) in enumerate(meta): pill(d,70+(k%2)*(pw2+24),y+(k//2)*114,pw2,kk,v)
    y+=214+22
    d.text((70,y),"ZUBEREITUNG",font=fb(34),fill=GOLD); y+=60
    for k,s_ in enumerate(r['steps']['de'],1):
        ls=wrap(d,s_,fr(FS),W-140-80)
        d.ellipse([70,y,70+50,y+50],fill=GOLD); d.text((70+25-d.textlength(str(k),font=fb(30))/2,y+6),str(k),font=fb(30),fill=BG)
        for j,l in enumerate(ls): d.text((140,y+6+j*LH),l,font=fr(FS),fill='white')
        y+=max(56,LH*len(ls)+8)+4
    y+=10
    ls=wrap(d,r['tip']['de'],fr(FS-2),W-140-60)
    bh=LH*len(ls)+76
    d.rounded_rectangle([70,y,W-70,y+bh],18,fill=(34,28,20),outline=GOLD,width=3)
    d.text((98,y+16),"BAR-TIPP",font=fb(28),fill=GOLD)
    for j,l in enumerate(ls): d.text((98,y+64+j*LH),l,font=fr(FS-2),fill='white')
    y+=bh; print(i,'end y',y); assert y<=1730,(i,y)
    buy(d,1766)
    im.save(f'slide-{n}-{i}.png')
ids=['neg','moj','psm','zom','ssl','mju']
for n,i in enumerate(ids,2): slide_card(i,n)
bg=Image.open('barman3.png').convert('RGB').resize((W,H),Image.LANCZOS)
ov=Image.new('L',(1,H))
for y in range(H): ov.putpixel((0,y),int(max(0,min(240,(y-880)/4))))
im=Image.composite(Image.new('RGB',(W,H),(8,6,4)),bg,ov.resize((W,H))); d=ImageDraw.Draw(im)
center(d,"6 REZEPTKARTEN",110,fb(76),'white',4); center(d,"GRATIS ZUM ANSEHEN",210,fb(64),GOLD,4)
y=1100
for i in ids: center(d,R[i]['name']['de'],y,fb(50),'white'); y+=72
center(d,"Mit allen Mengen, Schritten und Tipps",1640,fr(34),GOLD); buy(d,1730)
im.save('slide-1-hook.png')
im=Image.open('book-3d.png').convert('RGB').resize((W,H)).crop((0,0,W,H)).resize((W,H))
im=im.resize((1080,1350)); full=Image.new('RGB',(W,H),(12,10,8)); full.paste(im,(0,120)); im=full; d=ImageDraw.Draw(im); frame(d)
center(d,"Gefällt dir das?",90,fb(72),'white')
center(d,"Alle 300 Cocktails im Buch",1500,fb(56),GOLD); center(d,"Mengen · Schritte · Bar-Tipps",1590,fr(38),'white')
d.rounded_rectangle([140,1680,W-140,1780],50,fill=GOLD); center(d,"Buch kaufen \u2192 Link in der Bio",1707,fb(42),BG); center(d,"Clement's Bartender's Bible",1815,fr(32),GOLD)
im.save('slide-8-cta.png')

# feed collage 1080x1350: 6 cards + buy
Wc,Hc=1080,1350
im=Image.new('RGB',(Wc,Hc),BG); d=ImageDraw.Draw(im)
for r in range(800,0,-8):
    a=int(40*(1-r/800)**1.7); d.ellipse([Wc/2-r,420-r,Wc/2+r,420+r],fill=(14+a,12+int(a*.72),10+int(a*.3)))
d.rectangle([22,22,Wc-22,Hc-22],outline=GOLD,width=3)
def c2(t,y,f,fill,st=0): d.text(((Wc-d.textlength(t,font=f))/2,y),t,font=f,fill=fill,stroke_width=st,stroke_fill='black')
c2("6 REZEPTKARTEN",58,fb(64),'white',3); c2("GRATIS ZUM ANSEHEN",132,fb(46),GOLD,3)
cw,chh=300,375; gap=30; x0=(Wc-3*cw-2*gap)//2
for k,i in enumerate(ids):
    x=x0+(k%3)*(cw+gap); y=215+(k//3)*(chh+78)
    ph=Image.open(f'/home/user/academy/public/cards/{i}.webp').convert('RGB').resize((cw,chh),Image.LANCZOS)
    d.rectangle([x-5,y-5,x+cw+5,y+chh+5],fill=GOLD); im.paste(ph,(x,y))
    n=R[i]['name']['de']; f=fb(28)
    d.text((x+(cw-d.textlength(n,font=f))/2,y+chh+16),n,font=f,fill='white')
d.rounded_rectangle([70,1105,Wc-70,1190],43,fill=GOLD)
t="Mengen · Schritte · Bar-Tipps  \u2192  Link in der Bio"; f=fb(30)
d.text(((Wc-d.textlength(t,font=f))/2,1131),t,font=f,fill=BG)
c2("Alle 300 Cocktails im Buch",1215,fb(40),'white'); c2("Clement's Bartender's Bible",1280,fr(28),GOLD)
im.save('ad-feed-6cards.png')
