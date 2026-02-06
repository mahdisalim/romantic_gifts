from django.db import models
from django.utils.translation import gettext_lazy as _
from parler.models import TranslatableModel, TranslatedFields
from django.urls import reverse
from django.contrib.auth import get_user_model
from core.models import TimeStampedModel
from decimal import Decimal
import json

User = get_user_model()


class RecommendationProfile(TimeStampedModel):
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
    
    partner_age = models.PositiveIntegerField(null=True, blank=True, verbose_name=_('Partner Age'))
    relationship_duration = models.CharField(max_length=50, blank=True, verbose_name=_('Relationship Duration'))
    
    # Partner preferences
    partner_personality = models.JSONField(default=list, blank=True, verbose_name=_('Partner Personality'))
    partner_interests = models.JSONField(default=list, blank=True, verbose_name=_('Partner Interests'))
    partner_style = models.JSONField(default=list, blank=True, verbose_name=_('Partner Style'))
    
    # Gift preferences
    preferred_price_range_min = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Preferred Price Range Min'))
    preferred_price_range_max = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Preferred Price Range Max'))
    gift_categories = models.JSONField(default=list, blank=True, verbose_name=_('Gift Categories'))
    avoid_categories = models.JSONField(default=list, blank=True, verbose_name=_('Avoid Categories'))
    
    # Shopping behavior
    last_occasion_shopped = models.CharField(max_length=100, blank=True, verbose_name=_('Last Occasion Shopped'))
    average_spent = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Average Spent'))
    
    class Meta:
        verbose_name = _('Recommendation Profile')
        verbose_name_plural = _('Recommendation Profiles')

    def __str__(self):
        return f"{self.user.username}'s Profile"


class RecommendationQuiz(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        title=models.CharField(max_length=200, verbose_name=_('Title')),
        description=models.TextField(verbose_name=_('Description')),
        intro_text=models.TextField(verbose_name=_('Intro Text')),
        outro_text=models.TextField(verbose_name=_('Outro Text')),
    )
    
    slug = models.SlugField(max_length=100, unique=True, verbose_name=_('Slug'))
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    class Meta:
        verbose_name = _('Recommendation Quiz')
        verbose_name_plural = _('Recommendation Quizzes')
        ordering = ['order']

    def __str__(self):
        return self.title


class QuizQuestion(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        question=models.TextField(verbose_name=_('Question')),
        help_text=models.CharField(max_length=300, blank=True, verbose_name=_('Help Text')),
    )
    
    quiz = models.ForeignKey(RecommendationQuiz, on_delete=models.CASCADE, related_name='questions', verbose_name=_('Quiz'))
    question_type = models.CharField(
        max_length=50,
        choices=[
            ('single_choice', _('Single Choice')),
            ('multiple_choice', _('Multiple Choice')),
            ('text', _('Text')),
            ('number', _('Number')),
            ('range', _('Range')),
            ('date', _('Date')),
        ],
        verbose_name=_('Question Type')
    )
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    is_required = models.BooleanField(default=True, verbose_name=_('Is Required'))
    
    # For range questions
    min_value = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Min Value'))
    max_value = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Max Value'))
    
    class Meta:
        verbose_name = _('Quiz Question')
        verbose_name_plural = _('Quiz Questions')
        ordering = ['order']

    def __str__(self):
        return f"{self.quiz.title} - {self.question[:50]}..."


class QuizAnswer(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        answer=models.CharField(max_length=200, verbose_name=_('Answer')),
        description=models.CharField(max_length=300, blank=True, verbose_name=_('Description')),
    )
    
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='answers', verbose_name=_('Question'))
    value = models.CharField(max_length=100, verbose_name=_('Value'))
    order = models.PositiveIntegerField(default=0, verbose_name=_('Order'))
    
    # Scoring weights for recommendation algorithm
    personality_weight = models.JSONField(default=dict, blank=True, verbose_name=_('Personality Weight'))
    category_weight = models.JSONField(default=dict, blank=True, verbose_name=_('Category Weight'))
    occasion_weight = models.JSONField(default=dict, blank=True, verbose_name=_('Occasion Weight'))
    
    class Meta:
        verbose_name = _('Quiz Answer')
        verbose_name_plural = _('Quiz Answers')
        ordering = ['order']

    def __str__(self):
        return f"{self.question.question[:30]}... - {self.answer}"


class QuizResponse(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name=_('User'))
    session_key = models.CharField(max_length=40, blank=True, verbose_name=_('Session Key'))
    quiz = models.ForeignKey(RecommendationQuiz, on_delete=models.CASCADE, verbose_name=_('Quiz'))
    answers = models.JSONField(default=dict, verbose_name=_('Answers'))
    score_data = models.JSONField(default=dict, blank=True, verbose_name=_('Score Data'))
    is_completed = models.BooleanField(default=False, verbose_name=_('Is Completed'))
    
    class Meta:
        verbose_name = _('Quiz Response')
        verbose_name_plural = _('Quiz Responses')
        ordering = ['-created_at']

    def __str__(self):
        identifier = self.user.username if self.user else self.session_key
        return f"{identifier} - {self.quiz.title}"


class GiftRecommendation(TimeStampedModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name=_('User'))
    session_key = models.CharField(max_length=40, blank=True, verbose_name=_('Session Key'))
    
    # Input parameters
    occasion = models.ForeignKey('occasions.Occasion', on_delete=models.CASCADE, verbose_name=_('Occasion'))
    budget_min = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Budget Min'))
    budget_max = models.DecimalField(max_digits=10, decimal_places=0, null=True, blank=True, verbose_name=_('Budget Max'))
    relationship_type = models.CharField(max_length=50, blank=True, verbose_name=_('Relationship Type'))
    partner_age = models.PositiveIntegerField(null=True, blank=True, verbose_name=_('Partner Age'))
    personality_style = models.JSONField(default=list, blank=True, verbose_name=_('Personality Style'))
    
    # Recommendation results
    recommended_products = models.ManyToManyField('products.Product', verbose_name=_('Recommended Products'))
    score_breakdown = models.JSONField(default=dict, blank=True, verbose_name=_('Score Breakdown'))
    
    # User interaction
    clicked_products = models.JSONField(default=list, blank=True, verbose_name=_('Clicked Products'))
    purchased_products = models.JSONField(default=list, blank=True, verbose_name=_('Purchased Products'))
    
    class Meta:
        verbose_name = _('Gift Recommendation')
        verbose_name_plural = _('Gift Recommendations')
        ordering = ['-created_at']

    def __str__(self):
        identifier = self.user.username if self.user else self.session_key
        return f"{identifier} - {self.occasion.name}"


class RecommendationRule(TimeStampedModel, TranslatableModel):
    translations = TranslatedFields(
        name=models.CharField(max_length=200, verbose_name=_('Name')),
        description=models.TextField(blank=True, verbose_name=_('Description')),
    )
    
    rule_type = models.CharField(
        max_length=50,
        choices=[
            ('personality', _('Personality Based')),
            ('occasion', _('Occasion Based')),
            ('budget', _('Budget Based')),
            ('relationship', _('Relationship Based')),
            ('age', _('Age Based')),
            ('seasonal', _('Seasonal')),
            ('trending', _('Trending')),
        ],
        verbose_name=_('Rule Type')
    )
    
    # Rule conditions (JSON structure)
    conditions = models.JSONField(default=dict, verbose_name=_('Conditions'))
    
    # Rule actions
    boost_score = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name=_('Boost Score'))
    filter_categories = models.JSONField(default=list, blank=True, verbose_name=_('Filter Categories'))
    exclude_categories = models.JSONField(default=list, blank=True, verbose_name=_('Exclude Categories'))
    
    is_active = models.BooleanField(default=True, verbose_name=_('Is Active'))
    priority = models.PositiveIntegerField(default=0, verbose_name=_('Priority'))
    
    class Meta:
        verbose_name = _('Recommendation Rule')
        verbose_name_plural = _('Recommendation Rules')
        ordering = ['-priority', 'name']

    def __str__(self):
        return self.name
