from .models import Theme


def theme_context(request):
    theme = getattr(request, 'active_theme', None)
    
    context = {
        'active_theme': theme,
    }
    
    if theme:
        context.update({
            'theme_primary_color': theme.primary_color,
            'theme_secondary_color': theme.secondary_color,
            'theme_accent_color': theme.accent_color,
            'theme_background_color': theme.background_color,
            'theme_text_color': theme.text_color,
            'theme_font_primary': theme.font_family_primary,
            'theme_font_secondary': theme.font_family_secondary,
        })
    
    return context
