"""가로 N칸 작물 성장 시트 → 단계별 투명 그림 자동 잘라내기
사용법: python3 crop_sheet.py 시트.png 작물id [칸수=4] [출력폴더=art] [크기=256]
  예) python3 crop_sheet.py carrot_sheet.png carrot  → art/crop_carrot_0.webp ~ crop_carrot_3.webp
하는 일
 1. 크림/흰 바탕과 투명 바깥을 지움
 2. 둥근 테두리(그림 전체를 감싸는 큰 덩어리)를 지움
 3. 가장 큰 덩어리 N개(식물+흙)로 칸을 나누고, 가까운 작은 조각은 그 칸에 붙임
 4. 노란 반짝 선·화살표(노랑/연주황 작은 덩어리)는 지움, 노란 꽃술 옆 흰 꽃잎은 남김
 5. N장을 같은 크기 캔버스에, 같은 바닥선·가운데 정렬로 저장 (단계별 크기 비율은 원본 그대로)
"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage

def run(src, cid, n=4, out='art', size=256):
    im = Image.open(src).convert('RGBA'); a = np.array(im).astype(float)
    rgb, al = a[..., :3], a[..., 3]
    mx, mn = rgb.max(2), rgb.min(2); R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    H, W = al.shape
    bg = (al < 40) | ((mn > 222) & (mx - mn < 30))
    # 흰 꽃잎 살리기: 바탕색 영역 중 노란 꽃술 바로 옆에 있는 닫힌 조각은 그림으로 둠
    yel = (R > 215) & (G > 160) & (B < 130) & (al >= 40)
    bl, bn = ndimage.label(bg & (al >= 40))
    if bn:
        big_bg = np.argmax(ndimage.sum(bg, bl, range(1, bn + 1))) + 1
        near_y = ndimage.binary_dilation(yel, iterations=3)
        for q in set(np.unique(bl[near_y])) - {0, big_bg}:
            reg = bl == q
            if reg.sum() < .01 * H * W: bg &= ~reg
    fg = ndimage.binary_closing(~bg, iterations=1)
    lab, k = ndimage.label(fg, structure=np.ones((3, 3)))
    objs = ndimage.find_objects(lab)
    comps = []
    for i, sl in enumerate(objs, 1):
        ys, xs = sl; h, w = ys.stop - ys.start, xs.stop - xs.start
        m = lab[sl] == i; area = m.sum()
        if area < 30: continue
        if w > .8 * W: continue                                   # 테두리(가로로 거의 다 덮는 덩어리)
        c = rgb[sl][m].mean(0)
        yellow = c[0] > 200 and c[1] > 165 and c[2] < 175               # 반짝 선·화살표
        brown = 130 < c[0] < 235 and 80 < c[1] < 170 and c[2] < 120 and c[0] - c[2] > 70
        comps.append(dict(i=i, sl=sl, area=area, cx=(xs.start + xs.stop) / 2, cy=(ys.start + ys.stop) / 2,
                          bottom=ys.stop, yellow=yellow, brown=brown))
    comps = [c for c in comps if not (c['yellow'] and c['area'] < .02 * H * W)]
    big = sorted(comps, key=lambda c: -c['area'])[:n]                 # 가장 큰 N덩어리 = 각 단계(식물+흙)
    if len(big) < n: raise SystemExit(f'그림 덩어리를 {len(big)}개만 찾았어요 (필요 {n})')
    big.sort(key=lambda c: c['cx']); centers = [c['cx'] for c in big]
    pieces = []
    for j in range(n):
        keep = np.zeros_like(fg)
        for c in comps:
            if min(range(n), key=lambda q: abs(centers[q] - c['cx'])) == j: keep |= lab == c['i']
        holes = ndimage.binary_fill_holes(keep) & ~keep; hl, hn = ndimage.label(holes)   # 아주 작은 구멍만 메움(잎 사이 바탕은 투명 유지)
        for q, sz in enumerate(ndimage.sum(holes, hl, range(1, hn + 1)), 1):
            if sz < 60: keep |= hl == q
        ys, xs = np.where(keep); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        alpha = ndimage.gaussian_filter(keep.astype(float), .6)[y0:y1, x0:x1]
        px = np.dstack([rgb[y0:y1, x0:x1], np.clip(alpha * 255, 0, 255)]).astype('uint8')
        sx = (x0 + x1) / 2 - x0
        pieces.append((Image.fromarray(px, 'RGBA'), sx))
    # 같은 캔버스·같은 바닥선
    half = max(max(sx, p.width - sx) for p, sx in pieces); S = int(max(2 * half, max(p.height for p, _ in pieces)) * 1.04)
    for j, (p, sx) in enumerate(pieces):
        cv = Image.new('RGBA', (S, S)); cv.paste(p, (int(S / 2 - sx), S - p.height - int(S * .02)), p)
        cv.resize((size, size), Image.LANCZOS).save(f'{out}/crop_{cid}_{j}.webp', quality=90, method=6)
        print(f'{out}/crop_{cid}_{j}.webp', p.size)

if __name__ == '__main__':
    a = sys.argv
    run(a[1], a[2], int(a[3]) if len(a) > 3 else 4, a[4] if len(a) > 4 else 'art', int(a[5]) if len(a) > 5 else 256)
