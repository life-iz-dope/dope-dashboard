#!/usr/bin/env bash
# 김도프 비서실 대시보드 — GitHub Pages 배포 스크립트
# 전제: GitHub에 공개 저장소 life-iz-dope/dope-dashboard 가 이미 있어야 합니다.
#       (Pickle의 GitHub 연결은 저장소 '생성' 권한이 없어 이 한 단계만 사람이 해야 합니다.)
set -euo pipefail
OWNER="life-iz-dope"
REPO="dope-dashboard"
URL="https://${OWNER}.github.io/${REPO}/"

cd "$(dirname "$0")"

if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "https://github.com/${OWNER}/${REPO}.git"
else
  git remote add origin "https://github.com/${OWNER}/${REPO}.git"
fi

echo "→ 코드 올리기"
if git ls-remote --exit-code --heads origin main >/dev/null 2>&1; then
  # 저장소에 이미 커밋이 있는 경우(README 자동 생성 등) 내용을 합칩니다.
  git fetch origin main
  git merge --allow-unrelated-histories -X ours -m "원격 main과 병합" origin/main >/dev/null 2>&1 || true
fi
git push -u origin main

echo "→ GitHub Pages 켜기"
gh api -X POST "repos/${OWNER}/${REPO}/pages" \
  -f build_type=legacy -f 'source[branch]=main' -f 'source[path]=/' >/dev/null 2>&1 \
 || gh api -X PUT "repos/${OWNER}/${REPO}/pages" \
  -f build_type=legacy -f 'source[branch]=main' -f 'source[path]=/' >/dev/null 2>&1 \
 || echo "  (API로 Pages를 켜지 못했습니다. 저장소 Settings → Pages → Deploy from a branch → main / (root) → Save 로 한 번만 켜 주세요.)"

echo "→ 배포 확인 (최대 2분)"
for i in $(seq 1 20); do
  code=$(curl -s -o /dev/null -w '%{http_code}' "$URL")
  echo "  시도 $i: HTTP $code"
  if [ "$code" = "200" ]; then
    body=$(curl -s "$URL")
    case "$body" in
      *김도프\ 비서실*) echo "✅ 배포 완료: $URL" ;;
      *) echo "⚠️ 200이지만 내용이 예상과 다릅니다. 몇 분 뒤 다시 확인하세요." ;;
    esac
    exit 0
  fi
  sleep 6
done
echo "❌ 아직 404입니다. Pages 빌드가 끝난 뒤 $URL 을 다시 확인하세요."
exit 1
