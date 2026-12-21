<div align="center">

# Smart Survey & Lead-Gen Telegram Bot

**Aqlli So'rovnoma, Mijoz (Lead) Yig'ish, SQLite Statistika va Avtomatik Excel Eksport Boti**

[![CI Tests](https://github.com/oybeksherbotayev/tg-survey-analytics-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/oybeksherbotayev/tg-survey-analytics-bot/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![aiogram 3](https://img.shields.io/badge/Telegram-aiogram%203-26A5E4?logo=telegram&logoColor=white)](https://docs.aiogram.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-10b981.svg)](LICENSE)

[English](README.md) | **O'zbekcha**

</div>

---

## Loyiha Haqida

**Smart Survey & Lead-Gen Telegram Bot** — o'quv markazlari, onlayn do'konlar, klinikalar, IT agentliklar va frilanserlar uchun mo'ljallangan **aiogram 3** biznes botidir. U mijozlardan so'rovnoma yoki buyurtma anketasini avtomatik yig'adi, darhol adminga xabar yuboradi, natijalarni bazada saqlaydi va 1 bosishda chiroyli **Excel (`.xlsx`)** hisobot chiqarib beradi.

Eng katta afzalligi — savollar Python kodining ichiga qattiq yozilmagan: barcha savollar va shartli o'tishlar [`surveys/client_intake.json`](surveys/client_intake.json) faylida turadi. Istalgan yangi mijoz biznesi uchun uni 5–15 daqiqada moslab berish mumkin!

---

## Asosiy Imkoniyatlar

- **Ikki tilli interfeys (`O'zbekcha` / `English`)** — foydalanuvchi `/start` da tilni tanlaydi.
- **Aqlli shartli o'tish (Branching Logic)** — oldingi javobga qarab keyingi savol o'zgaradi (masalan, *Telegram Bot* tanlansa bot turlari so'raladi, *Web Sayt* tanlansa sayt turlari so'raladi).
- **To'liq tekshiruv (Validation)** — tugmali tanlov, 1–5 yulduzli baholash, Telegram kontakt tugmasi orqali telefon yuborish, `+998` formatga avtomatik keltirish va ixtiyoriy izohni o'tkazib yuborish (`O'tkazib yuborish`).
- **Darhol Admin Bildirishnomasi** — mijoz anketani tugatishi bilan adminga tayyor ariza keladi.
- **Admin Boshqaruv Paneli (`/admin`, `/stats`, `/export`)**:
  - Jonli statistika (jami arizalar, noyob foydalanuvchilar, foizli taqsimot, o'rtacha ball);
  - Oxirgi 5 ta arizani ko'rish;
  - **2 varaqli bezatilgan Excel (`.xlsx`)** va **CSV** faylni to'g'ridan-to'g'ri Telegram chatda yuklab olish.
- **Oflayn Demo Rejim** — bot tokenisiz ham `python run_demo.py` orqali sinov ma'lumotlari va tayyor Excel hisobot yaratish mumkin.

---

## O'rnatish va Ishga Tushirish

### 1. Repozitoriyni yuklab olish va kutubxonalarni o'rnatish

```bash
git clone https://github.com/oybeksherbotayev/tg-survey-analytics-bot.git
cd tg-survey-analytics-bot
pip install -r requirements.txt
```

### 2. Oflayn Demo Rejimda Sinab Ko'rish (Tokensiz)

```bash
python run_demo.py
```

Natijada terminalda statistika jadvali chiqadi hamda `samples/output/` papkasida tayyor `sample_analytics.xlsx` (Excel) va `sample_responses.csv` fayllari yaratiladi.

### 3. Jonli Telegram Botni Ishga Tushirish

1. `.env.example` faylidan `.env` nusxa oling va ichiga `@BotFather` tokeningiz hamda Telegram ID'ingizni yozing:
   ```env
   BOT_TOKEN=123456:ABC-your-real-token
   ADMIN_IDS=123456789
   DEFAULT_LANG=uz
   ```
2. Botni yoqing:
   ```bash
   python run_bot.py
   ```
3. *(Xavfsizlik eslatmasi: `.env` fayli `.gitignore` ga kiritilgan — tokeningiz hech qachon GitHub'ga chiqib ketmaydi!)*

---

## Testlarni Ishga Tushirish

```bash
python -m unittest discover -s tests -v
```

---

## Litsenziya

[MIT License](LICENSE) asosida tarqatiladi.
