# Volontyor+ — Django/DRF + PostgreSQL + Vercel

Bu loyiha berilgan `Volontyor+` frontendini real backend va online database bilan ishlaydigan full-stack versiyaga aylantiradi.

## Stack

- Frontend: mavjud single-file HTML/CSS/JS, API bilan ishlashga moslashtirilgan
- Backend: Python + Django + Django REST Framework
- Auth: JWT (access + refresh)
- Production database: PostgreSQL (`DATABASE_URL`), Neon tavsiya qilinadi
- Hosting: Vercel (Django zero-config deployment)
- QR: frontendda `qrcodejs` va `html5-qrcode`

## Backendga ko'chirilgan funksiyalar

- Volontyor register/login
- Admin/Mentor register/login (`STAFF_ACCESS_CODE` server env orqali)
- Session create/delete/list
- Sessionga ro'yxatdan o'tish
- Har registration uchun unique QR code
- Mentor QR scan / manual check-in
- Mentor jamoasiga biriktirish
- Check-in +10 ball
- Winner +25 ball
- Best debater +15 ball
- Referral +5 ball
- Leaderboard va region filter
- User dashboard/history
- Point event log

## 1. Local ishga tushirish

Python 3.12+:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Django `.env`ni o'zi avtomatik o'qimaydi. Lokal test uchun envlarni terminalga export qiling yoki IDE/Vercel envdan foydalaning. Eng sodda variant:

```bash
export DJANGO_SECRET_KEY='dev-secret-change-me'
export STAFF_ACCESS_CODE='VOLPLUS-PRIVATE-2026'
python manage.py migrate
python manage.py runserver
```

So'ng `http://127.0.0.1:8000/` ni oching.

`DATABASE_URL` berilmasa faqat lokal development uchun SQLite ishlaydi. Production uchun albatta PostgreSQL ulang.

## 2. Neon online PostgreSQL

Neon'da project/database yarating va **pooled PostgreSQL connection string** oling. Uni quyidagicha environment variable sifatida qo'ying:

```env
DATABASE_URL=postgresql://USER:PASSWORD@HOST/DBNAME?sslmode=require
```

Vercel Marketplace orqali Neon ulasangiz, database connection environment variable sifatida projectga qo'shiladi. `settings.py` `DATABASE_URL` mavjud bo'lsa avtomatik Postgres'ga o'tadi.

## 3. Vercel deploy

2026-yildagi Vercel Django supportida `manage.py` va WSGI config avtomatik aniqlanadi; alohida `vercel.json` kerak emas.

1. Folderni GitHub repositoryga push qiling.
2. Vercel → **New Project** → repositoryni import qiling.
3. Environment Variables qo'shing:

```env
DJANGO_SECRET_KEY=<uzun-random-secret>
DATABASE_URL=<Neon pooled postgres URL>
STAFF_ACCESS_CODE=<faqat tashkilotchilar biladigan maxfiy kod>
DEBUG=0
ALLOWED_HOSTS=.vercel.app
DB_CONN_MAX_AGE=60
```

Agar custom domain ishlatsangiz `ALLOWED_HOSTS`ga ham qo'shing.

4. Deploy qiling. `pyproject.toml` ichidagi Vercel build script deploy vaqtida `python manage.py migrate --noinput` bajaradi.

> Preview deploymentlar uchun Neon database branching ishlatish xavfsizroq. Bitta production DBni previewlar bilan ulash schema migrationlarini ham productionga qo'llashi mumkin.

## 4. Birinchi Admin/Mentor

Frontendda:

`Kirish / Ro'yxatdan o'tish → Admin / Mentor → Yangi staff`

`Staff access code` maydoniga Vercel'dagi `STAFF_ACCESS_CODE` env qiymatini kiriting. Kod frontend source ichida yo'q va backendda tekshiriladi.

## API

- `GET /api/v1/health/`
- `POST /api/v1/auth/register/`
- `POST /api/v1/auth/login/`
- `POST /api/v1/auth/staff-register/`
- `POST /api/v1/auth/refresh/`
- `GET /api/v1/state/`
- `GET|POST /api/v1/sessions/`
- `DELETE /api/v1/sessions/<uuid>/`
- `POST /api/v1/sessions/<uuid>/register/`
- `POST /api/v1/checkin/`
- `POST /api/v1/award/`

## Google / Telegram login

Original frontenddagi Google va Telegram tugmalari UI sifatida qoldirilgan, lekin real OAuth credentials bo'lmagani uchun hozir telefon + parol autentifikatsiyasi ishlaydi. Google OAuth Client ID/Secret va Telegram Bot Token berilganda shu oqimni keyin real OAuthga ulash mumkin.

## Session cover rasmlari

Hozirgi prototip Vercel filesystemga fayl yozmaydi. Kichik cover rasm data-URL ko'rinishida PostgreSQLga saqlanadi (frontend ~1.4 MB limit qiladi). Productionda ko'p rasm ishlatilsa Cloudinary, Vercel Blob yoki S3ga o'tkazish tavsiya qilinadi.

## Tekshirish

```bash
python manage.py check
python manage.py test
```

`core/tests.py` register → session → registration → mentor check-in → winner ball flowini tekshiradi.
