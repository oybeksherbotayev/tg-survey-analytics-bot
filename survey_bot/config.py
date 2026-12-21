"""Environment configuration loader with strict secret isolation."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass
class Settings:
    bot_token: str
    admin_ids: List[int] = field(default_factory=list)
    db_path: Path = BASE_DIR / "data" / "surveys.db"
    survey_file: Path = BASE_DIR / "surveys" / "client_intake.json"
    default_lang: str = "uz"

    @classmethod
    def from_env(cls, env_file: Path | None = None) -> "Settings":
        load_dotenv(env_file or (BASE_DIR / ".env"))
        token = os.getenv("BOT_TOKEN", "").strip()
        raw_admins = os.getenv("ADMIN_IDS", "").strip()
        admin_ids: List[int] = []
        for part in raw_admins.split(","):
            part = part.strip()
            if part.isdigit():
                admin_ids.append(int(part))

        db_raw = os.getenv("DB_PATH", str(BASE_DIR / "data" / "surveys.db")).strip()
        survey_raw = os.getenv(
            "SURVEY_FILE", str(BASE_DIR / "surveys" / "client_intake.json")
        ).strip()
        default_lang = os.getenv("DEFAULT_LANG", "uz").strip().lower()
        if default_lang not in ("uz", "en"):
            default_lang = "uz"

        return cls(
            bot_token=token,
            admin_ids=admin_ids,
            db_path=Path(db_raw),
            survey_file=Path(survey_raw),
            default_lang=default_lang,
        )
