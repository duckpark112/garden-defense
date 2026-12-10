# 게임에 쓰인 글자만 남겨 폰트 용량 줄이기. 글자(대사·설명)를 바꾼 뒤 다시 실행.
# 사용: python3 tools/font_subset.py <원본폴더(fonts-src)>  → fonts/dongdong.woff2, fonts/donghwa.woff2
import sys, os, subprocess
src = sys.argv[1]; root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
chars = set(html) | set(chr(c) for c in range(0x20, 0x7f)) | set('…·★☆♥→←↑↓①②③④⑤')
chars = ''.join(sorted(c for c in chars if c.isprintable()))
tf = '/tmp/_subset_chars.txt'; open(tf, 'w', encoding='utf-8').write(chars)
for name, f in [('dongdong', 'Cafe24Dongdong.woff'), ('donghwa', 'NanumDongHwaDdoBag.woff2')]:
    out = os.path.join(root, 'fonts', name + '.woff2')
    subprocess.run(['pyftsubset', os.path.join(src, f), '--text-file=' + tf, '--flavor=woff2', '--layout-features=*', '--output-file=' + out], check=True)
    print(name, os.path.getsize(out) // 1024, 'KB')
