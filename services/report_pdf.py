from __future__ import annotations

from html import escape
from io import BytesIO
import math
from pathlib import Path
from typing import Any

import reportlab
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


_NAVY = colors.HexColor("#11172A")
_PURPLE = colors.HexColor("#7557D9")
_MUTED = colors.HexColor("#667085")
_BORDER = colors.HexColor("#D9DEEC")


def _text(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _paragraph(value: Any, style: ParagraphStyle) -> Paragraph:
    return Paragraph(escape(_text(value)).replace("\n", "<br/>") or "Not provided", style)


def _score_text(value: Any, maximum: float, suffix: str) -> str:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(float(value))
        or not 0 <= float(value) <= maximum
    ):
        return "Not available"
    return f"{value:.2f}{suffix}"


def _count_text(value: Any) -> str:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        return "Not available"
    return str(value)


def _draw_page_number(canvas: Any, document: Any) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(_MUTED)
    canvas.drawRightString(200 * mm, 12 * mm, f"Page {document.page}")
    canvas.restoreState()


def build_interview_report_pdf(report_data: dict[str, Any]) -> bytes:
    buffer = BytesIO()
    vera_path = Path(reportlab.__file__).resolve().parent / "fonts" / "Vera.ttf"
    body_font = "Helvetica"
    bold_font = "Helvetica-Bold"
    if vera_path.is_file():
        pdfmetrics.registerFont(TTFont("AIReport", str(vera_path)))
        body_font = "AIReport"

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=20 * mm,
        title="AI Interview Report",
        author="AI Interviewer",
    )
    base = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=base["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        leading=29,
        textColor=_NAVY,
        alignment=TA_CENTER,
        spaceAfter=5 * mm,
    )
    heading_style = ParagraphStyle(
        "ReportSection",
        parent=base["Heading2"],
        fontName=bold_font,
        fontSize=13,
        leading=17,
        textColor=_PURPLE,
        spaceBefore=5 * mm,
        spaceAfter=2 * mm,
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=base["BodyText"],
        fontName=body_font,
        fontSize=9,
        leading=13,
        textColor=_NAVY,
        spaceAfter=2 * mm,
    )
    small_style = ParagraphStyle(
        "ReportSmall",
        parent=body_style,
        fontSize=8,
        leading=11,
        textColor=_MUTED,
    )

    story: list[Any] = [
        Paragraph("AI Interview Report", title_style),
        _paragraph(
            f"{_text(report_data.get('candidate_name'))} · "
            f"{_text(report_data.get('target_role'))}",
            ParagraphStyle(
                "ReportSubTitle",
                parent=body_style,
                alignment=TA_CENTER,
                fontSize=11,
                textColor=_MUTED,
                spaceAfter=2 * mm,
            ),
        ),
        _paragraph(
            f"Interview date: {_text(report_data.get('interview_date'))} "
            "| Interview type: AI Video Interview",
            small_style,
        ),
        Spacer(1, 4 * mm),
    ]

    overall_score = report_data.get("overall_score")
    score_label = _score_text(overall_score, 100, "%")
    summary_rows = [
        ["Overall practice score", "Evaluated answers", "Unavailable answers"],
        [
            score_label,
            _count_text(report_data.get("evaluated_count", 0)),
            _count_text(report_data.get("unavailable_count", 0)),
        ],
    ]
    summary_table = Table(summary_rows, colWidths=[58 * mm, 58 * mm, 58 * mm])
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), _NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F2F4FA")),
                ("TEXTCOLOR", (0, 1), (-1, 1), _NAVY),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, 1), (-1, 1), body_font),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("BOX", (0, 0), (-1, -1), 0.5, _BORDER),
                ("INNERGRID", (0, 0), (-1, -1), 0.4, _BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.extend(
        [
            summary_table,
            Spacer(1, 3 * mm),
            _paragraph(report_data.get("performance_summary"), body_style),
        ]
    )

    sections = report_data.get("analysis_sections")
    if isinstance(sections, dict):
        for heading, items in sections.items():
            story.append(Paragraph(escape(_text(heading)), heading_style))
            if isinstance(items, list) and items:
                story.extend(
                    _paragraph(f"- {item}", body_style)
                    for item in items
                    if _text(item)
                )
            else:
                story.append(_paragraph("No information was returned.", small_style))

    questions = report_data.get("questions")
    if isinstance(questions, list) and questions:
        story.append(PageBreak())
        story.append(Paragraph("Question-wise evaluation", heading_style))
        for index, item in enumerate(questions, start=1):
            if not isinstance(item, dict):
                continue
            block: list[Any] = [
                Paragraph(
                    f"{index}. {_text(item.get('question')) or 'Question not available'}",
                    heading_style,
                ),
                Paragraph("<b>Candidate answer</b>", body_style),
                _paragraph(item.get("answer"), body_style),
            ]
            score = item.get("score")
            score_text = _score_text(score, 5, " / 5")
            block.append(_paragraph(f"Question score: {score_text}", body_style))
            dimensions = item.get("dimensions")
            if isinstance(dimensions, dict) and dimensions:
                block.append(Paragraph("<b>Rubric scores</b>", body_style))
                for name, value in dimensions.items():
                    score_value = _score_text(value, 5, " / 5")
                    block.append(_paragraph(f"{name}: {score_value}", small_style))
            block.extend(
                [
                    Paragraph("<b>AI feedback</b>", body_style),
                    _paragraph(item.get("feedback"), body_style),
                    Paragraph("<b>Suggested correction</b>", body_style),
                ]
            )
            corrections = item.get("corrections")
            if isinstance(corrections, list) and corrections:
                block.extend(_paragraph(value, body_style) for value in corrections)
            else:
                block.append(_paragraph("No correction was returned.", small_style))
            block.append(Spacer(1, 3 * mm))
            story.extend(block)

    story.extend(
        [
            Spacer(1, 6 * mm),
            _paragraph(
                "Practice feedback only. Scores are approximate and are not an "
                "employment decision.",
                small_style,
            ),
        ]
    )
    doc.build(story, onFirstPage=_draw_page_number, onLaterPages=_draw_page_number)
    return buffer.getvalue()
