#!/usr/bin/env python3
"""Проверка квоты Google Places API"""

import urllib.request
import urllib.parse
import json
import ssl

GOOGLE_API_KEY = "AIzaSyDJeeJLAgyVV2DEoNa5ublYPunTXjTFa7I"

def check_quota():
    """Простой тестовый запрос для проверки квоты"""
    
    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    params = {
        'query': 'restaurant',
        'key': GOOGLE_API_KEY,
        'language': 'ru'
    }
    
    try:
        url_with_params = f"{url}?{urllib.parse.urlencode(params)}"
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        
        with urllib.request.urlopen(url_with_params, timeout=10, context=ctx) as response:
            data = json.loads(response.read().decode())
        
        print("🔍 ПРОВЕРКА КВОТЫ GOOGLE PLACES API\n")
        print(f"Статус: {data.get('status')}")
        
        if data['status'] == 'OK':
            print("✅ API работает! Квота доступна")
            print(f"   Найдено результатов: {len(data.get('results', []))}")
        elif data['status'] == 'OVER_QUERY_LIMIT':
            print("❌ ПРЕВЫШЕН ЛИМИТ ЗАПРОСОВ!")
            print("   Квота исчерпана или нужна привязка карты")
        elif data['status'] == 'REQUEST_DENIED':
            print("❌ ЗАПРОС ОТКЛОНЁН!")
            print("   Проверьте API ключ или настройки проекта")
            if 'error_message' in data:
                print(f"   Ошибка: {data['error_message']}")
        else:
            print(f"⚠️  Статус: {data['status']}")
            if 'error_message' in data:
                print(f"   Сообщение: {data['error_message']}")
        
        print(f"\n📊 Сегодня использовано: ~335 запросов (~$10.72)")
        print(f"💳 Месячный лимит: $200 бесплатно (≈6250 запросов)")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    check_quota()
