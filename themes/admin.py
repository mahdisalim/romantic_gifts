from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import Theme, ThemeComponent, ThemeAnimation, UserThemePreference


class ThemeComponentInline(TranslatableAdmin, admin.TabularInline):
    model = ThemeComponent
    extra = 1
    fields = ['name', 'component_type', 'css_classes', 'inline_styles', 'template_name', 'is_active', 'order']


class ThemeAnimationInline(TranslatableAdmin, admin.TabularInline):
    model = ThemeAnimation
    extra = 1
    fields = ['name', 'animation_type', 'duration', 'delay', 'easing', 'is_active']


@admin.register(Theme)
class ThemeAdmin(TranslatableAdmin):
    list_display = ['name', 'is_active', 'is_default', 'order']
    list_filter = ['is_active', 'is_default']
    search_fields = ['translations__name', 'translations__description']
    ordering = ['order', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description', 'is_active', 'is_default', 'order')
        }),
        ('Color Palette', {
            'fields': ('primary_color', 'secondary_color', 'accent_color', 
                      'background_color', 'text_color', 'text_light_color')
        }),
        ('Typography', {
            'fields': ('font_family_primary', 'font_family_secondary', 'font_size_base')
        }),
        ('Visual Elements', {
            'fields': ('border_radius', 'box_shadow', 'logo', 'favicon', 
                      'background_image', 'pattern_overlay')
        }),
        ('Advanced', {
            'fields': ('custom_css',),
            'classes': ('collapse',)
        }),
        ('SEO', {
            'fields': ('meta_title', 'meta_description', 'meta_keywords'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [ThemeComponentInline, ThemeAnimationInline]


@admin.register(ThemeComponent)
class ThemeComponentAdmin(TranslatableAdmin):
    list_display = ['name', 'theme', 'component_type', 'is_active', 'order']
    list_filter = ['theme', 'component_type', 'is_active']
    search_fields = ['translations__name', 'theme__translations__name']
    ordering = ['theme', 'component_type', 'order', 'name']


@admin.register(ThemeAnimation)
class ThemeAnimationAdmin(TranslatableAdmin):
    list_display = ['name', 'theme', 'animation_type', 'duration', 'is_active']
    list_filter = ['theme', 'animation_type', 'is_active']
    search_fields = ['translations__name', 'theme__translations__name']
    ordering = ['theme', 'name']


@admin.register(UserThemePreference)
class UserThemePreferenceAdmin(admin.ModelAdmin):
    list_display = ['user', 'theme', 'auto_switch_occasion']
    list_filter = ['theme', 'auto_switch_occasion']
    search_fields = ['user__username', 'user__email', 'theme__translations__name']
    ordering = ['-created_at']
