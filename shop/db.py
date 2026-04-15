"""
Модуль для работы с MySQL через сырые SQL-запросы.
Все запросы к БД проходят через функции этого файла.
Используется параметризация для защиты от SQL-инъекций.
"""

import django.db
from django.db import connection


def _query(sql, params=None):
    """Выполнить SELECT и вернуть список словарей."""
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        columns = [col[0] for col in cursor.description]
        return [dict(zip(columns, row)) for row in cursor.fetchall()]


def _execute(sql, params=None):
    """Выполнить INSERT/UPDATE/DELETE. Возвращает lastrowid."""
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        return cursor.lastrowid


# ─────────────────────────────────────────
# ПОЛЬЗОВАТЕЛИ
# ─────────────────────────────────────────

def get_user_by_id(user_id):
    rows = _query("SELECT * FROM users WHERE id = %s", [user_id])
    return rows[0] if rows else None


def get_user_by_email(email):
    rows = _query("SELECT * FROM users WHERE email = %s", [email])
    return rows[0] if rows else None


def create_user(name, surname, email, phone, password_hash):
    return _execute(
        "INSERT INTO users (name, surname, email, phone, password) VALUES (%s,%s,%s,%s,%s)",
        [name, surname, email, phone, password_hash]
    )


def update_user_profile(user_id, name, surname, phone, addresses):
    _execute(
        "UPDATE users SET name=%s, surname=%s, phone=%s, addresses=%s WHERE id=%s",
        [name, surname, phone, addresses, user_id]
    )


def get_all_users():
    return _query("SELECT id, name, surname, email, phone, is_active, date_joined FROM users ORDER BY date_joined DESC")


def set_user_active(user_id, is_active):
    _execute("UPDATE users SET is_active=%s WHERE id=%s", [is_active, user_id])


# ─────────────────────────────────────────
# СПРАВОЧНИКИ
# ─────────────────────────────────────────

def get_all_types():
    return _query("SELECT * FROM type ORDER BY name")


def get_all_materials():
    return _query("SELECT * FROM material ORDER BY name")


def get_all_manufacturers():
    return _query("SELECT * FROM manufacturer ORDER BY name")


def get_all_colors():
    return _query("SELECT * FROM color ORDER BY name")


# ─────────────────────────────────────────
# СУМКИ
# ─────────────────────────────────────────

def get_bags(q='', type_id='', material_id='', manufacturer_id='',
             price_min='', price_max='', sort=''):
    """Каталог с фильтрами и сортировкой."""
    sql = """
        SELECT b.*, 
               t.name  AS type_name,
               m.name  AS material_name,
               mn.name AS manufacturer_name
        FROM bag b
        LEFT JOIN type         t  ON b.type_id         = t.id
        LEFT JOIN material     m  ON b.material_id     = m.id
        LEFT JOIN manufacturer mn ON b.manufacturer_id = mn.id
        WHERE b.quantity > 0
    """
    params = []

    if q:
        sql += " AND (b.name LIKE %s OR b.description LIKE %s)"
        params += [f'%{q}%', f'%{q}%']
    if type_id:
        sql += " AND b.type_id = %s"
        params.append(type_id)
    if material_id:
        sql += " AND b.material_id = %s"
        params.append(material_id)
    if manufacturer_id:
        sql += " AND b.manufacturer_id = %s"
        params.append(manufacturer_id)
    if price_min:
        sql += " AND b.price >= %s"
        params.append(price_min)
    if price_max:
        sql += " AND b.price <= %s"
        params.append(price_max)

    sort_map = {
        'price_asc':  'b.price ASC',
        'price_desc': 'b.price DESC',
        'name':       'b.name ASC',
        'new':        'b.id DESC',
    }
    sql += f" ORDER BY {sort_map.get(sort, 'b.id DESC')}"

    return _query(sql, params)


def get_bag_by_id(bag_id):
    rows = _query("""
        SELECT b.*, 
               t.name  AS type_name,
               m.name  AS material_name,
               mn.name AS manufacturer_name,
               mn.country AS manufacturer_country
        FROM bag b
        LEFT JOIN type         t  ON b.type_id         = t.id
        LEFT JOIN material     m  ON b.material_id     = m.id
        LEFT JOIN manufacturer mn ON b.manufacturer_id = mn.id
        WHERE b.id = %s
    """, [bag_id])
    return rows[0] if rows else None


def get_bag_colors(bag_id):
    return _query("""
        SELECT c.id, c.name FROM color c
        JOIN bag_has_color bc ON c.id = bc.color_id
        WHERE bc.bag_id = %s
    """, [bag_id])
    
def get_bag_color_images(bag_id):
    """
    Возвращает фото сгруппированные по цветам.
    Формат: {color_id: {'color_name': str, 'images': [url, ...]}}
    """
    rows = _query("""
        SELECT bci.color_id, c.name AS color_name, bci.image, bci.sort_order
        FROM bag_color_image bci
        JOIN color c ON c.id = bci.color_id
        WHERE bci.bag_id = %s
        ORDER BY bci.color_id, bci.sort_order
    """, [bag_id])

    result = {}
    for row in rows:
        cid = row['color_id']
        if cid not in result:
            result[cid] = {'color_name': row['color_name'], 'images': []}
        result[cid]['images'].append(row['image'])
    return result


def get_bag_avg_rating(bag_id):
    rows = _query("""
        SELECT ROUND(AVG(rating), 1) AS avg_rating, COUNT(*) AS cnt
        FROM review WHERE bag_id = %s AND is_approved = 1
    """, [bag_id])
    return rows[0] if rows else {'avg_rating': None, 'cnt': 0}


def decrease_bag_quantity(bag_id, amount):
    _execute("UPDATE bag SET quantity = quantity - %s WHERE id = %s", [amount, bag_id])


# ─────────────────────────────────────────
# КОРЗИНА
# ─────────────────────────────────────────

def get_or_create_basket(user_id):
    rows = _query("SELECT * FROM basket WHERE users_id = %s", [user_id])
    if rows:
        return rows[0]['id']
    return _execute("INSERT INTO basket (users_id) VALUES (%s)", [user_id])


def get_basket_items(user_id):
    basket_id = get_or_create_basket(user_id)
    return _query("""
        SELECT bh.id, bh.quantity, bh.bag_id, bh.color_id,
               b.name, b.price, b.image,
               mn.name AS manufacturer_name,
               c.name  AS color_name,
               (b.price * bh.quantity) AS subtotal
        FROM basket_has_bag bh
        JOIN bag b ON bh.bag_id = b.id
        LEFT JOIN manufacturer mn ON b.manufacturer_id = mn.id
        LEFT JOIN color c ON bh.color_id = c.id
        WHERE bh.basket_id = %s
    """, [basket_id])


def basket_add_item(user_id, bag_id, color_id=None):
    basket_id = get_or_create_basket(user_id)
    existing = _query(
        "SELECT * FROM basket_has_bag WHERE basket_id=%s AND bag_id=%s AND color_id<=>%s",
        [basket_id, bag_id, color_id]
    )
    if existing:
        _execute(
            "UPDATE basket_has_bag SET quantity = quantity + 1 WHERE basket_id=%s AND bag_id=%s AND color_id<=>%s",
            [basket_id, bag_id, color_id]
        )
    else:
        _execute(
            "INSERT INTO basket_has_bag (basket_id, bag_id, color_id, quantity) VALUES (%s,%s,%s,1)",
            [basket_id, bag_id, color_id]
        )


def basket_remove_item(item_id, user_id):
    basket_id = get_or_create_basket(user_id)
    _execute(
        "DELETE FROM basket_has_bag WHERE id=%s AND basket_id=%s",
        [item_id, basket_id]
    )


def basket_update_item(item_id, user_id, quantity):
    basket_id = get_or_create_basket(user_id)
    if quantity < 1:
        _execute(
            "DELETE FROM basket_has_bag WHERE id=%s AND basket_id=%s",
            [item_id, basket_id]
        )
    else:
        _execute(
            "UPDATE basket_has_bag SET quantity=%s WHERE id=%s AND basket_id=%s",
            [quantity, item_id, basket_id]
        )


def basket_clear(user_id):
    basket_id = get_or_create_basket(user_id)
    _execute("DELETE FROM basket_has_bag WHERE basket_id=%s", [basket_id])


def basket_total(user_id):
    items = get_basket_items(user_id)
    return sum(float(item['price']) * item['quantity'] for item in items)


def basket_count(user_id):
    items = get_basket_items(user_id)
    return sum(item['quantity'] for item in items)


# ─────────────────────────────────────────
# ЗАКАЗЫ
# ─────────────────────────────────────────

def create_order(user_id, addresses, total_price):
    return _execute(
        "INSERT INTO orders (users_id, addresses, total_price, status) VALUES (%s,%s,%s,'new')",
        [user_id, addresses, total_price]
    )


def create_order_item(order_id, bag_id, quantity, price, color_id=None, color_name=None):
    _execute(
        "INSERT INTO orders_has_bag (orders_id, bag_id, quantity, price_at_order, color_id, color_name) VALUES (%s,%s,%s,%s,%s,%s)",
        [order_id, bag_id, quantity, price, color_id, color_name]
    )


def get_user_orders(user_id):
    return _query("""
        SELECT id, date_orders, status, addresses, total_price
        FROM orders
        WHERE users_id = %s
        ORDER BY date_orders DESC
    """, [user_id])


def get_order_by_id(order_id, user_id=None):
    sql = "SELECT * FROM orders WHERE id=%s"
    params = [order_id]
    if user_id is not None:
        sql += " AND users_id=%s"
        params.append(user_id)
    rows = _query(sql, params)
    return rows[0] if rows else None


def get_order_items(order_id):
    return _query("""
        SELECT oh.quantity, oh.price_at_order, oh.color_name,
               b.name AS bag_name, b.image,
               (oh.quantity * oh.price_at_order) AS subtotal
        FROM orders_has_bag oh
        LEFT JOIN bag b ON oh.bag_id = b.id
        WHERE oh.orders_id = %s
    """, [order_id])


def get_all_orders():
    return _query("""
        SELECT o.*, u.name AS user_name, u.email AS user_email
        FROM orders o
        JOIN users u ON o.users_id = u.id
        ORDER BY o.date_orders DESC
    """)


def update_order_status(order_id, status):
    _execute("UPDATE orders SET status=%s WHERE id=%s", [status, order_id])


# ─────────────────────────────────────────
# ОТЗЫВЫ
# ─────────────────────────────────────────

def get_bag_reviews(bag_id):
    return _query("""
        SELECT r.*, u.name AS user_name, u.surname AS user_surname
        FROM review r
        JOIN users u ON r.users_id = u.id
        WHERE r.bag_id = %s AND r.is_approved = 1
        ORDER BY r.date_created DESC
    """, [bag_id])


def get_user_review(user_id, bag_id):
    rows = _query(
        "SELECT * FROM review WHERE users_id=%s AND bag_id=%s",
        [user_id, bag_id]
    )
    return rows[0] if rows else None


def create_review(user_id, bag_id, rating, comment):
    _execute(
        "INSERT INTO review (users_id, bag_id, rating, comment) VALUES (%s,%s,%s,%s)",
        [user_id, bag_id, rating, comment]
    )


def get_pending_reviews():
    return _query("""
        SELECT r.*, u.name AS user_name, b.name AS bag_name
        FROM review r
        JOIN users u ON r.users_id = u.id
        JOIN bag   b ON r.bag_id   = b.id
        WHERE r.is_approved = 0
        ORDER BY r.date_created DESC
    """)


def approve_review(review_id):
    _execute("UPDATE review SET is_approved=1 WHERE id=%s", [review_id])


def delete_review(review_id):
    _execute("DELETE FROM review WHERE id=%s", [review_id])


# ─────────────────────────────────────────
# ЛОГИРОВАНИЕ
# ─────────────────────────────────────────

def log_action(module, ip, user_id=None, price=None):
    _execute(
        "INSERT INTO logging (module, ip, users_id, price) VALUES (%s,%s,%s,%s)",
        [module, ip, user_id, price]
    )


# ─────────────────────────────────────────
# АНАЛИТИКА (отчёты)
# ─────────────────────────────────────────

def report_revenue_last30():
    rows = _query("""
        SELECT COALESCE(SUM(total_price), 0) AS total,
               COUNT(*) AS cnt
        FROM orders
        WHERE date_orders >= DATE_SUB(NOW(), INTERVAL 30 DAY)
    """)
    return rows[0] if rows else {'total': 0, 'cnt': 0}


def report_top_bags():
    return _query("""
        SELECT b.name AS bag_name,
               SUM(oh.quantity) AS total_qty,
               SUM(oh.quantity * oh.price_at_order) AS total_sum
        FROM orders_has_bag oh
        JOIN bag b ON oh.bag_id = b.id
        GROUP BY oh.bag_id, b.name
        ORDER BY total_qty DESC
        LIMIT 10
    """)


def report_orders_by_status():
    return _query("""
        SELECT status, COUNT(*) AS cnt
        FROM orders
        GROUP BY status
    """)
def get_analytics():
    total_orders = _query("SELECT COUNT(*) AS cnt FROM orders")[0]['cnt']
    total_revenue = int(_query("SELECT COALESCE(SUM(total_price), 0) AS rev FROM orders WHERE status='paid'")[0]['rev'])
    total_users = _query("SELECT COUNT(*) AS cnt FROM users")[0]['cnt']
    total_bags = _query("SELECT COUNT(*) AS cnt FROM bag")[0]['cnt']

    orders_by_status = _query("SELECT status, COUNT(*) AS cnt FROM orders GROUP BY status ORDER BY cnt DESC")
    for row in orders_by_status:
        row['status_label'] = _STATUS_LABELS.get(row['status'], row['status'])

    top_bags = _query("""
        SELECT b.name, SUM(ob.quantity) AS total_qty
        FROM orders_has_bag ob
        JOIN bag b ON b.id = ob.bag_id
        JOIN orders o ON o.id = ob.orders_id
        WHERE o.status NOT IN ('cancelled', 'returned')
        GROUP BY b.id, b.name
        ORDER BY total_qty DESC
        LIMIT 5
    """)

    revenue_by_month = _query("""
        SELECT DATE_FORMAT(date_orders, '%Y-%m') AS month,
               SUM(total_price) AS revenue
        FROM orders WHERE status = 'paid'
        GROUP BY month ORDER BY month DESC LIMIT 12
    """)
    for row in revenue_by_month:
        row['revenue'] = int(row['revenue'])

    new_users_by_month = _query("""
        SELECT DATE_FORMAT(date_joined, '%Y-%m') AS month, COUNT(*) AS cnt
        FROM users
        GROUP BY month ORDER BY month DESC LIMIT 12
    """)

    return {
        'total_orders':       total_orders,
        'total_revenue':      total_revenue,
        'total_users':        total_users,
        'total_bags':         total_bags,
        'orders_by_status':   orders_by_status,
        'top_bags':           top_bags,
        'revenue_by_month':   revenue_by_month,
        'new_users_by_month': new_users_by_month,
    }

# ─────────────────────────────────────────
# АНАЛИТИКА
# ─────────────────────────────────────────

_STATUS_LABELS = {
    'new':        'Новый',
    'confirmed':  'Подтверждён',
    'paid':       'Оплачен',
    'processing': 'В обработке',
    'shipped':    'Отправлен',
    'delivered':  'Доставлен',
    'cancelled':  'Отменён',
    'returned':   'Возврат',
}


def get_analytics():
    total_orders  = _query("SELECT COUNT(*) AS cnt FROM orders")[0]['cnt']
    total_revenue = int(_query("SELECT COALESCE(SUM(total_price), 0) AS rev FROM orders WHERE status='paid'")[0]['rev'])
    total_users   = _query("SELECT COUNT(*) AS cnt FROM users")[0]['cnt']
    total_bags    = _query("SELECT COUNT(*) AS cnt FROM bag")[0]['cnt']

    orders_by_status = _query("SELECT status, COUNT(*) AS cnt FROM orders GROUP BY status ORDER BY cnt DESC")
    for row in orders_by_status:
        row['status_label'] = _STATUS_LABELS.get(row['status'], row['status'])

    top_bags = _query("""
        SELECT b.name, SUM(ob.quantity) AS total_qty
        FROM orders_has_bag ob
        JOIN bag b ON b.id = ob.bag_id
        JOIN orders o ON o.id = ob.orders_id
        WHERE o.status NOT IN ('cancelled', 'returned')
        GROUP BY b.id, b.name
        ORDER BY total_qty DESC LIMIT 5
    """)

    revenue_by_month = _query("""
        SELECT DATE_FORMAT(date_orders, '%%Y-%%m') AS month,
               SUM(total_price) AS revenue
        FROM orders WHERE status = 'paid'
        GROUP BY month ORDER BY month DESC LIMIT 12
    """)
    for row in revenue_by_month:
        row['revenue'] = int(row['revenue'])

    new_users_by_month = _query("""
        SELECT DATE_FORMAT(date_joined, '%%Y-%%m') AS month, COUNT(*) AS cnt
        FROM users GROUP BY month ORDER BY month DESC LIMIT 12
    """)

    return {
        'total_orders':       total_orders,
        'total_revenue':      total_revenue,
        'total_users':        total_users,
        'total_bags':         total_bags,
        'orders_by_status':   orders_by_status,
        'top_bags':           top_bags,
        'revenue_by_month':   revenue_by_month,
        'new_users_by_month': new_users_by_month,
    }