"""Generate single-column research reports for 狂狮怒罡."""
from __future__ import annotations

import argparse
from io import BytesIO
import json
from pathlib import Path
import re
from shutil import copy2
from zipfile import ZIP_DEFLATED, ZipFile
from lxml import etree

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "资源"
LION = ASSETS / "狂狮怒罡_狮子图标.png"
PAGE_FRAME = ASSETS / "黑金页框.png"
BLACK = "111111"
GOLD = "8F763D"
GRAY = "666666"
PALE = "F5F4F0"
BODY_FONT = "SimSun"
HEADING_FONT = "SimSun"
WORD_DOCUMENT_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
WORD_TEMPLATE_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml"


def normalize_font_references(document):
    """Remove inherited theme references that can override explicit SimSun fonts."""
    for part in document.part.package.parts:
        if not str(part.partname).startswith("/word/") or not str(part.partname).endswith(".xml"):
            continue
        root = part._element if hasattr(part, "_element") else etree.fromstring(part.blob)
        for fonts in root.iter(qn("w:rFonts")):
            for name in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme", "csTheme"):
                fonts.attrib.pop(qn("w:" + name), None)
            for name in ("ascii", "hAnsi", "eastAsia", "cs"):
                fonts.set(qn("w:" + name), "SimSun")
        if not hasattr(part, "_element"):
            part._blob = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def format_font(run, size=None, bold=None, color=None, chinese_font=None):
    run.font.name = "SimSun"
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    properties = run._element.get_or_add_rPr()
    fonts = properties.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        properties.insert(0, fonts)
    fonts.set(qn("w:eastAsia"), chinese_font or BODY_FONT)
    fonts.set(qn("w:ascii"), "SimSun")
    fonts.set(qn("w:hAnsi"), "SimSun")


def set_style(document, name, size, chinese_font=BODY_FONT, bold=False, color=BLACK):
    styles = document.styles
    style = styles[name] if name in styles else styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = "SimSun"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor.from_string(color)
    fonts = style._element.get_or_add_rPr().rFonts
    fonts.set(qn("w:eastAsia"), chinese_font)
    fonts.set(qn("w:ascii"), "SimSun")
    fonts.set(qn("w:hAnsi"), "SimSun")
    style.paragraph_format.widow_control = True
    return style


def suppress_paragraph_border(paragraph):
    properties = paragraph._p.get_or_add_pPr()
    existing = properties.find(qn("w:pBdr"))
    if existing is not None:
        properties.remove(existing)
    borders = OxmlElement("w:pBdr")
    for edge in ("top", "left", "bottom", "right", "between"):
        border = OxmlElement("w:" + edge)
        border.set(qn("w:val"), "nil")
        borders.append(border)
    properties.append(borders)


def add_field(paragraph, instruction):
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), instruction)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    for name in ("ascii", "hAnsi", "eastAsia"):
        fonts.set(qn("w:" + name), "SimSun")
    properties.append(fonts)
    color = OxmlElement("w:color")
    color.set(qn("w:val"), GOLD)
    properties.append(color)
    size = OxmlElement("w:sz")
    size.set(qn("w:val"), "18")
    properties.append(size)
    run.append(properties)
    value = OxmlElement("w:t")
    value.text = "1"
    run.append(value)
    field.append(run)
    paragraph._p.append(field)


def add_page_frame(paragraph):
    """Place the decorative frame behind text, fixed to the A4 page."""
    inline = paragraph.add_run().add_picture(str(PAGE_FRAME), width=Cm(21), height=Cm(29.7))._inline
    inline.docPr.set("name", "狂狮怒罡黑金页框")
    inline.docPr.set("descr", "四周暖灰金底、暗金边线与黑色收边；正文区域透明")
    anchor = OxmlElement("wp:anchor")
    for key, value in {
        "distT": "0", "distB": "0", "distL": "0", "distR": "0",
        "simplePos": "0", "relativeHeight": "0", "behindDoc": "1",
        "locked": "1", "layoutInCell": "1", "allowOverlap": "1",
    }.items():
        anchor.set(key, value)
    point = OxmlElement("wp:simplePos")
    point.set("x", "0")
    point.set("y", "0")
    anchor.append(point)
    for direction in ("H", "V"):
        position = OxmlElement("wp:position" + direction)
        position.set("relativeFrom", "page")
        offset = OxmlElement("wp:posOffset")
        offset.text = "0"
        position.append(offset)
        anchor.append(position)
    anchor.append(inline.extent)
    wrap = OxmlElement("wp:wrapNone")
    anchor.append(wrap)
    anchor.append(inline.docPr)
    frame_properties = inline.find(qn("wp:cNvGraphicFramePr"))
    if frame_properties is not None:
        anchor.append(frame_properties)
    anchor.append(inline.graphic)
    inline.getparent().replace(inline, anchor)


def add_brand_icon(paragraph, width_cm):
    picture = paragraph.add_run().add_picture(str(LION), width=Cm(width_cm))
    picture._inline.docPr.set("name", "狂狮怒罡狮子图标")
    picture._inline.docPr.set("descr", "黑色与暗金色的正面狮首，狂狮怒罡个人标识")
    return picture


def create_base_document():
    document = Document()
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.25)
    section.right_margin = Cm(2.25)
    section.header_distance = Cm(0.90)
    section.footer_distance = Cm(0.8)
    section.different_first_page_header_footer = True
    columns = section._sectPr.find(qn("w:cols"))
    columns.set(qn("w:num"), "1")

    normal = set_style(document, "Normal", 11)
    normal.paragraph_format.line_spacing = 1.38
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.first_line_indent = Cm(0.77)

    title = set_style(document, "Title", 24, HEADING_FONT, True)
    title.paragraph_format.line_spacing = 1.2
    title.paragraph_format.space_before = Pt(12)
    title.paragraph_format.space_after = Pt(10)
    title.paragraph_format.first_line_indent = Cm(0)
    title.paragraph_format.keep_with_next = True

    for name, size in (("Heading 1", 15), ("Heading 2", 12.5)):
        style = set_style(document, name, size, HEADING_FONT, True)
        style.paragraph_format.first_line_indent = Cm(0)
        style.paragraph_format.space_before = Pt(16)
        style.paragraph_format.space_after = Pt(8)
        style.paragraph_format.keep_with_next = True

    for name, size, face, bold, color in (
        ("Account", 15, HEADING_FONT, True, BLACK),
        ("Research Label", 9, HEADING_FONT, False, GOLD),
        ("Report Metadata", 9, BODY_FONT, False, GRAY),
        ("Figure Caption", 9, BODY_FONT, False, GRAY),
        ("Table Caption", 10.5, HEADING_FONT, True, BLACK),
        ("Source Note", 9, BODY_FONT, False, GRAY),
        ("Report Equation", 10, BODY_FONT, False, BLACK),
    ):
        style = set_style(document, name, size, face, bold, color)
        style.paragraph_format.first_line_indent = Cm(0)
        style.paragraph_format.line_spacing = 1.18
        style.paragraph_format.space_after = Pt(5)

    for name in ("Account", "Research Label", "Table Caption"):
        document.styles[name].paragraph_format.keep_with_next = True
    document.styles["Table Caption"].paragraph_format.space_before = Pt(7)
    document.styles["Figure Caption"].paragraph_format.space_after = Pt(9)
    document.styles["Report Equation"].paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.styles["Source Note"].paragraph_format.space_after = Pt(3)

    for header, show_brand in ((section.header, True), (section.first_page_header, False)):
        paragraph = header.paragraphs[0]
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.line_spacing = 1
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        suppress_paragraph_border(paragraph)
        add_page_frame(paragraph)
        if show_brand:
            add_brand_icon(paragraph, 0.62)
            format_font(paragraph.add_run("  狂狮怒罡"), 8.5, True, BLACK, HEADING_FONT)
            format_font(paragraph.add_run("  /  美股研究"), 8, False, GOLD, HEADING_FONT)

    for footer in (section.footer, section.first_page_footer):
        paragraph = footer.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.space_after = Pt(0)
        format_font(paragraph.add_run("狂狮怒罡   ·   "), 8, False, GRAY, HEADING_FONT)
        add_field(paragraph, "PAGE")
        format_font(paragraph.add_run(" / "), 9, False, GOLD)
        add_field(paragraph, "NUMPAGES")

    for node in document.styles._element.xpath(".//w:pBdr"):
        node.getparent().remove(node)
    document.core_properties.author = "狂狮怒罡"
    document.core_properties.last_modified_by = "狂狮怒罡"
    return document


def rewrite_content_type(binary, original_type, new_type):
    output = BytesIO()
    with ZipFile(BytesIO(binary)) as source, ZipFile(output, "w", ZIP_DEFLATED) as target:
        for info in source.infolist():
            data = source.read(info.filename)
            if info.filename == "[Content_Types].xml":
                data = data.replace(original_type.encode("utf-8"), new_type.encode("utf-8"))
            target.writestr(info, data)
    return output.getvalue()


def save_template(path):
    document = create_base_document()
    add_front_matter(document, "研究主题", "深度研究｜研究类型与资料截止日期")
    document.add_paragraph("开篇写本篇研究最重要的判断及依据。", style="Normal")
    document.add_paragraph("研究框架与研究逻辑", style="Heading 1")
    document.add_paragraph("说明本篇要回答的问题、所选方法和各部分怎样共同支持判断。复杂长文独立说明，集中的专题可用开篇段落解释。不强制五方面，不固定章节数量。", style="Normal")
    document.add_paragraph("先检查哪些事实，以及它们留下什么需要继续判断的问题。", style="Normal")
    document.add_paragraph("↓", style="Report Equation")
    document.add_paragraph("再用哪些证据检验解释，最后说明判断及其适用条件。", style="Normal")
    document.add_paragraph("与研究框架对应的正文标题", style="Heading 1")
    document.add_paragraph("按开篇顺序展开论证，交代各部分的关系和证据对判断的影响。相关图表在对应文字之后整宽排入。", style="Normal")
    add_table(document, {
        "title": "表1 数据表",
        "headers": ["比较项目", "观察值", "数据期间"],
        "rows": [["填写项目", "填写数值", "填写期间"]],
        "widths": [6.5, 4.0, 6.0],
    })
    document.add_paragraph("资料来源", style="Heading 1")
    document.add_paragraph("填写具体来源及链接。", style="Source Note")
    document.core_properties.title = "狂狮怒罡研报模板"
    output = BytesIO()
    normalize_font_references(document)
    document.save(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(rewrite_content_type(output.getvalue(), WORD_DOCUMENT_TYPE, WORD_TEMPLATE_TYPE))


def load_template(path):
    document = Document(BytesIO(rewrite_content_type(path.read_bytes(), WORD_TEMPLATE_TYPE, WORD_DOCUMENT_TYPE)))
    body = document._element.body
    for element in list(body):
        if element.tag != qn("w:sectPr"):
            body.remove(element)
    return document


def add_front_matter(document, title, metadata=""):
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.line_spacing = 1
    paragraph.paragraph_format.keep_with_next = True
    add_brand_icon(paragraph, 1.25)
    paragraph = document.add_paragraph("狂狮怒罡", style="Account")
    paragraph.paragraph_format.space_after = Pt(3)
    document.add_paragraph("美股研究", style="Research Label")
    paragraph = document.add_paragraph(title, style="Title")
    suppress_paragraph_border(paragraph)
    if metadata:
        paragraph = document.add_paragraph(metadata, style="Report Metadata")
        paragraph.paragraph_format.space_after = Pt(12)
        paragraph.paragraph_format.keep_with_next = True


def add_hyperlink(paragraph, label, url, color=GOLD):
    relation = paragraph.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), relation)
    run = OxmlElement("w:r")
    properties = OxmlElement("w:rPr")
    fonts = OxmlElement("w:rFonts")
    for name in ("ascii", "hAnsi", "eastAsia"):
        fonts.set(qn("w:" + name), "SimSun")
    properties.append(fonts)
    for name, value in (("color", color), ("sz", "18")):
        node = OxmlElement("w:" + name)
        node.set(qn("w:val"), value)
        properties.append(node)
    run.append(properties)
    node = OxmlElement("w:t")
    node.text = label
    run.append(node)
    link.append(run)
    paragraph._p.append(link)


def add_paragraph(document, text, source=False):
    paragraph = document.add_paragraph(style="Source Note" if source else "Normal")
    position = 0
    for match in re.finditer(r"\[([^\]]+)\]\((https?://[^)]+)\)", text):
        paragraph.add_run(text[position:match.start()])
        add_hyperlink(paragraph, match.group(1), match.group(2))
        position = match.end()
    paragraph.add_run(text[position:])
    return paragraph


def add_table(document, block):
    headers = block["headers"]
    rows = block["rows"]
    if not headers or any(len(row) != len(headers) for row in rows):
        raise ValueError("表头与数据列数不一致")
    caption = document.add_paragraph(block.get("title", ""), style="Table Caption")
    caption.paragraph_format.page_break_before = bool(block.get("page_break_before", False))
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    total_width = 16.5
    original = block.get("widths") or [1] * len(headers)
    if len(original) != len(headers) or any(value <= 0 for value in original):
        raise ValueError("表格列宽无效")
    widths = [value * total_width / sum(original) for value in original]
    for column, width in zip(table.columns, widths):
        column.width = Cm(width)
    properties = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement("w:" + edge)
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), "4")
        border.set(qn("w:color"), "D9D9D9")
        borders.append(border)
    properties.append(borders)
    margins = OxmlElement("w:tblCellMar")
    for edge in ("top", "bottom", "left", "right"):
        margin = OxmlElement("w:" + edge)
        margin.set(qn("w:w"), "90")
        margin.set(qn("w:type"), "dxa")
        margins.append(margin)
    properties.append(margins)
    repeat_header = OxmlElement("w:tblHeader")
    table.rows[0]._tr.get_or_add_trPr().append(repeat_header)

    for index, values in enumerate([headers] + rows):
        row = table.rows[0] if index == 0 else table.add_row()
        no_split = OxmlElement("w:cantSplit")
        row._tr.get_or_add_trPr().append(no_split)
        for column_index, (cell, value) in enumerate(zip(row.cells, values)):
            cell.width = Cm(widths[column_index])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.first_line_indent = Cm(0)
            paragraph.paragraph_format.line_spacing = 1.15
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.keep_with_next = (
                index < len(rows) if block.get("keep_rows_together") else index == 0
            )
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if column_index == 0 and not re.match(r"^\d{4}-\d{2}-\d{2}", str(value)):
                paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
            run = paragraph.add_run(str(value))
            format_font(run, 9.5, index == 0, "FFFFFF" if index == 0 else BLACK)
            shade = OxmlElement("w:shd")
            shade.set(qn("w:fill"), "242424" if index == 0 else ("FFFFFF" if index % 2 else PALE))
            cell._tc.get_or_add_tcPr().append(shade)
    spacer = document.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 0.6
    spacer.paragraph_format.first_line_indent = Cm(0)
    return table


def add_figure(document, block, root, image_directory=None):
    relative = Path(block["file"])
    image_path = image_directory / relative.name if image_directory else root / relative
    if not image_path.is_file():
        raise FileNotFoundError(image_path)
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(3)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture = paragraph.add_run().add_picture(str(image_path), width=Cm(16.5))
    picture._inline.docPr.set("descr", block.get("caption", ""))
    document.add_paragraph(block.get("caption", ""), style="Figure Caption")


def generate_report(content, root, output_path, template_path, image_directory=None):
    document = load_template(template_path)
    blocks = list(content["blocks"])
    metadata = content.get("metadata", "")
    if not metadata and blocks and blocks[0]["type"] == "paragraph":
        candidate = blocks[0].get("text", "")
        if "数据截至" in candidate or "资料截止" in candidate:
            metadata = candidate
            blocks.pop(0)
    add_front_matter(document, content.get("display_title", content["title"]), metadata)
    source_section = False
    for block in blocks:
        kind = block["type"]
        if kind == "heading":
            source_section = block["text"] == "资料来源"
            level = block.get("level", 1)
            if level not in (1, 2):
                raise ValueError("标题级别应为1或2")
            document.add_paragraph(block["text"], style=f"Heading {level}")
        elif kind == "paragraph":
            add_paragraph(document, block["text"], source_section)
        elif kind == "formula":
            paragraph = document.add_paragraph(block["text"], style="Report Equation")
            paragraph.paragraph_format.space_after = Pt(5)
            if block["text"] == "↓":
                paragraph.paragraph_format.keep_with_next = True
        elif kind == "figure":
            add_figure(document, block, root, image_directory)
        elif kind == "table":
            add_table(document, block)
        else:
            raise ValueError("未知正文块类型 " + kind)
    document.core_properties.title = content["title"]
    document.core_properties.subject = "美股研究"
    document.core_properties.author = "狂狮怒罡"
    document.core_properties.last_modified_by = "狂狮怒罡"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    normalize_font_references(document)
    document.save(output_path)
    resource_folder = output_path.parent / "品牌资源"
    resource_folder.mkdir(exist_ok=True)
    for resource in (LION, PAGE_FRAME):
        if resource.resolve() != (resource_folder / resource.name).resolve():
            copy2(resource, resource_folder / resource.name)
    return document


def main():
    parser = argparse.ArgumentParser(description="生成狂狮怒罡黑白暗金单栏研报")
    parser.add_argument("--create-template", action="store_true")
    parser.add_argument("--content", type=Path)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--image-dir", type=Path)
    parser.add_argument("--template", type=Path, default=HERE / "狂狮怒罡_研报模板.dotx")
    args = parser.parse_args()
    if args.create_template:
        save_template(args.template)
        print("模板已生成", args.template)
        return
    if not args.content or not args.root or not args.output:
        parser.error("生成报告需要 --content、--root 和 --output")
    content = json.loads(args.content.read_text("utf-8"))
    document = generate_report(content, args.root, args.output, args.template, args.image_dir)
    print("报告已生成", args.output)
    print("表格", len(document.tables), "图片", len(document.inline_shapes))


if __name__ == "__main__":
    main()
