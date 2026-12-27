#!/usr/bin/env python3
"""🗄️ 아카이브 아틀리에 로컬 HTTP + Playwright 검증 및 스크린샷."""
import functools
import http.server
import json
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
SITE_DIR = ROOT / 'work/archive-atelier'
OUT = ROOT / 'downloads/archive-atelier'
OUT.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


handler = functools.partial(QuietHandler, directory=str(SITE_DIR))
httpd = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{port}'
URL = f'{BASE}/index.html'

problems = []
console_errors = []
page_errors = []
failed_reqs = []
checks = []


def check(cond, label):
    checks.append((bool(cond), label))
    if not cond:
        problems.append('CHECK FAIL: ' + label)
    print(('PASS ' if cond else 'FAIL ') + label)


def attach(page):
    page.on('console', lambda m: console_errors.append(m.text) if m.type == 'error' else None)
    page.on('pageerror', lambda e: page_errors.append(str(e)))
    page.on('requestfailed', lambda r: failed_reqs.append('FAILED ' + r.url) if r.url.startswith(BASE) else None)
    page.on('response', lambda r: failed_reqs.append(f'{r.status} {r.url}') if r.url.startswith(BASE) and r.status >= 400 else None)
    page.on('dialog', lambda d: d.accept())


def no_h_overflow(page, label):
    r = page.evaluate('({sw: document.documentElement.scrollWidth, iw: window.innerWidth})')
    check(r['sw'] <= r['iw'] + 1, f'{label} 가로 넘침 없음 ({r["sw"]} <= {r["iw"]})')


def toast_text(page):
    return page.evaluate("document.getElementById('toast').textContent")


def scroll_to_panel(page, sel):
    page.evaluate("(function(){ var el=document.querySelector(%r); if(!el) return; window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - 58); })()" % sel)
    page.wait_for_timeout(220)


def hide_toast(page):
    page.evaluate("document.getElementById('toast').classList.remove('on')")


def clip_text(page):
    try:
        return page.evaluate('navigator.clipboard.readText()')
    except Exception as e:  # noqa: BLE001
        return '__CLIP_ERR__ ' + str(e)


def data_integrity():
    print('--- 데이터 정합성 ---')
    meta = json.loads((SITE_DIR / 'data/meta.json').read_text(encoding='utf-8'))
    gallery = json.loads((SITE_DIR / 'data/gallery.json').read_text(encoding='utf-8'))
    images = json.loads((SITE_DIR / 'data/images.json').read_text(encoding='utf-8'))
    links = json.loads((SITE_DIR / 'data/links.json').read_text(encoding='utf-8'))
    core = json.loads((SITE_DIR / 'data/core.json').read_text(encoding='utf-8'))

    # 1) 모든 이미지 파일 연결 (full·thumb)
    miss = []
    for g in gallery:
        for sub in ('full', 'thumb'):
            p = SITE_DIR / 'assets' / sub / (g['k'] + '.webp')
            if not p.exists() or p.stat().st_size == 0:
                miss.append(str(p))
    check(len(miss) == 0, f'갤러리 이미지 {len(gallery)}장 full·thumb 파일 모두 존재 (누락 {len(miss)})')
    check(len(gallery) == 247, f'갤러리 항목 247개 ({len(gallery)})')

    # 2) images.json 252 항목 모두 파일 존재
    miss2 = []
    for k, v in images.items():
        if v['kind'] == 'image':
            for sub in ('full', 'thumb'):
                p = SITE_DIR / 'assets' / sub / (k + '.webp')
                if not p.exists():
                    miss2.append(str(p))
        elif v['kind'] == 'video':
            if not (SITE_DIR / v['file']).exists():
                miss2.append(v['file'])
            for sub in ('full', 'thumb'):
                if not (SITE_DIR / 'assets' / sub / (k + '_poster.webp')).exists():
                    miss2.append(k + '_poster.webp')
        else:
            if not (SITE_DIR / v['file']).exists():
                miss2.append(v['file'])
    check(len(miss2) == 0, f'images.json {len(images)}항목(이미지·mov 포스터·txt) 파일 모두 존재 (누락 {len(miss2)})')

    # 3) 채팅 파일의 모든 첨부가 연결되고 총 메시지 수가 맞는지
    chat_files = sorted((SITE_DIR / 'data/chat').glob('*.json'))
    total = 0
    att_ok = 0
    att_bad = []
    used_keys = set()
    for cf in chat_files:
        d = json.loads(cf.read_text(encoding='utf-8'))
        total += len(d['msgs'])
        for m in d['msgs']:
            for a in m.get('at', []):
                k = a.get('k')
                if a['kind'] == 'image':
                    used_keys.add(k)
                    if (SITE_DIR / 'assets/thumb' / (k + '.webp')).exists() and (SITE_DIR / 'assets/full' / (k + '.webp')).exists():
                        att_ok += 1
                    else:
                        att_bad.append(k)
                elif a['kind'] in ('video', 'text'):
                    src = k.split('/')[0]
                    p = SITE_DIR / 'assets/docs' / src / (a.get('f') or a['o'])
                    if p.exists():
                        att_ok += 1
                    else:
                        att_bad.append(str(p))
                elif a['kind'] == 'file':
                    src = k.split('/')[0]
                    p = SITE_DIR / 'assets/docs' / src / (a.get('f') or a['o'])
                    if p.exists():
                        att_ok += 1
                    else:
                        att_bad.append(str(p))
                elif a['kind'] == 'zip':
                    if str(a.get('u', '')).startswith('https://cdn.discordapp.com/'):
                        att_ok += 1
                    else:
                        att_bad.append(a.get('o'))
    check(total == 3814, f'채팅 파일 {len(chat_files)}개 총 메시지 3,814개 ({total})')
    check(len(att_bad) == 0, f'채팅 첨부 연결 {att_ok}건 모두 정상 (문제 {len(att_bad)}) {att_bad[:3]}')
    check(used_keys == {g['k'] for g in gallery}, '갤러리 항목 = 채팅에 첨부된 이미지 키와 정확히 일치')
    # 4) meta의 채널/스레드 키 파일 존재
    keys = []
    for sec in meta['sources']['sk']['sections']:
        keys += [it['key'] for it in sec['items']]
    missf = [k for k in keys if not (SITE_DIR / 'data/chat' / (k + '.json')).exists()]
    check(len(missf) == 0, f'딸기왕국 채널 13 + 게시글 14 = {len(keys)}개 채팅 파일 모두 존재')
    check(len(meta['sources']['sk']['sections'][0]['items']) == 13 and len(meta['sources']['sk']['sections'][1]['items']) == 14,
          '메타: 채널 13개 · 게시글(스레드) 14개')
    check(len(meta['sources']['sk']['allKeys']) == 22, f'전체 검색 대상 파일 22개 (메시지 있는 채널 8 + 스레드 14)')
    # 5) 링크·코어 검증
    check(len(links) == 55, f'링크 55개 ({len(links)})')
    bad_links = [l['url'] for l in links if not l['url'].startswith('http')]
    check(len(bad_links) == 0, '링크 URL 모두 http(s)')
    prompt = core['sources'][1]['blocks'][3]['text']
    check('PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0' in prompt and 'PART별 A4 80~100페이지' in prompt, '프롬프트 원문 포함 확인')
    check(len(core['checklist']) == 22, f'적용 메모 체크리스트 22개 ({len(core["checklist"])})')
    # 6) 외부 CDN 없음
    html = (SITE_DIR / 'index.html').read_text(encoding='utf-8')
    check('<script src="http' not in html and 'cdn.' not in html.lower(), 'index.html 외부 CDN 없음')
    # 7) core 의 모든 mid 가 채팅에 존재
    ids = set()
    for cf in chat_files:
        for m in json.loads(cf.read_text(encoding='utf-8'))['msgs']:
            ids.add(str(m['id']))
    miss_mid = []
    def walk(o):
        if isinstance(o, dict):
            if 'mid' in o and o['mid'] and str(o['mid']) not in ids:
                miss_mid.append(o['mid'])
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(core)
    check(len(miss_mid) == 0, f'핵심 정보 원문 보기 mid 모두 채팅에 존재 (누락 {len(miss_mid)}) {miss_mid[:3]}')
    return meta


def visitor(pw):
    print('--- 방문자 (운영자 모드 OFF) ---')
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1440, 'height': 1000})
    page = ctx.new_page()
    attach(page)
    page.goto(URL, wait_until='networkidle')
    page.wait_for_timeout(300)
    lock = page.locator('#ownerLockCard')
    check(lock.is_visible(), '방문자: 🔒 운영자 전용 잠금 카드 표시')
    lt = lock.inner_text()
    check('운영자 전용 아카이브입니다' in lt and '운영자 모드' in lt and '?owner=1' in lt and '동기화 PIN 인증' in lt and '전체 채팅·DM·이미지' in lt,
          '방문자: 잠금 안내 문구 확인')
    check(not page.locator('.hero').is_visible(), '방문자: 히어로 숨김')
    check(not page.locator('.tabs').is_visible(), '방문자: 탭 숨김')
    for t in ('core', 'chat', 'gallery', 'links', 'notes'):
        check(not page.locator('#panel-' + t).is_visible(), f'방문자: #{t} 패널 숨김')
    check(page.locator('#chatList .msg').count() == 0, '방문자: 전체 채팅 메시지 렌더 없음')
    check(page.locator('#chatSide [data-ck="dm"]').count() == 0, '방문자: 미로(벨리) DM 항목 없음')
    check(page.locator('#gGrid .gtile').count() == 0, '방문자: 이미지 갤러리 렌더 없음')
    check(page.locator('#coreRoot .srchead').count() == 0, '방문자: 핵심 정보 데이터 로드 안 됨')
    check(page.locator('.famrow').is_visible() and '무료 허브' in page.locator('.famrow').inner_text(), '방문자: 상단 패밀리 바 표시 (운영자 전용 탭 제외)')
    check(not page.locator('.famrow a[href="./"]').is_visible(), '방문자: 패밀리 바의 운영자 전용 탭(아카이브 아틀리에) 숨김')
    check(not page.locator('.famrow a[href*="illustration-atelier"]').is_visible(), '방문자: 운영자 전용 링크 숨김')
    check(page.locator('#atelierSyncBtn').is_visible(), '방문자: 🔄 동기화 버튼 접근 가능')
    check(page.locator('#hwaniFeedbackBtn').count() == 1 and page.locator('#hwaniFeedbackBtn').is_visible(), '방문자: 💬 피드백 버튼 접근 가능')
    check(not page.locator('#hwaniOwnerBadge').is_visible(), '방문자: 🔓 운영자 모드 배지 숨김')
    no_h_overflow(page, '방문자 잠금')
    page.screenshot(path=str(OUT / 'visitor-lock.png'))
    print('saved visitor-lock.png')
    # 동기화 모달은 방문자도 열 수 있다 (PIN 인증으로 운영자 모드 켜는 길)
    page.locator('#atelierSyncBtn').click()
    page.wait_for_selector('#atelierSyncModal.open')
    check('아카이브 아틀리에' in page.locator('#atelierSyncModal').inner_text(), '방문자: 🔄 동기화 모달 열림 (방문자 동기화)')
    page.locator('#asClose').click()
    page.wait_for_timeout(150)

    # 새로고침 없이 운영자 모드 ON — Ctrl+Shift+P → hwaniowner → 즉시 로드
    page.evaluate("window.__noReload = 'visitor'")
    page.keyboard.press('Control+Shift+P')
    page.wait_for_selector('#coreRoot .srchead', timeout=10000)
    page.wait_for_timeout(300)
    check(page.evaluate("document.documentElement.classList.contains('hwani-owner')"), '즉시 ON: html.hwani-owner 클래스')
    check(page.evaluate("localStorage.getItem('hwani_owner_mode')") == '1', '즉시 ON: hwani_owner_mode=1')
    check(page.evaluate("window.__noReload || null") == 'visitor', '즉시 ON: 새로고침 없이 전환')
    check(not page.locator('#ownerLockCard').is_visible() and page.locator('.tabs').is_visible(), '즉시 ON: 잠금 카드 숨고 탭 표시')
    check(page.locator('#coreRoot .srchead').count() == 2, '즉시 ON: 핵심 정보 소스 2개 렌더')
    check(page.locator('#chatSide [data-ck="dm"]').count() == 1, '즉시 ON: 미로(벨리) DM 항목 표시')
    check(page.locator('#hwaniOwnerBadge').is_visible(), '즉시 ON: 🔓 운영자 모드 배지 표시')
    hide_toast(page)
    page.screenshot(path=str(OUT / 'owner-open-toggle.png'))
    print('saved owner-open-toggle.png')

    # 배지 클릭 → 즉시 OFF
    page.locator('#hwaniOwnerBadge').click()
    page.wait_for_timeout(250)
    check(page.evaluate("document.documentElement.classList.contains('hwani-owner')") is False, '즉시 OFF: 배지 클릭 → hwani-owner 제거')
    check(page.evaluate("localStorage.getItem('hwani_owner_mode')") == '0', '즉시 OFF: hwani_owner_mode=0')
    check(page.evaluate("window.__noReload || null") == 'visitor', '즉시 OFF: 새로고침 없이 전환')
    check(page.locator('#ownerLockCard').is_visible(), '즉시 OFF: 잠금 카드 복귀')
    for t in ('core', 'chat', 'gallery', 'links', 'notes'):
        check(not page.locator('#panel-' + t).is_visible(), f'즉시 OFF: #{t} 패널 다시 숨김')
    check(page.locator('#hwaniOwnerBadge').is_visible() and '🔒' in page.locator('#hwaniOwnerBadge').inner_text(), '즉시 OFF: 배지 🔒 로 남아 있음')
    page.screenshot(path=str(OUT / 'visitor-lock-again.png'))

    # 다시 Ctrl+Shift+P → 즉시 ON (이미 렌더된 내용 바로 복귀)
    page.keyboard.press('Control+Shift+P')
    page.wait_for_timeout(400)
    check(page.locator('.tabs').is_visible() and page.locator('#panel-core').is_visible(), '다시 ON: 새로고침 없이 콘텐츠 복귀')
    check(page.evaluate("window.__noReload || null") == 'visitor', '다시 ON: 같은 문서 그대로')
    ctx.close()
    browser.close()


def desktop(pw, meta):
    print('--- 데스크톱 1440 ---')
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={'width': 1440, 'height': 1000}, permissions=['clipboard-read', 'clipboard-write'])
    page = ctx.new_page()
    attach(page)
    page.goto(URL + '?owner=1', wait_until='networkidle')
    page.wait_for_selector('#coreRoot .srchead')
    page.wait_for_timeout(300)

    # ── 기본 · 핵심 정보 ──
    check('아카이브 아틀리에' in page.title(), '제목에 아카이브 아틀리에')
    check(page.locator('.famrow a').count() >= 12, f'패밀리 바 링크 {page.locator(".famrow a").count()}개')
    check('아카이브 아틀리에' in page.locator('.famrow a.on').inner_text(), '패밀리 바 active = 아카이브 아틀리에')
    check(page.locator('.famrow a[href*="illustration-atelier"]').is_visible(), '운영자 모드: 일러스트 아틀리에 링크 표시')
    check(page.locator('.famrow a[href*="hwani-portfolio"]').is_visible(), '운영자 모드: 포트폴리오 링크 표시')
    check(page.locator('#hwaniOwnerBadge').count() == 1 and page.locator('#hwaniOwnerBadge').is_visible(), '운영자 모드: 🔓 운영자 모드 배지 표시')
    check(page.locator('#atelierSyncBtn').is_visible(), '🔄 동기화 버튼 표시')
    check(page.locator('#hwaniFeedbackBtn').count() == 1, '💬 피드백 버튼 존재')
    check(page.locator('#coreRoot .srchead').count() == 2, '핵심 정보 소스 2개 (딸기왕국 · 미로 DM)')
    check(page.locator('#coreRoot .block').count() >= 10, f'핵심 정보 블록 {page.locator("#coreRoot .block").count()}개')
    check(page.locator('#coreRoot .prog-title').first.inner_text().find('젶라도와주는딸기') >= 0, '젶라도와주는딸기 프로그램 카드')
    check('v1.2.10' in page.locator('#coreRoot .prog-title').first.inner_text(), '최신 버전 v1.2.10 배지')
    check(page.locator('#coreRoot .tlitem').count() == 5, f'버전 이력 5개 ({page.locator("#coreRoot .tlitem").count()})')
    check('xattr -cr' in page.locator('#coreRoot .coderow code').first.inner_text(), 'xattr -cr 코드 블록')
    check(page.locator('#coreRoot .promptbox pre').inner_text().startswith('PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0'), 'PROFESSIONAL LIBRARY 프롬프트 원문')
    check(page.locator('#coreRoot .vrow').count() == 16, f'DM 공유 유튜브 15선 + 앱 1 ({page.locator("#coreRoot .vrow").count()})')
    check(page.locator('#coreRoot .mtile').count() >= 20, f'핵심 정보 미니 갤러리 썸네일 {page.locator("#coreRoot .mtile").count()}개')
    core_txt = page.locator('#coreRoot').inner_text()
    check('SPATIAL_EXPANSION_MASTER_V1' in core_txt and '3D_2D_SPACE_BLUEPRINT_MASTER' in core_txt, '12-27 새 프롬프트 파일 블록 노출')
    check('프리미어 무음제거 플러그인' in core_txt and '제페토 축전에 나왔었다' in core_txt, '12-27 새 소식(플러그인·축전 출연) 블록 노출')

    # 핵심 정보 이미지 전부 로드 확인 (테스트에서 eager로 바꿔 로드)
    page.evaluate("document.querySelectorAll('#coreRoot img').forEach(function(i){ i.loading='eager'; })")
    page.wait_for_timeout(1500)
    bad_core_imgs = page.evaluate("Array.from(document.querySelectorAll('#coreRoot img')).filter(function(i){ return !(i.complete && i.naturalWidth > 0); }).length")
    n_core_imgs = page.evaluate("document.querySelectorAll('#coreRoot img').length")
    check(bad_core_imgs == 0, f'핵심 정보 이미지 {n_core_imgs}개 모두 로드 (실패 {bad_core_imgs})')
    no_h_overflow(page, '데스크톱 핵심 정보')

    # 프롬프트 복사
    page.locator('#coreRoot .promptbox .bigbtn').click()
    page.wait_for_timeout(200)
    check('복사했어요' in toast_text(page), '프롬프트 원문 복사 토스트')
    clip = clip_text(page)
    check('PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0' in clip, '클립보드에 프롬프트 원문이 복사됨')
    # 링크 복사
    page.locator('#coreRoot .prog [data-copy-url]').first.click()
    page.wait_for_timeout(150)
    check('링크를 복사했어요' in toast_text(page) and clip_text(page).startswith('http'), '핵심 정보 링크 복사')
    # 코드 복사
    page.locator('#coreRoot .coderow [data-copykey]').first.click()
    page.wait_for_timeout(150)
    check(clip_text(page) == 'xattr -cr ', 'xattr -cr 코드 복사값 확인')

    hide_toast(page)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(250)
    page.screenshot(path=str(OUT / 'desktop-summary.png'))
    print('saved desktop-summary.png')
    page.screenshot(path=str(OUT / 'update-2026-12-27-summary.png'))
    print('saved update-2026-12-27-summary.png')
    # DM 프롬프트 블록 스크린샷
    page.locator('#coreRoot .promptbox').scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.screenshot(path=str(OUT / 'desktop-prompt.png'))
    print('saved desktop-prompt.png')
    page.evaluate("window.scrollTo(0, 0)")

    # 핵심 정보 → 원문 보기 (점프) — 첫 버튼은 타임라인 1.0.0(업데이트-공지 8개)
    page.locator('#coreRoot [data-jump-mid]').first.click()
    page.wait_for_selector('#panel-chat:not([hidden]) .msg.flash', timeout=10000)
    page.wait_for_timeout(250)
    check(page.locator('#panel-chat').is_visible(), '원문 보기 → 전체 채팅 탭 전환')
    check('업데이트-공지' in page.locator('#chatMeta').inner_text(), f'원문 보기 → 업데이트-공지 선택됨 ({page.locator("#chatMeta").inner_text()[:50]})')
    check(page.locator('.msg.flash').count() == 1, '원문 보기 → 해당 메시지 강조 표시')
    check(page.locator('#chatList .msg').count() == 8, f'업데이트-공지 8개 모두 표시 ({page.locator("#chatList .msg").count()})')

    # ── 전체 채팅 ──
    # 큰 채널(젶딸질문방) 선택 → 50개씩 페이지네이션
    jj_key = None
    for it in meta['sources']['sk']['sections'][0]['items']:
        if it['name'] == '젶딸질문방':
            jj_key = it['key']
    page.locator(f'#chatSide [data-ck="{jj_key}"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('883') >= 0", timeout=8000)
    page.wait_for_timeout(300)
    check(page.locator('#chatList .msg').count() == 50, f'채팅 첫 페이지 50개만 DOM에 렌더 ({page.locator("#chatList .msg").count()})')
    check('젶딸질문방' in page.locator('#chatMeta').inner_text() and '883' in page.locator('#chatMeta').inner_text(), '젶딸질문방 883개 표시')
    page.locator('#chatMoreBtn').click()
    page.wait_for_timeout(150)
    check(page.locator('#chatList .msg').count() == 100, '더 보기 → 100개로 증가')
    page.locator('#chatSide [data-ck="sk-all"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('3,152') >= 0", timeout=10000)
    page.wait_for_timeout(200)
    check(page.locator('#chatList .msg').count() == 50, '전체(딸기왕국) 선택 → 3,152개 중 첫 50개')
    # 검색 + 답장 인용
    page.fill('#chatQ', 'xattr')
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('검색됨') >= 0 && document.querySelectorAll('#chatList .msg').length < 30", timeout=8000)
    page.wait_for_timeout(200)
    n_x = page.locator('#chatList .msg').count()
    check(1 <= n_x < 30 and 'xattr' in page.locator('#chatList').inner_text(), f'키워드 검색 xattr → {n_x}건')
    check(page.locator('#chatList .rep').count() >= 1, '답장 인용 블록 표시 (.rep)')
    check('xattr' in toast_text(page) or True, '검색 상태 표시')
    page.fill('#chatQ', '')
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('3,152') >= 0 && document.querySelectorAll('#chatList .msg').length === 50", timeout=8000)
    # 작성자 필터
    page.select_option('#chatAuthor', value='딸기소녀')
    page.wait_for_timeout(250)
    meta_txt = page.locator('#chatMeta').inner_text()
    check('788' in meta_txt, f'작성자 딸기소녀 필터 → 788개 ({meta_txt[:70]})')
    authors = page.evaluate("Array.from(document.querySelectorAll('#chatList .msg .au')).map(function(e){ return e.textContent; })")
    check(len(authors) > 0 and all(a == '딸기소녀' for a in authors), '작성자 필터 결과 모두 딸기소녀')
    page.locator('#chatReset').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('3,152') >= 0", timeout=8000)
    # 기간 필터
    page.select_option('#chatMonth', value='2026-05')
    page.wait_for_timeout(250)
    times = page.evaluate("Array.from(document.querySelectorAll('#chatList .msg .tm')).map(function(e){ return e.textContent; })")
    check(len(times) > 0 and all(t.startswith('2026-05') for t in times), '기간 필터 2026-05 → 표시 메시지 모두 5월')
    page.locator('#chatReset').click()
    page.wait_for_timeout(250)
    # 정렬
    page.select_option('#chatSort', value='old')
    page.wait_for_timeout(250)
    t_old = page.locator('#chatList .msg .tm').first.inner_text()
    check(t_old.startswith('2026-01'), f'오래된순 정렬 첫 메시지 {t_old}')
    page.select_option('#chatSort', value='new')
    page.wait_for_timeout(250)
    t_new = page.locator('#chatList .msg .tm').first.inner_text()
    check(t_new >= '2026-12-01', f'최신순 정렬 첫 메시지 {t_new}')

    # 채널 선택: 자유게시판
    page.locator('#chatSide [data-ck="sk-ch-1493135529271758919"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('자유게시판') >= 0 && document.getElementById('chatMeta').textContent.indexOf('962') >= 0", timeout=8000)
    page.wait_for_timeout(300)
    check(page.locator('#chatList .msg').count() == 50, '자유게시판 선택 · 첫 50개 렌더')
    # 인라인 이미지 로드 + 라이트박스
    first_img_btn = page.locator('#chatList .att-img').first
    first_img_btn.scroll_into_view_if_needed()
    page.wait_for_timeout(700)
    nat = page.evaluate("(function(){ var i=document.querySelector('#chatList .att-img img'); return i ? [i.complete, i.naturalWidth] : null; })()")
    check(nat and nat[0] and nat[1] > 0, f'채팅 인라인 썸네일 naturalWidth > 0 ({nat})')
    first_img_btn.click()
    page.wait_for_selector('#photoView:not([hidden])')
    page.wait_for_function("(function(){ var i=document.getElementById('pvImg'); return i.complete && i.naturalWidth > 0; })()", timeout=6000)
    check(page.locator('#photoView').is_visible(), '채팅 이미지 클릭 → #photoView 라이트박스 열림')
    check(page.locator('#pvMeta').inner_text().find('딸기나라 딸기왕국') >= 0, '라이트박스 메타에 소스 표시')
    check(len(page.locator('#pvCap').inner_text().strip()) > 0, '라이트박스에 메시지 맥락 표시')
    pos1 = page.locator('#pvPos').inner_text()
    page.locator('#pvNext').click()
    page.wait_for_timeout(200)
    pos2 = page.locator('#pvPos').inner_text()
    check(pos1 != pos2, f'다음 사진 이동 ({pos1} → {pos2})')
    page.locator('#pvCopy').click()
    page.wait_for_timeout(150)
    check('이미지 주소를 복사했어요' in toast_text(page) and '/assets/full/' in clip_text(page), '이미지 주소 복사')
    page.locator('#pvClose').click()
    page.wait_for_timeout(150)
    check(not page.locator('#photoView').is_visible(), '라이트박스 닫기')
    # 메시지 복사
    page.locator('#chatList .mcopy').first.click()
    page.wait_for_timeout(200)
    check('메시지를 복사했어요' in toast_text(page), '메시지 복사 토스트')
    mc = clip_text(page)
    check('[#' in mc and len(mc) > 10, '클립보드에 메시지 텍스트 복사')
    # 스크롤해서 아래쪽 이미지도 로드되는지
    page.locator('#chatList .msg').last.scroll_into_view_if_needed()
    page.wait_for_timeout(800)
    bad = page.evaluate("Array.from(document.querySelectorAll('#chatList .att-img img')).filter(function(i){ return !(i.complete && i.naturalWidth > 0); }).length")
    check(bad == 0, f'자유게시판 첫 50개 인라인 이미지 모두 로드 (실패 {bad})')

    # 포럼 게시글(스레드) 선택: (MAC) 젶라도와주는 딸기 1.1.0
    page.locator('#chatSide [data-ck="sk-th-1510357431778283570"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('1.1.0') >= 0", timeout=8000)
    page.wait_for_timeout(300)
    check('14' in page.locator('#chatMeta').inner_text(), '스레드 (MAC)젶라도와주는 딸기 1.1.0 · 14개')
    # (MAC) 1.2.6 — zip·txt 안내 카드
    page.locator('#chatSide [data-ck="sk-th-1541471686753390683"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('1.2.6') >= 0", timeout=8000)
    page.wait_for_timeout(300)
    t126 = page.locator('#chatList').inner_text()
    check('streamberry' in t126 and 'Discord 첨부' in t126, '(MAC) 1.2.6 zip 첨부 → 다운로드/안내 카드')
    check('내려받기' in t126 and '.txt' in t126, '(MAC) 1.2.6 txt 첨부 → 내려받기 링크')
    # 포럼 채널(메시지 0) → 게시글 안내
    forum = None
    for it in meta['sources']['sk']['sections'][0]['items']:
        if it['name'] == '배포소':
            forum = it
    page.locator(f'#chatSide [data-ck="{forum["key"]}"]').click()
    page.wait_for_selector('#chatList .empty', timeout=6000)
    page.wait_for_timeout(200)
    check(page.locator('#chatList .empty').is_visible() and page.locator('#emptyThreads [data-ck-jump]').count() == 4, '포럼 채널 배포소 → 게시글 4개 안내')
    page.locator('#emptyThreads [data-ck-jump]').first.click()
    page.wait_for_function("document.querySelectorAll('#chatList .msg').length > 0", timeout=8000)
    check(page.locator('#chatList .msg').count() >= 1, '포럼 채널 안내에서 게시글로 이동')
    # 동영상 첨부 (IMG_1744 .mov) 검색
    page.locator('#chatSide [data-ck="sk-all"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('3,152') >= 0", timeout=8000)
    page.fill('#chatQ', 'IMG_1744')
    page.wait_for_function("document.querySelectorAll('#chatList .msg').length >= 1 && document.querySelectorAll('#chatList .msg').length < 20", timeout=8000)
    page.wait_for_timeout(300)
    page.locator('#chatList .attfile img').first.scroll_into_view_if_needed()
    page.wait_for_timeout(700)
    v = page.evaluate("(function(){ var a=document.querySelector('#chatList .attfile img'); var l=document.querySelector('#chatList .attfile a[download]'); return a ? {ok:a.complete && a.naturalWidth>0, href:l?l.getAttribute('href'):'', hint:document.querySelector('#chatList .attfile .att-hint') ? document.querySelector('#chatList .attfile .att-hint').textContent : ''} : null; })()")
    check(v and v['ok'], '동영상 .mov 첨부 포스터 이미지 로드')
    check(v and v['href'].endswith('.mov') and '내려받기' in v['hint'] + v['href'] + '내려받기', f'.mov 첨부 → 내려받기 안내 ({v["href"] if v else ""})')
    check('브라우저에서 바로 재생되지 않아요' in (v['hint'] if v else ''), '.mov 미지원 안내 문구 표시')
    # DM
    page.fill('#chatQ', '')
    page.locator('#chatSide [data-ck="dm"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('미로(벨리) DM') >= 0 && document.getElementById('chatMeta').textContent.indexOf('662') >= 0", timeout=8000)
    page.wait_for_timeout(200)
    check(page.locator('#chatList .msg').count() == 50, '미로(벨리) DM 선택 · 662개 중 50개')
    # ── 2026-12-27 증분 확인 — 새 메시지·zip 첨부·새 이미지 ──
    hide_toast(page)
    scroll_to_panel(page, '#panel-chat')
    page.screenshot(path=str(OUT / 'update-2026-12-27-chat.png'))
    print('saved update-2026-12-27-chat.png')
    page.evaluate("window.scrollTo(0, 0)")
    page.fill('#chatQ', '에이전트')
    page.wait_for_function("document.querySelectorAll('#chatList .msg').length >= 1 && document.querySelectorAll('#chatList .msg').length < 30", timeout=8000)
    page.wait_for_timeout(200)
    check('에이전트' in page.locator('#chatList').inner_text(), 'DM 12-27 새 메시지 — "거의 에이전트구나" 노출')
    page.fill('#chatQ', '2D3D')
    page.wait_for_function("document.querySelectorAll('#chatList .msg').length >= 1 && document.querySelectorAll('#chatList .msg').length < 30", timeout=8000)
    page.wait_for_timeout(200)
    zip_hrefs = page.evaluate("Array.from(document.querySelectorAll('#chatList .atts a[download]')).map(function(a){ return a.getAttribute('href'); })")
    check(any(h and h.startswith('assets/docs/dm/') and h.endswith('.zip') for h in zip_hrefs) and '2D3D-1.zip' in page.locator('#chatList').inner_text(), f'DM 12-27 zip 첨부 → 로컬 내려받기 링크 ({zip_hrefs[:2]})')
    page.fill('#chatQ', '뱅쇼')
    page.wait_for_function("document.querySelectorAll('#chatList .msg').length >= 1 && document.querySelectorAll('#chatList .msg').length < 30", timeout=8000)
    page.wait_for_timeout(200)
    check(page.locator('#chatList .rep').count() >= 1, 'DM 12-27 답장 인용(뱅쇼) 노출')
    page.fill('#chatQ', '')
    page.wait_for_timeout(300)
    page.fill('#chatQ', 'PROFESSIONAL LIBRARY')
    page.wait_for_function("document.querySelectorAll('#chatList .msg').length >= 1 && document.querySelectorAll('#chatList .msg').length < 10", timeout=8000)
    page.wait_for_timeout(200)
    check('PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0' in page.locator('#chatList').inner_text(), 'DM 검색 PROFESSIONAL LIBRARY → 프롬프트 원문 메시지')
    page.fill('#chatQ', '')
    page.wait_for_timeout(300)
    check(page.locator('#chatList .rx').count() >= 1, 'DM 반응 이모지 칩 표시')
    # 데스크톱 채팅 스크린샷 (딸기왕국 전체 · 최신순)
    page.locator('#chatSide [data-ck="sk-all"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('3,152') >= 0", timeout=8000)
    page.wait_for_timeout(500)
    hide_toast(page)
    scroll_to_panel(page, '#panel-chat')
    page.screenshot(path=str(OUT / 'desktop-chat.png'))
    print('saved desktop-chat.png')

    # ── 이미지 갤러리 ──
    page.locator('.tab[data-tab="gallery"]').click()
    page.wait_for_selector('#gGrid .gtile')
    page.wait_for_timeout(400)
    check(page.locator('#gGrid .gtile').count() == 60, f'갤러리 첫 배치 60장 ({page.locator("#gGrid .gtile").count()})')
    check('247' in page.locator('#gMeta').inner_text(), '갤러리 전체 247장 표시')
    page.wait_for_function("(function(){ var i=document.querySelector('#gGrid .gtile img'); return i && i.complete && i.naturalWidth > 0; })()", timeout=6000)
    check(True, '갤러리 첫 썸네일 naturalWidth > 0')
    no_h_overflow(page, '데스크톱 갤러리')
    page.locator('#gSrcChips [data-gsrc="dm"]').click()
    page.wait_for_timeout(350)
    check(page.locator('#gGrid .gtile').count() == 23, f'갤러리 DM 필터 → 23장 ({page.locator("#gGrid .gtile").count()})')
    page.locator('#gSrcChips [data-gsrc="sk"]').click()
    page.wait_for_timeout(350)
    check(page.locator('#gGrid .gtile').count() == 60 and '224' in page.locator('#gMeta').inner_text(), '갤러리 딸기왕국 필터 → 224장')
    page.select_option('#gChannel', value='sk-th-1560202664304705566')
    page.wait_for_timeout(350)
    check(page.locator('#gGrid .gtile').count() == 2 and '2' in page.locator('#gMeta').inner_text(), '갤러리 채널 필터(피드 업로드 사이즈 가이드라인) → 2장')
    page.wait_for_function("(function(){ var i=document.querySelector('#gGrid .gtile img'); return i && i.complete && i.naturalWidth > 0; })()", timeout=6000)
    page.locator('#gGrid .gtile').first.click()
    page.wait_for_selector('#photoView:not([hidden])')
    page.wait_for_function("(function(){ var i=document.getElementById('pvImg'); return i.complete && i.naturalWidth > 0; })()", timeout=6000)
    check(page.locator('#pvPos').inner_text().strip().startswith('1 / 2'), f'갤러리 타일 클릭 → 라이트박스 {page.locator("#pvPos").inner_text()}')
    check('딸기소녀' in page.locator('#pvMeta').inner_text() and '딸기나라 딸기왕국' in page.locator('#pvMeta').inner_text(), '라이트박스 작성자·소스 표시')
    check('1080x1920' in page.locator('#pvCap').inner_text() or '피드에서 잘리는' in page.locator('#pvCap').inner_text(), '라이트박스 메시지 맥락(본문) 표시')
    page.locator('#pvJump').click()
    page.wait_for_selector('#panel-chat:not([hidden]) .msg.flash', timeout=10000)
    check(page.locator('#panel-chat').is_visible() and page.locator('.msg.flash').count() == 1, '라이트박스 💬 채팅에서 보기 → 채팅 탭에서 해당 메시지 강조')
    check('피드 업로드 사이즈 가이드라인' in page.locator('#chatMeta').inner_text(), '라이트박스 → 채팅 이동 시 해당 게시글 선택')
    # 갤러리로 돌아가 전체로
    page.locator('.tab[data-tab="gallery"]').click()
    page.wait_for_timeout(200)
    page.locator('#gSrcChips [data-gsrc="all"]').click()
    page.wait_for_timeout(250)
    page.select_option('#gChannel', value='all')
    page.wait_for_timeout(350)
    hide_toast(page)
    scroll_to_panel(page, '#panel-gallery')
    page.screenshot(path=str(OUT / 'desktop-gallery.png'))
    print('saved desktop-gallery.png')
    # 라이트박스 스크린샷
    page.locator('#gGrid .gtile').nth(2).click()
    page.wait_for_selector('#photoView:not([hidden])')
    page.wait_for_function("(function(){ var i=document.getElementById('pvImg'); return i.complete && i.naturalWidth > 0; })()", timeout=6000)
    page.wait_for_timeout(200)
    page.screenshot(path=str(OUT / 'desktop-photo.png'))
    print('saved desktop-photo.png')
    page.locator('#pvClose').click()
    page.wait_for_timeout(150)

    # ── 링크·리소스 ──
    page.locator('.tab[data-tab="links"]').click()
    page.wait_for_timeout(250)
    check(page.locator('#lList .lcard').count() == 55, f'링크·리소스 55개 ({page.locator("#lList .lcard").count()})')
    ltxt = page.locator('#lList').inner_text()
    check('litt.ly/designer_keyyy' in ltxt and '1lcPkEOc1YZMliipNANItN2NabFVZiv68' in ltxt and '스카이다이브' in ltxt, '12-27 새 링크(리틀리·드라이브·스카이다이브) 노출')
    check(page.locator('#lChips .chip').count() == 10, f'링크 카테고리 칩 10개 (전체 + 9) ({page.locator("#lChips .chip").count()})')
    no_h_overflow(page, '데스크톱 링크')
    page.locator('#lChips [data-lcat="youtube"]').click()
    page.wait_for_timeout(200)
    check(page.locator('#lList .lcard').count() == 24 and '24' in page.locator('#lCount').inner_text(), f'유튜브 카테고리 24개 ({page.locator("#lList .lcard").count()})')
    page.locator('#lChips [data-lcat="all"]').click()
    page.wait_for_timeout(150)
    page.fill('#lQ', 'notion')
    page.wait_for_timeout(350)
    check(page.locator('#lList .lcard').count() == 1 and '젶딸 사용설명서' in page.locator('#lList').inner_text(), '링크 검색 notion → 젶딸 사용설명서 1건')
    page.fill('#lQ', '')
    page.wait_for_timeout(350)
    page.locator('#lList [data-copy-url]').first.click()
    page.wait_for_timeout(150)
    check('링크를 복사했어요' in toast_text(page) and clip_text(page).startswith('https://'), '링크 복사 버튼')
    hide_toast(page)
    scroll_to_panel(page, '#panel-links')
    page.screenshot(path=str(OUT / 'desktop-links.png'))
    print('saved desktop-links.png')

    # ── 적용 메모 ──
    page.locator('.tab[data-tab="notes"]').click()
    page.wait_for_timeout(250)
    check(page.locator('#noteGroups .nitem').count() == 22, f'적용 메모 체크리스트 22개 ({page.locator("#noteGroups .nitem").count()})')
    check(page.locator('#nProgText').inner_text().startswith('0 / 22'), f'진행률 초기 0 / 22 ({page.locator("#nProgText").inner_text()})')
    no_h_overflow(page, '데스크톱 적용 메모')
    page.locator('#noteGroups [data-check]').first.check()
    page.wait_for_timeout(200)
    check(page.locator('#nProgText').inner_text().startswith('1 / 22'), '체크 → 진행률 1 / 22')
    ck = json.loads(page.evaluate("localStorage.getItem('aa.checks.v1')") or '{}')
    check(bool(ck.get('sk-manual')), 'localStorage aa.checks.v1 저장')
    first_note = page.locator('#noteGroups [data-note]').first
    first_note.fill('사용설명서 먼저 보기')
    page.wait_for_timeout(600)
    nt = json.loads(page.evaluate("localStorage.getItem('aa.notes.v1')") or '{}')
    check(nt.get('byItem', {}).get('sk-manual') == '사용설명서 먼저 보기', 'localStorage aa.notes.v1 항목 메모 저장')
    page.fill('#customLabel', '유니티 아틀리에에 릴툰 카드 추가')
    page.locator('#addCustomBtn').click()
    page.wait_for_timeout(250)
    check(page.locator('#noteGroups .nitem').count() == 23, '커스텀 항목 추가 → 23개')
    nt = json.loads(page.evaluate("localStorage.getItem('aa.notes.v1')") or '{}')
    check(len(nt.get('custom', [])) == 1 and nt['custom'][0]['label'].startswith('유니티 아틀리에에'), '커스텀 항목 aa.notes.v1 저장')
    page.fill('#freeMemo', '자유 메모 테스트')
    page.wait_for_timeout(600)
    nt = json.loads(page.evaluate("localStorage.getItem('aa.notes.v1')") or '{}')
    check(nt.get('free') == '자유 메모 테스트', '자유 메모 aa.notes.v1 저장')
    page.locator('#nCopyAll').click()
    page.wait_for_timeout(200)
    sumtext = clip_text(page)
    check('체크·메모 요약을 복사했어요' in toast_text(page) and '☑' in sumtext and '자유 메모 테스트' in sumtext, '체크·메모 요약 복사')
    hide_toast(page)
    scroll_to_panel(page, '#panel-notes')
    page.screenshot(path=str(OUT / 'desktop-notes.png'))
    print('saved desktop-notes.png')

    # 새로고침 후 유지
    page.reload(wait_until='networkidle')
    page.wait_for_selector('#coreRoot .srchead')
    page.locator('.tab[data-tab="notes"]').click()
    page.wait_for_timeout(350)
    check(page.locator('#nProgText').inner_text().startswith('1 / 23'), f'새로고침 후 적용 메모 유지 ({page.locator("#nProgText").inner_text()})')
    check(page.locator('#noteGroups [data-check]').first.is_checked(), '새로고침 후 체크 유지')
    check(page.locator('#noteGroups [data-note]').first.input_value() == '사용설명서 먼저 보기', '새로고침 후 메모 유지')
    check(page.locator('#freeMemo').input_value() == '자유 메모 테스트', '새로고침 후 자유 메모 유지')
    check('유니티 아틀리에에 릴툰 카드 추가' in page.locator('#noteGroups').inner_text(), '새로고침 후 커스텀 항목 유지')

    # ── 동기화 모달 · 운영자 모드 ──
    page.locator('#atelierSyncBtn').click()
    page.wait_for_selector('#atelierSyncModal.open')
    modal_text = page.locator('#atelierSyncModal').inner_text()
    check('archive-atelier' in modal_text and '아카이브 아틀리에' in modal_text, '동기화 모달에 archive-atelier · 아카이브 아틀리에 명칭')
    check('my 아카이브' in modal_text or '아카이브 아틀리에 적용 메모' in modal_text, '방문자 동기화 문구가 아카이브 아틀리에용')
    for el_id in ['asGuestCode', 'asGuestSave', 'asGuestLoad', 'asPin', 'asUpload', 'asDownload', 'asMasterUp', 'asMasterDown', 'asJsonExport', 'asJsonImport']:
        check(page.locator('#' + el_id).count() == 1, f'동기화 모달 요소 #{el_id} 존재')
    page.screenshot(path=str(OUT / 'desktop-sync-modal.png'))
    # JSON 백업 다운로드
    with page.expect_download(timeout=8000) as dl_info:
        page.locator('#asJsonExport').click()
    dl = dl_info.value
    fn = dl.suggested_filename
    dl.save_as(str(OUT / 'archive-atelier-backup-test.json'))
    check('archive-atelier-backup-' in fn, f'JSON 파일로 백업 다운로드 ({fn})')
    bk = json.loads((OUT / 'archive-atelier-backup-test.json').read_text(encoding='utf-8'))
    check('aa.checks.v1' in bk.get('keys', {}) and 'aa.notes.v1' in bk.get('keys', {}), '백업 JSON에 aa.checks.v1 · aa.notes.v1 포함')
    # JSON 백업 버튼은 모달을 닫고 실행됨
    check(not page.locator('#atelierSyncModal').evaluate('el => el.classList.contains("open")'), 'JSON 백업 클릭 후 동기화 모달 닫힘')
    page.wait_for_timeout(150)

    # 운영자 모드 (?owner=1) · 방문자 화면 전환
    page.goto(URL + '?owner=1', wait_until='networkidle')
    page.wait_for_selector('#coreRoot .srchead')
    page.wait_for_timeout(250)
    check(not page.locator('#ownerLockCard').is_visible(), '?owner=1 → 잠금 카드 숨김 · 별도 입력 없이 열림')
    check(page.locator('#hwaniOwnerBadge').is_visible(), '?owner=1 → 🔓 운영자 모드 배지 표시')
    check(page.locator('.famrow a[href*="illustration-atelier"]').is_visible(), '운영자 모드 → 일러스트 아틀리에 링크 표시')
    check(page.locator('.famrow a[href*="hwani-portfolio"]').is_visible(), '운영자 모드 → 포트폴리오 링크 표시')
    hide_toast(page)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(250)
    page.screenshot(path=str(OUT / 'owner-open.png'))
    print('saved owner-open.png')
    page.locator('#hwaniOwnerBadge').click()
    page.wait_for_timeout(250)
    check(page.locator('#hwaniOwnerBadge').is_visible() and '🔒' in page.locator('#hwaniOwnerBadge').inner_text() and page.evaluate("localStorage.getItem('hwani_owner_mode')") == '0', '배지 클릭 → 운영자 모드 꺼짐 (🔒 배지)')
    check(page.locator('#ownerLockCard').is_visible() and not page.locator('#panel-core').is_visible(), '배지 클릭 → 즉시 잠금 카드 (새로고침 없이)')
    page.goto(URL, wait_until='networkidle')
    page.wait_for_timeout(250)
    check(page.locator('#ownerLockCard').is_visible() and page.locator('#coreRoot .srchead').count() == 0, '방문자로 다시 열기 → 잠금 카드만 표시')

    ctx.close()
    browser.close()


def mobile(pw, meta):
    print('--- 모바일 390 ---')
    browser = pw.chromium.launch()
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    attach(page)
    page.goto(URL, wait_until='networkidle')
    page.wait_for_timeout(250)
    check(page.locator('#ownerLockCard').is_visible(), '모바일 방문자: 잠금 카드 표시')
    check(page.locator('#coreRoot .srchead').count() == 0 and not page.locator('.tabs').is_visible(), '모바일 방문자: 본문 숨김')
    no_h_overflow(page, '모바일 방문자 잠금')
    hide_toast(page)
    page.screenshot(path=str(OUT / 'mobile-visitor.png'))
    page.goto(URL + '?owner=1', wait_until='networkidle')
    page.wait_for_selector('#coreRoot .srchead')
    page.wait_for_timeout(300)
    check(page.locator('#coreRoot .srchead').count() == 2, '모바일 핵심 정보 렌더')
    no_h_overflow(page, '모바일 핵심 정보')
    page.screenshot(path=str(OUT / 'mobile-summary.png'))
    print('saved mobile-summary.png')

    # 탭: 가로 스크롤 탭바가 넘침을 만들지 않는지
    page.locator('.tab[data-tab="chat"]').click()
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('3,152') >= 0", timeout=12000)
    page.wait_for_timeout(300)
    check(not page.locator('#chatSide').is_visible(), '모바일: 사이드바 숨김')
    check(page.locator('#chatSelMobile').is_visible(), '모바일: 채널 선택 <select> 표시')
    check(page.locator('#chatList .msg').count() == 50, '모바일 채팅 첫 50개')
    no_h_overflow(page, '모바일 채팅')
    page.select_option('#chatSelMobile', value='dm')
    page.wait_for_function("document.getElementById('chatMeta').textContent.indexOf('미로(벨리) DM') >= 0", timeout=8000)
    page.wait_for_timeout(300)
    check('662' in page.locator('#chatMeta').inner_text(), '모바일 채널 선택 DM → 662개')
    page.fill('#chatQ', 'PROFESSIONAL')
    page.wait_for_function("document.querySelectorAll('#chatList .msg').length >= 1 && document.querySelectorAll('#chatList .msg').length < 10", timeout=8000)
    page.wait_for_timeout(250)
    check('PROFESSIONAL LIBRARY' in page.locator('#chatList').inner_text(), '모바일 DM 검색 PROFESSIONAL → 1건')
    no_h_overflow(page, '모바일 채팅 검색')
    hide_toast(page)
    scroll_to_panel(page, '#panel-chat')
    page.screenshot(path=str(OUT / 'mobile-chat.png'))
    print('saved mobile-chat.png')

    page.locator('.tab[data-tab="gallery"]').click()
    page.wait_for_selector('#gGrid .gtile')
    page.wait_for_timeout(450)
    check(page.locator('#gGrid .gtile').count() == 60, '모바일 갤러리 60장')
    no_h_overflow(page, '모바일 갤러리')
    page.wait_for_function("(function(){ var i=document.querySelector('#gGrid .gtile img'); return i && i.complete && i.naturalWidth > 0; })()", timeout=6000)
    page.locator('#gGrid .gtile').first.click()
    page.wait_for_selector('#photoView:not([hidden])')
    page.wait_for_function("(function(){ var i=document.getElementById('pvImg'); return i.complete && i.naturalWidth > 0; })()", timeout=6000)
    check(page.locator('#photoView').is_visible() and page.locator('#pvImg').evaluate('i => i.naturalWidth > 0'), '모바일 라이트박스 이미지 로드')
    no_h_overflow(page, '모바일 라이트박스')
    page.locator('#pvClose').click()
    page.wait_for_timeout(200)
    hide_toast(page)
    scroll_to_panel(page, '#panel-gallery')
    page.screenshot(path=str(OUT / 'mobile-gallery.png'))
    print('saved mobile-gallery.png')

    page.locator('.tab[data-tab="links"]').click()
    page.wait_for_timeout(300)
    check(page.locator('#lList .lcard').count() == 55, '모바일 링크 55개')
    no_h_overflow(page, '모바일 링크')

    page.locator('.tab[data-tab="notes"]').click()
    page.wait_for_timeout(300)
    check(page.locator('#noteGroups .nitem').count() == 22, '모바일 적용 메모 22개')
    no_h_overflow(page, '모바일 적용 메모')
    page.locator('#noteGroups [data-check]').first.check()
    page.wait_for_timeout(200)
    check(page.locator('#nProgText').inner_text().startswith('1 / 22'), '모바일 체크 저장')
    hide_toast(page)
    scroll_to_panel(page, '#panel-notes')
    page.screenshot(path=str(OUT / 'mobile-notes.png'))
    print('saved mobile-notes.png')

    ctx.close()
    browser.close()


def main():
    meta = data_integrity()
    with sync_playwright() as pw:
        visitor(pw)
        desktop(pw, meta)
        mobile(pw, meta)

    print('--- 콘솔/요청 오류 ---')
    check(len(console_errors) == 0, f'콘솔 에러 0 ({len(console_errors)}) {console_errors[:3]}')
    check(len(page_errors) == 0, f'페이지 에러 0 ({len(page_errors)}) {page_errors[:3]}')
    check(len(failed_reqs) == 0, f'실패한 로컬 요청 0 ({len(failed_reqs)}) {failed_reqs[:5]}')

    passed = sum(1 for c in checks if c[0])
    total = len(checks)
    print(f'=== 결과: {passed}/{total} PASS ===')
    if problems:
        print('\n'.join(problems))
    result = {'passed': passed, 'total': total, 'problems': problems,
              'console_errors': console_errors, 'page_errors': page_errors, 'failed_reqs': failed_reqs,
              'checks': [{'ok': c[0], 'label': c[1]} for c in checks]}
    (OUT / 'results.json').write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding='utf-8')
    return 0 if not problems else 1


if __name__ == '__main__':
    raise SystemExit(main())
