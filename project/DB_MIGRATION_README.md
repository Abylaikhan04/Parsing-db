# DB Migration package

Содержимое: SQL-патч и инструкции для применения на хостинге.

Файлы:
- `httpdocs/api/sql/patch_add_fields_reviews.sql` — основная миграция (добавление полей, таблиц `reviews`, `restaurant_images`).

Рекомендации перед применением:
1. Сделайте полный дамп БД (mysqldump) и сохраните копию вне публичной папки.
2. Если нет доступа к mysqldump, используйте phpMyAdmin → Export → SQL.
3. Протестируйте на staging/копии базы, если возможно.

Применение через SSH / mysql CLI:
```bash
# скопировать файл на сервер, затем
mysql -u USER -p -h localhost p-353140_restor_one_db < httpdocs/api/sql/patch_add_fields_reviews.sql
```

Применение через phpMyAdmin:
1. Войти в phpMyAdmin → выбрать базу → вкладка SQL.
2. Вставить содержимое `patch_add_fields_reviews.sql` и выполнить.

Откат:
- Скрипт не включает явный откат. Сделайте полную копию базы перед запуском.

После применения:
1. Проверьте, что колонка `image_url` появилась в таблице `restaurants`.
2. Проверьте доступность новых таблиц `reviews`, `restaurant_images`.
3. Если нужно — запустите миграцию данных (например, копирование `img_url` → `image_url`).
