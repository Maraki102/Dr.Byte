import segno, numpy as np, math, cv2, sys
from PIL import Image, ImageDraw, ImageFilter
D=int(sys.argv[1]); MG=int(sys.argv[2])
src=Image.open('src.jpg').convert('RGB').crop((62,14,1228,1420)); W,H=src.size
A=np.array(src).astype(float)
# 1) banner layer
Lpoly=[(265,431),(1098,296),(1098,562),(986,578),(986,736),(404,818),(404,703),(265,705)]
Lm=Image.new('L',(W,H),0); ImageDraw.Draw(Lm).polygon(Lpoly,fill=255); Lm=np.array(Lm)>0
newL=np.zeros_like(Lm); newL[:-D]=Lm[D:]
# 2) background fill for holes: rotation fill (ring) everywhere first
CX,CY=614,595
def rot(deg):
    M=cv2.getRotationMatrix2D((CX,CY),deg,1.0)
    return cv2.warpAffine(A,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
out=A.copy()
hole=Lm&~newL
# right side: rotate so source comes from ring below the banner (clockwise)
Rf=rot(12)  # sample from ring further down on right side
yy,xx=np.mgrid[0:H,0:W]
right=hole&(xx>=990)
ry=np.clip(2*CY-yy,0,H-1); MIR=A[ry,xx]
fm=cv2.GaussianBlur(right.astype(float),(0,0),5); fm=np.maximum(fm,right*1.0) if False else fm
reg=(xx>=990)&(yy<700)
wt=np.where(reg, np.clip(cv2.GaussianBlur(right.astype(float),(0,0),6)*2,0,1),0)[...,None]
out=out*(1-wt)+MIR*wt
# left (shaker) : vertical stretch - copy pixel just below old banner bottom
left=hole&(xx<404)
for x in range(258,404):
    col=np.nonzero(left[:,x])[0]
    if len(col):
        yb=col.max()+2
        out[col,x]=A[min(yb,H-1),x]
# middle: dark bg
mid=hole&(xx>=404)&(xx<990)
out[mid]=A[np.clip(yy[mid]-0,0,H-1),np.minimum(xx[mid]*0+975,W-1)]*0+np.array([35,34,33])
# 3) paste banner shifted
out[newL]=A[np.roll(newL,D,axis=0)]
# 4) new lens: below shifted plate bottom, inside inner arc circle
def topy(x): return 818-D-83/590*(x-404)+2
r_in=354
lens=(np.hypot(xx-CX,yy-CY)<r_in)&(yy>topy(xx))&(xx>398)&(xx<990)
# also don't overrun beyond old lens bottom (circle handles), and not above banner
lens&=~newL
L8=lens.astype(np.uint8)
def gold(X,Y,x0,y0,w,h):
    g=0.5+0.5*np.cos((((Y-y0)/h)*1.4+((X-x0)/w)*0.8)*math.pi)
    return np.array([196,152,66])+(np.array([242,208,124])-np.array([196,152,66]))*g[...,None]
ys,xs=np.nonzero(lens); bx0,bx1,by0,by1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
# QR
URL='https://claude.ai/artifact/CYV65gy9Fiwih5s3krZi3L'
Q=np.array(segno.make_qr(URL,version=3,error='l',boost_error=False).matrix,dtype=bool); N=len(Q); QZ=3
th=math.atan2(-83,590); c,s=math.cos(th),math.sin(th)
inner=cv2.erode(L8,np.ones((MG,MG),np.uint8))>0
def fits(cx,cy,m):
    h=(N/2+QZ)*m
    for a in np.linspace(-h,h,21):
        for (u,v) in ((a,-h),(a,h),(-h,a),(h,a)):
            x=int(round(cx+u*c-v*s)); y=int(round(cy+u*s+v*c))
            if not(0<=x<W and 0<=y<H and inner[y,x]): return False
    return True
best=None
for m in np.arange(6.0,3.5,-0.05):
    for cy in range(int(by0),int(by1),2):
        for cx in range(560,760,3):
            if fits(cx,cy,m): best=(m,cx,cy);break
        if best:break
    if best:break
m,qcx,qcy=best; print('module',round(m,2),'center',qcx,qcy,'lens h',by1-by0)
SS=4
X,Y=np.meshgrid(np.arange(bx0*SS,bx1*SS)/SS+.125,np.arange(by0*SS,by1*SS)/SS+.125)
dx,dy=X-qcx,Y-qcy; u=dx*c+dy*s; v=-dx*s+dy*c
iu=np.floor(u/m+N/2).astype(int); iv=np.floor(v/m+N/2).astype(int)
inQ=(iu>=0)&(iu<N)&(iv>=0)&(iv<N); inZ=(iu>=-QZ)&(iu<N+QZ)&(iv>=-QZ)&(iv<N+QZ)
deco=np.random.default_rng(7).random((400,400))<0.38
dark=np.zeros(u.shape,bool); dark[inQ]=Q[iv[inQ],iu[inQ]]
o=~inZ; dark[o]=deco[(iv[o]+200)%400,(iu[o]+200)%400]
col=np.where(dark[...,None],np.array([20,18,16]),gold(X,Y,bx0,by0,bx1-bx0,by1-by0))
patch=np.array(Image.fromarray(col.astype('uint8')).resize((bx1-bx0,by1-by0),Image.LANCZOS)).astype(float)
lm=cv2.GaussianBlur(L8.astype(float),(3,3),0.7)[...,None]
reg=out[by0:by1,bx0:bx1]; out[by0:by1,bx0:bx1]=reg*(1-lm[by0:by1,bx0:bx1])+patch*lm[by0:by1,bx0:bx1]
img=Image.fromarray(np.clip(out,0,255).astype('uint8'))
# gold border around lens + thin dark line around QR zone
big=img.resize((W*4,H*4),Image.LANCZOS); d=ImageDraw.Draw(big)
cnts,_=cv2.findContours(L8,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
pts=[(int(p[0][0])*4,int(p[0][1])*4) for p in max(cnts,key=len)]
d.line(pts+[pts[0]],fill=(216,176,88),width=22,joint='curve')
h=(N/2+QZ)*m
corn=[(qcx+u*c-v*s,qcy+u*s+v*c) for u,v in ((-h,-h),(h,-h),(h,h),(-h,h))]
d.line([(x*4,y*4) for x,y in corn+[corn[0]]],fill=(120,88,30),width=6)
img=big.resize((W,H),Image.LANCZOS)
img.save('lift4_full.jpg',quality=95)
b=img.crop((50,60,1116,1120)); b.save('lift4_print.png')
dd=cv2.QRCodeDetector(); a0=cv2.imread('lift4_print.png')
for sc in (1,.6,.45,.35):
    a=cv2.resize(a0,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); ab=cv2.GaussianBlur(a,(3,3),0.9)
    print(sc,bool(dd.detectAndDecode(a)[0]),bool(dd.detectAndDecode(ab)[0]))
