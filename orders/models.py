import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import TimeStampedModel
from decimal import Decimal

User = get_user_model()


class Order(TimeStampedModel):
    ORDER_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('confirmed', _('Confirmed')),
        ('processing', _('Processing')),
        ('shipped', _('Shipped')),
        ('out_for_delivery', _('Out for Delivery')),
        ('delivered', _('Delivered')),
        ('cancelled', _('Cancelled')),
        ('refunded', _('Refunded')),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', _('Pending')),
        ('processing', _('Processing')),
        ('completed', _('Completed')),
        ('failed', _('Failed')),
        ('refunded', _('Refunded')),
        ('partially_refunded', _('Partially Refunded')),
    ]
    
    # Order identification
    order_number = models.CharField(max_length=50, unique=True, verbose_name=_('Order Number'))
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('User'))
    
    # Guest checkout
    guest_email = models.EmailField(blank=True, verbose_name=_('Guest Email'))
    guest_phone = models.CharField(max_length=20, blank=True, verbose_name=_('Guest Phone'))
    
    # Order status
    status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default='pending', verbose_name=_('Status'))
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending', verbose_name=_('Payment Status'))
    
    # Pricing
    subtotal = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Subtotal'))
    tax_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name=_('Tax Amount'))
    shipping_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name=_('Shipping Amount'))
    discount_amount = models.DecimalField(max_digits=10, decimal_places=0, default=0, verbose_name=_('Discount Amount'))
    total_amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Total Amount'))
    
    # Currency
    currency = models.CharField(max_length=3, default='IRR', verbose_name=_('Currency'))
    
    # Occasion and gift context
    occasion = models.ForeignKey('occasions.Occasion', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Occasion'))
    gift_message = models.TextField(blank=True, verbose_name=_('Gift Message'))
    is_anonymous_surprise = models.BooleanField(default=False, verbose_name=_('Is Anonymous Surprise'))
    
    # Delivery information
    delivery_date = models.DateField(null=True, blank=True, verbose_name=_('Delivery Date'))
    delivery_time_slot = models.CharField(max_length=50, blank=True, verbose_name=_('Delivery Time Slot'))
    
    # Tracking
    tracking_number = models.CharField(max_length=100, blank=True, verbose_name=_('Tracking Number'))
    tracking_url = models.URLField(blank=True, verbose_name=_('Tracking URL'))
    
    # Notes
    customer_notes = models.TextField(blank=True, verbose_name=_('Customer Notes'))
    admin_notes = models.TextField(blank=True, verbose_name=_('Admin Notes'))
    
    class Meta:
        verbose_name = _('Order')
        verbose_name_plural = _('Orders')
        ordering = ['-created_at']

    def __str__(self):
        return f"Order {self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)

    def generate_order_number(self):
        import datetime
        today = datetime.date.today()
        timestamp = datetime.datetime.now().strftime("%H%M%S")
        random_suffix = str(uuid.uuid4())[:8].upper()
        return f"RG{today.strftime('%y%m%d')}{timestamp}{random_suffix}"

    def get_total_display(self):
        return f"{self.total_amount:,.0f} تومان"

    def is_paid(self):
        return self.payment_status == 'completed'

    def can_be_cancelled(self):
        return self.status in ['pending', 'confirmed']


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name=_('Order'))
    product = models.ForeignKey('products.Product', on_delete=models.PROTECT, verbose_name=_('Product'))
    variant = models.ForeignKey('products.ProductVariant', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Variant'))
    
    # Product snapshot (to handle product changes)
    product_name = models.CharField(max_length=200, verbose_name=_('Product Name'))
    product_sku = models.CharField(max_length=50, verbose_name=_('Product SKU'))
    variant_name = models.CharField(max_length=100, blank=True, verbose_name=_('Variant Name'))
    
    # Pricing snapshot
    unit_price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name=_('Unit Price'))
    quantity = models.PositiveIntegerField(verbose_name=_('Quantity'))
    total_price = models.DecimalField(max_digits=12, decimal_places=0, verbose_name=_('Total Price'))
    
    # Gift options
    gift_wrap = models.BooleanField(default=False, verbose_name=_('Gift Wrap'))
    gift_wrap_price = models.DecimalField(max_digits=8, decimal_places=0, default=0, verbose_name=_('Gift Wrap Price'))
    message_card = models.BooleanField(default=False, verbose_name=_('Message Card'))
    message_card_text = models.TextField(blank=True, verbose_name=_('Message Card Text'))
    
    class Meta:
        verbose_name = _('Order Item')
        verbose_name_plural = _('Order Items')
        ordering = ['id']

    def __str__(self):
        product_name = self.variant_name if self.variant else self.product_name
        return f"{self.order.order_number} - {product_name} x{self.quantity}"


class Address(TimeStampedModel):
    ADDRESS_TYPE_CHOICES = [
        ('billing', _('Billing')),
        ('shipping', _('Shipping')),
        ('both', _('Both')),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    address_type = models.CharField(max_length=10, choices=ADDRESS_TYPE_CHOICES, default='both', verbose_name=_('Address Type'))
    is_default = models.BooleanField(default=False, verbose_name=_('Is Default'))
    
    # Address fields
    first_name = models.CharField(max_length=100, verbose_name=_('First Name'))
    last_name = models.CharField(max_length=100, verbose_name=_('Last Name'))
    company = models.CharField(max_length=100, blank=True, verbose_name=_('Company'))
    phone = models.CharField(max_length=20, verbose_name=_('Phone'))
    email = models.EmailField(blank=True, verbose_name=_('Email'))
    
    # Iranian address format
    province = models.CharField(max_length=100, verbose_name=_('Province'))
    city = models.CharField(max_length=100, verbose_name=_('City'))
    address_line_1 = models.CharField(max_length=200, verbose_name=_('Address Line 1'))
    address_line_2 = models.CharField(max_length=200, blank=True, verbose_name=_('Address Line 2'))
    postal_code = models.CharField(max_length=10, verbose_name=_('Postal Code'))
    
    # Coordinates (optional)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name=_('Latitude'))
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name=_('Longitude'))
    
    class Meta:
        verbose_name = _('Address')
        verbose_name_plural = _('Addresses')
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.city}"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    def get_full_address(self):
        address = f"{self.address_line_1}"
        if self.address_line_2:
            address += f", {self.address_line_2}"
        address += f", {self.city}, {self.province}"
        address += f", {self.postal_code}"
        return address


class OrderAddress(TimeStampedModel):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, verbose_name=_('Order'))
    address_type = models.CharField(max_length=10, choices=Address.ADDRESS_TYPE_CHOICES, verbose_name=_('Address Type'))
    
    # Address fields (snapshot at time of order)
    first_name = models.CharField(max_length=100, verbose_name=_('First Name'))
    last_name = models.CharField(max_length=100, verbose_name=_('Last Name'))
    company = models.CharField(max_length=100, blank=True, verbose_name=_('Company'))
    phone = models.CharField(max_length=20, verbose_name=_('Phone'))
    email = models.EmailField(blank=True, verbose_name=_('Email'))
    
    province = models.CharField(max_length=100, verbose_name=_('Province'))
    city = models.CharField(max_length=100, verbose_name=_('City'))
    address_line_1 = models.CharField(max_length=200, verbose_name=_('Address Line 1'))
    address_line_2 = models.CharField(max_length=200, blank=True, verbose_name=_('Address Line 2'))
    postal_code = models.CharField(max_length=10, verbose_name=_('Postal Code'))
    
    class Meta:
        verbose_name = _('Order Address')
        verbose_name_plural = _('Order Addresses')

    def __str__(self):
        return f"{self.order.order_number} - {self.get_address_type_display()}"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"


class OrderStatusHistory(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='status_history', verbose_name=_('Order'))
    from_status = models.CharField(max_length=20, blank=True, verbose_name=_('From Status'))
    to_status = models.CharField(max_length=20, verbose_name=_('To Status'))
    notes = models.TextField(blank=True, verbose_name=_('Notes'))
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('User'))
    
    class Meta:
        verbose_name = _('Order Status History')
        verbose_name_plural = _('Order Status Histories')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order.order_number}: {self.from_status} → {self.to_status}"


class OrderReview(TimeStampedModel):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, verbose_name=_('Order'))
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    
    # Ratings
    overall_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Overall Rating')
    )
    product_quality_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Product Quality Rating')
    )
    delivery_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Delivery Rating')
    )
    packaging_rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Packaging Rating')
    )
    
    # Review content
    title = models.CharField(max_length=200, verbose_name=_('Title'))
    content = models.TextField(verbose_name=_('Content'))
    
    # Recommendations
    would_recommend = models.BooleanField(default=True, verbose_name=_('Would Recommend'))
    
    is_approved = models.BooleanField(default=False, verbose_name=_('Is Approved'))
    
    class Meta:
        verbose_name = _('Order Review')
        verbose_name_plural = _('Order Reviews')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.order.order_number} - {self.overall_rating}/5"
