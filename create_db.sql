-- ============================================================
-- SQL-скрипт создания базы данных интернет-магазина сумок
-- Выполнить в MySQL: mysql -u root -p < create_db.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS bagshop_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bagshop_db;

-- --------------------------------------------------------
-- Таблица пользователей
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(45)  NOT NULL,
    surname     VARCHAR(45)  NOT NULL DEFAULT '',
    email       VARCHAR(100) NOT NULL UNIQUE,
    phone       VARCHAR(13)  DEFAULT '',
    addresses   VARCHAR(100) DEFAULT '',
    password    VARCHAR(255) NOT NULL,
    date_joined DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active   TINYINT(1)   NOT NULL DEFAULT 1,
    is_staff    TINYINT(1)   NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Таблица администраторов
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS administrator (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    login    VARCHAR(45)  NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    users_id INT          NOT NULL,
    FOREIGN KEY (users_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Справочники
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS type (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(45) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS material (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(45)  NOT NULL,
    description VARCHAR(100) DEFAULT ''
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS manufacturer (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(45) NOT NULL,
    country VARCHAR(40) NOT NULL DEFAULT ''
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS color (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(45) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Таблица сумок
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS bag (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    name            VARCHAR(45)    NOT NULL,
    description     TEXT,
    price           DECIMAL(7,2)   NOT NULL,
    quantity        INT            NOT NULL DEFAULT 0,
    release_year    YEAR,
    clasp_type      VARCHAR(45)    DEFAULT '',
    image           VARCHAR(255)   DEFAULT '',
    manufacturer_id INT,
    material_id     INT,
    type_id         INT,
    FOREIGN KEY (manufacturer_id) REFERENCES manufacturer(id) ON DELETE SET NULL,
    FOREIGN KEY (material_id)     REFERENCES material(id)     ON DELETE SET NULL,
    FOREIGN KEY (type_id)         REFERENCES type(id)         ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Цвета сумки (многие-ко-многим)
CREATE TABLE IF NOT EXISTS bag_has_color (
    bag_id   INT NOT NULL,
    color_id INT NOT NULL,
    PRIMARY KEY (bag_id, color_id),
    FOREIGN KEY (bag_id)   REFERENCES bag(id)   ON DELETE CASCADE,
    FOREIGN KEY (color_id) REFERENCES color(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Корзина
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS basket (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    users_id   INT NOT NULL UNIQUE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (users_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS basket_has_bag (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    basket_id INT NOT NULL,
    bag_id    INT NOT NULL,
    quantity  INT NOT NULL DEFAULT 1,
    UNIQUE KEY uq_basket_bag (basket_id, bag_id),
    FOREIGN KEY (basket_id) REFERENCES basket(id) ON DELETE CASCADE,
    FOREIGN KEY (bag_id)    REFERENCES bag(id)    ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Заказы
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS orders (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    date_orders DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    status      ENUM('new','confirmed','paid','processing','shipped','delivered','cancelled','returned')
                              NOT NULL DEFAULT 'new',
    addresses   VARCHAR(255)  NOT NULL,
    total_price DECIMAL(10,2) NOT NULL,
    users_id    INT           NOT NULL,
    FOREIGN KEY (users_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS orders_has_bag (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    orders_id       INT          NOT NULL,
    bag_id          INT,
    quantity        INT          NOT NULL,
    price_at_order  DECIMAL(7,2) NOT NULL,
    FOREIGN KEY (orders_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (bag_id)    REFERENCES bag(id)    ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Отзывы
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS review (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    users_id     INT          NOT NULL,
    bag_id       INT          NOT NULL,
    rating       DECIMAL(2,1) NOT NULL,
    comment      TEXT,
    date_created DATE         NOT NULL DEFAULT (CURRENT_DATE),
    is_approved  TINYINT(1)   NOT NULL DEFAULT 0,
    UNIQUE KEY uq_user_bag (users_id, bag_id),
    FOREIGN KEY (users_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (bag_id)   REFERENCES bag(id)   ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- --------------------------------------------------------
-- Логирование
-- --------------------------------------------------------
CREATE TABLE IF NOT EXISTS logging (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    module        VARCHAR(45)    NOT NULL,
    ip            VARCHAR(45)    NOT NULL,
    price         DECIMAL(15,2),
    date_purchase DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    users_id      INT,
    FOREIGN KEY (users_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- Тестовые данные
-- ============================================================

INSERT INTO type (name) VALUES ('Шоппер'), ('Клатч'), ('Рюкзак'), ('Сумка через плечо'), ('Тоут');

INSERT INTO material (name, description) VALUES
    ('Натуральная кожа', 'Высококачественная кожа'),
    ('Экокожа',          'Искусственная кожа'),
    ('Текстиль',         'Ткань'),
    ('Замша',            'Натуральная замша'),
    ('Холст',            'Прочный холст');

INSERT INTO manufacturer (name, country) VALUES
    ('Louis Vuitton', 'Франция'),
    ('Gucci',         'Италия'),
    ('Prada',         'Италия'),
    ('Zara',          'Испания'),
    ('H&M',           'Швеция');

INSERT INTO color (name) VALUES
    ('Чёрный'), ('Белый'), ('Коричневый'), ('Красный'), ('Бежевый'), ('Синий');

-- Тестовые сумки (пароли хешировать через Django, здесь заглушка)
INSERT INTO bag (name, description, price, quantity, release_year, clasp_type, manufacturer_id, material_id, type_id) VALUES
    ('Classic Shopper',    'Вместительная сумка-шоппер из натуральной кожи',  5900.00, 10, 2024, 'Магнит',   1, 1, 1),
    ('Mini Clutch',        'Небольшой клатч на вечер, экокожа',               2500.00, 15, 2024, 'Застёжка', 4, 2, 2),
    ('Urban Backpack',     'Городской рюкзак из текстиля',                    3800.00, 8,  2023, 'Молния',   4, 3, 3),
    ('Shoulder Bag Beige', 'Сумка через плечо бежевого цвета',                4200.00, 12, 2024, 'Пряжка',   5, 2, 4),
    ('Tote Lux',           'Большая сумка-тоут из натуральной кожи',          8900.00, 5,  2024, 'Открытая', 3, 1, 5),
    ('Zamsha Classic',     'Замшевая сумка классического стиля',              6500.00, 7,  2023, 'Молния',   2, 4, 4),
    ('Canvas Day Bag',     'Повседневная сумка из холста',                    1900.00, 20, 2024, 'Магнит',   5, 5, 1),
    ('Evening Clutch',     'Вечерний клатч с цепочкой',                       3100.00, 9,  2024, 'Рамочная', 2, 2, 2);

-- Цвета сумок
INSERT INTO bag_has_color (bag_id, color_id) VALUES
    (1, 1), (1, 3),
    (2, 1), (2, 2),
    (3, 1), (3, 6),
    (4, 5), (4, 3),
    (5, 3), (5, 1),
    (6, 3), (6, 5),
    (7, 5), (7, 3),
    (8, 1), (8, 4);

-- ============================================================
-- Таблицы Django (сессии, миграции, права) — создаются
-- командой: python manage.py migrate
-- ============================================================
