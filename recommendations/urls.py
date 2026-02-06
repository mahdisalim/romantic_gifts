from django.urls import path
from . import views

app_name = 'recommendations'

urlpatterns = [
    path('', views.recommendation_home, name='home'),
    path('quiz/<slug:slug>/', views.quiz_view, name='quiz'),
    path('quiz/<slug:slug>/submit/', views.quiz_submit, name='quiz_submit'),
    path('finder/', views.gift_finder, name='gift_finder'),
    path('results/', views.recommendation_results, name='results'),
]
