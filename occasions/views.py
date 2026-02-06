from django.shortcuts import render, get_object_or_404
from .models import Occasion


def occasion_list(request):
    occasions = Occasion.objects.filter(is_active=True).order_by('order')
    return render(request, 'occasions/list.html', {'occasions': occasions})


def occasion_detail(request, slug):
    occasion = get_object_or_404(Occasion, slug=slug, is_active=True)
    return render(request, 'occasions/detail.html', {'occasion': occasion})
