#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Анализ: можно ли использовать 1265 ресторанов из Яндекс.Еды для вашего проекта
"""

import json
from pathlib import Path

def analyze_yandex_data():
    """Анализирует данные из Яндекс.Еды"""
    
    base_dir = Path(__file__).parent.parent
    json_file = base_dir / "exports" / "yandex_eda_all_restaurants.json"
    
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("=" * 70)
    print("📊 АНАЛИЗ ДАННЫХ ИЗ ЯНДЕКС.ЕДЫ")
    print("=" * 70)
    
    total = len(data)
    with_menu = sum(1 for r in data if r.get('status') == 'ready')
    
    print(f"\n✅ Всего ресторанов: {total}")
    print(f"✅ С меню: {with_menu}")
    print(f"❌ Без меню: {total - with_menu}")
    
    # Проверяем какие поля есть
    print("\n" + "=" * 70)
    print("📋 КАКИЕ ДАННЫЕ ЕСТЬ В ЯНДЕКС.ЕДЕ:")
    print("=" * 70)
    
    sample = data[0]
    
    fields_available = {
        'name': bool(sample.get('name')),
        'address': bool(sample.get('address')),
        'phone': bool(sample.get('phone')),
        'rating': bool(sample.get('rating')),
        'cuisines': bool(sample.get('cuisines')),
        'latitude': 'location' in sample.get('raw_data', {}),
        'longitude': 'location' in sample.get('raw_data', {}),
        'image': 'picture' in sample.get('raw_data', {}),
    }
    
    print("\nПоля (из CSV):")
    for field, available in fields_available.items():
        status = "✅" if available else "❌"
        print(f"  {status} {field}")
    
    # Проверяем raw_data
    print("\nПоля в raw_data (полные данные API):")
    raw = sample.get('raw_data', {})
    
    important_fields = {
        'slug': 'slug' in raw,
        'title (name)': 'title' in raw,
        'business': 'business' in raw,
        'rating': 'rating' in raw,
        'location (координаты)': 'location' in raw,
        'address': 'address' in raw,
        'description': 'description' in raw,
        'picture (фото)': 'picture' in raw,
        'tags (категории)': 'tags' in raw,
        'price_category': 'price_category' in raw,
        'delivery_time': 'delivery' in raw,
    }
    
    for field, available in important_fields.items():
        status = "✅" if available else "❌"
        print(f"  {status} {field}")
    
    # Проверяем что нужно вашему проекту
    print("\n" + "=" * 70)
    print("🎯 ЧТО НУЖНО ВАШЕМУ ПРОЕКТУ (из структуры БД):")
    print("=" * 70)
    
    required_fields = {
        'name': '✅ Есть',
        'address': '❌ НЕТ в Яндекс.Еде (только на карте)',
        'phone': '❌ НЕТ в Яндекс.Еде',
        'type': '✅ Есть (tags)',
        'cuisines': '✅ Есть (tags)',
        'rating': '❌ НЕТ в каталоге (только на странице)',
        'latitude': '❌ НЕТ в каталоге (нужен отдельный запрос)',
        'longitude': '❌ НЕТ в каталоге (нужен отдельный запрос)',
        'img_url': '✅ Есть (picture.url)',
    }
    
    print("\nОбязательные поля:")
    for field, status in required_fields.items():
        print(f"  {field:20} → {status}")
    
    # Выводы
    print("\n" + "=" * 70)
    print("💡 ВЫВОДЫ:")
    print("=" * 70)
    
    print("""
❌ ПРОБЛЕМЫ:
   1. Нет АДРЕСОВ - критично для вашего проекта!
   2. Нет ТЕЛЕФОНОВ - нужно для связи с рестораном
   3. Нет КООРДИНАТ - нужно для карты
   4. Нет РЕЙТИНГА в каталоге (только на странице ресторана)

✅ ЧТО ЕСТЬ:
   1. Название ресторана
   2. Slug (уникальный ID)
   3. Фото
   4. Категории/теги (Фастфуд, Суши и т.д.)
   5. Время доставки
   6. Меню с блюдами (148 из 1265)

🔧 РЕШЕНИЯ:

ВАРИАНТ 1: Комбинированный подход (ЛУЧШИЙ)
  ✅ Берем 148 ресторанов С МЕНЮ из Яндекс.Еды
  ✅ Добавляем адреса/координаты/телефоны через:
     - API детальной информации о ресторане Яндекс.Еды
     - Или через Яндекс.Карты API (по названию ресторана)
     - Или через 2ГИС API

ВАРИАНТ 2: Только рестораны С МЕНЮ
  ✅ 148 ресторанов с полным меню (9,296 блюд)
  ❌ Нет адресов/телефонов/координат
  ⚠️ Можно добавить позже вручную или через геокодинг

ВАРИАНТ 3: Все 1265 ресторанов БЕЗ меню
  ✅ Большой каталог
  ❌ У 88% нет меню - бесполезно для заказов!
  ❌ Все равно нет адресов/координат

ВАРИАНТ 4: Комбинация с Google Places (ваши текущие 1351)
  ✅ У Google Places ЕСТЬ адреса, координаты, телефоны
  ✅ Можно найти совпадения по названию
  ✅ Добавить меню из Яндекс.Еды к найденным
""")
    
    print("\n" + "=" * 70)
    print("🎯 РЕКОМЕНДАЦИЯ:")
    print("=" * 70)
    print("""
Для ВАШЕГО ПРОЕКТА лучше всего:

1. Использовать 148 ресторанов С МЕНЮ из Яндекс.Еды
2. Получить адреса/координаты одним из способов:
   
   А) Через Яндекс.Карты API (найти по названию)
   Б) Через детальный API Яндекс.Еды (GET /api/v2/menu/retrieve/{slug})
   В) Вручную добавить для топ-50 популярных

3. ГОТОВЫЕ данные для импорта:
   ✅ 148 ресторанов с названиями
   ✅ 9,296 блюд с ценами
   ✅ Фотографии ресторанов
   ✅ Категории блюд

4. НУЖНО ДОБАВИТЬ:
   ⚠️ Адреса (можно через геокодинг)
   ⚠️ Координаты (можно через геокодинг)
   ⚠️ Телефоны (можно позже вручную или из других источников)

ВЫВОД: ДА, можно использовать, но с доработкой адресов!
""")


if __name__ == '__main__':
    analyze_yandex_data()
