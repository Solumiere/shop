/* =============================================================
   SventyBag — Объединённые скрипты
   main.js
   =============================================================
   СОДЕРЖАНИЕ (общие скрипты для всех страниц):
   1.  Утилиты (вспомогательные функции)
   2.  Автоскрытие уведомлений (alerts)
   3.  Валидация формы регистрации
   4.  Валидация формы оформления заказа (checkout)
   5.  Валидация количества в корзине
   6.  Маска для полей имени / фамилии
   7.  Маска для поля телефона
   Страничные скрипты — в соответствующих шаблонах:
   — cart.html:       changeQty()
   — order_pay.html:  маски карты, validateCard()
   — checkout.html:   карта Leaflet, сборка адреса
   — bag_detail.html: галерея, выбор цвета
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
