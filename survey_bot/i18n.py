"""Bilingual (Uzbek / English) interface messages for the Telegram Survey Bot."""

from __future__ import annotations

from typing import Dict

MESSAGES: Dict[str, Dict[str, str]] = {
    "uz": {
        "choose_lang": "Assalomu alaykum! Tilni tanlang / Please choose your language:",
        "welcome": (
            "<b>{title}</b>\n\n"
            "{description}\n\n"
            "Boshlash uchun pastdagi tugmani bosing."
        ),
        "btn_start_survey": "So'rovnomani boshlash",
        "btn_change_lang": "Tilni o'zgartirish (UZ/EN)",
        "btn_cancel": "Bekor qilish",
        "btn_skip": "O'tkazib yuborish",
        "btn_share_phone": "Telefon raqamni yuborish",
        "step_progress": "<i>Bosqich {step}/{total}</i>",
        "invalid_choice": "Iltimos, tugmalardan birini tanlang.",
        "invalid_rating": "Iltimos, 1 dan 5 gacha baho tanlang.",
        "invalid_phone": "Iltimos, to'g'ri telefon raqam kiriting (masalan: +998901234567) yoki tugma orqali yuboring.",
        "invalid_text": "Iltimos, kamida 2 ta belgidan iborat matn kiriting.",
        "cancelled": "So'rovnoma bekor qilindi. Qaytadan boshlash uchun /start bosing.",
        "completed": (
            "Rahmat! Javoblaringiz muvaffaqiyatli qabul qilindi.\n\n"
            "<b>Ariza raqami:</b> #{submission_id}\n"
            "Mutaxassisimiz tez orada siz bilan bog'lanadi."
        ),
        "admin_only": "Bu buyruq faqat administratorlar uchun.",
        "admin_menu": "<b>Admin Boshqaruv Paneli</b>\n\nKerakli bo'limni tanlang:",
        "btn_stats": "Jonli statistika",
        "btn_export_xlsx": "Excel (.xlsx) yuklab olish",
        "btn_export_csv": "CSV yuklab olish",
        "btn_recent": "Oxirgi 5 ta ariza",
        "no_data": "Hozircha saqlangan arizalar yo'q.",
        "new_lead_header": "<b>YANGI ARIZA / SO'ROVNOMA (#{submission_id})</b>",
        "export_ready": "Hisobot tayyor! Jami yozuvlar: <b>{count}</b>",
    },
    "en": {
        "choose_lang": "Welcome! Please choose your language / Tilni tanlang:",
        "welcome": (
            "<b>{title}</b>\n\n"
            "{description}\n\n"
            "Tap the button below to begin."
        ),
        "btn_start_survey": "Start Survey",
        "btn_change_lang": "Switch Language (UZ/EN)",
        "btn_cancel": "Cancel",
        "btn_skip": "Skip",
        "btn_share_phone": "Share Phone Number",
        "step_progress": "<i>Step {step}/{total}</i>",
        "invalid_choice": "Please select one of the provided options.",
        "invalid_rating": "Please pick a rating from 1 to 5.",
        "invalid_phone": "Please enter a valid phone number (e.g., +998901234567) or tap Share Phone.",
        "invalid_text": "Please enter at least 2 characters.",
        "cancelled": "Survey cancelled. Send /start anytime to begin again.",
        "completed": (
            "Thank you! Your responses have been recorded.\n\n"
            "<b>Submission ID:</b> #{submission_id}\n"
            "Our team will contact you shortly."
        ),
        "admin_only": "This command is restricted to administrators.",
        "admin_menu": "<b>Admin Analytics Panel</b>\n\nSelect an action below:",
        "btn_stats": "Live Statistics",
        "btn_export_xlsx": "Download Excel (.xlsx)",
        "btn_export_csv": "Download CSV",
        "btn_recent": "Latest 5 Leads",
        "no_data": "No submissions recorded yet.",
        "new_lead_header": "<b>NEW SURVEY SUBMISSION (#{submission_id})</b>",
        "export_ready": "Export ready! Total records: <b>{count}</b>",
    },
}


def t(lang: str, key: str, **kwargs: object) -> str:
    """Return localized string with optional format placeholders."""
    table = MESSAGES.get(lang, MESSAGES["uz"])
    template = table.get(key, MESSAGES["en"].get(key, key))
    return template.format(**kwargs) if kwargs else template
