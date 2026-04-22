/* =============================================================
   SventyBag — Объединённые скрипты
   main.js
   =============================================================
   СОДЕРЖАНИЕ:
   1.  Утилиты (вспомогательные функции)
   2.  Автоскрытие уведомлений (alerts)
   3.  Валидация формы регистрации
   4.  Валидация формы оформления заказа (checkout)
   5.  Валидация количества в корзине
   6.  Маска для полей имени / фамилии
   7.  Маска для поля телефона
   8.  Корзина — изменение количества товара (changeQty)
   9.  Оплата заказа — маски карты и валидация (order_pay)
   10. Оформление заказа — карта Leaflet и сборка адреса
   11. Галерея товара (bag_detail)
   12. Выбор цвета товара (bag_detail)
   ============================================================= */


/* =============================================================
   1. УТИЛИТЫ
   ============================================================= */

/**
 * Показывает сообщение об ошибке рядом с полем формы.
 * @param {HTMLElement} field  — поле ввода
 * @param {string}      message — текст ошибки
 */
function showError(field, message) {
    const existing = field.parentNode.querySelector('.form-error');
    if (existing) {
        existing.remove();
    }

    const err = document.createElement('p');
    err.className = 'form-error';
    err.textContent = message;
    field.parentNode.appendChild(err);
    field.focus();
}


/* =============================================================
   2. АВТОСКРЫТИЕ УВЕДОМЛЕНИЙ (alerts)
   ============================================================= */

document.addEventListener('DOMContentLoaded', function () {

    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            setTimeout(function () {
                alert.remove();
            }, 500);
        }, 4000);
    });


    /* =========================================================
       3. ВАЛИДАЦИЯ ФОРМЫ РЕГИСТРАЦИИ
       ========================================================= */

    const registerForm = document.querySelector('form[action*="register"], .auth-box form');
    if (registerForm) {
        registerForm.addEventListener('submit', function (e) {
            const password  = registerForm.querySelector('input[name="password"]');
            const password2 = registerForm.querySelector('input[name="password2"]');

            if (password && password2) {
                if (password.value.length < 6) {
                    e.preventDefault();
                    showError(password, 'Пароль должен быть не менее 6 символов.');
                    return;
                }

                if (password.value !== password2.value) {
                    e.preventDefault();
                    showError(password2, 'Пароли не совпадают.');
                }
            }
        });
    }


    /* =========================================================
       4. ВАЛИДАЦИЯ ФОРМЫ ОФОРМЛЕНИЯ ЗАКАЗА (checkout)
       ========================================================= */

    const checkoutForm = document.querySelector('.checkout-form form');
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', function (e) {
            const addr = checkoutForm.querySelector('input[name="addresses"]');
            if (addr && addr.value.trim().length < 5) {
                e.preventDefault();
                showError(addr, 'Укажите корректный адрес доставки.');
            }
        });
    }


    /* =========================================================
       5. ВАЛИДАЦИЯ КОЛИЧЕСТВА В КОРЗИНЕ
       ========================================================= */

    document.querySelectorAll('.qty-form input[name="quantity"]').forEach(function (input) {
        input.addEventListener('change', function () {
            const val = parseInt(this.value);
            if (isNaN(val) || val < 1) {
                this.value = 1;
            }
            if (val > 99) {
                this.value = 99;
            }
        });
    });


    /* =========================================================
       6. МАСКА ДЛЯ ПОЛЕЙ ИМЕНИ / ФАМИЛИИ
       ========================================================= */

    document.querySelectorAll('input[name="name"], input[name="surname"]').forEach(function (input) {
        input.addEventListener('input', function () {
            this.value = this.value.replace(/[^а-яёА-ЯЁa-zA-Z\-\s]/g, '');
        });
    });


    /* =========================================================
       7. МАСКА ДЛЯ ПОЛЯ ТЕЛЕФОНА
       ========================================================= */

    document.querySelectorAll('input[name="phone"]').forEach(function (input) {
        input.addEventListener('focus', function () {
            if (!this.value) {
                this.value = '+7';
            }
        });

        input.addEventListener('input', function () {
            let val = this.value.replace(/[^\d+]/g, '');
            if (!val.startsWith('+7')) {
                val = '+7' + val.replace(/\D/g, '');
            }
            if (val.length > 12) {
                val = val.slice(0, 12);
            }
            this.value = val;
        });
    });

}); /* конец DOMContentLoaded */


/* =============================================================
   8. КОРЗИНА — ИЗМЕНЕНИЕ КОЛИЧЕСТВА ТОВАРА
   =============================================================
   Вызывается из cart.html: onclick="changeQty(...)"
   ============================================================= */

/**
 * Изменяет количество товара в корзине на странице и отправляет AJAX-запрос.
 *
 * @param {number} itemId  — id позиции корзины
 * @param {number} delta   — изменение (+1 или -1)
 * @param {string} url     — URL для POST-запроса
 * @param {number} price   — цена единицы товара
 * @param {number} stock   — доступный остаток на складе
 */
function changeQty(itemId, delta, url, price, stock) {
    const qtyEl    = document.getElementById('qty-'   + itemId);
    const subEl    = document.getElementById('sub-'   + itemId);
    const plusBtn  = document.getElementById('plus-'  + itemId);
    const minusBtn = document.getElementById('minus-' + itemId);

    let qty = parseInt(qtyEl.dataset.qty, 10) + delta;
    if (isNaN(qty) || qty < 1) {
        qty = 1;
    }
    if (qty > stock) {
        qty = stock;
    }

    /* Обновляем data-атрибут и текст количества */
    qtyEl.dataset.qty = qty;
    qtyEl.textContent = qty;

    /* Обновляем подытог позиции */
    const subVal = (price * qty).toFixed(2);
    subEl.dataset.sub = subVal;
    subEl.textContent = subVal.replace('.', ',') + ' ₽';

    /* Состояние кнопки «+» */
    plusBtn.disabled      = qty >= stock;
    plusBtn.style.opacity = qty >= stock ? '0.4' : '1';
    plusBtn.style.cursor  = qty >= stock ? 'not-allowed' : 'pointer';

    /* Состояние кнопки «−» */
    minusBtn.disabled      = qty <= 1;
    minusBtn.style.opacity = qty <= 1 ? '0.4' : '1';
    minusBtn.style.cursor  = qty <= 1 ? 'not-allowed' : 'pointer';

    /* Пересчёт общего итога корзины */
    let total = 0;
    document.querySelectorAll('.cart-item-subtotal').forEach(function (el) {
        total += parseFloat(el.dataset.sub) || 0;
    });
    document.getElementById('cart-total').textContent =
        total.toFixed(2).replace('.', ',') + ' ₽';

    /* CSRF-токен берём из глобальной переменной (задаётся в cart.html) */
    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
            'X-CSRFToken': window.csrfToken || ''
        },
        body: 'quantity=' + qty
    });
}


/* =============================================================
   9. ОПЛАТА ЗАКАЗА — МАСКИ КАРТЫ И ВАЛИДАЦИЯ (order_pay)
   ============================================================= */

document.addEventListener('DOMContentLoaded', function () {

    /* Маска номера карты: «0000 0000 0000 0000» */
    const cardNumInput = document.getElementById('cardNum');
    if (cardNumInput) {
        cardNumInput.addEventListener('input', function () {
            let v = this.value.replace(/\D/g, '').substring(0, 16);
            this.value = v.match(/.{1,4}/g)?.join(' ') || v;
        });
    }

    /* Маска срока действия: «ММ/ГГ» */
    const cardExpInput = document.getElementById('cardExp');
    if (cardExpInput) {
        cardExpInput.addEventListener('input', function () {
            let v = this.value.replace(/\D/g, '').substring(0, 4);
            if (v.length >= 2) {
                v = v.substring(0, 2) + '/' + v.substring(2);
            }
            this.value = v;
        });
    }

});

/**
 * Валидация данных банковской карты перед отправкой формы.
 * Возвращает false (блокирует submit) при ошибке.
 */
function validateCard() {
    const num  = document.getElementById('cardNum').value.replace(/\s/g, '');
    const exp  = document.getElementById('cardExp').value;
    const cvv  = document.getElementById('cardCvv').value;
    const name = document.getElementById('cardName').value.trim();

    if (num.length !== 16) {
        alert('Введите корректный номер карты (16 цифр)');
        return false;
    }
    if (exp.length !== 5) {
        alert('Введите срок действия ММ/ГГ');
        return false;
    }
    if (cvv.length !== 3) {
        alert('Введите CVV (3 цифры)');
        return false;
    }
    if (!name) {
        alert('Введите имя держателя карты');
        return false;
    }
    return true;
}


/* =============================================================
   10. ОФОРМЛЕНИЕ ЗАКАЗА — КАРТА LEAFLET И СБОРКА АДРЕСА
   ============================================================= */

document.addEventListener('DOMContentLoaded', function () {

    /* Минимальная дата доставки — завтра */
    const deliveryDateInput = document.getElementById('delivery_date');
    if (deliveryDateInput) {
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);
        deliveryDateInput.min = tomorrow.toISOString().split('T')[0];
    }

    /* Инициализация карты Leaflet */
    let map    = null;
    let marker = null;

    const mapToggleBtn = document.getElementById('mapToggle');
    if (mapToggleBtn) {
        mapToggleBtn.addEventListener('click', function () {
            const block = document.getElementById('mapBlock');
            const open  = block.style.display === 'none';
            block.style.display = open ? 'block' : 'none';
            this.textContent    = open ? '✕ Закрыть карту' : '🗺 Выбрать адрес на карте';

            if (open && !map) {
                map = L.map('map').setView([52.2978, 104.2964], 13);
                L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                    attribution: '© OpenStreetMap'
                }).addTo(map);

                map.on('click', function (e) {
                    if (marker) {
                        marker.remove();
                    }
                    marker = L.marker(e.latlng).addTo(map);

                    fetch(
                        'https://nominatim.openstreetmap.org/reverse' +
                        '?lat=' + e.latlng.lat +
                        '&lon=' + e.latlng.lng +
                        '&format=json&accept-language=ru'
                    )
                        .then(function (r) { return r.json(); })
                        .then(function (data) {
                            const a = data.address || {};
                            if (a.city || a.town || a.village) {
                                document.getElementById('city').value =
                                    a.city || a.town || a.village;
                            }
                            if (a.road) {
                                document.getElementById('street').value = a.road;
                            }
                            if (a.house_number) {
                                document.getElementById('house').value = a.house_number;
                            }
                            document.getElementById('mapAddress').textContent =
                                '📍 ' + data.display_name;
                        });
                });
            }

            if (open && map) {
                setTimeout(function () { map.invalidateSize(); }, 100);
            }
        });
    }

    /* Сборка полного адреса перед отправкой формы */
    const orderForm = document.getElementById('orderForm');
    if (orderForm) {
        orderForm.addEventListener('submit', function (e) {
            const city   = document.getElementById('city').value.trim();
            const street = document.getElementById('street').value.trim();
            const house  = document.getElementById('house').value.trim();
            const flat   = document.getElementById('flat').value.trim();

            if (!city || !street || !house) {
                e.preventDefault();
                alert('Заполните город, улицу и дом!');
                return;
            }

            let full = 'г. ' + city + ', ' + street + ', д. ' + house;
            if (flat) {
                full += ', кв. ' + flat;
            }
            document.getElementById('addresses').value = full;
        });
    }

});


/* =============================================================
   11. ГАЛЕРЕЯ ТОВАРА (bag_detail)
   =============================================================
   Переменные COLOR_IMAGES и DEFAULT_IMAGE задаются
   инлайн-скриптом в шаблоне bag_detail.html.
   ============================================================= */

/** Состояние галереи */
var currentImages = [];
var currentIndex  = 0;

/**
 * Отображает изображение по индексу в массиве currentImages.
 * @param {number} index
 */
function showImage(index) {
    if (!currentImages.length) { return; }
    currentIndex = (index + currentImages.length) % currentImages.length;

    const mainImg    = document.getElementById('galleryMainImg');
    const placeholder = document.getElementById('galleryPlaceholder');

    mainImg.style.opacity = '0';
    setTimeout(function () {
        mainImg.src = '/media/' + currentImages[currentIndex];
        mainImg.classList.remove('gallery-hidden');
        placeholder.classList.add('gallery-hidden');
        mainImg.style.opacity = '1';
    }, 120);

    /* Подсветка активной миниатюры */
    document.querySelectorAll('.gallery-thumb').forEach(function (t, i) {
        t.classList.toggle('active', i === currentIndex);
    });

    /* Показ/скрытие стрелок */
    var showArrows = currentImages.length > 1;
    document.getElementById('galleryPrev').classList.toggle('visible', showArrows);
    document.getElementById('galleryNext').classList.toggle('visible', showArrows);
}

/**
 * Переключает изображение галереи на delta позиций (±1).
 * @param {number} delta
 */
function galleryMove(delta) {
    showImage(currentIndex + delta);
}

/** Перестраивает блок миниатюр галереи. */
function buildThumbs() {
    var container = document.getElementById('galleryThumbs');
    if (!container) { return; }
    container.innerHTML = '';

    if (currentImages.length <= 1) { return; }

    container.style.display = 'flex';
    currentImages.forEach(function (img, i) {
        var el = document.createElement('img');
        el.src = '/media/' + img;
        el.className = 'gallery-thumb' + (i === 0 ? ' active' : '');
        el.onclick = (function (idx) {
            return function () { showImage(idx); };
        })(i);
        container.appendChild(el);
    });
}


/* =============================================================
   12. ВЫБОР ЦВЕТА ТОВАРА (bag_detail)
   =============================================================
   Переменные COLOR_IMAGES, DEFAULT_IMAGE и COLOR_MAP
   задаются инлайн-скриптом в шаблоне bag_detail.html.
   ============================================================= */

/**
 * Обрабатывает клик по кружку цвета:
 * — обновляет галерею изображений,
 * — обновляет подпись выбранного цвета,
 * — обновляет ссылку «Добавить в корзину».
 *
 * @param {HTMLElement} btn — кнопка-кружок (.color-swatch)
 */
function selectColor(btn) {
    var colorId   = btn.dataset.colorId;
    var colorName = btn.dataset.colorName;

    /* Переключаем класс selected */
    document.querySelectorAll('.color-swatch').forEach(function (b) {
        b.classList.remove('selected');
    });
    btn.classList.add('selected');

    var nameLabel = document.getElementById('selected-color-name');
    if (nameLabel) {
        nameLabel.textContent = colorName;
    }

    /* Обновляем галерею */
    if (
        typeof COLOR_IMAGES !== 'undefined' &&
        COLOR_IMAGES[colorId] &&
        COLOR_IMAGES[colorId].images.length
    ) {
        currentImages = COLOR_IMAGES[colorId].images;
    } else if (typeof DEFAULT_IMAGE !== 'undefined' && DEFAULT_IMAGE) {
        currentImages = [DEFAULT_IMAGE];
    } else {
        currentImages = [];
        var mainImg   = document.getElementById('galleryMainImg');
        var ph        = document.getElementById('galleryPlaceholder');
        var thumbsCnt = document.getElementById('galleryThumbs');
        var prev      = document.getElementById('galleryPrev');
        var next      = document.getElementById('galleryNext');
        if (mainImg)   { mainImg.classList.add('gallery-hidden'); }
        if (ph)        { ph.classList.remove('gallery-hidden'); }
        if (thumbsCnt) { thumbsCnt.innerHTML = ''; }
        if (prev)      { prev.classList.remove('visible'); }
        if (next)      { next.classList.remove('visible'); }
    }

    currentIndex = 0;
    buildThumbs();
    showImage(0);

    /* Обновляем href кнопки «Добавить в корзину» */
    var cartBtn = document.getElementById('add-to-cart-btn');
    if (cartBtn) {
        var base = cartBtn.href.split('?')[0];
        cartBtn.href =
            base +
            '?color_id=' + colorId +
            '&color_name=' + encodeURIComponent(colorName);
    }
}

/* Инициализация галереи и цветовых кружков после загрузки DOM */
document.addEventListener('DOMContentLoaded', function () {

    /* Раскрашиваем кружки согласно COLOR_MAP */
    if (typeof COLOR_MAP !== 'undefined') {
        document.querySelectorAll('.color-swatch').forEach(function (btn) {
            var name = (btn.dataset.colorName || '').toLowerCase().trim();
            btn.style.backgroundColor = COLOR_MAP[name] || '#b0b0b0';
        });
    }

    /* Выбираем первый цвет (или показываем дефолтное фото) */
    var first = document.querySelector('.color-swatch');
    if (first) {
        selectColor(first);
    } else if (typeof DEFAULT_IMAGE !== 'undefined' && DEFAULT_IMAGE) {
        currentImages = [DEFAULT_IMAGE];
        buildThumbs();
        showImage(0);
    }

});