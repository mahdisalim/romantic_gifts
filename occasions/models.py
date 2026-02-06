from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.urls import reverse
from core.models import TimeStampedModel


class Occasion(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
        slug=models.SlugField(max_length=100, unique=True, verbose_name=_('Slug')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
        emotional_headline=models.CharField(max_length=200, verbose_name=_('Emotional Headline')),
        emotional_subtext=models.CharField(max_length=300, blank=True, verbose_name=_('Emotional Subtext')),
        call_to_action=models.CharField(max_length=100, default=_('Shop Now'), verbose_name=_('Call to Action')),
    )
    
    # Color scheme for this occasion
    primary_color = models.CharField(max_length=7, default='#E91E63', verbose_name=_('Primary Color'))
    secondary_color = models.CharField(max_length=7, default='#F8BBD0', verbose_name=_('Secondary Color'))
    accent_color = models.CharField(max_length=7, default='#FF4081', verbose_name=_('Accent Color'))
    text_color = models.CharField(max_length=7, default='#333333', verbose_name=_('Text Color'))
    
    # Visual elements
    banner_image = models.ImageField(upload_to='occasions/banners/', verbose_name=_('Banner Image'))
    mobile_banner_image = models.ImageField(upload_to='occasions/banners/mobile/', blank=True, verbose_name=_('Mobile Banner Image'))
    background_pattern = models.ImageField(upload_to='occasions/patterns/', blank=True, verbose_name=_('Background Pattern'))
    
    # Settings
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    is_featured = models.BooleanField(default=False, verbose_name=_('Is Featured'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    start_date = models.DateField(null=True, blank=True, verbose_name=_('Start Date'))
    end_date = models.DateField(null=True, blank=True, verbose_name=_('End Date'))
    
    # Associated theme
    theme = models.ForeignKey('themes.Theme', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Theme'))
    
    class Meta:
        verbose_name = _('Occasion')
        verbose_name_plural = _('Occasions')
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('occasions:detail', kwargs={'slug': self.slug})

    def is_current(self):
        from django.utils import timezone
        today = timezone.now().date()
        if self.start_date and self.end_date:
            return self.start_date <= today <= self.end_date
        return True


class OccasionCategory(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=100, verbose_name=_('Name')),
        slug=models.SlugField(max_length=100, unique=True, verbose_name=_('Slug')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
    )
    
    occasion = models.ForeignKey(Occasion, on_delete=models.CASCADE, related_name='categories', verbose_name=_('Occasion'))
    icon = models.CharField(max_length=50, blank=True, verbose_name=_('Icon Class'))
    image = models.ImageField(upload_to='occasions/categories/', blank=True, verbose_name=_('Image'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    class Meta:
        verbose_name = _('Occasion Category')
        verbose_name_plural = _('Occasion Categories')
        ordering = ['order', 'name']
        unique_together = ['occasion', 'slug']

    def __str__(self):
        return f"{self.occasion.name} - {self.name}"


class GiftSuggestion(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        title=models.CharField(max_length=200, verbose_name=_('Title')),
        description=models.TextField(verbose_name=_('Description')),
        reason=models.CharField(max_length=300, verbose_name=_('Why This Gift')),
    )
    
    occasion = models.ForeignKey(Occasion, on_delete=models.CASCADE, related_name='gift_suggestions', verbose_name=_('Occasion'))
    budget_min = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Minimum Budget'))
    budget_max = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Maximum Budget'))
    relationship_types = models.JSONField(default=list, blank=True, verbose_name=_('Relationship Types'))
    personality_styles = models.JSONField(default=list, blank=True, verbose_name=_('Personality Styles'))
    age_groups = models.JSONField(default=list, blank=True, verbose_name=_('Age Groups'))
    
    # Product suggestions
    suggested_products = models.ManyToManyField('products.Product', blank=True, verbose_name=_('Suggested Products'))
    
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    class Meta:
        verbose_name = _('Gift Suggestion')
        verbose_name_plural = _('Gift Suggestions')
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.occasion.name}: {self.title}"


class OccasionInspiration(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        title=models.CharField(max_length=200, verbose_name=_('Title')),
        content=models.TextField(verbose_name=_('Content')),
        quote=models.CharField(max_length=300, blank=True, verbose_name=_('Quote')),
    )
    
    occasion = models.ForeignKey(Occasion, on_delete=models.CASCADE, related_name='inspirations', verbose_name=_('Occasion'))
    image = models.ImageField(upload_to='occasions/inspirations/', verbose_name=_('Image'))
    author = models.CharField(max_length=100, blank=True, verbose_name=_('Author'))
    is_featured = models.BooleanField(default=False, verbose_name=_('Is Featured'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    class Meta:
        verbose_name = _('Occasion Inspiration')
        verbose_name_plural = _('Occasion Inspirations')
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.occasion.name}: {self.title}"
