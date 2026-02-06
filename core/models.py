from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.urls import reverse


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('Created at'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('Updated at'))

    class Meta:
        abstract = True


class SEOModel(models.Model):
    meta_title = models.CharField(max_length=200, blank=True, verbose_name=_('Meta Title'))
    meta_description = models.TextField(blank=True, verbose_name=_('Meta Description'))
    meta_keywords = models.CharField(max_length=255, blank=True, verbose_name=_('Meta Keywords'))

    class Meta:
        abstract = True


class Banner(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        title=models.CharField(max_length=200, verbose_name=_('Title')),
        subtitle=models.CharField(max_length=300, blank=True, verbose_name=_('Subtitle')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
        call_to_action=models.CharField(max_length=100, blank=True, verbose_name=_('Call to Action')),
    )
    
    image = models.ImageField(upload_to='banners/', verbose_name=_('Image'))
    mobile_image = models.ImageField(upload_to='banners/mobile/', blank=True, verbose_name=_('Mobile Image'))
    link = models.URLField(blank=True, verbose_name=_('Link'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    start_date = models.DateTimeField(null=True, blank=True, verbose_name=_('Start Date'))
    end_date = models.DateTimeField(null=True, blank=True, verbose_name=_('End Date'))
    
    class Meta:
        verbose_name = _('Banner')
        verbose_name_plural = _('Banners')
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return self.link if self.link else '#'


class EmotionalCopy(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        headline=models.CharField(max_length=200, verbose_name=_('Headline')),
        subheadline=models.CharField(max_length=300, blank=True, verbose_name=_('Subheadline')),
        body=models.TextField(verbose_name=_('Body')),
        button_text=models.CharField(max_length=100, blank=True, verbose_name=_('Button Text')),
    )
    
    section = models.CharField(max_length=100, verbose_name=_('Section'))
    page = models.CharField(max_length=100, verbose_name=_('Page'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    
    class Meta:
        verbose_name = _('Emotional Copy')
        verbose_name_plural = _('Emotional Copies')
        ordering = ['page', 'section']

    def __str__(self):
        return f"{self.page} - {self.section}: {self.headline}"


class Testimonial(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        content=models.TextField(verbose_name=_('Content')),
        author_name=models.CharField(max_length=100, verbose_name=_('Author Name')),
        author_title=models.CharField(max_length=100, blank=True, verbose_name=_('Author Title')),
    )
    
    author_image = models.ImageField(upload_to='testimonials/', blank=True, verbose_name=_('Author Image'))
    rating = models.PositiveIntegerField(default=5, verbose_name=_('Rating'))
    is_featured = models.BooleanField(default=False, verbose_name=_('Is Featured'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    
    class Meta:
        verbose_name = _('Testimonial')
        verbose_name_plural = _('Testimonials')
        ordering = ['-is_featured', '-created_at']

    def __str__(self):
        return f"{self.author_name} - {self.rating}/5"


class ContactMessage(TimeStampedModel):
    name = models.CharField(max_length=100, verbose_name=_('Name'))
    email = models.EmailField(verbose_name=_('Email'))
    phone = models.CharField(max_length=20, blank=True, verbose_name=_('Phone'))
    subject = models.CharField(max_length=200, verbose_name=_('Subject'))
    message = models.TextField(verbose_name=_('Message'))
    is_read = models.BooleanField(default=False, verbose_name=_('Is Read'))
    
    class Meta:
        verbose_name = _('Contact Message')
        verbose_name_plural = _('Contact Messages')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"


class NewsletterSubscription(TimeStampedModel):
    email = models.EmailField(unique=True, verbose_name=_('Email'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    
    class Meta:
        verbose_name = _('Newsletter Subscription')
        verbose_name_plural = _('Newsletter Subscriptions')
        ordering = ['-created_at']

    def __str__(self):
        return self.email
