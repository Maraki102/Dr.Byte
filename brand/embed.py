import segno, numpy as np, math, sys, cv2
from PIL import Image, ImageDraw, ImageFilter
VER,ERR,QZ=int(sys.argv[1]),sys.argv[2],float(sys.argv[3])
URL='https://claude.ai/artifact/CYV65gy9Fiwih5s3krZi3L'
Q=np.array(segno.make_qr(URL,version=VER,error=ERR,boost_error=False).matrix,dtype=bool); N=len(Q)
im=Image.open('src.jpg').convert('RGB').crop((62,14,1228,1420)); W,H=im.size
z=[(72,232),(1080,62),(1090,78),(990,228),(890,298),(815,345),(705,388),(600,420),(415,430),(240,392),(105,318),(68,282)]
pts=[(x/2+370,y/2+730) for x,y in z]
pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).polygon(pts,fill=255); P=np.array(pm)>0
inner=cv2.erode(P.astype('uint8'),np.ones((5,5),np.uint8))>0
th=math.atan2(-(170/2),(1008/2))  # slant of lens top edge
c,s=math.cos(th),math.sin(th)
def fits(cx,cy,m):
    h=(N/2+QZ)*m
    for a in np.linspace(-h,h,25):
        for b in (-h,h):
            for (u,v) in ((a,b),(b,a)):
                x=cx+u*c-v*s; y=cy+u*s+v*c
                xi,yi=int(round(x)),int(round(y))
                if not(0<=xi<W and 0<=yi<H and inner[yi,xi]): return False
    return True
best=None
for m in np.arange(4.6,2.6,-0.05):
    for cx in range(560,760,3):
        for cy in range(820,920,2):
            if fits(cx,cy,m): best=(m,cx,cy); break
        if best: break
    if best: break
m,cx,cy=best; print('module px',round(m,2),'center',cx,cy)
SS=4; Wb,Hb=W*SS,H*SS
ys,xs=np.nonzero(P); x0,x1,y0,y1=xs.min()-2,xs.max()+3,ys.min()-2,ys.max()+3
X,Y=np.meshgrid(np.arange(x0*SS,x1*SS)/SS+.5/SS,np.arange(y0*SS,y1*SS)/SS+.5/SS)
dx,dy=X-cx,Y-cy
u= dx*c+dy*s; v=-dx*s+dy*c
iu=np.floor(u/m+N/2).astype(int); iv=np.floor(v/m+N/2).astype(int)
inQ=(iu>=0)&(iu<N)&(iv>=0)&(iv<N)
qz=int(math.ceil(QZ))
inZ=(iu>=-qz)&(iu<N+qz)&(iv>=-qz)&(iv<N+qz)
rng=np.random.default_rng(7); deco=rng.random((400,400))<0.5
dark=np.zeros_like(u,bool)
dark[inQ]=Q[iv[inQ],iu[inQ]]
outside=~inZ
dark[outside]=deco[(iv[outside]+200)%400,(iu[outside]+200)%400]
# gold gradient
t=(Y-y0)/(y1-y0); g=0.5+0.5*np.cos((t*1.4+(X-x0)/(x1-x0)*0.8)*math.pi)
gold=np.array([196,152,66])+(np.array([240,206,122])-np.array([196,152,66]))*g[...,None]
col=np.where(dark[...,None],np.array([24,21,18]),gold)
patch=Image.fromarray(col.astype('uint8')).resize((x1-x0,y1-y0),Image.LANCZOS)
mk=pm.crop((x0,y0,x1,y1)).filter(ImageFilter.GaussianBlur(0.8))
im.paste(patch,(x0,y0),mk)
big=im.resize((W*4,H*4),Image.LANCZOS); ImageDraw.Draw(big).line([(x*4,y*4) for x,y in pts+[pts[0]]],fill=(214,174,86),width=11,joint='curve'); im=big.resize((W,H),Image.LANCZOS)
im.save('emb_full.jpg',quality=95)
b=im.crop((50,120,1116,1120)); b.save('emb_print.png')
d=cv2.QRCodeDetector()
for sc in (1,0.75,0.6,0.5):
    a=cv2.resize(cv2.imread('emb_print.png'),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    print(sc, d.detectAndDecode(a)[0] or '-')
im.crop((380,740,1000,980)).resize((1240,480)).save('z5.png')
