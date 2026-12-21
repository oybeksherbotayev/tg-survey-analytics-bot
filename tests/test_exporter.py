"""Tests for Excel (.xlsx), CSV export, and Telegram HTML formatters."""

import tempfile
import unittest
from pathlib import Path

from survey_bot.config import BASE_DIR
from survey_bot.exporter import (
    export_to_csv,
    export_to_excel,
    format_lead_alert,
    format_stats_html,
)
from survey_bot.survey_engine import load_survey


class TestExporter(unittest.TestCase):
    def setUp(self):
        self.survey = load_survey(BASE_DIR / "surveys" / "client_intake.json")
        self.submissions = [
            {
                "id": 1,
                "created_at": "2026-12-21 10:00:00 UTC",
                "user_id": 5001,
                "username": "demo_client",
                "full_name": "Dilshod Nazarov",
                "lang": "uz",
                "answers": {
                    "service_type": "telegram_bot",
                    "bot_category": "ecommerce",
                    "budget": "100_300",
                    "urgency_rating": "5",
                    "phone": "+998901112233",
                    "notes": "Test izoh",
                },
            }
        ]
        self.analytics = {
            "survey_id": self.survey.survey_id,
            "total_submissions": 1,
            "unique_users": 1,
            "languages": {"uz": 1},
            "choice_breakdowns": {"service_type": {"telegram_bot": 1}},
            "rating_averages": {"urgency_rating": 5.0},
        }

    def test_excel_and_csv_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            xlsx = export_to_excel(
                self.submissions, self.analytics, self.survey, Path(tmp) / "out.xlsx", lang="en"
            )
            csv_file = export_to_csv(self.submissions, self.survey, Path(tmp) / "out.csv", lang="uz")
            self.assertTrue(xlsx.exists())
            self.assertGreater(xlsx.stat().st_size, 2000)
            self.assertTrue(csv_file.exists())
            content = csv_file.read_text(encoding="utf-8-sig")
            self.assertIn("Dilshod Nazarov", content)
            self.assertIn("+998901112233", content)

    def test_telegram_html_formatters(self):
        stats_html = format_stats_html(self.analytics, self.survey, lang="uz")
        self.assertIn("Jonli So'rovnoma Statistikasi", stats_html)
        self.assertIn("5.0/5", stats_html)

        alert = format_lead_alert(
            submission_id=1,
            full_name="Dilshod <CEO>",
            username="demo_client",
            user_id=5001,
            answers=self.submissions[0]["answers"],
            survey=self.survey,
            lang="en",
        )
        self.assertIn("Dilshod &lt;CEO&gt;", alert)
        self.assertIn("@demo_client", alert)


if __name__ == "__main__":
    unittest.main()
