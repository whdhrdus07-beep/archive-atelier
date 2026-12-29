# 🗄️ 아카이브 아틀리에 — 딸기나라 딸기왕국 (+ 🔐 서버 PIN 게이트 DM)

디스코드에 쌓여 있던 아카이브를 뒤져 **제페토 유니티 아틀리에에 바로 쓸 수 있는 것**만 뽑아 모은 단일 페이지 웹앱입니다.

- **딸기나라 딸기왕국** (`work/discord-archive/strawberry-kingdom`, 2026-12-19 수집) — 채널 13 · 포럼 게시글(스레드) 14 · 메시지 3,152 · 첨부 227(이미지 224 + mov 1 + txt 2) → 공개 저장소에 남아 있는 부분
- **🔐 미로(벨리) DM** (2026-12-19 최초 수집 · 2026-12-27 증분) — 메시지 681 · 이미지 23 · zip 2 → **2026-12-29 보안 전환으로 공개 저장소에서 전부 빠지고** `atelier-sync` `private_data`(key `archive_dm`, `archive_docs`) PIN 인증 뒤로 이동
- 공개 합계 **메시지 3,152 · 이미지 224장 · 외부 링크 37개** / PIN 인증 후 DM 합계까지 **3,833 · 247장 · 55개** (2026-12-27 기준)

## 🔐 서버 PIN 게이트 (2026-12-29)

- 운영자 모드(`?owner=1`·`#owner`·`Ctrl/Cmd+Shift+P`·🔄 동기화 PIN 인증·라벨 5번 클릭)를 켜면 딸기왕국 아카이브가 열립니다.
- **DM 대화(`data/chat/dm.json`)·DM 이미지(`assets/full/dm`, `assets/thumb/dm`)·DM 문서(`assets/docs/dm`)·딸기왕국 첨부문서(`assets/docs/sk`)·DM 유래 핵심정보(core.json 의 DM 소스·체크리스트)·DM 갤러리/링크/메타는 공개 저장소에 없습니다.**
- 운영자 모드에서 `atelier-sync` 의 `action=private_data&key=archive_dm&pin=<PIN>` 을 호출해, PIN 이 맞을 때만 비공개 Drive 폴더의 `archive_dm.json`(대화·메타·갤러리 23·링크 18·이미지 data URL·DM core)을 받아 사이드바·갤러리·링크·핵심정보·적용 메모에 합쳐요.
  - 첨부 문서(zip 2·mov 1·txt 2)는 링크를 누를 때 `action=private_data&key=archive_docs&pin=<PIN>` 으로 그때 받아 내려받아요.
  - PIN 은 🔄 동기화 창에서 한 번 인증하면 `localStorage` `atelier.syncPin` 에 저장돼요. PIN 이 없거나 틀리면 DM 자리는 `🔒 DM (PIN 인증 필요)` 로 표시되고 데이터는 받지 않아요.
  - `fetch('data/chat/dm.json')` 같은 정적 폴백은 없어요(파일 자체가 404).
- 적용 메모 체크리스트는 공개 13개(딸기왕국 10 + 아틀리에 이관 3), DM 체크리스트 9개는 PIN 인증 후 합쳐집니다.

## 탭 구성

| 탭 | 내용 |
|---|---|
| ✨ 핵심 정보 | 🍓 젶라도와주는딸기 버전·배포 이력(1.0.0 → 1.2.10)과 Notion·Google Drive·Discord 첨부 링크, 실행·오류 해결 팁(`xattr -cr`, 크롬 로그인 없이 점 9개 → 제페토 라이브, OBS 위젯, 1080×1920), 제페토 라이브·유니티 공식 가이드, lilToon·EZSoftBone·시네머신 스크립트, 유니티 자료실 게시글 5개, 확장모듈 소식 (+ 🔐 PIN 인증 후: 캐릭터챗 배경 팁, AI 드라마 예산, 공유 유튜브 15선, `PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0`, MIRO 카드 12장, 대화 흐름, 새 프롬프트 링크) |
| 💬 전체 채팅 | 소스·채널·스레드 사이드바(딸기왕국 13채널 + 14게시글, + 🔐 PIN 인증 후 DM), 키워드 검색, 작성자·기간 필터, 최신순/오래된순, 답장 인용, 첨부 이미지 인라인 보기(→ `#photoView`), 메시지 복사, 50개씩 더 보기 페이지네이션 |
| 🖼️ 이미지 갤러리 | 이미지 224장(딸기왕국) + 🔐 PIN 인증 후 DM 23장 — 소스·채널별 필터, `#photoView` 라이트박스(작성자·날짜·채널·메시지 맥락·이전/다음·채팅에서 보기) |
| 🔗 링크·리소스 | 외부 링크 37개(딸기왕국) + 🔐 PIN 인증 후 DM 18개를 유튜브·디스코드·노션·구글 드라이브·GitHub·제페토 공식·툴·에셋·커뮤니티·기타로 묶어 열기·복사 |
| 📝 적용 메모 | 제페토 유니티 아틀리에에 옮길 항목 체크리스트(공개 13 + 🔐 DM 9) + 항목 메모 + 커스텀 항목 + 자유 메모. `localStorage` `aa.checks.v1` · `aa.notes.v1` 저장, 요약 복사, 🔄 동기화(site_key `archive-atelier`)·JSON 백업 지원 |

## 패밀리 바 & 동기화

- 패밀리 바(상·하단): 무료 허브 · 빌드잇 허브 · 컷 · AI · 뷰티 · 폰트 · 카페 · 유튜브 · **아카이브 아틀리에(active)** · 블로그. `일러스트 아틀리에`·`포트폴리오`는 `data-owner-only`(운영자 모드에서만 표시).
- 공용 블록은 `work/youtube-atelier/index.html`의 `ATELIER_SYNC_WIDGET` · `HWANI_SYNC_GUARD` · `HWANI_OWNER_BADGE` · `HWANI_OWNER_GUARD` · `HWANI_FEEDBACK`을 그대로 주입하고 `archive-atelier`용으로 패치했습니다.
  - `var SITE_KEY = "archive-atelier"`, `PREFIXES = ["aa."]`
  - 방문자 동기화 `G_PREFIXES`·`G_LABELS`, 패밀리 마스터 동기화 `MASTER_PREFIXES`·`MASTER_LABELS`에 `["aa.", "archive-atelier"]` 추가
  - JSON 파일 백업·불러오기 → `window.aaExportJson` / `window.aaImportJson`
- 운영자 모드: `?owner=1` · 빈 곳 5번 클릭 · `Ctrl/Cmd+Shift+P` · 🔄 동기화 PIN 성공 → `hwani_owner_mode=1` · `🔓 운영자 모드` 배지 표시, 배지 클릭으로 끄기.
- **운영자 모드 게이트**: 운영자 모드 ON일 때만 5개 탭과 딸기왕국 아카이브가 열립니다. 방문자 화면(운영자 모드 OFF)에는 상단 패밀리 바·`🔄 동기화`·`💬 피드백`만 보이고 본문 대신 `🔒 운영자 전용 아카이브입니다` 잠금 안내 카드가 표시됩니다. `hwaniowner` 이벤트로 잠금 카드와 아틀리에 화면이 새로고침 없이 즉시 전환됩니다.

## 폴더 구조

```
work/archive-atelier/
├── index.html                 ← 단일 HTML (외부 CDN 없음, CSS·JS 인라인)
├── data/
│   ├── meta.json              ← 공개(딸기왕국) 소스·채널·스레드 목록과 수치
│   ├── core.json              ← 핵심 정보 큐레이션(공개: 딸기왕국 소스 + 체크리스트 13)
│   ├── gallery.json           ← 공개 이미지 224장 인덱스
│   ├── links.json             ← 공개 외부 링크 37개
│   ├── images.json            ← 변환 매니페스트(빌드 도구용)
│   └── chat/                  ← 딸기왕국 채널·스레드 JSON 27개 (dm.json 은 gitignore · 공개 저장소에 없음)
├── assets/
│   ├── full/sk/*.webp         ← 딸기왕국 원본 최적화(긴 변 1920px, q84)
│   ├── thumb/sk/*.webp        ← 딸기왕국 썸네일(긴 변 480px, q72)
│   └── docs/sk/               ← (gitignore) 비공개 Drive archive_docs.json 으로 이동
└── tools/                     ← 재빌드·검증 도구
    ├── convert_images.py      ← 원본 → WebP 변환
    ├── build_data.py          ← archive.json → meta/chat/gallery/links
    ├── build_core.py          ← 핵심 정보 큐레이션(core.json)
    ├── template.html          ← 앱 템플릿(자리 표시자 2개)
    ├── inject.py              ← 공용 블록 주입 → index.html
    └── verify.py              ← 데이터 정합성 + 화면 검증
```

## 다시 빌드하기

```bash
python3 work/archive-atelier/tools/convert_images.py   # 이미지 변환 (PIL + ffmpeg)
python3 work/archive-atelier/tools/build_data.py        # 채팅·갤러리·링크·메타 JSON
python3 work/archive-atelier/tools/build_core.py        # 핵심 정보 JSON
python3 work/archive-atelier/tools/inject.py            # index.html 생성
```

> ⚠️ 2026-12-29 보안 전환 이후: `tools/build_data.py`·`build_core.py` 는 원본 아카이브에서 DM 포함으로 다시 만들 수 있어요. 재빌드 후에는 반드시
> ① `data/chat/dm.json`·`assets/*/dm/`·`assets/docs/sk/` 가 추적되지 않는지(`git status`),
> ② 공개 `meta/gallery/links/core` 에서 DM 이 빠졌는지 확인하고, 바뀐 DM 부분은 `archive_dm.json`(비공개 Drive)을 다시 만들어 올려야 해요.
> 백업·업로드본은 `downloads/private-atelier-backups-2026-12-29/archive-atelier/` 와 `downloads/atelier-sync-private-upload-2026-12-29/`.

## 배포·보안 메모 (2026-12-29)

- 공개 저장소 `whdhrdus07-beep/archive-atelier` (GitHub Pages, `main` / `gh-pages`)에는 딸기왕국 서버 자료와 앱 껍데기만 있어요. DM 데이터·첨부는 커밋되지 않습니다(`.gitignore`).
- `atelier-sync-v4-private.gs` 를 새 버전으로 배포하고, 비공개 Drive 폴더에 `archive_dm.json`·`archive_docs.json` 을 올리고 `OWNER_PIN`·`PRIVATE_DATA_FOLDER_ID` 를 Script Property 에 설정해야 DM 이 열려요(`work/README-v4-security.md`).
- ⚠️ 2026-12-29 이전 git 히스토리에는 예전 `data/chat/dm.json`·`assets/full/dm`·`assets/thumb/dm`·`assets/docs/*` 가 남아 있어요(강제 푸시·히스토리 재작성은 하지 않음). 저장소를 Private 으로 바꾸거나 히스토리를 정리하면 완전히 가려져요.
