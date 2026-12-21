"""Admin commands: live statistics, recent leads, and 1-click Excel/CSV export."""

from __future__ import annotations

import html
import tempfile
from pathlib import Path

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, FSInputFile, Message

from survey_bot.config import Settings
from survey_bot.database import SurveyDatabase
from survey_bot.exporter import export_to_csv, export_to_excel, format_stats_html
from survey_bot.i18n import t
from survey_bot.keyboards import admin_keyboard
from survey_bot.survey_engine import SurveyDefinition

router = Router(name="admin")


def _is_admin(user_id: int, settings: Settings) -> bool:
    return user_id in settings.admin_ids


@router.message(Command("admin"))
async def cmd_admin(message: Message, settings: Settings) -> None:
    lang = settings.default_lang
    if not _is_admin(message.from_user.id, settings):
        await message.answer(t(lang, "admin_only"))
        return
    await message.answer(t(lang, "admin_menu"), reply_markup=admin_keyboard(lang))


@router.message(Command("stats"))
async def cmd_stats(
    message: Message, db: SurveyDatabase, survey: SurveyDefinition, settings: Settings
) -> None:
    lang = settings.default_lang
    if not _is_admin(message.from_user.id, settings):
        await message.answer(t(lang, "admin_only"))
        return
    analytics = await db.get_analytics(survey)
    if analytics["total_submissions"] == 0:
        await message.answer(t(lang, "no_data"))
        return
    await message.answer(format_stats_html(analytics, survey, lang=lang))


@router.message(Command("export"))
async def cmd_export(
    message: Message, db: SurveyDatabase, survey: SurveyDefinition, settings: Settings
) -> None:
    lang = settings.default_lang
    if not _is_admin(message.from_user.id, settings):
        await message.answer(t(lang, "admin_only"))
        return
    await _send_export(message, db, survey, lang, fmt="xlsx")


async def _send_export(
    target_msg: Message,
    db: SurveyDatabase,
    survey: SurveyDefinition,
    lang: str,
    fmt: str,
) -> None:
    subs = await db.get_all_submissions(survey_id=survey.survey_id)
    if not subs:
        await target_msg.answer(t(lang, "no_data"))
        return

    with tempfile.TemporaryDirectory() as tmp:
        if fmt == "xlsx":
            analytics = await db.get_analytics(survey)
            out_file = export_to_excel(
                subs, analytics, survey, Path(tmp) / "survey_analytics.xlsx", lang=lang
            )
        else:
            out_file = export_to_csv(subs, survey, Path(tmp) / "survey_responses.csv", lang=lang)

        await target_msg.answer_document(
            FSInputFile(out_file),
            caption=t(lang, "export_ready", count=len(subs)),
        )


@router.callback_query(F.data == "admin:stats")
async def cb_admin_stats(
    callback: CallbackQuery, db: SurveyDatabase, survey: SurveyDefinition, settings: Settings
) -> None:
    lang = settings.default_lang
    if not _is_admin(callback.from_user.id, settings):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return
    await callback.answer()
    analytics = await db.get_analytics(survey)
    if callback.message:
        if analytics["total_submissions"] == 0:
            await callback.message.answer(t(lang, "no_data"))
        else:
            await callback.message.answer(format_stats_html(analytics, survey, lang=lang))


@router.callback_query(F.data == "admin:export_xlsx")
async def cb_admin_export_xlsx(
    callback: CallbackQuery, db: SurveyDatabase, survey: SurveyDefinition, settings: Settings
) -> None:
    lang = settings.default_lang
    if not _is_admin(callback.from_user.id, settings):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return
    await callback.answer()
    if callback.message:
        await _send_export(callback.message, db, survey, lang, fmt="xlsx")


@router.callback_query(F.data == "admin:export_csv")
async def cb_admin_export_csv(
    callback: CallbackQuery, db: SurveyDatabase, survey: SurveyDefinition, settings: Settings
) -> None:
    lang = settings.default_lang
    if not _is_admin(callback.from_user.id, settings):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return
    await callback.answer()
    if callback.message:
        await _send_export(callback.message, db, survey, lang, fmt="csv")


@router.callback_query(F.data == "admin:recent")
async def cb_admin_recent(
    callback: CallbackQuery, db: SurveyDatabase, survey: SurveyDefinition, settings: Settings
) -> None:
    lang = settings.default_lang
    if not _is_admin(callback.from_user.id, settings):
        await callback.answer(t(lang, "admin_only"), show_alert=True)
        return
    await callback.answer()
    recent = await db.get_recent_submissions(limit=5)
    if callback.message:
        if not recent:
            await callback.message.answer(t(lang, "no_data"))
            return
        lines = ["<b>Oxirgi 5 ta ariza:</b>" if lang == "uz" else "<b>Latest 5 Submissions:</b>", ""]
        for sub in recent:
            ans = sub.get("answers", {})
            service = survey.format_answer_label("service_type", ans.get("service_type", ""), lang)
            phone = html.escape(ans.get("phone", "—"))
            lines.append(
                f"• <b>#{sub['id']}</b> {html.escape(sub['full_name'])} — {html.escape(service)} | {phone}"
            )
        await callback.message.answer("\n".join(lines))
