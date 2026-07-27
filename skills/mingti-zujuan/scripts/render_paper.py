#!/usr/bin/env python3
"""
render_paper.py — 将结构化试卷数据（JSON）渲染为 Word 文档（.docx）。
依赖：python-docx (pip install python-docx)

用法：
    python render_paper.py paper.json              # 生成试卷
    python render_paper.py paper.json --with-answer  # 试卷末尾附答案
    python render_paper.py paper.json --answer-only  # 只生成答案文件

JSON 输入格式见文件末尾的 SCHEMA 注释。
"""

import json
import sys
import argparse
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Pt, Cm, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.section import WD_ORIENT
    from docx.oxml.ns import qn
except ImportError:
    print("错误：需要 python-docx 库。请运行：pip install python-docx")
    sys.exit(1)


# ─── 样式常量 ───────────────────────────────────────────────
FONT_TITLE = "黑体"
FONT_BODY = "宋体"
SIZE_TITLE = Pt(16)
SIZE_SUBTITLE = Pt(12)
SIZE_BODY = Pt(12)  # 小四
SIZE_SMALL = Pt(10)
LINE_SPACING = 1.5


def set_font(run, name=FONT_BODY, size=SIZE_BODY, bold=False):
    """设置 run 的字体（含中文字体）。"""
    run.font.name = name
    run.font.size = size
    run.font.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def add_title(doc, text, size=SIZE_TITLE):
    """添加居中标题。"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_font(run, FONT_TITLE, size, bold=True)
    return p


def add_subtitle(doc, text):
    """添加居中副标题。"""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_font(run, FONT_BODY, SIZE_SUBTITLE)
    return p


def add_exam_header(doc, meta):
    """添加卷头信息栏（适配网上阅卷/机器扫描，无密封线）。"""
    # 信息栏：学校/班级/姓名/考号直接印在卷头
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run("学校____________  班级____________  姓名____________  考号____________")
    set_font(run, FONT_BODY, SIZE_SMALL)
    # 分隔线
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = p2.add_run("─" * 50)
    set_font(run2, FONT_BODY, SIZE_SMALL)


def add_section_header(doc, text):
    """添加大题标题（如"一、语言文字运用（12 分）"）。"""
    p = doc.add_paragraph()
    p.space_before = Pt(12)
    run = p.add_run(text)
    set_font(run, FONT_TITLE, SIZE_BODY, bold=True)
    return p


def add_question(doc, number, text, score, options=None, answer_space=0):
    """
    添加一道题目。
    - number: 题号（如 "1"）
    - text: 题干
    - score: 分值（如 2）
    - options: 选项列表（选择题），如 ["A. xxx", "B. xxx", ...]
    - answer_space: 主观题预留答题行数
    """
    # 题干
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = LINE_SPACING
    run = p.add_run(f"{number}. {text}（{score} 分）")
    set_font(run, FONT_BODY, SIZE_BODY)

    # 选项
    if options:
        for opt in options:
            op = doc.add_paragraph()
            op.paragraph_format.left_indent = Cm(1)
            op.paragraph_format.line_spacing = LINE_SPACING
            orun = op.add_run(opt)
            set_font(orun, FONT_BODY, SIZE_BODY)

    # 答题空间
    if answer_space > 0:
        for _ in range(answer_space):
            lp = doc.add_paragraph()
            lp.paragraph_format.line_spacing = LINE_SPACING
            lrun = lp.add_run("_" * 70)
            set_font(lrun, FONT_BODY, SIZE_SMALL)


def add_page_footer(doc):
    """添加页脚（第 X 页 共 Y 页）。"""
    for section in doc.sections:
        footer = section.footer
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        # 使用域代码实现自动页码
        fldChar1 = run._element.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): "begin"})
        run._element.append(fldChar1)
        instrText = run._element.makeelement(qn("w:instrText"), {})
        instrText.text = " PAGE "
        run._element.append(instrText)
        fldChar2 = run._element.makeelement(qn("w:fldChar"), {qn("w:fldCharType"): "end"})
        run._element.append(fldChar2)


def render_paper(data, output_path, with_answer=False, answer_only=False):
    """主渲染函数。"""
    doc = Document()

    # 页面设置
    section = doc.sections[0]
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(3)
    section.right_margin = Cm(2.5)

    meta = data.get("meta", {})

    if not answer_only:
        # ─── 试卷头 ───
        if meta.get("school"):
            add_title(doc, meta["school"])
        add_title(doc, meta.get("exam_name", "语文试卷"))
        add_subtitle(doc, f"{meta.get('grade', '')}  {meta.get('term', '')}  满分：{meta.get('total_score', 120)} 分  时间：{meta.get('duration', 150)} 分钟")

        # 卷头信息栏（适配网上阅卷，无密封线）
        add_exam_header(doc, meta)

        # 注意事项
        notes = doc.add_paragraph()
        notes.space_before = Pt(6)
        nrun = notes.add_run("注意事项：1. 答题前，考生务必将自己的姓名、考号填写在答题卡上。2. 选择题每小题选出答案后，用铅笔把答题卡上对应题目的答案标号涂黑。3. 非选择题用黑色字迹的签字笔或钢笔直接答在答题卡上。")
        set_font(nrun, FONT_BODY, SIZE_SMALL)

        # ─── 题目区 ───
        for section_data in data.get("sections", []):
            add_section_header(doc, section_data["title"])
            for q in section_data.get("questions", []):
                add_question(
                    doc,
                    number=q["number"],
                    text=q["stem"],
                    score=q["score"],
                    options=q.get("options"),
                    answer_space=q.get("answer_space", 0),
                )

        # 页脚
        add_page_footer(doc)

    # ─── 答案区 ───
    if with_answer or answer_only:
        if not answer_only:
            doc.add_page_break()
        add_title(doc, "参考答案与评分标准", SIZE_SUBTITLE)

        for section_data in data.get("sections", []):
            add_section_header(doc, section_data["title"])
            for q in section_data.get("questions", []):
                answer = q.get("answer", "")
                if answer:
                    ap = doc.add_paragraph()
                    ap.paragraph_format.line_spacing = LINE_SPACING
                    arun = ap.add_run(f"{q['number']}. {answer}")
                    set_font(arun, FONT_BODY, SIZE_BODY)

    # 保存
    doc.save(output_path)
    print(f"已生成：{output_path}")


# ─── CLI ───────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="试卷 JSON → Word 渲染器")
    parser.add_argument("input", help="输入 JSON 文件路径")
    parser.add_argument("-o", "--output", help="输出 .docx 路径（默认同名）")
    parser.add_argument("--with-answer", action="store_true", help="试卷末尾附答案")
    parser.add_argument("--answer-only", action="store_true", help="只生成答案文件")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"错误：文件不存在 {input_path}")
        sys.exit(1)

    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if args.output:
        output_path = Path(args.output)
    else:
        suffix = "_答案" if args.answer_only else ""
        output_path = input_path.with_name(f"{input_path.stem}{suffix}.docx")

    render_paper(data, str(output_path), args.with_answer, args.answer_only)


if __name__ == "__main__":
    main()


# ─── JSON SCHEMA 注释 ──────────────────────────────────────
"""
输入 JSON 格式：

{
  "meta": {
    "school": "南昌市第XX中学",       // 可选，留空则不显示
    "exam_name": "2025-2026 学年第二学期期中考试语文试卷",
    "grade": "八年级",
    "term": "2025-2026 学年第二学期",
    "total_score": 120,
    "duration": 150
  },
  "sections": [
    {
      "title": "一、语言文字运用（12 分）",
      "questions": [
        {
          "number": "1",
          "stem": "下列加点字注音全部正确的一项是",
          "score": 2,
          "options": ["A. ...", "B. ...", "C. ...", "D. ..."],
          "answer": "B",
          "answer_space": 0
        },
        {
          "number": "7",
          "stem": "阅读下面的文字，完成题目。...",
          "score": 4,
          "options": null,
          "answer": "参考答案：...(评分说明：...)",
          "answer_space": 4
        }
      ]
    }
  ]
}
"""
