#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""渲染 cards.json -> cards.html
覆盖两种格式：
  - A4 单页多卡打印版（带虚线裁切位，灰阶，去阴影）
  - HTML 可翻面预览版（屏幕/投屏，点击翻面）
支持 meta.style（4 套预设）与 meta.density（3 档密度）。
素雅教学风。依赖：无（纯标准库）。
用法：python render_cards_html.py [cards.json] [out.html]
"""
import json
import html
import sys
from datetime import date

PRESETS = {
    "elegant": {
        "paper": "#F7F4EC", "ink": "#2F4858", "sub": "#5A6B73", "line": "#C9BCA8",
        "vtext": "#37434a", "numc": "#a89c86",
        "font": '"Microsoft YaHei","Source Han Sans SC",sans-serif',
        "type": {"字词卡": "#2F4858", "名著人物卡": "#8C5A3C",
                 "古诗文默写卡": "#3C6E57", "通用考点卡": "#3A5A8C"},
    },
    "ink": {
        "paper": "#F4EFE6", "ink": "#2B2B2B", "sub": "#6B5D4F", "line": "#B8A98C",
        "vtext": "#3A3A3A", "numc": "#9c8e76",
        "font": '"Source Han Serif SC","SimSun",serif',
        "type": {"字词卡": "#3A3A3A", "名著人物卡": "#7A5230",
                 "古诗文默写卡": "#2F5D50", "通用考点卡": "#3A4A66"},
    },
    "vibrant": {
        "paper": "#FFFDF7", "ink": "#1F3A5F", "sub": "#5A6B73", "line": "#E0C9A6",
        "vtext": "#2A3B4D", "numc": "#b89a6a",
        "font": '"Microsoft YaHei","Source Han Sans SC",sans-serif',
        "type": {"字词卡": "#2E86AB", "名著人物卡": "#E8743B",
                 "古诗文默写卡": "#1B998B", "通用考点卡": "#6A4C93"},
    },
    "chalk": {
        "paper": "#2E3440", "ink": "#F5F5F5", "sub": "#D8DEE9", "line": "#4C566A",
        "vtext": "#E5E9F0", "numc": "#8893A6",
        "font": '"Microsoft YaHei","Source Han Sans SC",sans-serif',
        "type": {"字词卡": "#88C0D0", "名著人物卡": "#EBCB8B",
                 "古诗文默写卡": "#A3BE8C", "通用考点卡": "#B48EAD"},
    },
}
DEFAULT_TYPE = "#2F4858"
DENSITY = {
    "minimal": {"cols": 3, "minw": 330},
    "balanced": {"cols": 3, "minw": 280},
    "dense": {"cols": 2, "minw": 380},
}


def esc(s: str) -> str:
    return html.escape(str(s)).replace("\n", "<br>")


def render_val(s: str) -> str:
    """转义 + 把挖空占位符 □ 渲染成横线（可书写的填空线）。"""
    s = html.escape(str(s))
    s = s.replace("\n", "<br>")
    s = s.replace("□", '<span class="blank"></span>')
    return s


def face_html(card: dict, preset: dict, side: str, idx: int) -> str:
    t = card.get("type", "")
    color = preset["type"].get(t, DEFAULT_TYPE)
    if side == "back" and card.get("back"):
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
    rows = "".join(
        f'<div class="f"><span class="l">{esc(f.get("label",""))}</span>'
        f'<span class="v">{render_val(f.get("value",""))}</span></div>'
        for f in fields
    )
    sub = f'<div class="sub">{esc(subtitle)}</div>' if subtitle else ""
    return f"""
    <div class="card" style="--accent:{color}">
      <div class="head">
        <span class="badge">{esc(badge)}</span>
        <div class="ht">
          <div class="title">{esc(title)}</div>
          {sub}
        </div>
        <span class="num">{idx}</span>
      </div>
      <div class="body">{rows}</div>
    </div>"""


def face_inner(card, preset, side, idx):
    t = card.get("type", "")
    color = preset["type"].get(t, DEFAULT_TYPE)
    if side == "back" and card.get("back"):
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
    rows = "".join(
        f'<div class="f"><span class="l">{esc(f.get("label",""))}</span>'
        f'<span class="v">{render_val(f.get("value",""))}</span></div>'
        for f in fields
    )
    sub = f'<div class="sub">{esc(subtitle)}</div>' if subtitle else ""
    return f"""
      <div class="face">
        <div class="card" style="--accent:{color}">
          <div class="head">
            <span class="badge">{esc(badge)}</span>
            <div class="ht">
              <div class="title">{esc(title)}</div>
              {sub}
            </div>
            <span class="num">{idx}</span>
          </div>
          <div class="body">{rows}</div>
        </div>
      </div>"""


def build_preview(cards, preset):
    out = []
    for i, c in enumerate(cards, 1):
        front = face_inner(c, preset, "front", i)
        if c.get("back"):
            back = face_inner(c, preset, "back", i)
            out.append(
                f'<div class="flip"><div class="flip-inner">{front}{back}</div>'
                f'<div class="hint">点击翻面</div></div>'
            )
        else:
            out.append(f'<div class="flip static">{front}</div>')
    return "\n".join(out)


def build_print(cards, preset):
    fronts, backs = [], []
    for i, c in enumerate(cards, 1):
        fronts.append(face_html(c, preset, "front", i))
        if c.get("back"):
            backs.append(face_html(c, preset, "back", i))
    return "\n".join(fronts), "\n".join(backs)


def cover_html(title, source, style, density, datestr):
    return f"""
    <div class="cover">
      <div class="ct">{esc(title)}</div>
      <div class="cm">风格 {esc(style)} · 密度 {esc(density)}</div>
      <div class="cs">{esc(source)} · {datestr}</div>
    </div>"""


CSS = """
*{box-sizing:border-box;}
body{margin:0;font-family:var(--font);background:var(--paper);color:var(--ink);}
#toolbar{position:sticky;top:0;z-index:10;display:flex;gap:10px;align-items:center;
  padding:10px 16px;background:var(--ink);color:#fff;font-size:14px;}
#toolbar button{background:#fff;color:var(--ink);border:0;border-radius:6px;
  padding:6px 14px;font-size:13px;cursor:pointer;font-weight:600;}
#toolbar .spacer{flex:1;}
/* 封面条 */
.cover{border-bottom:3px solid var(--accent-def);padding:14px 18px;margin-bottom:14px;
  background:linear-gradient(0deg,rgba(0,0,0,.03),rgba(0,0,0,.03));}
.ct{font-size:22px;font-weight:800;color:var(--ink);}
.cm{font-size:12px;color:var(--sub);margin-top:4px;}
.cs{font-size:11px;color:var(--numc);margin-top:2px;}
/* 预览区 */
#preview{padding:20px;display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--minw),1fr));
  gap:18px;align-items:start;}
.flip{perspective:1200px;cursor:pointer;}
.flip.static{cursor:default;}
.flip-inner{position:relative;transition:transform .6s;transform-style:preserve-3d;}
.flip.flipped .flip-inner{transform:rotateY(180deg);}
.face{backface-visibility:hidden;-webkit-backface-visibility:hidden;}
.face:first-child{position:relative;width:100%;}
.face:last-child{position:absolute;inset:0;width:100%;transform:rotateY(180deg);}
.flip .card{position:relative;}
/* 挖空横线（可书写填空线） */
.blank{display:inline-block;border-bottom:2px solid var(--ink);
  width:1.6em;height:1.05em;vertical-align:-1px;margin:0 2px;}
.hint{text-align:center;color:var(--numc);font-size:11px;margin-top:6px;}
/* 卡片通用 */
.card{background:var(--paper);border:1px solid var(--line);border-radius:8px;
  padding:12px 14px;min-height:120px;box-shadow:0 1px 3px rgba(0,0,0,.06);}
.head{display:flex;align-items:flex-start;gap:8px;border-bottom:2px solid var(--accent);
  padding-bottom:6px;margin-bottom:8px;}
.badge{background:var(--accent);color:#fff;font-size:11px;padding:2px 7px;border-radius:4px;
  white-space:nowrap;font-weight:600;}
.ht{flex:1;min-width:0;}
.title{font-size:15px;font-weight:700;line-height:1.25;}
.sub{font-size:11px;color:var(--sub);margin-top:2px;}
.num{font-size:11px;color:var(--numc);}
.body{font-size:12.5px;line-height:1.5;}
.f{margin:5px 0;display:flex;gap:8px;align-items:baseline;}
.l{flex:0 0 auto;font-weight:700;color:var(--accent);min-width:64px;}
.v{flex:1;color:var(--vtext);}
/* 打印区 */
#print{display:none;}
.pb{page-break-before:always;}
@media screen{
  body.mode-preview #print{display:none;}
  body.mode-preview #preview{display:grid;}
  body.mode-print #preview{display:none;}
  body.mode-print #print{display:block;}
}
@media print{
  @page{size:A4;margin:12mm 10mm;}
  body{background:#fff;}
  #toolbar{display:none!important;}
  #preview{display:none!important;}
  #print{display:block;}
  .card{border:1px dashed var(--line)!important;box-shadow:none!important;
    background:#fff!important;break-inside:avoid;margin:0;}
  .blank{border-color:#000!important;}
  .print-grid{display:grid;gap:8mm 6mm;}
}
"""

HTML_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>__CSS__</style></head>
<body class="mode-preview">
<div id="toolbar">
  <strong>知识卡片 · __TITLE__</strong>
  <span class="spacer"></span>
  <button onclick="setMode('preview')">预览（翻面）</button>
  <button onclick="setMode('print')">打印版式</button>
  <button onclick="window.print()">导出 / 打印 PDF</button>
</div>
<div id="preview">__COVER____PREVIEW__</div>
<div id="print">__COVER____PRINTGRID__</div>
<script>
function setMode(m){document.body.classList.remove('mode-preview','mode-print');
  document.body.classList.add('mode-'+m);}
document.querySelectorAll('.flip:not(.static)').forEach(function(el){
  el.addEventListener('click',function(){el.classList.toggle('flipped');});});
/* 自适应：让 flip 容器高度 = 正/背两面中较高者，避免重叠与翻面后被裁切 */
function fitFlips(){
  document.querySelectorAll('.flip-inner').forEach(function(inner){
    var faces = inner.querySelectorAll('.face');
    var max = 0;
    faces.forEach(function(fc){
      faces.forEach(function(o){ if(o!==fc) o.style.position='absolute'; });
      fc.style.position = 'relative';
      var h = fc.offsetHeight;
      if(h > max) max = h;
    });
    faces.forEach(function(o){ o.style.position=''; });
    inner.style.height = max + 'px';
  });
}
window.addEventListener('load', fitFlips);
fitFlips();
</script>
</body></html>"""


def main():
    inp = sys.argv[1] if len(sys.argv) > 1 else "cards.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "cards.html"
    with open(inp, "r", encoding="utf-8") as f:
        data = json.load(f)
    cards = data.get("cards", [])
    meta = data.get("meta", {})
    style = meta.get("style", "elegant")
    density = meta.get("density", "balanced")
    preset = PRESETS.get(style, PRESETS["elegant"])
    dens = DENSITY.get(density, DENSITY["balanced"])
    title = meta.get("title", "知识卡片")
    source = meta.get("source_note", "")

    # 注入预设变量（用 :root 声明，避免逐个字符串替换出错）
    accent_def = preset["type"]["通用考点卡"]
    root = (":root{"
            f"--paper:{preset['paper']};"
            f"--ink:{preset['ink']};"
            f"--sub:{preset['sub']};"
            f"--line:{preset['line']};"
            f"--vtext:{preset['vtext']};"
            f"--numc:{preset['numc']};"
            f"--font:{preset['font']};"
            f"--accent-def:{accent_def};"
            f"--minw:{dens['minw']}px;"
            "}")
    css = root + CSS

    preview = build_preview(cards, preset)
    fronts, backs = build_print(cards, preset)
    grid_front = f'<div class="print-grid" style="grid-template-columns:repeat({dens["cols"]},1fr)">{fronts}</div>'
    if backs:
        grid_back = (f'<div class="pb"></div>'
                     f'<div class="print-grid" style="grid-template-columns:repeat({dens["cols"]},1fr)">{backs}</div>')
        printgrid = grid_front + grid_back
    else:
        printgrid = grid_front
    cover = cover_html(title, source, style, density, date.today().isoformat())

    doc = (HTML_TPL
           .replace("__TITLE__", esc(title))
           .replace("__CSS__", css)
           .replace("__COVER__", cover)
           .replace("__PREVIEW__", preview)
           .replace("__PRINTGRID__", printgrid))
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    print(f"已生成 {out}（{len(cards)} 张，风格={style}，密度={density}）")


if __name__ == "__main__":
    main()
