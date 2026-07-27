#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""渲染 cards.json -> cards.docx（Word 卡片包，便于二次编辑）
素雅教学风：A4、网格、单元格虚线边框作为裁切位、黑白打印友好。
支持 meta.style（4 预设）与 meta.density（3 档）。
依赖：python-docx  (pip install python-docx)
用法：python render_cards_docx.py [cards.json] [out.docx]
"""
import json
import sys
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# 打印安全的预设（chalk 在白纸上改用深系可读色，真正的黑板风留给 PNG 屏幕版）
DOCX_PRESETS = {
    "elegant": {"ink": "2F4858", "sub": "5A6B73", "line": "C9BCA8", "font": "Microsoft YaHei",
                "type": {"字词卡": "2F4858", "名著人物卡": "8C5A3C",
                         "古诗文默写卡": "3C6E57", "通用考点卡": "3A5A8C"}},
    "ink": {"ink": "2B2B2B", "sub": "6B5D4F", "line": "B8A98C", "font": "SimSun",
            "type": {"字词卡": "3A3A3A", "名著人物卡": "7A5230",
                     "古诗文默写卡": "2F5D50", "通用考点卡": "3A4A66"}},
    "vibrant": {"ink": "1F3A5F", "sub": "5A6B73", "line": "E0C9A6", "font": "Microsoft YaHei",
                "type": {"字词卡": "2E86AB", "名著人物卡": "E8743B",
                         "古诗文默写卡": "1B998B", "通用考点卡": "6A4C93"}},
    "chalk": {"ink": "2E3440", "sub": "5A6B73", "line": "4C566A", "font": "Microsoft YaHei",
              "type": {"字词卡": "4C7A8A", "名著人物卡": "B5892E",
                       "古诗文默写卡": "5E8C5A", "通用考点卡": "7A5A8C"}},
}
DENSITY = {"minimal": 3, "balanced": 3, "dense": 2}


def set_cell_border(cell, color="C9BCA8", sz=8, style="single"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), style)
        e.set(qn("w:sz"), str(sz))
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), color)
        borders.append(e)
    tcPr.append(borders)


def set_font(run, name="Microsoft YaHei", size=10, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)
    rfonts.set(qn("w:ascii"), name)
    rfonts.set(qn("w:hAnsi"), name)


def blankify(s: str) -> str:
    """把挖空占位符 □ 换成填空线 ____（Word 内可书写）。"""
    return str(s).replace("□", "____")


def add_card(cell, card, idx, preset, back=False):
    t = card.get("type", "")
    accent = preset["type"].get(t, "2F4858")
    ink = preset["ink"]
    sub = preset["sub"]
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

    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(f"【{badge}】 ")
    set_font(r, size=9, bold=True, color=accent)
    r = p.add_run(f"{title}  ")
    set_font(r, size=12, bold=True, color=ink)
    if subtitle:
        r = p.add_run(subtitle)
        set_font(r, size=9, color=sub)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(2)
    r = p2.add_run(f"#{idx}")
    set_font(r, size=8, color="A89C86")
    for f in fields:
        pf = cell.add_paragraph()
        pf.paragraph_format.space_after = Pt(2)
        rl = pf.add_run(f.get("label", "") + "：")
        set_font(rl, size=9.5, bold=True, color=accent)
        rv = pf.add_run(blankify(f.get("value", "")))
        set_font(rv, size=9.5, color=ink)
    if back:
        pl = cell.add_paragraph()
        pl.paragraph_format.space_before = Pt(4)
        r = pl.add_run("—" * 12)
        set_font(r, size=8, color="C9BCA8")


def main():
    inp = sys.argv[1] if len(sys.argv) > 1 else "cards.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "cards.docx"
    with open(inp, "r", encoding="utf-8") as f:
        data = json.load(f)
    cards = data.get("cards", [])
    meta = data.get("meta", {})
    style = meta.get("style", "elegant")
    density = meta.get("density", "balanced")
    preset = DOCX_PRESETS.get(style, DOCX_PRESETS["elegant"])
    cols = DENSITY.get(density, 3)

    doc = Document()
    sec = doc.sections[0]
    sec.page_height = Mm(297)
    sec.page_width = Mm(210)
    sec.top_margin = Mm(15)
    sec.bottom_margin = Mm(15)
    sec.left_margin = Mm(12)
    sec.right_margin = Mm(12)

    style_obj = doc.styles["Normal"]
    style_obj.font.name = preset["font"]
    style_obj.font.size = Pt(10)
    style_obj.element.rPr.rFonts.set(qn("w:eastAsia"), preset["font"])

    table = doc.add_table(rows=0, cols=cols)
    table.autofit = False
    table.allow_autofit = False
    table.style = "Table Grid"

    i = 0
    while i < len(cards):
        row = table.add_row().cells
        for c in range(cols):
            if i >= len(cards):
                row[c].text = ""
                set_cell_border(row[c], color=preset["line"])
                continue
            card = cards[i]
            row[c].text = ""
            set_cell_border(row[c], color=preset["line"], style="dashed")
            add_card(row[c], card, i + 1, preset, back=False)
            if card.get("back"):
                add_card(row[c], card, i + 1, preset, back=True)
            i += 1

    doc.save(out)
    print(f"已生成 {out}（{len(cards)} 张，风格={style}，密度={density} → {cols} 列）")


if __name__ == "__main__":
    main()
