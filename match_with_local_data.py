"""
Матчинг наших заведений с данными из restoran.kz по названию и адресу
"""
import json
import re
from difflib import SequenceMatcher

def normalize_text(text):
    """Нормализует текст для сравнения"""
    if not text:
        return ""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def similarity(a, b):
    """Вычисляет схожесть двух строк (0-1)"""
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()

def find_best_match(our_restaurant, restoran_kz_data):
    """Находит лучшее совпадение для нашего ресторана"""
    our_name = our_restaurant.get('name', '')
    our_address = our_restaurant.get('address', '')
    
    best_match = None
    best_score = 0
    
    for rk_restaurant in restoran_kz_data:
        rk_name = rk_restaurant.get('name', '')
        rk_address = rk_restaurant.get('address', '')
        
        # Сравниваем названия
        name_sim = similarity(our_name, rk_name)
        
        # Если адреса есть, учитываем их
        address_sim = 0
        if our_address and rk_address:
            address_sim = similarity(our_address, rk_address)
        
        # Итоговый score - название важнее
        score = name_sim * 0.7 + address_sim * 0.3
        
        if score > best_score:
            best_score = score
            best_match = rk_restaurant
    
    # Возвращаем только если схожесть >70%
    if best_score >= 0.7:
        return best_match, best_score
    
    return None, 0

def main():
    print("="*80)
    print(" 🔄 МАТЧИНГ ЗАВЕДЕНИЙ С RESTORAN.KZ")
    print("="*80)
    
    # Загружаем наши данные
    print("\n📂 Загрузка наших заведений...")
    with open('shymkent_with_restaurant_photos.json', 'r', encoding='utf-8') as f:
        our_restaurants = json.load(f)
    print(f"✅ Загружено: {len(our_restaurants)}")
    
    # Загружаем данные с restoran.kz
    print("\n📂 Загрузка данных с restoran.kz...")
    
    # Пробуем разные файлы
    restoran_kz_data = []
    for filename in ['shymkent_all_establishments.json', 'shymkent_all_progress.json', 
                     'progress_banquet.json', 'progress_cafe.json', 'progress_summer.json']:
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    restoran_kz_data.extend(data)
                print(f"  ✅ {filename}: {len(data)} заведений")
        except:
            pass
    
    # Убираем дубликаты
    unique_data = {}
    for item in restoran_kz_data:
        item_id = item.get('id')
        if item_id:
            unique_data[item_id] = item
    
    restoran_kz_data = list(unique_data.values())
    print(f"✅ Всего уникальных с restoran.kz: {len(restoran_kz_data)}")
    
    if not restoran_kz_data:
        print("❌ Нет данных с restoran.kz для матчинга!")
        return
    
    # Матчинг
    print(f"\n🔍 Начинаем матчинг...")
    results = []
    matched_count = 0
    photos_added = 0
    
    for i, our_rest in enumerate(our_restaurants, 1):
        name = our_rest.get('name', '')
        print(f"\n[{i}/{len(our_restaurants)}] {name}")
        
        match, score = find_best_match(our_rest, restoran_kz_data)
        
        if match:
            print(f"  ✅ Найдено совпадение: {match['name']} (схожесть: {score*100:.1f}%)")
            matched_count += 1
            
            # Добавляем данные из restoran.kz
            our_rest['restoran_kz_match'] = {
                'name': match.get('name'),
                'url': match.get('url'),
                'address': match.get('address'),
                'phone': match.get('phone'),
                'rating': match.get('rating'),
                'images': match.get('images', []),
                'description': match.get('description'),
                'hours': match.get('hours'),
                'match_score': round(score, 3)
            }
            
            # Если есть фото и у нас нет основного фото
            if match.get('images'):
                photos_added += len(match['images'])
                if not our_rest.get('img_url'):
                    our_rest['img_url'] = match['images'][0]
                    print(f"  📸 Добавлено главное фото")
        else:
            print(f"  ❌ Совпадение не найдено")
            our_rest['restoran_kz_match'] = None
        
        results.append(our_rest)
        
        # Сохраняем прогресс
        if i % 20 == 0:
            with open('shymkent_matched_progress.json', 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            print(f"  💾 Сохранен прогресс")
    
    # Финальное сохранение
    output_file = 'shymkent_matched_with_restoran_kz.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n{'='*80}")
    print(f"✅ ГОТОВО!")
    print(f"{'='*80}")
    print(f"📊 Обработано: {len(our_restaurants)} заведений")
    print(f"✅ Найдено совпадений: {matched_count} ({matched_count/len(our_restaurants)*100:.1f}%)")
    print(f"📸 Добавлено фотографий: {photos_added}")
    print(f"📁 Результат: {output_file}")
    print(f"{'='*80}")

if __name__ == "__main__":
    main()
