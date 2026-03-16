// BagShop — основные скрипты

// Автоматически скрываем уведомления через 4 секунды
document.addEventListener('DOMContentLoaded', function () {

    // Скрытие алертов
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            setTimeout(function () { alert.remove(); }, 500);
        }, 4000);
    });

    // Валидация формы регистрации на стороне клиента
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

    // Валидация формы заказа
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

    // Валидация количества в корзине
    document.querySelectorAll('.qty-form input[name="quantity"]').forEach(function (input) {
        input.addEventListener('change', function () {
            const val = parseInt(this.value);
            if (isNaN(val) || val < 1) { this.value = 1; }
            if (val > 99) { this.value = 99; }
        });
    });

});

function showError(field, message) {
    // Убираем старые ошибки рядом с полем
    const existing = field.parentNode.querySelector('.form-error');
    if (existing) existing.remove();

    const err = document.createElement('p');
    err.className = 'form-error';
    err.textContent = message;
    field.parentNode.appendChild(err);
    field.focus();
}
document.querySelectorAll('input[name="name"], input[name="surname"]').forEach(function(input) {
    input.addEventListener('input', function() {
        this.value = this.value.replace(/[^а-яёА-ЯЁa-zA-Z\-\s]/g, '');
    });
});

document.querySelectorAll('input[name="phone"]').forEach(function(input) {
    input.addEventListener('focus', function() {
        if (!this.value) this.value = '+7';
    });
    input.addEventListener('input', function() {
        let val = this.value.replace(/[^\d+]/g, '');
        if (!val.startsWith('+7')) {
            val = '+7' + val.replace(/\D/g, '');
        }
        if (val.length > 12) val = val.slice(0, 12);
        this.value = val;
    });
});
// Только буквы в полях имени и фамилии
document.querySelectorAll('input[name="name"], input[name="surname"]').forEach(function(input) {
    input.addEventListener('input', function() {
        this.value = this.value.replace(/[^а-яёА-ЯЁa-zA-Z\-\s]/g, '');
    });
});

// Автоформат телефона
document.querySelectorAll('input[name="phone"]').forEach(function(input) {
    input.addEventListener('focus', function() {
        if (!this.value) this.value = '+7';
    });
    input.addEventListener('input', function() {
        let val = this.value.replace(/[^\d+]/g, '');
        if (!val.startsWith('+7')) val = '+7' + val.replace(/\D/g, '');
        if (val.length > 12) val = val.slice(0, 12);
        this.value = val;
    });
});