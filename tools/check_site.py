#!/usr/bin/env python3
"""サイト全体の食い違いとリンク切れを見る（2026-12-23）。

  python3 tools/check_site.py      # 違いがあれば一覧を出して終了コード 1

push がそのまま公開になるので、push の前に必ず動かす。
"""
import glob
import hashlib
import html
import json
import os
import re
import sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SITE = "https://keepy.jp"
COPYRIGHT = "© 2026 Keepy"
TOKEN = "5c902b89275e499ea16642116c59d530"
STORE = {"keepy/": "https://apps.apple.com/jp/app/id6786194974", "": "https://apps.apple.com/jp/app/id6786194974"}
BADGE = "/img/badge-app-store-en-black.svg"
BADGE_MD5 = "2928664fe1fc6aca88583a6f606d60ba"
CREDIT = "Apple Inc. のサービスマークです"
MAIL = "info@keepy.jp"
PERSON = "森田 健太朗"
NOINDEX = ["404.html"]   # 検索に出さないページ
# 2026-12-22 までの、いちばん上にあったページ。転送のページとして残す（期限なし）
MOVED = """family-file family-lost family-phone family features guide manual-backup manual-cancel manual-checkin
manual-device-change manual-family-mode manual-foreign-currency manual-notifications manual-payment-method
manual-premium manual-price-change manual-recovery-code manual-report manual-widget manual privacy security
start support tokushoho""".split()

errors = []


def ng(page, text):
    errors.append(f"{page}: {text}")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


pages = sorted(p for p in glob.glob("**/*.html", recursive=True) if not p.startswith("docs/"))
text = {p: read(p) for p in pages}
is_redirect = {p: 'http-equiv="refresh"' in text[p] for p in pages}


def url_of(page):
    return SITE + "/" + (page[: -len("index.html")] if page.endswith("index.html") else page)


def resolve(page, ref):
    """ページの中の参照を、リポジトリの中のファイルと # の印に直す。外のアドレスは None"""
    ref = html.unescape(ref)
    if ref.startswith(SITE):
        ref = ref[len(SITE):] or "/"
    if re.match(r"[a-z]+:", ref) or ref.startswith("//"):
        return None
    path, _, frag = ref.partition("#")
    path = path.split("?")[0]
    if not path:
        target = page
    elif path.startswith("/"):
        target = path[1:]
    else:
        target = os.path.normpath(os.path.join(os.path.dirname(page), path)) + ("/" if path.endswith("/") else "")
    if target in ("", ".") or target.endswith("/"):
        target += "index.html"
    return target.lstrip("./") if target.startswith("./") else target, frag


for page in pages:
    s = text[page]
    body = re.sub(r"<!--.*?-->|<script.*?</script>|<style.*?</style>", "", s, flags=re.S)

    # 1. 行き先のファイルと # の印
    refs = re.findall(r'<(?:a|link|script|img)\b[^>]*?\b(?:href|src)="([^"]+)"', s)
    for ss in re.findall(r'srcset="([^"]+)"', s):
        refs += [x.split()[0] for x in ss.split(",")]
    refs += re.findall(r'property="og:image" content="([^"]+)"', s)
    refs += re.findall(r'http-equiv="refresh" content="0; url=([^"]+)"', s)
    for ref in refs:
        got = resolve(page, ref)
        if got is None:
            continue
        target, frag = got
        if not os.path.exists(target):
            ng(page, f"行き先が無い {ref}")
        elif frag and target.endswith(".html") and not re.search(rf'\bid="{re.escape(frag)}"', text[target]):
            ng(page, f"行き先に印が無い {ref}")
        elif target.endswith(".html") and is_redirect.get(target) and not is_redirect[page]:
            ng(page, f"転送のページを指している {ref}")

    if is_redirect[page]:
        continue

    # 2. 全ページで同じはずのもの
    if body.count(COPYRIGHT) != 1 or "All rights reserved" in body:
        ng(page, "著作権表示が違う")
    if s.count(TOKEN) != 1:
        ng(page, "計測の札が 1 つでない")
    if page != "404.html":
        for name, want in (("canonical", f'<link rel="canonical" href="{url_of(page)}">'),
                           ("og:url", f'property="og:url" content="{url_of(page)}"'),
                           ("og:site_name", 'property="og:site_name" content="Keepy"')):
            if want not in s:
                ng(page, f"{name} が違う（{url_of(page)}）")
    elif re.search(r'(?:href|src)="(?!/|https:|mailto:)', s):
        ng(page, "404 の参照が / から始まっていない（深いアドレスで崩れる）")

    # 3. App Store へのリンクは公式のバッジ。報道向けの資料の表のアドレスだけが例外（2026-12-23 決定）
    for tag, inner in re.findall(r'(<a\b[^>]*href="https://apps\.apple\.com[^"]*"[^>]*>)(.*?)</a>', s, re.S):
        if 'class="store-badge"' not in tag or BADGE not in inner:
            if not (page.endswith("press.html") and inner.startswith("https://")):
                ng(page, "App Store へのリンクが公式のバッジでない")
        if not page.startswith("keepy/") and page != "index.html":
            continue
        if STORE["keepy/"] not in tag:
            ng(page, "App Store のアドレスが違う")
    for block in re.findall(r'<div class="[^"]*\brise\b[^"]*"[^>]*>(?:(?!</div>).)*store-badge', s, re.S):
        ng(page, "バッジが動きの囲み（.rise）の中にある")

    # 4. 宛先
    own = page.startswith("keepy/") or "/" not in page
    for mail in set(re.findall(r"[\w.+-]+@[\w.-]+\.\w+", body)):
        if own and page != "about.html" and mail != MAIL:
            ng(page, f"宛先が違う {mail}")
        if not own and mail == MAIL:
            ng(page, f"Keepy の宛先がある {mail}")
    if own:
        for name in re.findall(r"森田[^（）/<「」。、]*", re.sub("<[^>]+>", "", body)):
            if name.replace(" ", "") != PERSON.replace(" ", ""):
                ng(page, f"氏名が違う {name.strip()}")

    # 5. Keepy のページのメニュー
    if page.startswith("keepy/"):
        if body.count(">アプリ紹介</a>") != 3 or ">トップ</a>" in body:
            ng(page, "メニューの「アプリ紹介」が 3 つでない")
        if body.count('<a href="/">トップページ</a>') != 1:
            ng(page, "フッターの「トップページ」が 1 つでない")
        if "Logos provided by Logo.dev" not in body:
            ng(page, "Logo.dev の表示が無い")

# 6. 転送のページ
for name in MOVED:
    page = name + ".html"
    want = f"/keepy/{page}"
    s = text.get(page, "")
    script = "".join(re.findall(r"<script>(.*?)</script>", s, re.S))
    if name == "manual":
        parts = sorted(p[len("keepy/manual-"):-5] for p in glob.glob("keepy/manual-*.html"))
        listed = re.search(r"ids=(\[.*?\])", script)
        if not listed or sorted(json.loads(listed[1])) != parts:
            ng(page, "節の印の一覧が、keepy/manual-*.html と合わない")
        if '"/keepy/manual-"+h+".html"' not in script or f'"{want}"+location.hash' not in script:
            ng(page, "転送の script の行き先が違う")
    elif script != f'location.replace("{want}"+location.hash);':
        ng(page, "転送の script の行き先が違う")
    if '<meta name="referrer" content="no-referrer">' not in s.split("<script>")[0]:
        ng(page, "来た元を渡さない指定が無い（訪問に数えられなくなる）")
    if f'<a href="{want}">' not in s:
        ng(page, "転送のページのリンクが違う")
    if f'content="0; url={want}"' not in s or f'rel="canonical" href="{SITE}{want}"' not in s:
        ng(page, "転送のページが無い・行き先が違う")

# 7. トップの構造化データと、Apple のクレジット
top = text["index.html"]
data = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', top, re.S)]
if [d["@type"] for d in data] != ["WebSite", "Organization"]:
    ng("index.html", "構造化データの種類が違う")
for d in data:
    if d["name"] != "Keepy" or d["alternateName"] != ["Keepy (Japan)", "keepy.jp"] or d["url"] != SITE + "/":
        ng("index.html", "構造化データの名前・アドレスが違う")
credit = [p for p in pages if CREDIT in re.sub("<[^>]+>", "", text[p])]
if credit != ["index.html"]:
    ng("-", f"Apple のクレジットは、トップに 1 回だけ置く（いま {credit}）")
if hashlib.md5(open(BADGE[1:], "rb").read()).hexdigest() != BADGE_MD5:
    ng(BADGE, "バッジの絵が、Apple の配った物と違う")

# 8. 検索：noindex と sitemap.xml
live = [p for p in pages if not is_redirect[p]]
for p in live:
    if ("noindex" in text[p]) != (p in NOINDEX):
        ng(p, "noindex の有無が違う")
sitemap = re.findall(r"<loc>(.*?)</loc>", read("sitemap.xml"))
want = sorted(url_of(p) for p in live if p not in NOINDEX)
for u in sorted(set(want) ^ set(sitemap)):
    ng("sitemap.xml", ("足りない " if u in want else "余分 ") + u)
if len(sitemap) != len(set(sitemap)):
    ng("sitemap.xml", "同じアドレスが 2 回ある")

# 9. 公開してはいけないもの：iCloud などが作った写し（「○○ 2.png」）と、公開前のアプリの名前
#    名前は .private_words（1 行に 1 つ・git に入れない）に書く。無ければ、無いと知らせる
for folder, dirs, files in os.walk("."):
    dirs[:] = [d for d in dirs if d not in (".git", "docs", ".claude", "__pycache__")]
    for f in files:
        path = os.path.join(folder, f)[2:]
        if re.search(r" \d+\.\w+$", f):
            ng(path, "写しのファイル")
        if os.path.exists(".private_words") and f != ".private_words" and f.endswith((".html", ".css", ".js", ".py", ".md", ".xml", ".txt", ".sh")):
            for w in filter(None, map(str.strip, read(".private_words").splitlines())):
                if w.lower() in read(path).lower():
                    ng(path, "公開前のアプリの名前がある")
if not os.path.exists(".private_words"):
    print("注意: .private_words が無いので、公開前のアプリの名前は見ていない")

# 10. 事業者のページと Keepy のページで、同じはずの色
keepy, site = read("keepy/keepy.css"), read("site.css")
for name in ("cream", "cream-deep", "ink", "ink-soft", "muted", "indigo"):
    a, b = (re.search(rf"--{name}:\s*(#\w+)", c) for c in (keepy, site))
    if not a or not b or a[1].lower() != b[1].lower():
        ng("site.css", f"--{name} が keepy/keepy.css と違う")

for e in errors:
    print("NG", e)
print(f"{len(pages)} ページ（うち転送 {sum(is_redirect.values())}）・NG {len(errors)}")
sys.exit(1 if errors else 0)
