"""
Быстрая проверка прогресса парсинга Алматы
"""
import json
import os
from datetime import datetime

def check_progress():
    progress_file = 'almaty_menus_progress.json'
    
    if not os.path.exists(progress_file):
        print("⏳ Парсинг еще не начался или файл не создан")
        return
    
    try:
        with open(progress_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        total = len(data)
        done = sum(1 for r in data if r.get('menu_parsed'))
        percent = (done / total * 100) if total > 0 else 0
        
        total_dishes = sum(len(r.get('menu', [])) for r in data)
        avg_dishes = total_dishes / done if done > 0 else 0
        
        print("=" * 60)
        print("📊 ПРОГРЕСС ПАРСИНГА АЛМАТЫ")
        print("=" * 60)
        print(f"✅ Обработано: {done}/{total} ресторанов ({percent:.1f}%)")
        print(f"🍽️  Собрано блюд: {total_dishes}")
        print(f"📈 Среднее: {avg_dishes:.1f} блюд/ресторан")
        
        if done < total:
            remaining = total - done
            # Примерно 30 секунд на ресторан
            time_left_minutes = remaining * 0.5
            time_left_hours = time_left_minutes / 60
            print(f"⏱️  Осталось: ~{time_left_hours:.1f} часов")
        else:
            print("🎉 ПАРСИНГ ЗАВЕРШЕН!")
        
        print("=" * 60)
        
        # Последние 3 обработанных ресторана
        last_processed = [r for r in data if r.get('menu_parsed')][-3:]
        if last_processed:
            print("\n📝 Последние обработанные:")
            for r in last_processed:
                dishes_count = len(r.get('menu', []))
                print(f"  - {r['name']}: {dishes_count} блюд")
        
    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == '__main__':
    check_progress()
