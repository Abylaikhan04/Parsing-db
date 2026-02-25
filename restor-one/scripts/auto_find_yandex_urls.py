#!/usr/bin/env python3
"""
Автоматический поиск Yandex.Eda URL для ресторанов через Google.
Читает CSV с ресторанами и обновляет колонку url найденными ссылками.

Usage:
    python auto_find_yandex_urls.py --csv exports/delivery_links_yandex_eda.csv --limit 50
"""

import csv
import re
import time
import argparse
from urllib.parse import quote_plus
import httpx
from bs4 import BeautifulSoup


def search_google_for_yandex_url(restaurant_name, address, timeout=10):
    """
    Ищет Yandex.Eda URL ресторана через Google поиск.
    
    Returns:
        str | None: Найденный Yandex.Eda URL или None
    """
    # Формируем поисковый запрос
    query = f"site:eda.yandex.kz {restaurant_name} Алматы"
    if address and address.strip():
        # Добавляем часть адреса для точности
        address_clean = re.sub(r'[^\w\s+]', ' ', address)[:30]
        query += f" {address_clean}"
    
    search_url = f"https://www.google.com/search?q={quote_plus(query)}"
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
    }
    
    try:
        with httpx.Client(timeout=timeout, follow_redirects=True) as client:
            response = client.get(search_url, headers=headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Ищем ссылки в результатах поиска
            for link_tag in soup.find_all('a', href=True):
                href = link_tag['href']
                
                # Извлекаем URL из Google redirect
                if '/url?q=' in href:
                    match = re.search(r'/url\?q=(https?://[^&]+)', href)
                    if match:
                        url = match.group(1)
                        # Yandex.Eda uses patterns like: eda.yandex.kz/almaty/r/restaurant_name
                        if 'eda.yandex' in url and '/almaty/' in url and '/r/' in url:
                            return url
                
                # Прямая ссылка
                elif href.startswith('https://eda.yandex') and '/almaty/' in href and '/r/' in href:
                    return href
            
            # Альтернативный поиск в тексте страницы
            text = response.text
            urls = re.findall(r'https://eda\.yandex\.(?:kz|ru)/[^"\'<>\s]+/r/[^"\'<>\s]+', text)
            if urls:
                # Фильтруем только URL для Алматы
                almaty_urls = [u for u in urls if '/almaty/' in u]
                if almaty_urls:
                    return almaty_urls[0]
            
            return None
            
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 429:
            print(f"  ⚠️  Google rate limit (429) - нужна задержка")
        else:
            print(f"  ⚠️  HTTP {e.response.status_code}")
        return None
    except Exception as e:
        print(f"  ⚠️  Error: {e}")
        return None


def update_csv_with_urls(csv_path, limit=None, delay=3.0, only_todo=True):
    """
    Читает CSV, ищет Yandex.Eda URL для каждого ресторана, обновляет файл.
    
    Args:
        csv_path: путь к CSV файлу
        limit: максимальное количество ресторанов для обработки (None = все)
        delay: задержка между запросами в секундах
        only_todo: обрабатывать только строки со статусом 'todo'
    """
    # Читаем CSV
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames
    
    print(f"📋 Загружено {len(rows)} ресторанов из {csv_path}")
    
    # Фильтруем строки для обработки
    rows_to_process = []
    for row in rows:
        if only_todo and row.get('status', '').strip().lower() != 'todo':
            continue
        if row.get('platform', '').strip().lower() != 'yandex':
            continue
        rows_to_process.append(row)
    
    if limit:
        rows_to_process = rows_to_process[:limit]
    
    print(f"🔍 Будет обработано {len(rows_to_process)} ресторанов")
    
    # Счетчики
    found_count = 0
    not_found_count = 0
    
    # Обрабатываем каждый ресторан
    for i, row in enumerate(rows_to_process, 1):
        restaurant_id = row.get('restaurant_id', '?')
        name = row.get('name', '')
        address = row.get('address', '')
        
        print(f"\n[{i}/{len(rows_to_process)}] Ресторан #{restaurant_id}: {name}")
        
        # Ищем Yandex.Eda URL
        yandex_url = search_google_for_yandex_url(name, address)
        
        if yandex_url:
            print(f"  ✓ Найден: {yandex_url}")
            row['url'] = yandex_url
            row['status'] = 'ready'
            row['notes'] = 'auto-found'
            found_count += 1
        else:
            print(f"  ✗ Не найден на Yandex.Eda")
            row['status'] = 'not_found'
            row['notes'] = 'not on yandex.eda or search failed'
            not_found_count += 1
        
        # Задержка между запросами чтобы не получить бан от Google
        if i < len(rows_to_process):
            print(f"  ⏳ Задержка {delay}с...")
            time.sleep(delay)
    
    # Записываем обновленный CSV
    backup_path = csv_path.replace('.csv', '_backup.csv')
    print(f"\n💾 Создаю backup: {backup_path}")
    with open(backup_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"💾 Обновляю оригинальный файл: {csv_path}")
    with open(csv_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"\n" + "="*60)
    print(f"✅ Готово!")
    print(f"   Найдено URL: {found_count}")
    print(f"   Не найдено: {not_found_count}")
    print(f"   Всего обработано: {len(rows_to_process)}")
    print("="*60)


def main():
    parser = argparse.ArgumentParser(
        description='Автоматический поиск Yandex.Eda URL для ресторанов через Google'
    )
    parser.add_argument(
        '--csv',
        required=True,
        help='Путь к CSV файлу с ресторанами'
    )
    parser.add_argument(
        '--limit',
        type=int,
        default=None,
        help='Максимальное количество ресторанов для обработки (по умолчанию: все)'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=3.0,
        help='Задержка между запросами в секундах (по умолчанию: 3.0)'
    )
    parser.add_argument(
        '--all-statuses',
        action='store_true',
        help='Обрабатывать все статусы, не только "todo"'
    )
    
    args = parser.parse_args()
    
    update_csv_with_urls(
        csv_path=args.csv,
        limit=args.limit,
        delay=args.delay,
        only_todo=not args.all_statuses
    )


if __name__ == '__main__':
    main()
