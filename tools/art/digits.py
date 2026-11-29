import math, big2
from big2 import *
W=0.64; w=0.15
def ell(cx,cy,rx,ry,a0,a1,n=40):
    return [(cx+rx*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def glyph(d,w=w):
    t=w/2; b=1-w/2; l=w/2; r=W-w/2; xm=W/2; rx=(W-w)/2
    if d==0: p=ell(xm,.5,rx,.5-t,0,360); return [p+p[1:3]]
    if d==1: return [[(0.10,0.27),(0.36,0.10)],[(0.36,0),(0.36,1)]]
    if d==2: return [ell(xm,t+.215,rx,.215,190,395)+[(l-0.02,b),(W,b)]]
    if d==3: return [ell(xm,t+.19,rx-.02,.19,205,450)[:-1]+ell(xm,b-.225,rx,.225,270,515)]
    if d==4: return [[(0.43,0.05),(l-0.03,0.71),(W+0.03,0.71)],[(0.45,0),(0.45,1)]]
    if d==5: return [[(r+t-0.03,t),(l+0.07,t),(l+0.02,0.47)]+ell(xm-.01,b-.25,rx,.25,222,510)]
    if d==6:
        p=ell(xm,b-.245,rx,.245,0,360); return [p+p[1:3],ell(xm+.02,.5,rx+.02,.5-t,318,180)+[(l,b-.245)]]
    if d==7: return [[(0,t),(r,t),(0.19,1.0)]]
    if d==8:
        p=ell(xm,t+.195,rx-.035,.195,0,360); q=ell(xm,b-.24,rx,.24,0,360); return [p+p[1:3],q+q[1:3]]
    if d==9: return [[(W-x,1-y) for x,y in s] for s in glyph(6,w)]
def number(dr,n,cx,cy,h,k,col=255,w_=w):
    ds=[int(c) for c in str(n)]; adv=[(0.50 if d==1 else W)+0.10 for d in ds]; tot=sum(adv)-0.10
    x=cx-tot*h/2
    for d,a in zip(ds,adv):
        ox=x-(0.06*h if d==1 else 0)
        for s in glyph(d,w_): stroke(dr,[(ox+px*h,cy-h/2+py*h) for px,py in s],k,col,w=w_*h)
        x+=a*h
if __name__=='__main__':
    k=4; im=Image.new('L',(900*k,330*k),0); dr=ImageDraw.Draw(im)
    for i in range(10): number(dr,i,50+i*85,70,100,k)
    for i,n in enumerate((10,12,14,17,19)): number(dr,n,90+i*170,230,100,k)
    im.resize((900,330),Image.LANCZOS).save('digits.png')
