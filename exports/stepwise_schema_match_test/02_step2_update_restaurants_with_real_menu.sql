-- STEP 2/3: Almaty — fill restaurant fields when available (UPDATE restaurants)
-- Source: Google Places + restaurant websites
-- UTC generated_at: 2025-12-29 06:38:38

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";
/*!40101 SET NAMES utf8mb4 */;
UPDATE `restaurants` SET `img_url`='https://scontent.cdninstagram.com/v/t51.82787-19/580121279_18069493238598844_8493280780401367907_n.jpg?stp=dst-jpg_s100x100_tt6&_nc_cat=109&ccb=7-5&_nc_sid=bf7eb4&efg=eyJ2ZW5jb2RlX3RhZyI6InByb2ZpbGVfcGljLnd3dy4xMDgwLkMzIn0%3D&_nc_ohc=98jDrfDv40QQ7kNvwEgh3xT&_nc_oc=AdlecRxfoTcreJdqEPzIMpRD7cQ8hegrO__IxnCTQJB8lrk_ktMK1LBa9VXtbWE3U4E&_nc_zt=24&_nc_ht=scontent.cdninstagram.com&_nc_gid=TmxEt_dBHpC1thuYaXgjLg&oh=00_AfnHN2q1RT0BrutZsiQEcX8I5vsQJUi0egnxV6ILp7mwxg&oe=6957DF1B' WHERE `id`=2 AND (`img_url` IS NULL OR `img_url`='');
UPDATE `restaurants` SET `img_url`='https://hinkalnaya.kz/og_image.jpg' WHERE `id`=4 AND (`img_url` IS NULL OR `img_url`='');
UPDATE `restaurants` SET `img_url`='https://static3.grubbio.com/727g-albums-1.jpg' WHERE `id`=5 AND (`img_url` IS NULL OR `img_url`='');
UPDATE `restaurants` SET `img_url`='https://static.tildacdn.pro/tild6336-3031-4866-a362-343230613330/Navat_logo_2-01.jpg' WHERE `id`=6 AND (`img_url` IS NULL OR `img_url`='');
UPDATE `restaurants` SET `img_url`='https://strg1.restoran.kz/neofiles/serve/68bfde5353ff0b64e2e477cd' WHERE `id`=8 AND (`img_url` IS NULL OR `img_url`='');
UPDATE `restaurants` SET `img_url`='https://cdn4.telesco.pe/file/tbqstSTwpEQ-R0smAtZmm0Jb3LdN4N4p27MHMw7CNtxKXMUlSN_ze1fYWpBvWGsAjcfki4-EOpMyC_bp4X13gDkdZtSUbwRVKdgbmglQowTWUUrSlm1dZKd3DsS9P8DApi0E_PSBZCsqdVZoyVDt4TaN2zT54WQbeX1x7zRwoCXZ29HmQD31gPEBzlZXL2JpeNX-tv64O2vcZ0P0XmB6Shv1609O_sPKJpWwjJYaaVLwwtUUAYT6b6F2wrmZAS1Ro1w4GVyWfzwemNQrxgm2LTcyajg7MNJqCuGJYV-g9idh48it-4gpXW8uAuZwpjzD2Z9qbchxuTpIkIkUUTFudQ.jpg' WHERE `id`=9 AND (`img_url` IS NULL OR `img_url`='');
UPDATE `restaurants` SET `img_url`='https://zhiguli-bar.kz/wp-content/uploads/2024/05/smoked_fish_and_beer.jpg' WHERE `id`=10 AND (`img_url` IS NULL OR `img_url`='');
COMMIT;
