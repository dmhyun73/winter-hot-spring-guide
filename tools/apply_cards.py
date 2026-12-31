#!/usr/bin/env python3
"""한눈에 요약 카드(img/card-*.png)를 상세 12곳 + winter-foot-care.html + index.html에 반영한다.

바꾸는 것(페이지마다):
  1) <head>의 og:url 다음에 og:image / og:image:type / og:image:width / og:image:height /
     og:image:alt / twitter:card 추가
  2) hero 안 <p class="lead"> 바로 뒤에 <img class="page-card" ...> 1개
  3) JSON-LD: Article(상세)에 "image" 배열, CollectionPage(index)에 "image" + "primaryImageOfPage"
  4) style.css에 .page-card 스타일 1회 추가

여러 번 돌려도 안전(이미 있으면 건너뜀). 실행: python3 tools/apply_cards.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_cards as mc  # noqa: E402

ROOT = mc.ROOT
BASE = f"{mc.SITE_URL}/img/"


def img_url(slug: str) -> str:
    return f"{BASE}card-{slug}.png"


def patch_head(s: str, slug: str, alt: str) -> str:
    if 'property="og:image"' in s:
        return s
    block = (
        f'<meta property="og:image" content="{img_url(slug)}">\n'
        f'<meta property="og:image:type" content="image/png">\n'
        f'<meta property="og:image:width" content="1200">\n'
        f'<meta property="og:image:height" content="630">\n'
        f'<meta property="og:image:alt" content="{html.escape(alt, quote=True)}">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n'
    )
    m = re.search(r'(<meta property="og:url"[^>]*>\n)', s)
    if not m:
        raise SystemExit("og:url anchor not found")
    return s[:m.end()] + block + s[m.end():]


def patch_hero_img(s: str, slug: str, alt: str) -> str:
    if 'class="page-card"' in s:
        return s
    tag = (
        f'\n    <img class="page-card" src="img/card-{slug}.png" width="1200" height="630" '
        f'alt="{html.escape(alt, quote=True)}" loading="eager" decoding="async">'
    )
    # hero 섹션 안의 lead 문단 바로 뒤
    m = re.search(r'<section class="hero">.*?(<p class="lead">.*?</p>)', s, re.S)
    if not m:
        raise SystemExit("hero lead anchor not found")
    pos = m.end(1)
    return s[:pos] + tag + s[pos:]


def patch_ld_article(s: str, slug: str) -> str:
    if f'"image": [\n        "{img_url(slug)}"' in s:
        return s
    m = re.search(r'\n(\s*)"articleSection": "[^"]+",\n', s)
    if not m:
        raise SystemExit("articleSection anchor not found")
    ind = m.group(1)
    ins = (
        f'{ind}"image": [\n{ind}  "{img_url(slug)}"\n{ind}],\n'
    )
    return s[:m.end()] + ins + s[m.end():]


def patch_ld_collection(s: str, slug: str) -> str:
    if '"primaryImageOfPage"' in s:
        return s
    start = s.find('"@type": "CollectionPage"')
    if start < 0:
        raise SystemExit("CollectionPage not found")
    m = re.search(r'\n(\s*)"inLanguage": "ko-KR",\n', s[start:])
    if not m:
        raise SystemExit("CollectionPage inLanguage anchor not found")
    ind = m.group(1)
    u = img_url(slug)
    ins = (
        f'{ind}"image": [\n{ind}  "{u}"\n{ind}],\n'
        f'{ind}"primaryImageOfPage": {{\n'
        f'{ind}  "@type": "ImageObject",\n'
        f'{ind}  "url": "{u}",\n'
        f'{ind}  "width": 1200,\n'
        f'{ind}  "height": 630\n'
        f'{ind}}},\n'
    )
    pos = start + m.end()
    return s[:pos] + ins + s[pos:]


CSS_ANCHOR = "/* 본문 컨테이너 */"
CSS_BLOCK = """/* 한눈에 요약 카드 이미지(og:image 겸용) */
.page-card {
  display: block;
  width: 100%;
  max-width: 100%;
  height: auto;
  margin: 18px 0 0;
  border-radius: var(--radius);
  border: 1px solid var(--line);
  background: var(--surface);
  box-shadow: 0 12px 30px rgba(0, 0, 0, .18);
}
@media (min-width: 900px) {
  .hero .page-card { max-width: 900px; }
}

"""


def patch_css() -> bool:
    p = ROOT / "style.css"
    s = p.read_text(encoding="utf-8")
    if ".page-card" in s:
        return False
    if CSS_ANCHOR not in s:
        raise SystemExit("style.css anchor not found")
    p.write_text(s.replace(CSS_ANCHOR, CSS_BLOCK + CSS_ANCHOR, 1), encoding="utf-8")
    return True


def validate_ld(s: str, name: str) -> None:
    for i, m in enumerate(re.finditer(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)):
        json.loads(m.group(1))
    return None


def main() -> None:
    for c in mc.ALL_CARDS:
        p = ROOT / c["url"]
        s = p.read_text(encoding="utf-8")
        slug, alt = c["slug"], c["alt"]
        s = patch_head(s, slug, alt)
        s = patch_hero_img(s, slug, alt)
        if c["url"] == "index.html":
            s = patch_ld_collection(s, slug)
        else:
            s = patch_ld_article(s, slug)
        validate_ld(s, c["url"])
        p.write_text(s, encoding="utf-8")
        print("patched", c["url"])
    print("css added" if patch_css() else "css already present")


if __name__ == "__main__":
    main()
