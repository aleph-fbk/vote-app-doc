"""Checks a built site: every local link, anchor, image and stylesheet file exists.

    python3 .github/check-links.py _site
"""
import html
import os
import re
import sys
from urllib.parse import unquote, urlsplit

root = sys.argv[1] if len(sys.argv) > 1 else "_site"
pages, styles, broken = {}, {}, []
for folder, _, names in os.walk(root):
    for name in names:
        path = os.path.join(folder, name)
        if name.endswith(".html"):
            pages[path] = open(path, encoding="utf-8").read()
        elif name.endswith(".css"):
            styles[path] = open(path, encoding="utf-8").read()
if not pages:
    sys.exit(f"no pages in {root}")
anchors = {path: set(re.findall(r'\bid="([^"]+)"', text)) for path, text in pages.items()}


def check(source, link):
    url = urlsplit(html.unescape(link))
    if url.scheme or url.netloc:
        return  # other websites are not checked
    target = source
    if url.path:
        base = root if url.path.startswith("/") else os.path.dirname(source)
        target = os.path.normpath(os.path.join(base, unquote(url.path).lstrip("/")))
    if os.path.isdir(target):
        target = os.path.join(target, "index.html")
    if not os.path.exists(target):
        broken.append(f"{os.path.relpath(source, root)}: {link} (no such file)")
    elif url.fragment and target in anchors and unquote(url.fragment) not in anchors[target]:
        broken.append(f"{os.path.relpath(source, root)}: {link} (no such anchor)")


for path, text in pages.items():
    for link in re.findall(r'<\w[^>]*?\s(?:href|src)="([^"]*)"', text):
        check(path, link)
for path, text in styles.items():
    for link in re.findall(r'url\(\s*["\']?([^"\')]+)', text):
        if not link.startswith(("data:", "#")):
            check(path, link)

print("\n".join(sorted(set(broken))) or f"{len(pages)} pages, no broken links")
sys.exit(bool(broken))
