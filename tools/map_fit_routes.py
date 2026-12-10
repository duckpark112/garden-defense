from PIL import Image,ImageDraw
import numpy as np,json
from scipy import ndimage as nd
src='/mnt/project-files/game/그림-보관/chapter_1_통그림_후보1.png'
a=np.array(Image.open(src).convert('RGB')).astype(int);R,Gc,B=a[...,0],a[...,1],a[...,2]
path=(R>185)&(Gc>150)&(B>90)&(R-B>35)&(R>=Gc)&(Gc-B>15)
path=nd.binary_opening(path,iterations=2);path=nd.binary_closing(path,iterations=8)
lab,n=nd.label(path);sz=nd.sum(path,lab,range(1,n+1));path=np.isin(lab,1+np.where(sz>20000)[0]);path=nd.binary_fill_holes(path)
T=1024/9;OX,OY=.5,.75
d=json.load(open('/mnt/project-files/game/map-guide/chapter_1_routes.json'))
inside=lambda x,y:0<=x<1024 and 0<=y<1536 and path[int(y),int(x)]
def resample(pts,step=.3):
    out=[pts[0]];acc=0
    P=[np.array(p,float) for p in pts]
    for p0,p1 in zip(P,P[1:]):
        L=np.linalg.norm(p1-p0);t=step-acc
        while t<=L:out.append(list(p0+(p1-p0)*t/L));t+=step
        acc=(acc+L)%step
    out.append(pts[-1]);return out
def center(p,q):
    x,y=(p[0]+OX)*T,(p[1]+OY)*T
    if not(20<x<1004 and 100<y<1510):return p
    dx,dy=q[0]-p[0],q[1]-p[1];L=np.hypot(dx,dy) or 1;nx,ny=-dy/L,dx/L
    if not inside(x,y):
        # find nearest inside along normal
        for s in range(1,60):
            for sg in(1,-1):
                if inside(x+sg*s*nx,y+sg*s*ny):x,y=x+sg*s*nx,y+sg*s*ny;break
            else:continue
            break
        else:return p
    lo=0
    while lo<90 and inside(x-(lo+1)*nx,y-(lo+1)*ny):lo+=1
    hi=0
    while hi<90 and inside(x+(hi+1)*nx,y+(hi+1)*ny):hi+=1
    if lo>=90 or hi>=90:  # plaza: keep
        return [x/T-OX,y/T-OY]
    m=(hi-lo)/2;return [(x+m*nx)/T-OX,(y+m*ny)/T-OY]
out={}
for k,pts in d['routes'].items():
    rs=resample(pts)
    c=[center(rs[i],rs[min(i+1,len(rs)-1)] if i<len(rs)-1 else rs[i]) if i<len(rs)-1 else rs[i] for i in range(len(rs))]
    c=np.array(c)
    for _ in range(4):  # smooth, keep ends
        c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
    out[k]=[[round(x,2),round(y,2)] for x,y in c[::2].tolist()]+([[round(c[-1][0],2),round(c[-1][1],2)]] if (len(c)-1)%2 else [])
dt=nd.distance_transform_edt(path)
for k in out:
    def depth(rt):
        ds=[]
        for (x0,y0),(x1,y1) in zip(rt,rt[1:]):
            for t in np.linspace(0,1,5):
                x,y=((x0+(x1-x0)*t)+OX)*T,((y0+(y1-y0)*t)+OY)*T
                if 30<x<994 and 100<y<1500:ds.append(dt[int(y),int(x)])
        return np.array(ds)
    a0,a1=depth(d['routes'][k]),depth(out[k]);print(k,len(out[k]),'inside',round((a0>0).mean(),2),'->',round((a1>0).mean(),2),' depth',round(a0.mean(),1),'->',round(a1.mean(),1),' min',round(a1.min(),1))
allow=[c for c in d['allow'] if c!=[1,4]]
json.dump({'routes':out,'allow':allow},open('ch1_fit.json','w'))
im=Image.open(src).convert('RGB');dr=ImageDraw.Draw(im)
for k,v in d['routes'].items():dr.line([((x+OX)*T,(y+OY)*T) for x,y in v],fill=(255,0,0),width=3)
for k,v in out.items():dr.line([((x+OX)*T,(y+OY)*T) for x,y in v],fill=(0,90,255),width=6)
for c,r in allow:x,y=(c+.5)*T,(r+.75)*T;dr.ellipse([x-50,y-50,x+50,y+50],outline=(255,255,255),width=4)
im.save('fitcheck.jpg',quality=85);im.resize((683,1024)).save('/tmp/fc.jpg')
