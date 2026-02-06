from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.urls import reverse
from core.models import TimeStampedModel
import uuid


class User(AbstractUser):
    GENDER_CHOICES = [
        ('male', _('Male')),
        ('female', _('Female')),
        ('other', _('Other')),
        ('prefer_not_to_say', _('Prefer not to say')),
    ]
    
    # Additional fields
    email = models.EmailField(_('Email address'), unique=True)
    phone = models.CharField(max_length=20, blank=True, verbose_name=_('Phone'))
    birth_date = models.DateField(null=True, blank=True, verbose_name=_('Birth Date'))
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES, blank=True, verbose_name=_('Gender'))
    
    # Profile
    profile_image = models.ImageField(upload_to='users/profiles/', blank=True, verbose_name=_('Profile Image'))
    bio = models.TextField(blank=True, verbose_name=_('Bio'))
    
    # Preferences
    marketing_emails = models.BooleanField(default=True, verbose_name=_('Marketing Emails'))
    sms_notifications = models.BooleanField(default=False, verbose_name=_('SMS Notifications'))
    
    # Verification
    is_email_verified = models.BooleanField(default=False, verbose_name=_('Is Email Verified'))
    is_phone_verified = models.BooleanField(default=False, verbose_name=_('Is Phone Verified'))
    
    # Social links
    instagram = models.CharField(max_length=100, blank=True, verbose_name=_('Instagram'))
    telegram = models.CharField(max_length=100, blank=True, verbose_name=_('Telegram'))
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')

    def __str__(self):
        return self.email

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    def get_display_name(self):
        return self.get_full_name() or self.email


class UserProfile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name=_('User'))
    
    # Relationship information
    relationship_status = models.CharField(
        max_length=50,
        choices=[
            ('single', _('Single')),
            ('dating', _('Dating')),
            ('engaged', _('Engaged')),
            ('married', _('Married')),
            ('complicated', _('Complicated')),
        ],
        blank=True,
        verbose_name=_('Relationship Status')
    )
    
    partner_name = models.CharField(max_length=100, blank=True, verbose_name=_('Partner Name'))
    partner_birth_date = models.DateField(null=True, blank=True, verbose_name=_('Partner Birth Date'))
    anniversary_date = models.DateField(null=True, blank=True, verbose_name=_('Anniversary Date'))
    
    # Shopping preferences
    preferred_price_range_min = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Preferred Price Range Min'))
    preferred_price_range_max = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Preferred Price Range Max'))
    
    # Gift preferences
    gift_categories = models.JSONField(default=list, blank=True, verbose_name=_('Gift Categories'))
    avoid_categories = models.JSONField(default=list, blank=True, verbose_name=_('Avoid Categories'))
    preferred_colors = models.JSONField(default=list, blank=True, verbose_name=_('Preferred Colors'))
    preferred_styles = models.JSONField(default=list, blank=True, verbose_name=_('Preferred Styles'))
    
    # Important dates
    important_dates = models.JSONField(default=list, blank=True, verbose_name=_('Important Dates'))
    
    class Meta:
        verbose_name = _('User Profile')
        verbose_name_plural = _('User Profiles')

    def __str__(self):
        return f"{self.user.email}'s Profile"


class UserAddress(TimeStampedModel):
    ADDRESS_TYPE_CHOICES = [
        ('home', _('Home')),
        ('work', _('Work')),
        ('other', _('Other')),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses', verbose_name=_('User'))
    address_type = models.CharField(max_length=10, choices=ADDRESS_TYPE_CHOICES, default='home', verbose_name=_('Address Type'))
    is_default = models.BooleanField(default=False, verbose_name=_('Is Default'))
    
    # Address fields
    recipient_name = models.CharField(max_length=200, verbose_name=_('Recipient Name'))
    phone = models.CharField(max_length=20, verbose_name=_('Phone'))
    
    # Iranian address format
    province = models.CharField(max_length=100, verbose_name=_('Province'))
    city = models.CharField(max_length=100, verbose_name=_('City'))
    address_line_1 = models.CharField(max_length=200, verbose_name=_('Address Line 1'))
    address_line_2 = models.CharField(max_length=200, blank=True, verbose_name=_('Address Line 2'))
    postal_code = models.CharField(max_length=10, verbose_name=_('Postal Code'))
    
    # Coordinates
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name=_('Latitude'))
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True, verbose_name=_('Longitude'))
    
    # Delivery instructions
    delivery_instructions = models.TextField(blank=True, verbose_name=_('Delivery Instructions'))
    
    class Meta:
        verbose_name = _('User Address')
        verbose_name_plural = _('User Addresses')
        ordering = ['-is_default', '-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.recipient_name}"

    def save(self, *args, **kwargs):
        if self.is_default:
            UserAddress.objects.filter(user=self.user, is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class EmailVerification(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    token = models.UUIDField(default=uuid.uuid4, unique=True, verbose_name=_('Token'))
    is_verified = models.BooleanField(default=False, verbose_name=_('Is Verified'))
    verified_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Verified At'))
    
    class Meta:
        verbose_name = _('Email Verification')
        verbose_name_plural = _('Email Verifications')

    def __str__(self):
        return f"{self.user.email} - {self.token}"


class PasswordReset(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    token = models.UUIDField(default=uuid.uuid4, unique=True, verbose_name=_('Token'))
    is_used = models.BooleanField(default=False, verbose_name=_('Is Used'))
    used_at = models.DateTimeField(null=True, blank=True, verbose_name=_('Used At'))
    expires_at = models.DateTimeField(verbose_name=_('Expires At'))
    
    class Meta:
        verbose_name = _('Password Reset')
        verbose_name_plural = _('Password Resets')

    def __str__(self):
        return f"{self.user.email} - {self.token}"

    def is_expired(self):
        from django.utils import timezone
        return timezone.now() > self.expires_at


class UserActivity(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name=_('User'))
    activity_type = models.CharField(
        max_length=50,
        choices=[
            ('login', _('Login')),
            ('logout', _('Logout')),
            ('register', _('Register')),
            ('profile_update', _('Profile Update')),
            ('password_change', _('Password Change')),
            ('order_placed', _('Order Placed')),
            ('product_viewed', _('Product Viewed')),
            ('product_added_to_cart', _('Product Added to Cart')),
            ('wishlist_added', _('Added to Wishlist')),
        ],
        verbose_name=_('Activity Type')
    )
    description = models.TextField(blank=True, verbose_name=_('Description'))
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name=_('IP Address'))
    user_agent = models.TextField(blank=True, verbose_name=_('User Agent'))
    
    class Meta:
        verbose_name = _('User Activity')
        verbose_name_plural = _('User Activities')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.email} - {self.activity_type}"


class UserPreferences(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name=_('User'))
    
    # Theme preferences
    preferred_theme = models.ForeignKey('themes.Theme', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Preferred Theme'))
    auto_switch_theme = models.BooleanField(default=True, verbose_name=_('Auto Switch Theme'))
    
    # Language preferences
    preferred_language = models.CharField(max_length=10, default='fa', verbose_name=_('Preferred Language'))
    
    # Notification preferences
    email_notifications = models.BooleanField(default=True, verbose_name=_('Email Notifications'))
    push_notifications = models.BooleanField(default=True, verbose_name=_('Push Notifications'))
    sms_notifications = models.BooleanField(default=False, verbose_name=_('SMS Notifications'))
    
    # Privacy preferences
    profile_visibility = models.CharField(
        max_length=20,
        choices=[
            ('public', _('Public')),
            ('private', _('Private')),
            ('friends_only', _('Friends Only')),
        ],
        default='private',
        verbose_name=_('Profile Visibility')
    )
    
    class Meta:
        verbose_name = _('User Preferences')
        verbose_name_plural = _('User Preferences')

    def __str__(self):
        return f"{self.user.email}'s Preferences"
