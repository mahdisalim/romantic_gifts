from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.urls import reverse
from core.models import TimeStampedModel


class Theme(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
        slug=models.SlugField(max_length=100, unique=True, verbose_name=_('Slug')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
    )
    
    # Color palette
    primary_color = models.CharField(max_length=7, default='#E91E63', verbose_name=_('Primary Color'))
    secondary_color = models.CharField(max_length=7, default='#F8BBD0', verbose_name=_('Secondary Color'))
    accent_color = models.CharField(max_length=7, default='#FF4081', verbose_name=_('Accent Color'))
    background_color = models.CharField(max_length=7, default='#FFFFFF', verbose_name=_('Background Color'))
    text_color = models.CharField(max_length=7, default='#333333', verbose_name=_('Text Color'))
    text_light_color = models.CharField(max_length=7, default='#666666', verbose_name=_('Light Text Color'))
    
    # Typography
    font_family_primary = models.CharField(max_length=100, default='Arial, sans-serif', verbose_name=_('Primary Font'))
    font_family_secondary = models.CharField(max_length=100, default='Georgia, serif', verbose_name=_('Secondary Font'))
    font_size_base = models.CharField(max_length=10, default='16px', verbose_name=_('Base Font Size'))
    
    # Visual elements
    border_radius = models.CharField(max_length=10, default='8px', verbose_name=_('Border Radius'))
    box_shadow = models.CharField(max_length=100, default='0 2px 4px rgba(0,0,0,0.1)', verbose_name=_('Box Shadow'))
    
    # Theme assets
    logo = models.ImageField(upload_to='themes/logos/', blank=True, verbose_name=_('Logo'))
    favicon = models.ImageField(upload_to='themes/favicons/', blank=True, verbose_name=_('Favicon'))
    background_image = models.ImageField(upload_to='themes/backgrounds/', blank=True, verbose_name=_('Background Image'))
    pattern_overlay = models.ImageField(upload_to='themes/patterns/', blank=True, verbose_name=_('Pattern Overlay'))
    
    # Settings
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    is_default = models.BooleanField(default=False, verbose_name=_('Is Default'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    # CSS custom properties
    custom_css = models.TextField(blank=True, verbose_name=_('Custom CSS'))
    
    class Meta:
        verbose_name = _('Theme')
        verbose_name_plural = _('Themes')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('themes:detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        # Ensure only one default theme
        if self.is_default:
            Theme.objects.filter(is_default=True).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)


class ThemeComponent(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
    )
    
    theme = models.ForeignKey(Theme, on_delete=models.CASCADE, related_name='components', verbose_name=_('Theme'))
    component_type = models.CharField(
        max_length=50,
        choices=[
            ('header', _('Header')),
            ('footer', _('Footer')),
            ('navigation', _('Navigation')),
            ('buttons', _('Buttons')),
            ('cards', _('Cards')),
            ('forms', _('Forms')),
            ('modals', _('Modals')),
            ('banners', _('Banners')),
        ],
        verbose_name=_('Component Type')
    )
    
    # Component-specific styling
    css_classes = models.JSONField(default=dict, blank=True, verbose_name=_('CSS Classes'))
    inline_styles = models.JSONField(default=dict, blank=True, verbose_name=_('Inline Styles'))
    
    # Template overrides
    template_name = models.CharField(max_length=100, blank=True, verbose_name=_('Template Name'))
    
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    class Meta:
        verbose_name = _('Theme Component')
        verbose_name_plural = _('Theme Components')
        ordering = ['order', 'name']
        unique_together = ['theme', 'component_type', 'name']

    def __str__(self):
        return f"{self.theme.name} - {self.component_type}: {self.name}"


class ThemeAnimation(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
    )
    
    theme = models.ForeignKey(Theme, on_delete=models.CASCADE, related_name='animations', verbose_name=_('Theme'))
    animation_type = models.CharField(
        max_length=50,
        choices=[
            ('fade', _('Fade')),
            ('slide', _('Slide')),
            ('bounce', _('Bounce')),
            ('pulse', _('Pulse')),
            ('shake', _('Shake')),
            ('zoom', _('Zoom')),
            ('flip', _('Flip')),
            ('rotate', _('Rotate')),
        ],
        verbose_name=_('Animation Type')
    )
    
    # Animation properties
    duration = models.CharField(max_length=10, default='0.3s', verbose_name=_('Duration'))
    delay = models.CharField(max_length=10, default='0s', verbose_name=_('Delay'))
    easing = models.CharField(max_length=50, default='ease', verbose_name=_('Easing'))
    
    # CSS animation code
    css_code = models.TextField(verbose_name=_('CSS Animation Code'))
    
    # Where to apply
    target_selectors = models.JSONField(default=list, blank=True, verbose_name=_('Target Selectors'))
    
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    
    class Meta:
        verbose_name = _('Theme Animation')
        verbose_name_plural = _('Theme Animations')
        ordering = ['name']

    def __str__(self):
        return f"{self.theme.name} - {self.name}"


class UserThemePreference(TimeStampedModel):
    user = models.OneToOneField('auth.User', on_delete=models.CASCADE, verbose_name=_('User'))
    theme = models.ForeignKey(Theme, on_delete=models.CASCADE, verbose_name=_('Theme'))
    
    # Additional preferences
    auto_switch_occasion = models.BooleanField(default=True, verbose_name=_('Auto Switch on Occasion'))
    custom_colors = models.JSONField(default=dict, blank=True, verbose_name=_('Custom Colors'))
    
    class Meta:
        verbose_name = _('User Theme Preference')
        verbose_name_plural = _('User Theme Preferences')

    def __str__(self):
        return f"{self.user.username} - {self.theme.name}"
