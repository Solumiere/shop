from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password, check_password
from django.contrib import messages

from . import db
from .forms import RegisterForm, LoginForm, ProfileForm, OrderForm, ReviewForm

STATUS_LABELS = {
    'new':        'Новый',
    'confirmed':  'Подтверждён',
    'paid':       'Оплачен',
    'processing': 'В обработке',
    'shipped':    'Отправлен',
    'delivered':  'Доставлен',
    'cancelled':  'Отменён',
    'returned':   'Возврат',
}

def _get_ip(request):
    return request.META.get('REMOTE_ADDR', '0.0.0.0')

def _get_user_id(request):
    return request.session.get('custom_user_id')

def _login_custom(request, user_row):
    request.session['custom_user_id']    = user_row['id']
    request.session['custom_user_name']  = user_row['name']
    request.session['custom_user_email'] = user_row['email']
    request.session['custom_is_staff']   = bool(user_row.get('is_staff', 0))

def _logout_custom(request):
    for key in ['custom_user_id', 'custom_user_name', 'custom_user_email', 'custom_is_staff']:
        request.session.pop(key, None)

def catalog(request):
    q               = request.GET.get('q', '')
    type_id         = request.GET.get('type', '')
    material_id     = request.GET.get('material', '')
    manufacturer_id = request.GET.get('manufacturer', '')
    price_min       = request.GET.get('price_min', '')
    price_max       = request.GET.get('price_max', '')
    sort            = request.GET.get('sort', '')
    bags          = db.get_bags(q, type_id, material_id, manufacturer_id, price_min, price_max, sort)
    types         = db.get_all_types()
    materials     = db.get_all_materials()
    manufacturers = db.get_all_manufacturers()
    return render(request, 'shop/catalog.html', {
        'bags': bags, 'types': types, 'materials': materials,
        'manufacturers': manufacturers,
        'selected_type': type_id, 'selected_material': material_id,
        'selected_manufacturer': manufacturer_id,
        'price_min': price_min, 'price_max': price_max,
        'q': q, 'sort': sort,
    })

def bag_detail(request, bag_id):
    bag = db.get_bag_by_id(bag_id)
    if not bag:
        messages.error(request, 'Товар не найден.')
        return redirect('catalog')
    colors       = db.get_bag_colors(bag_id)
    color_images = db.get_bag_color_images(bag_id)
    reviews      = db.get_bag_reviews(bag_id)
    rating_info = db.get_bag_avg_rating(bag_id)
    user_id     = _get_user_id(request)
    user_review = db.get_user_review(user_id, bag_id) if user_id else None
    review_form = ReviewForm() if (user_id and not user_review) else None
    if request.method == 'POST' and user_id:
        form = ReviewForm(request.POST)
        if form.is_valid():
            db.create_review(user_id, bag_id,
                             form.cleaned_data['rating'],
                             form.cleaned_data['comment'])
            db.log_action('review_create', _get_ip(request), user_id)
            messages.success(request, 'Спасибо за отзыв!')
            return redirect('bag_detail', bag_id=bag_id)
        else:
            review_form = form
    import json
    return render(request, 'shop/bag_detail.html', {
        'bag': bag, 'colors': colors,
        'color_images': color_images,
        'color_images_json': json.dumps(color_images),
        'reviews': reviews, 'rating_info': rating_info,
        'review_form': review_form, 'user_review': user_review,
    })

def cart(request):
    user_id = _get_user_id(request)
    if not user_id:
        messages.error(request, 'Нужно войти в систему.')
        return redirect('login')
    # stock теперь приходит прямо из get_basket_items (из bag_has_color.quantity)
    items = [dict(item) for item in db.get_basket_items(user_id)]
    total = db.basket_total(user_id)
    return render(request, 'shop/cart.html', {'items': items, 'total': total})

def cart_add(request, bag_id):
    user_id = _get_user_id(request)
    if not user_id:
        messages.error(request, 'Нужно войти в систему.')
        return redirect('login')
    bag = db.get_bag_by_id(bag_id)
    if not bag:
        messages.error(request, 'Товар не найден.')
        return redirect('catalog')
    color_id   = request.GET.get('color_id') or request.POST.get('color_id')
    color_id   = int(color_id) if color_id else None
    color_name = request.GET.get('color_name') or request.POST.get('color_name') or ''

    # Если цвет не выбран (добавление с главного экрана) — берём первый цвет товара
    if color_id is None:
        colors = db.get_bag_colors(bag_id)
        if colors:
            color_id   = colors[0]['id']
            color_name = colors[0]['name']

    # Проверяем остаток по конкретному цвету
    color_stock = db.get_color_stock(bag_id, color_id) if color_id else int(bag['quantity'])
    current_in_cart = db.get_item_quantity_in_cart(user_id, bag_id, color_id)
    if current_in_cart >= color_stock:
        messages.error(request, f'Нельзя добавить больше — осталось {color_stock} шт.')
        return redirect(request.META.get('HTTP_REFERER', 'catalog'))

    db.basket_add_item(user_id, bag_id, color_id)
    db.log_action('cart_add', _get_ip(request), user_id)
    label = f'«{bag["name"]}»'
    if color_name:
        label += f' ({color_name})'
    messages.success(request, f'{label} добавлена в корзину.')
    return redirect(request.META.get('HTTP_REFERER', 'catalog'))

def cart_remove(request, item_id):
    user_id = _get_user_id(request)
    if not user_id:
        return redirect('login')
    db.basket_remove_item(item_id, user_id)
    messages.success(request, 'Товар удалён из корзины.')
    return redirect('cart')

def cart_update(request, item_id):
    from django.http import JsonResponse
    user_id = _get_user_id(request)
    if not user_id:
        return JsonResponse({'ok': False}, status=403)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except (ValueError, TypeError):
        quantity = 1
    # Защита: не даём записать 0 или отрицательное — минимум 1
    if quantity < 1:
        quantity = 1
    db.basket_update_item(item_id, user_id, quantity)
    return JsonResponse({'ok': True})

def checkout(request):
    user_id = _get_user_id(request)
    if not user_id:
        return redirect('login')
    items = db.get_basket_items(user_id)
    if not items:
        messages.error(request, 'Корзина пуста.')
        return redirect('cart')
    total     = db.basket_total(user_id)
    user_data = db.get_user_by_id(user_id)
    form      = OrderForm(initial={'addresses': user_data.get('addresses', '')})
    if request.method == 'POST':
        city          = request.POST.get('city', '').strip()
        street        = request.POST.get('street', '').strip()
        house         = request.POST.get('house', '').strip()
        flat          = request.POST.get('flat', '').strip()
        delivery_date = request.POST.get('delivery_date', '')
        delivery_time = request.POST.get('delivery_time', '')
        comment       = request.POST.get('comment', '')
        errors = []
        if not city:          errors.append('Укажите город.')
        if not street:        errors.append('Укажите улицу.')
        if not house:         errors.append('Укажите дом.')
        if not delivery_date: errors.append('Выберите дату доставки.')
        if not delivery_time: errors.append('Выберите время доставки.')
        if errors:
            for e in errors:
                messages.error(request, e)
        else:
            full_address = f'г. {city}, {street}, д. {house}'
            if flat:    full_address += f', кв. {flat}'
            full_address += f'. Доставка: {delivery_date} {delivery_time}'
            if comment: full_address += f'. Комментарий: {comment}'
            order_id = db.create_order(user_id, full_address, total)
            for item in items:
                db.create_order_item(
                    order_id, item['bag_id'], item['quantity'], item['price'],
                    color_id=item.get('color_id'), color_name=item.get('color_name')
                )
            db.basket_clear(user_id)
            db.log_action('checkout', _get_ip(request), user_id, price=total)
            messages.success(request, f'Заказ №{order_id} оформлен!')
            return redirect('order_detail', order_id=order_id)
    return render(request, 'shop/checkout.html', {
        'items': items, 'total': total, 'form': form
    })

def order_detail(request, order_id):
    user_id = _get_user_id(request)
    if not user_id:
        return redirect('login')
    order = db.get_order_by_id(order_id, user_id)
    if not order:
        messages.error(request, 'Заказ не найден.')
        return redirect('order_history')
    items        = db.get_order_items(order_id)
    status_label = STATUS_LABELS.get(order['status'], order['status'])
    return render(request, 'shop/order_detail.html', {
        'order': order, 'items': items, 'status_label': status_label
    })

def order_history(request):
    user_id = _get_user_id(request)
    if not user_id:
        return redirect('login')
    orders = db.get_user_orders(user_id)
    for o in orders:
        o['status_label'] = STATUS_LABELS.get(o['status'], o['status'])
    return render(request, 'shop/order_history.html', {'orders': orders})

def order_cancel(request, order_id):
    user_id = _get_user_id(request)
    if not user_id:
        return redirect('login')
    order = db.get_order_by_id(order_id, user_id)
    if order and order['status'] in ('new', 'confirmed'):
        db.update_order_status(order_id, 'cancelled')
        messages.success(request, f'Заказ №{order_id} отменён.')
    else:
        messages.error(request, 'Этот заказ нельзя отменить.')
    return redirect('order_history')

def order_pay(request, order_id):
    user_id = _get_user_id(request)
    if not user_id:
        return redirect('login')
    order = db.get_order_by_id(order_id, user_id)
    if not order:
        messages.error(request, 'Заказ не найден.')
        return redirect('order_history')
    if order['status'] != 'new':
        messages.error(request, 'Этот заказ уже обработан.')
        return redirect('order_detail', order_id=order_id)
    if request.method == 'POST':
        db.update_order_status(order_id, 'paid')
        db.log_action('order_paid', _get_ip(request), user_id, price=order['total_price'])
        messages.success(request, f'Оплата прошла успешно! Заказ №{order_id} оплачен.')
        return redirect('order_detail', order_id=order_id)
    items = db.get_order_items(order_id)
    return render(request, 'shop/order_pay.html', {'order': order, 'items': items})

def register(request):
    if _get_user_id(request):
        return redirect('catalog')
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            if db.get_user_by_email(email):
                form.add_error('email', 'Пользователь с таким email уже существует.')
            else:
                password_hash = make_password(form.cleaned_data['password'])
                user_id = db.create_user(
                    form.cleaned_data['name'],
                    form.cleaned_data.get('surname', ''),
                    email,
                    form.cleaned_data.get('phone', ''),
                    password_hash,
                )
                user_row = db.get_user_by_id(user_id)
                _login_custom(request, user_row)
                db.log_action('register', _get_ip(request), user_id)
                messages.success(request, f'Добро пожаловать, {user_row["name"]}!')
                return redirect('catalog')
    return render(request, 'shop/register.html', {'form': form})

def user_login(request):
    if _get_user_id(request):
        return redirect('catalog')
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email    = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user_row = db.get_user_by_email(email)
            if user_row and check_password(password, user_row['password']):
                if not user_row.get('is_active', 1):
                    form.add_error(None, 'Аккаунт заблокирован.')
                else:
                    _login_custom(request, user_row)
                    db.log_action('login', _get_ip(request), user_row['id'])
                    messages.success(request, f'Вы вошли как {user_row["name"]}.')
                    return redirect(request.GET.get('next', 'catalog'))
            else:
                form.add_error(None, 'Неверный email или пароль.')
    return render(request, 'shop/login.html', {'form': form})

def user_logout(request):
    _logout_custom(request)
    return redirect('catalog')

def profile(request):
    user_id = _get_user_id(request)
    if not user_id:
        return redirect('login')
    user_data = db.get_user_by_id(user_id)
    form = ProfileForm(initial={
        'name':      user_data['name'],
        'surname':   user_data.get('surname', ''),
        'phone':     user_data.get('phone', ''),
        'addresses': user_data.get('addresses', ''),
    })
    if request.method == 'POST':
        form = ProfileForm(request.POST)
        if form.is_valid():
            db.update_user_profile(
                user_id,
                form.cleaned_data['name'],
                form.cleaned_data.get('surname', ''),
                form.cleaned_data.get('phone', ''),
                form.cleaned_data.get('addresses', ''),
            )
            request.session['custom_user_name'] = form.cleaned_data['name']
            messages.success(request, 'Данные сохранены.')
            return redirect('profile')
    recent_orders = db.get_user_orders(user_id)[:5]
    for o in recent_orders:
        o['status_label'] = STATUS_LABELS.get(o['status'], o['status'])
    return render(request, 'shop/profile.html', {
        'form': form, 'user_data': user_data, 'recent_orders': recent_orders
    })

def analytics(request):
    if not request.session.get('custom_is_staff'):
        messages.error(request, 'Доступ запрещён.')
        return redirect('catalog')
    stats = db.get_analytics()
    return render(request, 'shop/analytics.html', {'stats': stats})