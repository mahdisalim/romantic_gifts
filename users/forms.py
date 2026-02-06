from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, UserProfile


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True, label='ایمیل')
    first_name = forms.CharField(max_length=100, required=True, label='نام')
    last_name = forms.CharField(max_length=100, required=True, label='نام خانوادگی')
    phone = forms.CharField(max_length=20, required=False, label='تلفن')
    
    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'phone', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].label = 'نام کاربری'
        self.fields['password1'].label = 'رمز عبور'
        self.fields['password2'].label = 'تأیید رمز عبور'


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone', 'profile_image', 'bio')
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['first_name'].label = 'نام'
        self.fields['last_name'].label = 'نام خانوادگی'
        self.fields['email'].label = 'ایمیل'
        self.fields['phone'].label = 'تلفن'
        self.fields['profile_image'].label = 'تصویر پروفایل'
        self.fields['bio'].label = 'درباره من'


class UserProfileExtendedForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ('relationship_status', 'partner_name', 'partner_birth_date', 'anniversary_date',
                 'preferred_price_range_min', 'preferred_price_range_max',
                 'gift_categories', 'avoid_categories', 'preferred_colors', 'preferred_styles')
        widgets = {
            'partner_birth_date': forms.DateInput(attrs={'type': 'date'}),
            'anniversary_date': forms.DateInput(attrs={'type': 'date'}),
            'gift_categories': forms.CheckboxSelectMultiple(),
            'avoid_categories': forms.CheckboxSelectMultiple(),
            'preferred_colors': forms.CheckboxSelectMultiple(),
            'preferred_styles': forms.CheckboxSelectMultiple(),
        }
