-- SQL запросы для поиска товаров в RetailNet

-- 1. Поиск товаров типа "электроника"
SELECT 
    p.name AS product_name,
    p.description,
    p.price,
    pt.name AS product_type,
    pst.name AS product_subtype,
    s.name AS shop_name,
    s.address AS shop_address
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
JOIN products_product_shop_addresses psa ON p.id = psa.product_id
JOIN products_shop s ON psa.shop_id = s.id
WHERE pt.name = 'электроника'
ORDER BY p.name;

-- 2. Поиск товаров подтипа "телефоны"
SELECT 
    p.name AS product_name,
    p.description,
    p.price,
    pt.name AS product_type,
    pst.name AS product_subtype,
    s.name AS shop_name,
    s.address AS shop_address
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
JOIN products_product_shop_addresses psa ON p.id = psa.product_id
JOIN products_shop s ON psa.shop_id = s.id
WHERE pst.name = 'телефоны'
ORDER BY p.name;

-- 3. Поиск товаров подтипа "колбаса" (мясные продукты)
SELECT 
    p.name AS product_name,
    p.description,
    p.price,
    pt.name AS product_type,
    pst.name AS product_subtype,
    s.name AS shop_name,
    s.address AS shop_address
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
JOIN products_product_shop_addresses psa ON p.id = psa.product_id
JOIN products_shop s ON psa.shop_id = s.id
WHERE LOWER(p.name) LIKE LOWER('%колбаса%')
ORDER BY p.name;

-- 4. Поиск всех товаров с их магазинами
SELECT 
    p.name AS product_name,
    p.price,
    pt.name AS product_type,
    pst.name AS product_subtype,
    GROUP_CONCAT(s.name || ' - ' || s.address, '; ') AS shop_addresses
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
JOIN products_product_shop_addresses psa ON p.id = psa.product_id
JOIN products_shop s ON psa.shop_id = s.id
GROUP BY p.id, p.name, p.price, pt.name, pst.name
ORDER BY p.name;

-- 5. Поиск товаров по цене (например, до 10000 рублей)
SELECT 
    p.name AS product_name,
    p.price,
    pt.name AS product_type,
    pst.name AS product_subtype,
    s.name AS shop_name,
    s.address AS shop_address
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
JOIN products_product_shop_addresses psa ON p.id = psa.product_id
JOIN products_shop s ON psa.shop_id = s.id
WHERE p.price <= 10000
ORDER BY p.price;

-- 6. Поиск товаров в конкретном магазине
SELECT 
    p.name AS product_name,
    p.description,
    p.price,
    pt.name AS product_type,
    pst.name AS product_subtype
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
JOIN products_product_shop_addresses psa ON p.id = psa.product_id
JOIN products_shop s ON psa.shop_id = s.id
WHERE s.name = 'ТехноМир'
ORDER BY p.name;

-- 7. Статистика по типам товаров
SELECT 
    pt.name AS product_type,
    COUNT(p.id) AS product_count,
    AVG(p.price) AS average_price,
    MIN(p.price) AS min_price,
    MAX(p.price) AS max_price
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
GROUP BY pt.id, pt.name
ORDER BY product_count DESC;

-- 8. Поиск товаров по названию (частичное совпадение с учетом регистра)
SELECT 
    p.name AS product_name,
    p.description,
    p.price,
    pt.name AS product_type,
    pst.name AS product_subtype,
    s.name AS shop_name,
    s.address AS shop_address
FROM products_product p
JOIN products_producttype pt ON p.product_type_id = pt.id
JOIN products_productsubtype pst ON p.product_subtype_id = pst.id
JOIN products_product_shop_addresses psa ON p.id = psa.product_id
JOIN products_shop s ON psa.shop_id = s.id
WHERE LOWER(p.name) LIKE LOWER('%iPhone%') OR LOWER(p.name) LIKE LOWER('%колбаса%') OR LOWER(p.name) LIKE LOWER('%куртка%')
ORDER BY p.name;

