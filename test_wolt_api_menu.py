"""
ТЕСТ: Проверяем отдает ли Wolt API меню с ценами напрямую
Это может быть САМЫЙ БЫСТРЫЙ способ получить цены!
"""
import requests
import json

# Тестируем на KFC
venue_id = "62207e1f2d6bf7ce1cc0bd65"  # KFC Green
slug = "kfc-green"

print("="*70)
print("ТЕСТ WOLT API - ПОЛУЧЕНИЕ МЕНЮ С ЦЕНАМИ")
print("="*70)

# API endpoint для страницы ресторана - пробуем разные варианты
# Вариант 1: venue по ID
api_url = f"https://restaurant-api.wolt.com/v1/venues/{venue_id}/menu"

# Вариант 2: если не работает, попробуем страницу
# api_url = f"https://restaurant-api.wolt.com/v1/pages/venues/{slug}"

params = {
    'lat': '51.17165057',
    'lon': '71.43923724'
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}

print(f"\nЗапрос к API: {api_url}")
print(f"Параметры: {params}")

try:
    response = requests.get(api_url, params=params, headers=headers, timeout=10)
    print(f"\nСтатус: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        
        # Сохраняем полный ответ для анализа
        with open('test_wolt_api_response.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("✅ Ответ сохранен в test_wolt_api_response.json")
        
        # Ищем меню в структуре
        print("\n" + "="*70)
        print("АНАЛИЗ СТРУКТУРЫ ОТВЕТА")
        print("="*70)
        
        if 'results' in data:
            print(f"Найдено results: {len(data['results'])} элементов")
            
            # Проходим по sections
            for result in data['results']:
                if result.get('type') == 'items-section':
                    title = result.get('title', 'Без названия')
                    items = result.get('items', [])
                    print(f"\nСЕКЦИЯ: {title} ({len(items)} блюд)")
                    
                    # Показываем первые 5 блюд
                    for i, item in enumerate(items[:5], 1):
                        name = item.get('name', 'Без названия')
                        
                        # Ищем цену в разных местах
                        price = None
                        
                        # Вариант 1: baseprice
                        if 'baseprice' in item:
                            price = item['baseprice'] / 100  # центы в тенге
                        
                        # Вариант 2: price object
                        elif 'price' in item:
                            if isinstance(item['price'], dict):
                                price = item['price'].get('amount', 0) / 100
                            else:
                                price = item['price']
                        
                        # Вариант 3: baseprice_fractional
                        elif 'baseprice_fractional' in item:
                            price = item['baseprice_fractional']
                        
                        print(f"  {i}. {name}")
                        print(f"     💰 ЦЕНА: {price}₸" if price else "     ❌ ЦЕНА НЕ НАЙДЕНА")
                        
                        # Показываем все ключи с "price" в названии
                        price_keys = [k for k in item.keys() if 'price' in k.lower()]
                        if price_keys:
                            print(f"     Ключи с 'price': {price_keys}")
                            for pk in price_keys:
                                print(f"       {pk} = {item[pk]}")
            
            # Итоговый подсчет блюд с ценами
            total_items = 0
            items_with_price = 0
            
            for result in data['results']:
                if result.get('type') == 'items-section':
                    items = result.get('items', [])
                    total_items += len(items)
                    for item in items:
                        if 'baseprice' in item or 'price' in item or 'baseprice_fractional' in item:
                            items_with_price += 1
            
            print("\n" + "="*70)
            print("ИТОГОВАЯ СТАТИСТИКА")
            print("="*70)
            print(f"Всего блюд в API: {total_items}")
            print(f"Блюд с ценами: {items_with_price}")
            
            if items_with_price > 0:
                print("\n✅✅✅ API ОТДАЕТ ЦЕНЫ! ✅✅✅")
                print("Можно использовать API вместо Selenium!")
            else:
                print("\n❌ API не отдает цены")
        else:
            print("❌ Структура 'results' не найдена")
            print(f"Ключи верхнего уровня: {list(data.keys())}")
    
    else:
        print(f"❌ Ошибка: {response.status_code}")
        print(response.text[:500])

except Exception as e:
    print(f"❌ ОШИБКА: {e}")
    import traceback
    traceback.print_exc()
