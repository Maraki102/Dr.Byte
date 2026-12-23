import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
def coeffs(dst,src):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A+= [[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];B+=[u,v]
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()
def warp(img,quad,size):
    w,h=img.size
    c=coeffs(quad,[(0,0),(w,0),(w,h),(0,h)])
    out=img.convert('RGBA').transform(size,Image.PERSPECTIVE,c,Image.BICUBIC)
    m=Image.new('L',img.size,255).transform(size,Image.PERSPECTIVE,c,Image.BICUBIC)
    out.putalpha(m); return out
W,H=1080,1350
cover=Image.open('/home/user/academy/public/book-cover.webp').convert('RGB')
bg=Image.new('RGB',(W,H),(12,10,8)); d=ImageDraw.Draw(bg)
for r in range(700,0,-6):
    a=int(60*(1-r/700)**1.6); d.ellipse([W/2-r,520-r,W/2+r,520+r],fill=(12+a,10+int(a*.75),8+int(a*.35)))
canvas=bg.convert('RGBA')
# geometry: front face (right), spine (left), pages (top & bottom edge hint)
FL,FT,FR,FB=420,250,900,1010           # front quad: left edge taller than right (perspective)
front=[(FL,FT),(FR,FT+40),(FR,FB-40),(FL,FB)]
T=130                                    # thickness
spine=[(FL-T,FT+35),(FL,FT),(FL,FB),(FL-T,FB-35)]
top=[(FL-T,FT+35),(FL,FT),(FR,FT+40),(FR-T,FT+76)]
# shadow
sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
ds.polygon([(FL-T-20,FB-20),(FR+30,FB-10),(FR+260,FB+90),(FL-T+160,FB+110)],fill=(0,0,0,200))
canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(28)))
# spine texture: cover colour gradient + gold bands + title
px=np.array(cover.resize((60,80)));col=tuple(int(v) for v in px.reshape(-1,3).mean(0)*0.8)
sp=Image.new('RGB',(180,760),col); dsp=ImageDraw.Draw(sp)
for y in range(760): 
    k=0.55+0.45*np.sin(y/760*np.pi); 
for x in range(180):
    k=0.45+0.55*np.sin(x/180*np.pi*0.9+0.2)
    dsp.line([(x,0),(x,760)],fill=tuple(int(c*k) for c in col))
G=(216,180,106)
for y in (40,60,700,720): dsp.rectangle([10,y,170,y+4],fill=G)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',34)
t=Image.new('RGBA',(640,60),(0,0,0,0)); ImageDraw.Draw(t).text((0,8),"THE GOLDEN BOOK OF COCKTAILS",font=f,fill=G)
t=t.rotate(90,expand=True); sp.paste(t,(60,70),t)
canvas.alpha_composite(warp(sp,spine,(W,H)))
# pages on top
pg=Image.new('RGB',(480,120),(238,228,205)); dp=ImageDraw.Draw(pg)
for y in range(0,120,3): dp.line([(0,y),(480,y)],fill=(205+(y%9)*2,195+(y%7),170))
canvas.alpha_composite(warp(pg,top,(W,H)))
canvas.alpha_composite(warp(cover,front,(W,H)))
# soft light on cover + spine edge highlight
hl=Image.new('RGBA',(W,H),(0,0,0,0)); dh=ImageDraw.Draw(hl); dh.line([front[0],front[3]],fill=(255,235,190,170),width=3)
canvas.alpha_composite(hl)
canvas.convert('RGB').save('book-3d.png')
