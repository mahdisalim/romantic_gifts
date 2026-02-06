from django.utils import timezone
from .models import Occasion


class OccasionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Get current active occasion
        today = timezone.now().date()
        
        # Try to find occasion based on date range
        current_occasion = None
        occasions = Occasion.objects.filter(is_active=True)
        
        for occasion in occasions:
            if occasion.is_current():
                current_occasion = occasion
                break
        
        # If no date-based occasion, check for featured
        if not current_occasion:
            current_occasion = occasions.filter(is_featured=True).first()
        
        request.current_occasion = current_occasion
        
        response = self.get_response(request)
        return response
