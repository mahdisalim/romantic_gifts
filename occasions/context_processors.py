from .models import Occasion


def occasion_context(request):
    return {
        'current_occasion': getattr(request, 'current_occasion', None),
        'featured_occasions': Occasion.objects.filter(is_active=True, is_featured=True)[:3],
    }
