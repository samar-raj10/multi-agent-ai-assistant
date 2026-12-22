from tools.report_pdf import report_to_pdf


def test_report_to_pdf_renders_markdown_content():
    report = """# Research Report

## Findings

This paragraph contains an em dash — and **bold text**.

| Topic | Evidence |
| --- | --- |
| Example | A supporting **detail** with a [source](https://example.com). |
"""

    pdf = report_to_pdf(report)

    assert pdf.startswith(b"%PDF-")
    assert len(pdf) > 1000
