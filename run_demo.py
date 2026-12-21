"""One-click offline demo runner (no Telegram token required)."""

import asyncio
from survey_bot.demo import run_demo

if __name__ == "__main__":
    asyncio.run(run_demo())
