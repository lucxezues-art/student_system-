"""
reports.py
----------
Enterprise-ready logic for rendering flowable PDF analytics reports.
Features fixed status counters, dynamic dates, and safe paragraph cell auto-wrapping.
"""

import os
from datetime import datetime, timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

import database

REPORTS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")

REPORT_LABELS = {
    "weekly": "Weekly Matrix Report",
    "monthly": "Monthly Breakdown Report",
    "yearly": "Annual Academic Audit Report",
}


def calculate_date_range(report_type, target_date=None):
    """Computes exact start and end dates safely mapped to the database year."""
    if report_type not in REPORT_LABELS:
        raise ValueError("Invalid parameter context for report_type execution.")

    if target_date is None:
        today = datetime.today().date()
        # Fallback to sample year database boundary if real clock is past it
        if today.year > database.ACADEMIC_YEAR:
            target_date = datetime.strptime(f"{database.ACADEMIC_YEAR}-06-15", "%Y-%m-%d").date()
        else:
            target_date = today

    if report_type == "weekly":
        start_date = target_date - timedelta(days=target_date.weekday())
        end_date = start_date + timedelta(days=6)
    elif report_type == "monthly":
        start_date = target_date.replace(day=1)
        next_month = (start_date + timedelta(days=32)).replace(day=1)
        end_date = next_month - timedelta(days=1)
    else:
        start_date = target_date.replace(month=1, day=1)
        end_date = target_date.replace(month=12, day=31)

    return start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d"), REPORT_LABELS[report_type]


def build_summary_stats(records):
    """Computes academic metrics without throwing case-sensitive KeyErrors."""
    total = len(records)
    # Using exact capitalized keys matching database tracking strings
    stats = {"total": total, "Active": 0, "Inactive": 0, "Pending": 0, "average_score": 0.0}

    if total == 0:
        return stats

    for r in records:
        status_label = r.get("status", "Pending")
        if status_label in stats:
            stats[status_label] += 1

    stats["average_score"] = round(sum(r["average_score"] for r in records) / total, 1)
    return stats


def build_table_rows(records, style_normal):
    """Generates cell matrix layouts using flowable elements to prevent table overflow."""
    headers = ["Ref ID", "Student ID", "Full Name", "Course Module", "Status", "Contact", "Date Enrolled"]

    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=style_normal,
        fontName='Helvetica-Bold',
        textColor=colors.white,
        fontSize=8,
        alignment=1
    )

    cell_style = ParagraphStyle(
        'CellStyle',
        parent=style_normal,
        fontName='Helvetica',
        fontSize=7,
        alignment=1
    )

    rows = [[Paragraph(h, header_style) for h in headers]]

    for r in records:
        rows.append([
            Paragraph(str(r["id"]), cell_style),
            Paragraph(r.get("student_id", f"LUCT/2026/{r['id']:04d}"), cell_style),
            Paragraph(r["full_name"], cell_style),
            Paragraph(r["course"], cell_style),
            Paragraph(r["status"], cell_style),
            Paragraph(r["contact"], cell_style),  # Keeps contact visible
            Paragraph(r["date_enrolled"], cell_style),
        ])

    return rows


def generate_pdf_report(report_type, reference_date=None):
    """Renders the professional student summary document to disk."""
    start_date, end_date, label = calculate_date_range(report_type, reference_date)
    records = database.filter_students(date_from=start_date, date_to=end_date)
    stats = build_summary_stats(records)

    os.makedirs(REPORTS_FOLDER, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    file_path = os.path.join(REPORTS_FOLDER, f"{report_type}_report_{timestamp}.pdf")

    # Margins optimized for standard A4 printable widths (~535 points)
    document = SimpleDocTemplate(
        file_path,
        pagesize=A4,
        leftMargin=1.2 * cm,
        rightMargin=1.2 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm
    )

    styles = getSampleStyleSheet()
    style_normal = styles["Normal"]
    elements = []

    # Document Header Title Block
    elements.append(Paragraph(f"<b>Student Academic Portal</b> — {label}", styles["Title"]))
    elements.append(Spacer(1, 0.4 * cm))

    meta_text = f"<b>Reporting Scope:</b> {start_date} to {end_date} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Generated On:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    elements.append(Paragraph(meta_text, style_normal))
    elements.append(Spacer(1, 0.5 * cm))

    # Metrics Layout Block Using Capitalized Map Elements
    summary_line = (
        f"<b>Total Records:</b> {stats['total']} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; "
        f"<b>Active:</b> {stats['Active']} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; "
        f"<b>Inactive:</b> {stats['Inactive']} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; "
        f"<b>Pending:</b> {stats['Pending']} &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; "
        f"<b>Average Score:</b> {stats['average_score']}%"
    )
    elements.append(Paragraph(summary_line, style_normal))
    elements.append(Spacer(1, 0.5 * cm))

    if records:
        # Strict proportional horizontal distributions to fit all cells elegantly
        col_widths = [40, 80, 100, 130, 50, 75, 70]
        table = Table(build_table_rows(records, style_normal), colWidths=col_widths, repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F9FA")]),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BDC3C7")),
        ]))
        elements.append(table)
    else:
        elements.append(
            Paragraph("<i>No student enrollment matches extracted for this explicit report period timeframe.</i>",
                      style_normal))

    document.build(elements)
    return file_path