"""项目级通用 Word 研报核对与渲染脚本，适用于任意板块或专题的单篇报告。"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import unquote

import docx


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve_word_path(topic_dir: Path, explicit_word: str | None) -> Path:
    if explicit_word:
        p = Path(explicit_word).resolve()
        if not p.is_file():
            raise FileNotFoundError(f"指定的 Word 文件不存在: {p}")
        return p
    cfg_path = topic_dir / "研究配置.json"
    if cfg_path.is_file():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        fw = cfg.get("final_word")
        if fw:
            cand = (topic_dir / fw).resolve()
            if cand.is_file():
                return cand
    local_docs = sorted(topic_dir.glob("*.docx"))
    if len(local_docs) == 1:
        return local_docs[0].resolve()
    raise FileNotFoundError(f"未能自动定位待核对 Word，请传入 --word。目录: {topic_dir}")


def check_fonts(word_path: Path) -> dict[str, list[str]]:
    font_map: dict[str, list[str]] = {}
    with zipfile.ZipFile(word_path) as arch:
        bad = arch.testzip()
        if bad is not None:
            raise ValueError(f"Word 压缩包损坏: {bad}")
        xml_targets = [
            name for name in arch.namelist()
            if name == "word/document.xml"
            or re.fullmatch(r"word/(header|footer)\d*\.xml", name)
        ]
        for name in xml_targets:
            content = arch.read(name).decode("utf-8", errors="ignore")
            fonts = sorted(set(re.findall(r'w:(?:ascii|eastAsia|hAnsi)="([^"]+)"', content)))
            font_map[name] = fonts
            if fonts and set(fonts) != {"SimSun"}:
                raise AssertionError(f"检测到非宋体声明 ({name}): {fonts}")
    return font_map


def check_tables_and_links(word_path: Path, topic_dir: Path) -> tuple[int, int, int, list[str]]:
    doc = docx.Document(word_path)
    heading1_count = sum(1 for p in doc.paragraphs if p.style and p.style.name == "Heading 1")
    content_json = topic_dir / "正文结构.json"
    if content_json.is_file():
        blocks = json.loads(content_json.read_text(encoding="utf-8-sig")).get("blocks", [])
        expected_tables = [b for b in blocks if b.get("type") == "table"]
        if len(doc.tables) != len(expected_tables):
            raise AssertionError(f"表格数量不一致: Word={len(doc.tables)}, JSON={len(expected_tables)}")
        for tb, spec in zip(doc.tables, expected_tables):
            actual = [[c.text for c in row.cells] for row in tb.rows]
            expected = [spec["headers"], *spec["rows"]]
            if actual != expected:
                raise AssertionError(f"表格内容不一致: {spec.get('title', '未命名表格')}")

    links = [unquote(r.target_ref) for r in doc.part.rels.values() if r.is_external]
    broken_links = []
    for link in links:
        if link.startswith(("http://", "https://", "mailto:")):
            continue
        target = (word_path.parent / link).resolve()
        if not target.exists():
            broken_links.append(link)
    if broken_links:
        raise AssertionError(f"存在失效相对链接: {broken_links}")
    return heading1_count, len(doc.tables), len(links), links


def render_pages(word_path: Path, topic_dir: Path, preview_name: str) -> list[int]:
    import pypdfium2 as pdf
    from PIL import Image, ImageDraw

    soffice = shutil.which("soffice.com") or shutil.which("soffice")
    if not soffice:
        raise RuntimeError("未找到 LibreOffice (soffice.com / soffice)，无法渲染 PDF")

    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        subprocess.run(
            [
                soffice,
                "-env:UserInstallation=" + (tdir / "lo").as_uri(),
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                tmp,
                str(word_path),
            ],
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            capture_output=True,
            timeout=150,
            check=True,
        )
        pdf_bytes = (tdir / f"{word_path.stem}.pdf").read_bytes()

    char_counts: list[int] = []
    imgs = []
    with pdf.PdfDocument(pdf_bytes) as pdf_doc:
        for idx, page in enumerate(pdf_doc, start=1):
            tp = page.get_textpage()
            char_counts.append(len(tp.get_text_range()))
            tp.close()
            im = page.render(scale=0.35).to_pil().convert("RGB")
            ImageDraw.Draw(im).text((4, 4), f"P{idx}", fill="red")
            imgs.append(im)
            page.close()

    (topic_dir / "分页.json").write_text(json.dumps(char_counts, ensure_ascii=False), encoding="utf-8")
    if imgs:
        cols = min(4, len(imgs))
        rows = (len(imgs) + cols - 1) // cols
        w, h = imgs[0].size
        grid = Image.new("RGB", ((w + 4) * cols, (h + 4) * rows), "#aaaaaa")
        for i, im in enumerate(imgs):
            grid.paste(im, ((i % cols) * (w + 4), (i // cols) * (h + 4)))
        grid.save(topic_dir / preview_name, quality=90)
    return char_counts


def main() -> None:
    parser = argparse.ArgumentParser(description="核对任意研究主题的 Word 报告（宋体、原生表格、链接与可选逐页渲染）")
    parser.add_argument("--topic-dir", required=True, help="主题底稿目录（如 研究底稿/00_宏观与市场/01_本轮加息周期持续多久）")
    parser.add_argument("--word", help="待核对 Word 路径（默认按研究配置.json 或底稿内候选稿自动定位）")
    parser.add_argument("--render", action="store_true", help="调用 LibreOffice 转 PDF 并生成分页.json 与检查用临时预览.jpg")
    parser.add_argument("--min-chars", type=int, default=80, help="渲染时单页最少字符提示阈值，默认80")
    args = parser.parse_args()

    topic_dir = Path(args.topic_dir).resolve()
    if not topic_dir.is_dir():
        raise FileNotFoundError(f"主题底稿目录不存在: {topic_dir}")

    word_path = resolve_word_path(topic_dir, args.word)
    font_map = check_fonts(word_path)
    h1_count, table_count, link_count, _ = check_tables_and_links(word_path, topic_dir)
    result = {
        "word": str(word_path),
        "sha256": sha256_file(word_path),
        "heading1_count": h1_count,
        "table_count": table_count,
        "link_count": link_count,
        "fonts_checked": list(font_map.keys()),
    }
    if args.render:
        counts = render_pages(word_path, topic_dir, "检查用临时预览.jpg")
        result["pages"] = len(counts)
        result["page_chars"] = counts
        result["low_char_pages"] = [i + 1 for i, c in enumerate(counts) if c < args.min_chars]
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
