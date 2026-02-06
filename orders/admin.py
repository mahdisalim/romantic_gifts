from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import Order, OrderItem, Address, OrderAddress, OrderStatusHistory, OrderReview


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'variant', 'product_name', 'product_sku', 'variant_name',
                      'unit_price', 'quantity', 'total_price']
    fields = ['product', 'variant', 'product_name', 'product_sku', 'variant_name',
              'unit_price', 'quantity', 'total_price', 'gift_wrap', 'gift_wrap_price',
              'message_card', 'message_card_text']


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ['from_status', 'to_status', 'notes', 'user', 'created_at']
    fields = ['from_status', 'to_status', 'notes', 'user', 'created_at']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'user', 'status', 'payment_status', 'total_amount', 'created_at']
    list_filter = ['status', 'payment_status', 'occasion', 'created_at']
    search_fields = ['order_number', 'user__username', 'user__email', 'guest_email']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {
            'fields': ('order_number', 'user', 'guest_email', 'guest_phone')
        }),
        ('Status', {
            'fields': ('status', 'payment_status')
        }),
        ('Pricing', {
            'fields': ('subtotal', 'tax_amount', 'shipping_amount', 'discount_amount', 'total_amount', 'currency')
        }),
        ('Gift Context', {
            'fields': ('occasion', 'gift_message', 'is_anonymous_surprise')
        }),
        ('Delivery', {
            'fields': ('delivery_date', 'delivery_time_slot', 'tracking_number', 'tracking_url')
        }),
        ('Notes', {
            'fields': ('customer_notes', 'admin_notes')
        }),
    )
    
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    
    actions = ['mark_as_confirmed', 'mark_as_processing', 'mark_as_shipped', 'mark_as_delivered']
    
    def mark_as_confirmed(self, request, queryset):
        queryset.update(status='confirmed')
    mark_as_confirmed.short_description = "Mark as confirmed"
    
    def mark_as_processing(self, request, queryset):
        queryset.update(status='processing')
    mark_as_processing.short_description = "Mark as processing"
    
    def mark_as_shipped(self, request, queryset):
        queryset.update(status='shipped')
    mark_as_shipped.short_description = "Mark as shipped"
    
    def mark_as_delivered(self, request, queryset):
        queryset.update(status='delivered')
    mark_as_delivered.short_description = "Mark as delivered"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ['order', 'product_name', 'variant_name', 'quantity', 'unit_price', 'total_price']
    list_filter = ['gift_wrap', 'message_card', 'order__status']
    search_fields = ['order__order_number', 'product_name', 'variant_name', 'product_sku']
    ordering = ['-order__created_at']
    
    readonly_fields = ['order', 'product', 'variant', 'product_name', 'product_sku',
                      'variant_name', 'unit_price', 'quantity', 'total_price']


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'recipient_name', 'city', 'is_default', 'address_type']
    list_filter = ['address_type', 'is_default', 'province', 'city']
    search_fields = ['user__username', 'user__email', 'recipient_name', 'phone']
    ordering = ['-is_default', '-created_at']


@admin.register(OrderAddress)
class OrderAddressAdmin(admin.ModelAdmin):
    list_display = ['order', 'address_type', 'recipient_name', 'city']
    list_filter = ['address_type', 'province', 'city']
    search_fields = ['order__order_number', 'recipient_name', 'phone', 'email']
    ordering = ['-created_at']
    
    readonly_fields = ['order', 'address_type', 'recipient_name', 'phone', 'email',
                      'province', 'city', 'address_line_1', 'address_line_2', 'postal_code']


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['order', 'from_status', 'to_status', 'user', 'created_at']
    list_filter = ['from_status', 'to_status', 'created_at']
    search_fields = ['order__order_number', 'user__username', 'notes']
    ordering = ['-created_at']
    
    readonly_fields = ['order', 'from_status', 'to_status', 'notes', 'user', 'created_at']


@admin.register(OrderReview)
class OrderReviewAdmin(admin.ModelAdmin):
    list_display = ['order', 'user', 'overall_rating', 'product_quality_rating', 'delivery_rating', 'is_approved']
    list_filter = ['overall_rating', 'product_quality_rating', 'delivery_rating', 'packaging_rating', 'is_approved']
    search_fields = ['order__order_number', 'user__username', 'title', 'content']
    ordering = ['-created_at']
    
    actions = ['approve_reviews', 'disapprove_reviews']
    
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = "Approve selected reviews"
    
    def disapprove_reviews(self, request, queryset):
        queryset.update(is_approved=False)
    disapprove_reviews.short_description = "Disapprove selected reviews"
