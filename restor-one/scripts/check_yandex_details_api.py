#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Проверка: есть ли адреса/координаты в детальном API Яндекс.Еды
"""

import json
import httpx
from pathlib import Path


def check_restaurant_details(slug):
    """Проверяет детальную информацию о ресторане"""
    
    url = f"https://eda.yandex.kz/api/v2/menu/retrieve/{slug}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json',
        'x-device-id': 'web-test',
        'x-platform': 'web',
    }
    
    try:
        response = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
        if response.status_code == 200:
            data = response.json()
            return data
    except Exception as e:
        print(f"Ошибка: {e}")
    
    return None


def main():
    print("=" * 70)
    print("🔍 ПРОВЕРКА ДЕТАЛЬНОГО API ЯНДЕКС.ЕДЫ")
    print("=" * 70)
    
    # Тестируем на нескольких ресторанах
    test_slugs = [
        'doner_na_satpayeva_fxkz3',
        'burger_na_satpayeva_6schq',
        'kfc_idztr',
    ]
    
    for slug in test_slugs:
        print(f"\n📍 Проверка: {slug}")
        print("-" * 70)
        
        data = check_restaurant_details(slug)
        
        if not data:
            print("❌ Не удалось получить данные")
            continue
        
        payload = data.get('payload', {})
        place = payload.get('place', {})
        
        # Проверяем наличие важных полей
        fields = {
            'name': place.get('name', place.get('title')),
            'address': place.get('address', {}).get('full') or place.get('location', {}).get('address'),
            'latitude': place.get('location', {}).get('latitude'),
            'longitude': place.get('location', {}).get('longitude'),
            'phone': place.get('contacts', {}).get('phone'),
            'rating': place.get('rating'),
            'description': place.get('description'),
        }
        
        print("\nПолученные данные:")
        for field, value in fields.items():
            status = "✅" if value else "❌"
            display_value = value if value else "НЕТ"
            if isinstance(display_value, str) and len(display_value) > 60:
                display_value = display_value[:60] + "..."
            print(f"  {status} {field:15} = {display_value}")
    
    print("\n" + "=" * 70)
    print("💡 ВЫВОД:")
    print("=" * 70)
    print("""
Детальный API (/api/v2/menu/retrieve/{slug}) может содержать:
✅ Адрес
✅ Координаты
✅ Рейтинг
❓ Телефон (зависит от ресторана)

РЕШЕНИЕ: Можно получить недостающие данные через детальный API!
""")


if __name__ == '__main__':
    main()
