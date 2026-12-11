# 챕터2 맵 2단계: seg.json + 풀밭 마스크 → 길 6개(A/B/C-W/S)·심는 칸 allow 23곳 (fit.json → CHMAP[2])
import json,math,numpy as np
from scipy import ndimage
G=np.load('/tmp/m2/G.npy')
lab,n=ndimage.label(G)
P=[]
for i in range(1,n+1):
  ys,xs=np.nonzero(lab==i)
  if len(xs)<4000:continue
  P.append((xs.mean(),ys.mean(),len(xs),xs.max()-xs.min(),ys.max()-ys.min()))
P=[p for p in P if 250<p[1]<1720]
P.sort(key=lambda p:p[1])
for p in P:print([round(v) for v in p])
print(len(P))
T=94;Y0=200;ROWS=16
R=json.load(open('/tmp/m2s/seg.json'))
def cut(pts,step=50):
  o=[pts[0]]
  for p in pts[1:]:
    if math.dist(o[-1],p)>=step:o.append(p)
  if o[-1]!=pts[-1]:o.append(pts[-1])
  return o
A,B,C,J,BR,S,W,X=[R[k] for k in 'A B C J BR S W X'.split()]
rev=lambda v:v[::-1]
routes={'A-W':A+W+X,'A-S':A+rev(BR)+S+X,'B-S':B+J+S+X,'C-S':C+J+S+X,'B-W':B+J+BR+W+X,'C-W':C+J+BR+W+X}
out={}
for k,v in routes.items():
  v=cut(v)
  q=[[round(x/T-.5,2),round((y-Y0)/T-.5,2)] for x,y in v]
  q[0][1]=-1.0; q[-1][1]=16.4
  out[k]=q
on=set()
for v in out.values():
  Q=[(x+.5,y+.5) for x,y in v]
  for (a,b),(c,d) in zip(Q,Q[1:]):
    l=math.hypot(c-a,d-b)
    for s in range(int(l*4)+1):
      t=s/(l*4) if l else 0;on.add((math.floor(a+(c-a)*t),math.floor(b+(d-b)*t)))
allow=[];used=set()
for x,y,*_ in P:
  u,v=x/T,(y-Y0)/T
  cands=sorted([(c,r) for c in range(9) for r in range(ROWS) if (c,r) not in on and (c,r) not in used],key=lambda cr:math.hypot(cr[0]+.5-u,cr[1]+.5-v))
  c,r=cands[0];used.add((c,r))
  allow.append([c,r,round(u-c-.5,2),round(v-r-.5,2)])
  print((round(x),round(y)),'->',c,r,allow[-1][2:],'' if (math.floor(u),math.floor(v))==(c,r) else 'MOVED')
json.dump({'routes':out,'allow':allow},open('/tmp/m2s/fit.json','w'))
print(len(allow),{k:len(v) for k,v in out.items()})
