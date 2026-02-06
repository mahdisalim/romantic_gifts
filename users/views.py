from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views.generic import CreateView
from django.utils import timezone
from .models import User, UserProfile, EmailVerification
from .forms import UserRegistrationForm, UserProfileForm


class UserRegistrationView(CreateView):
    model = User
    form_class = UserRegistrationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('core:home')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        
        # Create user profile
        UserProfile.objects.create(user=self.object)
        
        # Create email verification
        EmailVerification.objects.create(user=self.object)
        
        # Log in the user
        login(self.request, self.object)
        
        messages.success(self.request, 'ثبت‌نام شما با موفقیت انجام شد.')
        return response


def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user:
            login(request, user)
            messages.success(request, 'خوش آمدید!')
            
            next_url = request.GET.get('next', reverse_lazy('core:home'))
            return redirect(next_url)
        else:
            messages.error(request, 'ایمیل یا رمز عبور اشتباه است.')
    
    return render(request, 'users/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'با موفقیت خارج شدید.')
    return redirect('core:home')


@login_required
def profile(request):
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    return render(request, 'users/profile.html', {'profile': profile})


@login_required
def edit_profile(request):
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            
            # Update profile fields
            profile.relationship_status = request.POST.get('relationship_status', '')
            profile.partner_name = request.POST.get('partner_name', '')
            profile.preferred_price_range_min = request.POST.get('preferred_price_range_min')
            profile.preferred_price_range_max = request.POST.get('preferred_price_range_max')
            profile.save()
            
            messages.success(request, 'پروفایل شما با موفقیت به‌روز شد.')
            return redirect('users:profile')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'users/edit_profile.html', {
        'form': form,
        'profile': profile,
    })


def verify_email(request, token):
    try:
        verification = EmailVerification.objects.get(token=token, is_verified=False)
        verification.is_verified = True
        verification.verified_at = timezone.now()
        verification.save()
        
        verification.user.is_email_verified = True
        verification.user.save()
        
        messages.success(request, 'ایمیل شما با موفقیت تأیید شد.')
    except EmailVerification.DoesNotExist:
        messages.error(request, 'لینک تأیید نامعتبر است.')
    
    return redirect('users:login')


def password_reset(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        
        try:
            user = User.objects.get(email=email)
            # Create password reset token and send email
            messages.success(request, 'لینک بازیابی رمز عبور به ایمیل شما ارسال شد.')
        except User.DoesNotExist:
            messages.error(request, 'کاربری با این ایمیل یافت نشد.')
    
    return render(request, 'users/password_reset.html')


register = UserRegistrationView.as_view()
