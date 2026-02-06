from django.contrib import admin
from parler.admin import TranslatableAdmin
from .models import (
    RecommendationProfile, RecommendationQuiz, QuizQuestion, QuizAnswer,
    QuizResponse, GiftRecommendation, RecommendationRule
)


class QuizQuestionInline(TranslatableAdmin, admin.TabularInline):
    model = QuizQuestion
    extra = 1
    fields = ['question', 'question_type', 'help_text', 'order', 'is_required',
              'min_value', 'max_value']


class QuizAnswerInline(TranslatableAdmin, admin.TabularInline):
    model = QuizAnswer
    extra = 1
    fields = ['answer', 'description', 'value', 'order',
              'personality_weight', 'category_weight', 'occasion_weight']


@admin.register(RecommendationProfile)
class RecommendationProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'relationship_status', 'partner_age', 'preferred_price_range_min', 'preferred_price_range_max']
    list_filter = ['relationship_status', 'last_occasion_shopped']
    search_fields = ['user__username', 'user__email']
    ordering = ['-created_at']
    
    filter_horizontal = ['partner_personality', 'partner_interests', 'partner_style',
                       'gift_categories', 'avoid_categories']


@admin.register(RecommendationQuiz)
class RecommendationQuizAdmin(TranslatableAdmin):
    list_display = ['title', 'slug', 'is_active', 'order']
    list_filter = ['is_active']
    search_fields = ['translations__title', 'translations__description']
    ordering = ['order', 'title']
    
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'description', 'intro_text', 'outro_text', 'is_active', 'order')
        }),
    )
    
    inlines = [QuizQuestionInline]


@admin.register(QuizQuestion)
class QuizQuestionAdmin(TranslatableAdmin):
    list_display = ['question_preview', 'quiz', 'question_type', 'order', 'is_required']
    list_filter = ['quiz', 'question_type', 'is_required']
    search_fields = ['translations__question', 'quiz__translations__title']
    ordering = ['quiz', 'order']
    
    def question_preview(self, obj):
        return obj.question[:50] + '...' if len(obj.question) > 50 else obj.question
    question_preview.short_description = 'Question'
    
    inlines = [QuizAnswerInline]


@admin.register(QuizAnswer)
class QuizAnswerAdmin(TranslatableAdmin):
    list_display = ['answer', 'question', 'value', 'order']
    list_filter = ['question__quiz', 'question']
    search_fields = ['translations__answer', 'question__translations__question']
    ordering = ['question', 'order']


@admin.register(QuizResponse)
class QuizResponseAdmin(admin.ModelAdmin):
    list_display = ['identifier', 'quiz', 'is_completed', 'created_at']
    list_filter = ['quiz', 'is_completed', 'created_at']
    search_fields = ['user__username', 'session_key', 'quiz__translations__title']
    ordering = ['-created_at']
    
    def identifier(self, obj):
        return obj.user.username if obj.user else obj.session_key[:8]
    identifier.short_description = 'User/Session'


@admin.register(GiftRecommendation)
class GiftRecommendationAdmin(admin.ModelAdmin):
    list_display = ['identifier', 'occasion', 'budget_range', 'created_at']
    list_filter = ['occasion', 'relationship_type', 'created_at']
    search_fields = ['user__username', 'session_key', 'occasion__translations__name']
    ordering = ['-created_at']
    
    filter_horizontal = ['recommended_products']
    
    def identifier(self, obj):
        return obj.user.username if obj.user else obj.session_key[:8]
    identifier.short_description = 'User/Session'
    
    def budget_range(self, obj):
        if obj.budget_min and obj.budget_max:
            return f"{obj.budget_min:,} - {obj.budget_max:,}"
        elif obj.budget_min:
            return f"From {obj.budget_min:,}"
        elif obj.budget_max:
            return f"Up to {obj.budget_max:,}"
        return "Any"
    budget_range.short_description = 'Budget Range'


@admin.register(RecommendationRule)
class RecommendationRuleAdmin(TranslatableAdmin):
    list_display = ['name', 'rule_type', 'boost_score', 'is_active', 'priority']
    list_filter = ['rule_type', 'is_active']
    search_fields = ['translations__name', 'translations__description']
    ordering = ['-priority', 'name']
    
    fieldsets = (
        (None, {
            'fields': ('name', 'description', 'rule_type', 'is_active', 'priority')
        }),
        ('Conditions', {
            'fields': ('conditions',)
        }),
        ('Actions', {
            'fields': ('boost_score', 'filter_categories', 'exclude_categories')
        }),
    )
    
    filter_horizontal = ['filter_categories', 'exclude_categories']
