from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import Cart, CartItem, SavedForLater, CartAbandonment, Wishlist, WishlistItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ['product', 'variant', 'unit_price', 'added_at']
    fields = ['product', 'variant', 'quantity', 'unit_price', 'gift_wrap', 'gift_wrap_price',
              'message_card', 'message_card_text', 'delivery_date', 'delivery_time_slot']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['identifier', 'user', 'session_key', 'total_items', 'total_price', 'updated_at']
    list_filter = ['updated_at', 'occasion', 'is_anonymous_surprise']
    search_fields = ['user__username', 'user__email', 'session_key']
    ordering = ['-updated_at']
    
    def identifier(self, obj):
        return obj.user.username if obj.user else obj.session_key[:8]
    identifier.short_description = 'User/Session'
    
    def total_items(self, obj):
        return obj.get_total_items()
    total_items.short_description = 'Total Items'
    
    def total_price(self, obj):
        return f"{obj.get_total_price():,.0f} تومان"
    total_price.short_description = 'Total Price'
    
    inlines = [CartItemInline]


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ['cart_identifier', 'product', 'variant', 'quantity', 'unit_price', 'total_price', 'added_at']
    list_filter = ['gift_wrap', 'message_card', 'added_at']
    search_fields = ['cart__user__username', 'cart__session_key', 'product__translations__name']
    ordering = ['-added_at']
    
    def cart_identifier(self, obj):
        return obj.cart.user.username if obj.cart.user else obj.cart.session_key[:8]
    cart_identifier.short_description = 'Cart'
    
    def total_price(self, obj):
        return f"{obj.get_total_price():,.0f} تومان"
    total_price.short_description = 'Total Price'


@admin.register(SavedForLater)
class SavedForLaterAdmin(admin.ModelAdmin):
    list_display = ['user', 'product', 'variant', 'occasion', 'created_at']
    list_filter = ['occasion', 'created_at']
    search_fields = ['user__username', 'user__email', 'product__translations__name']
    ordering = ['-created_at']


@admin.register(CartAbandonment)
class CartAbandonmentAdmin(admin.ModelAdmin):
    list_display = ['identifier', 'email', 'total_value', 'recovery_email_sent', 'recovered', 'created_at']
    list_filter = ['recovery_email_sent', 'recovered', 'created_at']
    search_fields = ['user__username', 'user__email', 'email']
    ordering = ['-created_at']
    
    def identifier(self, obj):
        return obj.user.username if obj.user else obj.email
    identifier.short_description = 'User'
    
    actions = ['send_recovery_emails', 'mark_as_recovered']
    
    def send_recovery_emails(self, request, queryset):
        for obj in queryset.filter(recovery_email_sent=False):
            # Here you would send the actual recovery email
            obj.recovery_email_sent = True
            obj.save()
    send_recovery_emails.short_description = "Send recovery emails"
    
    def mark_as_recovered(self, request, queryset):
        queryset.update(recovered=True)
    mark_as_recovered.short_description = "Mark as recovered"


class WishlistItemInline(admin.TabularInline):
    model = WishlistItem
    extra = 1
    fields = ['product', 'variant', 'priority', 'notes']


@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'name', 'occasion', 'is_public', 'is_default', 'created_at']
    list_filter = ['is_public', 'is_default', 'occasion', 'created_at']
    search_fields = ['user__username', 'user__email', 'name']
    ordering = ['-created_at']
    
    inlines = [WishlistItemInline]


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    list_display = ['wishlist', 'product', 'variant', 'priority', 'added_at']
    list_filter = ['priority', 'added_at']
    search_fields = ['wishlist__user__username', 'wishlist__name', 'product__translations__name']
    ordering = ['-added_at']
