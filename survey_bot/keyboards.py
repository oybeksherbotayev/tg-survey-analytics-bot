"""Inline and reply keyboards for the Telegram Survey Bot."""

from __future__ import annotations

from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from survey_bot.i18n import t
from survey_bot.survey_engine import Question


def language_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="O'zbekcha (UZ)", callback_data="lang:uz"),
        InlineKeyboardButton(text="English (EN)", callback_data="lang:en"),
    )
    return builder.as_markup()


def welcome_keyboard(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_start_survey"), callback_data="survey:start")
    )
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_change_lang"), callback_data="survey:choose_lang")
    )
    return builder.as_markup()


def choice_keyboard(question: Question, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for opt in question.options:
        builder.row(
            InlineKeyboardButton(
                text=opt.label(lang),
                callback_data=f"ans:{question.id}:{opt.value}",
            )
        )
    builder.row(InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="survey:cancel"))
    return builder.as_markup()


def rating_keyboard(question: Question, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    stars = [
        InlineKeyboardButton(text=f"{i} ★", callback_data=f"ans:{question.id}:{i}")
        for i in range(1, 6)
    ]
    builder.row(*stars)
    builder.row(InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="survey:cancel"))
    return builder.as_markup()


def phone_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t(lang, "btn_share_phone"), request_contact=True)],
            [KeyboardButton(text=t(lang, "btn_cancel"))],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def optional_text_keyboard(question: Question, lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    if not question.required:
        builder.row(
            InlineKeyboardButton(
                text=t(lang, "btn_skip"),
                callback_data=f"skip:{question.id}",
            )
        )
    builder.row(InlineKeyboardButton(text=t(lang, "btn_cancel"), callback_data="survey:cancel"))
    return builder.as_markup()


def admin_keyboard(lang: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text=t(lang, "btn_stats"), callback_data="admin:stats"))
    builder.row(
        InlineKeyboardButton(text=t(lang, "btn_export_xlsx"), callback_data="admin:export_xlsx"),
        InlineKeyboardButton(text=t(lang, "btn_export_csv"), callback_data="admin:export_csv"),
    )
    builder.row(InlineKeyboardButton(text=t(lang, "btn_recent"), callback_data="admin:recent"))
    return builder.as_markup()
