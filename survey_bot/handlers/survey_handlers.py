"""Interactive multi-step FSM survey handlers with conditional branching."""

from __future__ import annotations

import logging
from typing import Dict

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from survey_bot.config import Settings
from survey_bot.database import SurveyDatabase
from survey_bot.exporter import format_lead_alert
from survey_bot.i18n import t
from survey_bot.keyboards import (
    choice_keyboard,
    language_keyboard,
    optional_text_keyboard,
    phone_keyboard,
    rating_keyboard,
    welcome_keyboard,
)
from survey_bot.survey_engine import Question, SurveyDefinition

logger = logging.getLogger(__name__)
router = Router(name="survey")


class SurveyFlow(StatesGroup):
    answering = State()


async def _send_question(target_msg: Message, survey: SurveyDefinition, q: Question, lang: str) -> None:
    step_idx, total = survey.step_position(q.id)
    header = t(lang, "step_progress", step=step_idx, total=total)
    text = f"{header}\n\n<b>{q.prompt(lang)}</b>"

    if q.qtype == "choice":
        await target_msg.answer(text, reply_markup=choice_keyboard(q, lang))
    elif q.qtype == "rating":
        await target_msg.answer(text, reply_markup=rating_keyboard(q, lang))
    elif q.qtype == "phone":
        await target_msg.answer(text, reply_markup=phone_keyboard(lang))
    else:
        await target_msg.answer(text, reply_markup=optional_text_keyboard(q, lang))


async def _advance_flow(
    target_msg: Message,
    state: FSMContext,
    bot: Bot,
    db: SurveyDatabase,
    survey: SurveyDefinition,
    settings: Settings,
    user_id: int,
    username: str,
    full_name: str,
    current_q: Question,
    normalized_answer: str,
) -> None:
    data = await state.get_data()
    lang: str = data.get("lang", settings.default_lang)
    answers: Dict[str, str] = dict(data.get("answers", {}))
    answers[current_q.id] = normalized_answer

    next_qid = survey.resolve_next(current_q, normalized_answer)
    if next_qid and next_qid in survey.questions:
        await state.update_data(answers=answers, current_qid=next_qid)
        next_q = survey.get_question(next_qid)
        await _send_question(target_msg, survey, next_q, lang)
        return

    # Completed survey -> save to SQLite & notify admins
    submission_id = await db.save_submission(
        survey_id=survey.survey_id,
        user_id=user_id,
        username=username,
        full_name=full_name,
        lang=lang,
        answers=answers,
    )
    await state.clear()
    await state.update_data(lang=lang)

    await target_msg.answer(
        t(lang, "completed", submission_id=submission_id),
        reply_markup=ReplyKeyboardRemove(),
    )

    alert_text = format_lead_alert(
        submission_id=submission_id,
        full_name=full_name,
        username=username,
        user_id=user_id,
        answers=answers,
        survey=survey,
        lang=settings.default_lang,
    )
    for admin_id in settings.admin_ids:
        try:
            await bot.send_message(chat_id=admin_id, text=alert_text)
        except Exception as exc:
            logger.warning("Failed to notify admin %s: %s", admin_id, exc)


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(t("uz", "choose_lang"), reply_markup=language_keyboard())


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext, settings: Settings) -> None:
    data = await state.get_data()
    lang = data.get("lang", settings.default_lang)
    await state.clear()
    await state.update_data(lang=lang)
    await message.answer(t(lang, "cancelled"), reply_markup=ReplyKeyboardRemove())


@router.callback_query(F.data.startswith("lang:"))
async def on_choose_lang(
    callback: CallbackQuery, state: FSMContext, survey: SurveyDefinition
) -> None:
    lang = callback.data.split(":", 1)[1]
    await state.update_data(lang=lang)
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(
            t(lang, "welcome", title=survey.title(lang), description=survey.description(lang)),
            reply_markup=welcome_keyboard(lang),
        )


@router.callback_query(F.data == "survey:choose_lang")
async def on_switch_lang(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.edit_text(t("uz", "choose_lang"), reply_markup=language_keyboard())


@router.callback_query(F.data == "survey:cancel")
async def on_cancel_callback(callback: CallbackQuery, state: FSMContext, settings: Settings) -> None:
    data = await state.get_data()
    lang = data.get("lang", settings.default_lang)
    await state.clear()
    await state.update_data(lang=lang)
    await callback.answer()
    if callback.message:
        await callback.message.answer(t(lang, "cancelled"), reply_markup=ReplyKeyboardRemove())


@router.callback_query(F.data == "survey:start")
async def on_start_survey(
    callback: CallbackQuery, state: FSMContext, survey: SurveyDefinition, settings: Settings
) -> None:
    data = await state.get_data()
    lang = data.get("lang", settings.default_lang)
    first_qid = survey.start_question
    await state.set_state(SurveyFlow.answering)
    await state.update_data(lang=lang, answers={}, current_qid=first_qid)
    await callback.answer()
    if callback.message:
        await _send_question(callback.message, survey, survey.get_question(first_qid), lang)


@router.callback_query(SurveyFlow.answering, F.data.startswith("ans:"))
async def on_inline_answer(
    callback: CallbackQuery,
    state: FSMContext,
    bot: Bot,
    db: SurveyDatabase,
    survey: SurveyDefinition,
    settings: Settings,
) -> None:
    _, qid, value = callback.data.split(":", 2)
    data = await state.get_data()
    lang = data.get("lang", settings.default_lang)
    if data.get("current_qid") != qid:
        await callback.answer()
        return

    q = survey.get_question(qid)
    ok, normalized, err_key = survey.validate_answer(q, value)
    if not ok:
        await callback.answer(t(lang, err_key), show_alert=True)
        return

    await callback.answer()
    if callback.message:
        chosen_label = survey.format_answer_label(qid, normalized, lang=lang)
        await callback.message.edit_text(f"<b>{q.prompt(lang)}</b>\n✓ {chosen_label}")
        await _advance_flow(
            target_msg=callback.message,
            state=state,
            bot=bot,
            db=db,
            survey=survey,
            settings=settings,
            user_id=callback.from_user.id,
            username=callback.from_user.username or "",
            full_name=callback.from_user.full_name,
            current_q=q,
            normalized_answer=normalized,
        )


@router.callback_query(SurveyFlow.answering, F.data.startswith("skip:"))
async def on_skip_optional(
    callback: CallbackQuery,
    state: FSMContext,
    bot: Bot,
    db: SurveyDatabase,
    survey: SurveyDefinition,
    settings: Settings,
) -> None:
    qid = callback.data.split(":", 1)[1]
    data = await state.get_data()
    if data.get("current_qid") != qid:
        await callback.answer()
        return

    q = survey.get_question(qid)
    if q.required:
        await callback.answer()
        return

    await callback.answer()
    if callback.message:
        await _advance_flow(
            target_msg=callback.message,
            state=state,
            bot=bot,
            db=db,
            survey=survey,
            settings=settings,
            user_id=callback.from_user.id,
            username=callback.from_user.username or "",
            full_name=callback.from_user.full_name,
            current_q=q,
            normalized_answer="",
        )


@router.message(SurveyFlow.answering)
async def on_text_or_contact_answer(
    message: Message,
    state: FSMContext,
    bot: Bot,
    db: SurveyDatabase,
    survey: SurveyDefinition,
    settings: Settings,
) -> None:
    data = await state.get_data()
    lang = data.get("lang", settings.default_lang)

    if message.text and message.text in (t("uz", "btn_cancel"), t("en", "btn_cancel")):
        await state.clear()
        await state.update_data(lang=lang)
        await message.answer(t(lang, "cancelled"), reply_markup=ReplyKeyboardRemove())
        return

    qid = data.get("current_qid")
    if not qid:
        return

    q = survey.get_question(qid)
    if q.qtype in ("choice", "rating"):
        await message.answer(t(lang, "invalid_choice" if q.qtype == "choice" else "invalid_rating"))
        return

    raw_val = ""
    if message.contact and message.contact.phone_number:
        raw_val = message.contact.phone_number
    elif message.text:
        raw_val = message.text

    ok, normalized, err_key = survey.validate_answer(q, raw_val)
    if not ok:
        await message.answer(t(lang, err_key))
        return

    await _advance_flow(
        target_msg=message,
        state=state,
        bot=bot,
        db=db,
        survey=survey,
        settings=settings,
        user_id=message.from_user.id,
        username=message.from_user.username or "",
        full_name=message.from_user.full_name,
        current_q=q,
        normalized_answer=normalized,
    )
