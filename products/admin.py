from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import Product, Category, ProductImage, ProductVariant, ProductReview, ProductQuestion


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ['image', 'alt_text', 'order', 'is_main']


class ProductVariantInline(TranslatableAdmin, admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ['name', 'sku', 'price', 'stock_quantity', 'image', 'is_active',
              'option1_name', 'option1_value', 'option2_name', 'option2_value',
              'option3_name', 'option3_value']


class ProductReviewInline(admin.TabularInline):
    model = ProductReview
    extra = 0
    readonly_fields = ['user', 'rating', 'title', 'content', 'created_at']
    fields = ['user', 'rating', 'title', 'content', 'is_verified_purchase', 'is_approved']


class ProductQuestionInline(TranslatableAdmin, admin.TabularInline):
    model = ProductQuestion
    extra = 0
    readonly_fields = ['user', 'question', 'created_at']
    fields = ['question', 'answer', 'user', 'is_approved']


@admin.register(Category)
class CategoryAdmin(TranslatableAdmin):
    list_display = ['name', 'parent', 'color', 'is_active', 'order']
    list_filter = ['is_active', 'parent']
    search_fields = ['translations__name', 'translations__description']
    ordering = ['order', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description', 'parent', 'icon', 'image', 'color', 'is_active', 'order')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Product)
class ProductAdmin(TranslatableAdmin):
    list_display = ['name', 'sku', 'price', 'stock_quantity', 'is_active', 'is_featured', 'created_at']
    list_filter = ['is_active', 'is_featured', 'is_digital', 'requires_shipping', 'created_at']
    search_fields = ['translations__name', 'translations__description', 'sku', 'vendor']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description', 'short_description', 'emotional_tagline', 'romantic_message')
        }),
        ('Basic Information', {
            'fields': ('sku', 'barcode', 'vendor', 'vendor_sku')
        }),
        ('Pricing', {
            'fields': ('price', 'compare_price', 'cost')
        }),
        ('Inventory', {
            'fields': ('stock_quantity', 'track_inventory', 'allow_backorder')
        }),
        ('Physical Attributes', {
            'fields': ('weight', 'dimensions_length', 'dimensions_width', 'dimensions_height')
        }),
        ('Settings', {
            'fields': ('is_active', 'is_featured', 'is_digital', 'requires_shipping')
        }),
        ('Gift Options', {
            'fields': ('is_gift_wrappable', 'gift_wrap_price', 'allows_message_card')
        }),
        ('Categories & Occasions', {
            'fields': ('categories', 'occasions')
        }),
        ('Targeting', {
            'fields': ('relationship_types', 'personality_styles', 'age_groups')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )
    
    filter_horizontal = ['categories', 'occasions']
    inlines = [ProductImageInline, ProductVariantInline, ProductReviewInline, ProductQuestionInline]


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ['product', 'alt_text', 'order', 'is_main']
    list_filter = ['is_main', 'product']
    search_fields = ['product__translations__name', 'alt_text']
    ordering = ['product', 'order']


@admin.register(ProductVariant)
class ProductVariantAdmin(TranslatableAdmin):
    list_display = ['name', 'product', 'sku', 'price', 'stock_quantity', 'is_active']
    list_filter = ['is_active', 'product']
    search_fields = ['translations__name', 'product__translations__name', 'sku']
    ordering = ['product', 'name']


@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):
    list_display = ['product', 'user', 'rating', 'is_verified_purchase', 'is_approved', 'created_at']
    list_filter = ['rating', 'is_verified_purchase', 'is_approved', 'created_at']
    search_fields = ['product__translations__name', 'user__username', 'title', 'content']
    ordering = ['-created_at']
    
    actions = ['approve_reviews', 'disapprove_reviews']
    
    def approve_reviews(self, request, queryset):
        queryset.update(is_approved=True)
    approve_reviews.short_description = "Approve selected reviews"
    
    def disapprove_reviews(self, request, queryset):
        queryset.update(is_approved=False)
    disapprove_reviews.short_description = "Disapprove selected reviews"


@admin.register(ProductQuestion)
class ProductQuestionAdmin(TranslatableAdmin):
    list_display = ['product', 'user', 'question_preview', 'is_approved', 'created_at']
    list_filter = ['is_approved', 'created_at']
    search_fields = ['product__translations__name', 'user__username', 'translations__question']
    ordering = ['-created_at']
    
    def question_preview(self, obj):
        return obj.question[:50] + '...' if len(obj.question) > 50 else obj.question
    question_preview.short_description = 'Question'
    
    actions = ['approve_questions', 'disapprove_questions']
    
    def approve_questions(self, request, queryset):
        queryset.update(is_approved=True)
    approve_questions.short_description = "Approve selected questions"
    
    def disapprove_questions(self, request, queryset):
        queryset.update(is_approved=False)
    disapprove_questions.short_description = "Disapprove selected questions"
