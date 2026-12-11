import sys
from PIL import Image, ImageDraw
from collections import deque
src,out=sys.argv[1],sys.argv[2]
im=Image.open(src).convert('RGBA')
def fill(img,pred,seeds=None):
    w,h=img.size;px=img.load();seen=set();q=deque(seeds or [(0,0),(w-1,0),(0,h-1),(w-1,h-1)]+[(x,0) for x in range(0,w,4)]+[(x,h-1) for x in range(0,w,4)]+[(0,y) for y in range(0,h,4)]+[(w-1,y) for y in range(0,h,4)])
    while q:
        p=q.popleft()
        if p in seen:continue
        x,y=p
        if not(0<=x<w and 0<=y<h):continue
        seen.add(p)
        if not pred(px[x,y]):continue
        px[x,y]=(0,0,0,0)
        q.extend([(x+1,y),(x-1,y),(x,y+1),(x,y-1)])
    return img
green=lambda c:c[3] and c[1]>c[0]+18 and c[1]>c[2]+18   # 바탕 초록
def piece(box,name,pred=green):
    p=fill(im.crop(box),pred);p=p.crop(p.getbbox());p.save(f'{out}/{name}.png');print(name,p.size)
piece((34,332,818,482),'upg_card')
piece((34,1440,818,1564),'upg_card2')
piece((300,112,545,312),'upg_cat')
piece((290,1366,560,1432),'upg_sprout',lambda c:green(c) and sum(c[:3])<440)
# 버튼: 카드색(밝은 연두) 바깥 지우기 = 밝은 것
light=lambda c:c[3] and sum(c[:3])>420
piece((636,354,792,458),'upg_btn',light)
# 카드 속 그려진 버튼 지우기: 같은 줄의 가운데 결을 오른쪽에 덮어씀(코드 버튼을 따로 얹으니까)
for n in('upg_card','upg_card2'):
    c=Image.open(f'{out}/{n}.png');w=c.width;L=80
    for x in range(L,w-L,200):c.paste(c.crop((L,0,L+200,c.height)),(x,0))
    c.paste(c.crop((0,0,L,c.height)).transpose(0),(w-L,0));c.save(f'{out}/{n}.png')
# 바탕 타일: 애벌레·알약 없는 초록 부분. 반 칸 밀어서 가운데로 섞어 이음매 없게
t=im.crop((30,112,320,330)).convert('RGB');w,h=t.size
sh=Image.new('RGB',(w,h));sh.paste(t,(-w//2,-h//2));sh.paste(t,(w-w//2,-h//2));sh.paste(t,(-w//2,h-h//2));sh.paste(t,(w-w//2,h-h//2))
m=Image.new('L',(w,h))
mp=m.load()
for y in range(h):
    for x in range(w):
        d=min(x,w-1-x,y,h-1-y);mp[x,y]=max(0,255-int(d*255/40))
Image.composite(sh,t,m).save(f'{out}/upg_bg.png')
# 테두리: 왼쪽 가장자리 크림 띠로 9칸 틀
L=im.crop((0,420,26,1300)).convert('RGBA');e=26;S=120
F=Image.new('RGBA',(S,S),(0,0,0,0))
side=L.resize((e,S));F.paste(side,(0,0));F.paste(side.transpose(0),(S-e,0))
top=L.rotate(-90,expand=True).resize((S,e));F.paste(top.transpose(1),(0,0));F.paste(top,(0,S-e))
F.save(f'{out}/upg_frame.png')
