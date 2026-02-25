# restor-one

Backend-платформа для автоматического сбора ресторанов и их меню (API + AI, на будущее).

Ключевая идея архитектуры:

- **Dish (блюдо) — глобальная сущность (единый реестр блюд)**
- **Menu — это связь Restaurant ↔ Dish**, которая хранит цену и параметры (валюта, вес, доступность)

Это позволяет:

- не дублировать одинаковые блюда по тысячам ресторанов
- делать поиск блюда по всем ресторанам
- строить аналитику и карту поверх единых сущностей

---

## Технологии

- Python 3.12+
- FastAPI
- PostgreSQL
- SQLAlchemy 2.x (async)

Зависимости перечислены в `requirements.txt`.

---

## Структура проекта

```
restor-one/
├── app/
│   ├── main.py                  # точка входа FastAPI
│   ├── config.py                # env, API keys
│   ├── db.py                    # подключение к БД (async engine + session)
│   ├── schemas.py               # Pydantic схемы для API
│   ├── models/                  # SQLAlchemy модели
│   │   ├── restaurant.py
│   │   ├── dish.py
│   │   └── restaurant_menu.py
│   ├── services/                # бизнес-логика
│   │   ├── google_places.py
│   │   ├── menu_parser.py
│   │   └── normalizer.py
│   └── api/                     # HTTP endpoints
│       ├── restaurants.py
│       └── menu.py
├── scripts/                     # оффлайн-импорт
│   ├── import_restaurants.py
│   ├── import_menu.py
│   └── sample_menu.json
├── requirements.txt
├── .env.example
└── README.md
```

---

## Экспорт в phpMyAdmin (MariaDB) + фото меню (ссылки)

В папке `scripts/` есть оффлайн-скрипт:
- `scripts/almaty_stepwise_real_menus_mysql_sql.py`

Он генерирует SQL-файлы для импорта в phpMyAdmin:
- `00_step0_create_restaurant_menu_images.sql` — (опционально) создаёт таблицу `restaurant_menu_images`
- `01_step1_almaty_all_restaurants_candidates.sql` — вставка заведений в `restaurants`
- `02_step2_update_restaurants_with_real_menu.sql` — обновления полей ресторана (если нашли сайт/картинку)
- `03_step2_insert_dishes.sql` — вставка блюд в `dishes` (best-effort)
- `04_step2_insert_restaurant_dishes.sql` — связи `restaurant_dishes`
- `05_step3_optional_cleanup_noop.sql` — no-op
- `06_step1b_insert_restaurant_menu_images.sql` — (опционально) ссылки/референсы на фото меню из Google Places
- `99_all_steps_combined.sql` — один файл со всеми шагами (удобно импортировать)

Про фото-меню:
- В `restaurant_menu_images.img_url` сохраняется **photo resource name** из Places API (например `places/.../photos/...`), а не “вечная ссылка на jpg”.
- Текст меню можно распознавать **локально** (OCR без сторонних OCR API) и сохранять в `restaurant_menu_images.ocr_text` / а также добавлять блюда в `dishes`.

Важно: этот экспорт предназначен для схемы MariaDB/дампа, который ты импортируешь в phpMyAdmin.

## Сущности и связи (модель данных)

### Restaurant

Хранит ресторан и базовую гео/мета информацию.

Поля (основные):

- `id` — PK
- `name`
- `address`, `city`
- `latitude`, `longitude`
- `rating`
- `external_place_id` — внешний ID (например Google Places), используется для дедупликации

### Dish (Dish Registry)

Глобальная таблица блюд.

Поля:

- `id` — PK
- `name` — оригинальное имя (как встретилось в меню)
- `normalized_name` — нормализованное имя для дедупликации и поиска

Нормализация сейчас простая (см. `app/services/normalizer.py`):

- lowercase
- удаление пунктуации
- схлопывание пробелов

### RestaurantMenu (связь Restaurant ↔ Dish)

Это НЕ “меню как список”, а именно связь:

- `restaurant_id` → Restaurant
- `dish_id` → Dish

Параметры позиции меню:

- `price` (Numeric)
- `currency` (по умолчанию `RUB`)
- `weight` (строка: `300g`, `200ml` и т.п.)
- `available` (bool)

> Сейчас допускается много строк меню на одну пару `restaurant_id + dish_id`.
> Для продакшена обычно добавляют уникальность на пару и делают upsert/обновление.

---

## Конфигурация (.env)

Создай `.env` в корне `restor-one/` (рядом с `requirements.txt`).

Пример (см. `.env.example`):

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/restor_one
GOOGLE_PLACES_API_KEY=
APP_STEP=6
```

### DATABASE_URL

Поддерживаемые варианты:

- `postgresql+asyncpg://...` (рекомендуется)
- `postgresql://...`

Внутри приложения URL автоматически приводится к async-драйверу.

---

## Запуск

### 1) Установка зависимостей

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2) PostgreSQL

Подними PostgreSQL и создай базу данных `restor_one`.

### 3) Запуск API

```bash
uvicorn app.main:app --reload
```

### Шаги 1→6 (без перескоков)

Проект поддерживает параметр `APP_STEP` (через `.env`), чтобы можно было идти строго по шагам:

- `APP_STEP=1` — только `/health` (DB не нужен)
- `APP_STEP=2` — проверка подключения к БД на старте (без моделей)
- `APP_STEP=3` — авто-создание таблицы `Restaurant` (dev)
- `APP_STEP=4` — включается `GET /restaurants`
- `APP_STEP=5` — создаются таблицы `Dish` и `RestaurantMenu`
- `APP_STEP=6` — включаются `/menu/...` эндпоинты и end-to-end сценарий

Swagger UI:

- http://127.0.0.1:8000/docs

Healthcheck:

- http://127.0.0.1:8000/health

> На старте приложения в dev-режиме выполняется `create_all` (создание таблиц).
> Для продакшена лучше перейти на миграции (Alembic).

---

## API (эндпоинты)

### Restaurants

#### GET `/restaurants`

Возвращает список ресторанов.

Пример:

```bash
curl "http://127.0.0.1:8000/restaurants"
```

### Menu

#### GET `/menu/restaurant/{restaurant_id}`

Возвращает меню конкретного ресторана (список связей `RestaurantMenu` + вложенный `Dish`).

Пример:

```bash
curl "http://127.0.0.1:8000/menu/restaurant/1"
```

#### GET `/menu/search/dish?q=...`

Ищет блюдо по `normalized_name` и возвращает:

- само блюдо
- количество ресторанов, где оно встречается

Пример:

```bash
curl "http://127.0.0.1:8000/menu/search/dish?q=борщ"
```

---

## Скрипты импорта (offline)

Скрипты лежат в `scripts/` и используют ту же БД.

### 1) Импорт ресторанов (Google Places)

```bash
# По умолчанию импортирует рестораны для Алматы, Шымкент, Астана
python scripts/import_restaurants.py

# Явно указать города (через запятую)
python scripts/import_restaurants.py --cities "Алматы,Шымкент,Астана"

# Legacy режим: один произвольный запрос
python scripts/import_restaurants.py --query "рестораны Алматы" --city "Алматы"
```

Важно:

- нужен `GOOGLE_PLACES_API_KEY`
- используется Places API `places:searchText` (тип `restaurant` + гео-bias по центру города)

### 2) Импорт меню из JSON

Есть пример файла: `scripts/sample_menu.json`.

Команда:

```bash
python scripts/import_menu.py --restaurant-id 1 --file scripts/sample_menu.json
```

Логика:

- каждый item нормализуется
- `Dish` ищется по `normalized_name`
- если не найден — создаётся
- затем создаётся строка `RestaurantMenu`

---

## Типичный сценарий проверки (локально)

1) Запусти API
2) Создай один ресторан (пока руками через БД) или импортом
3) Импортируй меню из `scripts/sample_menu.json`
4) Проверь:

- `GET /restaurants`
- `GET /menu/restaurant/1`
- `GET /menu/search/dish?q=...`

---

## Troubleshooting

### Ошибка: `GOOGLE_PLACES_API_KEY is not set`

Задай `GOOGLE_PLACES_API_KEY` в `.env`, либо не запускай `import_restaurants.py`.

### Ошибка подключения к БД

Проверь:

- PostgreSQL запущен
- база `restor_one` существует
- `DATABASE_URL` корректный (логин/пароль/host/port)

---

## Roadmap (следующие шаги)

Рекомендуемые улучшения для “production-ready”:

1) Alembic миграции вместо `create_all`
2) Unique constraint на `(restaurant_id, dish_id)` и upsert меню (обновление цены/доступности)
3) Версионирование/история цен
4) Нормализация блюд: единицы измерения, стоп-слова, синонимы, эмбеддинги
5) Пакетная загрузка/очереди (Celery/RQ) для массового импорта
6) Полнотекстовый поиск (Postgres FTS) и/или векторный поиск

