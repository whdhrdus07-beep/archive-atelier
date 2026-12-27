# 🗄️ 아카이브 아틀리에 — 딸기왕국 & 미로(벨리) DM

디스코드에 쌓여 있던 두 아카이브를 뒤져 **제페토 유니티 아틀리에에 바로 쓸 수 있는 것**만 뽑아 모은 단일 페이지 웹앱입니다.

- **딸기나라 딸기왕국** (`work/discord-archive/strawberry-kingdom`, 2026-12-19 수집) — 채널 13 · 포럼 게시글(스레드) 14 · 메시지 3,152 · 첨부 227(이미지 224 + mov 1 + txt 2)
- **미로(벨리) DM** (`work/discord-archive/dm-belli`, 2026-12-19 최초 수집 · **2026-12-27 증분 업데이트**) — 메시지 681 (+105) · 첨부 이미지 23 (+1) · zip 파일 2
- 합계 **메시지 3,833 · 이미지 247장 · 외부 링크 55개** (2026-12-27 기준)

## 탭 구성

| 탭 | 내용 |
|---|---|
| ✨ 핵심 정보 | 🍓 젶라도와주는딸기 버전·배포 이력(1.0.0 → 1.2.10)과 Notion·Google Drive·Discord 첨부 링크, 실행·오류 해결 팁(`xattr -cr`, 크롬 로그인 없이 점 9개 → 제페토 라이브, OBS 위젯, 1080×1920), 제페토 라이브·유니티 공식 가이드, lilToon·EZSoftBone·시네머신 스크립트, 유니티 자료실 게시글 5개, 확장모듈 소식 / 💬 캐릭터챗 배경 플러스 버튼 팁, AI 드라마 예산 시뮬레이션(531,900 / 215,000 / 5,859,060원), 공유 유튜브 10선 + Uovi, `PROFESSIONAL LIBRARY DOCUMENTATION MASTER V1.0` 프롬프트 원문(복사 버튼), MIRO 카드 12장 |
| 💬 전체 채팅 | 소스·채널·스레드 사이드바(딸기왕국 13채널 + 14게시글 + DM), 키워드 검색, 작성자·기간 필터, 최신순/오래된순, 답장 인용, 첨부 이미지 인라인 보기(→ `#photoView`), 메시지 복사, 50개씩 더 보기 페이지네이션 |
| 🖼️ 이미지 갤러리 | 이미지 246장을 소스(딸기왕국 224 / DM 22)·채널별로 필터해 그리드로 보고 `#photoView` 라이트박스(작성자·날짜·채널·메시지 맥락·이전/다음·채팅에서 보기) |
| 🔗 링크·리소스 | 두 아카이브의 외부 링크 48개를 유튜브·디스코드·노션·구글 드라이브·GitHub·제페토 공식·툴·에셋·커뮤니티·기타로 묶어 열기·복사 |
| 📝 적용 메모 | 제페토 유니티 아틀리에에 옮길 항목 체크리스트 18개 + 항목 메모 + 커스텀 항목 + 자유 메모. `localStorage` `aa.checks.v1` · `aa.notes.v1` 저장, 요약 복사, 🔄 동기화(site_key `archive-atelier`)·JSON 백업 지원 |

## 패밀리 바 & 동기화

- 패밀리 바(상·하단): 무료 허브 · 빌드잇 허브 · 컷 · AI · 뷰티 · 폰트 · 카페 · 유튜브 · **아카이브 아틀리에(active)** · 블로그. `일러스트 아틀리에`·`포트폴리오`는 `data-owner-only`(운영자 모드에서만 표시).
- 공용 블록은 `work/youtube-atelier/index.html`(2026-12-19)의 `ATELIER_SYNC_WIDGET` · `HWANI_SYNC_GUARD` · `HWANI_OWNER_BADGE` · `HWANI_OWNER_GUARD` · `HWANI_FEEDBACK`을 그대로 주입하고 `archive-atelier`용으로 패치했습니다.
  - `var SITE_KEY = "archive-atelier"`, `PREFIXES = ["aa."]`
  - 방문자 동기화 `G_PREFIXES`·`G_LABELS`, 패밀리 마스터 동기화 `MASTER_PREFIXES`·`MASTER_LABELS`에 `["aa.", "archive-atelier"]` 추가
  - JSON 파일 백업·불러오기 → `window.aaExportJson` / `window.aaImportJson`
- 운영자 모드: `?owner=1` · 빈 곳 5번 클릭 · `Ctrl/Cmd+Shift+P` · 🔄 동기화 PIN 성공 → `hwani_owner_mode=1` · `🔓 운영자 모드` 배지 표시, 배지 클릭으로 끄기.
- **운영자 모드 게이트**: 운영자 모드 ON일 때만 5개 탭(핵심 정보·전체 채팅·이미지 갤러리·링크·리소스·적용 메모)과 미로(벨리) DM·딸기왕국 전체가 열립니다. 방문자 화면(운영자 모드 OFF)에는 상단 패밀리 바·`🔄 동기화`·`💬 피드백`만 보이고 본문 대신 `🔒 운영자 전용 아카이브입니다` 잠금 안내 카드가 표시됩니다. `hwaniowner` 이벤트로 잠금 카드와 아틀리에 화면이 새로고침 없이 즉시 전환됩니다.

## 폴더 구조

```
work/archive-atelier/
├── index.html                 ← 단일 HTML (외부 CDN 없음, CSS·JS 인라인)
├── data/
│   ├── meta.json              ← 소스·채널·스레드 목록과 수치
│   ├── core.json              ← 핵심 정보 큐레이션(카드·프롬프트 원문·체크리스트)
│   ├── gallery.json           ← 이미지 246장 인덱스(작성자·날짜·채널·메시지 맥락)
│   ├── links.json             ← 외부 링크 48개(분류·제목·출처)
│   ├── images.json            ← 변환 매니페스트(원본·해상도·용량, 빌드 도구용)
│   └── chat/                  ← 채널·스레드별 메시지 JSON 27개 + dm.json (총 28개, 필요할 때 fetch)
├── assets/
│   ├── full/{sk,dm}/*.webp    ← 원본 최적화(긴 변 1920px, q84) — 20.2MB
│   ├── thumb/{sk,dm}/*.webp   ← 썸네일(긴 변 480px, q72) — 2.3MB
│   └── docs/sk/               ← .mov 1개 + .txt 2개 원본(다운로드용) · .mov 포스터는 full/thumb에 있음
└── tools/                     ← 재빌드·검증 도구
    ├── convert_images.py      ← 원본 118MB → WebP 20.2MB + 2.3MB (EXIF 회전 보정, 알파 유지, .mov 포스터)
    ├── build_data.py          ← archive.json → meta/chat/gallery/links
    ├── build_core.py          ← 핵심 정보 큐레이션(core.json)
    ├── template.html          ← 앱 템플릿(자리 표시자 2개)
    ├── inject.py              ← 공용 블록 주입 → index.html
    └── verify.py              ← 데이터 정합성 + Playwright 검증(194 checks: 방문자 잠금·운영자 모드 전환 포함) & 스크린샷
```

## 다시 빌드하기

```bash
python3 work/archive-atelier/tools/convert_images.py   # 이미지 변환 (PIL + ffmpeg)
python3 work/archive-atelier/tools/build_data.py        # 채팅·갤러리·링크·메타 JSON
python3 work/archive-atelier/tools/build_core.py        # 핵심 정보 JSON
python3 work/archive-atelier/tools/inject.py            # index.html 생성
LD_LIBRARY_PATH=/workspace/.aptwork/jslibs/usr/lib/x86_64-linux-gnu \
  python3 work/archive-atelier/tools/verify.py          # 로컬 서버 + Playwright 194 checks
```

## 이미지 처리 메모

- 원본 118MB → **full 20.2MB + thumb 2.3MB** (약 5.8배 절감). 전부 WebP로 변환하고 EXIF 회전(`ImageOps.exif_transpose`)을 적용, 투명 PNG 55장은 알파 유지.
- `.mov`(IMG_1744)는 ffmpeg로 포스터를 뽑아 `full`/`thumb`의 `*_poster.webp`로 두고, 채팅에서는 포스터 + "내려받기" 안내 카드로 표시(브라우저에서 바로 재생하지 않음). `.txt` 2개는 `assets/docs/sk/`에 복사해 내려받기 링크.
- 로컬에 저장하지 않은 배포 zip 3개(1.2.5 Windows / 1.2.6 Mac 애플실리콘·인텔)는 Discord 서명 URL(만료 가능)로 안내 카드만 표시.

## 배포·보안 메모

- 아직 원격 GitHub 저장소가 없어 **git init + 로컬 첫 커밋까지만** 해 두었습니다. `whdhrdus07-beep/archive-atelier` 저장소를 만든 뒤 `main` 푸시하고 Pages를 켜면 됩니다(소스 `main / (root)` 권장).
- 이 아카이브에는 **개인 DM(벨리와의 576개 메시지·이미지 22장)** 과 **서버 채팅 원문(닉네임·프로필·대화)** 이 들어 있습니다. 공개 GitHub Pages에 그대로 올리면 누구나 볼 수 있으므로, 아래 중 하나를 고르는 것이 안전합니다.
  1. **비밀번호 암호화(vault)** — `illustration-atelier`와 같은 방식(PBKDF2-SHA256 + AES-256-GCM, `data/vault.enc.json`, 평문 데이터는 `.gitignore`)으로 채팅 데이터(`data/chat/*.json`)와 DM 이미지를 암호화하고 잠금 화면 뒤에 두기. 사이트 껍데기·핵심 정보(공개 가능한 서버 자료만)는 평문 유지 가능.
  2. **비공개(Private) 저장소 + Pages 비공개** — Pages 비공개는 유료 조직 계정에서만 가능하고, 개인 계정 Pages는 공개입니다. 대안으로 로컬에서만 열기.
  3. **일부만 공개** — 딸기왕국 서버 자료(공개 서버)만 올리고 DM(`data/chat/dm.json`, `assets/*/dm/*`)은 빼기. 단 서버 채팅에도 닉네임이 포함됩니다.
- 현재 상태: 전부 평문 로컬 파일이며, 커밋에도 평문으로 들어 있습니다(로컬 git). 원격 푸시 전에는 1~3 중 선택을 적용하는 것이 좋습니다.
