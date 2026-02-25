"""
Мониторинг парсинга в реальном времени с красивым выводом
"""
import time
import os
import json
from datetime import datetime

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_stats():
    """Получить статистику парсинга"""
    if not os.path.exists('almaty_menus_progress.json'):
        return None
    
    with open('almaty_menus_progress.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    total = len(data)
    done = sum(1 for r in data if r.get('menu_parsed'))
    percent = (done / total * 100) if total > 0 else 0
    
    total_dishes = sum(len(r.get('menu', [])) for r in data)
    avg_dishes = total_dishes / done if done > 0 else 0
    
    # Время до завершения
    remaining = total - done
    time_left_hours = remaining * 0.5 / 60  # ~30 сек на ресторан
    
    return {
        'total': total,
        'done': done,
        'percent': percent,
        'dishes': total_dishes,
        'avg_dishes': avg_dishes,
        'time_left_hours': time_left_hours,
        'data': data
    }

def get_last_logs():
    """Получить последние строки лога"""
    if not os.path.exists('almaty_parsing_log.txt'):
        return []
    
    with open('almaty_parsing_log.txt', 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    
    return lines[-15:]  # Последние 15 строк

def main():
    print("=== МОНИТОРИНГ ПАРСИНГА АЛМАТЫ ===")
    print("Обновление каждые 5 секунд")
    print("Нажмите Ctrl+C для выхода")
    print()
    
    try:
        while True:
            clear_screen()
            
            # Заголовок
            print("=" * 70)
            print("📊 ПАРСИНГ РЕСТОРАНОВ АЛМАТЫ - МОНИТОРИНГ")
            print("=" * 70)
            print(f"Время: {datetime.now().strftime('%H:%M:%S')}")
            print()
            
            # Статистика
            stats = get_stats()
            if stats:
                print(f"✅ Обработано: {stats['done']}/{stats['total']} ({stats['percent']:.1f}%)")
                print(f"🍽️  Собрано блюд: {stats['dishes']}")
                print(f"📈 Среднее: {stats['avg_dishes']:.1f} блюд/ресторан")
                print(f"⏱️  Осталось: ~{stats['time_left_hours']:.1f} часов")
                print()
                
                # Прогресс-бар
                bar_length = 50
                filled = int(bar_length * stats['percent'] / 100)
                bar = '█' * filled + '░' * (bar_length - filled)
                print(f"[{bar}] {stats['percent']:.1f}%")
                print()
                
                # Последние обработанные
                last_done = [r for r in stats['data'] if r.get('menu_parsed')][-5:]
                if last_done:
                    print("📝 Последние обработанные:")
                    for r in last_done:
                        dishes = len(r.get('menu', []))
                        print(f"  • {r['name']}: {dishes} блюд")
            else:
                print("⏳ Ожидание начала парсинга...")
            
            print()
            print("=" * 70)
            print("📋 ПОСЛЕДНИЕ ЛОГИ:")
            print("=" * 70)
            
            # Последние логи
            logs = get_last_logs()
            for line in logs:
                # Убираем лишние символы
                line = line.strip()
                if line:
                    # Цветное выделение
                    if '✅' in line or 'Собрано' in line:
                        print(f"✅ {line}")
                    elif '❌' in line or 'Ошибка' in line or 'crashed' in line:
                        print(f"⚠️  {line}")
                    elif '🔄' in line or 'Перезапуск' in line:
                        print(f"🔄 {line}")
                    elif '💾' in line or 'сохранен' in line:
                        print(f"💾 {line}")
                    else:
                        print(f"   {line}")
            
            print()
            print("=" * 70)
            print("Обновление через 5 секунд... (Ctrl+C для выхода)")
            
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n\n✋ Мониторинг остановлен")
        print("⚠️  Парсинг продолжает работать в фоне!")
        print("\nЧтобы проверить прогресс: python check_almaty_progress.py")

if __name__ == '__main__':
    main()
