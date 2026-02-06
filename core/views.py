from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.generic import TemplateView
from .models import Banner, EmotionalCopy, ContactMessage, NewsletterSubscription
# from products.models import Product  # Temporarily commented out


class HomeView(TemplateView):
    template_name = 'core/home.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['banners'] = Banner.objects.filter(is_active=True).order_by('order')
        context['emotional_copies'] = EmotionalCopy.objects.filter(
            page='home', 
            is_active=True
        )
        context['featured_products'] = []  # Temporarily empty until products app is enabled
        context['testimonials'] = []  # Will be populated with demo data
        return context


def about(request):
    return render(request, 'core/about.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone', '')
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        ContactMessage.objects.create(
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message
        )
        
        messages.success(request, 'پیام شما با موفقیت ارسال شد.')
        return redirect('core:contact')
    
    return render(request, 'core/contact.html')


def newsletter_subscribe(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        
        if email:
            NewsletterSubscription.objects.get_or_create(
                email=email,
                defaults={'is_active': True}
            )
            messages.success(request, 'شما با موفقیت در خبرنامه عضو شدید.')
        else:
            messages.error(request, 'لطفاً ایمیل خود را وارد کنید.')
    
    return redirect('core:home')


home = HomeView.as_view()
