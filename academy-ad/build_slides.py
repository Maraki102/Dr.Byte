import json
from PIL import Image, ImageDraw, ImageFont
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
def slide_card(i,n):
    r=R[i]; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.text((50,60),f"KARTE {r['no']}  ·  GRATIS",font=fb(30),fill=GOLD)
    d.text((50,108),r['name']['de'],font=fb(70),fill='white')
    d.text((50,196),r['sub']['de'],font=fr(32),fill=(200,190,170))
    pw,ph_=420,525
    ph=Image.open(f'/home/user/academy/public/cards/{i}.webp').convert('RGB').resize((pw,ph_),Image.LANCZOS)
    d.rectangle([46,256,50+pw+4,260+ph_+4],fill=GOLD); im.paste(ph,(50,260))
    x=50+pw+40; y=256; d.text((x,y),"ZUTATEN",font=fb(32),fill=GOLD); y+=52
    for a,t in r['ing']:
        amt=(f"{a} ml" if isinstance(a,(int,float)) else a['de'])
        d.text((x,y),amt,font=fb(FS-3),fill=GOLD)
        ls=wrap(d,t['de'],fr(FS-3),W-x-150-30)
        for k,l in enumerate(ls): d.text((x+150,y+k*LH),l,font=fr(FS-3),fill='white')
        y+=LH*len(ls)+8
    y=max(y,260+ph_)+36
    for k,v in [("Glas",r['glass']['de']),("Eis",r['ice']['de']),("Technik",r['tech']['de']),("Garnitur",r['garn']['de'])]:
        ls=wrap(d,v,fr(FS),W-100-190)
        d.text((50,y),k,font=fb(FS),fill=GOLD)
        for j,l in enumerate(ls): d.text((250,y+j*LH),l,font=fr(FS),fill='white')
        y+=LH*len(ls)+10
    y+=18; d.text((50,y),"ZUBEREITUNG",font=fb(34),fill=GOLD); y+=56
    for k,s in enumerate(r['steps']['de'],1):
        ls=wrap(d,s,fr(FS),W-100-55)
        d.text((50,y),f"{k}.",font=fb(FS),fill=GOLD)
        for j,l in enumerate(ls): d.text((105,y+j*LH),l,font=fr(FS),fill='white')
        y+=LH*len(ls)+12
    y+=14
    ls=wrap(d,r['tip']['de'],fr(FS-2),W-100-44)
    bh=LH*len(ls)+66
    d.rounded_rectangle([50,y,W-50,y+bh],14,fill=CARD,outline=GOLD,width=3)
    d.text((72,y+14),"BAR-TIPP",font=fb(28),fill=GOLD)
    for j,l in enumerate(ls): d.text((72,y+58+j*LH),l,font=fr(FS-2),fill='white')
    y+=bh; print(i,'end y',y); assert y<=H-110,(i,y)
    center(d,"Clement's Bar Academy · The Golden Book of Cocktails",H-70,fr(26),GOLD)
    im.save(f'slide-{n}-{i}.png')
ids=['neg','moj','psm','zom','ssl','mju']
for n,i in enumerate(ids,2): slide_card(i,n)
bg=Image.open('barman2.png').convert('RGB').resize((W,H),Image.LANCZOS)
ov=Image.new('L',(1,H))
for y in range(H): ov.putpixel((0,y),int(max(0,min(240,(y-760)/4))))
im=Image.composite(Image.new('RGB',(W,H),(8,6,4)),bg,ov.resize((W,H))); d=ImageDraw.Draw(im)
center(d,"6 REZEPTKARTEN",110,fb(76),'white',4); center(d,"GRATIS ZUM ANSEHEN",210,fb(64),GOLD,4)
y=1130
for i in ids: center(d,R[i]['name']['de'],y,fb(50),'white'); y+=76
center(d,"Mit allen Mengen, Schritten und Tipps  →",1640,fr(34),GOLD)
im.save('slide-1-hook.png')
cv=Image.open('/home/user/academy/public/book-cover.webp').convert('RGB').resize((600,830),Image.LANCZOS)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
center(d,"Gefällt dir das?",100,fb(70),'white'); im.paste(cv,((W-600)//2,230))
center(d,"Alle 300 Cocktails im Buch",1120,fb(54),GOLD); center(d,"Mengen · Schritte · Bar-Tipps",1210,fr(38),'white')
center(d,"Link in der Bio",1360,fb(62),'white'); center(d,"Clement's Bar Academy",1500,fr(34),GOLD)
im.save('slide-8-cta.png')
