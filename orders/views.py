from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Order, OrderAddress
from cart.models import Cart
from cart.views import get_or_create_cart


@login_required
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/list.html', {'orders': orders})


def checkout(request):
    cart = get_or_create_cart(request)
    
    if cart.is_empty():
        messages.error(request, 'سبد خرید شما خالی است.')
        return redirect('cart:detail')
    
    if request.method == 'POST':
        # Create order from cart
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            guest_email=request.POST.get('email', ''),
            guest_phone=request.POST.get('phone', ''),
            subtotal=cart.get_total_price(),
            total_amount=cart.get_total_price(),
            occasion=cart.occasion,
            gift_message=cart.gift_message,
            is_anonymous_surprise=cart.is_anonymous_surprise,
        )
        
        # Create order items
        for cart_item in cart.items.all():
            order.items.create(
                product=cart_item.product,
                variant=cart_item.variant,
                product_name=cart_item.product.name,
                product_sku=cart_item.product.sku,
                variant_name=cart_item.variant.name if cart_item.variant else '',
                unit_price=cart_item.unit_price,
                quantity=cart_item.quantity,
                total_price=cart_item.get_total_price(),
                gift_wrap=cart_item.gift_wrap,
                gift_wrap_price=cart_item.gift_wrap_price,
                message_card=cart_item.message_card,
                message_card_text=cart_item.message_card_text,
            )
        
        # Create shipping address
        OrderAddress.objects.create(
            order=order,
            address_type='shipping',
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            phone=request.POST.get('phone'),
            email=request.POST.get('email'),
            province=request.POST.get('province'),
            city=request.POST.get('city'),
            address_line_1=request.POST.get('address_line_1'),
            address_line_2=request.POST.get('address_line_2', ''),
            postal_code=request.POST.get('postal_code'),
        )
        
        # Clear cart
        cart.items.all().delete()
        
        messages.success(request, f'سفارش {order.order_number} با موفقیت ایجاد شد.')
        return redirect('orders:success', order_number=order.order_number)
    
    return render(request, 'orders/checkout.html', {'cart': cart})


def order_detail(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    
    # Check permissions
    if request.user.is_authenticated:
        if order.user != request.user and not request.user.is_staff:
            return redirect('core:home')
    else:
        if order.user or order.guest_email != request.GET.get('email', ''):
            return redirect('core:home')
    
    return render(request, 'orders/detail.html', {'order': order})


def order_success(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'orders/success.html', {'order': order})


def order_cancel(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    
    if order.can_be_cancelled():
        order.status = 'cancelled'
        order.save()
        messages.success(request, 'سفارش شما با موفقیت لغو شد.')
    else:
        messages.error(request, 'این سفارش قابل لغو نیست.')
    
    return redirect('orders:detail', order_number=order_number)
