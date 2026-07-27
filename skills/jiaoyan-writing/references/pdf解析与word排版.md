# PDF 解析与 Word 排版技术参考

> 本文件为 `jiaoyan-writing` 技能的技术实现参考，包含 pdfplumber（PDF 解析）与 python-docx（Word 排版）的代码示例及教研材料排版规范。

---

## 一、PDF 解析能力（pdfplumber）

**已安装库**：pdfplumber 0.11.9

**支持功能**：

| 功能 | 说明 | 适用场景 |
|------|------|----------|
| 文字提取 | 提取 PDF 中的文字内容 | 电子 PDF |
| 表格提取 | 提取 PDF 中的表格数据 | 含表格的 PDF |
| 页面分析 | 分析页面结构和布局 | 复杂排版 |
| 元数据读取 | 读取 PDF 作者、标题等信息 | 参考文献整理 |

**技术实现**：

```python
import pdfplumber

def parse_pdf(pdf_path):
    """提取 PDF 内容"""
    result = {
        'text': '',
        'tables': [],
        'metadata': {}
    }

    with pdfplumber.open(pdf_path) as pdf:
        # 提取元数据
        result['metadata'] = pdf.metadata

        # 逐页提取文字
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                result['text'] += page_text + "\n"

            # 提取表格
            tables = page.extract_tables()
            for table in tables:
                result['tables'].append(table)

    return result
```

**适用场景**：
- 电子 PDF（有文本层）
- 期刊论文 PDF
- 课题申报书 PDF
- 含表格的 PDF

**限制**：
- 扫描版 PDF（无文本层）需要 OCR
- 图片中的文字无法直接提取

---

## 二、Word 排版能力（python-docx）

**已安装库**：python-docx

**支持功能**：

| 功能 | 说明 |
|------|------|
| 文档创建 | 创建新的 Word 文档 |
| 内容写入 | 写入文字、表格、图片 |
| 格式设置 | 字体、字号、颜色、段落格式 |
| 样式应用 | 应用标题样式、正文样式 |
| 表格制作 | 创建表格、设置边框、合并单元格 |
| 页眉页脚 | 设置页眉、页脚、页码 |
| 目录生成 | 自动生成目录 |
| 文档保存 | 保存为.docx 格式 |

**技术实现**：

```python
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

def create_word_document(content, style_guide='教研论文'):
    """创建格式规范的 Word 文档"""
    doc = Document()

    # 页面设置（A4 纸）
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(3.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.6)

    # 添加标题
    if 'title' in content:
        heading = doc.add_heading(content['title'], level=0)
        heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        heading.runs[0].font.name = '黑体'
        heading.runs[0].font.size = Pt(16)
        heading.runs[0].font.color.rgb = RGBColor(0, 0, 0)

    # 添加摘要
    if 'abstract' in content:
        abstract_para = doc.add_paragraph()
        abstract_run = abstract_para.add_run('摘要：' + content['abstract'])
        abstract_run.font.name = '楷体'
        abstract_run.font.size = Pt(12)

    # 添加关键词
    if 'keywords' in content:
        kw_para = doc.add_paragraph()
        kw_run = kw_para.add_run('关键词：' + '; '.join(content['keywords']))
        kw_run.font.name = '黑体'
        kw_run.font.size = Pt(12)

    # 添加正文
    if 'content' in content:
        for paragraph in content['content']:
            para = doc.add_paragraph()
            para.paragraph_format.line_spacing = 1.5
            para.paragraph_format.first_line_indent = Cm(0.74)
            run = para.add_run(paragraph)
            run.font.name = '宋体'
            run.font.size = Pt(12)

    # 添加表格
    if 'tables' in content:
        for table_data in content['tables']:
            table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
            for i, row in enumerate(table_data):
                for j, cell in enumerate(row):
                    table.cell(i, j).text = str(cell) if cell else ''

    # 保存文档
    filename = content.get('filename', 'output.docx')
    doc.save(filename)
    return filename
```

---

## 三、教研材料排版规范

**通用排版规范（教研论文 / 课题申报书 / 教学案例）**：

| 元素 | 格式要求 |
|------|----------|
| **页面设置** | A4 纸，上 3.5cm、下 2.5cm、左 2.8cm、右 2.6cm |
| **标题** | 黑体三号，居中，段前段后 0.5 行 |
| **一级标题** | 黑体四号，左对齐，段前段后 0.5 行 |
| **二级标题** | 楷体四号，左对齐，段前段后 0.3 行 |
| **正文** | 宋体小四，1.5 倍行距，首行缩进 2 字符 |
| **摘要** | 楷体小四，200-300 字，"摘要"二字加黑 |
| **关键词** | 黑体小四，3-5 个，词间用分号隔开 |
| **表格** | 三线表，表头黑体五号，表文宋体五号 |
| **参考文献** | 宋体五号，GB/T 7714-2015 格式 |
| **页码** | 底部居中，Times New Roman 五号 |

**输出格式**：
- .docx 格式（兼容 Office 2010+ 和 WPS）
- 可直接提交评审
- 可继续编辑修改

---

## 四、参考文献格式（GB/T 7714-2015）

```
期刊论文：
[1] 张三。核心素养导向的阅读教学策略研究 [J]. 语文建设，2024(5)：12-15.

专著：
[2] 李四。语文课程与教学论 [M]. 北京：人民教育出版社，2023.

学位论文：
[3] 王五。初中语文整本书阅读教学策略研究 [D]. 华东师范大学，2024.
```
