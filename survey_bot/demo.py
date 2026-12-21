"""Offline demo runner: seeds realistic survey submissions and generates Excel/CSV reports."""

from __future__ import annotations

import asyncio
import tempfile
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from survey_bot.config import BASE_DIR
from survey_bot.database import SurveyDatabase
from survey_bot.exporter import export_to_csv, export_to_excel
from survey_bot.survey_engine import load_survey

DEMO_SUBMISSIONS = [
    {
        "user_id": 100101,
        "username": "sardor_shop",
        "full_name": "Sardor Karimov",
        "lang": "uz",
        "answers": {
            "service_type": "telegram_bot",
            "bot_category": "ecommerce",
            "budget": "100_300",
            "urgency_rating": "5",
            "phone": "+998901112233",
            "notes": "Kiyim do'koni uchun katalog va buyurtma boti kerak.",
        },
    },
    {
        "user_id": 100102,
        "username": "madina_edu",
        "full_name": "Madina Rustamova",
        "lang": "uz",
        "answers": {
            "service_type": "telegram_bot",
            "bot_category": "survey_lead",
            "budget": "under_100",
            "urgency_rating": "4",
            "phone": "+998935554411",
            "notes": "O'quv markazimizga ro'yxatdan o'tish va test so'rovnoma boti.",
        },
    },
    {
        "user_id": 100103,
        "username": "alex_fintech",
        "full_name": "Alex Morgan",
        "lang": "en",
        "answers": {
            "service_type": "osint_audit",
            "budget": "300_plus",
            "urgency_rating": "5",
            "phone": "+14155550199",
            "notes": "Need passive domain & digital footprint audit for 3 domains.",
        },
    },
    {
        "user_id": 100104,
        "username": "jasur_clinic",
        "full_name": "Jasur Toshmatov",
        "lang": "uz",
        "answers": {
            "service_type": "website",
            "web_category": "landing",
            "budget": "100_300",
            "urgency_rating": "4",
            "phone": "+998977778899",
            "notes": "Stomatologiya klinikasi uchun 1 sahifali sayt + Telegram ariza.",
        },
    },
    {
        "user_id": 100105,
        "username": "elena_ops",
        "full_name": "Elena Petrova",
        "lang": "en",
        "answers": {
            "service_type": "website",
            "web_category": "dashboard",
            "budget": "300_plus",
            "urgency_rating": "3",
            "phone": "+998909990011",
            "notes": "Customer feedback portal with weekly Excel export.",
        },
    },
    {
        "user_id": 100106,
        "username": "bekzod_auto",
        "full_name": "Bekzod Aliyev",
        "lang": "uz",
        "answers": {
            "service_type": "automation",
            "budget": "100_300",
            "urgency_rating": "4",
            "phone": "+998912223344",
            "notes": "Google Forms va Telegram o'rtasida avtomatik hisobot.",
        },
    },
]


async def run_demo(output_dir: Path | None = None) -> tuple[Path, Path]:
    console = Console()
    survey = load_survey(BASE_DIR / "surveys" / "client_intake.json")
    out_dir = output_dir or (BASE_DIR / "samples" / "output")
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        db = SurveyDatabase(Path(tmp) / "demo.db")
        await db.init()

        for item in DEMO_SUBMISSIONS:
            await db.save_submission(
                survey_id=survey.survey_id,
                user_id=item["user_id"],
                username=item["username"],
                full_name=item["full_name"],
                lang=item["lang"],
                answers=item["answers"],
            )

        subs = await db.get_all_submissions(survey.survey_id)
        analytics = await db.get_analytics(survey)

        xlsx_path = export_to_excel(
            subs, analytics, survey, out_dir / "sample_analytics.xlsx", lang="en"
        )
        csv_path = export_to_csv(subs, survey, out_dir / "sample_responses.csv", lang="uz")

    console.print(
        Panel.fit(
            f"[bold cyan]{survey.title('en')}[/bold cyan]\n"
            f"Total Submissions: [bold green]{analytics['total_submissions']}[/bold green]  |  "
            f"Unique Users: [bold]{analytics['unique_users']}[/bold]  |  "
            f"Avg Urgency: [bold yellow]{analytics['rating_averages'].get('urgency_rating')}/5[/bold yellow]",
            title="TG Survey Analytics Bot — Offline Demo",
            border_style="cyan",
        )
    )

    table = Table(title="Service Demand Breakdown", header_style="bold cyan", show_lines=True)
    table.add_column("Service")
    table.add_column("Leads", justify="right")
    table.add_column("Share", justify="right")
    total = max(1, analytics["total_submissions"])
    for val, cnt in analytics["choice_breakdowns"].get("service_type", {}).items():
        table.add_row(
            survey.format_answer_label("service_type", val, lang="en"),
            str(cnt),
            f"{round((cnt / total) * 100, 1)}%",
        )
    console.print(table)
    console.print(f"[bold green]Excel Report:[/bold green] {xlsx_path}")
    console.print(f"[bold green]CSV Export:[/bold green]   {csv_path}")
    return xlsx_path, csv_path


if __name__ == "__main__":
    asyncio.run(run_demo())
