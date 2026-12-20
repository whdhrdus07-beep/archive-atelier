#!/usr/bin/env python3
"""🗄️ 아카이브 아틀리에 이미지 최적화 — 원본 PNG/JPG/WEBP → WebP(전체·썸네일) 변환.

- work/discord-archive/{strawberry-kingdom,dm-belli}/images/* → work/archive-atelier/assets/{full,thumb}/{sk,dm}/*.webp
- .txt 는 assets/docs/sk/ 로 복사, .mov 는 poster(webp) 생성 + 원본 복사
- 변환 결과(크기·해상도)를 data/images.json 에 기록
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[3]
SRC = {
    'sk': ROOT / 'work/discord-archive/strawberry-kingdom/images',
    'dm': ROOT / 'work/discord-archive/dm-belli/images',
}
OUT = ROOT / 'work/archive-atelier/assets'
FULL_MAX = 1920
THUMB_MAX = 480
FULL_Q = 84
THUMB_Q = 72
IMG_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.bmp'}

Image.MAX_IMAGE_PIXELS = None


def has_alpha(im):
    return im.mode in ('RGBA', 'LA', 'PA') or ('transparency' in im.info)


def to_webp(im, dst, max_side, quality, alpha):
    im = ImageOps.exif_transpose(im)
    if has_alpha(im):
        im = im.convert('RGBA')
        alpha = True
    else:
        im = im.convert('RGB')
    w, h = im.size
    if max(w, h) > max_side:
        scale = max_side / float(max(w, h))
        im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, 'WEBP', quality=quality, method=6, exact=alpha)
    return im.size, alpha


def main():
    info = {}
    stats = {'count': 0, 'orig_bytes': 0, 'full_bytes': 0, 'thumb_bytes': 0}
    for src_key, sdir in SRC.items():
        files = sorted(p for p in sdir.iterdir() if p.is_file())
        for p in files:
            ext = p.suffix.lower()
            base = p.stem
            key = f'{src_key}/{base}'
            stats['orig_bytes'] += p.stat().st_size
            if ext in IMG_EXT:
                try:
                    with Image.open(p) as im:
                        im.load()
                        orig_size = im.size
                        alpha = has_alpha(im)
                        fsize, _ = to_webp(im.copy(), OUT / 'full' / src_key / (base + '.webp'), FULL_MAX, FULL_Q, alpha)
                    with Image.open(p) as im2:
                        tsize, _ = to_webp(im2, OUT / 'thumb' / src_key / (base + '.webp'), THUMB_MAX, THUMB_Q, alpha)
                    fb = (OUT / 'full' / src_key / (base + '.webp')).stat().st_size
                    tb = (OUT / 'thumb' / src_key / (base + '.webp')).stat().st_size
                    stats['full_bytes'] += fb
                    stats['thumb_bytes'] += tb
                    stats['count'] += 1
                    info[key] = {
                        'kind': 'image', 'orig': p.name, 'ext': ext,
                        'ow': orig_size[0], 'oh': orig_size[1],
                        'w': fsize[0], 'h': fsize[1],
                        'tw': tsize[0], 'th': tsize[1],
                        'alpha': alpha, 'bytes': fb,
                    }
                except Exception as e:  # noqa: BLE001
                    print('이미지 변환 실패', p, e, file=sys.stderr)
                    info[key] = {'kind': 'file', 'orig': p.name, 'ext': ext, 'error': str(e)}
            elif ext == '.mov':
                docs = OUT / 'docs' / src_key
                docs.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, docs / p.name)
                poster_png = docs / (base + '_poster.png')
                subprocess.run(
                    ['ffmpeg', '-y', '-loglevel', 'error', '-ss', '0.5', '-i', str(p),
                     '-frames:v', '1', '-vf', "scale='min(1280,iw)':-2", str(poster_png)],
                    check=False,
                )
                poster = OUT / 'thumb' / src_key / (base + '_poster.webp')
                psize = None
                if poster_png.exists() and poster_png.stat().st_size > 0:
                    with Image.open(poster_png) as pim:
                        pim.load()
                        psize, _ = to_webp(pim, poster, THUMB_MAX, THUMB_Q, False)
                        to_webp(pim, OUT / 'full' / src_key / (base + '_poster.webp'), FULL_MAX, FULL_Q, False)
                    poster_png.unlink()
                stats['orig_bytes'] += (docs / p.name).stat().st_size
                info[key] = {
                    'kind': 'video', 'orig': p.name, 'ext': ext,
                    'file': f'assets/docs/{src_key}/{p.name}',
                    'poster': bool(psize), 'tw': psize[0] if psize else 0, 'th': psize[1] if psize else 0,
                }
            else:
                docs = OUT / 'docs' / src_key
                docs.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, docs / p.name)
                info[key] = {'kind': 'text' if ext == '.txt' else 'file', 'orig': p.name, 'ext': ext,
                             'file': f'assets/docs/{src_key}/{p.name}'}
    (ROOT / 'work/archive-atelier/data/images.json').write_text(
        json.dumps(info, ensure_ascii=False, indent=0), encoding='utf-8')
    print(json.dumps(stats, ensure_ascii=False))
    print('orig MB %.1f → full %.1f MB + thumb %.1f MB' % (
        stats['orig_bytes'] / 1e6, stats['full_bytes'] / 1e6, stats['thumb_bytes'] / 1e6))
    print('entries', len(info))


if __name__ == '__main__':
    main()
