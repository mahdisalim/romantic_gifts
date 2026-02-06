from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import (
    PaymentGateway, Payment, PaymentRefund, Wallet,
    WalletTransaction, PaymentMethod
)


class PaymentRefundInline(admin.TabularInline):
    model = PaymentRefund
    extra = 0
    readonly_fields = ['refund_id', 'amount', 'currency', 'status', 'created_at']
    fields = ['refund_id', 'amount', 'currency', 'status', 'reason', 'admin_notes', 'created_at']


@admin.register(PaymentGateway)
class PaymentGatewayAdmin(TranslatableAdmin):
    list_display = ['name', 'gateway_code', 'is_active', 'is_sandbox', 'order']
    list_filter = ['is_active', 'is_sandbox']
    search_fields = ['translations__name', 'gateway_code']
    ordering = ['order', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'gateway_code', 'is_active', 'is_sandbox', 'order')
        }),
        ('Configuration', {
            'fields': ('merchant_id', 'api_key', 'secret_key')
        }),
        ('Features', {
            'fields': ('supports_refund', 'supports_partial_refund')
        }),
        ('Fees', {
            'fields': ('fixed_fee', 'percentage_fee')
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ['payment_id', 'user', 'order', 'gateway', 'amount', 'status', 'created_at']
    list_filter = ['status', 'payment_type', 'gateway', 'created_at']
    search_fields = ['payment_id', 'user__username', 'user__email', 'order__order_number']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {
            'fields': ('payment_id', 'user', 'order', 'gateway', 'payment_type', 'status')
        }),
        ('Amounts', {
            'fields': ('amount', 'currency', 'gateway_fee')
        }),
        ('Gateway References', {
            'fields': ('gateway_transaction_id', 'gateway_reference')
        }),
        ('URLs', {
            'fields': ('callback_url', 'return_url')
        }),
        ('Metadata', {
            'fields': ('metadata',)
        }),
    )
    
    inlines = [PaymentRefundInline]
    
    readonly_fields = ['payment_id', 'created_at', 'updated_at']


@admin.register(PaymentRefund)
class PaymentRefundAdmin(admin.ModelAdmin):
    list_display = ['refund_id', 'payment', 'amount', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['refund_id', 'payment__payment_id', 'payment__user__username']
    ordering = ['-created_at']
    
    readonly_fields = ['refund_id', 'payment', 'created_at']


class WalletTransactionInline(admin.TabularInline):
    model = WalletTransaction
    extra = 0
    readonly_fields = ['transaction_id', 'transaction_type', 'amount', 'balance_before', 
                      'balance_after', 'reference_type', 'reference_id', 'created_at']
    fields = ['transaction_id', 'transaction_type', 'status', 'amount', 'balance_before',
              'balance_after', 'reference_type', 'reference_id', 'description', 'created_at']


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ['user', 'balance', 'currency', 'is_active']
    list_filter = ['is_active', 'currency']
    search_fields = ['user__username', 'user__email']
    ordering = ['-created_at']
    
    inlines = [WalletTransactionInline]


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_id', 'wallet', 'transaction_type', 'amount', 'status', 'created_at']
    list_filter = ['transaction_type', 'status', 'reference_type', 'created_at']
    search_fields = ['transaction_id', 'wallet__user__username', 'reference_id']
    ordering = ['-created_at']
    
    readonly_fields = ['transaction_id', 'wallet', 'created_at']


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['user', 'method_type', 'display_info', 'is_default', 'is_active', 'created_at']
    list_filter = ['method_type', 'is_default', 'is_active', 'created_at']
    search_fields = ['user__username', 'user__email', 'card_last_four', 'bank_name']
    ordering = ['-is_default', '-created_at']
    
    def display_info(self, obj):
        if obj.method_type in ['credit_card', 'debit_card']:
            return f"{obj.get_method_type_display()} ****{obj.card_last_four}"
        elif obj.method_type == 'bank_transfer':
            return f"{obj.bank_name} - {obj.account_number}"
        return obj.get_method_type_display()
    display_info.short_description = 'Payment Info'
    
    readonly_fields = ['created_at', 'updated_at']
