from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from core.models import TimeStampedModel
from decimal import Decimal
import uuid


class Cart(TimeStampedModel):
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, null=True, blank=True, verbose_name=_('User'))
    session_key = models.CharField(max_length=40, blank=True, verbose_name=_('Session Key'))
    
    # Cart metadata
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created At'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Updated At'))
    expires_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Expires At'))
    
    # Occasion and gift context
    occasion = models.ForeignKey('occasions.Occasion', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Occasion'))
    gift_message = models.TextField(blank=True, verbose_name=_('Gift Message'))
    is_anonymous_surprise = models.BooleanField(default=False, verbose_name=_('Is Anonymous Surprise'))
    
    class Meta:
        verbose_name = _('Cart')
        verbose_name_plural = _('Carts')
        ordering = ['-updated_at']

    def __str__(self):
        identifier = self.user.username if self.user else self.session_key[:8]
        return f"Cart {identifier}"

    def get_total_price(self):
        return sum(item.get_total_price() for item in self.items.all())

    def get_total_items(self):
        return sum(item.quantity for item in self.items.all())

    def is_empty(self):
        return self.items.count() == 0


class CartItem(TimeStampedModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items', verbose_name=_('Cart'))
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, verbose_name=_('Product'))
    variant = models.ForeignKey('products.ProductVariant', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Variant'))
    quantity = models.PositiveIntegerField(default=1, verbose_name=_('Quantity'))
    
    # Price snapshot (to handle price changes)
    unit_price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name=_('Unit Price'))
    
    # Gift options
    gift_wrap = models.BooleanField(default=False, verbose_name=_('Gift Wrap'))
    gift_wrap_price = models.DecimalField(max_digits=8, decimal_places=0, default=0, verbose_name=_('Gift Wrap Price'))
    message_card = models.BooleanField(default=False, verbose_name=_('Message Card'))
    message_card_text = models.TextField(blank=True, verbose_name=_('Message Card Text'))
    
    # Delivery preferences
    delivery_date = models.DateField(null=True, blank=True, verbose_name=_('Delivery Date'))
    delivery_time_slot = models.CharField(max_length=50, blank=True, verbose_name=_('Delivery Time Slot'))
    
    added_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Added At')
    
    class Meta:
        verbose_name = _('Cart Item')
        verbose_name_plural = _('Cart Items')
        ordering = ['-added_at']
        unique_together = ['cart', 'product', 'variant']

    def __str__(self):
        product_name = self.variant.name if self.variant else self.product.name
        return f"{self.cart} - {product_name} x{self.quantity}"

    def get_total_price(self):
        subtotal = self.unit_price * self.quantity
        gift_wrap_total = self.gift_wrap_price * self.quantity if self.gift_wrap else 0
        return subtotal + gift_wrap_total

    def get_unit_price_display(self):
        return f"{self.unit_price:,.0f} تومان"

    def get_total_price_display(self):
        return f"{self.get_total_price():,.0f} تومان"


class SavedForLater(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, verbose_name=_('Product'))
    variant = models.ForeignKey('products.ProductVariant', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Variant'))
    
    # Context information
    occasion = models.ForeignKey('occasions.Occasion', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Occasion'))
    notes = models.TextField(blank=True, verbose_name=_('Notes'))
    
    class Meta:
        verbose_name = _('Saved for Later')
        verbose_name_plural = _('Saved for Later')
        unique_together = ['user', 'product', 'variant']

    def __str__(self):
        product_name = self.variant.name if self.variant else self.product.name
        return f"{self.user.username} - {product_name}"


class CartAbandonment(TimeStampedModel):
    cart = models.OneToOneField(Cart, on_delete=models.CASCADE, verbose_name=_('Cart'))
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('User'))
    email = models.EmailField(blank=True, verbose_name=_('Email'))
    
    # Recovery tracking
    recovery_email_sent = models.BooleanField(default=False, verbose_name=_('Recovery Email Sent'))
    recovery_email_sent_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Recovery Email Sent At'))
    recovered = models.BooleanField(default=False, verbose_name=_('Recovered'))
    recovered_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Recovered At'))
    
    # Cart snapshot
    items_snapshot = models.JSONField(default=dict, verbose_name=_('Items Snapshot'))
    total_value = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name=_('Total Value'))
    
    class Meta:
        verbose_name = _('Cart Abandonment')
        verbose_name_plural = _('Cart Abandonments')
        ordering = ['-created_at']

    def __str__(self):
        identifier = self.user.username if self.user else self.email
        return f"Abandoned Cart {identifier}"


class Wishlist(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    name = models.CharField(max_length=100, default=_('My Wishlist'), verbose_name=_('Name'))
    is_public = models.BooleanField(default=False, verbose_name=_('Is Public'))
    is_default = models.BooleanField(default=False, verbose_name=_('Is Default'))
    
    # Occasion-specific wishlist
    occasion = models.ForeignKey('occasions.Occasion', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Occasion'))
    
    class Meta:
        verbose_name = _('Wishlist')
        verbose_name_plural = _('Wishlists')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.name}"


class WishlistItem(TimeStampedModel):
    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE, related_name='items', verbose_name=_('Wishlist'))
    product = models.ForeignKey('products.Product', on_delete=models.CASCADE, verbose_name=_('Product'))
    variant = models.ForeignKey('products.ProductVariant', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Variant'))
    
    # Priority and notes
    priority = models.CharField(
        max_length=20,
        choices=[
            ('low', _('Low')),
            ('medium', _('Medium')),
            ('high', _('High')),
        ],
        default='medium',
        verbose_name=_('Priority')
    )
    notes = models.TextField(blank=True, verbose_name=_('Notes'))
    
    added_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Added At')
    
    class Meta:
        verbose_name = _('Wishlist Item')
        verbose_name_plural = _('Wishlist Items')
        ordering = ['-added_at']
        unique_together = ['wishlist', 'product', 'variant']

    def __str__(self):
        product_name = self.variant.name if self.variant else self.product.name
        return f"{self.wishlist.name} - {product_name}"
