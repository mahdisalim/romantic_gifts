from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import RecommendationQuiz, QuizQuestion, QuizResponse, GiftRecommendation
from products.models import Product
from occasions.models import Occasion


def recommendation_home(request):
    quizzes = RecommendationQuiz.objects.filter(is_active=True).order_by('order')
    return render(request, 'recommendations/home.html', {'quizzes': quizzes})


def quiz_view(request, slug):
    quiz = get_object_or_404(RecommendationQuiz, slug=slug, is_active=True)
    questions = quiz.questions.filter(is_required=True).order_by('order')
    
    return render(request, 'recommendations/quiz.html', {
        'quiz': quiz,
        'questions': questions,
    })


@require_POST
def quiz_submit(request, slug):
    quiz = get_object_or_404(RecommendationQuiz, slug=slug, is_active=True)
    
    # Save quiz response
    response = QuizResponse.objects.create(
        user=request.user if request.user.is_authenticated else None,
        session_key=request.session.session_key,
        quiz=quiz,
        answers=request.POST.dict(),
        is_completed=True
    )
    
    # Generate recommendations based on answers
    recommendations = generate_recommendations(request.POST.dict())
    
    # Save gift recommendation
    gift_rec = GiftRecommendation.objects.create(
        user=request.user if request.user.is_authenticated else None,
        session_key=request.session.session_key,
        occasion=quiz.occasions.first() if quiz.occasions.exists() else None,
        recommended_products=recommendations
    )
    
    return redirect('recommendations:results')


def gift_finder(request):
    return render(request, 'recommendations/gift_finder.html')


def recommendation_results(request):
    # Get latest recommendation for this user/session
    if request.user.is_authenticated:
        recommendation = GiftRecommendation.objects.filter(
            user=request.user
        ).order_by('-created_at').first()
    else:
        recommendation = GiftRecommendation.objects.filter(
            session_key=request.session.session_key
        ).order_by('-created_at').first()
    
    return render(request, 'recommendations/results.html', {
        'recommendation': recommendation,
    })


def generate_recommendations(answers):
    """Simple recommendation logic - can be enhanced"""
    products = Product.objects.filter(is_active=True)
    
    # Filter by occasion if provided
    occasion_id = answers.get('occasion')
    if occasion_id:
        try:
            occasion = Occasion.objects.get(id=occasion_id)
            products = products.filter(occasions=occasion)
        except Occasion.DoesNotExist:
            pass
    
    # Filter by budget if provided
    budget_max = answers.get('budget_max')
    if budget_max:
        try:
            products = products.filter(price__lte=float(budget_max))
        except (ValueError, TypeError):
            pass
    
    # Return top 10 products
    return products[:10]
