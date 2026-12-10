"""낱장 4장(1~4단계) → art/<id>_1~4.webp (320 정사각, 투명, 바닥선 통일, 몸통 기준 크기 통일)
사용: python3 plant_stages.py <id> s1.png s2.png s3.png s4.png [out=art] [F=0.82]
- 흰 배경이면 가장자리와 이어진 밝은 무채색을 지우고, 투명 PNG면 반투명 번짐(알파<128)과 작은 티끌을 지움
- 몸통 = 가장 큰 덩어리 중 '몸 색'(기본 초록) 픽셀. 
  몸통 높이 = 캔버스의 F, 화면에서 보이는 몸통 높이(×단계 크기)가 단계마다 커지게 (물방울 같은 장식은 계산에서 빼고, 캔버스를 넘으면 그 단계만 줄임)
- 바닥선 = 몸통 덩어리(외곽선 포함) 아래끝을 y=311(기존 그림과 같은 바닥)에 맞춤. 게임은 단계별 크기(SC)를 따로 곱함"""
import sys,numpy as np
from PIL import Image
from scipy import ndimage as nd
sid,files=sys.argv[1],sys.argv[2:6];out=sys.argv[6] if len(sys.argv)>6 else 'art'
N=320;BASE=311
import os;BODY=os.environ.get('BODY','green')  # 몸통 색(green/red). 예) BODY=red python3 plant_stages.py pepper ...
def clean(p):
    im=Image.open(p).convert('RGBA');a=np.array(im).astype(int);al=a[...,3]
    if (al<10).mean()<.05:  # 흰 배경
        R,G,B=a[...,0],a[...,1],a[...,2];bg=(R>225)&(G>225)&(B>225)&(np.ptp(a[...,:3],-1)<25)
        lab,_=nd.label(bg);edge=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
        al=np.where(np.isin(lab,list(edge)),0,255)
    al=np.where(al<128,0,255);m=al>0
    lab,n=nd.label(nd.binary_dilation(m,iterations=4));sz=nd.sum(m,lab,range(1,n+1))
    keep=np.isin(lab,1+np.where(sz>=max(sz)*.002)[0])&m
    a[...,3]=np.where(keep,255,0);a[~keep]=0
    return a.astype(np.uint8)
def body(a):
    R,G,B,A=[a[...,i].astype(int) for i in range(4)]
    g=(A>0)&((R>G+60)&(R>B+40) if BODY=='red' else (G>R+15)&(G>B+30))   # 몸통 색: 기본 초록, BODY=red 면 빨강
    lab,n=nd.label(nd.binary_closing(g,iterations=3));sz=nd.sum(g,lab,range(1,n+1))
    bm=lab==(1+np.argmax(sz));ys,xs=np.where(bm)
    # 바닥선 = 몸통을 감싼 덩어리(외곽선 포함)의 아래끝
    ml,_=nd.label(A>0);mb=ml==np.bincount(ml[bm]).argmax();my=np.where(mb)[0].max()
    return xs.min(),ys.min(),xs.max(),my
S=[clean(f) for f in files];info=[]
for a in S:
    ys,xs=np.where(a[...,3]>0);bx0,by0,bx1,by1=body(a)
    info.append(dict(full=(xs.min(),ys.min(),xs.max(),ys.max()),body=(bx0,by0,bx1,by1)))
# 단계마다: 몸통(초록 덩어리)의 긴 변이 캔버스의 F(기본 0.82)가 되게. 장식까지 캔버스를 넘으면 그 단계만 줄임
F=float(sys.argv[7]) if len(sys.argv)>7 else .82
def fit(d):
    fx0,fy0,fx1,fy1=d['full'];bx0,by0,bx1,by1=d['body'];s=F*N/(by1-by0);cxb=(bx0+bx1)/2  # by1=외곽선 포함 아래끝
    lim=[(BASE-2)/max(1,by1-fy0),(N/2-2)/max(1,cxb-fx0,fx1-cxb)]
    if fy1>by1+2:lim.append((N-1-BASE)/(fy1-by1))
    return min([s]+lim)
SC=[.76,.86,1.01,1.21]  # 게임 단계별 크기(index.html SC와 같게)
sc=[fit(d) for d in info];vis=[sc[i]*(info[i]['body'][3]-info[i]['body'][1])*SC[i] for i in range(4)]
for i in (2,1,0):  # 화면에서 보이는 몸통 높이가 단계마다 꼭 커지게(앞 단계를 줄임)
    if vis[i]>vis[i+1]*.9:sc[i]*=vis[i+1]*.9/vis[i];vis[i]=vis[i+1]*.9
print('보이는 몸통 높이(칸):',[round(v/N,2) for v in vis])
for i,(a,d) in enumerate(zip(S,info),1):
    bx0,by0,bx1,by1=d['body'];s=sc[i-1];im=Image.fromarray(a)
    im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
    c=Image.new('RGBA',(N,N),(0,0,0,0));ox=round(N/2-(bx0+bx1)/2*s);oy=round(BASE-by1*s);c.alpha_composite(im,(ox,oy)) if ox>=0 and oy>=0 else c.paste(im,(ox,oy),im)
    c.save(f'{out}/{sid}_{i}.webp',quality=90,method=6);print(i,'scale',round(s,3),'bbox',c.getbbox())
