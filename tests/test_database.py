"""Tests for async SQLite storage and analytics aggregation."""

import tempfile
import unittest
from pathlib import Path

from survey_bot.config import BASE_DIR
from survey_bot.database import SurveyDatabase
from survey_bot.survey_engine import load_survey


class TestSurveyDatabase(unittest.IsolatedAsyncioTestCase):
    async def test_save_query_and_analytics(self):
        survey = load_survey(BASE_DIR / "surveys" / "client_intake.json")
        with tempfile.TemporaryDirectory() as tmp:
            db = SurveyDatabase(Path(tmp) / "test.db")
            await db.init()

            id1 = await db.save_submission(
                survey_id=survey.survey_id,
                user_id=101,
                username="user_one",
                full_name="Ali Valiyev",
                lang="uz",
                answers={
                    "service_type": "telegram_bot",
                    "bot_category": "survey_lead",
                    "budget": "100_300",
                    "urgency_rating": "5",
                    "phone": "+998901234567",
                },
            )
            id2 = await db.save_submission(
                survey_id=survey.survey_id,
                user_id=102,
                username="user_two",
                full_name="Sara Kim",
                lang="en",
                answers={
                    "service_type": "website",
                    "web_category": "landing",
                    "budget": "300_plus",
                    "urgency_rating": "3",
                    "phone": "+998977770011",
                },
            )
            self.assertEqual(id1, 1)
            self.assertEqual(id2, 2)

            subs = await db.get_all_submissions(survey.survey_id)
            self.assertEqual(len(subs), 2)
            self.assertEqual(subs[0]["full_name"], "Sara Kim")

            analytics = await db.get_analytics(survey)
            self.assertEqual(analytics["total_submissions"], 2)
            self.assertEqual(analytics["unique_users"], 2)
            self.assertEqual(analytics["rating_averages"]["urgency_rating"], 4.0)
            self.assertEqual(analytics["choice_breakdowns"]["service_type"]["telegram_bot"], 1)


if __name__ == "__main__":
    unittest.main()
