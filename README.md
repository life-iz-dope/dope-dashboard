# 김도프 비서실 (dope-dashboard)

매일 아침 챙길 것만 한 화면에 모은 라이트모드 대시보드입니다.
GitHub Pages로 배포되며, 주소 하나만 북마크해 두면 됩니다.

## 화면 구성

1. **글감** — 12/02 수집 44건 중 추천 Top 5와 제목 3안(줄을 누르면 복사), 전체 수집 글감(카테고리 필터), 인스타 AI 캐러셀 10계정
2. **초안** — ① 인스타 변환 초안 8편(카드뉴스 → 블로그, `초안 보기`) ② 블로그 원고·임시저장·발행 대기: 임시저장함 13편 + 발행 14편 + 파일 초안 4편 ③ 쇼핑 커넥트 CPA 초안 22편. 본문이 연결된 항목은 `초안 보기`로 전문(제목안·본문·발행용 태그)을 모달에서 바로 읽고, 발행용 태그는 `태그 복사`로 따로 복사합니다. CPA 편은 모달 하단 `발행 준비물`에서 브랜드 커넥트 상품 ID와 공정위 문구도 복사됩니다.
3. **쇼핑커넥트 · 블런지 협찬 · 할 일 체크리스트** — 도핑카트 누적 지표, 협찬 조건, 체크박스(브라우저에 저장)
4. **네이버페이 적립 · 자동 루틴** — 잔액과 최근 적립, 매일 도는 루틴 3개 상태

## 초안 보기 (모달)

- 카드의 `📄 초안 보기`를 누르면 모달이 열립니다. 배경 터치, X 버튼, Esc, 하단 `닫기`로 닫힙니다.
- 모달에는 분류·날짜·원본 파일명·전문 글자수, 제목안(있을 때), 본문이 마크다운(제목·인용·표·목록)으로 렌더되고, 하단 `본문 복사`로 전문을 복사합니다.
- 모바일(iPhone Safari)은 전체 화면 시트로 뜨고, 본문 영역만 스크롤되며 상·하단에 안전영역 여백을 둡니다.

### 본문 넣는 방법

`downloads/*.md` 초안 파일을 `data.json`에 넣는 작업은 스크립트로 합니다.

```bash
cd dope-dashboard
python3 tools/sync-draft-bodies.py
```

- `drafts.naver / published / files` 항목에 `body`, `bodySource`(원본 md 경로), 그리고 제목안이 있으면 `titles`를 기록합니다.
- `sample.items` (카드뉴스 변환 초안 목록)도 같은 스크립트가 채웁니다.
- 파일이 없거나 구조가 바뀌면 그 항목은 건드리지 않고 경고만 냅니다.
- 본문이 없는 항목(순수 글감·빈 임시저장)은 `초안 보기` 버튼이 생기지 않습니다.

### CPA 초안 22편 넣는 방법

`downloads/cpa-22-drafts-2026-12-02.md`(상품별 `## N. 상품명` / `### 제목` / `### 본문` / `### 발행용 태그` / `### CPA 링크`)를 `drafts.cpa`로 옮깁니다.

```bash
cd dope-dashboard
python3 tools/import-cpa-drafts.py
```

- 상품명·번호·제목·본문·태그 10개·브랜드 커넥트 ID·공정위 문구를 뽑아 `cpa01`~`cpa22`로 기록합니다(기존 `naver / published / files / sample`은 그대로).
- 카테고리(`cat`)는 `CAT_BY_NO` 표에서 지정합니다. 다른 md로 다시 돌릴 때는 `python3 tools/import-cpa-drafts.py 파일명.md`.
- 직접 고친 `note / todo / status` 문구는 재실행해도 유지됩니다.

## 데이터 갱신 방법

화면의 모든 숫자·목록은 **`data.json` 한 파일**에서 나옵니다. `index.html`은 손대지 않아도 됩니다.

- `meta.updatedLabel` : 화면 오른쪽 위 "업데이트" 표시
- `stats` : 상단 요약 카드 4개
- `topics` : 추천 글감(제목 3안 포함)
- `accounts` : 인스타 캐러셀 계정
- `drafts` : 임시저장함 / 파일 초안 / CPA 초안(`cpa`, `cpaLabel`, `cpaNote`)
- `commerce`, `sponsorship`, `todos`, `points`, `routines` : 나머지 섹션

`todos`의 체크 상태는 방문자 브라우저(localStorage)에만 저장되므로 `data.json`과 무관합니다.

## 아이폰 홈 화면에 추가 (앱처럼 쓰기)

사파리에서 배포 주소를 연 뒤 **공유 → 홈 화면에 추가**를 누르면 주소창 없이 전체 화면으로 열립니다.

- `apple-mobile-web-app-capable` / `apple-mobile-web-app-status-bar-style` / `apple-mobile-web-app-title`(`김도프 비서실`) 메타 포함
- 아이콘: `apple-touch-icon.png` (180×180), `favicon-32.png`, `icon-192/512.png`
- 홈 화면 앱은 밝은 상태바 + 라이트 배경으로 뜨고, 상단·하단에 안전영역(`safe-area-inset`) 여백을 둡니다.

## 로컬에서 보기

`data.json`을 읽어오므로 로컬 서버로 열어야 합니다.

```bash
cd dope-dashboard
python3 -m http.server 8000
# http://localhost:8000
```

## 개인정보

전화번호·이메일·생년월일·계좌·로그인 정보는 넣지 않았습니다.
검색 노출을 막기 위해 `noindex`를 걸어 두었습니다.
