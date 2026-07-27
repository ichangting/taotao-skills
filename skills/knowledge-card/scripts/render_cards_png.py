#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""渲染 cards.json -> cards.png（单卡长图，适合发群/分享）
素雅教学风。支持 meta.style（4 预设）与 meta.density（3 档密度）。
依赖：Pillow  (pip install Pillow)
用法：python render_cards_png.py [cards.json] [out.png]
"""
import json
import sys
import os
from PIL import Image, ImageDraw, ImageFont

PNG_PRESETS = {
    "elegant": {
        "paper": (247, 244, 236), "ink": (47, 72, 88), "sub": (90, 107, 115),
        "line": (201, 188, 168), "vtext": (55, 67, 74), "numc": (168, 156, 134),
        "font": "msyh", "canvas": (236, 234, 227),
        "type": {"字词卡": (47, 72, 88), "名著人物卡": (140, 90, 60),
                 "古诗文默写卡": (60, 110, 87), "通用考点卡": (58, 90, 140)},
    },
    "ink": {
        "paper": (244, 239, 230), "ink": (43, 43, 43), "sub": (107, 93, 79),
        "line": (184, 169, 140), "vtext": (58, 58, 58), "numc": (156, 142, 118),
        "font": "simsun", "canvas": (232, 226, 214),
        "type": {"字词卡": (58, 58, 58), "名著人物卡": (122, 82, 48),
                 "古诗文默写卡": (47, 93, 80), "通用考点卡": (58, 74, 102)},
    },
    "vibrant": {
        "paper": (255, 253, 247), "ink": (31, 58, 95), "sub": (90, 107, 115),
        "line": (224, 201, 166), "vtext": (42, 59, 77), "numc": (184, 154, 106),
        "font": "msyh", "canvas": (240, 236, 228),
        "type": {"字词卡": (46, 134, 171), "名著人物卡": (232, 116, 59),
                 "古诗文默写卡": (27, 153, 139), "通用考点卡": (106, 76, 147)},
    },
    "chalk": {
        "paper": (46, 52, 64), "ink": (245, 245, 245), "sub": (216, 222, 233),
        "line": (76, 86, 106), "vtext": (229, 233, 240), "numc": (136, 147, 166),
        "font": "msyh", "canvas": (32, 36, 46),
        "type": {"字词卡": (136, 192, 208), "名著人物卡": (235, 203, 139),
                 "古诗文默写卡": (163, 190, 140), "通用考点卡": (180, 142, 173)},
    },
}
DENSITY = {"minimal": 1.12, "balanced": 1.0, "dense": 0.92}
CARD_W = 1000
PAD = 38

FONTFILES = {
    "msyh": [("C:/Windows/Fonts/msyh.ttc", 0), ("C:/Windows/Fonts/msyhbd.ttc", 0)],
    "simsun": [("C:/Windows/Fonts/simsun.ttc", 0), ("C:/Windows/Fonts/simsunb.ttf", 0)],
}


def get_font(size, bold=False, fontkey="msyh"):
    files = FONTFILES.get(fontkey, FONTFILES["msyh"])
    for path, idx in files:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size, index=idx if path.endswith(".ttc") else 0)
            except Exception:
                try:
                    return ImageFont.truetype(path, size)
                except Exception:
                    continue
    return ImageFont.load_default()


def blankify(s: str) -> str:
    """把挖空占位符 □ 换成填空线 ____（PNG 内可书写）。"""
    return str(s).replace("□", "____")


def wrap(text, font, draw, max_w):
    lines = []
    for seg in str(text).split("\n"):
        if seg == "":
            lines.append("")
            continue
        cur = ""
        for ch in seg:
            if draw.textlength(cur + ch, font=font) <= max_w:
                cur += ch
            else:
                lines.append(cur)
                cur = ch
        lines.append(cur)
    return lines


def render_card(card, idx, preset, scale, back=False):
    t = card.get("type", "")
    accent = preset["type"].get(t, preset["type"]["字词卡"])
    if back and card.get("back"):
        d = card["back"]
        title = d.get("title") or (card.get("title", "") + " · 答案")
        subtitle = d.get("subtitle", "")
        fields = d.get("fields", [])
        badge = "背"
    else:
        title = card.get("title", "")
        subtitle = card.get("subtitle", "")
        fields = card.get("fields", [])
        badge = t

    fk = preset["font"]
    f_title = get_font(int(32 * scale), True, fk)
    f_sub = get_font(int(20 * scale), False, fk)
    f_badge = get_font(int(20 * scale), True, fk)
    f_label = get_font(int(23 * scale), True, fk)
    f_value = get_font(int(23 * scale), False, fk)
    f_num = get_font(int(18 * scale), False, fk)

    tmp = Image.new("RGB", (10, 10))
    dd = ImageDraw.Draw(tmp)
    inner_w = CARD_W - 2 * PAD
    y = PAD
    title_h = dd.textbbox((0, 0), title, font=f_title)[3]
    y += title_h + 6
    if subtitle:
        y += dd.textbbox((0, 0), subtitle, font=f_sub)[3] + 4
    y += 14
    for f in fields:
        y += dd.textbbox((0, 0), f.get("label", ""), font=f_label)[3] + 2
        for _ln in wrap(blankify(f.get("value", "")), f_value, dd, inner_w - 70):
            y += dd.textbbox((0, 0), "测", font=f_value)[3] + 4
        y += 10
    card_h = y + PAD

    img = Image.new("RGB", (CARD_W, card_h), preset["paper"])
    d = ImageDraw.Draw(img)
    d.rectangle([2, 2, CARD_W - 3, card_h - 3], outline=preset["line"], width=3)
    y = PAD
    bh = 36
    bw = int(d.textlength(badge, font=f_badge)) + 20
    d.rounded_rectangle([PAD, y, PAD + bw, y + bh], radius=8, fill=accent)
    d.text((PAD + 10, y + 6), badge, font=f_badge, fill=(255, 255, 255))
    d.text((PAD + bw + 14, y), title, font=f_title, fill=preset["ink"])
    y += max(title_h, bh) + 6
    if subtitle:
        d.text((PAD, y), subtitle, font=f_sub, fill=preset["sub"])
        y += dd.textbbox((0, 0), subtitle, font=f_sub)[3] + 4
    d.rectangle([PAD, y, CARD_W - PAD, y + 3], fill=accent)
    y += 14
    for f in fields:
        lab = f.get("label", "")
        d.text((PAD, y), lab + "：", font=f_label, fill=accent)
        y += dd.textbbox((0, 0), lab, font=f_label)[3] + 2
        for ln in wrap(blankify(f.get("value", "")), f_value, dd, inner_w - 70):
            d.text((PAD + 70, y), ln, font=f_value, fill=preset["vtext"])
            y += dd.textbbox((0, 0), "测", font=f_value)[3] + 4
        y += 10
    d.text((CARD_W - PAD - 30, PAD), f"#{idx}", font=f_num, fill=preset["numc"])
    return img


def main():
    inp = sys.argv[1] if len(sys.argv) > 1 else "cards.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "cards.png"
    with open(inp, "r", encoding="utf-8") as f:
        data = json.load(f)
    cards = data.get("cards", [])
    meta = data.get("meta", {})
    style = meta.get("style", "elegant")
    density = meta.get("density", "balanced")
    preset = PNG_PRESETS.get(style, PNG_PRESETS["elegant"])
    scale = DENSITY.get(density, 1.0)

    imgs = []
    gap = 30
    for i, c in enumerate(cards, 1):
        imgs.append(render_card(c, i, preset, scale, back=False))
        if c.get("back"):
            imgs.append(render_card(c, i, preset, scale, back=True))

    if not imgs:
        print("没有卡片可渲染")
        return
    total_h = sum(im.height for im in imgs) + gap * (len(imgs) + 1)
    canvas = Image.new("RGB", (CARD_W + 40, total_h), preset["canvas"])
    y = gap
    for im in imgs:
        canvas.paste(im, (20, y))
        y += im.height + gap
    canvas.save(out)
    print(f"已生成 {out}（{len(cards)} 张 → {len(imgs)} 卡面，风格={style}，密度={density}）")


if __name__ == "__main__":
    main()
