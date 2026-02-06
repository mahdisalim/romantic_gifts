from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Theme, UserThemePreference


def theme_list(request):
    themes = Theme.objects.filter(is_active=True).order_by('order')
    return render(request, 'themes/list.html', {'themes': themes})


def theme_detail(request, slug):
    theme = get_object_or_404(Theme, slug=slug, is_active=True)
    return render(request, 'themes/detail.html', {'theme': theme})


@login_required
def switch_theme(request, slug):
    theme = get_object_or_404(Theme, slug=slug, is_active=True)
    
    user_preference, created = UserThemePreference.objects.get_or_create(
        user=request.user,
        defaults={'theme': theme}
    )
    
    if not created:
        user_preference.theme = theme
        user_preference.save()
    
    messages.success(request, f'تم {theme.name} با موفقیت فعال شد.')
    return redirect('themes:list')
