from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import Banner, EmotionalCopy, Testimonial, ContactMessage, NewsletterSubscription


@admin.register(Banner)
class BannerAdmin(TranslatableAdmin):
    list_display = ['title', 'is_active', 'order', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['translations__title']
    ordering = ['order', '-created_at']
    
    fieldsets = (
        (None, {
            'fields': ('image', 'mobile_image', 'link', 'is_active', 'order', 'start_date', 'end_date')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )


@admin.register(EmotionalCopy)
class EmotionalCopyAdmin(TranslatableAdmin):
    list_display = ['page', 'section', 'headline', 'is_active']
    list_filter = ['page', 'section', 'is_active']
    search_fields = ['translations__headline', 'translations__subheadline']
    ordering = ['page', 'section']


@admin.register(Testimonial)
class TestimonialAdmin(TranslatableAdmin):
    list_display = ['author_name', 'rating', 'is_featured', 'is_active', 'created_at']
    list_filter = ['rating', 'is_featured', 'is_active', 'created_at']
    search_fields = ['translations__author_name', 'translations__content']
    ordering = ['-is_featured', '-created_at']
    
    fieldsets = (
        (None, {
            'fields': ('author_image', 'rating', 'is_featured', 'is_active')
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']
    ordering = ['-created_at']
    readonly_fields = ['name', 'email', 'phone', 'subject', 'message', 'created_at']
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "Mark as read"
    
    def mark_as_unread(self, request, queryset):
        queryset.update(is_read=False)
    mark_as_unread.short_description = "Mark as unread"


@admin.register(NewsletterSubscription)
class NewsletterSubscriptionAdmin(admin.ModelAdmin):
    list_display = ['email', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['email']
    ordering = ['-created_at']
    
    actions = ['activate', 'deactivate']
    
    def activate(self, request, queryset):
        queryset.update(is_active=True)
    activate.short_description = "Activate selected"
    
    def deactivate(self, request, queryset):
        queryset.update(is_active=False)
    deactivate.short_description = "Deactivate selected"
