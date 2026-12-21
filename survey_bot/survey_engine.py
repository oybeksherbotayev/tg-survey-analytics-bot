"""JSON-driven Survey Engine with conditional branching and input validation."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PHONE_RE = re.compile(r"^\+?[0-9\s\-()]{7,20}$")


@dataclass
class ChoiceOption:
    value: str
    labels: Dict[str, str]
    next_question: Optional[str] = None

    def label(self, lang: str) -> str:
        return self.labels.get(lang) or self.labels.get("en") or self.value


@dataclass
class Question:
    id: str
    qtype: str  # choice | rating | phone | text
    prompts: Dict[str, str]
    required: bool = True
    options: List[ChoiceOption] = field(default_factory=list)
    next_question: Optional[str] = None

    def prompt(self, lang: str) -> str:
        return self.prompts.get(lang) or self.prompts.get("en") or self.id


@dataclass
class SurveyDefinition:
    survey_id: str
    titles: Dict[str, str]
    descriptions: Dict[str, str]
    start_question: str
    questions: Dict[str, Question]
    question_order: List[str]

    def title(self, lang: str) -> str:
        return self.titles.get(lang) or self.titles.get("en") or self.survey_id

    def description(self, lang: str) -> str:
        return self.descriptions.get(lang) or self.descriptions.get("en") or ""

    def get_question(self, qid: str) -> Question:
        return self.questions[qid]

    def step_position(self, qid: str) -> Tuple[int, int]:
        try:
            idx = self.question_order.index(qid) + 1
        except ValueError:
            idx = 1
        return idx, len(self.question_order)

    def resolve_next(self, question: Question, answer_value: str) -> Optional[str]:
        """Determine the next question ID using option-level branching or default flow."""
        if question.qtype == "choice":
            for opt in question.options:
                if opt.value == answer_value and opt.next_question:
                    return opt.next_question
        return question.next_question

    def validate_answer(self, question: Question, raw_value: str) -> Tuple[bool, str, str]:
        """Validate and normalize an answer. Returns (is_valid, normalized_value, error_key)."""
        val = raw_value.strip()

        if question.qtype == "choice":
            valid_values = {opt.value for opt in question.options}
            if val in valid_values:
                return True, val, ""
            return False, "", "invalid_choice"

        if question.qtype == "rating":
            if val.isdigit() and 1 <= int(val) <= 5:
                return True, val, ""
            return False, "", "invalid_rating"

        if question.qtype == "phone":
            cleaned = re.sub(r"[\s\-()]", "", val)
            if PHONE_RE.match(val) and sum(c.isdigit() for c in cleaned) >= 7:
                if not cleaned.startswith("+") and len(cleaned) == 9:
                    cleaned = f"+998{cleaned}"
                elif not cleaned.startswith("+"):
                    cleaned = f"+{cleaned}"
                return True, cleaned, ""
            return False, "", "invalid_phone"

        if question.qtype == "text":
            if not question.required and val in ("", "-", "skip"):
                return True, "", ""
            if len(val) >= 2:
                return True, val[:500], ""
            return False, "", "invalid_text"

        return True, val, ""

    def format_answer_label(self, qid: str, value: str, lang: str = "uz") -> str:
        question = self.questions.get(qid)
        if not question:
            return value
        if question.qtype == "choice":
            for opt in question.options:
                if opt.value == value:
                    return opt.label(lang)
        if question.qtype == "rating" and value.isdigit():
            return f"{value}/5"
        return value or "—"


def load_survey(path: Path) -> SurveyDefinition:
    """Load and parse a JSON survey template with branching rules."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    questions: Dict[str, Question] = {}
    order: List[str] = []

    for item in raw["questions"]:
        opts = [
            ChoiceOption(
                value=o["value"],
                labels=o["labels"],
                next_question=o.get("next_question"),
            )
            for o in item.get("options", [])
        ]
        q = Question(
            id=item["id"],
            qtype=item["type"],
            prompts=item["prompts"],
            required=item.get("required", True),
            options=opts,
            next_question=item.get("next_question"),
        )
        questions[q.id] = q
        order.append(q.id)

    return SurveyDefinition(
        survey_id=raw["survey_id"],
        titles=raw["titles"],
        descriptions=raw["descriptions"],
        start_question=raw["start_question"],
        questions=questions,
        question_order=order,
    )
