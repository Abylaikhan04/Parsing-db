"""
Скрипт для извлечения интеграций Шымкента из старого бэкапа
Разбивает на части по 1000 записей для успешного импорта
"""

INPUT_FILE = 'restaurant_dishes (1).sql'
OUTPUT_FILE = 'RESTORE_shymkent_integration.sql'
BATCH_SIZE = 1000  # Количество записей в одном INSERT

print("🔍 Читаю файл бэкапа...")
with open(INPUT_FILE, 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("📝 Фильтрую записи Шымкента...")
shymkent_data = []

for line in lines:
    # Ищем строки с 'Shymkent'
    if "'Shymkent'" in line and '(' in line and not line.strip().startswith('--'):
        # Убираем запятую в конце и переносы
        clean_line = line.strip().rstrip(',')
        shymkent_data.append(clean_line)

count = len(shymkent_data)
print(f"✅ Найдено записей Шымкента: {count}")

# Создаём файл с разбивкой по батчам
print("💾 Сохраняю в файл (разбиваю на части)...")
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    f.write("-- =====================================================\n")
    f.write("-- ВОССТАНОВЛЕНИЕ ИНТЕГРАЦИЙ ШЫМКЕНТА\n")
    f.write("-- Извлечено из бэкапа restaurant_dishes (1).sql\n")
    f.write(f"-- Всего записей: {count}\n")
    f.write(f"-- Разбито на батчи по {BATCH_SIZE} записей\n")
    f.write("-- =====================================================\n\n")
    
    # Разбиваем на батчи
    for i in range(0, count, BATCH_SIZE):
        batch = shymkent_data[i:i+BATCH_SIZE]
        batch_num = i // BATCH_SIZE + 1
        total_batches = (count + BATCH_SIZE - 1) // BATCH_SIZE
        
        f.write(f"-- Батч {batch_num}/{total_batches} (записи {i+1}-{min(i+BATCH_SIZE, count)})\n")
        f.write("INSERT INTO `restaurant_dishes` (`restaurant_id`, `city`, `dish_id`) VALUES\n")
        
        for j, record in enumerate(batch):
            # Убираем id из записи (первое значение в скобках)
            # Формат: (id, restaurant_id, city, dish_id)
            # Нужно: (restaurant_id, city, dish_id)
            inner = record.strip().strip('()')  # Убираем скобки
            parts = inner.split(',')  # Разделяем все значения
            if len(parts) >= 4:
                # Берём только restaurant_id, city, dish_id (пропускаем id)
                restaurant_id = parts[1].strip()
                city = parts[2].strip()
                dish_id = parts[3].strip()
                
                # Пропускаем записи с пустым или нулевым restaurant_id
                if not restaurant_id or restaurant_id == '0':
                    continue
                    
                new_record = f"({restaurant_id}, {city}, {dish_id})"
                if j < len(batch) - 1:
                    f.write(new_record + ",\n")
                else:
                    f.write(new_record + ";\n\n")

print(f"\n{'='*70}")
print(f"✅ ГОТОВО!")
print(f"{'='*70}")
print(f"📊 Записей Шымкента: {count}")
print(f"📦 Разбито на батчи по {BATCH_SIZE} записей")
print(f"📁 Файл сохранён: {OUTPUT_FILE}")
print(f"\n📥 Импортируйте этот файл в phpMyAdmin")
print(f"{'='*70}")
