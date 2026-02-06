from .models import Cart, CartItem


def cart_context(request):
    cart = None
    cart_items = []
    cart_total = 0
    cart_count = 0
    
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
            cart_items = cart.items.all()
            cart_total = cart.get_total_price()
            cart_count = cart.get_total_items()
        except Cart.DoesNotExist:
            pass
    else:
        # For guest users, use session key
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        
        try:
            cart = Cart.objects.get(session_key=session_key)
            cart_items = cart.items.all()
            cart_total = cart.get_total_price()
            cart_count = cart.get_total_items()
        except Cart.DoesNotExist:
            pass
    
    return {
        'cart': cart,
        'cart_items': cart_items,
        'cart_total': cart_total,
        'cart_count': cart_count,
    }
