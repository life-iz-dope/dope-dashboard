#!/usr/bin/env python3
"""실제 .md 초안 파일의 본문을 data.json에 넣어 대시보드 '초안 보기'로 바로 열리게 한다.

사용: python3 tools/sync-draft-bodies.py

- downloads/ 의 md 파일에서 제목안·본문을 뽑아 data.json 에 기록한다.
- 대상: drafts.naver / drafts.published / drafts.files 의 body / bodySource,
        sample.items (카드뉴스 변환 초안 3편)
- 파일이 없거나 구조가 바뀌어 뽑지 못하면 그 항목은 건드리지 않고 경고만 낸다.
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(os.path.dirname(BASE), "downloads")
DATA = os.path.join(BASE, "data.json")


def rd(name):
    path = os.path.join(DL, name)
    if not os.path.exists(path):
        warn("파일 없음: %s" % name)
        return None
    return open(path, encoding="utf-8").read()


def warn(msg):
    print("  ! " + msg)


def clean_titles(block):
    out = []
    for line in block.splitlines():
        line = line.strip()
        if not line:
            continue
        line = re.sub(r"^\d+\.\s*", "", line).strip()
        line = line.strip("`").strip()
        line = re.sub(r"\s*\(메인\)\s*$", "", line)
        out.append(line)
    return out


# ---------- 파일별 추출기 ----------

def nod_sample():
    """downloads/blog-sample-aiscene-nod-2026-12-02.md → 제목안 3개 + 본문"""
    src = rd("blog-sample-aiscene-nod-2026-12-02.md")
    if not src:
        return None
    tm = re.search(r"## 제목안 3개\n(.*?)\n---", src, re.S)
    bm = re.search(r"## 본문 \(그대로 붙여넣기용\)\n(.*?)\n---\n\n## 형식 체크", src, re.S)
    if not tm or not bm:
        warn("Nod 샘플 구조가 바뀌었습니다")
        return None
    return {"titles": clean_titles(tm.group(1)), "body": bm.group(1).strip()}


def insta_piece(seg):
    tm = re.search(r"## 제목안 3개\n(.*?)\n\n", seg, re.S)
    bm = re.search(r"## 본문\n(.*)$", seg, re.S)
    if not tm or not bm:
        return None
    return {"titles": clean_titles(tm.group(1)), "body": bm.group(1).strip().rstrip("-").strip()}


def insta_two():
    """downloads/insta-ai-blog-2026-12-02.md → 1편 / 2편"""
    src = rd("insta-ai-blog-2026-12-02.md")
    if not src:
        return None, None
    try:
        i1 = src.index("# 1편 본문")
        i2 = src.index("# 2편 본문")
    except ValueError:
        warn("인스타 변환 파일 구조가 바뀌었습니다")
        return None, None
    return insta_piece(src[i1:i2]), insta_piece(src[i2:])


def travel_sections():
    """downloads/travel-affiliate-drafts-4posts-2026-11-24.md → 1~4편 {title, body}"""
    src = rd("travel-affiliate-drafts-4posts-2026-11-24.md")
    if not src:
        return {}
    out = {}
    for part in re.split(r"\n## (?=\d편\.)", src)[1:]:
        head = part.split("\n", 1)[0]
        m = re.match(r"(\d)편\.", head)
        if not m:
            continue
        tm = re.search(r"### 제목\n(.*?)\n\n### 본문\n(.*?)(?=\n## |\Z)", part, re.S)
        if not tm:
            warn("%s 본문 구조를 못 찾았습니다" % head)
            continue
        out[int(m.group(1))] = {
            "title": tm.group(1).strip(),
            "body": tm.group(2).strip(),
        } 
    return out


def travel_full():
    return rd("travel-affiliate-drafts-4posts-2026-11-24.md")


def plain_after_title(name):
    """# 제목 한 줄 뒤 본문 전체 (블런지·홈페이지형처럼 파일 전체가 한 편인 초안)"""
    src = rd(name)
    if not src:
        return None
    lines = src.split("\n")
    if not lines[0].startswith("# "):
        return {"title": None, "body": src.strip()}
    return {"title": lines[0][2:].strip(), "body": "\n".join(lines[1:]).strip()}


def main():
    data = json.load(open(DATA, encoding="utf-8"))
    drafts = data.get("drafts", {})
    by_id = {}
    for group in ("naver", "published", "files"):
        for d in drafts.get(group, []):
            by_id[d["id"]] = d

    def attach(did, body, source, titles=None):
        if not body:
            warn("%s 본문 없음 — 건너뜀" % did)
            return
        d = by_id.get(did)
        if not d:
            warn("data.json에 %s 항목이 없습니다" % did)
            return
        d["body"] = body
        d["bodySource"] = source
        if titles:
            d["titles"] = titles
        print("  · %s ← %s (%d자)" % (did, source, len(body)))

    nod = nod_sample()
    p1, p2 = insta_two()
    sec = travel_sections()
    full_travel = travel_full()

    # 1) 발행·파일 초안
    blunge = plain_after_title("blunge-ai-poster-draft-2026-12-01.md")
    if blunge:
        attach("p01", blunge["body"], "downloads/blunge-ai-poster-draft-2026-12-01.md")
    home = plain_after_title("homepage-blog-draft-2026-11-24.md")
    if home:
        attach("f02", home["body"], "downloads/homepage-blog-draft-2026-11-24.md")
    if nod:
        attach("f01", nod["body"], "downloads/blog-sample-aiscene-nod-2026-12-02.md", nod["titles"])
    if full_travel:
        attach("f03", full_travel.strip(), "downloads/travel-affiliate-drafts-4posts-2026-11-24.md")

    # 2) 임시저장함에 올라간 여행 3편 (n04 푸꾸옥=1편, n03 괌=2편, n02 타이베이=3편)
    for did, no in (("n04", 1), ("n03", 2), ("n02", 3)):
        s = sec.get(no)
        if s:
            attach(did, s["body"], "downloads/travel-affiliate-drafts-4posts-2026-11-24.md")

    # 3) 카드뉴스 변환 샘플 3편
    items = []
    if nod:
        items.append({
            "id": "s01",
            "badge": "Nod 샘플",
            "title": nod["titles"][0],
            "titles": nod["titles"],
            "body": nod["body"],
            "source": "downloads/blog-sample-aiscene-nod-2026-12-02.md",
            "meta": "@aiscene.kr 12/01 · 오픈소스 AI 비서 Nod 카드 9장",
        })
    if p1:
        items.append({
            "id": "s02",
            "badge": "1편",
            "title": p1["titles"][0],
            "titles": p1["titles"],
            "body": p1["body"],
            "source": "downloads/insta-ai-blog-2026-12-02.md",
            "meta": "@joshproductletter 12/01 · AI 업무 도구 8개",
        })
    if p2:
        items.append({
            "id": "s03",
            "badge": "2편",
            "title": p2["titles"][0],
            "titles": p2["titles"],
            "body": p2["body"],
            "source": "downloads/insta-ai-blog-2026-12-02.md",
            "meta": "@vibe.trender 12/01 · 클로드에 PDF 넣지 마세요",
        })
    if items:
        data.setdefault("sample", {})["items"] = items

    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print("wrote", DATA)


if __name__ == "__main__":
    sys.exit(main())
