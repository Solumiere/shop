from django.urls import path
from . import views

urlpatterns = [
    path('',                      views.catalog,       name='catalog'),
    path('bag/<int:bag_id>/',     views.bag_detail,    name='bag_detail'),

    path('cart/',                          views.cart,         name='cart'),
    path('cart/add/<int:bag_id>/',         views.cart_add,     name='cart_add'),
    path('cart/remove/<int:item_id>/',     views.cart_remove,  name='cart_remove'),
    path('cart/update/<int:item_id>/',     views.cart_update,  name='cart_update'),

    path('checkout/',                      views.checkout,      name='checkout'),
    path('order/<int:order_id>/',          views.order_detail,  name='order_detail'),
    path('order/<int:order_id>/cancel/',   views.order_cancel,  name='order_cancel'),
    path('order/<int:order_id>/pay/',      views.order_pay,     name='order_pay'),
    path('orders/',                        views.order_history, name='order_history'),

    path('register/', views.register,    name='register'),
    path('login/',    views.user_login,  name='login'),
    path('logout/',   views.user_logout, name='logout'),

    path('profile/', views.profile, name='profile'),

    path('analytics/', views.analytics, name='analytics'),
]