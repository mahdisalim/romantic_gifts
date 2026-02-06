from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.urls import reverse
from django.core.validators import MinValueValidator, MaxValueValidator
from core.models import TimeStampedModel
from decimal import Decimal


class Category(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
        slug=models.SlugField(max_length=100, unique=True, verbose_name=_('Slug')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
    )
    
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', verbose_name=_('Parent Category'))
    image = models.ImageField(upload_to='categories/', blank=True, verbose_name=_('Image'))
    icon = models.CharField(max_length=50, blank=True, verbose_name=_('Icon Class'))
    color = models.CharField(max_length=7, default='#E91E63', verbose_name=_('Color'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    class Meta:
        verbose_name = _('Category')
        verbose_name_plural = _('Categories')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('products:category_detail', kwargs={'slug': self.slug})


class Product(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=200, verbose_name=_('Name')),
        slug=models.SlugField(max_length=200, unique=True, verbose_name=_('Slug')),
        description=models.TextField(verbose_name=_('Description')),
        short_description=models.CharField(max_length=300, blank=True, verbose_name=_('Short Description')),
        emotional_tagline=models.CharField(max_length=200, blank=True, verbose_name=_('Emotional Tagline')),
        romantic_message=models.TextField(blank=True, verbose_name=_('Romantic Message')),
    )
    
    # Basic information
    sku = models.CharField(max_length=50, unique=True, verbose_name=_('SKU'))
    barcode = models.CharField(max_length=50, blank=True, verbose_name=_('Barcode'))
    
    # Pricing
    price = models.DecimalField(max_digits=10, decimal_places=0, verbose_name=_('Price'))
    compare_price = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Compare Price'))
    cost = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Cost'))
    
    # Inventory
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name=_('Stock Quantity'))
    track_inventory = models.BooleanField(default=True, verbose_name=_('Track Inventory'))
    allow_backorder = models.BooleanField(default=False, verbose_name=_('Allow Backorder'))
    
    # Physical attributes
    weight = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name=_('Weight (kg)'))
    dimensions_length = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name=_('Length (cm)'))
    dimensions_width = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name=_('Width (cm)'))
    dimensions_height = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True, verbose_name=_('Height (cm)'))
    
    # Product settings
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    is_featured = models.BooleanField(default=False, verbose_name=_('Is Featured'))
    is_digital = models.BooleanField(default=False, verbose_name=_('Is Digital'))
    requires_shipping = models.BooleanField(default=True, verbose_name=_('Requires Shipping'))
    
    # Gift-specific attributes
    is_gift_wrappable = models.BooleanField(default=True, verbose_name=_('Is Gift Wrappable'))
    gift_wrap_price = models.DecimalField(max_digits=8, decimal_places=0, default=0, verbose_name=_('Gift Wrap Price'))
    allows_message_card = models.BooleanField(default=True, verbose_name=_('Allows Message Card'))
    
    # Occasions and relationships
    occasions = models.ManyToManyField('occasions.Occasion', blank=True, verbose_name=_('Occasions'))
    relationship_types = models.JSONField(default=list, blank=True, verbose_name=_('Relationship Types'))
    personality_styles = models.JSONField(default=list, blank=True, verbose_name=_('Personality Styles'))
    age_groups = models.JSONField(default=list, blank=True, verbose_name=_('Age Groups'))
    
    # Categories
    categories = models.ManyToManyField(Category, blank=True, verbose_name=_('Categories'))
    
    # Vendor
    vendor = models.CharField(max_length=100, blank=True, verbose_name=_('Vendor'))
    vendor_sku = models.CharField(max_length=50, blank=True, verbose_name=_('Vendor SKU'))
    
    class Meta:
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('products:detail', kwargs={'slug': self.slug})

    def is_in_stock(self):
        if not self.track_inventory:
            return True
        return self.stock_quantity > 0 or self.allow_backorder

    def get_price_display(self):
        return f"{self.price:,.0f} تومان"

    def get_discount_percentage(self):
        if self.compare_price and self.compare_price > self.price:
            return int(((self.compare_price - self.price) / self.compare_price) * 100)
        return 0


class ProductImage(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images', verbose_name=_('Product'))
    image = models.ImageField(upload_to='products/', verbose_name=_('Image'))
    alt_text = models.CharField(max_length=200, blank=True, verbose_name=_('Alt Text'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    is_main = models.BooleanField(default=False, verbose_name=_('Is Main Image'))
    
    class Meta:
        verbose_name = _('Product Image')
        verbose_name_plural = _('Product Images')
        ordering = ['order']

    def __str__(self):
        return f"{self.product.name} - Image {self.order}"

    def save(self, *args, **kwargs):
        if self.is_main:
            ProductImage.objects.filter(product=self.product, is_main=True).exclude(pk=self.pk).update(is_main=False)
        super().save(*args, **kwargs)


class ProductVariant(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
    )
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants', verbose_name=_('Product'))
    sku = models.CharField(max_length=50, unique=True, verbose_name=_('SKU'))
    price = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Price'))
    stock_quantity = models.PositiveIntegerField(default=0, verbose_name=_('Stock Quantity'))
    image = models.ImageField(upload_to='products/variants/', blank=True, verbose_name=_('Image'))
    
    # Variant options (color, size, etc.)
    option1_name = models.CharField(max_length=50, blank=True, verbose_name=_('Option 1 Name'))
    option1_value = models.CharField(max_length=50, blank=True, verbose_name=_('Option 1 Value'))
    option2_name = models.CharField(max_length=50, blank=True, verbose_name=_('Option 2 Name'))
    option2_value = models.CharField(max_length=50, blank=True, verbose_name=_('Option 2 Value'))
    option3_name = models.CharField(max_length=50, blank=True, verbose_name=_('Option 3 Name'))
    option3_value = models.CharField(max_length=50, blank=True, verbose_name=_('Option 3 Value'))
    
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    
    class Meta:
        verbose_name = _('Product Variant')
        verbose_name_plural = _('Product Variants')
        ordering = ['name']

    def __str__(self):
        return f"{self.product.name} - {self.name}"

    def get_price(self):
        return self.price if self.price is not None else self.product.price


class ProductReview(TimeStampedModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews', verbose_name=_('Product'))
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, verbose_name=_('User'))
    rating = models.IntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name=_('Rating')
    )
    title = models.CharField(max_length=200, verbose_name=_('Title'))
    content = models.TextField(verbose_name=_('Content'))
    is_verified_purchase = models.BooleanField(default=False, verbose_name=_('Is Verified Purchase'))
    is_approved = models.BooleanField(default=True, verbose_name=_('Is Approved'))
    
    class Meta:
        verbose_name = _('Product Review')
        verbose_name_plural = _('Product Reviews')
        ordering = ['-created_at']
        unique_together = ['product', 'user']

    def __str__(self):
        return f"{self.product.name} - {self.user.username} - {self.rating}/5"


class ProductQuestion(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        question=models.TextField(verbose_name=_('Question')),
        answer=models.TextField(blank=True, verbose_name=_('Answer')),
    )
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='questions', verbose_name=_('Product'))
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, verbose_name=_('User'))
    is_approved = models.BooleanField(default=False, verbose_name=_('Is Approved'))
    
    class Meta:
        verbose_name = _('Product Question')
        verbose_name_plural = _('Product Questions')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.product.name} - {self.question[:50]}..."
