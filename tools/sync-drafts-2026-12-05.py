#!/usr/bin/env python3
"""인스타 변환 12편 · 여행 3편 새 md → data.json (2026-12-05 재작업 반영)

- downloads/insta-ai-blog-2026-12-04.md → sample.items (s01~s12)
- downloads/travel-drafts-renewed-2026-12-05.md → drafts.naver n04/n03/n02 + drafts.files f03

사용: python3 tools/sync-drafts-2026-12-05.py
"""
import json
import os
import re

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(os.path.dirname(BASE), "downloads")
DATA = os.path.join(BASE, "data.json")

INSTA = "insta-ai-blog-2026-12-04.md"
TRAVEL = "travel-drafts-renewed-2026-12-05.md"


def read(name):
    with open(os.path.join(DL, name), encoding="utf-8") as f:
        return f.read()


def insta_pieces():
    src = read(INSTA)
    parts = re.split(r"\n# (\d+편\..*?)\n", src)
    out = []
    for i in range(1, len(parts), 2):
        seg = parts[i + 1]
        tm = re.search(r"## 제목안 3개\n(.*?)\n\n## 본문", seg, re.S)
        bm = re.search(r"## 본문\n(.*?)\n### 발행용 태그", seg, re.S)
        gm = re.search(r"### 발행용 태그[^\n]*\n(.+)", seg)
        titles = [re.sub(r"^\d+\.\s*", "", l).strip().strip("`") for l in tm.group(1).splitlines() if l.strip()]
        tags = [t.strip() for t in gm.group(1).split(",") if t.strip()] if gm else []
        out.append({"header": parts[i].strip(), "titles": titles,
                    "body": bm.group(1).strip(), "tags": tags})
    return out


def travel_pieces():
    src = read(TRAVEL)
    parts = re.split(r"\n## (\d)편\. .*?\n", src)
    out = {}
    for i in range(1, len(parts), 2):
        no = int(parts[i])
        seg = parts[i + 1]
        tm = re.search(r"### 제목\n(.*?)\n+### 본문", seg, re.S)
        bm = re.search(r"### 본문\n+(.*?)\n+### 발행용 태그", seg, re.S)
        gm = re.search(r"### 발행용 태그[^\n]*\n(.+)", seg)
        tags = [t.strip() for t in gm.group(1).split(",") if t.strip()] if gm else []
        out[no] = {"title": tm.group(1).strip(), "body": bm.group(1).strip(), "tags": tags}
    return out


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    insta = insta_pieces()
    travel = travel_pieces()
    print("insta", len(insta), "travel", len(travel))

    items = data.get("sample", {}).get("items", [])
    assert len(items) == len(insta), (len(items), len(insta))
    for it, p in zip(items, insta):
        it["body"] = p["body"]
        it["titles"] = p["titles"]
        it["title"] = p["titles"][0]
        it["chars"] = len(p["body"])
        it["tags"] = p["tags"]
        it["meta"] = "%d자 · 태그 %d개 · 12편 재작업본" % (len(p["body"]), len(p["tags"]))
        it["bodySource"] = "downloads/" + INSTA

    # n04 푸꾸옥=1편, n03 괌=2편, n02 타이베이=3편
    by_id = {d["id"]: d for d in data["drafts"]["naver"]}
    for did, no in (("n04", 1), ("n03", 2), ("n02", 3)):
        d = by_id.get(did)
        if not d:
            print("  ! 없음", did)
            continue
        d["body"] = travel[no]["body"]
        d["title"] = travel[no]["title"]
        d["bodySource"] = "downloads/" + TRAVEL
        d["note"] = "여행 · 본문 %d자 · 태그 %d개 · 12/05 재작업" % (len(travel[no]["body"]), len(travel[no]["tags"]))
        print("  ·", did, no, len(travel[no]["body"]))

    for f in data["drafts"].get("files", []):
        if f["id"] == "f03":
            f["title"] = "여행 제휴 3편 — 푸꾸옥 날씨 / 괌 리티디안 / 타이베이 시저파크 (12/05 재작업)"
            f["body"] = "\n\n---\n\n".join(
                "## %d편. %s\n\n%s" % (no, travel[no]["title"], travel[no]["body"]) for no in (1, 2, 3)
            )
            f["bodySource"] = "downloads/" + TRAVEL
            f["note"] = "여행 3편 · 편당 1,300~1,320자 · 12/05 재작업"
            print("  · f03", len(f["body"]))

    meta = data["meta"]
    meta["build"] = "v1.9 · CPA 21편·인스타 12편·여행 3편 기획부터 전면 재작성 (12/05)"
    meta["updatedLabel"] = "12월 5일 (토) 02:10"
    meta["updated"] = "2026-12-05T02:10:00+09:00"

    data["drafts"]["cpaNote"] = (
        "타겟·검색 의도·키워드(메인/서브/롱테일)·VOC 장단점을 먼저 표로 정리한 뒤 5단 뼈대로 본문을 새로 쓴 21편입니다"
        "(로봇청소기 2종은 비교 1편). 도입 3줄은 구매 욕구·문제 장면으로만 시작하고, 단점·주의는 링크 ① 뒤 중후반에 선택 기준으로 배치했어요. "
        "본문 1,300~1,380자·한 줄 12~22자, 미확인 가족·직장 설정과 타인 후기 인용은 0건입니다. "
        "각 편 `📄 초안 보기`에서 본문과 발행용 태그 10개, 본문 링크 삽입 위치 ①·②의 브랜드 커넥트 ID를 복사할 수 있습니다. "
        "공정위 문구는 본문에 넣지 않았으니 발행 시 최상단 스티커로 넣으세요."
    )

    json.dump(data, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("wrote", DATA)


if __name__ == "__main__":
    main()
