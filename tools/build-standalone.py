#!/usr/bin/env python3
"""dope-dashboard/index.html + data.json -> 단일 파일 HTML (오프라인/파일첨부용)

사용: python3 tools/build-standalone.py ../downloads/dope-dashboard-standalone-YYYY-MM-DD.html
"""
import base64
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def data_uri(path):
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode("ascii")


def main(out_path):
    html = open(os.path.join(BASE, "index.html"), encoding="utf-8").read()
    data = json.load(open(os.path.join(BASE, "data.json"), encoding="utf-8"))

    html = html.replace(
        'href="apple-touch-icon.png"', 'href="%s"' % data_uri(os.path.join(BASE, "apple-touch-icon.png"))
    )
    html = html.replace(
        'href="favicon-32.png"', 'href="%s"' % data_uri(os.path.join(BASE, "favicon-32.png"))
    )
    html = html.replace(
        'src="dororong-work-avatar.png"',
        'src="%s"' % data_uri(os.path.join(BASE, "dororong-work-avatar.png")),
    )
    html = html.replace('<link rel="manifest" href="manifest.webmanifest" />\n', "")

    marker = "<script>\n(function(){"
    if marker not in html:
        raise SystemExit("main script marker not found")
    payload = "<script>window.__DASH_DATA__=%s</script>\n" % json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    html = html.replace(marker, payload + marker, 1)

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out_path, len(html), "chars")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: build-standalone.py <output.html>")
    main(sys.argv[1])
