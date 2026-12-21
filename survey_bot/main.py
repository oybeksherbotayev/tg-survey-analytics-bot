"""Main entrypoint for Smart Survey & Lead-Gen Telegram Bot."""

from __future__ import annotations

import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from survey_bot.config import Settings
from survey_bot.database import SurveyDatabase
from survey_bot.handlers import admin_router, survey_router
from survey_bot.survey_engine import load_survey


def build_dispatcher(settings: Settings) -> tuple[Dispatcher, SurveyDatabase]:
    survey = load_survey(settings.survey_file)
    db = SurveyDatabase(settings.db_path)

    dp = Dispatcher(storage=MemoryStorage())
    dp["settings"] = settings
    dp["survey"] = survey
    dp["db"] = db

    dp.include_router(admin_router)
    dp.include_router(survey_router)
    return dp, db


async def run() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    settings = Settings.from_env()
    if not settings.bot_token:
        raise RuntimeError(
            "BOT_TOKEN is missing. Copy .env.example to .env and add your @BotFather token, "
            "or run 'python run_demo.py' to test offline without a token."
        )

    dp, db = build_dispatcher(settings)
    await db.init()

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    logging.getLogger(__name__).info("Survey Bot started polling...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(run())
