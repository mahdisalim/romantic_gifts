from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from parler.admin import TranslatableAdmin
from .models import (
    User, UserProfile, UserAddress, EmailVerification, PasswordReset,
    UserActivity, UserPreferences
)


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'


class UserAddressInline(admin.TabularInline):
    model = UserAddress
    extra = 1
    fields = ['address_type', 'recipient_name', 'phone', 'province', 'city',
              'address_line_1', 'address_line_2', 'postal_code', 'is_default']


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'first_name', 'last_name', 'is_staff', 'is_email_verified']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'is_email_verified', 'gender']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering = ['-date_joined']
    
    fieldsets = (
        (None, {
            'fields': ('username', 'email', 'password')
        }),
        ('Personal info', {
            'fields': ('first_name', 'last_name', 'phone', 'birth_date', 'gender', 'profile_image', 'bio')
        }),
        ('Social Links', {
            'fields': ('instagram', 'telegram')
        }),
        ('Preferences', {
            'fields': ('marketing_emails', 'sms_notifications')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Verification', {
            'fields': ('is_email_verified', 'is_phone_verified')
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2'),
        }),
    )
    
    inlines = [UserProfileInline, UserAddressInline]


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'relationship_status', 'partner_name', 'preferred_price_range_min', 'preferred_price_range_max']
    list_filter = ['relationship_status']
    search_fields = ['user__username', 'user__email', 'partner_name']
    ordering = ['-created_at']
    
    filter_horizontal = ['gift_categories', 'avoid_categories', 'preferred_colors', 'preferred_styles']


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    list_display = ['user', 'recipient_name', 'city', 'address_type', 'is_default']
    list_filter = ['address_type', 'is_default', 'province', 'city']
    search_fields = ['user__username', 'user__email', 'recipient_name', 'phone']
    ordering = ['-is_default', '-created_at']


@admin.register(EmailVerification)
class EmailVerificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'token', 'is_verified', 'verified_at', 'created_at']
    list_filter = ['is_verified', 'created_at', 'verified_at']
    search_fields = ['user__email', 'token']
    ordering = ['-created_at']
    
    readonly_fields = ['user', 'token', 'created_at']


@admin.register(PasswordReset)
class PasswordResetAdmin(admin.ModelAdmin):
    list_display = ['user', 'token', 'is_used', 'used_at', 'expires_at', 'created_at']
    list_filter = ['is_used', 'created_at', 'used_at']
    search_fields = ['user__email', 'token']
    ordering = ['-created_at']
    
    readonly_fields = ['user', 'token', 'created_at', 'expires_at']


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity_type', 'description', 'ip_address', 'created_at']
    list_filter = ['activity_type', 'created_at']
    search_fields = ['user__username', 'user__email', 'description']
    ordering = ['-created_at']
    
    readonly_fields = ['user', 'activity_type', 'description', 'ip_address', 'user_agent', 'created_at']


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user', 'preferred_theme', 'preferred_language', 'auto_switch_theme', 'profile_visibility']
    list_filter = ['preferred_theme', 'preferred_language', 'auto_switch_theme', 'profile_visibility']
    search_fields = ['user__username', 'user__email']
    ordering = ['-created_at']
