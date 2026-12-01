# 김도프 비서실 (dope-dashboard)

매일 아침 챙길 것만 한 화면에 모은 라이트모드 대시보드입니다.
GitHub Pages로 배포되며, 주소 하나만 북마크해 두면 됩니다.

## 화면 구성

1. **오늘의 AI 글감** — 12/01 수집 45건 중 추천 Top 5와 제목 3안(복사 버튼), 인스타 AI 캐러셀 10계정, `Nod` 카드뉴스 → 블로그 변환 샘플(전문 보기/접기 + 본문 복사)
2. **블로그 원고 · 임시저장 · 발행 대기** — 임시저장함 3편 + 파일 초안 3편과 각 편의 다음 할 일
3. **쇼핑커넥트 · 블런지 협찬 · 할 일 체크리스트** — 도핑카트 누적 지표, 협찬 조건, 체크박스(브라우저에 저장)
4. **네이버페이 적립 · 자동 루틴** — 잔액과 최근 적립, 매일 도는 루틴 3개 상태

## 데이터 갱신 방법

화면의 모든 숫자·목록은 **`data.json` 한 파일**에서 나옵니다. `index.html`은 손대지 않아도 됩니다.

- `meta.updatedLabel` : 화면 오른쪽 위 "업데이트" 표시
- `stats` : 상단 요약 카드 4개
- `topics` : 추천 글감(제목 3안 포함)
- `accounts` : 인스타 캐러셀 계정
- `drafts` : 임시저장함 / 파일 초안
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
