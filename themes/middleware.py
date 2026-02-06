from django.conf import settings
from .models import Theme, UserThemePreference


class ThemeMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Determine active theme
        theme = None
        
        # Priority 1: User's saved preference
        if request.user.is_authenticated:
            try:
                user_preference = UserThemePreference.objects.get(user=request.user)
                theme = user_preference.theme
            except UserThemePreference.DoesNotExist:
                pass
        
        # Priority 2: Occasion-based theme
        if not theme and hasattr(request, 'current_occasion') and request.current_occasion:
            theme = request.current_occasion.theme
        
        # Priority 3: Default theme
        if not theme:
            theme = Theme.objects.filter(is_default=True).first()
        
        # Fallback to first active theme
        if not theme:
            theme = Theme.objects.filter(is_active=True).first()
        
        request.active_theme = theme
        
        response = self.get_response(request)
        return response
