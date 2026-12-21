"""Styled Excel (.xlsx), UTF-8 CSV, and Telegram HTML analytics formatters."""

from __future__ import annotations

import csv
import html
from pathlib import Path
from typing import Any, Dict, List

import xlsxwriter

from survey_bot.survey_engine import SurveyDefinition


def export_to_csv(
    submissions: List[Dict[str, Any]],
    survey: SurveyDefinition,
    output_path: Path,
    lang: str = "uz",
) -> Path:
    """Export all submissions to UTF-8 BOM CSV (Excel-friendly for Uzbek/Latin/Cyrillic)."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    headers = ["ID", "Date (UTC)", "User ID", "Username", "Full Name", "Language"] + list(
        survey.question_order
    )

    with output_path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.writer(fh)
        writer.writerow(headers)
        for sub in submissions:
            answers = sub.get("answers", {})
            row = [
                sub["id"],
                sub["created_at"],
                sub["user_id"],
                f"@{sub['username']}" if sub.get("username") else "",
                sub.get("full_name", ""),
                sub.get("lang", "uz").upper(),
            ]
            for qid in survey.question_order:
                raw_val = answers.get(qid, "")
                row.append(survey.format_answer_label(qid, raw_val, lang=lang) if raw_val else "")
            writer.writerow(row)

    return output_path


def export_to_excel(
    submissions: List[Dict[str, Any]],
    analytics: Dict[str, Any],
    survey: SurveyDefinition,
    output_path: Path,
    lang: str = "en",
) -> Path:
    """Create a 2-sheet styled Excel analytics workbook (Summary + Submissions)."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    wb = xlsxwriter.Workbook(str(output_path))
    title_fmt = wb.add_format(
        {
            "bold": True,
            "font_size": 14,
            "font_color": "#FFFFFF",
            "bg_color": "#0F172A",
            "align": "left",
            "valign": "vcenter",
        }
    )
    section_fmt = wb.add_format(
        {
            "bold": True,
            "font_size": 11,
            "font_color": "#0284C7",
            "bottom": 2,
            "bottom_color": "#0284C7",
        }
    )
    header_fmt = wb.add_format(
        {
            "bold": True,
            "font_color": "#FFFFFF",
            "bg_color": "#1E293B",
            "border": 1,
            "border_color": "#334155",
            "align": "left",
            "valign": "vcenter",
        }
    )
    cell_fmt = wb.add_format({"border": 1, "border_color": "#E2E8F0", "valign": "vcenter"})
    cell_alt = wb.add_format(
        {"border": 1, "border_color": "#E2E8F0", "bg_color": "#F8FAFC", "valign": "vcenter"}
    )
    bold_cell = wb.add_format(
        {"bold": True, "border": 1, "border_color": "#E2E8F0", "valign": "vcenter"}
    )

    # Sheet 1: Summary Analytics
    ws_sum = wb.add_worksheet("Analytics Summary")
    ws_sum.set_column(0, 0, 34)
    ws_sum.set_column(1, 1, 22)
    ws_sum.set_column(2, 2, 16)
    ws_sum.set_row(0, 28)
    ws_sum.merge_range(0, 0, 0, 2, f"Survey Analytics — {survey.title(lang)}", title_fmt)

    row = 2
    ws_sum.write(row, 0, "Key Metrics", section_fmt)
    row += 1
    kpis = [
        ("Total Submissions", analytics.get("total_submissions", 0)),
        ("Unique Users", analytics.get("unique_users", 0)),
        (
            "Languages",
            ", ".join(f"{k.upper()}: {v}" for k, v in analytics.get("languages", {}).items()) or "—",
        ),
    ]
    for qid, avg in analytics.get("rating_averages", {}).items():
        kpis.append((f"Average Rating ({qid})", f"{avg}/5" if avg is not None else "—"))

    for label, val in kpis:
        ws_sum.write(row, 0, label, bold_cell)
        ws_sum.write(row, 1, val, cell_fmt)
        row += 1

    total = max(1, analytics.get("total_submissions", 0))
    for qid, breakdown in analytics.get("choice_breakdowns", {}).items():
        if not breakdown:
            continue
        row += 1
        ws_sum.write(row, 0, f"Breakdown: {qid}", section_fmt)
        row += 1
        ws_sum.write(row, 0, "Option", header_fmt)
        ws_sum.write(row, 1, "Count", header_fmt)
        ws_sum.write(row, 2, "Share (%)", header_fmt)
        row += 1
        for opt_val, count in breakdown.items():
            ws_sum.write(row, 0, survey.format_answer_label(qid, opt_val, lang=lang), cell_fmt)
            ws_sum.write(row, 1, count, cell_fmt)
            ws_sum.write(row, 2, f"{round((count / total) * 100, 1)}%", cell_fmt)
            row += 1

    # Sheet 2: All Submissions
    ws_sub = wb.add_worksheet("Submissions")
    headers = ["ID", "Date (UTC)", "User ID", "Username", "Full Name", "Lang"] + list(
        survey.question_order
    )
    ws_sub.freeze_panes(1, 0)
    ws_sub.set_row(0, 22)

    col_widths = [len(h) + 4 for h in headers]
    for c, h in enumerate(headers):
        ws_sub.write(0, c, h, header_fmt)

    for r_idx, sub in enumerate(submissions, start=1):
        fmt = cell_alt if r_idx % 2 == 0 else cell_fmt
        answers = sub.get("answers", {})
        row_values = [
            sub["id"],
            sub["created_at"],
            sub["user_id"],
            f"@{sub['username']}" if sub.get("username") else "",
            sub.get("full_name", ""),
            sub.get("lang", "uz").upper(),
        ]
        for qid in survey.question_order:
            raw_val = answers.get(qid, "")
            row_values.append(
                survey.format_answer_label(qid, raw_val, lang=lang) if raw_val else "—"
            )

        for c_idx, val in enumerate(row_values):
            ws_sub.write(r_idx, c_idx, val, fmt)
            col_widths[c_idx] = min(44, max(col_widths[c_idx], len(str(val)) + 3))

    for c_idx, width in enumerate(col_widths):
        ws_sub.set_column(c_idx, c_idx, width)

    wb.close()
    return output_path


def format_stats_html(analytics: Dict[str, Any], survey: SurveyDefinition, lang: str = "uz") -> str:
    """Format live analytics summary for Telegram HTML message."""
    total = analytics.get("total_submissions", 0)
    unique = analytics.get("unique_users", 0)
    title = "Jonli So'rovnoma Statistikasi" if lang == "uz" else "Live Survey Analytics"

    lines = [
        f"<b>{title}</b>",
        f"• {'Jami arizalar' if lang == 'uz' else 'Total submissions'}: <b>{total}</b>",
        f"• {'Noyob foydalanuvchilar' if lang == 'uz' else 'Unique users'}: <b>{unique}</b>",
    ]

    for qid, avg in analytics.get("rating_averages", {}).items():
        if avg is not None:
            label = "O'rtacha baho" if lang == "uz" else "Average rating"
            lines.append(f"• {label} (<code>{qid}</code>): <b>{avg}/5</b>")

    for qid, breakdown in analytics.get("choice_breakdowns", {}).items():
        if not breakdown:
            continue
        lines.append(f"\n<b>{html.escape(qid)}:</b>")
        for opt_val, cnt in breakdown.items():
            pct = round((cnt / max(1, total)) * 100)
            label = html.escape(survey.format_answer_label(qid, opt_val, lang=lang))
            lines.append(f"  ▪ {label}: <b>{cnt}</b> ({pct}%)")

    return "\n".join(lines)


def format_lead_alert(
    submission_id: int,
    full_name: str,
    username: str,
    user_id: int,
    answers: Dict[str, str],
    survey: SurveyDefinition,
    lang: str = "uz",
) -> str:
    """Format an instant Telegram admin alert when a new lead completes the survey."""
    user_ref = f"@{html.escape(username)}" if username else f"ID: <code>{user_id}</code>"
    lines = [
        f"<b>YANGI ARIZA #{submission_id}</b>" if lang == "uz" else f"<b>NEW LEAD #{submission_id}</b>",
        f"<b>{'Mijoz' if lang == 'uz' else 'Client'}:</b> {html.escape(full_name)} ({user_ref})",
        "",
    ]
    for qid in survey.question_order:
        if qid in answers and answers[qid]:
            val_text = html.escape(survey.format_answer_label(qid, answers[qid], lang=lang))
            lines.append(f"• <b>{html.escape(qid)}:</b> {val_text}")
    return "\n".join(lines)
