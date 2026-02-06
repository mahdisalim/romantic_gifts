from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.simple_home, name='home'),
    path('simple/', views.simple_home, name='simple_home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('newsletter/subscribe/', views.newsletter_subscribe, name='newsletter_subscribe'),
]
