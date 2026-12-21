"""Tests for JSON survey loader, conditional branching, and answer validation."""

import unittest

from survey_bot.config import BASE_DIR
from survey_bot.survey_engine import load_survey


class TestSurveyEngine(unittest.TestCase):
    def setUp(self):
        self.survey = load_survey(BASE_DIR / "surveys" / "client_intake.json")

    def test_conditional_branching_paths(self):
        q_service = self.survey.get_question("service_type")
        self.assertEqual(self.survey.resolve_next(q_service, "telegram_bot"), "bot_category")
        self.assertEqual(self.survey.resolve_next(q_service, "website"), "web_category")
        self.assertEqual(self.survey.resolve_next(q_service, "osint_audit"), "budget")

    def test_phone_validation_and_uz_normalization(self):
        q_phone = self.survey.get_question("phone")
        ok, norm, _ = self.survey.validate_answer(q_phone, "90 123-45-67")
        self.assertTrue(ok)
        self.assertEqual(norm, "+998901234567")

        ok2, norm2, _ = self.survey.validate_answer(q_phone, "+998 (97) 555 00 11")
        self.assertTrue(ok2)
        self.assertEqual(norm2, "+998975550011")

        bad, _, err = self.survey.validate_answer(q_phone, "abc12")
        self.assertFalse(bad)
        self.assertEqual(err, "invalid_phone")

    def test_rating_and_optional_text_validation(self):
        q_rating = self.survey.get_question("urgency_rating")
        self.assertTrue(self.survey.validate_answer(q_rating, "5")[0])
        self.assertFalse(self.survey.validate_answer(q_rating, "9")[0])

        q_notes = self.survey.get_question("notes")
        ok_skip, val_skip, _ = self.survey.validate_answer(q_notes, "")
        self.assertTrue(ok_skip)
        self.assertEqual(val_skip, "")


if __name__ == "__main__":
    unittest.main()
