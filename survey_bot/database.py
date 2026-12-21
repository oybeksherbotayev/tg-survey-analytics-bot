"""Async SQLite storage and analytics aggregation for Telegram survey responses."""

from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import aiosqlite

from survey_bot.survey_engine import SurveyDefinition


class SurveyDatabase:
    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path)

    async def init(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS submissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    survey_id TEXT NOT NULL,
                    user_id INTEGER NOT NULL,
                    username TEXT,
                    full_name TEXT,
                    lang TEXT NOT NULL DEFAULT 'uz',
                    created_at TEXT NOT NULL
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS answers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    submission_id INTEGER NOT NULL,
                    question_id TEXT NOT NULL,
                    answer_value TEXT NOT NULL,
                    FOREIGN KEY (submission_id) REFERENCES submissions(id) ON DELETE CASCADE
                )
                """
            )
            await db.execute(
                "CREATE INDEX IF NOT EXISTS idx_answers_submission ON answers(submission_id)"
            )
            await db.commit()

    async def save_submission(
        self,
        survey_id: str,
        user_id: int,
        username: Optional[str],
        full_name: str,
        lang: str,
        answers: Dict[str, str],
        created_at: Optional[str] = None,
    ) -> int:
        ts = created_at or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                """
                INSERT INTO submissions (survey_id, user_id, username, full_name, lang, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (survey_id, user_id, username or "", full_name, lang, ts),
            )
            submission_id = int(cursor.lastrowid)
            await db.executemany(
                """
                INSERT INTO answers (submission_id, question_id, answer_value)
                VALUES (?, ?, ?)
                """,
                [(submission_id, qid, str(val)) for qid, val in answers.items()],
            )
            await db.commit()
            return submission_id

    async def get_all_submissions(self, survey_id: Optional[str] = None) -> List[Dict[str, Any]]:
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            if survey_id:
                cur = await db.execute(
                    "SELECT * FROM submissions WHERE survey_id = ? ORDER BY id DESC",
                    (survey_id,),
                )
            else:
                cur = await db.execute("SELECT * FROM submissions ORDER BY id DESC")
            rows = await cur.fetchall()

            results: List[Dict[str, Any]] = []
            for row in rows:
                sub = dict(row)
                acur = await db.execute(
                    "SELECT question_id, answer_value FROM answers WHERE submission_id = ?",
                    (sub["id"],),
                )
                ans_rows = await acur.fetchall()
                sub["answers"] = {r["question_id"]: r["answer_value"] for r in ans_rows}
                results.append(sub)
            return results

    async def get_recent_submissions(self, limit: int = 5) -> List[Dict[str, Any]]:
        all_subs = await self.get_all_submissions()
        return all_subs[:limit]

    async def get_analytics(self, survey: SurveyDefinition) -> Dict[str, Any]:
        subs = await self.get_all_submissions(survey_id=survey.survey_id)
        total = len(subs)
        unique_users = len({s["user_id"] for s in subs})
        lang_counts = Counter(s["lang"] for s in subs)

        choice_breakdowns: Dict[str, Dict[str, int]] = {}
        rating_averages: Dict[str, Optional[float]] = {}

        for qid in survey.question_order:
            q = survey.questions[qid]
            if q.qtype == "choice":
                counts = Counter(
                    s["answers"][qid]
                    for s in subs
                    if qid in s["answers"] and s["answers"][qid]
                )
                choice_breakdowns[qid] = dict(counts.most_common())
            elif q.qtype == "rating":
                vals = [
                    int(s["answers"][qid])
                    for s in subs
                    if qid in s["answers"] and str(s["answers"][qid]).isdigit()
                ]
                rating_averages[qid] = round(sum(vals) / len(vals), 2) if vals else None

        return {
            "survey_id": survey.survey_id,
            "total_submissions": total,
            "unique_users": unique_users,
            "languages": dict(lang_counts),
            "choice_breakdowns": choice_breakdowns,
            "rating_averages": rating_averages,
        }
