<div align="center">

# Smart Survey & Lead-Gen Telegram Bot

**JSON-Driven Conditional Surveys, Real-Time Admin Alerts, SQLite Analytics & Styled Excel Export**

[![CI Tests](https://github.com/oybeksherbotayev/tg-survey-analytics-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/oybeksherbotayev/tg-survey-analytics-bot/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![aiogram 3](https://img.shields.io/badge/Telegram-aiogram%203-26A5E4?logo=telegram&logoColor=white)](https://docs.aiogram.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10b981.svg)](LICENSE)

**English** | [O'zbekcha](README.uz.md)

</div>

---

## Overview

**Smart Survey & Lead-Gen Telegram Bot** is a production-ready **aiogram 3** business bot designed for agencies, education centers, clinics, e-commerce shops, and freelancers who want to automate client intake, customer satisfaction surveys, and lead qualification directly inside Telegram.

Instead of hardcoding questions in Python, the entire questionnaire — including **conditional branching logic**, **Uzbek + English labels**, **star ratings**, and **phone number validation** — is defined in a clean JSON file ([`surveys/client_intake.json`](surveys/client_intake.json)).

---

## Key Features

- **Bilingual User Experience (`UZ` / `EN`)** — Users choose their preferred language at `/start` and can switch anytime.
- **Conditional Branching Engine** — Follow-up questions dynamically adapt to prior answers (e.g., choosing *Telegram Bot* asks bot sub-types; choosing *Website* asks site types; *OSINT Audit* skips straight to budget).
- **Smart Input Validation** — Handles inline buttons, 1–5 star ratings, Telegram `Share Contact` phone buttons, automatic Uzbekistan `+998` phone normalization, and optional skippable text notes.
- **Instant Admin Lead Alerts** — Whenever a respondent finishes the survey, all configured `ADMIN_IDS` immediately receive a clean HTML summary inside Telegram.
- **Built-in Admin Panel (`/admin`, `/stats`, `/export`)**:
  - Live analytics breakdown (total leads, unique users, choice shares, average rating).
  - Latest 5 submissions preview.
  - **1-click 2-sheet styled Excel (`.xlsx`)** report (`Analytics Summary` + `Submissions`) and UTF-8 BOM **CSV** export sent directly in chat.
- **Offline Demo Mode** — Run `python run_demo.py` with zero API keys to seed realistic leads, print live analytics, and generate sample Excel/CSV files.

---

## Architecture

```mermaid
flowchart LR
    Config["surveys/client_intake.json"] --> Engine["Survey Engine (Branching & Validation)"]
    User["Telegram User"] --> Bot["aiogram 3 FSM Handlers (UZ / EN)"]
    Bot --> Engine
    Bot --> DB["Async SQLite (aiosqlite)"]
    Bot --> Alert["Instant Admin Lead Notification"]
    Admin["Admin (/admin, /stats, /export)"] --> DB
    DB --> Export["Styled Excel (.xlsx) & CSV Exporter"]
    Export --> Admin
```

---

## Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/oybeksherbotayev/tg-survey-analytics-bot.git
cd tg-survey-analytics-bot
pip install -r requirements.txt
```

### 2. Try Offline Demo (No Bot Token Needed)

```bash
python run_demo.py
```

This creates realistic sample leads in a temporary SQLite database, displays live statistics in the terminal, and generates:
- `samples/output/sample_analytics.xlsx` (2-sheet styled Excel report)
- `samples/output/sample_responses.csv` (UTF-8 Excel-ready CSV)

### 3. Run Live Telegram Bot

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Set `BOT_TOKEN` (from `@BotFather`) and `ADMIN_IDS` (your numeric Telegram user ID from `@userinfobot`).
3. Start polling:
   ```bash
   python run_bot.py
   ```

---

## Customizing for Any Business (5 Minutes)

Edit [`surveys/client_intake.json`](surveys/client_intake.json) to adapt the bot for an education center, dental clinic, online store, or feedback form — no Python code edits required:

- Supported question types: `choice`, `rating`, `phone`, `text`
- Add `"next_question": "other_step_id"` on any choice option to create conditional branches.
- Set `"required": false` on `text` questions to show a **Skip** button.

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

Automated GitHub Actions CI verifies all tests across Python 3.11–3.13 via [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

---

## License

Released under the [MIT License](LICENSE).
