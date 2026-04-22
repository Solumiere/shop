from django import forms
import re


def validate_phone(phone):
    """Проверяет что телефон в формате +7XXXXXXXXXX"""
    if not phone:
        return
    if not re.match(r'^\+7\d{10}$', phone):
        raise forms.ValidationError('Введите телефон в формате +7XXXXXXXXXX (11 цифр после +7).')


class RegisterForm(forms.Form):
    name     = forms.CharField(label='Имя', max_length=45,
                               widget=forms.TextInput(attrs={'placeholder': 'Имя'}))
    surname  = forms.CharField(label='Фамилия', max_length=45, required=False,
                               widget=forms.TextInput(attrs={'placeholder': 'Фамилия'}))
    email    = forms.EmailField(label='Email',
                                widget=forms.EmailInput(attrs={'placeholder': 'example@mail.ru'}))
    phone    = forms.CharField(label='Телефон', max_length=13, required=False,
                               widget=forms.TextInput(attrs={'placeholder': '+7XXXXXXXXXX'}))
    password = forms.CharField(label='Пароль', min_length=6,
                               widget=forms.PasswordInput(attrs={'placeholder': 'Минимум 6 символов'}))
    password2 = forms.CharField(label='Повторите пароль',
                                widget=forms.PasswordInput(attrs={'placeholder': 'Повторите пароль'}))

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        validate_phone(phone)
        return phone

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Пароли не совпадают.')
        return cleaned


class LoginForm(forms.Form):
    email    = forms.EmailField(label='Email',
                                widget=forms.EmailInput(attrs={'placeholder': 'example@mail.ru'}))
    password = forms.CharField(label='Пароль',
                               widget=forms.PasswordInput(attrs={'placeholder': 'Пароль'}))


class ProfileForm(forms.Form):
    name      = forms.CharField(label='Имя', max_length=45,
                                widget=forms.TextInput(attrs={'placeholder': 'Имя'}))
    surname   = forms.CharField(label='Фамилия', max_length=45, required=False,
                                widget=forms.TextInput(attrs={'placeholder': 'Фамилия'}))
    phone     = forms.CharField(label='Телефон', max_length=13, required=False,
                                widget=forms.TextInput(attrs={'placeholder': '+7XXXXXXXXXX'}))
    addresses = forms.CharField(label='Адрес доставки', max_length=100, required=False,
                                widget=forms.TextInput(attrs={'placeholder': 'Улица, дом, квартира, город'}))

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        validate_phone(phone)
        return phone


class OrderForm(forms.Form):
    addresses = forms.CharField(
        label='Адрес доставки',
        max_length=255,
        widget=forms.TextInput(attrs={'placeholder': 'Улица, дом, квартира, город'})
    )


class ReviewForm(forms.Form):
    RATING_CHOICES = [(str(i), f'{i} ★') for i in range(1, 6)]
    rating  = forms.ChoiceField(label='Оценка', choices=RATING_CHOICES)
    comment = forms.CharField(label='Комментарий', required=False,
                              widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Ваш отзыв...'}))