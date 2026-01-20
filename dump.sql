PRAGMA foreign_keys=OFF;
BEGIN TRANSACTION;
CREATE TABLE images (
    image_id INTEGER PRIMARY KEY AUTOINCREMENT,
    image_path TEXT NOT NULL,
    shop_id INTEGER,
    FOREIGN KEY (shop_id) REFERENCES shops(shop_id)
);
INSERT INTO images VALUES(1,'C:\Users\Vicquemare\Desktop\price\Магазины\Магазин у дома\Батон Нарезной.jpg',1);
INSERT INTO images VALUES(2,'C:\Users\Vicquemare\Desktop\price\Магазины\Молоко\Сметана Глечик.jpg',2);
INSERT INTO images VALUES(3,'C:\Users\Vicquemare\Desktop\price\Магазины\Пятерочка\Сметана Простоквашино.jpg',3);
INSERT INTO images VALUES(4,'C:\Users\Vicquemare\Desktop\price\Магазины\Самобранка\Батон Энгельсский.jpg',4);
CREATE TABLE products (
    product_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_name TEXT NOT NULL
, category TEXT);
INSERT INTO products VALUES(1,'Батон Нарезной','Хлеб');
INSERT INTO products VALUES(2,'Сметана Глечик','Сметана');
INSERT INTO products VALUES(3,'Сметана Простоквашино','Сметана');
INSERT INTO products VALUES(4,'Батон Энгельсский','Хлеб');
CREATE TABLE prices (
    price_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    image_id INTEGER,
    price REAL NOT NULL,
    currency TEXT DEFAULT '₽',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (image_id) REFERENCES images(image_id)
);
INSERT INTO prices VALUES(1,1,1,26.0,'₽','2025-12-24 08:33:21');
INSERT INTO prices VALUES(2,2,2,110.0,'₽','2025-12-24 08:33:21');
INSERT INTO prices VALUES(3,3,3,56.99000000000000198,'₽','2025-12-24 08:33:21');
INSERT INTO prices VALUES(4,4,4,63.99000000000000198,'₽','2025-12-24 08:33:21');
CREATE TABLE shops (
    shop_id INTEGER PRIMARY KEY AUTOINCREMENT,
    shop_name TEXT UNIQUE NOT NULL
);
INSERT INTO shops VALUES(1,'Магазин у дома');
INSERT INTO shops VALUES(2,'Молоко');
INSERT INTO shops VALUES(3,'Пятерочка');
INSERT INTO shops VALUES(4,'Самобранка');
PRAGMA writable_schema=ON;
CREATE TABLE IF NOT EXISTS sqlite_sequence(name,seq);
DELETE FROM sqlite_sequence;
INSERT INTO sqlite_sequence VALUES('shops',4);
INSERT INTO sqlite_sequence VALUES('products',4);
INSERT INTO sqlite_sequence VALUES('images',4);
INSERT INTO sqlite_sequence VALUES('prices',4);
PRAGMA writable_schema=OFF;
COMMIT;
