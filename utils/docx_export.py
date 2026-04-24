"""Экспорт финальной статьи в .docx без внешних зависимостей.

Модуль использует минимальный Office Open XML через стандартную библиотеку Python,
поэтому не требует python-docx и не нарушает исходный список зависимостей проекта.
"""

from __future__ import annotations

import re
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Iterable
from xml.sax.saxutils import escape


INVALID_FILENAME_CHARS = r'[^a-zA-Zа-яА-ЯёЁ0-9._ -]+'


def slugify_filename(text: str, max_length: int = 60) -> str:
    """Делает безопасное имя файла из темы статьи."""
    cleaned = re.sub(INVALID_FILENAME_CHARS, "", text).strip().replace(" ", "_")
    cleaned = re.sub(r"_+", "_", cleaned)
    return cleaned[:max_length] or "article"


def _paragraph_xml(text: str, style: str | None = None) -> str:
    text = escape(text)
    style_xml = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"""
    <w:p>
      {style_xml}
      <w:r>
        <w:t xml:space="preserve">{text}</w:t>
      </w:r>
    </w:p>
    """.strip()


def _split_markdown_article(markdown_text: str) -> Iterable[str]:
    """Возвращает строки статьи, сохраняя заголовки markdown."""
    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if line:
            yield line


def _document_body(article_markdown: str, topic: str, status: str, revision_count: int) -> str:
    parts: list[str] = []

    parts.append(_paragraph_xml(topic, "Title"))
    parts.append(_paragraph_xml(f"Статус проверки: {status}", "Subtitle"))
    parts.append(_paragraph_xml(f"Количество ревизий: {revision_count}", "Subtitle"))
    parts.append(_paragraph_xml(f"Дата экспорта: {datetime.now().strftime('%d.%m.%Y %H:%M')}", "Subtitle"))

    for line in _split_markdown_article(article_markdown):
        if line.startswith("# "):
            parts.append(_paragraph_xml(line.removeprefix("# ").strip(), "Heading1"))
        elif line.startswith("## "):
            parts.append(_paragraph_xml(line.removeprefix("## ").strip(), "Heading2"))
        elif line.startswith("### "):
            parts.append(_paragraph_xml(line.removeprefix("### ").strip(), "Heading3"))
        else:
            parts.append(_paragraph_xml(line, None))

    return "\n".join(parts)


def export_article_to_docx(
    *,
    article_markdown: str,
    topic: str,
    status: str,
    revision_count: int,
    output_dir: str | Path = "outputs",
) -> Path:
    """Создаёт .docx с финальной статьёй и возвращает путь к файлу."""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    file_name = f"{slugify_filename(topic)}.docx"
    docx_path = output_path / file_name

    body_xml = _document_body(article_markdown, topic, status, revision_count)

    document_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body>
    {body_xml}
    <w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/>
    </w:sectPr>
  </w:body>
</w:document>
""".strip()

    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:qFormat/>
    <w:pPr><w:spacing w:after="160" w:line="276" w:lineRule="auto"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/><w:sz w:val="24"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Title">
    <w:name w:val="Title"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr><w:spacing w:after="240"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="36"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Subtitle">
    <w:name w:val="Subtitle"/>
    <w:basedOn w:val="Normal"/>
    <w:qFormat/>
    <w:pPr><w:spacing w:after="80"/></w:pPr>
    <w:rPr><w:i/><w:sz w:val="20"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:qFormat/>
    <w:pPr><w:spacing w:before="240" w:after="160"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="32"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:qFormat/>
    <w:pPr><w:spacing w:before="200" w:after="120"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="28"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading3">
    <w:name w:val="heading 3"/>
    <w:basedOn w:val="Normal"/>
    <w:next w:val="Normal"/>
    <w:qFormat/>
    <w:pPr><w:spacing w:before="160" w:after="100"/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="26"/></w:rPr>
  </w:style>
</w:styles>
""".strip()

    content_types_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>
""".strip()

    rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
""".strip()

    document_rels_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>
""".strip()

    with zipfile.ZipFile(docx_path, "w", compression=zipfile.ZIP_DEFLATED) as docx:
        docx.writestr("[Content_Types].xml", content_types_xml)
        docx.writestr("_rels/.rels", rels_xml)
        docx.writestr("word/document.xml", document_xml)
        docx.writestr("word/styles.xml", styles_xml)
        docx.writestr("word/_rels/document.xml.rels", document_rels_xml)

    return docx_path
