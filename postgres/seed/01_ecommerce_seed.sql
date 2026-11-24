BEGIN;

-- Users
INSERT INTO public.users (user_id, username, country) VALUES
    (1, 'bronze_test_2', 'United States'),
    (2, 'sara_miller', 'United Kingdom'),
    (3, 'alex_chen', 'Canada'),
    (4, 'maria_garcia', 'Spain'),
    (5, 'david_kim', 'South Korea')
ON CONFLICT (user_id) DO NOTHING;

-- Brands
INSERT INTO public.brands (brand_id, name) VALUES
    (1, 'TechNova'),
    (2, 'SoundPeak'),
    (3, 'UrbanGear')
ON CONFLICT (brand_id) DO NOTHING;

-- Categories
INSERT INTO public.categories (category_id, name) VALUES
    (1, 'Laptops'),
    (2, 'Smartphones'),
    (3, 'Audio'),
    (4, 'Accessories')
ON CONFLICT (category_id) DO NOTHING;

-- Products
INSERT INTO public.products
    (product_id, category_id, brand_id, model, price, created_at)
VALUES
    (1, 1, 1, 'TechNova Pro 15', 1299.99, '2026-01-10'),
    (2, 1, 1, 'TechNova Air 13', 999.99, '2026-01-12'),
    (3, 1, 3, 'UrbanGear WorkBook', 849.50, '2026-02-01'),
    (4, 2, 1, 'TechNova X1', 799.99, '2026-02-05'),
    (5, 2, 3, 'UrbanGear Phone 5', 599.99, '2026-02-08'),
    (6, 3, 2, 'SoundPeak Headphones', 149.99, '2026-02-10'),
    (7, 3, 2, 'SoundPeak Earbuds', 79.99, '2026-02-12'),
    (8, 4, 3, 'UrbanGear Mouse', 29.99, '2026-02-15'),
    (9, 4, 1, 'TechNova Keyboard', 59.99, '2026-02-18'),
    (10, 4, 2, 'SoundPeak Speaker', 119.99, '2026-02-20')
ON CONFLICT (product_id) DO NOTHING;

-- Orders
INSERT INTO public.orders
    (order_id, user_id, created_at, status)
VALUES
    (1, 1, '2026-03-01', 'delivered'),
    (2, 2, '2026-03-03', 'pending'),
    (3, 3, '2026-03-05', 'delivered'),
    (4, 4, '2026-03-07', 'cancelled'),
    (5, 5, '2026-03-10', 'pending')
ON CONFLICT (order_id) DO NOTHING;

-- Order items
INSERT INTO public.order_items
    (order_id, product_id, quantity, unit_price)
VALUES
    (1, 1, 1, 1299.99),
    (1, 6, 1, 149.99),
    (2, 4, 1, 799.99),
    (2, 8, 2, 29.99),
    (3, 2, 1, 999.99),
    (3, 7, 2, 79.99),
    (4, 5, 1, 599.99),
    (4, 9, 1, 59.99),
    (5, 3, 1, 849.50),
    (5, 10, 1, 119.99)
ON CONFLICT (order_id, product_id) DO NOTHING;

-- Synchronize sequences with explicitly inserted IDs.
SELECT setval(
    'public.users_user_id_seq',
    (SELECT MAX(user_id) FROM public.users),
    true
);

SELECT setval(
    'public.brands_brand_id_seq',
    (SELECT MAX(brand_id) FROM public.brands),
    true
);

SELECT setval(
    'public.categories_category_id_seq',
    (SELECT MAX(category_id) FROM public.categories),
    true
);

SELECT setval(
    'public.products_product_id_seq',
    (SELECT MAX(product_id) FROM public.products),
    true
);

SELECT setval(
    'public.orders_order_id_seq',
    (SELECT MAX(order_id) FROM public.orders),
    true
);

COMMIT;
