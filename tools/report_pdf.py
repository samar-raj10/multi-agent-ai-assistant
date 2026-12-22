import os
from pathlib import Path

from fpdf import FPDF, FontFace
from markdown_it import MarkdownIt
from markdown_it.token import Token

_MARKDOWN = (
    MarkdownIt("commonmark", {"html": False})
    .enable("table")
    .enable("strikethrough")
)


def _table_cell_text(children: list[Token] | None) -> str:
    parts: list[str] = []
    links: list[tuple[str, int]] = []

    for child in children or []:
        if child.type == "link_open":
            links.append((child.attrGet("href") or "", len(parts)))
        elif child.type == "link_close" and links:
            url, start = links.pop()
            label = "".join(parts[start:])
            if url and url != label:
                parts.append(f" ({url})")
        elif child.type in {"text", "code_inline", "image"}:
            parts.append(child.content)
        elif child.type in {"softbreak", "hardbreak"}:
            parts.append(" ")

    return "".join(parts)


def _markdown_to_html(report: str) -> str:
    tokens = _MARKDOWN.parse(report)
    in_table = False

    for token in tokens:
        if token.type == "table_open":
            in_table = True
        elif token.type == "table_close":
            in_table = False
        elif in_table and token.type == "inline":
            token.children = [
                Token(
                    type="text",
                    tag="",
                    nesting=0,
                    content=_table_cell_text(token.children),
                )
            ]

    return _MARKDOWN.renderer.render(tokens, _MARKDOWN.options, {})


def _register_report_font(pdf: FPDF) -> str:
    font_candidates = [
        (
            Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
            {
                "": "arial.ttf",
                "B": "arialbd.ttf",
                "I": "ariali.ttf",
                "BI": "arialbi.ttf",
            },
        ),
        (
            Path("/usr/share/fonts/truetype/dejavu"),
            {
                "": "DejaVuSans.ttf",
                "B": "DejaVuSans-Bold.ttf",
                "I": "DejaVuSans-Oblique.ttf",
                "BI": "DejaVuSans-BoldOblique.ttf",
            },
        ),
        (
            Path("/usr/share/fonts/truetype/liberation2"),
            {
                "": "LiberationSans-Regular.ttf",
                "B": "LiberationSans-Bold.ttf",
                "I": "LiberationSans-Italic.ttf",
                "BI": "LiberationSans-BoldItalic.ttf",
            },
        ),
    ]

    for font_directory, font_files in font_candidates:
        paths = {
            style: font_directory / filename
            for style, filename in font_files.items()
        }
        if all(path.is_file() for path in paths.values()):
            for style, path in paths.items():
                pdf.add_font("ReportSans", style, fname=path)
            return "ReportSans"

    raise RuntimeError(
        "PDF export requires Arial or DejaVu Sans fonts to be installed."
    )


def report_to_pdf(report: str) -> bytes:
    """Render a Markdown research report as a downloadable PDF."""
    pdf = FPDF(format="A4")
    pdf.set_margins(18, 18, 18)
    pdf.set_auto_page_break(auto=True, margin=18)
    font_family = _register_report_font(pdf)
    pdf.add_page()
    pdf.set_title("Research Report")

    pdf.write_html(
        _markdown_to_html(report),
        font_family=font_family,
        table_line_separators=True,
        tag_styles={
            "h1": FontFace(color="#1F4E79", size_pt=22),
            "h2": FontFace(color="#1F4E79", size_pt=17),
            "h3": FontFace(color="#365F78", size_pt=14),
        },
    )

    output = pdf.output()
    if output is None:
        raise RuntimeError("PDF generation did not produce output.")
    return bytes(output)
