import segno, numpy as np, math, cv2
from PIL import Image, ImageDraw, ImageFilter
URL='https://claude.ai/artifact/CYV65gy9Fiwih5s3krZi3L'
Q=np.array(segno.make_qr(URL,version=3,error='l',boost_error=False).matrix,dtype=bool); N=len(Q)
base=Image.open('emb_full.jpg').convert('RGB'); W,H=base.size   # lens already filled with gold pattern
QZ=3; S=186; m=S/(N+2*QZ)
x0,y0=660-S//2,796
SS=6
def goldarr(w,h):
    t=np.arange(h)[:,None]/h; x=np.arange(w)[None,:]/w
    g=0.5+0.5*np.cos((t*1.2+x*0.7)*math.pi)
    a=np.array([244,214,132]); b=np.array([214,172,86])
    return b+(a-b)*g[...,None]
big=goldarr(S*SS,S*SS)
yy,xx=np.mgrid[0:S*SS,0:S*SS]/ (m*SS)
iu=np.floor(xx-QZ).astype(int); iv=np.floor(yy-QZ).astype(int)
inQ=(iu>=0)&(iu<N)&(iv>=0)&(iv<N)
dark=np.zeros(inQ.shape,bool); dark[inQ]=Q[iv[inQ],iu[inQ]]
big[dark]=(18,16,14)
tile=Image.fromarray(big.astype('uint8')).resize((S,S),Image.LANCZOS)
tm=Image.new('L',(S*4,S*4),0); ImageDraw.Draw(tm).rounded_rectangle((0,0,S*4-1,S*4-1),64,fill=255); tm=tm.resize((S,S),Image.LANCZOS)
im=base.copy()
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle((x0-6,y0-4,x0+S+6,y0+S+8),20,fill=200)
im=Image.composite(Image.new('RGB',(W,H),(12,11,10)),im,sh.filter(ImageFilter.GaussianBlur(4)))
im.paste(tile,(x0,y0),tm)
b4=im.resize((W*4,H*4),Image.LANCZOS); ImageDraw.Draw(b4).rounded_rectangle(((x0-2)*4,(y0-2)*4,(x0+S+1)*4,(y0+S+1)*4),68,outline=(170,128,50),width=8); im=b4.resize((W,H),Image.LANCZOS)
b=im.crop((50,120,1116,1120)); b.save('rob_print.png')
print('module px',round(m,2))
d=cv2.QRCodeDetector(); a0=cv2.imread('rob_print.png')
for sc in (1,.6,.45,.35):
    a=cv2.resize(a0,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    ab=cv2.GaussianBlur(a,(3,3),0.9)
    print(sc, bool(d.detectAndDecode(a)[0]), bool(d.detectAndDecode(ab)[0]))
im.crop((380,740,1000,1010)).resize((1240,540)).save('z6.png')
