#!/usr/bin/env python3
"""🗄️ 아카이브 아틀리에 핵심 정보(core.json) 빌더 — 큐레이션 데이터 + 아카이브 원문 인용."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ARC = ROOT / 'work/discord-archive'
OUT = ROOT / 'work/archive-atelier/data/core.json'

SK = json.loads((ARC / 'strawberry-kingdom/archive.json').read_text(encoding='utf-8'))
DM = json.loads((ARC / 'dm-belli/archive.json').read_text(encoding='utf-8'))
IMAGES = json.loads((ROOT / 'work/archive-atelier/data/images.json').read_text(encoding='utf-8'))
LINKS = json.loads((ROOT / 'work/archive-atelier/data/links.json').read_text(encoding='utf-8'))
GALLERY = json.loads((ROOT / 'work/archive-atelier/data/gallery.json').read_text(encoding='utf-8'))

# ── 아카이브에서 원문 찾기 ────────────────────────────────────
SK_INDEX = {}
for c in SK['channels']:
    for m in c['messages']:
        SK_INDEX[m['id']] = (c['name'], m)
for t in SK['threads']:
    for m in t['messages']:
        SK_INDEX[m['id']] = (t['parent_channel_name'] + ' › ' + t['name'], m)

DM_BY_ID = {m['id']: m for m in DM['messages']}


def skmsg(mid):
    return SK_INDEX[mid][1]


def dmmsg(mid):
    return DM_BY_ID[mid]


# 첨부 zip(로컬 미저장) URL
ZIP_URLS = {}
for c in SK['channels']:
    for m in c['messages']:
        for a in m.get('attachments') or []:
            if not a.get('local'):
                ZIP_URLS[a['original']] = a['url']
for t in SK['threads']:
    for m in t['messages']:
        for a in m.get('attachments') or []:
            if not a.get('local'):
                ZIP_URLS[a['original']] = a['url']

PROMPT_MSG = dmmsg('1581754024296710350')
PROMPT_TEXT = PROMPT_MSG['content']

# DM 유튜브·앱 링크: links.json에서 제목 가져오기
LBY = {l['url']: l for l in LINKS}


def link_title(url):
    l = LBY.get(url)
    return (l or {}).get('title', '')


def yt(vid):
    return 'https://www.youtube.com/watch?v=' + vid


P = {
    'manual': 'https://www.notion.so/354bd45147e6805c9fb1ea0627a9a986?source=copy_link',
    'invite': 'https://discord.gg/FXWzjVYRfP',
    'drive_win_110': 'https://drive.google.com/drive/u/2/folders/1RDsoTCHgTzKZUe0Kb0Ky1HJjpwxzZNy_',
    'drive_mac_110': 'https://drive.google.com/drive/u/2/folders/1Njh-IxdTLnEIcf-x6YdlfO0xlq1-3VCy',
    'zip_125': ZIP_URLS.get('v1.2.5_.zip', ''),
    'zip_mac_arm': ZIP_URLS.get('streamberry-1.2.6-mac-apple-silicon.zip', ''),
    'zip_mac_intel': ZIP_URLS.get('streamberry-1.2.6-mac-intel.zip', ''),
    'guide_live': 'https://docs.zepeto.me/studio-guide-kr/zepeto-live-pc',
    'guide_3d': 'https://docs.zepeto.me/studio-guide-kr/5rBf-3d',
    'studio_dl': 'https://studio.zepeto.me/console/download/6566fab33f5170112d600b91',
    'liltoon': 'https://github.com/lilxyzw/lilToon/releases?page=3',
    'ezsoftbone': 'https://github.com/EZhex1991/EZSoftBone',
    'ezsoftbone_lec': yt('iRC8xiV3F5U'),
    'cinemachine': 'https://drive.google.com/drive/u/2/folders/1MsNCFqvdoOtXZPG-PPIUK_SbKhQkPrEs',
    'soundpad': 'https://store.steampowered.com/app/629520/Soundpad/',
    'vtuber_rules': 'https://gall.dcinside.com/mini/board/view/?id=vtuberknowhow&no=2235',
    'vtuber_donts': 'https://gall.dcinside.com/mini/board/view/?id=vtuberknowhow&no=2909',
    'vtuber_tips': 'https://m.dcinside.com/mini/vtuberknowhow/6923',
    'zepeto_unity_install': yt('8G1x510ksA8'),
    'zcc_class': yt('2rnEV8oyI1M'),
    'zuc_photo': yt('ZEuZJRSXAC0'),
    'zepeto_ttu': yt('dpFglrMx4f0'),
    'umotion': 'https://assetstore.unity.com/packages/tools/animation/umotion-pro-animation-editor-95991?locale=ko-KR',
    'booth_water': 'https://rakurto.booth.pm/items/1502201',
    'gumroad_facial': 'https://pekochun.gumroad.com/l/FacialReaderFromFileWindow',
    'peko_mocap': yt('xBpQ7E67Klk'),
    'quickmagic': yt('AGlkw5Z1tSY'),
    'cgtrader': 'https://www.cgtrader.com/',
    'superhive': 'https://superhivemarket.com/',
    'fab': 'https://www.fab.com/',
    'sketchfab': 'https://sketchfab.com/',
    'artstation': 'https://www.artstation.com/?sort_by=community&dimension=all',
    'creality': 'https://www.crealitycloud.com/ko',
    'z3p_tsushin': 'https://z3p.me/84PeSj',
    'z3p_sugar': 'https://z3p.me/7PWcRs',
    'uovi': 'https://play.google.com/store/apps/details?id=com.uovi.app',
}

TIPS_SK = [
    {
        'icon': '🧭', 'title': '방송 시작 후 크롬창 — 로그인하지 마세요',
        'body': '방송 시작 버튼을 누르면 크롬창이 하나 떠요. 거기서 로그인하지 말고 우측 상단 앱 점 9개 → 제페토 라이브 → 본인 라이브 방을 찾아 들어가야 연결돼요. 로그인하면 월드만 뜨거나 라이브가 안 보일 수 있어요. 본인 라이브 링크를 그대로 붙여넣어도 돼요.',
        'src': '젶딸질문방 · 딸기소녀 · 2026-05-03 17:17 / 2026-05-09 19:20',
        'mid': '1500411081884041297',
    },
    {
        'icon': '📐', 'title': '브라우저 창은 가로 1080 × 세로 1920',
        'body': '크롬 창 크기를 세로 1920 · 가로 1080으로 맞춰 주세요. 세로 방송 화면에 맞추는 기본 크기예요.',
        'src': '젶딸질문방 · 딸기소녀 · 2026-05-05 00:41', 'mid': '1500885164098715879',
    },
    {
        'icon': '🎥', 'title': 'OBS 연동 — 위젯 링크를 브라우저 소스로',
        'body': '프로그램이 띄운 위젯 링크를 OBS의 브라우저 소스로 추가해요. OBS를 켜기 전에 프로그램을 먼저 실행하면 OBS에서 브라우저 새로고침을 누를 필요가 없어요. 위젯 링크는 설정 → OBS링크에서 복사할 수 있어요(후원·이벤트 팝업 등).',
        'src': '젶딸질문방 · 딸기소녀 · 2026-05-03 17:15 / 자유게시판 · 2026-06-20 18:43',
        'mid': '1517827163712258198',
    },
    {
        'icon': '🍎', 'title': 'macOS에서 열리지 않을 때 — xattr -cr',
        'body': '터미널에 xattr -cr 을 입력(-cr 앞뒤로 공백 꼭!)하고 젶라도와주는딸기 파일을 터미널로 끌어다 놓은 다음 엔터 → 다시 실행하면 열려요.',
        'code': 'xattr -cr ', 'codeLabel': '터미널 명령 (뒤에 파일을 끌어다 놓기)',
        'src': '배포소 › (MAC)젶라도와주는 딸기 1.1.0 댓글 · 군밤 · 2026-06-06 10:47', 'mid': '1512634105668435989',
    },
    {
        'icon': '🔁', 'title': '업데이트 방법',
        'body': '1.2.5부터는 프로그램 안에서 자동 업데이트가 돼요. 폴더를 교체한다면 기존 폴더의 젶라도와주는딸기 폴더를 새 폴더의 것으로 교체해 주세요(세팅·로그가 중요하지 않으면 새 폴더만 쓰고 기존 폴더는 삭제). 1.1.0에서 exe만 교체해 쓰던 분은 폴더 안 version 문서를 지워야 자동 업데이트 팝업이 떠요. Mac은 앱 내 업데이트가 안 되니 디코 공지를 확인해요.',
        'src': '배포소 › (win) 1.2.5 · 딸기소녀 · 2026-08-24 03:34 / 2026-08-25 01:27', 'mid': '1541153769465585784',
    },
    {
        'icon': '🩹', 'title': '크롬창이 안 뜨거나 실행이 안 될 때',
        'body': '크롬이 설치돼 있는지, 압축을 풀었는지 확인해 주세요. 그래도 안 되면 폴더를 전체 삭제하고 최신 버전을 다시 받아 실행해 보세요.',
        'src': '젶딸질문방 · 딸기소녀 · 2026-05-06 22:53 / 2026-05-03 17:27', 'mid': '1501582739638452434',
    },
    {
        'icon': '🪟', 'title': '제어창에서 설정 저장 버튼이 안 보일 때',
        'body': '확장모듈 손님, 어디 계세요?!의 제어판 상단 오른쪽 [새창]을 눌러 제어판을 별도의 크롬 화면으로 열면 해결돼요.',
        'src': '자유게시판 · 우소우소 · 2026-11-22 22:43', 'mid': '1574057664567181493',
    },
    {
        'icon': '🧹', 'title': '업데이트 후 이상할 때 — v1.2.0 txt 문서 삭제',
        'body': '젶라도와주는딸기 v1.2.0 txt 문서를 한 번 삭제한 뒤 프로그램을 다시 켜 보세요.',
        'src': '젶딸질문방 · 딸기소녀 · 2026-10-04 18:46', 'mid': '1556241187965505577',
    },
    {
        'icon': '⏱️', 'title': '위젯 타이머가 계속 보일 때',
        'body': '위젯 → 타이머에서 상시 표시를 끌 수 있어요.',
        'src': '젶딸질문방 · 딸기소녀 · 2026-05-07 21:30', 'mid': '1501924169179336905',
    },
    {
        'icon': '🧩', 'title': '확장모듈은 설치·삭제 후 프로그램 재실행',
        'body': '설정 → 확장모듈 탭의 스토어에서 받을 수 있어요. 기본 확장모듈: 이름 궁합(이름점), 아이스크림 탑 추첨(부스트·후원 시 콘 위에 쌓이고 추첨 시 무너짐), 귀여운 강아지 테마(위젯 디자인 테스트용).',
        'src': '배포소 › (win) 1.2.5 · 딸기소녀 · 2026-08-24 03:39', 'mid': '1541155017124356368',
    },
]

RESOURCES_SK = [
    {'icon': '🎮', 'title': 'ZEPETO LIVE PC 가이드', 'url': P['guide_live'], 'tag': '제페토 공식', 'note': 'PC에서 제페토 라이브를 여는 공식 스튜디오 가이드'},
    {'icon': '🧊', 'title': '3D 모델링 준비하기 (Studio Guide)', 'url': P['guide_3d'], 'tag': '제페토 공식', 'note': '제페토 스튜디오 3D 제작 공식 가이드'},
    {'icon': '⬇️', 'title': 'ZEPETO Studio 다운로드', 'url': P['studio_dl'], 'tag': '제페토 공식', 'note': '스튜디오 설치 페이지'},
    {'icon': '🎨', 'title': 'lilToon (릴툰) 셰이더 — Releases', 'url': P['liltoon'], 'tag': '셰이더', 'note': '딸기소녀는 GitHub 1.7.2 버전을 사용 · booth가 아니라 GitHub 릴리즈에서 받아요', 'badge': '1.7.2'},
    {'icon': '🦴', 'title': 'EZSoftBone (유니티 본 흔들림)', 'url': P['ezsoftbone'], 'tag': '유니티 툴', 'note': '헤어·옷 등 뼈대를 부드럽게 흔들어 주는 키네틱 시뮬레이터 · 채링 강좌 영상도 있어요', 'extra': [{'label': '▶ EZ Soft Bone 강좌 (유튜브)', 'url': P['ezsoftbone_lec']}]},
    {'icon': '🎥', 'title': '유니티 시네머신 저장 스크립트', 'url': P['cinemachine'], 'tag': '유니티 자료실', 'note': '플레이 도중 만든 시네머신 카메라를 저장하는 스크립트 (개발 중) · Google Drive 폴더'},
    {'icon': '🎵', 'title': 'Soundpad (Steam)', 'url': P['soundpad'], 'tag': '방송 툴', 'note': '스팀에서 무료로 받는 방송 브금 재생 프로그램 · 원하는 브금에 단축키를 설정해요 (진사운드 님 정보 공유)'},
    {'icon': '📖', 'title': '버튜버 시작 시 기본 준수사항', 'url': P['vtuber_rules'], 'tag': '방송 팁', 'note': '제라크 크루 · 진사운드 님이 공유한 방송 팁 3편 중 1'},
    {'icon': '🚫', 'title': '버튜버가 하면 안 될 것들', 'url': P['vtuber_donts'], 'tag': '방송 팁', 'note': '제라크 크루 · 진사운드 님이 공유한 방송 팁 3편 중 2'},
    {'icon': '💡', 'title': '하꼬 버튜버의 방송 팁', 'url': P['vtuber_tips'], 'tag': '방송 팁', 'note': '제라크 크루 · 진사운드 님이 공유한 방송 팁 3편 중 3'},
    {'icon': '📺', 'title': '제페토 유니티 설치하기 (2024 수정)', 'url': P['zepeto_unity_install'], 'tag': '강의', 'note': '다퍼주는 솔롱고스 · 유니티 질문방에 자주 링크된 설치 영상'},
    {'icon': '📺', 'title': '[ZCC CLASS] EP.1 How to Unity with my ZEPETO AVATAR', 'url': P['zcc_class'], 'tag': '강의', 'note': 'ZEPETO WINSOME · 10분부터 보면 된다고 딸기소녀가 안내'},
    {'icon': '📺', 'title': '[ZUC 1주차] Zepeto Unity Photo 심화 강의', 'url': P['zuc_photo'], 'tag': '강의', 'note': 'ZEPETO 경구 · 유니티 포토(카메라) 심화'},
    {'icon': '📺', 'title': '[#ZEPETO 튜토리얼] 유니티 4번째 — 큐브', 'url': P['zepeto_ttu'], 'tag': '강의', 'note': 'ZEPETO 뚜 · 큐브로 만드는 기본'},
    {'icon': '🦴', 'title': 'UMotion Pro — Animation Editor', 'url': P['umotion'], 'tag': '유니티 에셋', 'note': '딸기소녀가 모션 작업 대안으로 언급한 유료 애니메이션 편집 에셋 (Unity Asset Store)'},
    {'icon': '💧', 'title': 'InteractiveWater — 만질 수 있는 물 셰이더', 'url': P['booth_water'], 'tag': 'BOOTH', 'note': '라쿠토아이스의 BOOTH 에셋 (VRChat용으로 소개됨)'},
    {'icon': '🎭', 'title': 'FacialReaderFromFileWindow (모캡 스크립트)', 'url': P['gumroad_facial'], 'tag': 'Gumroad', 'note': '줄리 님이 꼭 받아야 한다고 한 페이셜 모캡 에디터 스크립트'},
    {'icon': '📺', 'title': 'iFacialMocap 기록 데이터를 Unity에서 쓰는 법', 'url': P['peko_mocap'], 'tag': '강의', 'note': 'PEKO · 모캡 기록 데이터 활용'},
    {'icon': '📺', 'title': 'Quick Magic — AI로 빠르게 3D 모션캡쳐', 'url': P['quickmagic'], 'tag': '강의', 'note': '유하나 모션캡쳐 · 5분 만에 배우는 AI 모션캡쳐'},
    {'icon': '🛒', 'title': '3D 에셋 사이트 모음', 'url': P['cgtrader'], 'tag': '에셋', 'note': '딸기소녀가 알려 준 사이트: CGTrader · Superhive Market · FAB · Sketchfab · ArtStation · Creality Cloud', 'extra': [
        {'label': 'Superhive Market', 'url': P['superhive']}, {'label': 'FAB', 'url': P['fab']}, {'label': 'Sketchfab', 'url': P['sketchfab']},
        {'label': 'ArtStation', 'url': P['artstation']}, {'label': 'Creality Cloud', 'url': P['creality']}]},
]

TIMELINE_SK = [
    {
        'version': '1.0.0 → 1.0.1', 'date': '2026-05-03', 'title': '첫 공개 · 확장모듈 오류 수정',
        'points': ['1.0.0 공개 직후 확장모듈 오류 → 같은 날 1.0.1 배포 (저장이 안 되는 오류까지 수정)',
                   '사용설명서(Notion) 공개', '문의: 방송 시작 버튼 → 뜬 크롬창에서 로그인하지 말고 제페토 라이브로 입장'],
        'links': [{'label': '📖 사용설명서 Notion', 'url': P['manual']}],
        'mid': '1500469434681397410', 'src': '업데이트-공지 · 2026-05-03',
    },
    {
        'version': '1.1.0', 'date': '2026-05-30 ~ 31', 'title': 'Windows · macOS 첫 지원',
        'points': ['모든 봇 종료 프로그램 불필요', '시청자를 닉네임이 아닌 고유 코드로 구분 → 닉네임을 바꿔도 같은 시청자로 인식', '추가 기능 다수 · Mac 첫 지원 (맥은 1.0.1처럼 보일 수 있음)'],
        'links': [{'label': '🪟 Windows (Google Drive)', 'url': P['drive_win_110']}, {'label': '🍎 macOS (Google Drive)', 'url': P['drive_mac_110']}],
        'mid': '1510360989324021791', 'src': '배포소 › (윈도)/(MAC) 1.1.0 · 2026-05-31',
    },
    {
        'version': '1.2.5 · 1.2.6', 'date': '2026-08-22 ~ 25', 'title': '가벼워짐 · 인식 개선 · 확장모듈 스토어',
        'points': ['가벼워짐 — 프로그램을 무겁게 하던 것을 전부 제거',
                   '후원·부스트·채팅 인식 개선 — ~를 보냈어요 같은 채팅이 후원으로 입력되는 문제, 닉네임 특수문자로 같은 시청자가 다른 사람으로 오인되는 문제 수정',
                   '기록 안정화 — 설정·로그 초기화 문제 해결, 파일 손상 시 백업, 명예의 전당 등 안정 저장',
                   '확장모듈 스토어 오픈 (설정 → 확장모듈) · 설치·삭제 후 재실행',
                   '집계 기능 — 방송 로그 탭에서 기간별 채팅·후원 순위',
                   '프로그램 내 자동 업데이트 · 룰렛 프리셋 저장·TTS 소리 문제 등 버그 수정',
                   'Windows v1.2.5 / Mac v1.2.6 (애플실리콘 M1~M4 · 인텔맥 zip 별도)'],
        'links': [{'label': '🪟 v1.2.5 zip (Discord 첨부)', 'url': P['zip_125']}, {'label': '🍎 v1.2.6 Apple Silicon zip', 'url': P['zip_mac_arm']}, {'label': '🍎 v1.2.6 Intel zip', 'url': P['zip_mac_intel']}],
        'mid': '1541153769465585784', 'src': '배포소 › (win) 1.2.5 · (MAC) 1.2.6 · 2026-08-24~25',
    },
    {
        'version': '1.2.7', 'date': '2026-09-05', 'title': '1.2.5 제보 오류 수정',
        'points': ['1.2.5에서 발견된 제보 오류들을 고쳐 1.2.7로 업데이트', 'Windows에는 1.2.6이 없어요 — 1.2.6은 Mac 버전 번호', '프로그램 안에 뜬 업데이트 공지 배너로 업데이트'],
        'mid': '1545457418287185940', 'src': '자유게시판 · 딸기소녀 · 2026-09-05 00:36',
    },
    {
        'version': '1.2.10', 'date': '2026-10-04', 'title': '후원·미니게임·팬관리 렉 수정 + 통신함 콜라보',
        'points': ['후원이 안 뜨거나 미니게임이 작동하지 않던 문제, 팬 관리 렉 해결',
                   '통신함 님 콜라보 — 방송에서 쓸 수 있는 이치방쿠지 확장모듈 (확장모듈 스토어에서 받고 비밀번호는 통신함 피드에서 확인)'],
        'links': [{'label': '🔗 통신함 콜라보 피드 (z3p.me)', 'url': P['z3p_tsushin']}],
        'mid': '1556202873711366177', 'src': '자유게시판 · 딸기소녀 · 2026-10-04 16:14',
    },
]

POSTS_SK = [
    {
        'title': '헤어용 매트캡', 'date': '2026-03-24', 'author': '딸기소녀',
        'summary': 'AI 생성 매트캡. 상업적 이용 자유 · 출처 미기재 가능. 일반적인 릴툰 매트캡 넣는 방식과 똑같이 넣으면 돼요.',
        'images': ['sk/1485672527564112025_1485672527845134456_unnamed_4', 'sk/1485672527564112025_1485672528255914124_image'],
        'links': [], 'mid': '1485672527564112025', 'chKey': 'sk-th-1485672527564112025',
    },
    {
        'title': '유니티 시네머신 저장하기', 'date': '2026-05-03', 'author': '딸기소녀',
        'summary': '플레이 도중 만든 시네머신 카메라를 저장할 수 있는 스크립트입니다. 아직 개발 중이지만 써볼 분들은 써보세요.',
        'images': [], 'links': [{'label': '📁 Google Drive 폴더', 'url': P['cinemachine']}],
        'mid': '1500510569495531702', 'chKey': 'sk-th-1500510569495531702',
    },
    {
        'title': '얼굴 그림자 지우기', 'date': '2026-06-06', 'author': '딸기소녀',
        'summary': '릴툰 적용할 때 얼굴 부분 그림자를 지워 주는 마스크. 커미션에 써도 되고 출처를 기재하지 않아도 괜찮아요.',
        'images': ['sk/1512742865246359683_1512742865464459435_2026-06-06_175745', 'sk/1512742865246359683_1512742866047340626_Painting_texture_guide_fileFacepainting_guide.psd'],
        'links': [], 'mid': '1512742865246359683', 'chKey': 'sk-th-1512742865246359683',
    },
    {
        'title': '얼굴 림라 지우기', 'date': '2026-07-06', 'author': '딸기소녀',
        'summary': '색/마스크에 이미지처럼 넣으면 돼요. (림라 = 림라이트)',
        'images': ['sk/1523362531610198187_1523362531895279616_facepainting_guide_inverted', 'sk/1523362531610198187_1523362532616835112_image'],
        'links': [], 'mid': '1523362531610198187', 'chKey': 'sk-th-1523362531610198187',
    },
    {
        'title': '피드 업로드 사이즈 가이드라인', 'date': '2026-10-15', 'author': '딸기소녀',
        'summary': '1080×1920 작업물 기준으로 피드·썸네일에서 잘리는 영역을 표시한 이미지 (2160×3840 포함). 자유롭게 저장·배포 가능.',
        'images': ['sk/1560202664304705566_1560202664552435742_zepeto_safezone_1080x1920', 'sk/1560202664304705566_1560202665148030977_zepeto_safezone_2160x3840'],
        'links': [], 'mid': '1560202664304705566', 'chKey': 'sk-th-1560202664304705566',
    },
]

EXPANSIONS_SK = [
    {'tag': '2026-11-22', 'title': '손님, 어디 계세요?! — 피자 배달 게임', 'by': '우소우소',
     'body': '제페토 피자 후원 이벤트에 맞춰 만든 시청자 참여 피자 배달 게임 확장모듈. 젶딸 확장모듈 스토어에서 코드 없이 무료로 받을 수 있고 전용 프레임·채팅 테마도 있어요.',
     'links': [], 'mid': '1573962595868745839'},
    {'tag': '2026-10-31', 'title': '할로윈 경마게임', 'by': '우소우소',
     'body': '마녀를 정해 채팅·부스트·후원으로 응원하고 1등 마녀를 고른 사람 중 한 명을 추첨하는 확장모듈. 확장모듈 스토어에서 암호 없이 받을 수 있어요.',
     'links': [], 'mid': '1566000536048631812'},
    {'tag': '2026-10-25', 'title': '낚시터 · 양털 깎기 (슈가 콜라보)', 'by': '딸기소녀',
     'body': '슈가 님과 콜라보한 두 가지 확장 모듈. 영상 끝에 쿠폰 번호가 있어요.',
     'links': [{'label': '🔗 슈가 콜라보 피드 (z3p.me)', 'url': P['z3p_sugar']}], 'mid': ''},
    {'tag': 'v1.2.5 기본', 'title': '이름 궁합 · 아이스크림 탑 추첨 · 귀여운 강아지 테마', 'by': '딸기소녀',
     'body': '설정 → 확장모듈 스토어에서 바로 받을 수 있는 기본 확장모듈. 이름 궁합은 스트리머와 시청자 닉네임으로 실시간 궁합을 띄우고, 아이스크림 탑은 부스트·후원 시 프로필이 콘 위에 쌓이다 추첨 시 무너져요.',
     'links': [{'label': '🔗 통신함 콜라보 이치방쿠지', 'url': P['z3p_tsushin']}], 'mid': '1541155017124356368'},
]

# ── DM ────────────────────────────────────────────────────────
BUDGET_IMGS = ['dm/1577024637005471938_1581736987172405449_Screenshot_20261213_180822_ChatGPT',
               'dm/1577024637005471938_1581736987772059698_Screenshot_20261213_180911_ChatGPT']
REDCITY_IMGS = ['dm/1577024637005471938_1577042175315812485_2026-11-28_205022',
                'dm/1577024637005471938_1577043732476469438_2026-11-28_211209',
                'dm/1577024637005471938_1577048396647104672_14',
                'dm/1577024637005471938_1577048538141954143_15',
                'dm/1577024637005471938_1577048673987330290_87',
                'dm/1577024637005471938_1577048887041069107_16']

DM_VIDEOS = [
    {'vid': 'iGcpsvWkZlY', 'by': '벨리', 'date': '2026-12-02 00:54', 'note': '블렌더 모델링부터 텍스쳐링까지 모두 AI — AI 3D 도구 이야기의 시작', 'mid': '1577352103897079919'},
    {'vid': '5ZyGDAZCkGQ', 'by': '벨리', 'date': '2026-12-13 18:53', 'note': '성능이 미쳤다는 GPT 신모델 근황 (숏츠)', 'mid': '1581609899249500172'},
    {'vid': '-4G1q_6nMVc', 'by': '벨리', 'date': '2026-12-14 03:15', 'note': '현시점 최강 AI 영상 HAPPY WAN — AI 영상 생성 이야기', 'mid': '1581736259091562576'},
    {'vid': 'GxpJNFnXRg8', 'by': '벨리', 'date': '2026-12-14 03:53', 'note': '정신 나간 K-막장 로판 막장의 덫 EP.1 — AI 드라마 장르 이야기', 'mid': '1581745827330789486'},
    {'vid': 'cgocF_oUCWw', 'by': '벨리', 'date': '2026-12-14 03:54', 'note': 'AI 병맛 로판 — AI 드라마 장르 이야기', 'mid': '1581746068410994739'},
    {'vid': 'FKrA3in3lac', 'by': '화니', 'date': '2026-12-14 03:59', 'note': '게임 스토리 실사화 — Metal Slug 3 실사풍 액션 영화', 'mid': '1581747310952587286'},
    {'vid': 'U33p-lbTgOo', 'by': '화니', 'date': '2026-12-14 04:02', 'note': '2005년 중학교 생태 박물관 견학 영상 — 90년대 공포 컨셉', 'mid': '1581748166104064251'},
    {'vid': 'veO9x2qmHA8', 'by': '화니', 'date': '2026-12-14 04:06', 'note': '충일여고 탐방중 괴음성들림 — 괴이·리미널 영상', 'mid': '1581749204458537162'},
    {'vid': 'tivjkJzPS8Q', 'by': '화니', 'date': '2026-12-14 04:08', 'note': '새하고등학교 시공간붕괴 사건 #00 — 괴이·리미널 영상', 'mid': '1581749606180454440'},
    {'vid': '9TjaFjaVBO8', 'by': '벨리', 'date': '2026-12-14 07:49', 'note': '블렌더 × 클로드 코드 — 말로 3D 만드는 무료 툴 (숏츠)', 'mid': '1581805389446381591'},
    {'vid': 'oY-TppuJm58', 'by': '화니', 'date': '2026-12-20 01:34', 'note': 'SUNCINEMA — [몰아보기] EP.8~17 "조선에 간 바이커" · "팻맨 스타일의 감독" — 미로가 "이세계와 현재를 연결한듯한 연출이"라고 감상', 'mid': '1583885163908038809'},
    {'vid': 'D8caMTjcN3Y', 'by': '벨리', 'date': '2026-12-20 06:17', 'note': '미남재형 — 유부남과 라면 · 현실과 AI 활용 숏츠 — 화니 "요거 주식 시리즈 재밋어 ㅋㅋ"', 'mid': '1583956428861870171'},
    {'vid': 'zJmcGvFyYvQ', 'by': '벨리', 'date': '2026-12-20 06:31', 'note': '지옥에서 온 동딱이 — 고물가시대 1200원 도시락 싸왔습니다 · "요즘 다 살기 힘들거든"', 'mid': '1583960071178551358'},
    {'vid': 'CWVJy1KnILI', 'by': '벨리', 'date': '2026-12-23 06:08', 'note': '또떴냐 — 하루아침에 뒤집힌 AI 서열 근황 #Shorts · "이것봐!!!"', 'mid': '1585041468643475596'},
    {'vid': 'Ce8e8kFDkzM', 'by': '벨리', 'date': '2026-12-27 15:31', 'note': '바이브빌더 — 챗GPT 스카이다이브(Skydive) 총정리 · 화니 "오 이거 거의 에이전트구나"', 'mid': '1586632609423687790'},
]

# 12-27 새로 받은 프롬프트 파일·링크
DM_FILES = [
    {'icon': '📦', 'title': '공간 고정 및 확장 프롬프트 16파트 — SPATIAL_EXPANSION_MASTER_V1', 'url': 'assets/docs/dm/1577024637005471938_1586631184052396062_-1.zip', 'tag': 'ZIP · 703KB · 로컬',
     'note': '벨리가 12-27 15:25 보낸 파일(원래 이름 "공간 고정 및, 확장-1.zip"). SPATIAL_EXPANSION_MASTER_V1_PART01~16_BILINGUAL_TECHNICAL.docx 16개. 벨리: "이거 등록해서 호출하면돼"'},
    {'icon': '📦', 'title': '2D·3D 공간 설계도 프롬프트 16파트 — 3D_2D_SPACE_BLUEPRINT_MASTER', 'url': 'assets/docs/dm/1577024637005471938_1586631184333672488_2D3D-1.zip', 'tag': 'ZIP · 2.00MB · 로컬',
     'note': '원래 이름 "2D&3D설계도,공간설계-1.zip". PART01~16 (54~60p, docx/pdf 혼합). 벨리: "카메라 배치는.. 너무 용량이 크대", "이건ㅋㅋㅋ크레딧이 비싸.."'},
    {'icon': '📁', 'title': '벨리 구글 드라이브 폴더 — AI 촬영 기법 포함', 'url': 'https://drive.google.com/drive/folders/1lcPkEOc1YZMliipNANItN2NabFVZiv68', 'tag': 'Google Drive',
     'note': '12-27 15:33 공유 — "여기", "조금 ai촬영 기법 담긴 것도 담아봤어" · "이거 등록해서 호출하면돼"'},
    {'icon': '🔗', 'title': '리틀리 | 올인원 프로필링크 — designer_keyyy', 'url': 'https://litt.ly/designer_keyyy', 'tag': '프로필 링크',
     'note': '화니가 12-27 15:32 공유 — 프리미어 무음제거 플러그인 "여기서 받으면 돼"'},
]

DM_NEWS_TIPS = [
    {'icon': '🎙️', 'title': '프리미어 무음제거 플러그인 — 무음 구간 1초 컷편집', 'body': '화니가 12-27 구매(카카오페이 "무음 구간, 1초만에 컷편집 해주는 플러그인 상품 결제가 완료되었습니다"). "맥 사용하면 지금 공짜더라" → 벨리: "플러그인 대박". 다운로드 링크는 리틀리 designer_keyyy. 화니: "회사에서 쓰려면 전화 걸듯이 해야겟네 ㅋㅋ"', 'src': '미로(벨리) DM · 2026-12-27 15:29 ~ 15:34', 'mid': '1586632140999893044'},
    {'icon': '🏆', 'title': '벨리 — 제페토 축전에 나왔었다', 'body': '벨리: "나 저번 축전 제페토 축전에 나왔었대!" · "다 말해주시더라" / 화니: "대박 축하해! 나 계속 조이 방송 봣엇는데 안보여서 어디쯤에 나오나햇는데!!" · "초반에 나왓엇나보다 중후반에 봐가지구"', 'src': '미로(벨리) DM · 2026-12-27 15:44 ~ 15:50', 'mid': '1586635903865200773'},
    {'icon': '🎬', 'title': '화니 — 백룸 영상 시도 중', 'body': '"조아조아. 나는 백룸 영상 시도중이야" (15:41)', 'src': '미로(벨리) DM · 2026-12-27 15:41', 'mid': '1586635196600418452'},
    {'icon': '📺', 'title': '벨리 — AI 드라마 연재 계획', 'body': '"나 요즘 ai 드라마 연재 계획 있어서" · "이거 등록해서 호출하면돼" (공간 확장·2D/3D 설계도 프롬프트 파일 2종)', 'src': '미로(벨리) DM · 2026-12-27 15:36', 'mid': '1586633822462677075'},
    {'icon': '🧩', 'title': '벨리의 AI 드라마 제작 시스템 — 시나리오 → Agent → 콘티 → …', 'body': '"시나리오 입력 → Agent 분석 → 콘티 제작 → 사이트 등록 → 타임라인 재생 → 부분 수정 → 영상 프롬프트 추출" · "지금 색연출 시스템짜는데" · "원하는 선화나 연출은 스스로 짜야하는데ㅜ" · "이거 모델링 시연비용과 그냥 영상 비용까지 하면 정말 잘 써야겠더라" / 화니: "영상은 로컬 ai 없으려나"', 'src': '미로(벨리) DM · 2026-12-27 15:52 ~ 15:59', 'mid': '1586638946073452565'},
]

DM_PROMPT_IMG = ['dm/1577024637005471938_1586632140961874003_IMG_2593']

MIRO_IMGS = [
    ('dm/1577024637005471938_1582563283125145600_01_kling', '01 · Kling'),
    ('dm/1577024637005471938_1582563282739536013_02_seedance', '02 · Seedance'),
    ('dm/1577024637005471938_1582563282256920647_03_magi', '03 · Magi'),
    ('dm/1577024637005471938_1582563281904734400_04_wan', '04 · Wan'),
    ('dm/1577024637005471938_1582563281531576320_05_global_video', '05 · Global Video'),
    ('dm/1577024637005471938_1582563281170596073_06_higgsfield', '06 · Higgsfield'),
    ('dm/1577024637005471938_1582563280541716661_07_image_generation', '07 · Image Generation'),
    ('dm/1577024637005471938_1582563280096858162_08_ai_3d', '08 · AI 3D'),
    ('dm/1577024637005471938_1582563279656460428_09_blender', '09 · Blender'),
    ('dm/1577024637005471938_1582563279308464230_10_local_pipeline', '10 · Local Pipeline'),
    ('dm/1577024637005471938_1582563292079984711_11_astra', '11 · Astra'),
    ('dm/1577024637005471938_1582563291681792060_file_000000008ac08211b04bc1d74c828c0f', '추가 카드'),
]

DM_FLOW = [
    {'date': '12-01', 'count': 20, 'desc': '인사(안녕 미로!) · 화니가 만든 월드/캐릭터챗 배경 스크린샷 6장(레드시티 등) 공유'},
    {'date': '12-02', 'count': 21, 'desc': 'AI 영상/3D 도구(힉스필드, MCP, 블렌더) · 조선시대 아포칼립스 이미지 · 디즈니같은 3D 애니메이션 도전'},
    {'date': '12-04', 'count': 16, 'desc': '캐릭터챗 크리스마스 준비 · 캐릭터챗 배경 여러 장 넣는 법(플러스 버튼) · 무한 루프 영상'},
    {'date': '12-05', 'count': 5, 'desc': '플러스 버튼이 안 눌린다는 이야기 · 캐릭터챗 배경 설정 질문'},
    {'date': '12-13', 'count': 72, 'desc': '블렌더 신규 AI 모델 · 제페토 축전 좋아요/댓글 부탁 · AI 드라마/유료화·수익성 이야기 시작'},
    {'date': '12-14', 'count': 431, 'desc': '대화의 본체 — AI 산업·특이점·로컬 AI·MCP·스토리텔링·AI 드라마 장르/수익/예산·프롬프트/문서화'},
    {'date': '12-16', 'count': 6, 'desc': '벨리가 MIRO / AI CREATIVE ENGINEERING AI 기술 아카이브 카드 12장 선물'},
    {'date': '12-17', 'count': 3, 'desc': '고마워 미로 … 아스트라 무한 모드를 써볼게 · 헤헤'},
    {'date': '12-20', 'count': 21, 'desc': '화니가 "팻맨 스타일" 조선에 간 바이커 공유 → 벨리 감상 · 벨리가 현실·AI 활용 숏츠 2개 공유(유부남과 라면, 1200원 도시락) · "요즘 다 살기 힘들거든" · 화니 "요거 주식 시리즈 재밋어"'},
    {'date': '12-23', 'count': 3, 'desc': '벨리 "이것봐!!!" — 하루아침에 뒤집힌 AI 서열 근황 숏츠 · "오빠 클로드 이번에 업데이트했대"'},
    {'date': '12-25', 'count': 3, 'desc': '화니 "우리 미로 메리크리스마스" · 클로드 알잘딱깔센 · 블렌더 도구를 100%까지 뽑아내는 AI'},
    {'date': '12-26', 'count': 2, 'desc': '벨리 "메리 크리스마스야!!!" · "오빠 잘지내또?"'},
    {'date': '12-27', 'count': 76, 'desc': '벨리가 공간 확장·2D/3D 설계도 프롬프트 16파트씩 zip 2개 전송 · 구글 드라이브 폴더(AI 촬영 기법) · 프리미어 무음제거 플러그인 · 스카이다이브(Skydive) · 리틀리 링크 · AI 드라마 연재 계획 · 제페토 축전 출연 소식 · 색연출 시스템·AI 드라마 제작 파이프라인 (마지막 15:59)'},
]

CHECKLIST = [
    {'id': 'sk-manual', 'group': '🍓 딸기왕국에서 챙길 것', 'label': '젶라도와주는딸기 사용설명서(Notion) 훑어보기', 'hint': '배포·업데이트·확장모듈 구조 확인'},
    {'id': 'sk-tips', 'group': '🍓 딸기왕국에서 챙길 것', 'label': '방송 시작·OBS·1080×1920 실행 팁 기억하기', 'hint': '크롬 로그인 말고 점 9개 → 제페토 라이브 / 프로그램 먼저 실행'},
    {'id': 'sk-xattr', 'group': '🍓 딸기왕국에서 챙길 것', 'label': 'Mac 실행 오류 xattr -cr 해결법 기록해 두기', 'hint': '터미널 xattr -cr + 공백 + 파일 드래그 + 엔터'},
    {'id': 'sk-liltoon', 'group': '🍓 딸기왕국에서 챙길 것', 'label': 'lilToon 1.7.2 + 얼굴 그림자/림라 마스크 적용해 보기', 'hint': '유니티 자료실 게시글 이미지 참고 · 커미션 사용 가능'},
    {'id': 'sk-matcap', 'group': '🍓 딸기왕국에서 챙길 것', 'label': '헤어용 매트캡으로 릴툰 머리 표현 테스트', 'hint': '상업적 이용 자유 · 출처 미기재 가능'},
    {'id': 'sk-cinemachine', 'group': '🍓 딸기왕국에서 챙길 것', 'label': '유니티 시네머신 저장 스크립트 내려받아 테스트', 'hint': '플레이 중 만든 카메라 저장 · 아직 개발 중'},
    {'id': 'sk-ezsoftbone', 'group': '🍓 딸기왕국에서 챙길 것', 'label': 'EZSoftBone으로 뼈 흔들림(헤어·옷) 테스트', 'hint': '채링 EZ Soft Bone 강좌 영상 함께 보기'},
    {'id': 'sk-safezone', 'group': '🍓 딸기왕국에서 챙길 것', 'label': '피드 업로드 사이즈 가이드라인(1080×1920)을 작업물에 씌워 보기', 'hint': '피드·썸네일에서 잘리는 영역 확인'},
    {'id': 'sk-soundpad', 'group': '🍓 딸기왕국에서 챙길 것', 'label': 'Soundpad로 방송 브금 세팅 알아보기', 'hint': '스팀 무료 · 단축키로 브금 재생'},
    {'id': 'sk-expansion', 'group': '🍓 딸기왕국에서 챙길 것', 'label': '확장모듈 스토어·최신 콜라보(이치방쿠지 등) 확인', 'hint': '설정 → 확장모듈 · 설치 후 프로그램 재실행'},
    {'id': 'dm-bg', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': '캐릭터챗 배경 여러 장 넣기 — 플러스(+) 버튼으로 앨범에서 선택', 'hint': '크리에이터가 아니어도 여러 장 가능'},
    {'id': 'dm-budget', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': 'AI 드라마 예산 시뮬레이션(531,900 / 215,000 / 5,859,060원) 기록해 두기', 'hint': '완성 10분 · 컷당 4회 시도 · 4K 기준'},
    {'id': 'dm-videos', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': '공유 유튜브 10선 중 참고할 영상 골라보기', 'hint': 'AI 영상 · 블렌더 · 괴이/리미널 · 막장 로판'},
    {'id': 'dm-prompt', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': 'PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0 프롬프트 적용해 보기', 'hint': 'PART별 A4 80~100페이지 · 10개 전문 챕터'},
    {'id': 'dm-miro', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': 'MIRO AI CREATIVE ENGINEERING 카드 12장 훑어보기', 'hint': 'Kling · Seedance · Wan · Higgsfield · Blender · Astra 등'},
    {'id': 'dm-files', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': '공간 확장·2D/3D 설계도 프롬프트 16파트 파일 2종(zip) 내려받아 훑어보기', 'hint': 'SPATIAL_EXPANSION_MASTER_V1 · 3D_2D_SPACE_BLUEPRINT_MASTER · 12-27'},
    {'id': 'dm-drive', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': '벨리 구글 드라이브 폴더 — AI 촬영 기법 확인', 'hint': '12-27 15:33 공유 폴더'},
    {'id': 'dm-premiere', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': '프리미어 무음제거 플러그인 — 맥은 무료 · designer_keyyy 리틀리에서 받기', 'hint': '무음 구간 1초 컷편집 · 12-27 15:29'},
    {'id': 'dm-skydive', 'group': '💬 미로(벨리) DM에서 챙길 것', 'label': '챗GPT 스카이다이브(Skydive) 영상 보기 — "거의 에이전트"', 'hint': '바이브빌더 · 12-27 15:31'},
    {'id': 'un-posts', 'group': '🎨 제페토 유니티 아틀리에에 옮길 것', 'label': '유니티 자료실 5개 게시글(매트캡·마스크·시네머신·세이프존)을 아틀리에 카드로 옮기기', 'hint': '이미지·링크는 이 아카이브에서 그대로 가져올 수 있어요'},
    {'id': 'un-links', 'group': '🎨 제페토 유니티 아틀리에에 옮길 것', 'label': '스크립트·셰이더 링크(릴툰·EZSoftBone·UMotion Pro 등)를 리소스 목록에 넣기', 'hint': '🔗 링크·리소스 탭에서 복사'},
    {'id': 'un-faq', 'group': '🎨 제페토 유니티 아틀리에에 옮길 것', 'label': '유니티질문방 Q&A에서 자주 나온 질문을 FAQ로 정리하기', 'hint': '1,010개 메시지 · 검색 탭에서 키워드로 찾기'},
]


def main():
    core = {
        'built': '2026-12-27',
        'collected': '2026-12-19',
        'updated': '2026-12-27',
        'intro': '디스코드에 쌓인 딸기나라 딸기왕국 서버와 미로(벨리) DM을 뒤져 나중에 제페토 유니티 아틀리에에 바로 쓸 수 있는 것들만 뽑았어요.',
        'sources': [
            {
                'id': 'sk', 'emoji': '🍓', 'name': '딸기나라 딸기왕국',
                'lead': '제페토 라이브 스트리머용 프로그램 젶라도와주는딸기와 제페토 유니티 자료가 모인 커뮤니티 디스코드 서버예요. 딸기소녀(@sunnycutelove)가 직접 답변하는 질문방이 자료의 본체예요.',
                'stats': [
                    {'label': '메시지', 'value': '3,152'}, {'label': '채널·게시글', 'value': '13 · 14'},
                    {'label': '이미지', 'value': '224'}, {'label': '기간', 'value': '2026-01 ~ 2026-12'},
                ],
                'blocks': [
                    {
                        'kind': 'program', 'emoji': '🍓', 'title': '젶라도와주는딸기',
                        'badge': '최신 v1.2.10 · 2026-10-04',
                        'desc': '제페토 라이브 스트리머용 프로그램. 후원·부스트·채팅 인식, 위젯, 확장모듈 스토어, 집계 기능이 들어 있어요. 딸기나라 딸기왕국 디스코드 안에서만 배포하니 공식 서버에서 받아 주세요.',
                        'facts': [
                            {'k': '개발·배포', 'v': '딸기소녀(@sunnycutelove) · 딸기나라 딸기왕국에서만 배포 (초대 링크는 자유롭게 공유 가능)'},
                            {'k': '최신 버전', 'v': 'Windows v1.2.10 (2026-10-04) · Mac v1.2.6 (2026-08-25, 애플실리콘/인텔 별도)'},
                            {'k': '업데이트', 'v': '1.2.5부터 프로그램 안에서 자동 업데이트 · Mac은 앱 내 업데이트 없음 → 디코 공지 확인'},
                            {'k': '확장모듈', 'v': '설정 → 확장모듈 탭의 스토어에서 설치 · 설치·삭제 후 프로그램 재실행'},
                        ],
                        'links': [
                            {'label': '📖 사용설명서 (Notion)', 'url': P['manual'], 'note': '딸기소녀가 직접 쓴 공식 사용설명서', 'tag': '필수'},
                            {'label': '💬 딸기나라 딸기왕국 디스코드', 'url': P['invite'], 'note': '프로그램은 이 서버 안에서만 배포 · 초대 링크 자유 공유', 'tag': '배포'},
                            {'label': '🪟 1.1.0 Windows (Google Drive)', 'url': P['drive_win_110'], 'note': '1.1.0 배포 폴더 — 모든 봇 종료 프로그램이 필요 없어지고 고유 코드로 시청자를 구분했어요', 'tag': '구버전'},
                            {'label': '🍎 1.1.0 macOS (Google Drive)', 'url': P['drive_mac_110'], 'note': '맥 첫 지원 버전 (1.0.1처럼 보일 수 있어요)', 'tag': '구버전'},
                            {'label': '🪟 v1.2.5 Windows zip (Discord 첨부)', 'url': P['zip_125'], 'note': '44.9MB · 디스코드 서명 URL이라 만료될 수 있어요. 만료되면 배포소 게시글에서 내려받으세요', 'tag': '첨부'},
                            {'label': '🍎 v1.2.6 Mac Apple Silicon zip', 'url': P['zip_mac_arm'], 'note': 'M1~M4 (2020년 하반기 이후 맥) · 46.9MB · 서명 URL 만료 가능', 'tag': '첨부'},
                            {'label': '🍎 v1.2.6 Mac Intel zip', 'url': P['zip_mac_intel'], 'note': '2020년 이전 맥 · 48.1MB · 서명 URL 만료 가능', 'tag': '첨부'},
                        ],
                    },
                    {'kind': 'timeline', 'emoji': '🧾', 'title': '버전 · 배포 이력', 'items': TIMELINE_SK},
                    {'kind': 'tips', 'emoji': '🛠️', 'title': '실행 · 오류 해결 팁', 'items': TIPS_SK},
                    {'kind': 'links', 'emoji': '📚', 'title': '공식 가이드 · 바로 쓰는 자료', 'note': '두 아카이브의 전체 외부 링크 55개는 🔗 링크·리소스 탭에서 볼 수 있어요.', 'items': RESOURCES_SK},
                    {'kind': 'posts', 'emoji': '🧊', 'title': '제페토 유니티 자료실 게시글 5', 'note': '유니티자료실 포럼 게시글 5개 — 매트캡·마스크·시네머신·세이프존', 'items': POSTS_SK},
                    {'kind': 'expansions', 'emoji': '🧩', 'title': '확장모듈 · 최신 소식', 'items': EXPANSIONS_SK},
                ],
            },
            {
                'id': 'dm', 'emoji': '💬', 'name': '미로(벨리) DM',
                'lead': '벨리(ru0208 · 화니가 미로라고 부르는 상대)와 2026-12-01 ~ 12-27에 나눈 디스코드 개인 대화예요. AI 영상·드라마·블렌더·캐릭터챗 이야기와 선물로 받은 AI 기술 카드 12장, 12-27에 받은 공간 확장·2D/3D 설계도 프롬프트 파일 2종(zip)이 들어 있어요.',
                'stats': [
                    {'label': '메시지', 'value': '681'}, {'label': '첨부 이미지', 'value': '23'},
                    {'label': '외부 링크', 'value': '18'}, {'label': '기간', 'value': '2026-12-01 ~ 12-27'},
                ],
                'blocks': [
                    {
                        'kind': 'tips', 'emoji': '🖼️', 'title': '캐릭터챗 배경 팁 — 플러스(+) 버튼',
                        'note': '캐릭터챗은 크리에이터가 아니어도 배경을 여러 장 넣을 수 있어요. 화니가 한 개밖에 안 된다고 하자 벨리가 플러스 버튼을 눌러 보라고 알려 줬고, 앨범에서 선택창이 떠서 여러 장이 들어갔어요.',
                        'items': [
                            {'icon': '➕', 'title': '배경 추가는 플러스(+) 버튼 → 앨범에서 선택', 'body': '캐릭터챗 편집에서 배경 칸의 플러스 버튼을 누르면 앨범에서 여러 장을 고를 수 있어요. 크리에이터가 아닐 때도 여러 장이 들어가요. (벨리: "다 들어갈텐데, 크리 아닐때도 됐어", "플러스버튼 눌러봐써?")', 'src': '미로(벨리) DM · 2026-12-04 23:41 ~ 12-05 00:27', 'mid': '1578421165704089683'},
                            {'icon': '🌆', 'title': '화니가 만든 월드/캐릭터챗 배경 — 레드시티', 'body': '다음 업데이트 구간에 캐릭터챗 배경으로도 넣을 예정이던 작업물. 표지판이 위를 보라는 듯 이상하고, 일반 건물과 다른 배열의 무한성처럼 펼쳐진 건물들.', 'src': '미로(벨리) DM · 2026-12-01 04:22 ~ 04:49', 'mid': '1577048887351316532'},
                        ],
                        'gallery': REDCITY_IMGS,
                    },
                    {
                        'kind': 'budget', 'emoji': '💰', 'title': 'AI 드라마 수익 · 예산 시뮬레이션',
                        'note': '벨리가 2026-12-13~14에 공유한 ChatGPT 예산 시뮬레이션 화면(12-14 03:18). 대화에 함께 적힌 요약 기준이에요 — 완성 영상 10분, 컷당 생성 시도 4회, 4K.',
                        'facts': [
                            {'k': '기본 구독료', 'v': '531,900원'},
                            {'k': '추가 시스템 운영비', 'v': '215,000원'},
                            {'k': '영상 생성 · 재생성', 'v': '5,859,060원'},
                        ],
                        'quotes': [
                            '여기서 생성비나 시스템비 다 빼면 남는 건 20%도 안 되고, 실제로 채널 운영해도 적자야',
                            '문제는.. 여기 인건비가 없다는 거',
                            '수정비로만 60만 원도 리스크야',
                            'AI 드라마 한 편 각잡고 만드려면 2~3주는 잡고 만드는데, 하나 수정하면 처음부터 뒷부분도 수정해야 할 때가 있어',
                            'AI 영상 스크립트 쓸 때는 1초마다 동작 제어에 배경 같은 걸 다 고정하고, 모델링·카메라 동선을 넣어서 실험해 봐야 해',
                        ],
                        'quotesBy': '벨리 · 2026-12-14',
                        'images': BUDGET_IMGS,
                    },
                    {'kind': 'videos', 'emoji': '🎬', 'title': '공유 유튜브 링크 15선 (+ 앱 1)', 'items': DM_VIDEOS, 'app': {'title': 'Uovi — AI Short Drama Maker', 'url': P['uovi'], 'note': 'Google Play · AI 짧은 드라마 제작 앱 (벨리 공유 · 2026-12-14 04:10)'}},
                    {
                        'kind': 'prompt', 'emoji': '📜', 'title': 'PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0',
                        'text': PROMPT_TEXT, 'by': '벨리 · 2026-12-14 04:25', 'mid': PROMPT_MSG['id'],
                        'context': '벨리: "이건 내가 연구한 프롬프트인데, 프로그램 같은 거 원리나 이해가 안 가면 문서화해서 저장해두는 용도야"',
                        'note': 'PART별 A4 80~100페이지 · 10개 전문 챕터 · 약 80개 세부 레슨 · DOCX 제작 규격.',
                    },
                    {'kind': 'gallery', 'emoji': '🎁', 'title': 'MIRO / AI CREATIVE ENGINEERING 카드 12장',
                     'note': '2026-12-16 10:01~10:02, 벨리가 "선물이야 오빠"라며 보낸 AI 크리에이티브 엔지니어링 기술 아카이브 카드 12장(lilToon과 함께 클로드랑 아스트라가 좋더라고).',
                     'items': [{'k': k, 'label': lab} for k, lab in MIRO_IMGS]},
                    {'kind': 'flow', 'emoji': '🗓️', 'title': '대화 흐름 (일자별)', 'items': DM_FLOW},
                    {'kind': 'links', 'emoji': '🧠', 'title': '12-27 새로 받은 프롬프트 파일 · 링크', 'note': '벨리가 "프롬프트는 길어서 여기로 안 보내지고 파일로 만든 것만"이라며 보낸 zip 2종과 구글 드라이브 폴더, 리틀리 링크. zip은 이 아카이브에 로컬 저장돼 있어요(⬇ 내려받기).', 'items': DM_FILES},
                    {'kind': 'tips', 'emoji': '🆕', 'title': '12-25 ~ 12-27 새 소식 — 플러그인 · 축전 출연 · 백룸', 'note': '크리스마스 인사 이후 다시 이어진 이야기에서 나온 새 소식들이에요.', 'items': DM_NEWS_TIPS, 'gallery': DM_PROMPT_IMG},
                ],
            },
        ],
        'checklist': CHECKLIST,
    }

    # 갤러리 이미지 키 검증
    keys = {g['k'] for g in GALLERY}
    def check_keys(block, path=''):
        missing = []
        if isinstance(block, dict):
            for kk, vv in block.items():
                if kk in ('images', 'gallery') and isinstance(vv, list):
                    for x in vv:
                        if isinstance(x, str) and x not in keys:
                            missing.append(x)
                if kk == 'items' and isinstance(vv, list) and block.get('kind') == 'gallery':
                    for x in vv:
                        if x.get('k') not in keys:
                            missing.append(x.get('k'))
                check_keys(vv, path)
        elif isinstance(block, list):
            for x in block:
                check_keys(x, path)
        return missing
    miss = check_keys(core)
    if miss:
        raise SystemExit('갤러리에 없는 이미지 키: ' + str(miss))

    OUT.write_text(json.dumps(core, ensure_ascii=False, indent=1), encoding='utf-8')
    print('wrote', OUT, OUT.stat().st_size, 'bytes')
    print('prompt len', len(PROMPT_TEXT), 'zip urls ok', all([P['zip_125'], P['zip_mac_arm'], P['zip_mac_intel']]))
    for v in DM_VIDEOS:
        print(' video', v['vid'], link_title('https://www.youtube.com/watch?v=' + v['vid'])[:70])


if __name__ == '__main__':
    main()
