-- Update restaurant id=1 with provided fields and insert primary image
-- Run after schema migration (patch_add_fields_reviews.sql)

START TRANSACTION;

UPDATE `restaurants` SET
  `name` = 'open kichen',
  `address` = 'проспект Абылай хана,113',
  `phone` = '+771-070-75-50',
  `type` = 'Гастро бар',
  `rating` = 4.8,
  `avg_price` = 5368.97,
  `image_url` = 'https://www.cosmorelax.ru/upload/medialibrary/c4e/c4e755b7d3b8b9e9b0f9f9d2ec104227.jpg',
  `latitude` = 43.23890000,
  `longitude` = 76.88970000,
  `created_at` = '2025-11-19 13:18:42'
WHERE `id` = 1;

-- Insert into restaurant_images if no images exist for this restaurant
INSERT INTO `restaurant_images` (`restaurant_id`, `url`, `alt`, `is_primary`, `created_at`)
SELECT 1, 'https://www.cosmorelax.ru/upload/medialibrary/c4e/c4e755b7d3b8b9e9b0f9f9d2ec104227.jpg', 'open kichen', 1, NOW()
FROM DUAL
WHERE NOT EXISTS (SELECT 1 FROM `restaurant_images` WHERE `restaurant_id` = 1 LIMIT 1);

COMMIT;
