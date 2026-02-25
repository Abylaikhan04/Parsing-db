#!/usr/bin/env python3
"""
Генерация HTML-превью для проверки соответствия фотографий ресторанам
"""

import json
from pathlib import Path

# Пути
SCRIPT_DIR = Path(__file__).parent
EXPORTS_DIR = SCRIPT_DIR.parent / "exports"
INPUT_FILE = EXPORTS_DIR / "shymkent_with_restaurant_photos.json"
OUTPUT_FILE = EXPORTS_DIR / "check_photos_preview.html"

def main():
    print("🔍 ГЕНЕРАЦИЯ HTML-ПРЕВЬЮ ДЛЯ ПРОВЕРКИ ФОТО")
    print()
    
    # Читаем JSON
    print(f"📖 Читаю {INPUT_FILE}")
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        restaurants = json.load(f)
    print(f"   ✓ Загружено {len(restaurants)} ресторанов")
    print()
    
    # Статистика
    with_photo = [r for r in restaurants if r.get('restaurant_image_url')]
    without_photo = [r for r in restaurants if not r.get('restaurant_image_url')]
    
    print(f"С фото: {len(with_photo)}")
    print(f"Без фото: {len(without_photo)}")
    print()
    
    # Генерируем HTML
    html = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Проверка фотографий ресторанов Шымкента</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #f5f5f5;
            padding: 20px;
        }}
        
        .header {{
            background: white;
            padding: 30px;
            border-radius: 12px;
            margin-bottom: 30px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .header h1 {{
            color: #333;
            margin-bottom: 15px;
        }}
        
        .stats {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }}
        
        .stat {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        
        .stat-value {{
            font-size: 36px;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            font-size: 14px;
            opacity: 0.9;
        }}
        
        .filters {{
            background: white;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }}
        
        .filters button {{
            background: #667eea;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 6px;
            cursor: pointer;
            margin-right: 10px;
            font-size: 14px;
        }}
        
        .filters button:hover {{
            background: #5568d3;
        }}
        
        .filters button.active {{
            background: #4c51bf;
        }}
        
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
            gap: 20px;
        }}
        
        .card {{
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        
        .card:hover {{
            transform: translateY(-4px);
            box-shadow: 0 4px 16px rgba(0,0,0,0.15);
        }}
        
        .card.no-photo {{
            opacity: 0.6;
        }}
        
        .card-image {{
            width: 100%;
            height: 250px;
            object-fit: cover;
            background: #f0f0f0;
        }}
        
        .card-content {{
            padding: 20px;
        }}
        
        .card-name {{
            font-size: 18px;
            font-weight: 600;
            color: #333;
            margin-bottom: 10px;
        }}
        
        .card-address {{
            font-size: 14px;
            color: #666;
            margin-bottom: 8px;
        }}
        
        .card-coords {{
            font-size: 12px;
            color: #999;
            margin-bottom: 10px;
        }}
        
        .card-rating {{
            display: inline-block;
            background: #ffd700;
            color: #333;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 14px;
            font-weight: 600;
        }}
        
        .badge {{
            display: inline-block;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
            margin-top: 10px;
        }}
        
        .badge-google {{
            background: #4285f4;
            color: white;
        }}
        
        .badge-2gis {{
            background: #00c853;
            color: white;
        }}
        
        .badge-no-photo {{
            background: #ff5252;
            color: white;
        }}
        
        .no-photo-placeholder {{
            width: 100%;
            height: 250px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-size: 48px;
        }}
        
        .view-map {{
            display: inline-block;
            margin-top: 10px;
            color: #667eea;
            text-decoration: none;
            font-size: 13px;
        }}
        
        .view-map:hover {{
            text-decoration: underline;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🖼️ Проверка фотографий ресторанов Шымкента</h1>
        <p>Всего ресторанов: {len(restaurants)} | С фото: {len(with_photo)} | Без фото: {len(without_photo)}</p>
        
        <div class="stats">
            <div class="stat">
                <div class="stat-value">{len(restaurants)}</div>
                <div class="stat-label">Всего ресторанов</div>
            </div>
            <div class="stat">
                <div class="stat-value">{len(with_photo)}</div>
                <div class="stat-label">С фотографиями</div>
            </div>
            <div class="stat">
                <div class="stat-value">{round(len(with_photo)/len(restaurants)*100, 1)}%</div>
                <div class="stat-label">Покрытие</div>
            </div>
        </div>
    </div>
    
    <div class="filters">
        <button onclick="filterAll()" class="active" id="btn-all">Все рестораны</button>
        <button onclick="filterWithPhoto()" id="btn-with">С фото ({len(with_photo)})</button>
        <button onclick="filterWithoutPhoto()" id="btn-without">Без фото ({len(without_photo)})</button>
    </div>
    
    <div class="grid" id="grid">
"""
    
    # Генерируем карточки
    for idx, restaurant in enumerate(restaurants):
        name = restaurant.get('name', 'Без названия')
        address = restaurant.get('address', 'Адрес не указан')
        lat = restaurant.get('latitude', 0)
        lon = restaurant.get('longitude', 0)
        rating = restaurant.get('rating', 0)
        photo_url = restaurant.get('restaurant_image_url')
        photo_source = restaurant.get('photo_source', 'unknown')
        
        # Определяем класс и badge
        card_class = "card" if photo_url else "card no-photo"
        
        if photo_url:
            if '2gis' in photo_source.lower():
                badge = '<span class="badge badge-2gis">2GIS</span>'
            else:
                badge = '<span class="badge badge-google">Google</span>'
            
            image_html = f'<img src="{photo_url}" class="card-image" loading="lazy" onerror="this.src=\'https://via.placeholder.com/350x250?text=Ошибка+загрузки\'">'
        else:
            badge = '<span class="badge badge-no-photo">Фото нет</span>'
            image_html = '<div class="no-photo-placeholder">🍽️</div>'
        
        # Google Maps ссылка
        maps_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
        
        html += f"""
        <div class="{card_class}" data-has-photo="{'yes' if photo_url else 'no'}">
            {image_html}
            <div class="card-content">
                <div class="card-name">{name}</div>
                <div class="card-address">📍 {address}</div>
                <div class="card-coords">Координаты: {lat:.6f}, {lon:.6f}</div>
                <span class="card-rating">⭐ {rating}</span>
                {badge}
                <br>
                <a href="{maps_url}" target="_blank" class="view-map">Открыть на карте →</a>
            </div>
        </div>
"""
    
    html += """
    </div>
    
    <script>
        function filterAll() {
            document.querySelectorAll('.card').forEach(card => {
                card.style.display = 'block';
            });
            setActiveButton('btn-all');
        }
        
        function filterWithPhoto() {
            document.querySelectorAll('.card').forEach(card => {
                if (card.dataset.hasPhoto === 'yes') {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
            setActiveButton('btn-with');
        }
        
        function filterWithoutPhoto() {
            document.querySelectorAll('.card').forEach(card => {
                if (card.dataset.hasPhoto === 'no') {
                    card.style.display = 'block';
                } else {
                    card.style.display = 'none';
                }
            });
            setActiveButton('btn-without');
        }
        
        function setActiveButton(btnId) {
            document.querySelectorAll('.filters button').forEach(btn => {
                btn.classList.remove('active');
            });
            document.getElementById(btnId).classList.add('active');
        }
    </script>
</body>
</html>
"""
    
    # Сохраняем HTML
    print(f"💾 Сохраняю HTML в {OUTPUT_FILE}")
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print()
    print("=" * 60)
    print("✅ HTML-ПРЕВЬЮ СОЗДАНО")
    print("=" * 60)
    print(f"📄 Файл: {OUTPUT_FILE}")
    print()
    print("КАК ПРОВЕРИТЬ:")
    print("1. Откройте файл check_photos_preview.html в браузере")
    print("2. Просмотрите фотографии ресторанов")
    print("3. Нажмите 'Открыть на карте' чтобы сравнить с Google Maps")
    print("4. Фильтруйте рестораны с/без фото")
    print("=" * 60)

if __name__ == '__main__':
    main()
