def cart_count(request):
    count = 0
    if request.session.get('custom_user_id'):
        try:
            from .db import basket_count
            count = basket_count(request.session['custom_user_id'])
        except Exception:
            pass
    return {'cart_count': count}