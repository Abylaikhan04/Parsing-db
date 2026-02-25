#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Добавление photo_url к ресторанам Астаны
Формат: /images/restaurants_astana/{название}_{id}.jpg
"""
import json
import re

# ID смещение для Астаны (из базы данных последний ID Алматы = 2444)
RESTAURANT_ID_START = 2445

def transliterate(text):
    """Транслитерация кириллицы в латиницу"""
    translit_map = {
        'А': 'A', 'Б': 'B', 'В': 'V', 'Г': 'G', 'Д': 'D', 'Е': 'E', 'Ё': 'Yo',
        'Ж': 'Zh', 'З': 'Z', 'И': 'I', 'Й': 'Y', 'К': 'K', 'Л': 'L', 'М': 'M',
        'Н': 'N', 'О': 'O', 'П': 'P', 'Р': 'R', 'С': 'S', 'Т': 'T', 'У': 'U',
        'Ф': 'F', 'Х': 'Kh', 'Ц': 'Ts', 'Ч': 'Ch', 'Ш': 'Sh', 'Щ': 'Shch',
        'Ъ': '', 'Ы': 'Y', 'Ь': '', 'Э': 'E', 'Ю': 'Yu', 'Я': 'Ya',
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'yo',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'kh', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'shch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
        'Ә': 'A', 'ә': 'a', 'Ғ': 'G', 'ғ': 'g', 'Қ': 'K', 'қ': 'k',
        'Ң': 'N', 'ң': 'n', 'Ө': 'O', 'ө': 'o', 'Ұ': 'U', 'ұ': 'u',
        'Ү': 'U', 'ү': 'u', 'Һ': 'H', 'һ': 'h', 'І': 'I', 'і': 'i'
    }
    result = ''
    for char in text:
        result += translit_map.get(char, char)
    return result

def generate_photo_url(name, restaurant_id):
    """Генерация URL фото ресторана"""
    if not name:
        return f'/images/restaurants_astana/restaurant_{restaurant_id}.jpg'
    
    # Транслитерация
    transliterated = transliterate(name)
    
    # Очистка: только буквы, цифры, пробелы
    cleaned = ''.join(c if c.isalnum() or c.isspace() else '' for c in transliterated)
    cleaned = cleaned.strip().lower()
    cleaned = '_'.join(cleaned.split())
    
    if not cleaned:
        cleaned = f'restaurant_{restaurant_id}'
    
    # Ограничиваем длину
    if len(cleaned) > 50:
        cleaned = cleaned[:50]
    
    return f'/images/restaurants_astana/{cleaned}_{restaurant_id}.jpg'

print("="*70)
print("ДОБАВЛЕНИЕ PHOTO_URL К РЕСТОРАНАМ АСТАНЫ")
print("="*70)

# Загружаем рестораны
print("\nЧитаю JSON файл...")
with open('astana_wolt_restaurants_CORRECT.json', 'r', encoding='utf-8') as f:
    restaurants = json.load(f)

print(f"Найдено ресторанов: {len(restaurants)}")

# Добавляем photo_url
print("\nДобавляю photo_url...")
for idx, restaurant in enumerate(restaurants, start=RESTAURANT_ID_START):
    name = restaurant.get('name', 'Без названия')
    restaurant_id = idx
    photo_url = generate_photo_url(name, restaurant_id)
    restaurant['photo_url'] = photo_url
    
    if idx <= RESTAURANT_ID_START + 5:  # Показываем первые 5 примеров
        print(f"  [{restaurant_id}] {name}")
        print(f"       -> {photo_url}")

# Сохраняем обновленный файл
print("\nСохраняю обновленный JSON...")
with open('astana_wolt_restaurants_CORRECT.json', 'w', encoding='utf-8') as f:
    json.dump(restaurants, f, ensure_ascii=False, indent=2)

print("\n" + "="*70)
print("ГОТОВО!")
print("="*70)
print(f"Обновлено ресторанов: {len(restaurants)}")
print(f"Файл: astana_wolt_restaurants_CORRECT.json")
print("\nПримеры URL:")
for idx in range(min(5, len(restaurants))):
    r = restaurants[idx]
    print(f"  {r['name']}: {r['photo_url']}")
print("="*70)
