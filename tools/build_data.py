#!/usr/bin/env python3
"""🗄️ 아카이브 아틀리에 데이터 빌더.

work/discord-archive/{strawberry-kingdom,dm-belli}/archive.json + data/images.json
→ work/archive-atelier/data/{meta.json,chat/*.json,gallery.json,links.json}
"""
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[3]
ARC = ROOT / 'work/discord-archive'
OUT = ROOT / 'work/archive-atelier/data'
CHAT = OUT / 'chat'
CHAT.mkdir(parents=True, exist_ok=True)

IMAGES = json.loads((OUT / 'images.json').read_text(encoding='utf-8'))
SK = json.loads((ARC / 'strawberry-kingdom/archive.json').read_text(encoding='utf-8'))
DM = json.loads((ARC / 'dm-belli/archive.json').read_text(encoding='utf-8'))
BUILT = '2026-12-27'

# ── 링크 정리 ────────────────────────────────────────────────
SKIP_DOMAINS = {
    'images-ext-1.discordapp.net', 'images-ext-2.discordapp.net', 'cdn.discordapp.com', 'media.discordapp.net',
    'repository-images.githubusercontent.com', 'opengraph.githubassets.com', 'shared.akamai.steamstatic.com',
    'assetstorev1-prd-cdn.unity3d.com', 'assets.cgtrader.com', 'booth.pximg.net', 'public-files.gumroad.com',
    'g-zgroup.pstatic.net', 'cf-studio.zepeto.me', 'cf-wk1-zepetoful.zepeto.io', 'i.ytimg.com', 'img.youtube.com',
    'pbs.twimg.com', 'video.twimg.com', 'pstatic.net',
}
SKIP_HOST_CONTAINS = ('discordapp.net', 'ytimg.com', 'githubusercontent.com', 'githubassets.com', 'pximg.net',
                      'steamstatic.com', 'zepetoful.zepeto.io', 'pstatic.net')
ASSET_EXT_RE = re.compile(r'\.(png|jpe?g|gif|webp|svg|bmp|ico|mp4|mov|webm|m4v|zip|psd|wav|mp3)(\?|$)', re.I)
PAGE_EXT_RE = re.compile(r'\.(html?|php|aspx?|jsp)(\?|$)', re.I)

CATS = {
    'youtube': {'label': '유튜브', 'emoji': '🎬'},
    'discord': {'label': '디스코드', 'emoji': '💬'},
    'notion': {'label': '노션', 'emoji': '📝'},
    'drive': {'label': '구글 드라이브', 'emoji': '📁'},
    'github': {'label': 'GitHub', 'emoji': '🐙'},
    'zepeto': {'label': '제페토 공식', 'emoji': '🎮'},
    'asset': {'label': '툴·에셋', 'emoji': '🛒'},
    'community': {'label': '커뮤니티·가이드', 'emoji': '🗣️'},
    'other': {'label': '기타', 'emoji': '🔗'},
}


def cat_of(host, url):
    h = host.lower()
    if h.endswith('youtube.com') or h == 'youtu.be':
        return 'youtube'
    if h in ('discord.gg', 'discord.com', 'discordapp.com'):
        return 'discord'
    if h.endswith('notion.so') or h.endswith('notion.site'):
        return 'notion'
    if h.endswith('drive.google.com') or h.endswith('docs.google.com'):
        return 'drive'
    if h.endswith('github.com'):
        return 'github'
    if 'zepeto' in h or h == 'z3p.me':
        return 'zepeto'
    if h in ('store.steampowered.com', 'rakurto.booth.pm', 'booth.pm', 'www.booth.pm', 'pekochun.gumroad.com',
             'gumroad.com', 'www.cgtrader.com', 'cgtrader.com', 'superhivemarket.com', 'www.superhivemarket.com',
             'www.fab.com', 'fab.com', 'sketchfab.com', 'www.sketchfab.com', 'www.artstation.com', 'artstation.com',
             'www.crealitycloud.com', 'crealitycloud.com', 'assetstore.unity.com'):
        return 'asset'
    if 'dcinside.com' in h:
        return 'community'
    return 'other'


def canonical_link(url):
    """이미지·CDN 주소를 걸러내고, 유튜브 링크는 한 가지 형태로 정리한다. (None이면 버림)"""
    try:
        u = url.strip().rstrip('.,)')
        p = urlparse(u)
    except Exception:
        return None
    host = p.netloc.lower().replace('www.', '') if p.netloc.lower().startswith('www.') else p.netloc.lower()
    if not host:
        return None
    raw_host = p.netloc.lower()
    if raw_host in SKIP_DOMAINS or any(s in raw_host for s in SKIP_HOST_CONTAINS):
        return None
    if ASSET_EXT_RE.search(p.path or ''):
        return None
    if p.path.lower().startswith('/image/') and ('notion' in host or 'discord' in host):
        return None
    if '/external/' in p.path or 'format=webp' in (p.query or ''):
        return None
    # 유튜브
    if host.endswith('youtube.com') or host == 'youtu.be' or host.endswith('youtube-nocookie.com'):
        vid = None
        short = False
        if host == 'youtu.be':
            vid = p.path.strip('/').split('/')[0]
        elif p.path == '/watch':
            vid = (parse_qs(p.query).get('v') or [None])[0]
        elif p.path.startswith('/shorts/'):
            vid = p.path.split('/')[2] if len(p.path.split('/')) > 2 else None
            short = True
        elif p.path.startswith('/live/'):
            vid = p.path.split('/')[2] if len(p.path.split('/')) > 2 else None
        elif p.path.startswith('/embed/'):
            vid = p.path.split('/')[2] if len(p.path.split('/')) > 2 else None
        if vid and re.fullmatch(r'[A-Za-z0-9_-]{6,20}', vid):
            t = (parse_qs(p.query).get('t') or [None])[0]
            out = f'https://www.youtube.com/watch?v={vid}'
            if t:
                out += f'&t={t}'
            return {'url': out, 'host': 'youtube.com', 'cat': 'youtube', 'short': short, 'ytid': vid, 'kind': 'video'}
        if p.path.startswith('/channel/'):
            ch = p.path.split('/')[2] if len(p.path.split('/')) > 2 else None
            if ch:
                return {'url': f'https://www.youtube.com/channel/{ch}', 'host': 'youtube.com', 'cat': 'youtube',
                        'ytid': None, 'kind': 'channel'}
        return None  # 유튜브 홈페이지 등
    # 디스코드 내부 채널 링크는 제외 (초대 링크만 유지)
    if host.endswith('discord.com') and p.path.startswith('/channels/'):
        return None
    if host.endswith('discord.com') and p.path.startswith('/invite/'):
        pass
    # 스팀 홈 · 구글플레이 · 기타
    if host == 'store.steampowered.com' and p.path in ('', '/'):
        return None
    norm_host = host[4:] if host.startswith('www.') else host
    clean = u.split('#')[0]
    return {'url': clean, 'host': norm_host, 'cat': cat_of(host, clean), 'ytid': None, 'kind': 'page'}


def embed_title(embeds):
    if not embeds:
        return ''
    parts = [x.strip() for x in str(embeds[0]).split('\n') if x.strip()]
    if not parts:
        return ''
    parts = [unicodedata.normalize('NFC', x) for x in parts]
    head = parts[0]
    if head.endswith(' on Notion') and len(parts) >= 2:
        return parts[1]
    if head == 'YouTube':
        if len(parts) >= 3:
            return parts[1] + ' — ' + parts[2]
        return parts[1] if len(parts) >= 2 else ''
    if head == 'Google Drive':
        return ''
    if head in ('Steam', 'GitHub', 'Gumroad', 'CGTrader'):
        return parts[1] if len(parts) >= 2 else head
    return head


def build_msgs(raw_msgs, src, chan_name, chan_key, yt_embeds, is_dm=False):
    out = []
    links_seen = []
    for m in raw_msgs:
        atts = []
        for a in m.get('attachments') or []:
            loc = a.get('local')
            if loc:
                base = Path(loc).stem
                key = f"{src}/{base}"
                inf = IMAGES.get(key, {})
                kind = inf.get('kind', 'image')
                atts.append({'k': key, 'kind': kind, 'o': a.get('original', ''), 'f': Path(loc).name, 'u': a.get('url', ''),
                             'w': inf.get('w', 0), 'h': inf.get('h', 0)})
            else:
                ext = Path(a.get('original', '')).suffix.lower()
                atts.append({'k': None, 'kind': 'zip' if ext == '.zip' else 'file', 'o': a.get('original', ''),
                             'u': a.get('url', ''), 'w': 0, 'h': 0})
        # 임베드: 링크 제목을 링크에 붙이기 위해
        emb = [unicodedata.normalize('NFC', str(e)) for e in (m.get('embeds') or [])]
        yt_titles = []
        nonyt_title = ''
        for e in emb:
            if e.startswith('YouTube'):
                yt_titles.append(embed_title([e]))
            elif not nonyt_title:
                nonyt_title = embed_title([e])
        cl = []
        seen = set()
        nonyt_used = False
        yt_i = 0
        for l in (m.get('links') or []):
            c = canonical_link(l)
            if not c:
                continue
            if c['url'] in seen:
                continue
            seen.add(c['url'])
            if c['kind'] == 'video':
                if yt_i < len(yt_titles) and yt_titles[yt_i]:
                    c['title'] = yt_titles[yt_i]
                yt_i += 1
            elif not nonyt_used and nonyt_title:
                c['title'] = nonyt_title
                nonyt_used = True
            cl.append(c)
        # 채널 링크가 영상 링크와 같이 있으면 채널 링크는 버림
        if any(c['kind'] == 'video' for c in cl):
            cl = [c for c in cl if c['kind'] != 'channel']
        for c in cl:
            links_seen.append((c, m))
        msg = {
            'id': m.get('id'),
            'a': m.get('author'),
            't': m.get('time_kst'),
            'c': m.get('content') or '',
        }
        if m.get('edited'):
            msg['e'] = 1
        if m.get('reply'):
            msg['r'] = m.get('reply')
        if cl:
            msg['cl'] = [{'u': c['url'], 't': c.get('title', ''), 's': 1 if c.get('short') else 0} for c in cl]
        if atts:
            msg['at'] = atts
        if emb:
            msg['em'] = emb
        if m.get('reactions'):
            msg['rx'] = m.get('reactions')
        if m.get('stickers'):
            msg['st'] = m.get('stickers')
        if m.get('system'):
            msg['sys'] = 1
            if m.get('system_text'):
                msg['stx'] = m.get('system_text')
            elif not msg['c']:
                msg['c'] = '스레드가 시작되었어요'
        out.append(msg)
    return out, links_seen


def main():
    meta = {
        'built': BUILT,
        'title': '🗄️ 아카이브 아틀리에',
        'subtitle': '딸기나라 딸기왕국 · 미로(벨리) DM 디스코드 아카이브',
        'cats': CATS,
        'sources': {},
    }
    gallery = []
    link_index = {}   # url -> record
    link_order = []
    total_msgs = 0
    total_images = 0

    # ── 딸기나라 딸기왕국 ──────────────────────────────────────
    sk = SK
    sk_sections = [
        {'id': 'channels', 'label': '채팅 · 공지 · 규칙 채널', 'items': []},
        {'id': 'threads', 'label': '포럼 게시글 (스레드)', 'items': []},
    ]
    sk_msgs_total = 0
    for c in sk['channels']:
        key = f"sk-ch-{c['id']}"
        yt_titles = {}
        msgs, links_seen = build_msgs(c['messages'], 'sk', c['name'], key, yt_titles)
        data = {
            'key': key, 'src': 'sk', 'kind': 'channel', 'name': c['name'], 'type': c.get('type'),
            'category': c.get('category'), 'topic': c.get('topic'), 'parent': None,
            'url': c.get('url'), 'count': c.get('message_count', len(msgs)),
            'first': c.get('first_time_kst'), 'last': c.get('last_time_kst'), 'msgs': msgs,
        }
        (CHAT / f'{key}.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        sk_msgs_total += len(msgs)
        sk_sections[0]['items'].append({
            'key': key, 'name': c['name'], 'type': c.get('type'), 'category': c.get('category'),
            'count': c.get('message_count', len(msgs)), 'first': c.get('first_time_kst'), 'last': c.get('last_time_kst'),
            'thread_count': c.get('thread_count', 0), 'topic': c.get('topic'),
        })
        for m in msgs:
            for a in m.get('at', []):
                if a['kind'] == 'image':
                    gallery.append({'k': a['k'], 'src': 'sk', 'chKey': key, 'ch': c['name'], 'a': m.get('a') or '시스템',
                                    't': m.get('t'), 'mid': m.get('id'), 'cap': (m.get('c') or '')[:280],
                                    'o': a['o'], 'w': a['w'], 'h': a['h']})
        for cc, mm in links_seen:
            add_link(link_index, link_order, cc, 'sk', c['name'], mm)
    for t in sk['threads']:
        key = f"sk-th-{t['id']}"
        msgs, links_seen = build_msgs(t['messages'], 'sk', t['name'], key, {})
        data = {
            'key': key, 'src': 'sk', 'kind': 'thread', 'name': t['name'], 'type': '포럼 게시글(스레드)',
            'category': t.get('category'), 'topic': None, 'parent': t.get('parent_channel_name'),
            'url': t.get('url'), 'count': t.get('message_count', len(msgs)),
            'first': t.get('first_time_kst'), 'last': t.get('last_time_kst'), 'msgs': msgs,
        }
        (CHAT / f'{key}.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        sk_msgs_total += len(msgs)
        sk_sections[1]['items'].append({
            'key': key, 'name': t['name'], 'type': '포럼 게시글', 'category': t.get('category'),
            'parent': t.get('parent_channel_name'), 'count': t.get('message_count', len(msgs)),
            'first': t.get('first_time_kst'), 'last': t.get('last_time_kst'),
        })
        for m in msgs:
            for a in m.get('at', []):
                if a['kind'] == 'image':
                    gallery.append({'k': a['k'], 'src': 'sk', 'chKey': key,
                                    'ch': f"#{t.get('parent_channel_name')} › {t['name']}", 'a': m.get('a') or '시스템',
                                    't': m.get('t'), 'mid': m.get('id'), 'cap': (m.get('c') or '')[:280],
                                    'o': a['o'], 'w': a['w'], 'h': a['h']})
        for cc, mm in links_seen:
            add_link(link_index, link_order, cc, 'sk', f"#{t.get('parent_channel_name')} › {t['name']}", mm)

    cov = sk.get('coverage', {})
    meta['sources']['sk'] = {
        'id': 'sk', 'emoji': '🍓', 'name': '딸기나라 딸기왕국',
        'desc': '제페토 라이브 · 제페토 유니티 커뮤니티 디스코드 서버',
        'server': sk.get('server'), 'invite': 'https://discord.gg/FXWzjVYRfP',
        'messages': sk_msgs_total,
        'channels': len(sk['channels']), 'threads': len(sk['threads']),
        'attachments': cov.get('attachments'),
        'images': sum(1 for k, v in IMAGES.items() if k.startswith('sk/') and v.get('kind') == 'image'),
        'period': '2026-01-10 ~ 2026-12-18',
        'allKeys': [it['key'] for sec in sk_sections for it in sec['items'] if it['count'] > 0],
        'sections': sk_sections,
    }
    total_msgs += sk_msgs_total

    # ── 미로(벨리) DM ─────────────────────────────────────────
    dmm = DM['messages']
    msgs, links_seen = build_msgs(dmm, 'dm', '미로(벨리) DM', 'dm', {})
    dm_info = DM.get('dm', {})
    data = {
        'key': 'dm', 'src': 'dm', 'kind': 'dm', 'name': '미로(벨리) DM', 'type': '개인 메시지(DM)',
        'category': None, 'topic': None, 'parent': None, 'url': dm_info.get('channel_url'),
        'partner': dm_info.get('partner'), 'owner': dm_info.get('owner'),
        'count': len(msgs), 'first': DM['coverage'].get('first_time_kst'), 'last': DM['coverage'].get('last_time_kst'),
        'msgs': msgs,
    }
    (CHAT / 'dm.json').write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for m in msgs:
        for a in m.get('at', []):
            if a['kind'] == 'image':
                gallery.append({'k': a['k'], 'src': 'dm', 'chKey': 'dm', 'ch': '미로(벨리) DM', 'a': m.get('a') or '시스템',
                                't': m.get('t'), 'mid': m.get('id'), 'cap': (m.get('c') or '')[:280],
                                'o': a['o'], 'w': a['w'], 'h': a['h']})
    for cc, mm in links_seen:
        add_link(link_index, link_order, cc, 'dm', '미로(벨리) DM', mm)
    meta['sources']['dm'] = {
        'id': 'dm', 'emoji': '💬', 'name': '미로(벨리) DM',
        'desc': '벨리(ru0208 · 대화 속 호칭 미로)와의 디스코드 개인 대화',
        'partner': dm_info.get('partner'), 'owner': dm_info.get('owner'),
        'messages': len(msgs), 'channels': 1, 'threads': 0,
        'attachments': DM['coverage'].get('attachments'),
        'images': sum(1 for k, v in IMAGES.items() if k.startswith('dm/') and v.get('kind') == 'image'),
        'period': DM['coverage'].get('first_time_kst', '')[:10] + ' ~ ' + DM['coverage'].get('last_time_kst', '')[:10],
        'allKeys': ['dm'],
        'sections': [{'id': 'dm', 'label': '개인 메시지', 'items': [
            {'key': 'dm', 'name': '미로(벨리) DM', 'type': 'DM', 'category': None,
             'count': len(msgs), 'first': DM['coverage'].get('first_time_kst'), 'last': DM['coverage'].get('last_time_kst')}
        ]}],
    }
    total_msgs += len(msgs)

    # ── 갤러리 정렬: 최신순? 소스·채널 순서 유지하되 시간 오름차순 ──
    gallery.sort(key=lambda g: (g['src'] != 'sk', g['t'] or ''))
    for i, g in enumerate(gallery):
        g['n'] = i
    total_images = len(gallery)
    (OUT / 'gallery.json').write_text(json.dumps(gallery, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    # ── 링크 목록 ─────────────────────────────────────────────
    links = [link_index[u] for u in link_order]
    links.sort(key=lambda x: (list(CATS.keys()).index(x['cat']), -(x.get('count') or 0), x.get('title') or x['url']))
    (OUT / 'links.json').write_text(json.dumps(links, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')

    meta['totals'] = {
        'messages': total_msgs, 'images': total_images, 'links': len(links),
        'chatFiles': len(list(CHAT.glob('*.json'))),
    }
    (OUT / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')

    print('messages', total_msgs, 'sk', sk_msgs_total, 'dm', len(msgs))
    print('gallery', total_images, 'links', len(links))
    from collections import Counter
    print(Counter(l['cat'] for l in links))
    for l in links:
        print(' ', l['cat'], '|', l['url'], '|', l.get('title', '')[:60], '|', l['src'], l['from'], 'x', l.get('count'))


def add_link(index, order, c, src, chan, m):
    url = c['url']
    if url not in index:
        rec = {
            'url': url, 'host': c['host'], 'cat': c['cat'], 'ytid': c.get('ytid'),
            'short': bool(c.get('short')), 'title': c.get('title', '') or '',
            'src': src, 'from': chan, 'author': m.get('author') or '시스템', 'time': m.get('time_kst'),
            'mid': m.get('id'), 'snippet': (m.get('content') or '').replace('\n', ' ')[:160], 'count': 1,
        }
        index[url] = rec
        order.append(url)
    else:
        r = index[url]
        r['count'] = r.get('count', 1) + 1
        if not r.get('title') and c.get('title'):
            r['title'] = c['title']
        if len(r.get('snippet') or '') < 12 and (m.get('content') or ''):
            r['snippet'] = (m.get('content') or '').replace('\n', ' ')[:160]


if __name__ == '__main__':
    main()
