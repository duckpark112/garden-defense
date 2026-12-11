# 챕터2 맵 길 따기(1단계): python3 tools/map2_trace.py → /tmp/m2s/seg.json. 그림 경로·/tmp/m2 마스크(M2.npy, sk.npy)는 스크립트 안에서 바꿔 쓰기
import json,math,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
M=np.load('/tmp/m2s/M2.npy');S=np.load('/tmp/m2s/sk.npy')
ys,xs=np.nonzero(S);SK=np.stack([xs,ys],1).astype(float)
SEG=dict(
 A=[(150,100),(150,300),(165,375),(150,435),(90,495),(38,585),(30,660),(60,720),(150,772),(255,802),(300,840)],
 B=[(445,100),(440,322),(450,390),(510,450),(600,480),(675,495),(705,510)],
 C=[(690,100),(690,285),(683,360),(705,450),(705,510)],
 J=[(705,510),(705,570),(630,615),(525,645),(435,705),(405,765),(450,825),(495,848)],
 BR=[(495,848),(400,845),(300,840)],
 S=[(495,848),(510,870),(555,945),(525,1020),(405,1065),(225,1110),(90,1140),(60,1155)],
 W=[(300,840),(285,862),(165,885),(60,945),(30,1050),(45,1140),(60,1155)],
 X=[(60,1155),(30,1275),(60,1350),(180,1425),(375,1440),(570,1455),(645,1515),(660,1605),(570,1665),(450,1725),(435,1800),(435,1880)],
)
def dens(P,step=15):
  out=[P[0]]
  for p,q in zip(P,P[1:]):
    d=math.dist(p,q);n=max(1,int(d//step))
    for k in range(1,n+1):out.append((p[0]+(q[0]-p[0])*k/n,p[1]+(q[1]-p[1])*k/n))
  return out
def snap(P):
  o=[]
  for i,(x,y) in enumerate(P):
    if y<300 or y>1720 or i==0 or i==len(P)-1:o.append((x,y));continue
    d=np.hypot(SK[:,0]-x,SK[:,1]-y);j=d.argmin()
    o.append(tuple(SK[j]) if d[j]<35 else (x,y))
  # smooth x3
  for _ in range(3):o=[o[0]]+[((o[i-1][0]+o[i][0]*2+o[i+1][0])/4,(o[i-1][1]+o[i][1]*2+o[i+1][1])/4) for i in range(1,len(o)-1)]+[o[-1]]
  return o
R={k:snap(dens(v)) for k,v in SEG.items()}
json.dump(R,open('/tmp/m2s/seg.json','w'))
im=Image.open('/mnt/project-files/game/그림-대기/전투맵2/map2_개울가꽃밭_v2_추천.png').convert('RGB');d=ImageDraw.Draw(im)
cols=dict(A=(255,0,0),B=(0,0,255),C=(255,0,255),J=(0,160,0),BR=(0,0,0),S=(0,200,255),W=(120,0,200),X=(255,120,0))
for k,P in R.items():d.line(P,fill=cols[k],width=7)
im.resize((564,1239)).save('/tmp/m2s/ov.png')
pts=[p for P in R.values() for p in P if 300<p[1]<1700];print('on',sum(M[int(y),int(x)] for x,y in pts)/len(pts))
DT=ndimage.distance_transform_edt(~S);print('within20',np.mean([DT[int(y),int(x)]<20 for x,y in pts]))
