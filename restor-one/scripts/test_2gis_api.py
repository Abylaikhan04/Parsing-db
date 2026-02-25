"""
Тестовый скрипт для проверки 2GIS API
"""

import httpx
import json

API_KEY = "f405caee-425c-48c4-8b7d-d18128b938f0"

# Тестовый запрос
url = "https://catalog.api.2gis.com/3.0/items"

params = {
    "key": API_KEY,
    "q": "кафе",
    "location": "76.945465,43.238293",  # Алматы
    "radius": 5000,
    "type": "branch",
    "locale": "ru_KZ",
    "page_size": 5
}

print("🔍 Тестовый запрос к 2GIS API:")
print(f"URL: {url}")
print(f"Параметры: {json.dumps(params, indent=2, ensure_ascii=False)}")
print("-" * 60)

try:
    response = httpx.get(url, params=params, timeout=30)
    print(f"Статус: {response.status_code}")
    print(f"URL запроса: {response.url}")
    print("-" * 60)
    
    data = response.json()
    print(json.dumps(data, indent=2, ensure_ascii=False))
    
except Exception as e:
    print(f"❌ Ошибка: {e}")
