#!/usr/bin/env python3
"""쇼핑 커넥트 CPA 초안 md → data.json `drafts.cpa` (초안 탭 ③ 섹션).

사용: python3 tools/import-cpa-drafts.py [md파일명]

- 기본 대상: downloads/cpa-22-drafts-2026-12-02.md
- 각 편에서 상품명·번호·제목·본문·발행용 태그 10개·브랜드 커넥트 ID·공정위 문구를 뽑는다.
- 결과는 drafts.cpa 배열(cpa01~cpa22)과 drafts.cpaLabel·cpaNote 로 들어간다.
- 기존 drafts.naver / published / files / sample 은 건드리지 않는다.
- 카테고리(cat)는 상품 성격에 맞춰 번호별로 지정한다(CAT_BY_NO).
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(os.path.dirname(BASE), "downloads")
DATA = os.path.join(BASE, "data.json")
DEFAULT_MD = "cpa-22-drafts-2026-12-02.md"

CAT_BY_NO = {
    1: "노트북 거치대", 2: "노트북 거치대", 3: "노트북 거치대",
    4: "노트북 거치대", 5: "노트북 거치대",
    6: "포터블 모니터", 7: "포터블 모니터", 8: "포터블 모니터",
    9: "보조배터리", 10: "보조배터리", 11: "보조배터리",
    12: "충전 어댑터",
    13: "녹음기", 14: "녹음기",
    15: "태블릿", 16: "태블릿", 17: "태블릿",
    18: "모니터",
    19: "로봇청소기 비교",
    20: "빔프로젝터", 21: "빔프로젝터",
}


def warn(msg):
    print("  ! " + msg)


def parse(md_name):
    path = os.path.join(DL, md_name)
    if not os.path.exists(path):
        raise SystemExit("파일 없음: %s" % path)
    src = open(path, encoding="utf-8").read()

    # "## 1. 상품명" 단위로 자른다
    parts = re.split(r"\n## (\d+)\. ", "\n" + src)
    items = []
    for i in range(1, len(parts), 2):
        no = int(parts[i])
        seg = parts[i + 1]
        product = seg.split("\n", 1)[0].strip()
        seg_body = seg.split("\n", 1)[1] if "\n" in seg else ""

        tm = re.search(r"### 제목\n+(.*?)\n+### 본문", seg_body, re.S)
        bm = re.search(r"### 본문\n+(.*?)\n+### 발행용 태그", seg_body, re.S)
        gm = re.search(r"### 발행용 태그[^\n]*\n+(.*?)\n+### CPA 링크", seg_body, re.S)
        ids = []
        for cid in re.findall(r"ID:\s*(/[0-9]+)", seg_body):
            if cid not in ids:
                ids.append(cid)
        dm = re.search(r"### CPA 링크[^\n]*\n(.*?)(?:\n### |\Z)", seg_body, re.S)

        if not (tm and bm):
            warn("%d번(%s) 제목/본문 구조를 못 찾았습니다 — 건너뜀" % (no, product))
            continue
        if not gm:
            warn("%d번(%s) 발행용 태그를 못 찾았습니다" % (no, product))
        if not ids:
            warn("%d번(%s) 브랜드 커넥트 ID를 못 찾았습니다" % (no, product))

        title = tm.group(1).strip().replace("\n", " ")
        body = bm.group(1).strip()
        if body.count("링크 삽입 위치") != 2:
            warn("%d번(%s) 본문 링크 삽입 위치가 2곳이 아닙니다" % (no, product))
        if not (1000 <= len(body) <= 1400):
            warn("%d번(%s) 본문 분량이 1,000~1,400자를 벗어났습니다 (%s자)" % (no, product, format(len(body), ",")))
        tags = []
        if gm:
            tags = [t.strip() for t in gm.group(1).split(",") if t.strip()]
            if len(tags) != 10:
                warn("%d번 태그가 10개가 아닙니다 (%d개)" % (no, len(tags)))

        disclosure = ""
        if dm:
            for line in dm.group(1).splitlines():
                line = line.strip()
                if not line or line.startswith("[") or set(line) <= set("-—"):
                    continue
                disclosure = line
                break

        cat = CAT_BY_NO.get(no, "쇼핑 커넥트")
        cpa_id = ids[0] if ids else ""
        link_slots = body.count("링크 삽입 위치")
        if len(ids) > 1:
            todo = "링크 ① %s · ② %s 치환 → 최상단 공정위 스티커 → 발행" % (ids[0], ids[1])
        else:
            todo = "링크 ①·②에 %s 치환 → 최상단 공정위 스티커 → 발행" % (cpa_id or "상품 ID")
        items.append({
            "id": "cpa%02d" % no,
            "no": no,
            "product": product,
            "title": title,
            "cat": cat,
            "date": "12/04",
            "status": "임시저장",
            "note": "%s · 본문 %s자 · 태그 %d개 · 링크 %d곳" % (cat, format(len(body), ","), len(tags), link_slots),
            "todo": todo,
            "body": body,
            "bodySource": "downloads/" + md_name,
            "chars": len(body),
            "tags": tags,
            "cpaId": cpa_id,
            "cpaIds": ids,
            "disclosure": disclosure,
        })
    return items


def main():
    md_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MD
    items = parse(md_name)
    if not items:
        raise SystemExit("초안을 하나도 뽑지 못했습니다.")

    data = json.load(open(DATA, encoding="utf-8"))
    drafts = data.setdefault("drafts", {})
    old = {d.get("id"): d for d in drafts.get("cpa", [])}
    # 상태(임시저장/수정필요/발행완료)만 유지하고, 본문·태그·ID·안내 문구는 md 기준으로 새로 쓴다.
    for it in items:
        prev = old.get(it["id"])
        if prev and prev.get("status"):
            it["status"] = prev["status"]
    drafts["cpa"] = items
    drafts["cpaLabel"] = "쇼핑 커넥트 CPA 초안 · %d편 (분석→구조→집필→10차 퇴고)" % len(items)
    drafts["cpaNote"] = (
        "타겟·검색 의도·키워드(메인/서브/롱테일)·VOC 장단점을 먼저 분석하고 7비트 구조로 다시 쓴 21편입니다(로봇청소기 2종은 비교 1편). 도입 훅·구어체·제목·키워드·호흡·최종 검수까지 5~10차 퇴고를 추가해 편당 누적 9~10회입니다. "
        "본문 1,000~1,400자·한 줄 12~22자, 미확인 가족·직장 설정과 타인 후기 인용은 삭제했습니다. "
        "각 편 `📄 초안 보기`에서 본문과 발행용 태그 10개, 본문 링크 삽입 위치 ①·②의 브랜드 커넥트 ID를 복사할 수 있습니다. "
        "공정위 문구는 본문에 넣지 않았으니 발행 시 최상단 스티커로 넣으세요."
    )

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("wrote %s — drafts.cpa %d편" % (DATA, len(items)))
    for it in items:
        print("  · %s (%2d) %-28s %5d자 태그 %2d %s"
              % (it["id"], it["no"], it["product"][:28], it["chars"], len(it["tags"]), it["cpaId"]))


if __name__ == "__main__":
    sys.exit(main())
