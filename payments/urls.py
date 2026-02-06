from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('process/<str:order_number>/', views.process_payment, name='process'),
    path('callback/<str:gateway_code>/', views.payment_callback, name='callback'),
    path('verify/<str:payment_id>/', views.verify_payment, name='verify'),
    path('refund/<str:payment_id>/', views.refund_payment, name='refund'),
]
