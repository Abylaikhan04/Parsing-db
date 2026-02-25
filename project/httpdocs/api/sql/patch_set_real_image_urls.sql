-- Set real image URL for known restaurants where placeholder was used
START TRANSACTION;

-- Update restaurants that currently have the placeholder URL
UPDATE `restaurants`
SET `image_url` = 'https://www.cosmorelax.ru/upload/medialibrary/c4e/c4e755b7d3b8b9e9b0f9f9d2ec104227.jpg'
WHERE `image_url` = 'https://www.cosmorelax.ru/upload/medialibrary/c4e/...'
   OR `id` IN (1,42);

-- Update restaurant_images entries that used the placeholder
UPDATE `restaurant_images`
SET `url` = 'https://www.cosmorelax.ru/upload/medialibrary/c4e/c4e755b7d3b8b9e9b0f9f9d2ec104227.jpg'
WHERE `url` = 'https://www.cosmorelax.ru/upload/medialibrary/c4e/...'
   OR `restaurant_id` IN (1,42);

COMMIT;

-- Note: review affected rows before applying on production. Backup recommended.
