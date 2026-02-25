#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fetch restaurant menus from Yandex.Eda using API (no scraping needed).
"""
import httpx
import json
import csv
import sys
from pathlib import Path

# Fix console encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')


def get_menu_api_url(slug):
    """Try different API endpoint patterns for menu"""
    # Common patterns for menu API
    patterns = [
        f"https://eda.yandex.kz/api/v2/menu/retrieve/{slug}",
        f"https://eda.yandex.kz/eats/v1/places/menu?slug={slug}",
        f"https://eda.yandex.kz/api/v2/places/{slug}/menu",
        f"https://eda.yandex.kz/eats-core/v1/places/{slug}/menu",
    ]
    return patterns


def fetch_menu_with_api(slug, lat=43.2005098942723, lon=76.87013243611658):
    """Fetch menu using API endpoints"""
    
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": "ru",
        "user-agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1",
        "x-app-version": "18.8.9",
        "x-client-session": "mjy9952n-2ja1kzboaxo-senlrz4of8c-798z256m2kv",
        "x-device-id": "mjr5aama-apc6bvod2lk-6u99ixvuhau-n5pm88fow9h",
        "x-platform": "mobile_web",
        "x-ya-coordinates": f"latitude={lat},longitude={lon}",
    }
    
    # Try different API endpoints
    for url in get_menu_api_url(slug):
        try:
            print(f"  Пробую: {url}")
            response = httpx.get(url, headers=headers, timeout=15.0)
            if response.status_code == 200:
                print(f"  ✅ Успех! {len(response.text)} bytes")
                return response.json()
            else:
                print(f"  ❌ {response.status_code}")
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
    
    return None


def test_restaurant_page(slug):
    """Fetch restaurant page to find menu data in HTML"""
    url = f"https://eda.yandex.kz/almaty/r/{slug}"
    
    headers = {
        "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "accept-language": "ru",
        "user-agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1",
    }
    
    try:
        print(f"\n📄 Загрузка страницы: {url}")
        response = httpx.get(url, headers=headers, timeout=30.0, follow_redirects=True)
        print(f"   Статус: {response.status_code}, размер: {len(response.text)} bytes")
        
        # Save for inspection
        output_path = Path(f"exports/test_page_{slug}.html")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(response.text, encoding='utf-8')
        print(f"   💾 Сохранено в {output_path}")
        
        # Look for JSON data in page
        if '__DATA_STATE__' in response.text:
            print("   ✅ Найден __DATA_STATE__ (JSON в HTML)")
        if 'window.__PRELOADED_STATE__' in response.text:
            print("   ✅ Найден __PRELOADED_STATE__ (JSON в HTML)")
        
        return response.text
    except Exception as e:
        print(f"   ❌ Ошибка: {e}")
        return None


def main():
    print("=" * 60)
    print("🔍 YANDEX.EDA MENU API TEST")
    print("=" * 60)
    
    # Test with first 3 restaurants from CSV
    csv_path = Path("exports/yandex_eda_all_restaurants.csv")
    
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        restaurants = list(reader)[:3]
    
    for r in restaurants:
        slug = r['slug']
        name = r['name']
        
        print(f"\n{'='*60}")
        print(f"🍽️  {name}")
        print(f"Slug: {slug}")
        print('='*60)
        
        # Try API endpoints
        print("\n🔌 Попытка API запросов:")
        menu_data = fetch_menu_with_api(slug)
        
        if menu_data:
            # Save response
            json_path = Path(f"exports/test_menu_{slug}.json")
            json_path.parent.mkdir(parents=True, exist_ok=True)
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(menu_data, f, ensure_ascii=False, indent=2)
            print(f"\n💾 Меню сохранено в {json_path}")
        else:
            print("\n⚠️ API запросы не сработали")
            
            # Try loading page
            html = test_restaurant_page(slug)
            
            if html and '__DATA_STATE__' in html:
                print("\n💡 Попробуйте извлечь JSON из __DATA_STATE__ в HTML")


if __name__ == "__main__":
    main()
