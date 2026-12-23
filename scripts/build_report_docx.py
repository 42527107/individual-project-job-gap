# -*- coding: utf-8 -*-
"""把 docs/项目报告.md 转成可直接提交的 Word 文档。"""
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "docs" / "项目报告.md"
OUT = ROOT / "docs" / "职镜JobLens_项目报告_郝家仪.docx"

BODY_FONT = "宋体"
HEAD_FONT = "黑体"
MONO_FONT = "Consolas"


def set_run_font(run, name=BODY_FONT, size=None, bold=None, color=None, mono=False):
    run.font.name = MONO_FONT if mono else name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_inline(paragraph, text, size=11, bold=False, color=None):
    """处理 **加粗** 与 `行内代码`。"""
    parts = re.split(r"(\*\*.+?\*\*|`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            set_run_font(run, size=size, bold=True, color=color)
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            set_run_font(run, size=size - 1, mono=True, color=(0x1B, 0x64, 0xBE))
        else:
            run = paragraph.add_run(part)
            set_run_font(run, size=size, bold=bold, color=color)


def add_body(doc, text, indent=True):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    if indent:
        pf.first_line_indent = Pt(22)
    add_inline(p, text)
    return p


def add_heading(doc, text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(16 if level == 1 else 10)
    pf.space_after = Pt(6 if level == 1 else 4)
    pf.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, name=HEAD_FONT, size=16 if level == 1 else 13,
                 bold=True, color=(0x10, 0x18, 0x28))
    return p


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_table(doc, rows):
    if not rows:
        return
    n_cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=n_cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j in range(n_cols):
            cell = table.cell(i, j)
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            val = row[j] if j < len(row) else ""
            add_inline(p, val, size=9, bold=(i == 0))
            if i == 0:
                shade(cell, "EAF2FD")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_page_number(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("第 ")
    set_run_font(run, size=9, color=(0x98, 0xA2, 0xB3))
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run2 = p.add_run()
    run2._r.append(fld_begin)
    run2._r.append(instr)
    run2._r.append(fld_end)
    set_run_font(run2, size=9, color=(0x98, 0xA2, 0xB3))
    run3 = p.add_run(" 页")
    set_run_font(run3, size=9, color=(0x98, 0xA2, 0xB3))


def convert():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    doc = Document()

    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    section.top_margin = section.bottom_margin = Cm(2.5)
    section.left_margin = section.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(11)
    normal.element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), BODY_FONT)

    add_page_number(section)

    table_buf = []
    in_code = False
    code_buf = []

    def flush_table():
        nonlocal table_buf
        if table_buf:
            add_table(doc, table_buf)
            table_buf = []

    for raw in lines:
        line = raw.rstrip()
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_table()
            if in_code:
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Cm(0.6)
                p.paragraph_format.space_after = Pt(8)
                run = p.add_run("\n".join(code_buf))
                set_run_font(run, size=9, mono=True, color=(0x33, 0x3D, 0x4D))
                code_buf = []
                in_code = False
            else:
                in_code = True
            continue

        if in_code:
            code_buf.append(line)
            continue

        if stripped.startswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            table_buf.append(cells)
            continue
        flush_table()

        if not stripped or stripped == "---":
            continue

        if stripped.startswith("# "):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(stripped[2:])
            set_run_font(run, name=HEAD_FONT, size=20, bold=True, color=(0x0E, 0x3D, 0x7E))
            continue

        if stripped.startswith("## "):
            add_heading(doc, stripped[3:], 1)
            continue

        if stripped.startswith("### "):
            add_heading(doc, stripped[4:], 2)
            continue

        if stripped.startswith("> "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.line_spacing = 1.3
            p.paragraph_format.space_after = Pt(4)
            add_inline(p, stripped[2:], size=10, color=(0x66, 0x70, 0x85))
            for run in p.runs:
                run.italic = True
            continue

        if re.match(r"^[-*] ", stripped):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.line_spacing = 1.4
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, stripped[2:])
            continue

        m_num = re.match(r"^(\d+)\. (.+)", stripped)
        if m_num:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.74)
            p.paragraph_format.first_line_indent = Cm(-0.74)
            p.paragraph_format.line_spacing = 1.4
            p.paragraph_format.space_after = Pt(3)
            add_inline(p, f"{m_num.group(1)}. {m_num.group(2)}")
            continue

        # 普通段落：转换链接标记
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1（\2）", stripped)
        text = re.sub(r"<(https?://[^>]+)>", r"\1", text)
        add_body(doc, text)

    flush_table()
    doc.save(OUT)
    print(f"已生成：{OUT}")


if __name__ == "__main__":
    convert()
