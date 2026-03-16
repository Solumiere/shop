# BagShop — Интернет-магазин сумок
### Курсовой проект | Python + Django + MySQL + HTML/CSS/JS

---

## Структура проекта

```
bagshop/
├── bagshop/              # Настройки проекта
│   ├── settings.py       # Конфигурация Django и MySQL
│   ├── urls.py           # Главный роутер
│   └── wsgi.py
├── shop/                 # Приложение магазина
│   ├── db.py             # ВСЕ SQL-запросы к БД (сырой SQL)
│   ├── views.py          # Логика страниц
│   ├── forms.py          # Формы
│   ├── urls.py           # URL-маршруты
│   ├── context_processors.py
│   ├── templates/shop/   # HTML-шаблоны
│   │   ├── base.html
│   │   ├── catalog.html
│   │   ├── bag_detail.html
│   │   ├── cart.html
│   │   ├── checkout.html
│   │   ├── order_detail.html
│   │   ├── order_history.html
│   │   ├── register.html
│   │   ├── login.html
│   │   ├── profile.html
│   │   ├── reports.html
│   │   ├── admin_users.html
│   │   ├── admin_reviews.html
│   │   └── admin_orders.html
│   └── static/shop/
│       ├── css/style.css
│       └── js/main.js
├── media/                # Загружаемые фото товаров
├── create_db.sql         # SQL-скрипт создания БД и тестовых данных
├── requirements.txt
└── manage.py
```

---

## Установка и запуск (шаг за шагом)

### Шаг 1 — Установить Python и MySQL
- Python 3.12+: https://www.python.org/downloads/
- MySQL 8.4: https://dev.mysql.com/downloads/

### Шаг 2 — Создать базу данных

Открыть MySQL и выполнить:
```sql
-- Вариант А: через командную строку
mysql -u root -p < create_db.sql

-- Вариант Б: открыть файл create_db.sql в MySQL Workbench и выполнить
```

### Шаг 3 — Установить зависимости Python

```bash
# Перейти в папку проекта
cd bagshop

# Создать виртуальное окружение
python -m venv venv

# Активировать (Windows)
venv\Scripts\activate

# Активировать (Linux/Mac)
source venv/bin/activate

# Установить пакеты
pip install -r requirements.txt
```

### Шаг 4 — Настроить подключение к БД

Открыть файл `bagshop/settings.py` и изменить:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'bagshop_db',       # Имя базы данных
        'USER': 'root',              # Ваш логин MySQL
        'PASSWORD': 'yourpassword',  # Ваш пароль MySQL
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

### Шаг 5 — Применить миграции Django (для сессий)

```bash
python manage.py migrate
```

### Шаг 6 — Создать администратора

После создания обычного пользователя через сайт нужно вручную
установить ему флаг is_staff в MySQL:

```sql
USE bagshop_db;
UPDATE users SET is_staff = 1 WHERE email = 'admin@example.com';
```

### Шаг 7 — Запустить сервер

```bash
python manage.py runserver
```

Открыть в браузере: **http://127.0.0.1:8000**

---

## Функционал

### Для всех пользователей (без входа):
- Просмотр каталога с фильтрами по виду, материалу, производителю, цене
- Поиск товаров по названию и описанию
- Сортировка товаров
- Просмотр карточки товара с характеристиками
- Просмотр одобренных отзывов

### Для зарегистрированных пользователей:
- Добавление товаров в корзину
- Изменение количества и удаление товаров из корзины
- Оформление заказа с указанием адреса доставки
- История заказов с отслеживанием статуса
- Личный кабинет (редактирование имени, телефона, адреса)
- Оставление отзыва с оценкой (1–5 звёзд)

### Для администраторов (is_staff = 1):
- Отчёты: выручка за 30 дней, топ товаров, статусы заказов
- Управление пользователями: блокировка/разблокировка
- Модерация отзывов: одобрение или удаление
- Управление заказами: смена статуса

---

## Технологии (по ТЗ)

| Слой       | Технология            |
|------------|-----------------------|
| Backend    | Python 3.12 + Django  |
| Frontend   | HTML + CSS + JavaScript |
| База данных | MySQL 8.4             |
| Работа с БД | Сырой SQL (db.py)    |
| Хеширование паролей | Django (Argon2/PBKDF2) |

---

## Резервное копирование БД

```bash
# Создать резервную копию
mysqldump -u root -p bagshop_db > backup.sql

# Восстановить из резервной копии
mysql -u root -p bagshop_db < backup.sql
```
