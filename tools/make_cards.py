#!/usr/bin/env python3
"""전국 겨울 온천 가이드 — 한눈에 요약 카드 이미지(1200x630, og:image) 생성 스크립트.

- 사이트 팔레트(style.css :root)와 같은 색을 쓴다.
- 카드의 모든 숫자·문구는 해당 HTML 페이지 본문에 이미 있는 값만 옮긴다(새 값 창작 금지).
- 실행: python3 tools/make_cards.py   → img/card-*.png 13장 생성

카드 데이터(CARDS)는 tools/apply_cards.py가 HTML의 og:image:alt·img alt에도 그대로 쓴다.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "img"
FONT_PATH = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"

SITE_URL = "https://dmhyun73.github.io/winter-hot-spring-guide"
BASE_DATE = "2026-12-31"
LABEL = "전국 겨울 온천 가이드"
FOOTER = f"공식 출처 기준 · {BASE_DATE} 확인 · dmhyun73.github.io/winter-hot-spring-guide"

# 사이트 팔레트(style.css)
C_BG = "#f4f7fa"
C_SURFACE = "#ffffff"
C_INK = "#16232e"
C_MUTED = "#5a6b78"
C_LINE = "#dce5ec"
C_BRAND = "#0f5e6c"
C_BRAND_DARK = "#0a424c"
C_BRAND_SOFT = "#e3f1f3"
C_WARM = "#b4531b"
C_WARM_SOFT = "#fdf0e4"
C_OK = "#1c6b45"

W, H = 1200, 630
S = 2  # 슈퍼샘플링 배율(둥근 모서리·글자 안티앨리어싱)


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------------------
# 카드 데이터 (전부 각 HTML 본문에 있는 값)
# cells: (라벨, 값) 4칸. 값의 "\n"은 줄바꿈 자리.
# ---------------------------------------------------------------------------
CARDS: list[dict] = [
    dict(
        slug="muju-deogyusan",
        url="muju-deogyusan.html",
        eyebrow="전북 · 무주 · 2026~2027 겨울 시즌",
        title="무주 덕유산 리조트 세솔동 노천탕",
        headline="대인 19,000원 · 매일 09:00~21:00",
        cells=[
            ("요금", "대인 19,000원 · 소인 15,000원"),
            ("운영시간", "매일 09:00~21:00\n입장 마감 20:00 · 야외탕 마감 20:30"),
            ("주차", "리조트 주차장 무료(관광정보)\n성수기 만차 가능 · 일찍 도착 권장"),
            ("교통", "무료 셔틀버스(P1↔리조트)\n시외버스 무주공용버스터미널"),
        ],
        alt="무주 덕유산 리조트 세솔동 야외노천탕 요약 카드. 대인 19,000원·소인 15,000원, 매일 09:00~21:00, 리조트 주차장 무료, 무료 셔틀버스·시외버스 안내(기준일 2026-12-31).",
    ),
    dict(
        slug="gurye-jirisan",
        url="gurye-jirisan.html",
        eyebrow="전남 · 구례 · 2026~2027 겨울 시즌",
        title="구례 더케이 지리산가족호텔 온천사우나",
        headline="대인 17,000원 · 06:00~21:00",
        cells=[
            ("요금", "대인 17,000원 · 소인 확인 필요\n투숙객·지역민·경로 등 12,000원"),
            ("운영시간", "06:00~21:00\n입장 마감 20:30"),
            ("주차", "호텔 주차장 동시 100대\n주차요금 확인 필요"),
            ("정기 휴무", "매월 셋째 주 월요일\n(공식 안내)"),
        ],
        alt="구례 더케이 지리산가족호텔 온천사우나 요약 카드. 대인 17,000원, 06:00~21:00(입장 마감 20:30), 호텔 주차장 동시 100대, 매월 셋째 주 월요일 휴무(기준일 2026-12-31).",
    ),
    dict(
        slug="hwasun-hotspring",
        url="hwasun-hotspring.html",
        eyebrow="전남 · 화순 · 2026~2027 겨울 시즌",
        title="화순 썬웨이 도곡온천 & 워터파크",
        headline="대인 9,000원 · 06:00~18:00",
        cells=[
            ("요금", "대인 9,000원 · 소인 7,000원\n유아(24개월~7세) 6,000원"),
            ("운영시간", "06:00~18:00 (한국관광공사 안내)\n5월 후기 06:00~17:00 → 확인 필요"),
            ("주차", "무료(공식 소개·한국관광공사 안내)"),
            ("겨울 워터파크", "2026-12-25~2027-03-01 게시\n운영 여부 확인 필요"),
        ],
        alt="화순 썬웨이 도곡온천 요약 카드. 대인 9,000원·소인 7,000원, 06:00~18:00(한국관광공사 안내), 무료 주차, 겨울 워터파크 2026-12-25~2027-03-01 게시·운영 확인 필요(기준일 2026-12-31).",
    ),
    dict(
        slug="yangyang-osaek",
        url="yangyang-osaek.html",
        eyebrow="강원 · 양양 · 2026~2027 겨울 시즌",
        title="양양 오색그린야드호텔 오색탄산온천",
        headline="대인 18,000원 · 일~목 06:00~22:00",
        cells=[
            ("요금", "대인 18,000원 · 소인 13,000원\n미취학(4~7세) 10,000원"),
            ("운영시간", "일~목 06:00~22:00\n금·토·연휴 06:00~23:00"),
            ("주차", "온천 이용객 5시간 무료\n본관 30분당 3,000원 · 별관 500원"),
            ("정기 휴무", "암반파동욕장(테마방) 매주 화요일\n정기점검 · 복합온천 운영은 확인 필요"),
        ],
        alt="양양 오색그린야드호텔 오색탄산온천 요약 카드. 대인 18,000원·소인 13,000원, 일~목 06:00~22:00·금·토·연휴 06:00~23:00, 온천 이용객 5시간 무료 주차, 매주 화요일은 암반파동욕장 정기점검(기준일 2026-12-31).",
    ),
    dict(
        slug="sokcho-cheoksan",
        url="sokcho-cheoksan.html",
        eyebrow="강원 · 속초 · 2026~2027 겨울 시즌",
        title="속초 척산온천휴양촌",
        headline="대인 11,000원 · 05:30~20:00",
        cells=[
            ("요금", "대인 11,000원 · 소인(1~6세) 7,000원\n인상요금 12,000/8,000원 병기"),
            ("운영시간", "05:30~20:00 · 노천탕 19:00까지"),
            ("주차", "무료(관광 안내 기준)"),
            ("찜질방", "10:00~19:00\n사우나+찜질방 대인 20,000원"),
        ],
        alt="속초 척산온천휴양촌 요약 카드. 대인 11,000원·소인 7,000원(인상요금 병기), 05:30~20:00·노천탕 19:00까지, 무료 주차, 찜질방 10:00~19:00(기준일 2026-12-31).",
    ),
    dict(
        slug="uljin-deokgu",
        url="uljin-deokgu.html",
        eyebrow="경북 · 울진 · 2026~2027 겨울 시즌",
        title="울진 덕구온천",
        headline="대인 11,000원 · 06:00~22:00",
        cells=[
            ("요금", "대온천장 대인 11,000원 · 소인 8,000원\n숙박객 6,500원 · 울진군민 7,000원"),
            ("운영시간", "대온천장 06:00~22:00\n스파월드 10:00~19:00(주말·휴일 20:00)"),
            ("주차", "무료 · 2,200면"),
            ("스파월드 성수기", "대인 38,000원 · 소인 30,000원\n(12월 중순~3월 초)"),
        ],
        alt="울진 덕구온천 요약 카드. 대온천장 대인 11,000원·소인 8,000원, 06:00~22:00, 무료 주차 2,200면, 스파월드 성수기 대인 38,000원(기준일 2026-12-31).",
    ),
    dict(
        slug="yeongju-punggi",
        url="yeongju-punggi.html",
        eyebrow="경북 · 영주 · 2026~2027 겨울 시즌",
        title="영주 소백산풍기온천리조트",
        headline="대인 10,000원 · 06:00~20:00",
        cells=[
            ("요금", "대인 10,000원 · 미취학 5,000원\n투숙객 5,000원 · 24개월 미만 무료"),
            ("운영시간", "06:00~20:00 · 매표 마감 19:00"),
            ("주차", "무료 상시 주차장"),
            ("연중무휴", "겨울 노천탕 결빙 시 운영 변동\n출발 전 054-604-1700 확인 필요"),
        ],
        alt="영주 소백산풍기온천리조트 요약 카드. 대인 10,000원, 06:00~20:00, 무료 주차, 겨울 노천탕 결빙 시 운영 변동 확인 필요(기준일 2026-12-31).",
    ),
    dict(
        slug="chungju-suanbo",
        url="chungju-suanbo.html",
        eyebrow="충북 · 충주 · 2026~2027 겨울 시즌",
        title="충주 수안보온천",
        headline="상록호텔 대인 12,000원 · 06:00~20:00",
        cells=[
            ("요금", "상록호텔 대인 12,000원\n어린이(37개월~미취학) 6,000원"),
            ("운영시간", "상록호텔 06:00~20:00\n입장 마감 19:00 · 연중무휴"),
            ("주차", "온천리 공영주차장 무료"),
            ("무료 족욕길", "12:00~17:00 · 월·화요일 휴무\n2월은 월요일 휴무"),
        ],
        alt="충주 수안보온천 요약 카드. 수안보상록호텔 사우나 대인 12,000원, 06:00~20:00(입장 마감 19:00), 온천리 공영주차장 무료, 무료 족욕길 12:00~17:00·월·화요일 휴무(기준일 2026-12-31).",
    ),
    dict(
        slug="asan-spadogo",
        url="asan-spadogo.html",
        eyebrow="충남 · 아산 · 2026~2027 겨울 시즌",
        title="아산 파라다이스 스파 도고",
        headline="온천대욕장 13,000원 · 주중 08:00~20:00",
        cells=[
            ("요금", "온천대욕장 13,000원\n스파 주중 51,000원·주말 59,000원"),
            ("운영시간", "온천대욕장 주중 08:00~20:00\n주말 08:00~21:00"),
            ("주차", "무료(이용 고객 전원, 공식 FAQ)"),
            ("선셋·나이트권", "선셋 34,000원(15:00~)\n나이트 25,000원(17:00~)"),
        ],
        alt="아산 파라다이스 스파 도고 요약 카드. 온천대욕장 13,000원, 스파 주중 51,000원·주말 59,000원, 온천대욕장 주중 08:00~20:00·주말 08:00~21:00, 무료 주차(기준일 2026-12-31).",
    ),
    dict(
        slug="yesan-deoksan",
        url="yesan-deoksan.html",
        eyebrow="충남 · 예산 · 2026~2027 겨울 시즌",
        title="예산 덕산온천 스플라스 리솜",
        headline="온천사우나 15,000원 · 07:00~19:00",
        cells=[
            ("요금", "온천사우나 대인 15,000원\n소인(초등학생) 10,000원"),
            ("운영시간", "온천사우나 07:00~19:00\n입장 마감 18:00"),
            ("주차", "무료(이용객·투숙객)\n주말·성수기 조기 만차 가능"),
            ("스파&워터파크", "종일 대인 55,000원\n오전 27,500원 · 오후 33,000원"),
        ],
        alt="예산 덕산온천 스플라스 리솜 요약 카드. 온천사우나 대인 15,000원·소인 10,000원, 07:00~19:00, 무료 주차, 스파&워터파크 종일 대인 55,000원(기준일 2026-12-31).",
    ),
    dict(
        slug="busan-heosimcheong",
        url="busan-heosimcheong.html",
        eyebrow="부산 · 동래 · 2026~2027 겨울 시즌",
        title="부산 허심청",
        headline="주중 15,000원 · 주말 18,000원 · 05:30~22:00",
        cells=[
            ("요금", "주중 15,000원 · 주말·공휴일 18,000원\n소인(12개월~미취학) 7,000원"),
            ("운영시간", "온천 05:30~22:00 (입장 마감 21:30)"),
            ("주차", "업장 등록 시 무료\n온천 4시간 · 찜질방 6시간"),
            ("교통", "도시철도 1호선 온천장역\n도보 약 5분"),
        ],
        alt="부산 허심청 요약 카드. 주중 15,000원·주말 18,000원, 05:30~22:00(입장 마감 21:30), 업장 등록 시 무료 주차, 도시철도 1호선 온천장역 도보 약 5분(기준일 2026-12-31).",
    ),
    dict(
        slug="jeju-sanbangsan",
        url="jeju-sanbangsan.html",
        eyebrow="제주 · 서귀포 · 2026~2027 겨울 시즌",
        title="제주 산방산탄산온천",
        headline="대인 14,000원 · 실내온천 06:00~23:00",
        cells=[
            ("요금", "실내온천 대인 14,000원·소인 7,000원\n야외 노천탕 +5,000원 · 찜질방 +2,000원"),
            ("운영시간", "실내 06:00~23:00 · 야외 10:00~22:00\n찜질방 06:00~22:00"),
            ("주차", "가능(한국관광공사 안내)\n주차요금 확인 필요"),
            ("야외 노천탕 복장", "남녀 혼탕 → 수영복 필수\n수영복 대여 2,000원"),
        ],
        alt="제주 산방산탄산온천 요약 카드. 실내온천 대인 14,000원·소인 7,000원, 06:00~23:00, 야외 노천탕 +5,000원, 주차 가능(기준일 2026-12-31).",
    ),
    dict(
        slug="winter-foot-care",
        url="winter-foot-care.html",
        eyebrow="실전 가이드 · 겨울 온천·산행 후",
        title="겨울 온천·눈꽃 산행 후 발 관리 가이드",
        headline="젖지 않게 · 차갑지 않게 · 조이지 않게",
        cells=[
            ("발 씻고 말리기", "발가락 사이까지 닦아 말리기\n물기 남은 발에 양말 신지 않기"),
            ("탕 이용", "뜨거운 탕은 5~10분씩 나눠서\n냉탕은 1분 이내"),
            ("스트레칭 5분", "종아리·발바닥 20초씩 늘리기\n발목 돌리기로 마무리"),
            ("인솔·실내화", "낡은 인솔은 쿠션 인솔로 교체\n발등 조이지 않는 쿠션 실내화"),
        ],
        alt="겨울 온천·눈꽃 산행 후 발 관리 가이드 요약 카드. 젖지 않게·차갑지 않게·조이지 않게 — 발가락 사이까지 닦아 말리기, 뜨거운 탕은 5~10분씩 나눠서, 종아리·발바닥 스트레칭 5분, 낡은 인솔은 쿠션 인솔로 교체(기준일 2026-12-31).",
    ),
]

INDEX_CARD = dict(
    slug="index",
    url="index.html",
    eyebrow="2026~2027 겨울 시즌 · 전국 12곳 · 8개 지역",
    title="전국 겨울 온천 12곳 한눈에 비교",
    # index.html table-conclusion 문장 그대로
    conclusion="2026-12-31 기준 12곳 모두 성인 기본 입욕료가 9,000원(화순 썬웨이)~19,000원(무주 덕유산 리조트) 사이이고, 2만 원을 넘는 요금은 아산 파라다이스 스파 도고(스파 51,000~59,000원), 예산 스플라스 리솜(스파 종일 55,000원), 울진 덕구온천 스파월드(성수기 38,000원)의 스파·물놀이 시설뿐입니다.",
    cells=[
        ("비교한 온천", "전국 12곳 · 8개 지역"),
        ("성인 입욕료 범위", "9,000~19,000원"),
        ("2만 원 초과 요금", "스파·물놀이 3곳"),
        ("기준일", "2026-12-31 확인"),
    ],
    alt="전국 겨울 온천 12곳 한눈에 비교 카드. 성인 기본 입욕료 9,000~19,000원, 2만 원을 넘는 요금은 스파·물놀이 3곳(기준일 2026-12-31).",
)

ALL_CARDS = CARDS + [INDEX_CARD]
ALT_BY_URL = {c["url"]: c["alt"] for c in ALL_CARDS}
SLUG_BY_URL = {c["url"]: c["slug"] for c in ALL_CARDS}


# ---------------------------------------------------------------------------
# 렌더 도구
# ---------------------------------------------------------------------------
_font_cache: dict[int, ImageFont.FreeTypeFont] = {}


def font(px: float) -> ImageFont.FreeTypeFont:
    """px: 1x 논리 크기. 슈퍼샘플링 배율을 곱해 캐시."""
    key = int(round(px * S))
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONT_PATH, key)
    return _font_cache[key]


def text_w(txt: str, px: float, stroke: int = 0) -> float:
    f = font(px)
    return f.getlength(txt) / S + stroke


def fit_size(lines: list[str], max_w: float, start: float, minimum: float, stroke_ratio: float = 0.022) -> float:
    size = start
    while size >= minimum:
        sw = max(0, int(round(size * stroke_ratio * S / 2)))
        if all(text_w(l, size, sw) <= max_w for l in lines):
            return size
        size -= 1
    return minimum


def draw_bold(draw: ImageDraw.ImageDraw, xy: tuple[float, float], txt: str, px: float, fill, stroke_px: float = 0.0, anchor: str = "la"):
    """Noto Sans CJK Regular에 stroke를 겹쳐 굵기를 표현한다."""
    x, y = xy[0] * S, xy[1] * S
    f = font(px)
    sw = int(round(stroke_px * S))
    if sw > 0:
        draw.text((x, y), txt, font=f, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=fill)
    else:
        draw.text((x, y), txt, font=f, fill=fill, anchor=anchor)


def draw_text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], txt: str, px: float, fill, anchor: str = "la"):
    draw.text((xy[0] * S, xy[1] * S), txt, font=font(px), fill=fill, anchor=anchor)


def make_header(width: int, height: int) -> Image.Image:
    """hero와 같은 톤: 160deg 청록 그라디언트 + 우상단 웜 글로우."""
    w2, h2 = width * S, height * S
    hx = np.linspace(0, 1, w2, dtype=np.float32)[None, :]
    hy = np.linspace(0, 1, h2, dtype=np.float32)[:, None]
    t = np.clip(0.82 * hx + 0.18 * hy, 0, 1)
    stops = [(0.0, hex_rgb("#0d4a55")), (0.55, hex_rgb("#0f5e6c")), (1.0, hex_rgb("#14717d"))]
    arr = np.zeros((h2, w2, 3), dtype=np.float32)
    for i in range(3):
        arr[..., i] = np.interp(t, [s[0] for s in stops], [s[1][i] for s in stops])
    # 우상단 웜 글로우 (radial-gradient(1200px 300px at 85% -20%, rgba(255,168,92,.38)))
    dx = (hx - 0.85) * w2 / (w2 * 0.62)
    dy = (hy + 0.20) * h2 / (w2 * 0.62)
    d = np.sqrt(dx * dx + dy * dy)
    a = np.clip(1 - d, 0, 1) ** 1.0 * 0.38
    warm = np.array(hex_rgb("#ffa85c"), dtype=np.float32)
    arr = arr * (1 - a[..., None]) + warm * a[..., None]
    arr += np.array([10, 12, 14], dtype=np.float32) * (hy[..., None] * 0.35)  # 아래로 살짝 밝게
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    return img.resize((width, height), Image.LANCZOS) if False else img


def rrect(draw: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = [v * S for v in box]
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius * S, fill=fill, outline=outline, width=max(1, int(round(width * S))))


def wrap_text(txt: str, px: float, max_w: float) -> list[str]:
    """공백 기준 줄바꿈. 한 토큰이 너무 길면 글자 단위로 자른다."""
    tokens = txt.split(" ")
    lines: list[str] = []
    cur = ""
    for tk in tokens:
        cand = tk if not cur else cur + " " + tk
        if text_w(cand, px) <= max_w:
            cur = cand
            continue
        if cur:
            lines.append(cur)
            cur = ""
        # 토큰 자체가 너무 넓으면 글자 단위로 분해
        while text_w(tk, px) > max_w:
            k = len(tk)
            while k > 1 and text_w(tk[:k], px) > max_w:
                k -= 1
            lines.append(tk[:k])
            tk = tk[k:]
        cur = tk
    if cur:
        lines.append(cur)
    return lines


def render_spot_card(card: dict, out_path: Path) -> dict:
    """온천 상세 페이지용 카드: 헤더(라벨·날짜·제목) + 핵심 한 줄 + 4칸(2×2) + 출처."""
    img = Image.new("RGBA", (W * S, H * S), hex_rgb(C_BG) + (255,))
    hdr_h = 206
    header = make_header(W, hdr_h)
    img.paste(header, (0, 0))
    d = ImageDraw.Draw(img)

    M = 48
    # 상단 라벨 알약
    lbl_px = 18
    tw = text_w(LABEL, lbl_px, 1)
    pill = (M, 28, M + tw + 34, 28 + 36)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    rrect(od, pill, 18, fill=(255, 255, 255, 40), outline=(255, 255, 255, 80), width=1)
    img = Image.alpha_composite(img, overlay)
    d = ImageDraw.Draw(img)
    draw_bold(d, (M + 17, 36), LABEL, lbl_px, (255, 255, 255, 255), stroke_px=0.5)
    draw_text(d, (W - M, 38), f"기준일 {BASE_DATE}", 18, (205, 238, 242, 255), anchor="ra")

    # 지역 eyebrow
    draw_text(d, (M, 84), card["eyebrow"], 21, (191, 230, 234, 255))

    # 큰 제목
    title = card["title"]
    t_size = fit_size([title], W - 2 * M, 50, 30)
    draw_bold(d, (M, 118), title, t_size, (255, 255, 255, 255), stroke_px=1.1)

    # 핵심 한 줄 (웜 컬러)
    head = card["headline"]
    h_size = fit_size([head], W - 2 * M, 39, 26)
    draw_bold(d, (M, 224), head, h_size, hex_rgb(C_WARM), stroke_px=0.9)

    # 4칸 2×2 그리드
    grid_top = 290
    gap = 14
    cell_w = (W - 2 * M - gap) / 2
    cell_h = 121
    min_fit = 999
    for i, (label, value) in enumerate(card["cells"]):
        r, c = divmod(i, 2)
        x = M + c * (cell_w + gap)
        y = grid_top + r * (cell_h + gap)
        shadow = (x, y + 2, x + cell_w, y + cell_h + 2)
        # 옅은 그림자 대신 테두리만(인쇄물 같은 톤)
        rrect(d, (x, y, x + cell_w, y + cell_h), 16, fill=hex_rgb(C_SURFACE) + (255,), outline=hex_rgb(C_LINE) + (255,), width=1)
        # 라벨 왼쪽 작은 브랜드 표식
        rrect(d, (x + 20, y + 20, x + 24, y + 38), 2, fill=hex_rgb(C_BRAND) + (255,))
        draw_bold(d, (x + 32, y + 14), label, 18, hex_rgb(C_BRAND), stroke_px=0.45)
        lines = value.split("\n")
        v_size = fit_size(lines, cell_w - 48, 26, 16)
        min_fit = min(min_fit, v_size)
        lh = v_size * 1.3
        block_h = lh * len(lines)
        if len(lines) == 1:
            vy = y + 62
        else:
            vy = y + 46
        for j, ln in enumerate(lines):
            draw_bold(d, (x + 24, vy + j * lh), ln, v_size, hex_rgb(C_INK), stroke_px=0.55 if v_size >= 23 else 0.35)

    # 하단 출처
    d.line([(M * S, 560 * S), ((W - M) * S, 560 * S)], fill=hex_rgb(C_LINE) + (255,), width=max(1, S // 2))
    draw_text(d, (M, 571), FOOTER, 16.5, hex_rgb(C_MUTED))

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    out.save(out_path, "PNG", optimize=True)
    return {"file": out_path.name, "title_size": t_size, "headline_size": h_size, "min_cell_font": min_fit}


def render_index_card(card: dict, out_path: Path) -> dict:
    """허브 카드: 헤더 + table-conclusion 문장 그대로 + 통계 4칸(1×4) + 출처."""
    img = Image.new("RGBA", (W * S, H * S), hex_rgb(C_BG) + (255,))
    hdr_h = 196
    header = make_header(W, hdr_h)
    img.paste(header, (0, 0))
    d = ImageDraw.Draw(img)
    M = 48

    lbl_px = 18
    tw = text_w(LABEL, lbl_px, 1)
    pill = (M, 26, M + tw + 34, 26 + 36)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    rrect(od, pill, 18, fill=(255, 255, 255, 40), outline=(255, 255, 255, 80), width=1)
    img = Image.alpha_composite(img, overlay)
    d = ImageDraw.Draw(img)
    draw_bold(d, (M + 17, 34), LABEL, lbl_px, (255, 255, 255, 255), stroke_px=0.5)
    draw_text(d, (W - M, 36), f"기준일 {BASE_DATE}", 18, (205, 238, 242, 255), anchor="ra")
    draw_text(d, (M, 80), card["eyebrow"], 21, (191, 230, 234, 255))
    t_size = fit_size([card["title"]], W - 2 * M, 52, 32)
    draw_bold(d, (M, 112), card["title"], t_size, (255, 255, 255, 255), stroke_px=1.1)

    # 핵심 결론 패널 (index.html table-conclusion 문장 그대로)
    pan = (M, 212, W - M, 420)
    rrect(d, pan, 16, fill=hex_rgb(C_SURFACE) + (255,), outline=hex_rgb(C_LINE) + (255,), width=1)
    rrect(d, (M, 212, M + 8, 420), 4, fill=hex_rgb(C_WARM) + (255,))
    text = card["conclusion"]
    px = 26
    lines = wrap_text(text, px, (W - 2 * M) - 64)
    while len(lines) > 4 and px > 20:
        px -= 1
        lines = wrap_text(text, px, (W - 2 * M) - 64)
    lh = px * 1.42
    block_h = lh * len(lines)
    ty = 212 + (208 - block_h) / 2 - 2
    for j, ln in enumerate(lines):
        draw_bold(d, (M + 32, ty + j * lh), ln, px, hex_rgb(C_INK), stroke_px=0.55 if px >= 24 else 0.4)

    # 통계 4칸 (1×4)
    grid_top = 438
    gap = 12
    cell_w = (W - 2 * M - 3 * gap) / 4
    cell_h = 108
    min_fit = 999
    for i, (label, value) in enumerate(card["cells"]):
        x = M + i * (cell_w + gap)
        y = grid_top
        rrect(d, (x, y, x + cell_w, y + cell_h), 16, fill=hex_rgb(C_SURFACE) + (255,), outline=hex_rgb(C_LINE) + (255,), width=1)
        rrect(d, (x + 18, y + 18, x + 22, y + 34), 2, fill=hex_rgb(C_BRAND) + (255,))
        draw_bold(d, (x + 30, y + 12), label, 17, hex_rgb(C_BRAND), stroke_px=0.4)
        lines = value.split("\n")
        v_size = fit_size(lines, cell_w - 40, 25, 16)
        min_fit = min(min_fit, v_size)
        draw_bold(d, (x + 20, y + 56), lines[0], v_size, hex_rgb(C_INK), stroke_px=0.55 if v_size >= 23 else 0.35)

    d.line([(M * S, 562 * S), ((W - M) * S, 562 * S)], fill=hex_rgb(C_LINE) + (255,), width=max(1, S // 2))
    draw_text(d, (M, 572), FOOTER, 16.5, hex_rgb(C_MUTED))

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    out.save(out_path, "PNG", optimize=True)
    return {"file": out_path.name, "title_size": t_size, "conclusion_size": px, "conclusion_lines": len(lines), "min_cell_font": min_fit}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    meta = []
    for c in CARDS:
        m = render_spot_card(c, OUT_DIR / f"card-{c['slug']}.png")
        m["slug"] = c["slug"]
        meta.append(m)
        print(m)
    m = render_index_card(INDEX_CARD, OUT_DIR / "card-index.png")
    m["slug"] = "index"
    meta.append(m)
    print(m)
    print(f"done: {len(meta)} cards -> {OUT_DIR}")


if __name__ == "__main__":
    main()
