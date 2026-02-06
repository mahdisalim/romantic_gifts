from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from .models import Payment, PaymentGateway
from orders.models import Order


def process_payment(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    
    if order.is_paid():
        messages.error(request, 'این سفارش قبلاً پرداخت شده است.')
        return redirect('orders:detail', order_number=order_number)
    
    # Get active payment gateways
    gateways = PaymentGateway.objects.filter(is_active=True)
    
    if request.method == 'POST':
        gateway_code = request.POST.get('gateway')
        gateway = get_object_or_404(PaymentGateway, gateway_code=gateway_code, is_active=True)
        
        # Create payment record
        payment = Payment.objects.create(
            user=request.user if request.user.is_authenticated else None,
            order=order,
            gateway=gateway,
            payment_type='order',
            amount=order.total_amount,
            currency=order.currency,
            return_url=request.build_absolute_uri(f'/orders/success/{order_number}/'),
            callback_url=request.build_absolute_uri(f'/payments/callback/{gateway_code}/'),
        )
        
        # Redirect to gateway (simplified - in real implementation, redirect to gateway URL)
        return redirect('payments:verify', payment_id=payment.payment_id)
    
    return render(request, 'payments/process.html', {
        'order': order,
        'gateways': gateways,
    })


def verify_payment(request, payment_id):
    payment = get_object_or_404(Payment, payment_id=payment_id)
    
    if payment.is_successful():
        messages.success(request, 'پرداخت با موفقیت انجام شد.')
        return redirect('orders:detail', order_number=payment.order.order_number)
    
    # In real implementation, verify with gateway
    # For now, simulate successful payment
    payment.status = 'completed'
    payment.gateway_transaction_id = f'DEMO_{payment.payment_id}'
    payment.save()
    
    # Update order status
    payment.order.payment_status = 'completed'
    payment.order.status = 'confirmed'
    payment.order.save()
    
    messages.success(request, 'پرداخت با موفقیت انجام شد.')
    return redirect('orders:success', order_number=payment.order.order_number)


@csrf_exempt
def payment_callback(request, gateway_code):
    """Handle payment gateway callbacks"""
    if request.method == 'POST':
        # Parse gateway response and verify payment
        # This is a simplified implementation
        payment_id = request.POST.get('payment_id')
        status = request.POST.get('status')
        
        try:
            payment = Payment.objects.get(payment_id=payment_id)
            
            if status == 'success':
                payment.status = 'completed'
                payment.gateway_transaction_id = request.POST.get('transaction_id')
                payment.save()
                
                # Update order
                payment.order.payment_status = 'completed'
                payment.order.status = 'confirmed'
                payment.order.save()
                
                return HttpResponse('OK')
            else:
                payment.status = 'failed'
                payment.save()
                return HttpResponse('FAILED')
                
        except Payment.DoesNotExist:
            return HttpResponse('NOT_FOUND')
    
    return HttpResponse('METHOD_NOT_ALLOWED')


def refund_payment(request, payment_id):
    payment = get_object_or_404(Payment, payment_id=payment_id)
    
    if not payment.can_be_refunded():
        messages.error(request, 'این پرداخت قابل بازگشت نیست.')
        return redirect('orders:detail', order_number=payment.order.order_number)
    
    if request.method == 'POST':
        amount = request.POST.get('amount', payment.amount)
        reason = request.POST.get('reason', '')
        
        # Create refund record
        refund = payment.refunds.create(
            user=request.user if request.user.is_authenticated else None,
            amount=amount,
            currency=payment.currency,
            reason=reason,
        )
        
        # In real implementation, process refund with gateway
        refund.status = 'completed'
        refund.gateway_refund_id = f'REFUND_DEMO_{refund.refund_id}'
        refund.save()
        
        # Update payment status
        if float(amount) >= float(payment.amount):
            payment.status = 'refunded'
        else:
            payment.status = 'partially_refunded'
        payment.save()
        
        messages.success(request, 'بازگشت وجه با موفقیت انجام شد.')
        return redirect('orders:detail', order_number=payment.order.order_number)
    
    return render(request, 'payments/refund.html', {'payment': payment})
