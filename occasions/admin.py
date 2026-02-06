from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import Occasion, OccasionCategory, GiftSuggestion, OccasionInspiration


class OccasionCategoryInline(TranslatableAdmin, admin.TabularInline):
    model = OccasionCategory
    extra = 1
    fields = ['name', 'slug', 'description', 'icon', 'image', 'order', 'is_active']


class GiftSuggestionInline(TranslatableAdmin, admin.TabularInline):
    model = GiftSuggestion
    extra = 1
    fields = ['title', 'description', 'reason', 'budget_min', 'budget_max', 'is_active', 'order']


class OccasionInspirationInline(TranslatableAdmin, admin.TabularInline):
    model = OccasionInspiration
    extra = 1
    fields = ['title', 'content', 'quote', 'image', 'author', 'is_featured', 'order']


@admin.register(Occasion)
class OccasionAdmin(TranslatableAdmin):
    list_display = ['name', 'is_active', 'is_featured', 'order', 'start_date', 'end_date']
    list_filter = ['is_active', 'is_featured', 'start_date', 'end_date']
    search_fields = ['translations__name', 'translations__description']
    ordering = ['order', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description', 'emotional_headline', 'emotional_subtext', 'call_to_action')
        }),
        ('Visual Design', {
            'fields': ('primary_color', 'secondary_color', 'accent_color', 'text_color',
                      'banner_image', 'mobile_banner_image', 'background_pattern')
        }),
        ('Settings', {
            'fields': ('is_active', 'is_featured', 'order', 'start_date', 'end_date', 'theme')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [OccasionCategoryInline, GiftSuggestionInline, OccasionInspirationInline]


@admin.register(OccasionCategory)
class OccasionCategoryAdmin(TranslatableAdmin):
    list_display = ['name', 'occasion', 'order', 'is_active']
    list_filter = ['occasion', 'is_active']
    search_fields = ['translations__name', 'occasion__translations__name']
    ordering = ['occasion', 'order', 'name']


@admin.register(GiftSuggestion)
class GiftSuggestionAdmin(TranslatableAdmin):
    list_display = ['title', 'occasion', 'budget_min', 'budget_max', 'is_active', 'order']
    list_filter = ['occasion', 'is_active', 'budget_min', 'budget_max']
    search_fields = ['translations__title', 'translations__description']
    ordering = ['occasion', 'order', '-created_at']
    
    filter_horizontal = ['suggested_products']


@admin.register(OccasionInspiration)
class OccasionInspirationAdmin(TranslatableAdmin):
    list_display = ['title', 'occasion', 'author', 'is_featured', 'order']
    list_filter = ['occasion', 'is_featured']
    search_fields = ['translations__title', 'translations__content', 'author']
    ordering = ['occasion', 'order', '-created_at']
