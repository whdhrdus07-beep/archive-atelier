#!/usr/bin/env python3
"""🗄️ 아카이브 아틀리에 빌더 — 템플릿에 패밀리 공용 블록(운영자 가드·동기화·피드백·운영자 배지)을 주입한다.
공용 블록의 원본은 가장 최신인 work/youtube-atelier/index.html (2026-12-19)을 쓴다."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'work/youtube-atelier/index.html'
TPL = ROOT / 'work/archive-atelier/tools/template.html'
OUT = ROOT / 'work/archive-atelier/index.html'

src = SRC.read_text(encoding='utf-8')
tpl = TPL.read_text(encoding='utf-8')


def block(text, name):
    start = f'<!-- {name} -->'
    end = f'<!-- /{name} -->'
    i = text.index(start)
    j = text.index(end, i) + len(end)
    return text[i:j]


def rep(text, old, new):
    if old not in text:
        raise SystemExit(f'치환 대상을 찾지 못했습니다: {old[:90]!r}')
    return text.replace(old, new, 1)


owner_css = block(src, 'HWANI_OWNER_GUARD_CSS')
widget = block(src, 'ATELIER_SYNC_WIDGET')
sync_guard = block(src, 'HWANI_SYNC_GUARD')
badge = block(src, 'HWANI_OWNER_BADGE')
owner_guard = block(src, 'HWANI_OWNER_GUARD')
feedback = block(src, 'HWANI_FEEDBACK')

# ── 1) 동기화 위젯을 아카이브 아틀리에용으로 패치 ─────────────────────
widget = rep(widget, 'var SITE_KEY = "youtube-atelier";', 'var SITE_KEY = "archive-atelier";')
widget = rep(widget, 'var PREFIXES = ["yt."];', 'var PREFIXES = ["aa."];')
widget = rep(widget, 'var G_PREFIXES = ["fih.", "builditHub.", "cutatelier.", "cutAtelier.", "aiAtelier.", "ba.", "fa.", "ia.", "ra.", "ca.", "yt."];',
             'var G_PREFIXES = ["fih.", "builditHub.", "cutatelier.", "cutAtelier.", "aiAtelier.", "ba.", "fa.", "ia.", "ra.", "ca.", "yt.", "aa."];')
widget = rep(widget, 'var MASTER_PREFIXES = ["fih.", "builditHub.", "cutatelier.", "cutAtelier.", "aiAtelier.", "ba.", "fa.", "ia.", "ra.", "ca.", "yt."];',
             'var MASTER_PREFIXES = ["fih.", "builditHub.", "cutatelier.", "cutAtelier.", "aiAtelier.", "ba.", "fa.", "ia.", "ra.", "ca.", "yt.", "aa."];')
if widget.count('["ca.", "cafe-atelier"], ["yt.", "youtube-atelier"]];') != 2:
    raise SystemExit('G_LABELS / MASTER_LABELS 대상 문자열 개수가 2가 아닙니다.')
widget = widget.replace('["ca.", "cafe-atelier"], ["yt.", "youtube-atelier"]];', '["ca.", "cafe-atelier"], ["yt.", "youtube-atelier"], ["aa.", "archive-atelier"]];')
# G_LABELS 와 MASTER_LABELS 두 곳 모두 치환됐는지 확인
if widget.count('["aa.", "archive-atelier"]') != 2:
    raise SystemExit('G_LABELS / MASTER_LABELS 패치가 두 곳에 적용되지 않았습니다.')

widget = rep(widget, '<b>☁️ 내 유튜브 아틀리에 메모·체크 클라우드 동기화</b>', '<b>☁️ 내 아카이브 아틀리에 적용 메모·체크 클라우드 동기화</b>')
widget = rep(widget, 'PC·모바일 어디서든 내 유튜브 아틀리에 메모·완료 체크·설정을 이어 쓸 수 있어요.', 'PC·모바일 어디서든 내 아카이브 아틀리에 적용 메모·체크·설정을 이어 쓸 수 있어요.')
widget = rep(widget, '비밀번호 없이 랜덤 코드로 유튜브 아틀리에 메모·완료 체크·설정을 구글 클라우드에 저장하고, 다른 기기에서 그대로 불러와요.', '비밀번호 없이 랜덤 코드로 아카이브 아틀리에 적용 메모·체크를 구글 클라우드에 저장하고, 다른 기기에서 그대로 불러와요.')
widget = rep(widget, '현재 사이트(<b>cafe-atelier</b>)의 유튜브 아틀리에 메모·설정을 구글 시트에 저장하거나, 다른 기기에서 저장한 내용을 불러옵니다.', '현재 사이트(<b>archive-atelier</b>)의 아카이브 아틀리에 적용 메모·체크를 구글 시트에 저장하거나, 다른 기기에서 저장한 내용을 불러옵니다.')
widget = rep(widget, 'free-hub·빌드잇·컷·AI·뷰티·폰트·일러스트·후기·카페·유튜브 아틀리에의 기록과 설정을 <b>한 번에</b> 저장하거나 불러와요.', 'free-hub·빌드잇·컷·AI·뷰티·폰트·일러스트·후기·카페·유튜브·아카이브 아틀리에의 기록과 설정을 <b>한 번에</b> 저장하거나 불러와요.')
widget = rep(widget, 'title="내 메모·완료 체크·추가 항목을 JSON 파일로 백업"', 'title="적용 메모·체크를 JSON 파일로 백업"')
widget = rep(widget, '/* ── 📄 JSON 파일 백업·불러오기 (유튜브 아틀리에 메모·완료) ── */', '/* ── 📄 JSON 파일 백업·불러오기 (아카이브 아틀리에 적용 메모·체크) ── */')
widget = rep(widget, 'if(window.ytExportJson) window.ytExportJson();', 'if(window.aaExportJson) window.aaExportJson();')
widget = rep(widget, 'if(window.ytImportJson) window.ytImportJson();', 'if(window.aaImportJson) window.aaImportJson();')

if 'var SITE_KEY = "archive-atelier";' not in widget or 'var PREFIXES = ["aa."];' not in widget:
    raise SystemExit('아카이브 아틀리에용 동기화 패치가 완료되지 않았습니다.')

shared = '\n'.join([widget, sync_guard, badge, owner_guard, feedback])
if '<!--@@OWNER_CSS@@-->' not in tpl or '<!--@@SHARED_WIDGETS@@-->' not in tpl:
    raise SystemExit('템플릿 자리 표시자가 없습니다.')
out = tpl.replace('<!--@@OWNER_CSS@@-->', owner_css).replace('<!--@@SHARED_WIDGETS@@-->', shared)
OUT.write_text(out, encoding='utf-8')
print('wrote', OUT, len(out), 'chars')
