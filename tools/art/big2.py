import math,sys
from PIL import Image, ImageDraw, ImageFont, ImageChops
import numpy as np
B=158; S=18.0; HW=3.95*S; HL=2.85*S; SW=0.365*S; RC=0.22*S; G=120
class T:
    def __init__(s,x,y,h=0): s.x=x;s.y=y;s.h=h;s.p=[(x,y)]
    def d(s): r=math.radians(s.h); return (math.sin(r),-math.cos(r))
    def fwd(s,n):
        dx,dy=s.d(); s.x+=dx*n; s.y+=dy*n; s.p.append((s.x,s.y)); return s
    def arc(s,r,a):
        n=max(2,int(abs(a)/3))
        for i in range(n):
            st=a/n; ch=2*r*math.sin(math.radians(abs(st))/2)
            s.h+=st/2; dx,dy=s.d(); s.x+=dx*ch; s.y+=dy*ch; s.h+=st/2; s.p.append((s.x,s.y))
        return s
def stroke(dr,pts,k,col,w=None,cap=False):
    w=w or S
    for i in range(len(pts)-1):
        (x0,y0),(x1,y1)=pts[i],pts[i+1]; L=math.hypot(x1-x0,y1-y0)
        if L<1e-6: continue
        nx,ny=-(y1-y0)/L*w/2,(x1-x0)/L*w/2
        dr.polygon([((x0+nx)*k,(y0+ny)*k),((x1+nx)*k,(y1+ny)*k),((x1-nx)*k,(y1-ny)*k),((x0-nx)*k,(y0-ny)*k)],fill=col)
        if i>0 or cap: dr.ellipse([(x0-w/2)*k,(y0-w/2)*k,(x0+w/2)*k,(y0+w/2)*k],fill=col)
def rounded(P,idx,r):
    out=[]; n=len(P)
    for i,(x,y) in enumerate(P):
        if i not in idx: out.append((x,y)); continue
        ax,ay=P[i-1]; bx,by=P[(i+1)%n]
        la=math.hypot(ax-x,ay-y); lb=math.hypot(bx-x,by-y)
        ua=((ax-x)/la,(ay-y)/la); ub=((bx-x)/lb,(by-y)/lb)
        th=math.acos(max(-1,min(1,ua[0]*ub[0]+ua[1]*ub[1]))); dd=min(r/math.tan(th/2),la*0.45,lb*0.45)
        p0=(x+ua[0]*dd,y+ua[1]*dd); p1=(x+ub[0]*dd,y+ub[1]*dd)
        for j in range(7):
            t=j/6; out.append(((1-t)**2*p0[0]+2*t*(1-t)*x+t*t*p1[0],(1-t)**2*p0[1]+2*t*(1-t)*y+t*t*p1[1]))
    return out
def head(dr,t,k,col,f=1.0):
    dx,dy=t.d(); px,py=-dy,dx; ex,ey=t.x,t.y; hl=HL*f; hw=HW*f; sw=SW*f
    tip=(ex+dx*(hl-sw),ey+dy*(hl-sw)); bx,by=tip[0]-dx*hl,tip[1]-dy*hl
    P=[tip,(bx+px*hw/2,by+py*hw/2),(ex+px*S/2,ey+py*S/2),(ex-px*S/2,ey-py*S/2),(bx-px*hw/2,by-py*hw/2)]
    P=rounded(P,{0,1,4},RC)
    dr.polygon([(x*k,y*k) for x,y in P],fill=col)
def arrow(dr,t,k,col=255,f=1.0): stroke(dr,t.p,k,col); head(dr,t,k,col,f)
def dot(dr,x,y,r,k,col=255): dr.ellipse([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],fill=col)
def ring(dr,cx,cy,R,k,a0,a1,col):
    pts=[]; a=a0
    while a>a1: r=math.radians(a); pts.append((cx+R*math.sin(r),cy-R*math.cos(r))); a-=3
    r=math.radians(a1); pts.append((cx+R*math.sin(r),cy-R*math.cos(r)))
    stroke(dr,pts,k,col,cap=True)
def rb(dr,k,exitdeg,hd=None):
    hd=exitdeg if hd is None else hd
    cx,cy,R=300,300,1.7*S
    ring(dr,cx,cy,R,k,360,0,G)
    stroke(dr,[(cx,cy+R+S/2+0.6*S),(cx,cy+R)],k,255)
    ring(dr,cx,cy,R,k,180,exitdeg,255)
    r=math.radians(exitdeg); t=T(cx+R*math.sin(r),cy-R*math.cos(r),hd); dot(dr,t.x,t.y,S/2,k); t.fwd(S/2+1.2*S); arrow(dr,t,k,255,0.87)
KR,KA,KM=0.85,67,0.7           # kink (6, 8)
def slight(): return T(300,300).fwd(1.8*S).arc(2.9*S,54).fwd(1.0*S)   # gentle curve (4, 7)
def draw(kind,dr,k):
    s=S
    if kind=='right': arrow(dr,T(300,300).fwd(3.6*s).arc(0.9*s,90).fwd(2.655*s),k)
    elif kind=='straight': arrow(dr,T(300,300).fwd(4.475*s),k)
    elif kind=='uturn': arrow(dr,T(300,300).fwd(3.925*s).arc(1.762*s,-180).fwd(1.5*s),k)
    elif kind=='slight': arrow(dr,slight(),k)
    elif kind=='sharp': arrow(dr,T(300,300).fwd(4.0*s).arc(0.9*s,135).fwd(1.0*s),k)
    elif kind=='keep': arrow(dr,T(300,300).fwd(1.35*s).arc(KR*s,KA).fwd(KM*s).arc(KR*s,-KA).fwd(1.7*s),k)
    elif kind=='exit':
        stroke(dr,T(300,300).fwd(6.6*s).p,k,G); arrow(dr,slight(),k)
    elif kind=='onramp':
        g=T(300+3.58*s,300).fwd(1.2*s).arc(2*s,-42).fwd(1.14*s).arc(2*s,42).fwd(0.3*s); stroke(dr,g.p,k,G)
        arrow(dr,T(300,300).fwd(1.2*s).arc(2*s,42).fwd(1.14*s).arc(2*s,-42).fwd(0.9*s),k)
    elif kind=='start':
        P=[(300,200),(349,306),(300,278),(251,306)]; dr.polygon([(x*k,y*k) for x,y in rounded(P,{0,1,3},RC)],fill=255)
    elif kind=='arrive':
        arrow(dr,T(300,300).fwd(2.4*s),k); dot(dr,300,300-2.4*s-(HL-SW)-1.5*s,0.8*s,k)
    elif kind=='arrive_r':
        arrow(dr,T(300,300).fwd(2.4*s),k); dot(dr,300+3.0*s,300-2.4*s-(HL-SW)-0.3*s,0.8*s,k)
    elif kind=='rb1': rb(dr,k,90)
    elif kind=='rb2': rb(dr,k,0)
    elif kind=='rb3': rb(dr,k,-90)
    elif kind=='rb10': rb(dr,k,-58)
def render(kind,size,box=True):
    ss=4; k=size/B*ss
    im=Image.new('L',(int(600*k),int(600*k)),0); draw(kind,ImageDraw.Draw(im),k)
    bb=im.getbbox(); c=im.crop(bb)
    if not box: return c.resize((max(1,round(c.size[0]/ss)),max(1,round(c.size[1]/ss))),Image.LANCZOS)
    out=Image.new('L',(size*ss,size*ss),0); out.paste(c,((size*ss-c.size[0])//2,(size*ss-c.size[1])//2))
    out=out.resize((size,size),Image.LANCZOS)
    return out.point(lambda v: 255 if v>190 else (G if v>60 else 0)), (c.size[0]/ss,c.size[1]/ss)
