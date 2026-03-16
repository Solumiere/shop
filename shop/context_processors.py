def cart_count(request):
    count = 0
    notif_count = 0
    if request.session.get('custom_user_id'):
        try:
            from .db import basket_count, get_unread_count
            uid = request.session['custom_user_id']
            count = basket_count(uid)
            notif_count = get_unread_count(uid)
        except Exception:
            pass
    return {'cart_count': count, 'notif_count': notif_count}